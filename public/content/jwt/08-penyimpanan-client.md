Setelah login, client (browser atau aplikasi mobile) harus menyimpan token di suatu tempat. Tempat penyimpanan ini menentukan **serangan apa yang bisa mencuri token itu**.

Dua serangan yang perlu dikenal dulu:

- **XSS** (*Cross-Site Scripting*): penyerang berhasil menjalankan script JavaScript jahat di halaman web kita, misalnya lewat komentar yang tidak di-escape. Script itu bisa membaca apa saja yang bisa dibaca JavaScript.
- **CSRF** (*Cross-Site Request Forgery*): user sedang login di situs kita, lalu membuka situs lain. Situs lain itu diam-diam mengirim request ke situs kita, dan browser otomatis ikut mengirim cookie user.

| Tempat | XSS (script jahat di halaman) | CSRF (situs lain mengirim request) | Catatan |
| --- | --- | --- | --- |
| `localStorage` / `sessionStorage` | **bisa dicuri** | aman | paling mudah, paling berisiko |
| Variabel di memori JavaScript | lebih sulit dicuri | aman | hilang saat halaman di-refresh |
| Cookie `HttpOnly; Secure; SameSite` | tidak bisa dibaca JavaScript | perlu `SameSite` atau token CSRF | rekomendasi untuk aplikasi web |
| Mobile: Keychain (iOS) / Keystore (Android) | – | – | jangan pakai penyimpanan biasa yang tidak terenkripsi |

## Pola yang disarankan untuk aplikasi web

Untuk aplikasi web, kombinasi ini paling umum dipakai karena menggabungkan kelebihan masing-masing tempat:

- **Access token** disimpan di memori JavaScript (variabel biasa), dan dikirim lewat header `Authorization`.
- **Refresh token** disimpan di cookie `HttpOnly`, yang hanya dikirim ke endpoint refresh.

Bagaimana kalau halaman di-refresh? Access token di memori hilang, jadi aplikasi langsung memanggil `/auth/refresh`. Browser mengirim cookie refresh token secara otomatis, dan server mengembalikan access token baru. User tidak perlu login ulang.

```anim
{
  "title": "Halaman di-refresh: access token baru dari cookie refresh token",
  "layout": "sequence",
  "nodes": [
    {"id": "br", "label": "browser"},
    {"id": "api", "label": "API"}
  ],
  "edges": [
    {"id": "open", "from": "br", "to": "br", "label": "buka halaman: access token kosong"},
    {"id": "ref", "from": "br", "to": "api", "label": "`POST /auth/refresh`"},
    {"id": "new", "from": "api", "to": "br", "label": "access token baru", "dashed": true}
  ],
  "steps": [
    {"nodes": ["br"], "edges": ["open"], "text": "Halaman di-refresh, jadi access token di memori JavaScript hilang."},
    {"nodes": ["api"], "edges": ["ref"], "token": {"edge": "ref", "label": "cookie"}, "text": "Aplikasi langsung memanggil `/auth/refresh`; browser mengirim cookie refresh token secara otomatis."},
    {"nodes": ["br"], "edges": ["new"], "token": {"edge": "new", "label": "access token"}, "text": "Server mengembalikan access token baru, jadi user tidak perlu login ulang."}
  ]
}
```

Kode server untuk memasang dan menghapus cookie refresh token:

```go
// setRefreshCookie menyimpan refresh token di cookie. maxAge -1 = hapus cookie.
func setRefreshCookie(c *fiber.Ctx, token string, maxAge int) {
	c.Cookie(&fiber.Cookie{
		Name:     "refresh_token",
		Value:    token,
		Path:     "/auth",                        // hanya dikirim ke /auth/...
		MaxAge:   maxAge,                         // dalam detik
		HTTPOnly: true,                           // tidak bisa dibaca JavaScript
		Secure:   true,                           // hanya lewat HTTPS
		SameSite: fiber.CookieSameSiteStrictMode, // tidak dikirim dari situs lain
	})
}

// saat login dan refresh: umur cookie sama dengan umur di Redis
setRefreshCookie(c, refresh, int(refreshTTL.Seconds()))

// saat logout
setRefreshCookie(c, "", -1)
```

Di endpoint refresh, baca cookie-nya:

```go
oldToken := c.Cookies("refresh_token")
if oldToken == "" {
	return fiber.ErrUnauthorized
}
access, refresh, err := Refresh(c.UserContext(), rdb, secret, oldToken)
```

Arti setiap atribut cookie:

| Atribut cookie | Fungsinya |
| --- | --- |
| `HttpOnly` | JavaScript tidak bisa membaca cookie, jadi XSS tidak bisa mencurinya |
| `Secure` | hanya dikirim lewat HTTPS |
| `SameSite=Strict` | tidak dikirim kalau request berasal dari situs lain (melindungi dari CSRF) |
| `Path=/auth` | tidak ikut terkirim ke setiap request API |
| `MaxAge` | umur cookie; `-1` menghapusnya |

**Jebakan:** kalau frontend dan API ada di domain berbeda (misalnya `app.contoh.com` dan `api.lain.com`), `SameSite=Strict` bisa membuat cookie tidak terkirim. Dalam kasus itu, pakai `SameSite=Lax` atau `None` (wajib dengan `Secure`), dan tambahkan perlindungan CSRF.

## Aturan umum

- **Selalu pakai HTTPS.** Tanpa HTTPS, token bisa disadap di jaringan, misalnya di WiFi publik.
- **Jangan taruh token di URL**, kecuali link sekali pakai yang berumur pendek seperti reset password.
- **XSS tetap berbahaya** walaupun token aman di cookie. Script jahat memang tidak bisa membaca cookie, tapi tetap bisa mengirim request atas nama user selama halaman terbuka. Cegah XSS dengan escape output dan Content Security Policy.
