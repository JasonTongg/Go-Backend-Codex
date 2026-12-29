Sejauh ini kita memakai HS256 dengan satu secret. Bab ini menjelaskan pilihan algoritma lain, dan kapan perlu memakainya.

Algoritma menentukan dua hal: bagaimana token ditandatangani, dan **siapa saja yang perlu memegang kunci**.

Ada dua jenis besar:

- **Simetris** (HS256): satu kunci yang sama dipakai untuk menandatangani dan mengecek. Seperti satu kunci gembok yang dipakai untuk mengunci dan membuka.
- **Asimetris** (RS256, ES256, EdDSA): ada sepasang kunci. **Private key** dipakai untuk menandatangani dan harus dirahasiakan. **Public key** hanya bisa dipakai untuk mengecek, dan boleh dibagikan ke siapa saja. Mirip tanda tangan di KTP: semua orang bisa mencocokkan tanda tanganmu, tapi hanya kamu yang bisa membuatnya.

| Algoritma | Jenis | Kunci untuk tanda tangan | Kunci untuk verifikasi | Cocok untuk |
| --- | --- | --- | --- | --- |
| `HS256` | HMAC (simetris) | secret | secret yang **sama** | satu service yang membuat dan memverifikasi token |
| `RS256` | RSA (asimetris) | private key (≥ 2048 bit) | public key | banyak service, atau pihak lain ikut memverifikasi |
| `ES256` | ECDSA P-256 (asimetris) | private key | public key | sama dengan RS256, tanda tangan lebih kecil |
| `EdDSA` | Ed25519 (asimetris) | private key | public key | sama, cepat dan ringkas |

Contoh kunci untuk tanda tangan dan verifikasi dari setiap baris tabel:

```go
// HS256: secret yang sama untuk tanda tangan dan verifikasi
secret := []byte(os.Getenv("JWT_SECRET"))
signed, err := jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString(secret)

// RS256: tanda tangan dengan private key RSA 2048 bit
rsaKey, err := rsa.GenerateKey(rand.Reader, 2048)
signed, err = jwt.NewWithClaims(jwt.SigningMethodRS256, claims).SignedString(rsaKey)
rsaPub := &rsaKey.PublicKey // dipakai untuk verifikasi

// ES256: tanda tangan dengan private key ECDSA kurva P-256
ecKey, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
signed, err = jwt.NewWithClaims(jwt.SigningMethodES256, claims).SignedString(ecKey)
ecPub := &ecKey.PublicKey // dipakai untuk verifikasi

// EdDSA: pasangan kunci Ed25519
edPub, edKey, err := ed25519.GenerateKey(rand.Reader)
signed, err = jwt.NewWithClaims(jwt.SigningMethodEdDSA, claims).SignedString(edKey)
// edPub dipakai untuk verifikasi
```

Kunci verifikasi (`secret`, `rsaPub`, `ecPub`, `edPub`) adalah yang dikembalikan `keyFunc` di `ParseWithClaims`.

Aturan sederhananya:

- **Hanya satu service** yang membuat dan memeriksa token: `HS256` cukup.
- **Service lain ikut memeriksa** token: pakai algoritma asimetris. Service lain cukup memegang public key, jadi mereka tidak bisa membuat token sendiri. Dengan HS256, setiap service yang memegang secret juga bisa memalsukan token.

## RS256

RS256 adalah algoritma asimetris yang paling umum. Langkah pertama, buat pasangan kunci. Hasilnya dua file **PEM** (format teks standar untuk menyimpan kunci):

```bash
openssl genrsa -out private.pem 2048
openssl rsa -in private.pem -pubout -out public.pem
```

Menandatangani dengan private key. Ini hanya dilakukan di auth service, yaitu service yang menangani login:

```go
privPEM, err := os.ReadFile("private.pem")
privateKey, err := jwt.ParseRSAPrivateKeyFromPEM(privPEM)

token := jwt.NewWithClaims(jwt.SigningMethodRS256, claims)
signed, err := token.SignedString(privateKey)
```

Memverifikasi dengan public key. Ini bisa dilakukan di service mana pun:

```go
pubPEM, err := os.ReadFile("public.pem")
publicKey, err := jwt.ParseRSAPublicKeyFromPEM(pubPEM)

_, err = jwt.ParseWithClaims(signed, &Claims{},
	func(t *jwt.Token) (any, error) { return publicKey, nil },
	jwt.WithValidMethods([]string{"RS256"}),
)
```

Perhatikan `WithValidMethods([]string{"RS256"})`. Ini yang mencegah serangan *algorithm confusion* dari bab Verifikasi Token.

## EdDSA (Ed25519)

Alternatif yang lebih modern dari RS256: kuncinya lebih pendek dan prosesnya cepat. Cara pakainya mirip.

Buat pasangan kunci:

```bash
openssl genpkey -algorithm ed25519 -out ed_private.pem
openssl pkey -in ed_private.pem -pubout -out ed_public.pem
```

Tanda tangan dan verifikasi:

```go
privateKey, err := jwt.ParseEdPrivateKeyFromPEM(privPEM)
signed, err := jwt.NewWithClaims(jwt.SigningMethodEdDSA, claims).SignedString(privateKey)

publicKey, err := jwt.ParseEdPublicKeyFromPEM(pubPEM)
// verifikasi dengan jwt.WithValidMethods([]string{"EdDSA"})
```

## Rotasi kunci dengan `kid`

**Rotasi kunci** artinya mengganti kunci lama dengan kunci baru. Ini perlu dilakukan secara berkala, atau segera kalau kunci bocor.

Masalahnya: kalau kunci langsung diganti, semua token yang ditandatangani kunci lama langsung ditolak, dan semua user ter-logout. Solusinya, setiap token diberi label ID kunci di header, namanya `kid` (*key ID*). Server bisa menyimpan beberapa kunci sekaligus dan memilih kunci yang sesuai berdasarkan `kid`.

```go
keys := map[string][]byte{
	"2026-11": oldSecret, // masih diterima sampai token lama habis
	"2026-12": newSecret, // dipakai untuk token baru
}

// saat membuat token
token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
token.Header["kid"] = "2026-12"
signed, err := token.SignedString(keys["2026-12"])

// saat verifikasi: pilih kunci berdasarkan kid
keyFunc := func(t *jwt.Token) (any, error) {
	kid, _ := t.Header["kid"].(string)
	key, ok := keys[kid]
	if !ok {
		return nil, fmt.Errorf("kid tidak dikenal: %q", kid)
	}
	return key, nil
}
```

Langkah rotasi:

1. Tambahkan kunci baru ke daftar verifikasi.
2. Mulai tandatangani token baru dengan kunci baru.
3. Tunggu sampai token terlama yang ditandatangani kunci lama kadaluarsa. Untuk access token 15 menit, cukup tunggu 15 menit.
4. Hapus kunci lama.

```anim
{
  "title": "Rotasi kunci tanpa membuat user ter-logout",
  "layout": "flow",
  "nodes": [
    {"id": "add", "label": "1. tambah kunci baru", "sub": "ke daftar verifikasi"},
    {"id": "sign", "label": "2. tanda tangan baru", "sub": "token baru"},
    {"id": "wait", "label": "3. tunggu", "sub": "token lama kadaluarsa"},
    {"id": "drop", "label": "4. hapus kunci lama"}
  ],
  "edges": [
    {"from": "add", "to": "sign"},
    {"from": "sign", "to": "wait"},
    {"from": "wait", "to": "drop"}
  ],
  "steps": [
    {"nodes": ["add"], "text": "Tambahkan kunci baru ke daftar verifikasi; server memilih kunci berdasarkan `kid` di header token."},
    {"nodes": ["sign"], "edges": ["add>sign"], "token": {"edge": "add>sign", "label": "kid"}, "text": "Mulai tandatangani token baru dengan kunci baru."},
    {"nodes": ["wait"], "edges": ["sign>wait"], "text": "Tunggu sampai token terlama yang ditandatangani kunci lama kadaluarsa; untuk access token 15 menit, cukup 15 menit."},
    {"nodes": ["drop"], "edges": ["wait>drop"], "text": "Hapus kunci lama."},
    {"nodes": ["add", "drop"], "text": "Kalau kunci bocor, lewati langkah 3: hapus kunci lama segera, dan semua user harus login ulang."}
  ]
}
```

**Kalau kunci bocor**, lewati langkah 3: hapus kunci lama segera. Semua user harus login ulang, tapi token palsu juga langsung ditolak.

(Lanjutan, boleh dilewati dulu.) Untuk algoritma asimetris, public key biasanya dibagikan lewat endpoint **JWKS** (*JSON Web Key Set*, daftar public key dalam format JSON), misalnya `/.well-known/jwks.json`. Service lain mengambil kunci dari sana berdasarkan `kid`.

## Menyimpan kunci

- Di environment variable atau secret manager (Vault, AWS Secrets Manager, GCP Secret Manager).
- Tidak pernah di kode, di git, atau di image Docker.
- Private key hanya ada di service yang membuat token.
