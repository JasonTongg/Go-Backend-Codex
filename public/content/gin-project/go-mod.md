**Kegunaan:** daftar library yang dipakai project ini beserta versinya. Baris pertama, `module toko`, adalah nama module, jadi package di dalam project di-import dengan awalan itu, misalnya `toko/internal/service`.

Blok `require` pertama berisi library yang di-import langsung oleh kode:

| Library | Untuk apa | Mulai dipakai di langkah |
|---|---|---|
| `gin-gonic/gin` | router, middleware, binding | 2 |
| `go-playground/validator/v10` | aturan di tag `binding` | 5 |
| `gorm.io/gorm`, `gorm.io/driver/postgres` | PostgreSQL | 9 |
| `pressly/goose/v3` | menjalankan file migration | 10 |
| `spf13/viper` | membaca `config.yaml` dan env | 14 |
| `redis/go-redis/v9` | cache produk, refresh token | 16 |
| `golang.org/x/sync` | `singleflight`: banyak request bersamaan cukup satu query | 20 |
| `gin-contrib/cors` | CORS | 27 |
| `go-redis/redis_rate/v10` | rate limit | 28 |
| `golang.org/x/crypto` | bcrypt untuk password | 29 |
| `golang-jwt/jwt/v5` | access token | 32 |
| `google/wire` | merakit semua objek | 44 |
| `alicebob/miniredis/v2` | Redis palsu di memori, hanya untuk test | 48 |
| `go-playground/universal-translator`, `locales` | pesan error bahasa Inggris dan Indonesia | 50 |

Blok kedua (`// indirect`) adalah library yang dibutuhkan library di atas. File ini dan `go.sum` (tidak ditampilkan, isinya hash untuk memastikan library tidak berubah) dibuat oleh `go get` dan `go mod tidy`, jadi jangan diubah dengan tangan.

**Di slide:** dibuat di langkah 1, lalu bertambah setiap kali ada library baru ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
module toko

go 1.26.0

require (
	github.com/alicebob/miniredis/v2 v2.41.0
	github.com/gin-contrib/cors v1.7.9
	github.com/gin-gonic/gin v1.12.0
	github.com/go-playground/locales v0.14.1
	github.com/go-playground/universal-translator v0.18.1
	github.com/go-playground/validator/v10 v10.30.3
	github.com/go-redis/redis_rate/v10 v10.0.1
	github.com/golang-jwt/jwt/v5 v5.4.0
	github.com/google/wire v0.7.0
	github.com/pressly/goose/v3 v3.30.2
	github.com/redis/go-redis/v9 v9.24.1
	github.com/spf13/viper v1.21.0
	golang.org/x/crypto v0.62.0
	golang.org/x/sync v0.25.0
	gorm.io/driver/postgres v1.6.3
	gorm.io/gorm v1.31.2
)

require (
	github.com/bytedance/gopkg v0.1.4 // indirect
	github.com/bytedance/sonic v1.15.2 // indirect
	github.com/bytedance/sonic/loader v0.5.1 // indirect
	github.com/cespare/xxhash/v2 v2.3.0 // indirect
	github.com/cloudwego/base64x v0.1.7 // indirect
	github.com/fsnotify/fsnotify v1.9.0 // indirect
	github.com/gabriel-vasile/mimetype v1.4.13 // indirect
	github.com/gin-contrib/sse v1.1.1 // indirect
	github.com/go-viper/mapstructure/v2 v2.4.0 // indirect
	github.com/goccy/go-json v0.10.6 // indirect
	github.com/goccy/go-yaml v1.19.2 // indirect
	github.com/jackc/pgpassfile v1.0.0 // indirect
	github.com/jackc/pgservicefile v0.0.0-20240606120523-5a60cdf6a761 // indirect
	github.com/jackc/pgx/v5 v5.12.0 // indirect
	github.com/jackc/puddle/v2 v2.2.3 // indirect
	github.com/jinzhu/inflection v1.0.0 // indirect
	github.com/jinzhu/now v1.1.5 // indirect
	github.com/json-iterator/go v1.1.12 // indirect
	github.com/klauspost/cpuid/v2 v2.4.0 // indirect
	github.com/leodido/go-urn v1.4.0 // indirect
	github.com/mattn/go-isatty v0.0.24 // indirect
	github.com/mfridman/interpolate v0.2.0 // indirect
	github.com/modern-go/concurrent v0.0.0-20180306012644-bacd9c7ef1dd // indirect
	github.com/modern-go/reflect2 v1.0.2 // indirect
	github.com/pelletier/go-toml/v2 v2.4.3 // indirect
	github.com/quic-go/qpack v0.6.0 // indirect
	github.com/quic-go/quic-go v0.60.0 // indirect
	github.com/sagikazarmark/locafero v0.11.0 // indirect
	github.com/sourcegraph/conc v0.3.1-0.20240121214520-5f936abd7ae8 // indirect
	github.com/spf13/afero v1.15.0 // indirect
	github.com/spf13/cast v1.10.0 // indirect
	github.com/spf13/pflag v1.0.10 // indirect
	github.com/subosito/gotenv v1.6.0 // indirect
	github.com/twitchyliquid64/golang-asm v0.15.1 // indirect
	github.com/ugorji/go/codec v1.3.1 // indirect
	github.com/yuin/gopher-lua v1.1.1 // indirect
	go.mongodb.org/mongo-driver/v2 v2.8.0 // indirect
	go.uber.org/atomic v1.12.0 // indirect
	go.uber.org/multierr v1.11.0 // indirect
	go.yaml.in/yaml/v3 v3.0.6 // indirect
	golang.org/x/arch v0.29.0 // indirect
	golang.org/x/net v0.65.0 // indirect
	golang.org/x/sys v0.51.0 // indirect
	golang.org/x/text v0.45.0 // indirect
	google.golang.org/protobuf v1.36.12 // indirect
)
```
