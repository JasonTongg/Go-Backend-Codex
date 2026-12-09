Bab ini membahas cara membuat JWT di Go, dari install library sampai token jadi.

Library yang dipakai: `github.com/golang-jwt/jwt/v5`. Install dulu:

```bash
go get github.com/golang-jwt/jwt/v5
```

**Perhatikan `/v5` di akhir.** Ada dua nama yang mirip tapi jangan dipakai:

- `github.com/golang-jwt/jwt` tanpa `/v5` adalah v3 lama yang sudah tidak dirawat.
- `github.com/dgrijalva/jwt-go` sudah ditinggalkan.

## Siapkan secret

Token perlu ditandatangani, dan untuk itu butuh kunci. Di algoritma HS256 (algoritma yang paling umum), kuncinya disebut **secret**: satu string rahasia yang dipakai untuk menandatangani **dan** untuk mengecek token.

Artinya, siapa pun yang tahu secret ini bisa membuat token untuk user mana pun. Jadi secret harus benar-benar dijaga.

Cara membuat secret acak 32 byte:

```bash
# buat secret acak 32 byte
openssl rand -base64 32
```

Di kode, baca secret dari environment variable dan tolak kalau terlalu pendek:

```go
secret := []byte(os.Getenv("JWT_SECRET"))
if len(secret) < 32 {
	log.Fatal("JWT_SECRET kosong atau kurang dari 32 byte")
}
```

Aturannya:

- Baca dari environment variable atau secret manager. **Jangan tulis di kode** dan jangan commit ke git.
- Pakai secret berbeda untuk development, staging, dan production.
- Minimal 32 byte acak. Secret pendek seperti `"rahasia"` bisa ditebak dengan brute force (mencoba semua kemungkinan sampai ketemu).

## Definisikan claims

Claims adalah data yang ditaruh di dalam token. Supaya rapi dan aman, buat struct sendiri yang menyisipkan `jwt.RegisteredClaims`.

`jwt.RegisteredClaims` sudah berisi semua claim standar (`sub`, `exp`, dan lainnya). Kamu cukup menambah field milikmu sendiri, misalnya `Role`:

```go
type Claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}
```

Kenapa struct, bukan `jwt.MapClaims`? Karena `MapClaims` itu map biasa, jadi:

- semua angka berubah menjadi `float64`
- setiap field harus diambil dengan type assertion, misalnya `claims["role"].(string)`, dan ini bisa **panic** (crash) kalau claim-nya tidak ada

Dengan struct, field sudah punya tipe yang jelas, jadi masalah ini tidak terjadi.

## Membuat token

Sekarang semua bahan sudah siap. Fungsi di bawah membuat access token yang berlaku 15 menit:

```go
func CreateAccessToken(userID, role string, secret []byte) (string, error) {
	now := time.Now()
	claims := Claims{
		Role: role,
		RegisteredClaims: jwt.RegisteredClaims{
			Subject:   userID,
			Issuer:    "auth.example.com",
			Audience:  jwt.ClaimStrings{"api.example.com"},
			IssuedAt:  jwt.NewNumericDate(now),
			NotBefore: jwt.NewNumericDate(now),
			ExpiresAt: jwt.NewNumericDate(now.Add(15 * time.Minute)),
			ID:        uuid.NewString(), // jti, dipakai untuk mencabut token
		},
	}

	token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
	return token.SignedString(secret)
}
```

Ada dua langkah utama: buat token dengan `jwt.NewWithClaims`, lalu tandatangani dengan `SignedString`. Penjelasan fungsinya:

| Fungsi | Parameter | Hasil |
| --- | --- | --- |
| `jwt.NewWithClaims(method, claims)` | algoritma tanda tangan dan claims | `*jwt.Token` (belum ditandatangani) |
| `token.SignedString(key)` | kunci: `[]byte` untuk HS256 | token dalam bentuk `string`, dan `error` |
| `jwt.NewNumericDate(t)` | `time.Time` | waktu dalam Unix detik untuk `exp`, `iat`, `nbf` |

Tipe kunci yang diberikan ke `SignedString` tergantung algoritmanya:

| Algoritma | Tipe kunci di `SignedString` |
| --- | --- |
| `HS256`, `HS384`, `HS512` | `[]byte` |
| `RS256`, `PS256` | `*rsa.PrivateKey` |
| `ES256` | `*ecdsa.PrivateKey` |
| `EdDSA` | `ed25519.PrivateKey` |

Contoh pemakaian dari tabel di atas (`claims` dan `secret` dari contoh sebelumnya):

```go
// HS256, HS384, HS512: kunci berupa []byte
signed, err := jwt.NewWithClaims(jwt.SigningMethodHS384, claims).SignedString(secret)
signed, err = jwt.NewWithClaims(jwt.SigningMethodHS512, claims).SignedString(secret)

// RS256 dan PS256: kunci *rsa.PrivateKey (minimal 2048 bit)
rsaKey, err := rsa.GenerateKey(rand.Reader, 2048)
signed, err = jwt.NewWithClaims(jwt.SigningMethodRS256, claims).SignedString(rsaKey)
signed, err = jwt.NewWithClaims(jwt.SigningMethodPS256, claims).SignedString(rsaKey)

// ES256: kunci *ecdsa.PrivateKey dengan kurva P-256
ecKey, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
signed, err = jwt.NewWithClaims(jwt.SigningMethodES256, claims).SignedString(ecKey)

// EdDSA: kunci ed25519.PrivateKey
_, edKey, err := ed25519.GenerateKey(rand.Reader)
signed, err = jwt.NewWithClaims(jwt.SigningMethodEdDSA, claims).SignedString(edKey)
```

**Jebakan:** kalau tipenya salah, misalnya `SignedString("rahasia")` dengan `string` biasa, hasilnya error `key is of invalid type`. Untuk HS256 harus `[]byte`.

## Isi claims seperlunya

Ingat, isi token bisa dibaca siapa saja. Jadi masukkan hanya yang perlu.

| Masukkan | Jangan masukkan |
| --- | --- |
| ID user (`sub`) | password atau hash password |
| role atau scope | data pribadi: alamat, NIK, nomor telepon |
| `jti`, `exp`, `iat`, `iss`, `aud` | data yang sering berubah, misalnya saldo |

Contoh payload yang cukup, dibuat oleh `CreateAccessToken` di atas:

```json
{
  "role": "admin",                     // role user (claim milik sendiri)
  "iss": "auth.example.com",           // pembuat token
  "sub": "user-123",                   // ID user
  "aud": ["api.example.com"],          // API tujuan token
  "exp": 1796112900,                   // kadaluarsa (Unix detik)
  "nbf": 1796112000,                   // mulai berlaku
  "iat": 1796112000,                   // waktu token dibuat
  "jti": "9f1c2e7a-4b3d-4c8e-a1f0-2d6b5e8c7a91" // ID unik token
}
```

Ada satu hal lagi yang sering terlupa. Isi token **tidak ikut berubah** saat data di database berubah. Contohnya, role admin seorang user dicabut di database. Token lama miliknya tetap bertuliskan `"role": "admin"` sampai token itu kadaluarsa. Ini alasan lain kenapa umur token harus pendek.

## Umur token yang umum

Berapa lama token sebaiknya berlaku? Ini angka yang umum dipakai:

| Token | Umur |
| --- | --- |
| Access token | 5–15 menit |
| Refresh token | 7–30 hari |
| Link reset password | 15–60 menit, sekali pakai |
| Link verifikasi email | sampai 24 jam |
