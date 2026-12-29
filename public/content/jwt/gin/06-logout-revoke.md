Bab ini menjawab pertanyaan: bagaimana caranya logout, kalau JWT tidak bisa ditarik kembali?

Masalahnya begini. JWT tetap valid sampai waktu `exp`, walaupun user sudah logout, karena server tidak menyimpan daftar token. Server hanya mengecek tanda tangan dan waktu.

Menghapus token di client saja (misalnya di browser) **tidak cukup**. Kalau token itu sempat dicuri, pencuri masih bisa memakainya sampai kadaluarsa.

**Mencabut token** (*revoke*) artinya membuat token yang sebenarnya masih berlaku menjadi ditolak oleh server.

## Pilihan cara mencabut token

Ada beberapa cara, dari yang paling sederhana sampai yang paling ketat:

| Cara | Berlaku | Biaya per request | Kapan dipakai |
| --- | --- | --- | --- |
| Access token pendek + hapus refresh token | paling lama sisa umur access token (≤ 15 menit) | tidak ada | default untuk kebanyakan aplikasi |
| Denylist `jti` di Redis | langsung | 1 cek Redis | logout harus langsung berlaku (bank, admin panel) |
| Versi token per user | langsung untuk semua device user itu | 1 cek Redis | "logout dari semua device", ganti password |
| Allowlist: simpan setiap token | langsung | 1 cek Redis | sama saja dengan session; manfaat JWT hilang |

Penjelasan singkat istilahnya:

- **Denylist**: daftar token yang ditolak, seperti daftar hitam.
- **Allowlist**: kebalikannya, daftar token yang boleh. Semua token di luar daftar ditolak.

Mulai dari cara pertama. Tambahkan denylist hanya kalau logout benar-benar harus langsung berlaku.

## Logout dengan denylist

Saat user logout, lakukan dua hal:

1. Hapus refresh token, supaya tidak bisa dipakai membuat access token baru.
2. Masukkan `jti` (ID unik) access token ke denylist, sampai waktu `exp`-nya habis.

```go
func Logout(ctx context.Context, rdb *redis.Client, claims *Claims, refreshToken string) error {
	// 1. cabut refresh token supaya tidak bisa membuat access token baru
	if err := rdb.Del(ctx, "refresh:"+hashToken(refreshToken)).Err(); err != nil {
		return err
	}

	// 2. tolak access token yang sekarang sampai kadaluarsa
	ttl := time.Until(claims.ExpiresAt.Time)
	if ttl <= 0 {
		return nil // sudah kadaluarsa, tidak perlu disimpan
	}
	return rdb.Set(ctx, "jwt:deny:"+claims.ID, "1", ttl).Err()
}
```

- Yang disimpan cukup `jti` (36 karakter), bukan seluruh token.
- TTL (umur key di Redis) dibuat sama dengan sisa umur token. Setelah token kadaluarsa, key-nya ikut hilang sendiri, jadi denylist tidak pernah membengkak.

Handler Gin yang memanggilnya. Claims diambil dari `JWTMiddleware`, refresh token dari cookie, dan `context.Context` dari `c.Request.Context()`:

```go
func logout(c *gin.Context) {
	refreshToken, _ := c.Cookie("refresh_token")
	if err := Logout(c.Request.Context(), rdb, GetClaims(c), refreshToken); err != nil {
		c.AbortWithStatusJSON(http.StatusInternalServerError, gin.H{"error": "logout gagal"})
		return
	}
	setRefreshCookie(c, "", -1) // hapus cookie di browser
	c.Status(http.StatusNoContent)
}

router.POST("/auth/logout", JWTMiddleware(secret), logout)
```

Route-nya di bawah `/auth`, karena cookie refresh token hanya dikirim ke path `/auth`. Hasil percobaan: logout membalas `204`, key `refresh:<hash>` hilang, key `jwt:deny:<jti>` punya TTL `14m59s`, dan request berikutnya dengan access token yang sama ditolak `401`.

**Nama dari luar potongan ini:**

- `JWTMiddleware`, `GetClaims`: dari bab [Middleware](#/jwt/middleware).
- `setRefreshCookie`: dari bab [Menyimpan Token di Client](#/jwt/penyimpanan-client).
- `hashToken`: dari bab [Access Token & Refresh Token](#/jwt/refresh-token).

Lalu di middleware, setelah token lolos verifikasi, cek apakah `jti`-nya ada di denylist:

```go
claims, err := ParseAccessToken(tokenString, secret)
if err != nil {
	c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"})
	return
}

denied, err := rdb.Exists(c.Request.Context(), "jwt:deny:"+claims.ID).Result()
if err != nil {
	c.AbortWithStatusJSON(http.StatusServiceUnavailable, gin.H{"error": "service unavailable"}) // Redis bermasalah: tolak (fail closed)
	return
}
if denied > 0 {
	c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"}) // token sudah dicabut
	return
}
```

Setiap penolakan memakai `c.AbortWithStatusJSON` **lalu** `return`. Tanpa `Abort`, Gin tetap menjalankan handler berikutnya. Tanpa `return`, sisa kode middleware tetap jalan.

```anim
{
  "title": "Logout dengan denylist: token yang masih berlaku langsung ditolak",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "server", "label": "server"},
    {"id": "redis", "label": "Redis"}
  ],
  "edges": [
    {"id": "logout", "from": "client", "to": "server", "label": "logout"},
    {"id": "del", "from": "server", "to": "redis", "label": "`DEL refresh:<hash>`"},
    {"id": "deny", "from": "server", "to": "redis", "label": "`SET jwt:deny:<jti>`"},
    {"id": "req", "from": "client", "to": "server", "label": "access token yang sama"},
    {"id": "verify", "from": "server", "to": "server", "label": "verifikasi lolos"},
    {"id": "exists", "from": "server", "to": "redis", "label": "`EXISTS jwt:deny:<jti>`"},
    {"id": "one", "from": "redis", "to": "server", "label": "1", "dashed": true},
    {"id": "r401", "from": "server", "to": "client", "label": "401", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["logout"], "token": {"edge": "logout", "label": "logout"}, "text": "User menekan logout."},
    {"nodes": ["redis"], "edges": ["del"], "token": {"edge": "del", "label": "DEL"}, "text": "1. Server menghapus refresh token, supaya tidak bisa dipakai membuat access token baru."},
    {"nodes": ["redis"], "edges": ["deny"], "token": {"edge": "deny", "label": "jti"}, "text": "2. Server memasukkan `jti` access token ke denylist, dengan TTL sama dengan sisa umur token."},
    {"nodes": ["server"], "edges": ["req"], "token": {"edge": "req", "label": "JWT"}, "text": "Access token yang sama dipakai lagi, padahal belum kadaluarsa."},
    {"nodes": ["server"], "edges": ["verify"], "text": "Tanda tangan dan `exp`-nya masih benar, jadi token lolos verifikasi."},
    {"nodes": ["server"], "edges": ["exists", "one"], "token": {"edge": "one", "label": "1"}, "text": "Middleware lalu mengecek denylist: `jti`-nya ada."},
    {"nodes": ["client"], "edges": ["r401"], "token": {"edge": "r401", "label": "401"}, "text": "Token sudah dicabut, jadi jawabannya `401`."}
  ]
}
```

### Kalau Redis mati

Kode di atas bergantung pada Redis. Kalau Redis mati, kamu harus memilih salah satu:

| Pilihan | Artinya | Akibat |
| --- | --- | --- |
| *Fail closed* | tolak semua request | lebih aman, tapi aplikasi tidak bisa dipakai selama Redis mati |
| *Fail open* | izinkan request | aplikasi tetap jalan, tapi token yang sudah dicabut bisa lolos selama Redis mati |

Untuk data sensitif, pilih fail closed. Contoh kode di atas memakai fail closed (membalas `503 Service Unavailable`).

## Logout dari semua device

Kadang user ingin keluar dari **semua** device sekaligus, misalnya setelah HP-nya hilang, atau setelah ganti password. Denylist per token tidak praktis untuk ini, karena kita tidak tahu `jti` semua token di semua device.

Caranya: simpan **nomor versi token** per user di Redis, dan masukkan nomor itu ke claim, misalnya `tv`. Saat logout semua device, naikkan nomor versinya. Semua token lama masih membawa nomor versi lama, jadi langsung ditolak.

```go
type Claims struct {
	Role         string `json:"role"`
	TokenVersion int64  `json:"tv"`
	jwt.RegisteredClaims
}

// saat membuat token
tv, _ := rdb.Get(ctx, "user:"+userID+":tv").Int64() // belum ada = 0

// logout semua device atau ganti password: naikkan versinya
rdb.Incr(ctx, "user:"+userID+":tv")

// di middleware: token dengan versi lama ditolak
current, _ := rdb.Get(c.Request.Context(), "user:"+claims.Subject+":tv").Int64()
if claims.TokenVersion != current {
	c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"})
	return
}
```

Contohnya: versi user sekarang `3`. Semua token di HP dan laptop membawa `tv: 3`. User menekan "logout dari semua device", versinya naik menjadi `4`. Token dengan `tv: 3` sekarang tidak cocok lagi dan ditolak.

```anim
{
  "title": "Logout dari semua device: naikkan versi token",
  "layout": "sequence",
  "nodes": [
    {"id": "hp", "label": "HP", "sub": "`tv: 3`"},
    {"id": "laptop", "label": "laptop", "sub": "`tv: 3`"},
    {"id": "server", "label": "server"},
    {"id": "redis", "label": "Redis", "sub": "`user:<id>:tv`"}
  ],
  "edges": [
    {"id": "all", "from": "laptop", "to": "server", "label": "logout semua device"},
    {"id": "incr", "from": "server", "to": "redis", "label": "`INCR`"},
    {"id": "req", "from": "hp", "to": "server", "label": "token lama"},
    {"id": "get", "from": "server", "to": "redis", "label": "`GET`"},
    {"id": "four", "from": "redis", "to": "server", "label": "4", "dashed": true},
    {"id": "r401", "from": "server", "to": "hp", "label": "401", "dashed": true}
  ],
  "steps": [
    {"nodes": ["hp", "laptop", "redis"], "text": "Versi user sekarang 3; semua token di HP dan laptop membawa `tv: 3`."},
    {"nodes": ["laptop"], "edges": ["all"], "token": {"edge": "all", "label": "logout"}, "text": "User menekan \"logout dari semua device\"."},
    {"nodes": ["redis"], "edges": ["incr"], "token": {"edge": "incr", "label": "3 → 4"}, "text": "Server menaikkan versinya dengan `Incr`, menjadi 4."},
    {"nodes": ["hp"], "edges": ["req"], "token": {"edge": "req", "label": "tv: 3"}, "text": "HP mengirim request dengan token lama yang masih membawa `tv: 3`."},
    {"nodes": ["server"], "edges": ["get", "four"], "token": {"edge": "four", "label": "4"}, "text": "Middleware membaca versi user sekarang dari Redis: 4."},
    {"nodes": ["hp"], "edges": ["r401"], "token": {"edge": "r401", "label": "401"}, "text": "`tv: 3` tidak cocok lagi, jadi token ditolak."}
  ]
}
```

Jangan lupa, refresh token milik user itu juga harus dihapus. Caranya, simpan semua hash refresh token user dalam satu Set Redis, misalnya `user:<id>:refresh`, lalu hapus semuanya.

## Kapan harus mencabut token

- User menekan logout.
- User mengganti password atau email.
- Admin memblokir akun.
- Ada tanda token dicuri, misalnya refresh token lama dipakai ulang.
