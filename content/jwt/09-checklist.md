Bab ini merangkum semua bab sebelumnya dalam tiga bentuk: checklist, daftar kesalahan umum, dan cheat sheet (contekan fungsi). Pakai checklist sebelum aplikasi naik ke production, dan buka cheat sheet saat lupa nama fungsi.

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

## Cheat sheet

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

Perintah Redis (lewat library go-redis) yang dipakai untuk refresh token dan logout:

| Perintah Redis | Kegunaan |
| --- | --- |
| `Set(ctx, "refresh:"+hash, userID, ttl)` | menyimpan refresh token |
| `GetDel(ctx, "refresh:"+hash)` | memakai refresh token sekali (rotasi) |
| `Del(ctx, "refresh:"+hash)` | mencabut refresh token saat logout |
| `Set(ctx, "jwt:deny:"+jti, "1", sisaUmur)` | memasukkan access token ke denylist |
| `Exists(ctx, "jwt:deny:"+jti)` | mengecek denylist di middleware |
| `Incr(ctx, "user:"+id+":tv")` | logout dari semua device |
