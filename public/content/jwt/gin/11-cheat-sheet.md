Ringkasan syntax JWT dengan golang-jwt v5 untuk dicari cepat. Setiap bagian menampilkan beberapa versi syntax atau cara untuk pekerjaan yang sama dalam bentuk kartu, jadi mudah dibandingkan. **Klik kartu untuk membuka kode dan penjelasannya dalam ukuran besar.** Dengan mouse, cukup arahkan kursor ke kartu untuk mengintip penjelasannya. Kartu bertanda ★ dengan garis berwarna adalah versi yang disarankan. Penjelasan lengkapnya ada di bab masing-masing.

Semua hasil di halaman ini sudah dijalankan dengan golang-jwt v5.4.0 (Go 1.26), Gin v1.12.0, dan go-redis v9.24 ke Redis 7.0.

```guide
{
  "q": "Mau cari kode untuk apa?",
  "options": [
    {
      "label": "Membuat token",
      "hint": "NewWithClaims · SignedString · SigningMethod",
      "q": "Mau mengatur bagian yang mana?",
      "options": [
        {
          "label": "Isi token (claims)",
          "hint": "RegisteredClaims · MapClaims · Validate",
          "q": "Isinya seperti apa?",
          "options": [
            {
              "label": "Field tetap yang saya tentukan sendiri",
              "hint": "struct + jwt.RegisteredClaims",
              "cards": [
                "Tipe claims / Struct + RegisteredClaims ★"
              ]
            },
            {
              "label": "Field bebas yang bisa berubah-ubah",
              "hint": "jwt.MapClaims",
              "cards": [
                "Tipe claims / MapClaims"
              ]
            },
            {
              "label": "Hanya field standar (exp, sub, dan sejenisnya)",
              "hint": "jwt.RegisteredClaims",
              "cards": [
                "Tipe claims / RegisteredClaims saja"
              ]
            },
            {
              "label": "Ada aturan validasi sendiri",
              "hint": "func (c Claims) Validate() error",
              "cards": [
                "Tipe claims / Struct + method Validate"
              ]
            }
          ]
        },
        {
          "label": "Kunci dan algoritma tanda tangan",
          "hint": "SigningMethodHS256 · RS256 · ES256 · EdDSA",
          "q": "Kunci apa yang dipakai?",
          "options": [
            {
              "label": "Satu secret yang dipakai bersama",
              "hint": "SigningMethodHS256 + SignedString",
              "cards": [
                "Membuat token: algoritma dan kunci / HS256 dengan secret ★"
              ]
            },
            {
              "label": "Pasangan kunci RSA dari file PEM",
              "hint": "ParseRSAPrivateKeyFromPEM · RS256",
              "cards": [
                "Membuat token: algoritma dan kunci / RS256 dari file PEM"
              ]
            },
            {
              "label": "Kunci elliptic curve (ECDSA)",
              "hint": "ParseECPrivateKeyFromPEM · ES256",
              "cards": [
                "Membuat token: algoritma dan kunci / ES256 (ECDSA P-256)"
              ]
            },
            {
              "label": "Kunci Ed25519",
              "hint": "ParseEdPrivateKeyFromPEM · EdDSA",
              "cards": [
                "Membuat token: algoritma dan kunci / EdDSA (Ed25519)"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Memeriksa token yang masuk",
      "hint": "ParseWithClaims · NewParser · WithValidMethods",
      "q": "Mau memeriksa dengan cara apa?",
      "options": [
        {
          "label": "Pemeriksaan lengkap (tanda tangan dan claims)",
          "hint": "ParseWithClaims · NewParser",
          "q": "Seberapa sering dipakai?",
          "options": [
            {
              "label": "Sekali panggil dengan opsi",
              "hint": "ParseWithClaims + jwt.With...",
              "cards": [
                "Memverifikasi token / ParseWithClaims + opsi ★"
              ]
            },
            {
              "label": "Sering, parser dibuat sekali lalu dipakai ulang",
              "hint": "jwt.NewParser · parser.ParseWithClaims",
              "cards": [
                "Memverifikasi token / NewParser yang dipakai ulang"
              ]
            }
          ]
        },
        {
          "label": "Hanya membaca isi token",
          "hint": "WithoutClaimsValidation · ParseUnverified",
          "q": "Untuk apa?",
          "options": [
            {
              "label": "Cek tanda tangan saja, claims tidak diperiksa",
              "hint": "WithoutClaimsValidation",
              "cards": [
                "Memverifikasi token / Tanpa cek claims"
              ]
            },
            {
              "label": "Mengintip isi tanpa verifikasi, khusus debug",
              "hint": "ParseUnverified",
              "cards": [
                "Memverifikasi token / ParseUnverified (hanya debug)"
              ]
            }
          ]
        },
        {
          "label": "Menolak algoritma yang tidak diinginkan",
          "hint": "WithValidMethods · t.Method.(*SigningMethodHMAC)",
          "q": "Mau pakai cara apa?",
          "options": [
            {
              "label": "Sebutkan algoritma yang boleh",
              "hint": "WithValidMethods",
              "cards": [
                "Membatasi algoritma / WithValidMethods ★"
              ]
            },
            {
              "label": "Cek tipe metode di keyFunc",
              "hint": "t.Method.(*jwt.SigningMethodHMAC)",
              "cards": [
                "Membatasi algoritma / Cek tipe di keyFunc"
              ]
            },
            {
              "label": "Lihat apa yang terjadi kalau tidak dibatasi",
              "hint": "alg none · keyFunc tanpa cek",
              "cards": [
                "Membatasi algoritma / Tanpa pembatasan (berbahaya)",
                "Membatasi algoritma / Token alg none"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Aturan waktu, penerbit, dan penerima",
      "hint": "WithLeeway · WithIssuer · WithAudience",
      "q": "Mau memeriksa apa?",
      "options": [
        {
          "label": "Waktu (kedaluwarsa dan mulai berlaku)",
          "hint": "WithExpirationRequired · WithLeeway · NotBefore",
          "q": "Masalah waktunya apa?",
          "options": [
            {
              "label": "Token wajib punya waktu kedaluwarsa",
              "hint": "WithExpirationRequired",
              "cards": [
                "Aturan waktu: exp, nbf, iat / WithExpirationRequired ★"
              ]
            },
            {
              "label": "Jam server berbeda sedikit",
              "hint": "WithLeeway",
              "cards": [
                "Aturan waktu: exp, nbf, iat / WithLeeway"
              ]
            },
            {
              "label": "Token baru berlaku nanti",
              "hint": "NotBefore (nbf)",
              "cards": [
                "Aturan waktu: exp, nbf, iat / Mulai berlaku nanti (nbf)"
              ]
            },
            {
              "label": "Cek kapan token diterbitkan",
              "hint": "WithIssuedAt",
              "cards": [
                "Aturan waktu: exp, nbf, iat / WithIssuedAt"
              ]
            },
            {
              "label": "Mengatur jam palsu di test",
              "hint": "WithTimeFunc",
              "cards": [
                "Aturan waktu: exp, nbf, iat / WithTimeFunc (untuk test)"
              ]
            }
          ]
        },
        {
          "label": "Siapa yang menerbitkan atau menerima token",
          "hint": "WithIssuer · WithAudience · WithAllAudiences",
          "q": "Yang diperiksa yang mana?",
          "options": [
            {
              "label": "Penerbit token harus sesuai",
              "hint": "WithIssuer",
              "cards": [
                "Issuer dan audience / WithIssuer"
              ]
            },
            {
              "label": "Token harus ditujukan untuk layanan saya",
              "hint": "WithAudience",
              "cards": [
                "Issuer dan audience / WithAudience ★"
              ]
            },
            {
              "label": "Token harus ditujukan untuk semua audience yang disebut",
              "hint": "WithAllAudiences",
              "cards": [
                "Issuer dan audience / WithAllAudiences"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Menangani error token",
      "hint": "errors.Is · ErrTokenExpired · ErrTokenMalformed",
      "q": "Mau melakukan apa dengan error-nya?",
      "options": [
        {
          "label": "Membedakan penyebab untuk respons ke client",
          "hint": "errors.Is · ErrTokenExpired",
          "cards": [
            "Membaca error / Switch dengan errors.Is ★"
          ]
        },
        {
          "label": "Mengerti kenapa token dianggap rusak",
          "hint": "ErrTokenMalformed",
          "cards": [
            "Membaca error / Penyebab ErrTokenMalformed"
          ]
        },
        {
          "label": "Mencatat pesan lengkap di log",
          "hint": "log.Printf · %v · err",
          "cards": [
            "Membaca error / Pesan lengkap untuk log"
          ]
        }
      ]
    },
    {
      "label": "Memasang di server (middleware)",
      "hint": "gin.HandlerFunc · Authorization · c.Set",
      "q": "Mau mengerjakan bagian apa?",
      "options": [
        {
          "label": "Mengambil token dari request",
          "hint": "c.GetHeader · c.Cookie",
          "q": "Token dikirim lewat apa?",
          "options": [
            {
              "label": "Header Authorization: Bearer",
              "hint": "c.GetHeader(\"Authorization\") · CutPrefix",
              "cards": [
                "Middleware / Header Authorization: Bearer ★"
              ]
            },
            {
              "label": "Cookie",
              "hint": "c.Cookie · c.Set",
              "cards": [
                "Middleware / Dari cookie"
              ]
            }
          ]
        },
        {
          "label": "Memakai hasilnya",
          "hint": "c.Get · RequireRole",
          "q": "Untuk apa?",
          "options": [
            {
              "label": "Membaca data user di handler",
              "hint": "c.Get(\"claims\")",
              "cards": [
                "Middleware / Ambil claims di handler"
              ]
            },
            {
              "label": "Membatasi akses berdasarkan role",
              "hint": "RequireRole · AbortWithStatus",
              "cards": [
                "Middleware / Cek role (RequireRole)"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Menyimpan token di client",
      "hint": "c.SetCookie · httpOnly · localStorage",
      "q": "Token apa yang disimpan?",
      "options": [
        {
          "label": "Refresh token (berumur panjang)",
          "hint": "c.SetSameSite · c.SetCookie · Strict",
          "cards": [
            "Menyimpan token di client / Refresh token di cookie HttpOnly ★"
          ]
        },
        {
          "label": "Access token (berumur pendek)",
          "hint": "c.JSON · c.SetCookie · localStorage",
          "q": "Mau disimpan di mana?",
          "options": [
            {
              "label": "Di memori, dikirim lewat header",
              "hint": "c.JSON · access_token · Bearer",
              "cards": [
                "Menyimpan token di client / Access token di memori + header"
              ]
            },
            {
              "label": "Di cookie",
              "hint": "c.SetSameSite · c.SetCookie · Lax",
              "cards": [
                "Menyimpan token di client / Access token di cookie"
              ]
            },
            {
              "label": "Di localStorage",
              "hint": "localStorage.setItem · getItem",
              "cards": [
                "Menyimpan token di client / localStorage"
              ]
            }
          ]
        },
        {
          "label": "Menghapus cookie saat logout",
          "hint": "c.SetCookie · maxAge -1 · Value \"\"",
          "cards": [
            "Menyimpan token di client / Menghapus cookie saat logout"
          ]
        }
      ]
    },
    {
      "label": "Refresh token",
      "hint": "rdb.Set · rdb.GetDel · crypto/rand",
      "q": "Masalahnya yang mana?",
      "options": [
        {
          "label": "Belum punya refresh token",
          "hint": "crypto/rand · rdb.Set",
          "q": "Mau memulai dari mana?",
          "options": [
            {
              "label": "Cukup satu access token panjang, tanpa refresh",
              "hint": "ExpiresAt · NumericDate",
              "cards": [
                "Refresh token / Satu access token panjang"
              ]
            },
            {
              "label": "Membuat refresh token acak",
              "hint": "rand.Read + rdb.Set",
              "cards": [
                "Refresh token / Membuat refresh token acak"
              ]
            }
          ]
        },
        {
          "label": "Menukar refresh token dengan access token baru",
          "hint": "rdb.Get · rdb.GetDel · rdb.SMembers",
          "q": "Seaman apa yang diinginkan?",
          "options": [
            {
              "label": "Sederhana, refresh token tidak diganti",
              "hint": "rdb.Get",
              "cards": [
                "Refresh token / Refresh tanpa rotasi"
              ]
            },
            {
              "label": "Refresh token diganti setiap dipakai",
              "hint": "rdb.GetDel",
              "cards": [
                "Refresh token / Rotasi dengan GetDel ★"
              ]
            },
            {
              "label": "Rotasi, plus mendeteksi token lama yang dipakai lagi",
              "hint": "rdb.GetDel · rdb.Set · SMembers",
              "cards": [
                "Refresh token / Rotasi + deteksi pemakaian ulang"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Logout dan mencabut token",
      "hint": "rdb.Del · rdb.Set + TTL · rdb.Incr",
      "q": "Mau mencabut yang mana?",
      "options": [
        {
          "label": "Satu sesi saja, access token dibiarkan habis sendiri",
          "hint": "rdb.Del",
          "cards": [
            "Logout dan mencabut token / Access pendek + hapus refresh token ★"
          ]
        },
        {
          "label": "Satu access token tertentu sebelum waktunya",
          "hint": "rdb.Set + TTL · rdb.Exists",
          "cards": [
            "Logout dan mencabut token / Denylist jti"
          ]
        },
        {
          "label": "Semua token satu user sekaligus",
          "hint": "rdb.Incr · rdb.SMembers + rdb.Del",
          "cards": [
            "Logout dan mencabut token / Versi token per user",
            "Logout dan mencabut token / Hapus semua refresh token user"
          ]
        }
      ]
    },
    {
      "label": "Mengganti kunci (rotasi kunci)",
      "hint": "kid · VerificationKeySet · keyFunc",
      "q": "Bagaimana ingin menggantinya?",
      "options": [
        {
          "label": "Beberapa kunci aktif, dipilih lewat kid",
          "hint": "HeaderKeyID + map[string][]byte",
          "cards": [
            "Rotasi kunci / kid + map kunci ★"
          ]
        },
        {
          "label": "Beberapa kunci sekaligus tanpa kid",
          "hint": "jwt.VerificationKeySet",
          "cards": [
            "Rotasi kunci / VerificationKeySet"
          ]
        },
        {
          "label": "Langsung ganti, token lama tidak valid",
          "hint": "secret = newSecret",
          "cards": [
            "Rotasi kunci / Ganti kunci langsung"
          ]
        }
      ]
    }
  ]
}
```

## Setup yang dipakai

```go
import (
	"errors"
	"fmt"
	"net/http"
	"os"
	"strings"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/golang-jwt/jwt/v5"
	"github.com/google/uuid"
	"github.com/redis/go-redis/v9"
)

// claims milik aplikasi: claim standar + role
type Claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}

// secret HS256: minimal 32 byte acak dari environment variable.
// Saat start, tolak kalau len(secret) < 32.
var secret = []byte(os.Getenv("JWT_SECRET"))

// keyFunc paling sederhana: satu secret untuk semua token
var keyFunc = func(t *jwt.Token) (any, error) { return secret, nil }

var now = time.Now()

// claims yang ditandatangani di contoh "membuat token"
var claims = Claims{
	Role: "admin",
	RegisteredClaims: jwt.RegisteredClaims{
		Subject:   "user-123",
		Issuer:    "auth.example.com",
		Audience:  jwt.ClaimStrings{"api.example.com"},
		IssuedAt:  jwt.NewNumericDate(now),
		NotBefore: jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(15 * time.Minute)),
		ID:        uuid.NewString(), // jti, dipakai untuk mencabut token
	},
}
```

`tokenString` di contoh adalah token dari client **tanpa** awalan `Bearer `. `ctx` dan `rdb` (client go-redis) dipakai di bagian refresh dan logout. Di handler Gin, `ctx` adalah `c.Request.Context()`. Komentar `// ...` di bawah setiap perintah menunjukkan hasilnya.

## Tipe claims

**Kegunaan:** menentukan bentuk data di dalam token, misalnya ID user, role, versi token, dan claim standar seperti `exp`. Tipe ini dipakai saat membuat dan saat membaca token.

**Input:** `tokenString` = token dari client, `keyFunc` dan `secret` dari setup.

<div class="versions">

#### Struct + RegisteredClaims ★

Struct sendiri yang menyisipkan (*embed*) `jwt.RegisteredClaims`.

- `RegisteredClaims` berisi semua claim standar: `Subject` (`sub`), `ExpiresAt` (`exp`), `ID` (`jti`), dan lainnya. Karena disisipkan, cukup tulis `c.Subject`.
- Field milik sendiri (`Role`) punya tipe yang jelas. Tag `json:"role"` menentukan namanya di payload.
- Claim standar yang kosong tidak ikut ke payload. Struct yang hanya berisi `Role: "x"` menghasilkan `{"role":"x"}`.
- `ExpiresAt` bertipe `*jwt.NumericDate`. Waktunya ada di `c.ExpiresAt.Time`.

**Pakai kalau:** hampir selalu. Ini bentuk yang dipakai di semua bab.

**Hati-hati:** berikan **pointer** (`&Claims{}`) ke `ParseWithClaims`. Kalau yang diberikan `Claims{}` (bukan pointer), hasilnya error `token is malformed: could not JSON decode claim: json: cannot unmarshal object into Go value of type jwt.Claims`.

```go
c := &Claims{}
_, err := jwt.ParseWithClaims(
	tokenString,
	c,
	keyFunc,
	jwt.WithValidMethods([]string{"HS256"}),
)
// c.Role = "admin", c.Subject = "user-123"
// c.ExpiresAt.Time = waktu kadaluarsa
// (time.Time)
```

#### MapClaims

`jwt.MapClaims` adalah `map[string]any` biasa, tanpa struct.

- Semua angka JSON menjadi `float64`. `"tv": 3` terbaca sebagai `float64(3)`, `exp` juga `float64`.
- Setiap claim harus diambil dengan type assertion. `c["scope"].(string)` saat claim tidak ada langsung **panic**: `interface conversion: interface {} is nil, not string`. `c["tv"].(int)` juga panic: `... is float64, not int`.
- Bentuk yang aman memakai `, ok`: `role, ok := c["role"].(string)`.
- Claim standar bisa dibaca lewat method: `c.GetSubject()`, `c.GetExpirationTime()`.

**Pakai kalau:** membaca token dari pihak lain yang isinya tidak pasti, atau saat debugging.

**Hati-hati:** kalau token rusak (bukan JWT), `jwt.Parse` mengembalikan `tok = nil`. Cek `err` dulu sebelum menyentuh `tok.Claims`, kalau tidak, program panic.

```go
tok, err := jwt.Parse(
	tokenString,
	keyFunc,
	jwt.WithValidMethods([]string{"HS256"}),
)
// cek err dulu: tok bisa nil
c := tok.Claims.(jwt.MapClaims)
// "admin", true
role, ok := c["role"].(string)
// angka selalu float64
tv := int64(c["tv"].(float64))
sub, err := c.GetSubject()     // "user-123"
```

#### RegisteredClaims saja

Hanya claim standar, tanpa field tambahan.

- Payload menjadi pendek, misalnya `{"sub":"user-123","exp":1797391468}`.
- Kalau token berisi claim tambahan (misalnya `role`) lalu dibaca ke `RegisteredClaims`, claim itu diabaikan. Tidak ada error.

**Pakai kalau:** token yang tidak butuh data lain: link reset password, link verifikasi email, token antar service.

**Hati-hati:** role dan scope tidak terbaca, jadi jangan dipakai untuk cek hak akses.

```go
rc := jwt.RegisteredClaims{
	Subject:   "user-123",
	ExpiresAt: jwt.NewNumericDate(
		time.Now().Add(30 * time.Minute),
	),
}
signed, err := jwt.NewWithClaims(
	jwt.SigningMethodHS256,
	rc,
).SignedString(secret)
// payload:
// {"sub":"user-123","exp":1797391468}
```

#### Struct + method Validate

Kalau tipe claims punya method `Validate() error`, library memanggilnya **otomatis** saat verifikasi.

- Dipanggil setelah pengecekan bawaan (`exp`, `nbf`, `iss`, `aud`).
- Error dari `Validate` dibungkus: `token has invalid claims: role tidak dikenal: "superuser"`. `errors.Is(err, jwt.ErrTokenInvalidClaims)` bernilai `true`.

**Pakai kalau:** ada aturan khusus aplikasi yang harus selalu dicek, misalnya role harus salah satu dari daftar tertentu.

**Hati-hati:** `Validate` tidak dipanggil kalau parser memakai `jwt.WithoutClaimsValidation()`.

```go
func (c Claims) Validate() error {
	if c.Role != "admin" &&
		c.Role != "user" {
		return fmt.Errorf(
			"role tidak dikenal: %q",
			c.Role,
		)
	}
	return nil
}
// token dengan role "superuser" → err:
// token has invalid claims: role tidak
// dikenal: "superuser"
```

</div>

**Rekomendasi:** struct + `jwt.RegisteredClaims`. `MapClaims` hanya kalau isi token benar-benar tidak pasti. Detail di [Setup & Membuat Token](#jwt--membuat-token).

## Membuat token: algoritma dan kunci

**Kegunaan:** menandatangani token saat login atau refresh. Algoritma menentukan siapa saja yang perlu memegang kunci.

**Input:** `claims` dari setup, `privPEM`/`pubPEM` = isi file PEM (`os.ReadFile`).

<div class="versions">

#### HS256 dengan secret ★

`jwt.NewWithClaims` membuat token, `SignedString` menandatanganinya.

- Kunci **wajib** `[]byte`. `SignedString("rahasia")` (tipe `string`) gagal dengan `key is of invalid type: HMAC sign expects []byte`.
- Secret yang sama dipakai untuk verifikasi (dikembalikan `keyFunc`).
- Header: `{"alg":"HS256","typ":"JWT"}`. Tanda tangannya 43 karakter; token contoh panjangnya 321 karakter.

**Pakai kalau:** hanya satu service yang membuat dan memeriksa token.

**Hati-hati:** library **tidak** mengecek panjang secret. `SignedString([]byte{})` (secret kosong) tetap berhasil. Cek `len(secret) >= 32` sendiri saat aplikasi start.

```go
signed, err := jwt.NewWithClaims(
	jwt.SigningMethodHS256,
	claims,
).SignedString(secret)
// eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4i...
// SignedString("rahasia") → key is of
//   invalid type: HMAC sign expects []byte
```

#### RS256 dari file PEM

Sepasang kunci: **private key** untuk tanda tangan, **public key** untuk verifikasi.

- `ParseRSAPrivateKeyFromPEM` menerima format PKCS#1 (`BEGIN RSA PRIVATE KEY`) dan PKCS#8 (`BEGIN PRIVATE KEY`).
- `ParseRSAPublicKeyFromPEM` menerima `BEGIN PUBLIC KEY` dan `BEGIN RSA PUBLIC KEY`.
- Tanda tangannya 342 karakter, jadi token hampir dua kali lebih panjang dari HS256 (620 vs 321 karakter).
- Verifikasi dengan private key gagal: `key is of invalid type: RSA verify expects *rsa.PublicKey`.

**Pakai kalau:** banyak service ikut memverifikasi, atau pihak luar perlu memverifikasi tanpa bisa membuat token.

**Hati-hati:** library tetap mau menandatangani dengan kunci 1024 bit. Buat kunci minimal 2048 bit (`openssl genrsa -out private.pem 2048`). `SigningMethodPS256` memakai kunci yang sama.

```go
// isi private.pem
privateKey, err :=
	jwt.ParseRSAPrivateKeyFromPEM(
		privPEM,
	)
signed, err := jwt.NewWithClaims(
	jwt.SigningMethodRS256,
	claims,
).SignedString(privateKey)

// isi public.pem
publicKey, err :=
	jwt.ParseRSAPublicKeyFromPEM(
		pubPEM,
	)
// keyFunc verifikasi: return publicKey, nil
//   + WithValidMethods([]string{"RS256"})
```

#### ES256 (ECDSA P-256)

Asimetris seperti RS256, tapi kunci dan tanda tangannya jauh lebih kecil.

- Kunci `*ecdsa.PrivateKey` dengan kurva P-256. Kunci kurva lain (misalnya P-384) ditolak: `key is invalid`.
- `ParseECPrivateKeyFromPEM` menerima `BEGIN EC PRIVATE KEY` dan PKCS#8.
- Tanda tangannya 86 karakter; token contoh 364 karakter.

**Pakai kalau:** butuh asimetris dengan token yang lebih pendek, misalnya untuk aplikasi mobile.

**Hati-hati:** buat kunci dengan `-noout`. Tanpa `-noout`, file diawali blok `EC PARAMETERS` dan `ParseECPrivateKeyFromPEM` gagal dengan error `asn1: structure error`.

```go
// openssl ecparam -name prime256v1 -genkey
// -noout -out ec_private.pem
ecKey, err := jwt.ParseECPrivateKeyFromPEM(
	ecPrivPEM,
)
signed, err := jwt.NewWithClaims(
	jwt.SigningMethodES256,
	claims,
).SignedString(ecKey)

// untuk keyFunc
ecPub, err := jwt.ParseECPublicKeyFromPEM(
	ecPubPEM,
)
```

#### EdDSA (Ed25519)

Algoritma asimetris yang modern: kunci kecil dan prosesnya cepat.

- `ParseEdPrivateKeyFromPEM` hanya menerima PKCS#8 (`BEGIN PRIVATE KEY`, hasil `openssl genpkey -algorithm ed25519`). Hasilnya `crypto.PrivateKey` yang isinya `ed25519.PrivateKey`, bisa langsung diberikan ke `SignedString`.
- Tanda tangannya 86 karakter; token contoh 364 karakter.
- Verifikasi butuh `ed25519.PublicKey` (bukan pointer). Dengan private key gagal: `Ed25519 verify expects ed25519.PublicKey`.

**Pakai kalau:** sistem baru yang butuh asimetris, dan semua pihak yang memverifikasi mendukung EdDSA.

**Hati-hati:** sebagian library atau layanan lama belum mendukung EdDSA. Cek dulu sebelum memilihnya.

```go
// openssl genpkey -algorithm ed25519 -out
// ed_private.pem
edKey, err := jwt.ParseEdPrivateKeyFromPEM(
	edPrivPEM,
)
signed, err := jwt.NewWithClaims(
	jwt.SigningMethodEdDSA,
	claims,
).SignedString(edKey)

// untuk keyFunc
edPub, err := jwt.ParseEdPublicKeyFromPEM(
	edPubPEM,
)
```

</div>

**Rekomendasi:** HS256 kalau hanya satu service. RS256 atau EdDSA kalau service lain ikut memverifikasi, supaya mereka cukup memegang public key. Detail di [Algoritma & Kunci](#jwt--algoritma-kunci).

## Memverifikasi token

**Kegunaan:** mengecek token dari client sebelum isinya dipercaya: tanda tangan, waktu, pembuat, dan tujuannya.

**Input:** `tokenString` = token tanpa awalan `Bearer `.

<div class="versions">

#### ParseWithClaims + opsi ★

Satu panggilan yang mengecek semuanya.

- Urutannya: format token, algoritma, tanda tangan, lalu claims (`exp` dan `nbf` kalau ada, ditambah aturan dari opsi).
- Di v5, token tidak valid **selalu** menghasilkan `err`. Jadi `err == nil` berarti token valid.
- Claims tetap terisi walaupun ada error. Contohnya token kadaluarsa: `err` terisi, tapi `c.Role` juga terisi.

**Pakai kalau:** semua verifikasi untuk login dan hak akses.

**Hati-hati:** jangan pakai isi `c` kalau `err != nil`, karena isinya belum tentu asli atau masih berlaku.

```go
c := &Claims{}
_, err := jwt.ParseWithClaims(
	tokenString,
	c,
	keyFunc,
	jwt.WithValidMethods([]string{"HS256"}),
	jwt.WithIssuer("auth.example.com"),
	jwt.WithAudience("api.example.com"),
	jwt.WithExpirationRequired(),
	jwt.WithLeeway(30*time.Second),
)
// err = nil → c.Subject = "user-123"
```

#### NewParser yang dipakai ulang

`jwt.NewParser` menyimpan semua opsi dalam satu parser.

- Buat sekali saat start, lalu panggil `parser.ParseWithClaims` di setiap request. Hasilnya sama dengan versi di sebelah.
- Aturan ada di satu tempat, jadi tidak ada handler yang lupa memasang salah satu opsi.
- Diuji dengan 50 goroutine bersamaan dan `-race`: tidak ada masalah.

**Pakai kalau:** token diverifikasi di banyak tempat, misalnya middleware HTTP, gRPC, dan websocket.

**Hati-hati:** kalau perlu aturan berbeda (misalnya audience lain), buat parser terpisah. Jangan menambah opsi di parser yang sedang dipakai bersama.

```go
var parser = jwt.NewParser(
	jwt.WithValidMethods([]string{"HS256"}),
	jwt.WithIssuer("auth.example.com"),
	jwt.WithAudience("api.example.com"),
	jwt.WithExpirationRequired(),
	jwt.WithLeeway(30*time.Second),
)

c := &Claims{}
_, err := parser.ParseWithClaims(
	tokenString,
	c,
	keyFunc,
)
```

#### Tanpa cek claims

`jwt.WithoutClaimsValidation()` tetap mengecek tanda tangan, tapi **melewati** semua pengecekan claims.

- Token kadaluarsa dengan tanda tangan asli: `err = nil`.
- `exp`, `nbf`, `iss`, `aud`, dan method `Validate` tidak dicek sama sekali.

**Pakai kalau:** perlu membaca token kadaluarsa yang tanda tangannya asli, misalnya mengambil `jti` atau `sub` saat logout.

**Hati-hati:** jangan dipakai di middleware autentikasi. Token kadaluarsa akan diterima.

```go
c := &Claims{}
_, err := jwt.ParseWithClaims(
	tokenString,
	c,
	keyFunc,
	jwt.WithValidMethods([]string{"HS256"}),
	jwt.WithoutClaimsValidation(),
)
// token kadaluarsa 2 menit lalu → err =
//   nil, c.ID tetap terbaca
```

#### ParseUnverified (hanya debug)

Membaca isi token **tanpa** mengecek tanda tangan.

- Token palsu dengan payload `{"sub":"user-lain"}` dan tanda tangan asal-asalan (`abc`) menghasilkan `err = nil` dan `Subject = "user-lain"`. Hanya `tok.Valid` yang `false`.

**Pakai kalau:** debugging, misalnya melihat isi token saat mencari bug.

**Hati-hati:** jangan pernah dipakai untuk autentikasi. Siapa pun bisa membuat token dengan `sub` milik user lain.

```go
tok, _, err := jwt.NewParser().
	ParseUnverified(tokenString, &Claims{})
// token palsu: err = nil, Subject =
// "user-lain", tok.Valid = false
```

</div>

**Rekomendasi:** `ParseWithClaims` dengan `WithValidMethods`, `WithExpirationRequired`, `WithIssuer`, dan `WithAudience`. Simpan dalam satu fungsi (`ParseAccessToken`) atau satu `NewParser`. Detail di [Verifikasi Token](#jwt--verifikasi).

## Membatasi algoritma

**Kegunaan:** mencegah penyerang memilih algoritma sendiri lewat header `alg`, misalnya `alg: none` (tanpa tanda tangan) atau *algorithm confusion* (token HS256 yang ditandatangani dengan public key).

**Input:** `pubPEM` = isi `public.pem` (`[]byte`), `forged` dan `noneToken` = token palsu buatan penyerang.

<div class="versions">

#### WithValidMethods ★

Server menentukan sendiri daftar algoritma yang diterima.

- Token dengan `alg` lain ditolak **sebelum** tanda tangan dicek: `token signature is invalid: signing method HS384 is invalid`.
- `errors.Is(err, jwt.ErrTokenSignatureInvalid)` bernilai `true`.
- Token `alg: none` juga ditolak: `signing method none is invalid`.

**Pakai kalau:** selalu, di setiap verifikasi.

**Hati-hati:** tulis namanya persis: `"HS256"`, `"RS256"`, `"ES256"`, `"EdDSA"`. Bisa juga `jwt.SigningMethodHS256.Alg()` supaya tidak salah ketik.

```go
_, err := jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
	jwt.WithValidMethods([]string{"HS256"}),
)
// token HS384 → token signature is invalid:
//   signing method HS384 is invalid
// token "none" → token signature is
//   invalid: signing method none is invalid
```

#### Cek tipe di keyFunc

`keyFunc` mengecek `t.Method` sebelum mengembalikan kunci.

- Kalau ditolak, errornya `token is unverifiable: error while executing keyfunc: algoritma tidak diizinkan: HS256`. `errors.Is(err, jwt.ErrTokenUnverifiable)` bernilai `true`.
- Yang dicek adalah **keluarga** algoritma. `HS384` dan `HS512` ikut lolos cek `*jwt.SigningMethodHMAC`. Sebaliknya, `PS256` **bukan** `*jwt.SigningMethodRSA` (tipenya `*jwt.SigningMethodRSAPSS`).

**Pakai kalau:** kode lama yang belum memakai `WithValidMethods`, atau sebagai lapisan tambahan.

**Hati-hati:** kurang ketat dibanding `WithValidMethods`, karena satu keluarga lolos semua.

```go
keyFunc := func(t *jwt.Token) (any, error) {
	if _, ok :=
		t.Method.(*jwt.SigningMethodHMAC);
		!ok {
		return nil, fmt.Errorf(
			"algoritma tidak diizinkan: %v",
			t.Header["alg"],
		)
	}
	// HS384 dan HS512 tetap lolos cek ini
	return secret, nil
}
```

#### Tanpa pembatasan (berbahaya)

Tidak memasang `WithValidMethods` dan tidak mengecek tipe di `keyFunc`.

- Hasil percobaan *algorithm confusion*: penyerang membuat token HS256 yang ditandatangani dengan isi `public.pem` sebagai secret.
- Kalau `keyFunc` mengembalikan `*rsa.PublicKey`, token itu kebetulan tetap ditolak: `key is of invalid type: HMAC verify expects []byte`.
- Tapi kalau `keyFunc` mengembalikan `[]byte` (misalnya isi PEM yang disimpan di config), token palsu itu **diterima**.

**Pakai kalau:** tidak pernah.

**Hati-hati:** tanpa pembatasan, keamanan bergantung pada tipe kunci yang kebetulan dikembalikan `keyFunc`. Satu perubahan kecil di `keyFunc` bisa membuka celah.

```go
// server memakai RS256, tapi keyFunc
// mengembalikan isi public.pem ([]byte)
_, err := jwt.ParseWithClaims(
	forged,
	&Claims{},
	func(t *jwt.Token) (any, error) {
		return pubPEM, nil
	},
)
// err = nil → token palsu diterima!
// + WithValidMethods([]string{"RS256"}) →
//   signing method HS256 is invalid
```

#### Token alg none

Token dengan header `{"alg":"none"}` dan bagian tanda tangan kosong.

- Ditolak secara bawaan selama `keyFunc` mengembalikan kunci biasa: `token signature is invalid: token is unverifiable: 'none' signature type is not allowed`.
- Hanya diterima kalau `keyFunc` mengembalikan `jwt.UnsafeAllowNoneSignatureType`. Namanya sengaja diawali `Unsafe` supaya mudah terlihat saat review.
- Dengan `WithValidMethods`, `none` tetap ditolak walaupun `keyFunc` mengembalikan konstanta itu.

**Pakai kalau:** tidak pernah di production.

**Hati-hati:** cari `UnsafeAllowNoneSignatureType` di kode project. Kalau ada di luar test, itu celah keamanan.

```go
// header {"alg":"none"}, bagian tanda
// tangan kosong
_, err := jwt.ParseWithClaims(
	noneToken,
	&Claims{},
	keyFunc,
)
// token signature is invalid: token is
// unverifiable: 'none' signature type is
// not allowed

// hanya lolos kalau keyFunc mengembalikan
// jwt.UnsafeAllowNoneSignatureType
// dan WithValidMethods tidak dipasang
```

</div>

**Rekomendasi:** selalu pasang `WithValidMethods` dengan algoritma yang benar-benar kamu pakai, biasanya hanya satu. Detail di [Verifikasi Token](#jwt--verifikasi).

## Aturan waktu: exp, nbf, iat

**Kegunaan:** membatasi umur token, menolak token yang belum boleh dipakai, dan memberi toleransi kalau jam antar server berbeda beberapa detik.

**Input:** `noExpToken` = token tanpa claim `exp`.

<div class="versions">

#### WithExpirationRequired ★

Mewajibkan token punya `exp`.

- Secara bawaan, `exp` hanya dicek **kalau ada**. Token tanpa `exp` lolos dengan `err = nil`, artinya berlaku selamanya.
- Dengan opsi ini: `token has invalid claims: token is missing required claim: exp claim is required`.
- `errors.Is` bernilai `true` untuk `jwt.ErrTokenRequiredClaimMissing` dan `jwt.ErrTokenInvalidClaims`.

**Pakai kalau:** selalu.

**Hati-hati:** `exp` harus dalam Unix **detik**. Token dengan `exp` dalam milidetik (`UnixMilli`) dari satu jam yang lalu tetap **diterima**, karena terbaca sebagai tahun 58926. Selalu isi dengan `jwt.NewNumericDate`.

```go
_, err := jwt.ParseWithClaims(
	noExpToken,
	&Claims{},
	keyFunc,
)
// err = nil → token berlaku selamanya

_, err = jwt.ParseWithClaims(
	noExpToken,
	&Claims{},
	keyFunc,
	jwt.WithExpirationRequired(),
)
// token has invalid claims: token is
// missing required claim: exp claim is
// required
```

#### WithLeeway

Toleransi waktu untuk `exp`, `nbf`, dan `iat`.

- Tanpa leeway, token yang kadaluarsa 10 detik lalu ditolak: `token has invalid claims: token is expired by 10s`.
- Dengan leeway 30 detik, token itu lolos. Token yang kadaluarsa 2 menit lalu tetap ditolak: `token is expired by 2m0s`.

**Pakai kalau:** token dibuat dan diperiksa di server yang berbeda, karena jam server bisa selisih beberapa detik.

**Hati-hati:** leeway memperpanjang umur token. Cukup 30–60 detik.

```go
_, err := jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
	jwt.WithLeeway(30*time.Second),
)
// exp lewat 10 detik → err = nil
// exp lewat 2 menit → token has invalid
//   claims: token is expired by 2m0s
```

#### Mulai berlaku nanti (nbf)

Claim `nbf` (*not before*): token belum boleh dipakai sebelum waktu ini.

- Dicek otomatis kalau ada, tanpa opsi apa pun.
- `nbf` 5 menit di masa depan: `token has invalid claims: token is not valid yet`. `errors.Is(err, jwt.ErrTokenNotValidYet)` bernilai `true`.
- Leeway juga berlaku: `nbf` 10 detik di masa depan dengan leeway 30 detik tetap lolos.

**Pakai kalau:** token yang baru boleh dipakai pada jam tertentu. Untuk token biasa, isi `nbf` dengan waktu sekarang.

**Hati-hati:** kalau jam server pembuat token lebih cepat, token baru bisa ditolak di server lain. Pasang `WithLeeway`.

```go
claims.NotBefore = jwt.NewNumericDate(
	time.Now().Add(5 * time.Minute),
)
// diverifikasi sekarang → token has invalid
//   claims: token is not valid yet
```

#### WithIssuedAt

Menolak token yang `iat`-nya (waktu dibuat) ada di masa depan.

- Secara bawaan `iat` **tidak** dicek. Token dengan `iat` 10 menit di masa depan lolos.
- Dengan opsi ini: `token has invalid claims: token used before issued`. `errors.Is(err, jwt.ErrTokenUsedBeforeIssued)` bernilai `true`.

**Pakai kalau:** ingin menolak token dari server yang jamnya salah.

**Hati-hati:** `iat` tidak membatasi umur token. Tetap butuh `exp`.

```go
// token dengan iat 10 menit di masa depan
_, err := jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
)
// err = nil (iat tidak dicek)

_, err = jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
	jwt.WithIssuedAt(),
)
// token has invalid claims: token used
// before issued
```

#### WithTimeFunc (untuk test)

Mengganti "jam sekarang" yang dipakai parser.

- Token berumur 15 menit, jam dimajukan 14 menit: lolos. Dimajukan 16 menit: `token is expired by 1m0s`.

**Pakai kalau:** unit test untuk token kadaluarsa, tanpa `time.Sleep`.

**Hati-hati:** jangan dipasang di kode production.

```go
later := func() time.Time {
	return time.Now().Add(16 * time.Minute)
}
_, err := jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
	jwt.WithTimeFunc(later),
)
// token 15 menit → token has invalid
//   claims: token is expired by 1m0s
```

</div>

**Rekomendasi:** `WithExpirationRequired` + `WithLeeway(30*time.Second)`. Isi `exp`, `nbf`, dan `iat` dengan `jwt.NewNumericDate`.

## Issuer dan audience

**Kegunaan:** memastikan token dibuat oleh auth service yang benar (`iss`) dan memang ditujukan untuk API ini (`aud`), bukan untuk service lain yang memakai kunci sama.

<div class="versions">

#### WithIssuer

`iss` di token harus sama persis dengan nilai ini.

- `iss` berbeda: `token has invalid claims: token has invalid issuer` (`jwt.ErrTokenInvalidIssuer`).
- `iss` tidak ada: `token is missing required claim: iss claim is required`.

**Pakai kalau:** kunci yang sama dipakai di lebih dari satu sistem atau environment.

**Hati-hati:** dibandingkan sebagai string persis. `"https://auth.example.com"` tidak sama dengan `"auth.example.com"`.

```go
_, err := jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
	jwt.WithIssuer("auth.example.com"),
)
// iss lain → token has invalid claims:
//   token has invalid issuer
// tanpa iss → token has invalid claims:
//   token is missing required claim: iss
//   claim is required
```

#### WithAudience ★

`aud` di token harus berisi **salah satu** nilai yang diberikan.

- `WithAudience("billing.example.com", "api.example.com")` lolos kalau token hanya berisi `api.example.com`.
- Di token, `aud` boleh string atau array. Keduanya diterima; string dibaca menjadi `jwt.ClaimStrings{"api.example.com"}`.
- Saat membuat token, `ClaimStrings` satu elemen ditulis sebagai array: `"aud":["api.example.com"]`.
- `aud` tidak ada: `aud claim is required`.

**Pakai kalau:** satu auth service membuat token untuk beberapa API.

**Hati-hati:** kalau penerima token hanya mau `aud` berupa string, ada `jwt.MarshalSingleStringAsArray = false`. Ini variabel global, jadi berlaku untuk seluruh aplikasi.

```go
_, err := jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
	jwt.WithAudience("api.example.com"),
)
// aud "api.example.com" atau
//   ["api.example.com","admin.example.com"]
//   → lolos
// aud lain → token has invalid claims:
//   token has invalid audience
```

#### WithAllAudiences

`aud` di token harus berisi **semua** nilai yang diberikan.

- Token `aud: ["api.example.com"]` dengan `WithAllAudiences("api.example.com", "billing.example.com")`: `token has invalid audience`.
- Token yang berisi keduanya: lolos.

**Pakai kalau:** jarang. Endpoint yang butuh token untuk dua tujuan sekaligus.

**Hati-hati:** jangan tertukar dengan `WithAudience(a, b)`, yang cukup salah satu.

```go
_, err := jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
	jwt.WithAllAudiences(
		"api.example.com",
		"billing.example.com",
	),
)
// aud ["api.example.com"] → token has
//   invalid claims: token has invalid
//   audience
// aud
// ["api.example.com","billing.example.com"]
//   → lolos
```

</div>

**Rekomendasi:** pasang `WithIssuer` + `WithAudience` di setiap API. Detail di [Verifikasi Token](#jwt--verifikasi).

## Membaca error

**Kegunaan:** membedakan token kadaluarsa (client cukup refresh) dari token palsu atau rusak, dan menulis alasan yang jelas di log.

**Input:** `err` = hasil `ParseWithClaims`.

<div class="versions">

#### Switch dengan errors.Is ★

Error di v5 dibungkus, jadi jenisnya dicek dengan `errors.Is`.

- Token kadaluarsa: `ErrTokenExpired` **dan** `ErrTokenInvalidClaims` sama-sama `true`. Karena itu cek `ErrTokenExpired` lebih dulu.
- `ErrTokenSignatureInvalid` juga muncul saat algoritma ditolak `WithValidMethods`, bukan hanya saat tanda tangan salah.

**Pakai kalau:** middleware yang perlu memberi tanda "kadaluarsa" ke client supaya client memanggil refresh.

**Hati-hati:** urutan `case` penting. `ErrTokenInvalidClaims` di atas `ErrTokenExpired` akan menangkap token kadaluarsa juga.

```go
switch {
case err == nil:
	// token valid
case errors.Is(err, jwt.ErrTokenExpired):
	// kadaluarsa → client memakai refresh
	//   token
case errors.Is(
	err,
	jwt.ErrTokenSignatureInvalid,
):
	// dipalsukan, kunci berbeda, atau
	// algoritma ditolak
case errors.Is(err, jwt.ErrTokenMalformed):
	// bukan JWT
default:
	// iss, aud, nbf, keyFunc gagal, dan
	// lainnya
}
```

#### Penyebab ErrTokenMalformed

Token tidak berbentuk `header.payload.signature` yang benar.

- String kosong atau tanpa titik: `token is malformed: token contains an invalid number of segments`.
- Awalan `Bearer ` ikut terkirim: `could not base64 decode header: illegal base64 data at input byte 6`.
- Token terpotong: `could not base64 decode signature: ...`.

**Pakai kalau:** mencari penyebab 401 dari client atau dari test.

**Hati-hati:** error "input byte 6" hampir selalu berarti awalan `Bearer ` belum dibuang.

```go
_, err := jwt.ParseWithClaims(
	"Bearer "+tokenString,
	&Claims{},
	keyFunc,
)
// token is malformed: could not base64
// decode header: illegal base64 data at
// input byte 6

_, err = jwt.ParseWithClaims(
	"",
	&Claims{},
	keyFunc,
)
// token is malformed: token contains an
// invalid number of segments
```

#### Pesan lengkap untuk log

`err.Error()` berisi semua alasan, digabung dengan koma.

- Kadaluarsa dan `iss` salah sekaligus: `token has invalid claims: token is expired by 1h0m0s, token has invalid issuer`.
- `keyFunc` mengembalikan error (misalnya `kid` tidak dikenal): `token is unverifiable: error while executing keyfunc: kid tidak dikenal: "2025-01"` (`jwt.ErrTokenUnverifiable`).

**Pakai kalau:** menulis alasan penolakan di log server.

**Hati-hati:** ke client cukup `401`. Jangan kirim detail error, dan jangan tulis token lengkap di log. Cukup `jti` atau `sub`.

```go
log.Printf("jwt ditolak: %v", err)
// token has invalid claims: token is
// expired by 1h0m0s, token has invalid
// issuer
// ke client cukup 401
c.AbortWithStatus(http.StatusUnauthorized)
return
```

</div>

**Rekomendasi:** switch dengan `errors.Is`, `ErrTokenExpired` di urutan pertama. Detail di log, `401` ke client. Detail di [Verifikasi Token](#jwt--verifikasi).

## Middleware

**Kegunaan:** memeriksa token sekali sebelum handler berjalan, lalu meneruskan claims ke handler. Route yang butuh login tidak perlu mengecek token sendiri.

**Input:** `api` = group Gin `/api` (`router.Group("/api", JWTMiddleware(secret))`), `ParseAccessToken` dari [Verifikasi Token](#jwt--verifikasi).

<div class="versions">

#### Header Authorization: Bearer ★

Token dibaca dari header `Authorization: Bearer <token>` dengan `c.GetHeader`.

- `strings.CutPrefix` membuang awalan `"Bearer "`. Tidak ada awalan: `401` dengan header `WWW-Authenticate: Bearer`.
- Hasil percobaan: token valid → `200 Hello user-123`. Tanpa header, token tanpa awalan, atau `bearer` huruf kecil → `401`.
- `c.AbortWithStatus` menghentikan handler **berikutnya**, bukan fungsi yang sedang jalan. Karena itu setelahnya wajib ada `return`. Body `401` kosong. Pakai `c.AbortWithStatusJSON` kalau client butuh pesan.

**Pakai kalau:** API untuk aplikasi mobile, SPA, atau service lain.

**Hati-hati:** awalan dicek persis, jadi `bearer ` (huruf kecil) ditolak. Kalau ada client yang mengirim huruf kecil, cocokkan nama skemanya dengan `strings.EqualFold`.

```go
func JWTMiddleware(
	secret []byte,
) gin.HandlerFunc {
	return func(c *gin.Context) {
		h := c.GetHeader("Authorization")
		tokenString, ok :=
			strings.CutPrefix(h, "Bearer ")
		if !ok || tokenString == "" {
			c.Header(
				"WWW-Authenticate",
				"Bearer",
			)
			c.AbortWithStatus(
				http.StatusUnauthorized,
			)
			return
		}
		claims, err := ParseAccessToken(
			tokenString,
			secret,
		)
		if err != nil {
			c.AbortWithStatus(
				http.StatusUnauthorized,
			)
			return
		}
		c.Set("claims", claims)
		c.Next()
	}
}
```

#### Dari cookie

Token dibaca dari cookie `access_token` dengan `c.Cookie`. Browser mengirimnya otomatis.

- `c.Cookie` mengembalikan error `http.ErrNoCookie` kalau cookie tidak ada.
- Hasil percobaan: cookie valid → `200`, tanpa cookie → `401`.

**Pakai kalau:** aplikasi web di domain yang sama, yang menyimpan access token di cookie `HttpOnly`.

**Hati-hati:** karena terkirim otomatis, request dari situs lain bisa ikut membawa cookie. Butuh `SameSite` dan perlindungan CSRF untuk POST, PUT, dan DELETE.

```go
tokenString, err := c.Cookie(
	"access_token",
)
if err != nil || tokenString == "" {
	c.AbortWithStatus(
		http.StatusUnauthorized,
	)
	return
}
claims, err := ParseAccessToken(
	tokenString,
	secret,
)
if err != nil {
	c.AbortWithStatus(
		http.StatusUnauthorized,
	)
	return
}
c.Set("claims", claims)
c.Next()
```

#### Ambil claims di handler

Handler mengambil claims yang dititipkan middleware lewat `c.Set`, dengan `c.Get`. Hasil `c.Get` bertipe `any`, jadi perlu type assertion.

- Versi `, ok` mengembalikan `nil, false` kalau middleware tidak terpasang.
- Versi tanpa `, ok` **panic** di route tanpa middleware. `v.(*Claims)`: `interface conversion: interface {} is nil, not *main.Claims`. `c.MustGet("claims")`: `key claims does not exist`.
- Beda dengan Fiber, panic ini tidak menghentikan server. Dengan `gin.New()` tanpa Recovery, `net/http` menangkap panic dan menutup koneksi: client tidak dapat respons (`EOF`), route lain tetap jalan. Dengan `gin.Default()` (sudah berisi `gin.Recovery()`): `500` dengan body kosong.

**Pakai kalau:** setiap handler yang butuh ID user atau role.

**Hati-hati:** kalau memakai `gin.New()`, pasang `router.Use(gin.Recovery())`. Tetap pakai versi `, ok` seperti di bawah supaya hasilnya `401`, bukan `500`.

```go
func GetClaims(
	c *gin.Context,
) (*Claims, bool) {
	v, _ := c.Get("claims")
	claims, ok := v.(*Claims)
	return claims, ok
}

api.GET("/me", func(c *gin.Context) {
	claims, ok := GetClaims(c)
	if !ok {
		c.AbortWithStatus(
			http.StatusUnauthorized,
		)
		return
	}
	c.String(
		http.StatusOK,
		"Hello "+claims.Subject,
	)
})
```

#### Cek role (RequireRole)

Middleware kedua yang dipasang **setelah** middleware JWT.

- Hasil percobaan: token role `user` → `403` (body kosong), role `admin` → handler jalan (`204`).
- `401` = belum login atau token salah, `403` = sudah login tapi tidak boleh.

**Pakai kalau:** route yang hanya boleh diakses role tertentu.

**Hati-hati:** role di token bisa basi sampai token kadaluarsa. Untuk aksi sensitif, cek juga ke database.

```go
func RequireRole(
	role string,
) gin.HandlerFunc {
	return func(c *gin.Context) {
		claims, ok := GetClaims(c)
		if !ok || claims.Role != role {
			c.AbortWithStatus(
				http.StatusForbidden,
			)
			return
		}
		c.Next()
	}
}

api.DELETE(
	"/users/:id",
	RequireRole("admin"),
	deleteUser,
)
```

</div>

**Rekomendasi:** header Bearer untuk API. Pasang middleware di group `/api` (`router.Group`), bukan di seluruh `router` lewat `router.Use`, supaya route login tidak ikut butuh token. Detail di [Middleware](#jwt--middleware).

## Menyimpan token di client

**Kegunaan:** memilih tempat menyimpan token di browser supaya tidak mudah dicuri script jahat (XSS) dan tidak terkirim dari situs lain (CSRF).

**Input:** `access`, `refresh` = token hasil login, `refreshTTL` = 30 hari.

<div class="versions">

#### Refresh token di cookie HttpOnly ★

Refresh token disimpan di cookie yang tidak bisa dibaca JavaScript.

- `httpOnly` (argumen terakhir): tidak bisa dibaca script, jadi XSS tidak bisa mencurinya.
- `secure`: hanya dikirim lewat HTTPS. `SameSite=Strict`: tidak dikirim dari situs lain.
- Path `"/auth"`: hanya terkirim ke `/auth/...`, tidak ke setiap request API.
- `c.SetCookie` tidak punya parameter SameSite. Panggil `c.SetSameSite` **sebelum** `c.SetCookie`. Tanpa itu, header tidak punya `SameSite` sama sekali.
- Header yang dihasilkan: `refresh_token=...; Path=/auth; Max-Age=2592000; HttpOnly; Secure; SameSite=Strict`.

**Pakai kalau:** aplikasi web. Ini pola yang disarankan.

**Hati-hati:** kalau frontend dan API beda domain, `Strict` bisa membuat cookie tidak terkirim. Pakai `Lax` atau `None` (wajib dengan `Secure`) dan tambahkan perlindungan CSRF. Butuh atribut lain seperti `Partitioned`? Pakai `http.SetCookie(c.Writer, &http.Cookie{...})`.

```go
c.SetSameSite(http.SameSiteStrictMode)
c.SetCookie(
	"refresh_token",
	refresh,
	// maxAge: 2592000 detik
	int(refreshTTL.Seconds()),
	"/auth", // path
	"",      // domain
	true,    // secure
	true,    // httpOnly
)
```

#### Access token di memori + header

Server mengirim access token di body JSON. Client menyimpannya di variabel JavaScript dan mengirimnya lewat header `Authorization`.

- Hilang saat halaman di-refresh. Aplikasi lalu memanggil `/auth/refresh`, dan browser mengirim cookie refresh token secara otomatis.
- `gin.H` adalah `map[string]any`, jadi urutan key di JSON mengikuti abjad.
- Hasil: `{"access_token":"eyJ...","expires_in":900,"token_type":"Bearer"}`.

**Pakai kalau:** SPA atau aplikasi mobile. Dipasangkan dengan refresh token di cookie.

**Hati-hati:** XSS masih bisa mengirim request selama halaman terbuka. Cegah XSS dengan escape output dan Content Security Policy.

```go
c.JSON(http.StatusOK, gin.H{
	"access_token": access,
	"token_type":   "Bearer",
	"expires_in":   900, // detik
})
// {"access_token":"eyJ...",
//  "expires_in":900,
//  "token_type":"Bearer"}
```

#### localStorage

Token disimpan di `localStorage` browser.

- Paling mudah dan tetap ada setelah halaman di-refresh.
- Semua script di halaman bisa membacanya, termasuk script jahat dari XSS.
- Aman dari CSRF, karena tidak terkirim otomatis.

**Pakai kalau:** sebaiknya tidak. Paling berisiko untuk token yang berumur panjang.

**Hati-hati:** jangan pernah menyimpan refresh token di sini.

```js
localStorage.setItem(
	"access_token",
	data.access_token,
)
// script apa pun di halaman, termasuk XSS,
// bisa membacanya:
localStorage.getItem("access_token")
```

#### Access token di cookie

Access token juga disimpan di cookie `HttpOnly`, dan dikirim di setiap request.

- Header yang dihasilkan: `access_token=...; Path=/; Max-Age=900; HttpOnly; Secure; SameSite=Lax`.
- Dibaca dengan middleware cookie (lihat bagian Middleware).

**Pakai kalau:** aplikasi web server-rendered di domain yang sama, tanpa JavaScript yang memegang token.

**Hati-hati:** `SameSite=Lax` masih mengirim cookie saat user membuka link dari situs lain (navigasi GET). Jangan ubah data lewat GET, dan tambahkan token CSRF untuk form.

```go
c.SetSameSite(http.SameSiteLaxMode)
c.SetCookie(
	"access_token",
	access,
	900,  // maxAge (detik)
	"/",  // path
	"",   // domain
	true, // secure
	true, // httpOnly
)
```

#### Menghapus cookie saat logout

Cookie dihapus dengan mengirim cookie yang sama dengan `maxAge` negatif.

- `Path` harus sama dengan saat cookie dibuat (`/auth`). Kalau beda, browser menganggapnya cookie lain.
- Di Gin, `maxAge: -1` **benar** menghapus cookie. Gin meneruskannya ke `net/http`, yang menulis `Max-Age=0`.
- `maxAge: 0` **tidak** menghapus. Header jadi `refresh_token=; Path=/auth; HttpOnly; Secure` tanpa `Max-Age`, jadi browser cuma mengosongkan isinya.
- Gin tidak punya `ClearCookie`. Path kosong ditulis Gin sebagai `/`, jadi tetap isi `"/auth"`.

**Pakai kalau:** logout, atau refresh token ditolak.

**Hati-hati:** menghapus cookie hanya membersihkan browser. Refresh token di Redis juga harus dihapus.

```go
c.SetSameSite(http.SameSiteStrictMode)
c.SetCookie(
	"refresh_token",
	"",
	-1, // maxAge < 0 = hapus
	// harus sama dengan saat dibuat
	"/auth",
	"",
	true,
	true,
)
// refresh_token=; Path=/auth; Max-Age=0;
// HttpOnly; Secure; SameSite=Strict
```

</div>

**Rekomendasi:** access token di memori + header, refresh token di cookie `HttpOnly; Secure; SameSite=Strict; Path=/auth`. Detail di [Menyimpan Token di Client](#jwt--penyimpanan-client).

## Refresh token

**Kegunaan:** membuat user tetap login berhari-hari tanpa memberi access token yang berumur panjang.

**Input:** `rdb` = client go-redis, `oldToken` = refresh token dari cookie, `hashToken` = SHA-256 dalam hex (seperti di bab Refresh Token), `refreshTTL` = 30 hari.

<div class="versions">

#### Satu access token panjang

Hanya ada satu token, berumur 30 hari.

- Tidak perlu endpoint refresh atau Redis.
- Token yang bocor bisa dipakai 30 hari, dan role lama di dalamnya tetap berlaku selama itu.

**Pakai kalau:** prototipe atau tool internal yang tidak sensitif.

**Hati-hati:** tidak bisa dicabut tanpa denylist. Untuk aplikasi sungguhan, pakai access + refresh token.

```go
claims.ExpiresAt = jwt.NewNumericDate(
	time.Now().Add(30 * 24 * time.Hour),
)
// token bocor = bisa dipakai 30 hari; role
// lama ikut berlaku 30 hari
```

#### Membuat refresh token acak

Refresh token berupa string acak (*opaque*), bukan JWT.

- 32 byte dari `crypto/rand`, di-encode base64url: 43 karakter.
- Yang disimpan di Redis adalah **hash** SHA-256-nya (64 karakter hex), bukan token aslinya. Kalau isi Redis bocor, hash itu tidak bisa dipakai login.
- Key dihapus otomatis setelah TTL habis.

**Pakai kalau:** setiap login dan setiap rotasi.

**Hati-hati:** pakai `crypto/rand`, bukan `math/rand`, karena hasil `math/rand` bisa ditebak.

```go
b := make([]byte, 32)
_, err := rand.Read(b) // crypto/rand
// 43 karakter
refresh := base64.RawURLEncoding.
	EncodeToString(b)

err = rdb.Set(
	ctx,
	"refresh:"+hashToken(refresh),
	userID,
	refreshTTL,
).Err()
```

#### Refresh tanpa rotasi

Refresh token dibaca dengan `Get`, tanpa dihapus.

- Token yang sama bisa dipakai berkali-kali sampai TTL habis.
- Lebih sederhana, dan beberapa tab yang refresh bersamaan tidak saling mengganggu.

**Pakai kalau:** jarang. Hanya kalau rotasi benar-benar tidak memungkinkan.

**Hati-hati:** token yang dicuri bisa dipakai bersamaan dengan pemiliknya tanpa ketahuan, selama 30 hari.

```go
userID, err := rdb.Get(
	ctx,
	"refresh:"+hashToken(oldToken),
).Result()
// token yang sama bisa dipakai lagi dan
// lagi sampai TTL habis
```

#### Rotasi dengan GetDel ★

Setiap refresh token hanya bisa dipakai **sekali**. Setelah dipakai, langsung diganti yang baru.

- `GetDel` mengambil dan menghapus key dalam satu langkah (atomic). Dua request bersamaan tidak bisa memakai token yang sama.
- Hasil percobaan: pemakaian pertama → `"user-123"`, pemakaian kedua → `err = redis.Nil`.

**Pakai kalau:** default untuk aplikasi sungguhan.

**Hati-hati:** `GetDel` butuh Redis 6.2 ke atas. Kalau beberapa request memanggil refresh bersamaan, yang kedua gagal. Client harus memastikan hanya satu refresh yang berjalan.

```go
userID, err := rdb.GetDel(
	ctx,
	"refresh:"+hashToken(oldToken),
).Result()
if errors.Is(err, redis.Nil) {
	// sudah dipakai, dicabut, atau
	// kadaluarsa
	return ErrInvalidRefreshToken
}
// lalu: buat refresh token baru, simpan,
// dan buat access token baru
```

#### Rotasi + deteksi pemakaian ulang

Rotasi ditambah pengecekan: apakah token yang sudah dipakai muncul lagi?

- Setiap login punya `familyID`. Set `family:<id>` berisi hash semua refresh token dari login itu.
- Setelah rotasi, hash lama dicatat di `refresh:used:<hash>`.
- Kalau token lama muncul lagi, kemungkinan besar token itu dicuri. Semua token dalam keluarganya dihapus.
- Hasil percobaan: rotasi `t1` → berhasil. `t1` dipakai lagi → pemakaian ulang terdeteksi, 2 key dihapus. Token baru `t2` juga ikut tidak berlaku.

**Pakai kalau:** aplikasi sensitif (keuangan, admin panel) yang perlu tahu kalau refresh token dicuri.

**Hati-hati:** butuh lebih banyak key di Redis. Isi `refresh:<hash>` juga harus menyimpan `familyID`, supaya token baru bisa dimasukkan ke keluarga yang sama.

```go
// setelah rotasi berhasil: catat bahwa hash
// lama sudah dipakai
rdb.Set(
	ctx,
	"refresh:used:"+oldHash,
	familyID,
	refreshTTL,
)

// GetDel mendapat redis.Nil → apakah token
//   ini pernah dipakai?
familyID, err := rdb.Get(
	ctx,
	"refresh:used:"+oldHash,
).Result()
if err == nil {
	// dipakai ulang → hapus semua token di
	//   keluarga ini
	hashes, _ := rdb.SMembers(
		ctx,
		"family:"+familyID,
	).Result()
	keys := []string{"family:" + familyID}
	for _, h := range hashes {
		keys = append(keys, "refresh:"+h)
	}
	rdb.Del(ctx, keys...)
}
```

</div>

**Rekomendasi:** access token 15 menit + refresh token dengan rotasi `GetDel`. Tambahkan deteksi pemakaian ulang untuk aplikasi sensitif. Detail di [Access Token & Refresh Token](#jwt--refresh-token).

## Logout dan mencabut token

**Kegunaan:** membuat token yang belum kadaluarsa tidak bisa dipakai lagi, misalnya saat logout, ganti password, atau akun diblokir.

**Input:** `claims` = hasil verifikasi access token, `refreshToken` = dari cookie, `userID` = ID user.

<div class="versions">

#### Access pendek + hapus refresh token ★

Saat logout, cukup hapus refresh token dari Redis.

- Access token yang sedang dipakai tetap berlaku sampai `exp`, paling lama 15 menit.
- Tidak ada pengecekan tambahan di setiap request.

**Pakai kalau:** default untuk kebanyakan aplikasi.

**Hati-hati:** kalau access token dicuri, pencuri masih bisa memakainya sampai kadaluarsa.

```go
err := rdb.Del(
	ctx,
	"refresh:"+hashToken(refreshToken),
).Err()
// access token tetap berlaku sampai exp
// (maksimal 15 menit)
```

#### Denylist jti

`jti` access token dimasukkan ke daftar tolak di Redis, sampai token itu kadaluarsa.

- TTL key = sisa umur token. Hasil percobaan: `Exists` → `1`, `TTL` → `14m59s`. Setelah TTL habis, key hilang sendiri.
- Middleware mengecek `Exists` setelah token lolos verifikasi.

**Pakai kalau:** logout harus langsung berlaku, misalnya aplikasi bank atau admin panel.

**Hati-hati:** lewati kalau `ttl <= 0`. go-redis `Set` dengan durasi negatif atau `0` menyimpan key **tanpa** TTL, jadi tidak pernah hilang. Kalau Redis mati, `Exists` mengembalikan `0` beserta error. Jangan abaikan error itu (fail closed).

```go
ttl := time.Until(claims.ExpiresAt.Time)
if ttl > 0 {
	err = rdb.Set(
		ctx,
		"jwt:deny:"+claims.ID,
		"1",
		ttl,
	).Err()
}

// di middleware, setelah token valid:
// 1 = dicabut
denied, err := rdb.Exists(
	ctx,
	"jwt:deny:"+claims.ID,
).Result()
```

#### Versi token per user

Claim `tv` menyimpan nomor versi. Naikkan nomornya untuk menolak semua token lama user itu.

- `Incr` pada key yang belum ada: `0 → 1`. Semua token dengan `tv: 0` langsung ditolak.
- Key belum ada: `Get(...).Int64()` → `0` dengan `redis.Nil`.

**Pakai kalau:** "logout dari semua device", ganti password, atau akun diblokir.

**Hati-hati:** saat Redis mati, `Get(...).Int64()` juga mengembalikan `0` (dengan error dial). Kalau error diabaikan, token dengan `tv: 0` ikut lolos. Bedakan `redis.Nil` dari error lain seperti di bawah. Di middleware Gin, `ctx` = `c.Request.Context()`.

```go
// claim tambahan di struct Claims:
// TokenVersion int64 `json:"tv"`

// logout semua device: 0 → 1
rdb.Incr(ctx, "user:"+userID+":tv")

// di middleware:
current, err := rdb.Get(
	ctx,
	"user:"+claims.Subject+":tv",
).Int64()
if err != nil &&
	!errors.Is(err, redis.Nil) {
	// Redis bermasalah: tolak
	c.AbortWithStatus(
		http.StatusServiceUnavailable,
	)
	return
}
if claims.TokenVersion != current {
	c.AbortWithStatus(
		http.StatusUnauthorized,
	)
	return
}
```

#### Hapus semua refresh token user

Semua hash refresh token user disimpan di satu Set Redis, lalu dihapus sekaligus.

- Setiap login menambah hash ke `user:<id>:refresh` dengan `SAdd`.
- Hasil percobaan: 2 refresh token + 1 Set → `Del` mengembalikan `3`.

**Pakai kalau:** dipasangkan dengan versi token. Versi token menolak access token lama, cara ini mencabut refresh token-nya.

**Hati-hati:** saat rotasi, hash baru juga harus ditambahkan ke Set ini. Kalau lupa, token hasil rotasi tidak ikut terhapus.

```go
hashes, err := rdb.SMembers(
	ctx,
	"user:"+userID+":refresh",
).Result()
keys := []string{
	"user:" + userID + ":refresh",
}
for _, h := range hashes {
	keys = append(keys, "refresh:"+h)
}
// 2 token + 1 Set → 3
n, err := rdb.Del(ctx, keys...).Result()
```

</div>

**Rekomendasi:** mulai dari access token pendek + hapus refresh token. Tambahkan denylist kalau logout harus langsung berlaku, dan versi token untuk "logout dari semua device". Detail di [Logout & Mencabut Token](#jwt--logout-revoke).

## Rotasi kunci

**Kegunaan:** mengganti secret atau kunci secara berkala, atau saat bocor, tanpa membuat semua user ter-logout.

**Input:** `oldSecret`, `newSecret` = secret lama dan baru (`[]byte`).

<div class="versions">

#### kid + map kunci ★

Setiap token diberi label ID kunci (`kid`) di header. `keyFunc` memilih kunci berdasarkan label itu.

- Header yang dihasilkan: `{"alg":"HS256","kid":"2026-12","typ":"JWT"}`. Konstanta `jwt.HeaderKeyID` berisi `"kid"`.
- `kid` tidak dikenal, tidak ada, atau kuncinya sudah dihapus: `token is unverifiable: error while executing keyfunc: kid tidak dikenal: "2026-11"`.
- `kid` baru tapi ditandatangani kunci lama: `token signature is invalid: signature is invalid`.

**Pakai kalau:** rotasi berkala. Kunci lama tetap diterima sampai token terakhirnya kadaluarsa.

**Hati-hati:** urutan rotasi: tambah kunci baru ke map, mulai tanda tangan dengan kunci baru, tunggu token lama kadaluarsa, baru hapus kunci lama.

```go
keys := map[string][]byte{
	// masih diterima sampai token lama
	// habis
	"2026-11": oldSecret,
	// dipakai untuk token baru
	"2026-12": newSecret,
}

token := jwt.NewWithClaims(
	jwt.SigningMethodHS256,
	claims,
)
token.Header[jwt.HeaderKeyID] = "2026-12"
signed, err := token.SignedString(
	keys["2026-12"],
)

keyFunc := func(t *jwt.Token) (any, error) {
	kid, _ := t.Header["kid"].(string)
	key, ok := keys[kid]
	if !ok {
		return nil, fmt.Errorf(
			"kid tidak dikenal: %q",
			kid,
		)
	}
	return key, nil
}
```

#### VerificationKeySet

`keyFunc` mengembalikan beberapa kunci sekaligus. Library mencoba satu per satu dan berhenti di kunci yang cocok.

- Token tanpa `kid` yang ditandatangani kunci lama: lolos.
- Tidak ada kunci yang cocok: `token signature is invalid: signature is invalid`.
- Set kosong: `token is unverifiable: keyfunc returned empty verification key set`.
- Bisa juga dipakai untuk public key (`*rsa.PublicKey`).

**Pakai kalau:** token lama belum punya `kid` (masa migrasi), atau pembuat token tidak mengisi `kid`.

**Hati-hati:** token yang tidak cocok dicoba ke semua kunci, jadi verifikasinya lebih lambat (terasa pada RSA). Taruh kunci terbaru di urutan pertama.

```go
keyFunc := func(t *jwt.Token) (any, error) {
	return jwt.VerificationKeySet{
		// dicoba berurutan
		Keys: []jwt.VerificationKey{
			newSecret,
			oldSecret,
		},
	}, nil
}
```

#### Ganti kunci langsung

Secret lama langsung diganti dengan yang baru.

- Semua token lama langsung ditolak: `token signature is invalid: signature is invalid`.
- Semua user harus login ulang.

**Pakai kalau:** kunci bocor. Token palsu yang dibuat dengan kunci lama juga langsung ditolak.

**Hati-hati:** refresh token di Redis tidak terpengaruh, karena bukan JWT. Kalau kunci bocor karena server dibobol, cabut juga semua refresh token.

```go
secret = newSecret
// semua token lama → token signature is
//   invalid: signature is invalid
```

</div>

**Rekomendasi:** `kid` + map kunci untuk rotasi berkala. `VerificationKeySet` hanya untuk masa migrasi token tanpa `kid`. Ganti langsung hanya kalau kunci bocor. Detail di [Algoritma & Kunci](#jwt--algoritma-kunci).
