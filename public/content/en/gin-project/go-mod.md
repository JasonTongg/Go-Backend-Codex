**What it is for:** the list of libraries this project uses, with their versions. The first line, `module toko`, is the module name, so packages inside the project are imported with that prefix, for example `toko/internal/service`.

The first `require` block holds the libraries the code imports directly:

| Library | What for | First used in step |
|---|---|---|
| `gin-gonic/gin` | router, middleware, binding | 2 |
| `go-playground/validator/v10` | the rules in `binding` tags | 5 |
| `gorm.io/gorm`, `gorm.io/driver/postgres` | PostgreSQL | 9 |
| `pressly/goose/v3` | running migration files | 10 |
| `spf13/viper` | reading `config.yaml` and env vars | 14 |
| `redis/go-redis/v9` | the product cache, refresh tokens | 16 |
| `golang.org/x/sync` | `singleflight`: many simultaneous requests need only one query | 20 |
| `gin-contrib/cors` | CORS | 27 |
| `go-redis/redis_rate/v10` | rate limiting | 28 |
| `golang.org/x/crypto` | bcrypt for passwords | 29 |
| `golang-jwt/jwt/v5` | access tokens | 32 |
| `google/wire` | wiring all the objects together | 44 |
| `alicebob/miniredis/v2` | a fake in-memory Redis, only for tests | 48 |
| `go-playground/universal-translator`, `locales` | error messages in English and Indonesian | 50 |

The second block (`// indirect`) holds the libraries the ones above need. This file and `go.sum` (not shown; it holds hashes that make sure the libraries don't change) are written by `go get` and `go mod tidy`, so don't edit them by hand.

**In the slides:** created in step 1, then extended every time a new library arrived ([Online Shop API: From Zero](#dari-nol--slides)).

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
