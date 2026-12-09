**Verifikasi** artinya mengecek apakah token yang dikirim client itu asli, belum diubah, dan belum kadaluarsa. Ini bagian terpenting dari JWT.

Kenapa penting? Isi token bisa dibaca siapa saja. Kalau server hanya membaca isinya (decode) tanpa mengecek tanda tangannya, siapa pun bisa membuat token palsu, misalnya menulis `"sub": "user-lain"` sendiri.

Fungsi di bawah adalah cara yang benar untuk memverifikasi token. Hasilnya claims kalau token valid, atau error kalau tidak:

```go
func ParseAccessToken(tokenString string, secret []byte) (*Claims, error) {
	claims := &Claims{}
	_, err := jwt.ParseWithClaims(tokenString, claims,
		func(t *jwt.Token) (any, error) {
			return secret, nil
		},
		jwt.WithValidMethods([]string{jwt.SigningMethodHS256.Alg()}),
		jwt.WithIssuer("auth.example.com"),
		jwt.WithAudience("api.example.com"),
		jwt.WithExpirationRequired(),
		jwt.WithLeeway(30*time.Second),
	)
	if err != nil {
		return nil, err
	}
	return claims, nil
}
```

Di v5, `ParseWithClaims` selalu mengembalikan `error` kalau token tidak valid, jadi cukup cek `err`. Kalau `err == nil`, token aman dipakai.

## Parameter ParseWithClaims

`ParseWithClaims` menerima empat hal. Nomor di komentar kode ini dijelaskan di tabel:

```go
jwt.ParseWithClaims(tokenString, claims, keyFunc, options...)
//                  ①            ②       ③        ④
```

| No | Parameter | Isinya |
| --- | --- | --- |
| ① | `tokenString` | token dari header, **tanpa** awalan `Bearer ` |
| ② | `claims` | pointer ke struct claims, diisi hasil parse |
| ③ | `keyFunc` | fungsi yang mengembalikan kunci untuk verifikasi. Bisa membaca `t.Header["kid"]` untuk memilih kunci |
| ④ | `options` | aturan tambahan, lihat tabel di bawah |

`keyFunc` mungkin terlihat aneh: kenapa kuncinya diberikan lewat fungsi, bukan langsung? Alasannya, kadang server punya lebih dari satu kunci, dan kunci yang dipakai tergantung isi header token. Kalau kuncinya cuma satu, fungsinya cukup `return secret, nil` seperti di contoh atas.

## Opsi yang sebaiknya selalu dipasang

Secara bawaan, library hanya mengecek hal dasar. Opsi (options) menambah aturan supaya pengecekan lebih ketat.

| Opsi | Fungsinya | Tanpa opsi ini |
| --- | --- | --- |
| `WithValidMethods([]string{"HS256"})` | hanya menerima algoritma tertentu | rawan serangan *algorithm confusion* |
| `WithExpirationRequired()` | menolak token tanpa `exp` | token tanpa `exp` berlaku selamanya |
| `WithIssuer("...")` | `iss` harus sama | token dari sistem lain dengan secret sama ikut diterima |
| `WithAudience("...")` | `aud` harus berisi nilai ini | token untuk service lain ikut diterima |
| `WithLeeway(30*time.Second)` | toleransi selisih jam antar server | token bisa ditolak karena jam server berbeda beberapa detik |
| `WithIssuedAt()` | menolak token dengan `iat` di masa depan | – |

Contoh memasang keenam opsi di tabel sekaligus:

```go
claims := &Claims{}
_, err := jwt.ParseWithClaims(tokenString, claims,
	func(t *jwt.Token) (any, error) { return secret, nil },
	jwt.WithValidMethods([]string{"HS256"}), // hanya terima HS256
	jwt.WithExpirationRequired(),            // token wajib punya exp
	jwt.WithIssuer("auth.example.com"),      // iss harus sama persis
	jwt.WithAudience("api.example.com"),     // aud harus berisi API ini
	jwt.WithLeeway(30*time.Second),          // toleransi selisih jam 30 detik
	jwt.WithIssuedAt(),                      // tolak iat di masa depan
)
```

Yang **dicek otomatis** tanpa opsi apa pun:

- tanda tangan
- `exp` (kalau ada)
- `nbf` (kalau ada)

Perhatikan kata "kalau ada". Token tanpa `exp` tetap lolos, kecuali kamu pasang `WithExpirationRequired()`.

### Kenapa `WithValidMethods` wajib

Masalahnya: algoritma tertulis di header token, dan header itu dibuat oleh **pengirim token**, bukan oleh server. Jadi penyerang bisa menulis apa saja di sana.

Dua contoh serangannya:

- Penyerang mengganti `alg` menjadi `none`, artinya "token ini tidak perlu tanda tangan".
- Server memakai RS256 (yang punya public key, kunci yang memang boleh dilihat semua orang). Penyerang mengganti `alg` menjadi `HS256`, lalu menandatangani token palsu memakai public key itu sebagai secret. Ini disebut *algorithm confusion*.

Dengan `WithValidMethods`, server **tidak percaya** isi `alg` dari token. Server hanya menerima algoritma yang ia pilih sendiri.

## Membedakan jenis error

Kalau verifikasi gagal, kadang kamu perlu tahu alasannya. Yang paling penting: apakah token cuma kadaluarsa (client tinggal refresh), atau memang palsu. Cek dengan `errors.Is`:

```go
claims, err := ParseAccessToken(tokenString, secret)
switch {
case err == nil:
	// token valid, pakai claims.Subject
case errors.Is(err, jwt.ErrTokenExpired):
	// kadaluarsa: client perlu memakai refresh token
case errors.Is(err, jwt.ErrTokenSignatureInvalid):
	// tanda tangan salah: token dipalsukan atau kuncinya berbeda
case errors.Is(err, jwt.ErrTokenMalformed):
	// bukan JWT sama sekali
case errors.Is(err, jwt.ErrTokenNotValidYet):
	// nbf masih di masa depan
default:
	// iss, aud, atau aturan lain tidak cocok
}

// dua error lain dari tabel, dicek dengan cara yang sama
if errors.Is(err, jwt.ErrTokenUnverifiable) {
	// keyFunc gagal, misalnya kid tidak dikenal
}
if errors.Is(err, jwt.ErrTokenInvalidClaims) {
	// ada claim yang tidak lolos: iss, aud, exp, nbf, dll.
}
```

| Error | Penyebab umum |
| --- | --- |
| `jwt.ErrTokenMalformed` | string kosong, awalan `Bearer ` ikut terkirim, token terpotong |
| `jwt.ErrTokenSignatureInvalid` | token diubah, atau secret di server berbeda |
| `jwt.ErrTokenExpired` | `exp` sudah lewat |
| `jwt.ErrTokenNotValidYet` | `nbf` belum tercapai |
| `jwt.ErrTokenUnverifiable` | `keyFunc` mengembalikan error, misalnya `kid` tidak dikenal |
| `jwt.ErrTokenInvalidClaims` | `iss`, `aud`, atau claim wajib tidak cocok |

Apa yang dikirim ke client?

- Ke client, cukup kirim `401 Unauthorized`. Jangan beri tahu detail kenapa gagal.
- Detail error ditulis di log server saja.
- Satu-satunya info yang berguna untuk client: tanda bahwa token **kadaluarsa**, supaya client tahu harus refresh.

## Jangan pakai ParseUnverified untuk autentikasi

`jwt.NewParser().ParseUnverified(...)` membaca isi token **tanpa mengecek tanda tangan**. Fungsi ini hanya untuk debugging, misalnya melihat isi token saat mencari bug.

Kalau dipakai untuk login, siapa pun bisa membuat token palsu dengan `sub` milik user lain, dan server akan percaya.

**Gampangnya:** untuk autentikasi, selalu pakai `ParseWithClaims` dengan `WithValidMethods`. Jangan pernah `ParseUnverified`.
