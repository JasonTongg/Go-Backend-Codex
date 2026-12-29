Di bab sebelumnya ada dilema. Token yang umurnya panjang berbahaya kalau bocor. Tapi token yang umurnya pendek membuat user harus login ulang terus. Solusinya, hampir semua sistem JWT memakai **dua token** dengan tugas berbeda:

- **Access token**: JWT yang dikirim di setiap request API. Umurnya pendek.
- **Refresh token**: token khusus untuk meminta access token baru saat yang lama kadaluarsa. Umurnya panjang.

Analoginya seperti gelang pengunjung di taman bermain. Gelang harian (access token) dicek di setiap wahana, dan cepat habis. Kartu member (refresh token) hanya ditunjukkan di loket untuk mendapatkan gelang baru, dan loket bisa memblokir kartu itu kapan saja.

| | Access token | Refresh token |
| --- | --- | --- |
| Bentuk | JWT | string acak (*opaque*), bukan JWT |
| Umur | 5–15 menit | 7–30 hari |
| Dikirim ke | setiap request API | hanya `POST /auth/refresh` |
| Disimpan di server? | tidak | ya, di Redis atau database |
| Bisa dicabut? | tidak (tunggu kadaluarsa) | ya, cukup hapus dari Redis |

*Opaque* artinya string acak yang tidak punya isi atau arti apa-apa. Server harus mencarinya di Redis untuk tahu milik siapa.

Kenapa kombinasi ini bagus:

- Access token pendek membatasi kerusakan kalau token bocor: paling lama berlaku 15 menit.
- Refresh token disimpan di server, jadi server bisa mencabutnya kapan saja.
- Hasilnya, user tidak perlu login ulang setiap 15 menit, dan server tetap memegang kendali.

## Membuat refresh token

Refresh token cukup berupa 32 byte acak yang diubah menjadi teks. Fungsi kedua membuat **hash** dari token, yaitu "sidik jari" token yang tidak bisa dibalik ke token aslinya:

```go
func NewRefreshToken() (string, error) {
	b := make([]byte, 32)
	if _, err := rand.Read(b); err != nil { // crypto/rand, bukan math/rand
		return "", err
	}
	return base64.RawURLEncoding.EncodeToString(b), nil
}

func hashToken(token string) string {
	sum := sha256.Sum256([]byte(token))
	return hex.EncodeToString(sum[:])
}
```

Pakai `crypto/rand`, bukan `math/rand`. `math/rand` tidak cukup acak untuk keamanan dan hasilnya bisa ditebak.

Yang disimpan di Redis adalah **hash** token, bukan token aslinya. Kalau isi Redis bocor, hash itu tidak bisa dipakai untuk login. Mirip password yang disimpan dalam bentuk hash di database.

```go
const refreshTTL = 30 * 24 * time.Hour

func saveRefreshToken(ctx context.Context, rdb *redis.Client, token, userID string) error {
	return rdb.Set(ctx, "refresh:"+hashToken(token), userID, refreshTTL).Err()
}
```

Key-nya `refresh:<hash>`, isinya ID user, dan otomatis terhapus setelah 30 hari (TTL, yaitu umur key di Redis).

## Login mengembalikan dua token

Setelah password dicek benar, server membuat dua token sekaligus dan menyimpan refresh token-nya:

```go
// setelah password dicek; err di setiap langkah tetap harus dicek
access, err := CreateAccessToken(user.ID, user.Role, secret)
refresh, err := NewRefreshToken()
err = saveRefreshToken(ctx, rdb, refresh, user.ID)
```

Contoh jawaban server ke client (`expires_in: 900` artinya access token berlaku 900 detik, yaitu 15 menit):

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "q8Zr0b3m1T9xQv7kz6YH2u4N0pLw8sAe5fJc1RtVgXo",
  "token_type": "Bearer",
  "expires_in": 900
}
```

## Endpoint refresh dengan rotasi

Endpoint ini dipanggil client saat access token kadaluarsa. Client mengirim refresh token, server membalas dengan pasangan token baru.

Setiap kali refresh token dipakai, token itu langsung dihapus dan diganti yang baru. Ini disebut **rotasi** (*rotation*). Jadi satu refresh token hanya bisa dipakai **satu kali**.

```go
var ErrInvalidRefreshToken = errors.New("refresh token tidak valid")

func Refresh(ctx context.Context, rdb *redis.Client, secret []byte, oldToken string) (string, string, error) {
	// 1. ambil sekaligus hapus refresh token lama (atomic: tidak bisa dipakai dua kali)
	userID, err := rdb.GetDel(ctx, "refresh:"+hashToken(oldToken)).Result()
	if errors.Is(err, redis.Nil) {
		return "", "", ErrInvalidRefreshToken // sudah dipakai, dicabut, atau kadaluarsa
	}
	if err != nil {
		return "", "", err
	}

	// 2. ambil data user terbaru: role yang berubah dan akun yang diblokir ikut berlaku
	user, err := findUser(ctx, userID)
	if err != nil || user.Blocked {
		return "", "", ErrInvalidRefreshToken
	}

	// 3. buat pasangan token baru
	newRefresh, err := NewRefreshToken()
	if err != nil {
		return "", "", err
	}
	if err := saveRefreshToken(ctx, rdb, newRefresh, user.ID); err != nil {
		return "", "", err
	}
	newAccess, err := CreateAccessToken(user.ID, user.Role, secret)
	if err != nil {
		return "", "", err
	}
	return newAccess, newRefresh, nil
}
```

Hal penting di kode ini:

- `GetDel` mengambil dan menghapus key dalam **satu langkah** (atomic). Tidak ada celah di antaranya, jadi dua request yang datang bersamaan tidak bisa memakai token yang sama.
- Data user diambil ulang dari database. Jadi kalau role user berubah atau akunnya diblokir, perubahan itu langsung berlaku di token baru.

`GetDel` butuh Redis 6.2 ke atas. Di versi lama, pakai `TxPipelined` berisi `Get` dan `Del`.

```anim
{
  "title": "Refresh dengan rotasi: token lama dipakai sekali, lalu diganti",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "server", "label": "server"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "client", "to": "server", "label": "`POST /auth/refresh`"},
    {"id": "getdel", "from": "server", "to": "redis", "label": "`GETDEL refresh:<hash>`"},
    {"id": "uid", "from": "redis", "to": "server", "label": "ID user", "dashed": true},
    {"from": "server", "to": "db", "label": "`findUser`"},
    {"from": "db", "to": "server", "label": "user", "dashed": true},
    {"id": "save", "from": "server", "to": "redis", "label": "`SET` refresh baru"},
    {"id": "pair", "from": "server", "to": "client", "label": "token baru", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>server"], "token": {"edge": "client>server", "label": "refresh"}, "text": "Access token kadaluarsa: client mengirim refresh token ke endpoint refresh."},
    {"nodes": ["redis"], "edges": ["getdel"], "token": {"edge": "getdel", "label": "hash"}, "text": "Server mengambil sekaligus menghapus `refresh:<hash>` dengan `GetDel`, dalam satu langkah atomic."},
    {"nodes": ["server"], "edges": ["uid"], "token": {"edge": "uid", "label": "ID"}, "text": "Redis mengembalikan ID user; kalau hasilnya `redis.Nil`, token sudah dipakai, dicabut, atau kadaluarsa."},
    {"nodes": ["db"], "edges": ["server>db", "db>server"], "token": {"edge": "db>server", "label": "user"}, "text": "Data user diambil ulang dari database, jadi role yang berubah atau akun yang diblokir langsung berlaku."},
    {"nodes": ["redis"], "edges": ["save"], "token": {"edge": "save", "label": "hash"}, "text": "Server membuat refresh token baru dan menyimpan hash-nya di Redis."},
    {"nodes": ["client"], "edges": ["pair"], "token": {"edge": "pair", "label": "access+refresh"}, "text": "Server membalas dengan pasangan token baru; refresh token lama tidak bisa dipakai lagi."}
  ]
}
```

### Deteksi pemakaian ulang (lanjutan, boleh dilewati dulu)

Karena rotasi, refresh token lama seharusnya tidak pernah dipakai lagi. Kalau token yang sudah dirotasi tiba-tiba muncul lagi, kemungkinan besar token itu **dicuri**: pencuri dan user asli sama-sama memegangnya.

Sistem yang lebih ketat menyimpan ID "keluarga" token. Semua token hasil rotasi dari satu login masuk ke keluarga yang sama. Ketika token lama dari keluarga itu muncul lagi, semua token di keluarga itu dicabut, dan user harus login ulang.

## Alur di client

Begini yang dilakukan client (aplikasi web atau mobile):

1. Panggil API dengan access token.
2. Kalau dapat `401` karena token kadaluarsa, panggil `POST /auth/refresh` dengan refresh token.
3. Simpan pasangan token baru, lalu ulangi request tadi **sekali**.
4. Kalau refresh juga gagal, arahkan user ke halaman login.

```anim
{
  "title": "Alur di client: 401, refresh, lalu ulangi sekali",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "api", "label": "API"}
  ],
  "edges": [
    {"id": "g1", "from": "client", "to": "api", "label": "`GET /api/orders`"},
    {"id": "r401", "from": "api", "to": "client", "label": "401 (kadaluarsa)", "dashed": true},
    {"id": "ref", "from": "client", "to": "api", "label": "`POST /auth/refresh`"},
    {"id": "new", "from": "api", "to": "client", "label": "token baru", "dashed": true},
    {"id": "g2", "from": "client", "to": "api", "label": "`GET /api/orders`"},
    {"id": "login", "from": "client", "to": "client", "label": "refresh gagal: halaman login"}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["g1"], "token": {"edge": "g1", "label": "access token"}, "text": "Client memanggil API dengan access token."},
    {"nodes": ["client"], "edges": ["r401"], "token": {"edge": "r401", "label": "401"}, "text": "Access token kadaluarsa, jadi API menjawab `401`."},
    {"nodes": ["api"], "edges": ["ref"], "token": {"edge": "ref", "label": "refresh token"}, "text": "Client memanggil `POST /auth/refresh` dengan refresh token."},
    {"nodes": ["client"], "edges": ["new"], "token": {"edge": "new", "label": "token baru"}, "text": "Client menyimpan pasangan token baru."},
    {"nodes": ["api"], "edges": ["g2"], "token": {"edge": "g2", "label": "access token"}, "text": "Client mengulangi request tadi **sekali**."},
    {"nodes": ["client"], "edges": ["login"], "text": "Kalau refresh juga gagal, arahkan user ke halaman login."}
  ]
}
```

**Jebakan:** kalau beberapa request gagal bersamaan, cukup **satu** yang memanggil refresh. Request lain menunggu hasilnya. Kalau semuanya memanggil refresh, rotasi membuat refresh kedua gagal, karena tokennya sudah dihapus oleh refresh pertama.
