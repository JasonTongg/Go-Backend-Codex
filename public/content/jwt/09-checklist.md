Bab ini merangkum semua bab sebelumnya dalam tiga bentuk: checklist, daftar kesalahan umum, dan ringkasan fungsi. Pakai checklist sebelum aplikasi naik ke production, dan buka ringkasan fungsi saat lupa nama fungsi.

## Checklist JWT yang aman

Centang satu per satu. Kalau ada yang belum, kembali ke bab terkait.

**Membuat token**

- [ ] Pakai `github.com/golang-jwt/jwt/v5`.
- [ ] Secret minimal 32 byte acak, dibaca dari environment variable atau secret manager.
- [ ] Claims memakai struct dengan `jwt.RegisteredClaims`, bukan `MapClaims`.
- [ ] Isi `sub`, `exp`, `iat`, `iss`, `aud`, dan `jti`.
- [ ] Waktu dibuat dengan `jwt.NewNumericDate` (Unix detik).
- [ ] Access token berumur 5–15 menit.
- [ ] Tidak ada data rahasia atau data pribadi di payload.

**Memverifikasi token**

- [ ] Selalu pakai `ParseWithClaims` dengan `WithValidMethods`.
- [ ] `WithExpirationRequired`, `WithIssuer`, dan `WithAudience` dipasang.
- [ ] Error ke client hanya `401`; detailnya ditulis di log.
- [ ] Tidak pernah memakai `ParseUnverified` untuk autentikasi.

**Sesi dan logout**

- [ ] Refresh token berupa string acak, disimpan sebagai hash di Redis atau database.
- [ ] Refresh token dirotasi (diganti baru) setiap dipakai (`GetDel`).
- [ ] Logout menghapus refresh token, dan kalau perlu memasukkan `jti` ke denylist.
- [ ] Ganti password dan blokir akun mencabut semua token user.

**Client dan transport**

- [ ] Semua lewat HTTPS.
- [ ] Refresh token disimpan di cookie `HttpOnly; Secure; SameSite`.
- [ ] Token tidak pernah ada di URL atau di log.

## Kesalahan umum

Kesalahan yang paling sering terjadi, apa akibatnya, dan cara memperbaikinya:

| Kesalahan | Akibat | Perbaikan |
| --- | --- | --- |
| Tidak membatasi algoritma | penyerang bisa memakai `alg: none` atau algorithm confusion | `jwt.WithValidMethods` |
| Token tanpa `exp`, atau `exp` tidak diwajibkan | token berlaku selamanya | isi `ExpiresAt` dan pasang `WithExpirationRequired` |
| `exp` diisi milidetik (`UnixMilli`) | token baru kadaluarsa ribuan tahun lagi | `jwt.NewNumericDate(t)` |
| Membuat claim waktu sendiri, misalnya `"expire"` | library tidak mengeceknya otomatis | pakai claim standar `exp` |
| Secret pendek atau ditulis di kode | bisa ditebak atau bocor lewat git | 32 byte acak dari environment variable |
| `SignedString("secret")` dengan `string` | error `key is of invalid type` | `[]byte("...")` untuk HS256 |
| `MapClaims` dengan type assertion tanpa cek | panic kalau claim tidak ada | struct claims |
| Access token berumur 30 hari | token yang bocor bisa dipakai 30 hari | 5–15 menit ditambah refresh token |
| Logout hanya menghapus token di client | token curian tetap valid | hapus refresh token dan denylist `jti` |
| Password atau data pribadi di payload | terbaca siapa pun | hanya ID dan role |
| Library lama (`jwt` v3, `dgrijalva/jwt-go`) | tidak ada perbaikan keamanan | `golang-jwt/jwt/v5` |

## Ringkasan fungsi

Fungsi-fungsi dari library `golang-jwt/jwt/v5` yang dipakai di bab-bab sebelumnya:

| Fungsi | Kegunaan |
| --- | --- |
| `jwt.NewWithClaims(method, claims)` | membuat token yang belum ditandatangani |
| `token.SignedString(key)` | menandatangani, menghasilkan `string` |
| `token.Header["kid"] = "..."` | memberi ID kunci untuk rotasi |
| `jwt.ParseWithClaims(s, &Claims{}, keyFunc, opts...)` | memverifikasi dan mengisi claims |
| `jwt.RegisteredClaims` | claim standar: `Issuer`, `Subject`, `Audience`, `ExpiresAt`, `NotBefore`, `IssuedAt`, `ID` |
| `jwt.NewNumericDate(t)` | `time.Time` ke Unix detik |
| `jwt.ClaimStrings{"..."}` | isi `Audience` |
| `jwt.WithValidMethods`, `WithExpirationRequired`, `WithIssuer`, `WithAudience`, `WithLeeway`, `WithIssuedAt` | aturan verifikasi |
| `jwt.ErrTokenExpired`, `ErrTokenSignatureInvalid`, `ErrTokenMalformed`, `ErrTokenNotValidYet` | dicek dengan `errors.Is` |
| `jwt.SigningMethodHS256`, `SigningMethodRS256`, `SigningMethodES256`, `SigningMethodEdDSA` | algoritma tanda tangan |
| `jwt.ParseRSAPrivateKeyFromPEM`, `ParseRSAPublicKeyFromPEM`, `ParseEdPrivateKeyFromPEM`, `ParseEdPublicKeyFromPEM` | membaca kunci dari file PEM |

Contoh singkat yang memakai fungsi-fungsi di tabel:

```go
// membuat token HS256 dengan claim standar dan kid
now := time.Now()
claims := Claims{Role: "admin", RegisteredClaims: jwt.RegisteredClaims{
	Subject:   "user-123",
	Issuer:    "auth.example.com",
	Audience:  jwt.ClaimStrings{"api.example.com"},
	IssuedAt:  jwt.NewNumericDate(now),
	ExpiresAt: jwt.NewNumericDate(now.Add(15 * time.Minute)),
}}
token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
token.Header["kid"] = "2026-12"           // ID kunci untuk rotasi
signed, err := token.SignedString(secret) // secret berupa []byte

// memverifikasi token dengan semua aturan
parsed := &Claims{}
_, err = jwt.ParseWithClaims(signed, parsed,
	func(t *jwt.Token) (any, error) { return secret, nil },
	jwt.WithValidMethods([]string{"HS256"}), jwt.WithExpirationRequired(),
	jwt.WithIssuer("auth.example.com"), jwt.WithAudience("api.example.com"),
	jwt.WithLeeway(30*time.Second), jwt.WithIssuedAt(),
)

// membedakan jenis error
switch {
case errors.Is(err, jwt.ErrTokenExpired): // perlu refresh
case errors.Is(err, jwt.ErrTokenSignatureInvalid): // token dipalsukan
case errors.Is(err, jwt.ErrTokenMalformed): // bukan JWT
case errors.Is(err, jwt.ErrTokenNotValidYet): // nbf belum tercapai
}

// kunci asimetris dari file PEM
rsaPriv, err := jwt.ParseRSAPrivateKeyFromPEM(rsaPrivPEM)
rsaPub, err := jwt.ParseRSAPublicKeyFromPEM(rsaPubPEM) // untuk verifikasi
edPriv, err := jwt.ParseEdPrivateKeyFromPEM(edPrivPEM)
edPub, err := jwt.ParseEdPublicKeyFromPEM(edPubPEM) // untuk verifikasi
ecPriv, err := jwt.ParseECPrivateKeyFromPEM(ecPrivPEM)

// algoritma asimetris dengan kunci yang cocok
signed, err = jwt.NewWithClaims(jwt.SigningMethodRS256, claims).SignedString(rsaPriv)
signed, err = jwt.NewWithClaims(jwt.SigningMethodEdDSA, claims).SignedString(edPriv)
signed, err = jwt.NewWithClaims(jwt.SigningMethodES256, claims).SignedString(ecPriv)
```

Perintah Redis (lewat library go-redis) yang dipakai untuk refresh token dan logout:

| Perintah Redis | Kegunaan |
| --- | --- |
| `Set(ctx, "refresh:"+hash, userID, ttl)` | menyimpan refresh token |
| `GetDel(ctx, "refresh:"+hash)` | memakai refresh token sekali (rotasi) |
| `Del(ctx, "refresh:"+hash)` | mencabut refresh token saat logout |
| `Set(ctx, "jwt:deny:"+jti, "1", sisaUmur)` | memasukkan access token ke denylist |
| `Exists(ctx, "jwt:deny:"+jti)` | mengecek denylist di middleware |
| `Incr(ctx, "user:"+id+":tv")` | logout dari semua device |

Contoh singkat perintah-perintah di tabel:

```go
// refresh token: simpan, pakai sekali, cabut
err := rdb.Set(ctx, "refresh:"+hash, userID, ttl).Err()
owner, err := rdb.GetDel(ctx, "refresh:"+hash).Result() // ID user pemilik
err = rdb.Del(ctx, "refresh:"+hash).Err()

// denylist: tolak access token sampai sisa umurnya habis
err = rdb.Set(ctx, "jwt:deny:"+jti, "1", sisaUmur).Err()
denied, err := rdb.Exists(ctx, "jwt:deny:"+jti).Result() // 1 = dicabut

// naikkan versi token: semua token lama user ini ditolak
err = rdb.Incr(ctx, "user:"+id+":tv").Err()
```

Versi kartu, dengan beberapa cara menulis setiap langkah dan rekomendasi cara yang dipakai, ada di [Cheat Sheet](#jwt--cheat-sheet).
