Kebanyakan route di API butuh login, misalnya `/api/me` atau `/api/orders`. Daripada mengecek token di setiap handler satu per satu, kita pakai **middleware**: kode yang jalan **sebelum** handler.

Middleware ini seperti satpam di pintu masuk. Ia mengecek token sekali. Kalau valid, request boleh lewat dan data user (claims) diteruskan ke handler. Kalau tidak valid, request langsung ditolak dan handler tidak pernah jalan.

Client mengirim token di header `Authorization` dengan awalan `Bearer ` (pakai spasi):

```http
GET /api/me
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

## Middleware

Polanya sama untuk framework lain. Langkahnya:

1. Ambil token dari header, buang awalan `Bearer `.
2. Kalau tidak ada token, tolak dengan `401`.
3. Verifikasi token dengan `ParseAccessToken` (dari bab Verifikasi Token). Kalau gagal, tolak dengan `401`.
4. Kalau lolos, titipkan claims dengan `c.Set`, lalu lanjut ke handler dengan `c.Next()`.

```go
// JWTMiddleware mengecek access token di header "Authorization: Bearer <token>".
func JWTMiddleware(secret []byte) gin.HandlerFunc {
	return func(c *gin.Context) {
		tokenString, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		if !ok || tokenString == "" {
			c.Header("WWW-Authenticate", "Bearer")
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"}) // 401: tidak ada token
			return
		}

		claims, err := ParseAccessToken(tokenString, secret)
		if err != nil {
			c.Header("WWW-Authenticate", `Bearer error="invalid_token"`)
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"}) // 401: token tidak valid
			return
		}

		c.Set("claims", claims) // titipkan untuk handler
		c.Next()
	}
}

// GetClaims mengambil claims yang dititipkan JWTMiddleware.
func GetClaims(c *gin.Context) *Claims {
	return c.MustGet("claims").(*Claims)
}
```

**Penjelasan singkat:**

- `strings.CutPrefix` membuang awalan `"Bearer "`. Kalau awalannya tidak ada, `ok` bernilai `false`. (Butuh Go 1.20 ke atas.)
- Header `WWW-Authenticate` memberi tahu client bahwa server mengharapkan token jenis `Bearer`. Di Gin, header response dipasang dengan `c.Header`, sedangkan header request dibaca dengan `c.GetHeader`.
- Handler Gin tidak mengembalikan `error`. Jawaban ditulis langsung dengan `c.AbortWithStatusJSON`, lalu fungsi diakhiri dengan `return`.
- `c.Set` adalah tempat titipan data milik Gin yang ikut terbawa selama request. Handler mengambil claims dari situ lewat `GetClaims`.
- `c.MustGet` **panic** kalau key `"claims"` tidak ada, misalnya karena route lupa dipasangi `JWTMiddleware`. Dengan middleware `gin.Recovery()` (sudah termasuk di `gin.Default()`), panic itu menjadi `500`. Kalau ingin tanpa panic, pakai `v, ok := c.Get("claims")` lalu cek `ok`.

**Wajib `Abort`, bukan hanya `return`.** Di Gin, middleware yang hanya menulis jawaban lalu `return` **tidak** menghentikan rantai. Gin tetap memanggil handler berikutnya:

```go
// SALAH: tidak memanggil Abort
if c.GetHeader("Authorization") == "" {
	c.JSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"})
	return // handler tetap jalan!
}
```

Hasil percobaan: status tetap `401`, tapi handler tetap jalan dan body berisi dua JSON sekaligus: `{"error":"unauthorized"}{"secret":"data"}`. Data rahasia ikut terkirim. Sebaliknya, `c.Abort()` hanya menghentikan handler **berikutnya**, bukan fungsi yang sedang jalan. Jadi pasangannya selalu `c.AbortWithStatusJSON(...)` lalu `return`.

**Nama dari luar potongan ini:**

- `ParseAccessToken`, `Claims`: dari bab [Verifikasi Token](#/jwt/verifikasi) dan [Setup & Membuat Token](#/jwt/membuat-token).

Cara memasangnya di route. Route login tidak dipasangi middleware, karena user memang belum punya token saat login:

```go
router.POST("/auth/login", login) // tanpa middleware
api := router.Group("/api", JWTMiddleware(secret))
api.GET("/me", func(c *gin.Context) {
	c.String(http.StatusOK, "Hello "+GetClaims(c).Subject)
})
```

Pasang middleware di **group** (`/api`), bukan di seluruh `router` dengan `router.Use`. Kalau dipasang di seluruh `router`, route login dan register ikut butuh token, padahal user belum punya token saat itu.

Di Gin, middleware group hanya jalan untuk route yang benar-benar terdaftar. Request ke path yang tidak ada, misalnya `GET /api/nope` tanpa token, langsung dijawab `404 page not found` tanpa melewati `JWTMiddleware`.

## Mengecek role

Kadang login saja tidak cukup. Contohnya, menghapus user hanya boleh dilakukan admin. Untuk itu kita pasang **middleware kedua** setelah middleware JWT. Middleware ini membaca role dari claims, lalu menolak kalau role-nya tidak sesuai:

```go
// RequireRole dipasang setelah JWTMiddleware. Menolak kalau role-nya tidak cocok.
func RequireRole(role string) gin.HandlerFunc {
	return func(c *gin.Context) {
		if GetClaims(c).Role != role {
			c.AbortWithStatusJSON(http.StatusForbidden, gin.H{"error": "forbidden"}) // 403: login, tapi tidak boleh
			return
		}
		c.Next()
	}
}
```

Pemasangannya cukup ditaruh sebelum handler:

```go
api.DELETE("/users/:id", RequireRole("admin"), deleteUser)
```

Urutannya: `JWTMiddleware` jalan dulu (siapa kamu?), lalu `RequireRole` (boleh atau tidak?), baru handler.

```anim
{
  "title": "Dua penjaga berurutan: JWTMiddleware, lalu RequireRole",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request"},
    {"id": "jwt", "label": "1. JWTMiddleware", "sub": "cek token"},
    {"id": "role", "label": "2. RequireRole", "sub": "`\"admin\"`"},
    {"id": "h", "label": "`deleteUser`"}
  ],
  "edges": [
    {"from": "req", "to": "jwt"},
    {"from": "jwt", "to": "role"},
    {"from": "role", "to": "h"}
  ],
  "steps": [
    {"nodes": ["req"], "edges": ["req>jwt"], "token": {"edge": "req>jwt", "label": "request"}, "text": "Request masuk dan bertemu penjaga pertama, `JWTMiddleware`."},
    {"nodes": ["jwt"], "text": "`JWTMiddleware` mengambil token dari header lalu memverifikasinya; kalau tidak ada atau tidak valid, jawabannya `401`."},
    {"nodes": ["jwt"], "edges": ["jwt>role"], "token": {"edge": "jwt>role", "label": "claims"}, "text": "Token valid: claims dititipkan dengan `c.Set`, lalu `c.Next()` meneruskan request ke `RequireRole(\"admin\")`."},
    {"nodes": ["role"], "text": "`RequireRole` membaca role dari claims; kalau bukan `admin`, jawabannya `403`."},
    {"nodes": ["h"], "edges": ["role>h"], "token": {"edge": "role>h", "label": "request"}, "text": "Lolos dua penjaga, request sampai di handler `deleteUser`."}
  ]
}
```

Hasil percobaan dengan `httptest`:

| Request | Status | Body |
| --- | --- | --- |
| `DELETE /api/users/7` tanpa token | `401` | `{"error":"unauthorized"}` |
| `DELETE /api/users/7` token role `user` | `403` | `{"error":"forbidden"}` |
| `DELETE /api/users/7` token role `admin` | `200` | `deleted 7` |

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
- **Claims di goroutine.** Kalau handler menjalankan goroutine yang butuh data request, ambil claims dulu (`claims := GetClaims(c)`) atau pakai `c.Copy()`. Jangan kirim `c` aslinya ke goroutine, karena Gin memakai ulang `*gin.Context` setelah request selesai.
