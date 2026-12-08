Kebanyakan route di API butuh login, misalnya `/api/me` atau `/api/orders`. Daripada mengecek token di setiap handler satu per satu, kita pakai **middleware**: kode yang jalan **sebelum** handler.

Middleware ini seperti satpam di pintu masuk. Ia mengecek token sekali. Kalau valid, request boleh lewat dan data user (claims) diteruskan ke handler. Kalau tidak valid, request langsung ditolak dan handler tidak pernah jalan.

Client mengirim token di header `Authorization` dengan awalan `Bearer ` (pakai spasi):

```http
GET /api/me
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

## Middleware

Contoh di bab ini memakai Fiber, sama seperti project ini. Polanya sama untuk framework lain. Langkahnya:

1. Ambil token dari header, buang awalan `Bearer `.
2. Kalau tidak ada token, tolak dengan `401`.
3. Verifikasi token dengan `ParseAccessToken` (dari bab Verifikasi Token). Kalau gagal, tolak dengan `401`.
4. Kalau lolos, titipkan claims di `c.Locals`, lalu lanjut ke handler.

```go
// JWTMiddleware mengecek access token di header "Authorization: Bearer <token>".
func JWTMiddleware(secret []byte) fiber.Handler {
	return func(c *fiber.Ctx) error {
		tokenString, ok := strings.CutPrefix(c.Get("Authorization"), "Bearer ")
		if !ok || tokenString == "" {
			c.Set(fiber.HeaderWWWAuthenticate, "Bearer")
			return fiber.ErrUnauthorized // 401: tidak ada token
		}

		claims, err := ParseAccessToken(tokenString, secret)
		if err != nil {
			c.Set(fiber.HeaderWWWAuthenticate, `Bearer error="invalid_token"`)
			return fiber.ErrUnauthorized // 401: token tidak valid
		}

		c.Locals("claims", claims) // titipkan untuk handler
		return c.Next()
	}
}

// GetClaims mengambil claims yang dititipkan JWTMiddleware.
func GetClaims(c *fiber.Ctx) *Claims {
	return c.Locals("claims").(*Claims)
}
```

**Penjelasan singkat:**

- `strings.CutPrefix` membuang awalan `"Bearer "`. Kalau awalannya tidak ada, `ok` bernilai `false`. (Butuh Go 1.20 ke atas.)
- Header `WWW-Authenticate` memberi tahu client bahwa server mengharapkan token jenis `Bearer`.
- `c.Locals` adalah tempat titipan data milik Fiber yang ikut terbawa selama request. Handler mengambil claims dari situ lewat `GetClaims`.

**Nama dari luar potongan ini:**

- `ParseAccessToken`, `Claims`: dari bab [Verifikasi Token](#/jwt/verifikasi) dan [Setup & Membuat Token](#/jwt/membuat-token).

Cara memasangnya di route. Route login tidak dipasangi middleware, karena user memang belum punya token saat login:

```go
app.Post("/auth/login", login) // tanpa middleware
api := app.Group("/api", JWTMiddleware(secret))
api.Get("/me", func(c *fiber.Ctx) error {
	return c.SendString("Hello " + GetClaims(c).Subject)
})
```

Pasang middleware di **group** (`/api`), bukan di seluruh `app`. Kalau dipasang di seluruh `app`, route login dan register ikut butuh token, padahal user belum punya token saat itu.

## Mengecek role

Kadang login saja tidak cukup. Contohnya, menghapus user hanya boleh dilakukan admin. Untuk itu kita pasang **middleware kedua** setelah middleware JWT. Middleware ini membaca role dari claims, lalu menolak kalau role-nya tidak sesuai:

```go
// RequireRole dipasang setelah JWTMiddleware. Menolak kalau role-nya tidak cocok.
func RequireRole(role string) fiber.Handler {
	return func(c *fiber.Ctx) error {
		if GetClaims(c).Role != role {
			return fiber.ErrForbidden // 403: login, tapi tidak boleh
		}
		return c.Next()
	}
}
```

Pemasangannya cukup ditaruh sebelum handler:

```go
api.Delete("/users/:id", RequireRole("admin"), deleteUser)
```

Urutannya: `JWTMiddleware` jalan dulu (siapa kamu?), lalu `RequireRole` (boleh atau tidak?), baru handler.

```text
request → JWTMiddleware (cek token) → RequireRole("admin") (cek role) → deleteUser
```

Dua status ini sering tertukar:

| Status | Kapan | Contoh |
| --- | --- | --- |
| `401 Unauthorized` | tidak tahu siapa kamu: token tidak ada, salah, atau kadaluarsa | login dulu atau refresh token |
| `403 Forbidden` | tahu siapa kamu, tapi tidak boleh | user biasa membuka halaman admin |

**Gampangnya:** 401 = "kamu siapa?", 403 = "saya tahu kamu siapa, tapi kamu tidak boleh masuk".

## Tips

- **Claims bisa basi.** Isi claims hanya sebaru waktu token dibuat. Jadi untuk endpoint yang sensitif, data penting (misalnya akun diblokir) tetap perlu dicek ke database.
- **Jangan log token lengkap.** Siapa pun yang membaca log bisa memakai token itu. Cukup log `jti` atau `sub`.
- **Jangan ambil token dari query string.** Kalau tidak ada header `Authorization`, jangan mencari token di URL seperti `?token=...`. URL tercatat di log server, riwayat browser, dan header `Referer`, jadi token mudah bocor.
