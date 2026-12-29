Template siap salin untuk JWT dengan `github.com/golang-jwt/jwt/v5` dan Gin. Isinya merangkum bab [Setup & Membuat Token](#/jwt/membuat-token), [Verifikasi Token](#/jwt/verifikasi), dan [Middleware](#/jwt/middleware) menjadi tiga file yang tinggal disalin.

| Kebutuhan | Bagian template |
| --- | --- |
| Menyiapkan secret dan pengaturan token | 1. Secret dan pengaturan |
| Menentukan data di dalam token | 2. Claims |
| Membuat token saat login | 3. Membuat token |
| Mengecek token dari client | 4. Verifikasi token |
| Melindungi route yang butuh login | 5. Middleware |
| Membatasi route untuk role tertentu | 6. Cek role |

Letak file-nya:

```text
internal/
  auth/
    jwt.go                    ← bagian 1–4
  config/
    jwt.go                    ← membuat *auth.JWT dari config
  delivery/http/middleware/
    jwt_middleware.go         ← bagian 5–6
```

Alurnya:

```anim
{
  "title": "Alur template JWT: buat token saat login, cek di setiap request",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "login", "label": "login"},
    {"id": "mw", "label": "`NewJWT`"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "login", "label": "login"},
    {"id": "create", "from": "login", "to": "login", "label": "`jwt.Create(userID, role)`"},
    {"id": "tok", "from": "login", "to": "client", "label": "token", "dashed": true},
    {"from": "client", "to": "mw", "label": "`Bearer <token>`"},
    {"from": "mw", "to": "h", "label": "valid"},
    {"id": "r401", "from": "mw", "to": "client", "label": "401 Unauthorized", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client", "login"], "edges": ["client>login"], "token": {"edge": "client>login", "label": "login"}, "text": "Login berhasil: password user sudah dicek benar."},
    {"nodes": ["login"], "edges": ["create"], "text": "Login membuat token dengan `jwt.Create(userID, role)`."},
    {"nodes": ["client"], "edges": ["tok"], "token": {"edge": "tok", "label": "token"}, "text": "Token dikirim ke client."},
    {"nodes": ["mw"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "token"}, "text": "Request berikutnya membawa header `Authorization: Bearer <token>` dan melewati `NewJWT`."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "claims"}, "text": "Token valid: claims dititipkan dengan `c.Set(\"claims\", claims)`, lalu handler mengambil user dengan `GetClaims`."},
    {"nodes": ["client"], "edges": ["r401"], "token": {"edge": "r401", "label": "401"}, "text": "Token tidak ada atau tidak valid: jawabannya `401 Unauthorized`."}
  ]
}
```

## Cara memakai template

1. Install library: `go get github.com/golang-jwt/jwt/v5`.
2. Buat secret dan simpan di environment variable (bagian 1).
3. Salin tiga file dari **Kode lengkap**.
4. Di login, buat token dengan `Create` (lihat **Pemakaian**).
5. Pasang `NewJWT` di `router.Group(...)` yang butuh login, lalu ambil user di handler dengan `GetClaims`.

## 1. Secret dan pengaturan

Buat secret acak, lalu simpan di environment variable:

```bash
openssl rand -base64 32                 # buat secret acak 32 byte
export JWT_SECRET='hasil-perintah-di-atas'
```

Pengaturan lain ditaruh di `config.json`:

```json
"jwt": {
  "issuer": "golang-clean-architecture",
  "audience": "golang-clean-architecture-api",
  "ttl": "15m"
}
```

Semuanya dibaca sekali saat aplikasi start, lewat `auth.New`:

```go
func New(secret, issuer, audience string, ttl time.Duration) (*JWT, error) {
	if len(secret) < 32 {
		return nil, errors.New("jwt secret kosong atau kurang dari 32 byte")
	}
	return &JWT{secret: []byte(secret), issuer: issuer, audience: audience, ttl: ttl}, nil
}
```

**Penjelasan singkat:**

- Secret **tidak** ditaruh di `config.json`, karena file itu ikut masuk git. Siapa pun yang tahu secret bisa membuat token untuk user mana pun.
- Secret kurang dari 32 byte ditolak. Aplikasi lebih baik gagal saat start daripada jalan dengan secret lemah.
- `issuer` dan `audience` dicek lagi saat verifikasi, supaya token dari sistem lain tidak ikut diterima.
- `ttl` adalah umur token. `"15m"` = 15 menit.

**Nama dari luar potongan ini:**

- `JWT`: struct di `auth/jwt.go` yang menyimpan secret, issuer, audience, dan ttl.

## 2. Claims

```go
type Claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}
```

- `jwt.RegisteredClaims` sudah berisi claim standar: `sub`, `exp`, `iat`, `jti`, dan lainnya.
- `Role` adalah tambahan milikmu. Tambahkan field lain kalau perlu, tapi ingat: **isi token bisa dibaca siapa saja**, jadi jangan masukkan password atau data pribadi.

## 3. Membuat token

```go
func (j *JWT) Create(userID, role string) (string, error) {
	now := time.Now()
	claims := Claims{
		Role: role,
		RegisteredClaims: jwt.RegisteredClaims{
			Subject:   userID,
			Issuer:    j.issuer,
			Audience:  jwt.ClaimStrings{j.audience},
			IssuedAt:  jwt.NewNumericDate(now),
			NotBefore: jwt.NewNumericDate(now),
			ExpiresAt: jwt.NewNumericDate(now.Add(j.ttl)),
			ID:        uuid.NewString(),
		},
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString(j.secret)
}
```

**Penjelasan singkat:**

- `Subject` berisi ID user. Inilah yang nanti dibaca handler untuk tahu siapa yang login.
- `ExpiresAt` = sekarang + `ttl`. Setelah itu token ditolak.
- `ID` (`jti`) adalah ID unik token. Dipakai kalau nanti butuh logout dengan denylist (bab [Logout & Mencabut Token](#/jwt/logout-revoke)).
- `jwt.NewWithClaims(...)` membuat token, `SignedString(j.secret)` menandatanganinya. Secret harus `[]byte`, bukan `string`.

**Nama dari luar potongan ini:**

- `uuid.NewString()`: dari `github.com/google/uuid` (sudah ada di project), membuat ID acak.
- `j.issuer`, `j.audience`, `j.ttl`, `j.secret`: isi struct `JWT` dari bagian 1.

## 4. Verifikasi token

```go
func (j *JWT) Parse(tokenString string) (*Claims, error) {
	claims := &Claims{}
	_, err := jwt.ParseWithClaims(tokenString, claims,
		func(*jwt.Token) (any, error) { return j.secret, nil },
		jwt.WithValidMethods([]string{"HS256"}),
		jwt.WithIssuer(j.issuer),
		jwt.WithAudience(j.audience),
		jwt.WithExpirationRequired(),
		jwt.WithLeeway(30*time.Second),
	)
	if err != nil {
		return nil, err
	}
	return claims, nil
}
```

**Penjelasan singkat:**

- Kalau `err == nil`, token asli, belum diubah, dan belum kadaluarsa. Isinya sudah ada di `claims`.
- `func(*jwt.Token) (any, error)` memberikan kunci untuk mengecek tanda tangan. Karena kuncinya cuma satu, cukup `return j.secret, nil`.
- `WithValidMethods` **wajib**: hanya menerima HS256, jadi token dengan `alg: none` atau algoritma lain ditolak.
- `WithExpirationRequired` menolak token tanpa `exp`, yang kalau diterima akan berlaku selamanya.
- `WithLeeway` memberi toleransi 30 detik kalau jam antar server sedikit berbeda.

Cara membedakan jenis error (misalnya kadaluarsa atau palsu) ada di bab [Verifikasi Token](#/jwt/verifikasi).

## 5. Middleware

```go
func NewJWT(j *auth.JWT) gin.HandlerFunc {
	return func(c *gin.Context) {
		tokenString, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		if !ok || tokenString == "" {
			c.Header("WWW-Authenticate", "Bearer")
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"errors": "Unauthorized"})
			return
		}

		claims, err := j.Parse(tokenString)
		if err != nil {
			c.Header("WWW-Authenticate", `Bearer error="invalid_token"`)
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"errors": "Unauthorized"})
			return
		}

		c.Set("claims", claims)
		c.Next()
	}
}

func GetClaims(c *gin.Context) *auth.Claims {
	return c.MustGet("claims").(*auth.Claims)
}
```

**Penjelasan singkat:**

- `c.GetHeader("Authorization")` membaca header. `strings.CutPrefix` membuang awalan `"Bearer "`. Kalau awalannya tidak ada, `ok` bernilai `false`.
- Token tidak ada atau tidak valid → `401 Unauthorized`. Header `WWW-Authenticate` memberi tahu client bahwa server mengharapkan token `Bearer`. `c.Header(...)` dipanggil **sebelum** `AbortWithStatusJSON`, karena `AbortWithStatusJSON` langsung menulis response.
- Handler Gin tidak mengembalikan error. Middleware menulis response sendiri dengan `c.AbortWithStatusJSON(...)`, dengan body `{"errors":"Unauthorized"}`, format error yang sama dengan bagian lain API.
- `return` setelah `Abort...` **wajib**. `c.Abort()` hanya menghentikan handler berikutnya, bukan fungsi yang sedang jalan. Tanpa `return`, sisa fungsi tetap jalan (misalnya `j.Parse` dipanggil dengan token kosong).
- Token valid → claims dititipkan dengan `c.Set("claims", claims)`, lalu `c.Next()` meneruskan ke handler.
- Di handler, `GetClaims(c).Subject` berisi ID user yang login. `c.MustGet` panic kalau key `"claims"` tidak ada, jadi `GetClaims` hanya dipakai di route yang dipasangi `NewJWT`.

## 6. Cek role

```go
func RequireRole(role string) gin.HandlerFunc {
	return func(c *gin.Context) {
		if GetClaims(c).Role != role {
			c.AbortWithStatusJSON(http.StatusForbidden, gin.H{"errors": "Forbidden"})
			return
		}
		c.Next()
	}
}
```

- Dipasang **setelah** `NewJWT`, karena butuh claims yang sudah dititipkan. Kalau lupa memasang `NewJWT`, `MustGet` panic dengan pesan `key claims does not exist`; `gin.Recovery()` menangkapnya dan membalas `500` dengan body kosong.
- Role tidak cocok → `403 Forbidden`: user sudah login, tapi tidak boleh.

## Pemakaian

**Membuat `*auth.JWT` dari config** (`internal/config/jwt.go`, ada di Kode lengkap), lalu menyambungkannya di `internal/config/app.go`:

```go
jwtAuth := NewJWT(config.Config)
authMiddleware := middleware.NewJWT(jwtAuth) // menggantikan middleware.NewAuth(userUseCase)
```

`UserUseCase` juga butuh `jwtAuth`, misalnya sebagai field `JWT *auth.JWT`.

**Login: buat token** setelah password dicek benar:

```go
token, err := c.JWT.Create(user.ID, "user") // role: ambil dari data user kalau ada
if err != nil {
	c.Log.Warnf("Failed create token : %+v", err)
	return nil, model.ErrInternalServerError
}
return &model.UserResponse{ID: user.ID, Name: user.Name, Token: token}, nil
```

**Error dari usecase.** Gin tidak punya error HTTP siap pakai (misalnya "401 Unauthorized" sebagai nilai error) dan tidak punya pengaturan error handler pusat. Kalau project Gin-mu belum punya, buat error yang membawa status HTTP (`internal/model/error.go`):

```go
// HTTPError membawa status HTTP dari usecase ke error handler.
type HTTPError struct {
	Code    int
	Message string
}

func (e *HTTPError) Error() string { return e.Message }

var (
	ErrBadRequest          = &HTTPError{http.StatusBadRequest, http.StatusText(http.StatusBadRequest)}
	ErrUnauthorized        = &HTTPError{http.StatusUnauthorized, http.StatusText(http.StatusUnauthorized)}
	ErrInternalServerError = &HTTPError{http.StatusInternalServerError, http.StatusText(http.StatusInternalServerError)}
)
```

Lalu error handler sebagai middleware. Ia menjalankan handler dulu dengan `c.Next()`, lalu membaca `c.Errors`:

```go
// NewErrorHandler membalas error yang dicatat handler lewat c.Error(err).
func NewErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // jalankan handler dulu
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}
		err := c.Errors.Last().Err
		code := http.StatusInternalServerError
		var httpErr *model.HTTPError
		if errors.As(err, &httpErr) {
			code = httpErr.Code
		}
		c.JSON(code, gin.H{"errors": err.Error()})
	}
}
```

Controller cukup mencatat error dengan `ctx.Error(err)` lalu `return`:

```go
func (c *UserController) Login(ctx *gin.Context) {
	request := new(model.LoginUserRequest)
	if err := ctx.ShouldBindJSON(request); err != nil {
		_ = ctx.Error(model.ErrBadRequest)
		return
	}
	response, err := c.UseCase.Login(ctx.Request.Context(), request)
	if err != nil {
		_ = ctx.Error(err) // NewErrorHandler yang membalas
		return
	}
	ctx.JSON(http.StatusOK, model.WebResponse[*model.UserResponse]{Data: response})
}
```

- `ctx.Request.Context()` adalah context milik request, jadi query ke database ikut batal kalau client memutus koneksi.
- `ShouldBindJSON` sekaligus menjalankan validasi dari tag `binding:"..."` (bukan `validate:"..."`).
- Hasilnya: password salah → `401 {"errors":"Unauthorized"}`, body tidak lengkap → `400 {"errors":"Bad Request"}`.

**Route:** login tanpa middleware, sisanya di group yang dilindungi:

```go
router := gin.New()
router.Use(gin.Recovery(), middleware.NewErrorHandler())

router.POST("/api/users/_login", userController.Login) // belum punya token
api := router.Group("/api", authMiddleware)
api.GET("/users/_current", userController.Current)
api.DELETE("/admin/users/:id", middleware.RequireRole("admin"), adminController.Delete)
```

`router.Group("/api", authMiddleware)` memasang `NewJWT` di semua route di bawah `/api` yang didaftarkan lewat `api`. Route login didaftarkan langsung di `router`, jadi tidak ikut.

**Handler: ambil user yang login.** Di project ini, handler yang sekarang memakai `middleware.GetUser(ctx).ID` diganti menjadi:

```go
claims := middleware.GetClaims(ctx)
userID := claims.Subject
```

## Kode lengkap

### `internal/auth/jwt.go`

```go
// Claims adalah data yang disimpan di dalam token.
type Claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}

// JWT menyimpan pengaturan token. Dibuat sekali saat aplikasi start.
type JWT struct {
	secret   []byte
	issuer   string
	audience string
	ttl      time.Duration
}

// New membuat JWT. Secret wajib minimal 32 byte.
func New(secret, issuer, audience string, ttl time.Duration) (*JWT, error) {
	if len(secret) < 32 {
		return nil, errors.New("jwt secret kosong atau kurang dari 32 byte")
	}
	return &JWT{secret: []byte(secret), issuer: issuer, audience: audience, ttl: ttl}, nil
}

// Create membuat access token untuk satu user.
func (j *JWT) Create(userID, role string) (string, error) {
	now := time.Now()
	claims := Claims{
		Role: role,
		RegisteredClaims: jwt.RegisteredClaims{
			Subject:   userID,                             // sub: siapa pemilik token
			Issuer:    j.issuer,                           // iss: siapa yang membuat token
			Audience:  jwt.ClaimStrings{j.audience},       // aud: token ini untuk siapa
			IssuedAt:  jwt.NewNumericDate(now),            // iat: kapan dibuat
			NotBefore: jwt.NewNumericDate(now),            // nbf: mulai berlaku
			ExpiresAt: jwt.NewNumericDate(now.Add(j.ttl)), // exp: kapan kadaluarsa
			ID:        uuid.NewString(),                   // jti: ID unik, untuk logout
		},
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString(j.secret)
}

// Parse memverifikasi token. Kalau valid, hasilnya claims; kalau tidak, error.
func (j *JWT) Parse(tokenString string) (*Claims, error) {
	claims := &Claims{}
	_, err := jwt.ParseWithClaims(tokenString, claims,
		func(*jwt.Token) (any, error) { return j.secret, nil },
		jwt.WithValidMethods([]string{"HS256"}), // tolak algoritma lain, termasuk "none"
		jwt.WithIssuer(j.issuer),
		jwt.WithAudience(j.audience),
		jwt.WithExpirationRequired(),   // tolak token tanpa exp
		jwt.WithLeeway(30*time.Second), // toleransi selisih jam antar server
	)
	if err != nil {
		return nil, err
	}
	return claims, nil
}
```

### `internal/delivery/http/middleware/jwt_middleware.go`

```go
// NewJWT mengecek access token di header "Authorization: Bearer <token>".
func NewJWT(j *auth.JWT) gin.HandlerFunc {
	return func(c *gin.Context) {
		tokenString, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		if !ok || tokenString == "" {
			c.Header("WWW-Authenticate", "Bearer")
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"errors": "Unauthorized"}) // 401: tidak ada token
			return
		}

		claims, err := j.Parse(tokenString)
		if err != nil {
			c.Header("WWW-Authenticate", `Bearer error="invalid_token"`)
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"errors": "Unauthorized"}) // 401: token palsu, rusak, atau kadaluarsa
			return
		}

		c.Set("claims", claims) // titipkan untuk handler berikutnya
		c.Next()
	}
}

// GetClaims mengambil claims yang dititipkan NewJWT.
func GetClaims(c *gin.Context) *auth.Claims {
	return c.MustGet("claims").(*auth.Claims)
}

// RequireRole dipasang setelah NewJWT. Menolak kalau role-nya tidak cocok.
func RequireRole(role string) gin.HandlerFunc {
	return func(c *gin.Context) {
		if GetClaims(c).Role != role {
			c.AbortWithStatusJSON(http.StatusForbidden, gin.H{"errors": "Forbidden"}) // 403: login, tapi tidak boleh
			return
		}
		c.Next()
	}
}
```

### `internal/config/jwt.go`

```go
func NewJWT(viper *viper.Viper) *auth.JWT {
	j, err := auth.New(
		os.Getenv("JWT_SECRET"), // secret dari environment, bukan dari config.json
		viper.GetString("jwt.issuer"),
		viper.GetString("jwt.audience"),
		viper.GetDuration("jwt.ttl"),
	)
	if err != nil {
		panic(err) // lebih baik gagal saat start daripada jalan tanpa secret
	}
	return j
}
```

## Hasil percobaan

Diuji dengan Gin v1.12.0 dan golang-jwt v5.4.0 lewat `httptest` (`router.ServeHTTP`). Middleware membalas `{"errors": ...}` sendiri, login lewat `NewErrorHandler`:

| Percobaan | Status | Body |
| --- | --- | --- |
| login (route tanpa middleware) | 200 | dari handler |
| tanpa header `Authorization` | **401** | `{"errors":"Unauthorized"}` |
| token tanpa awalan `Bearer ` | **401** | `{"errors":"Unauthorized"}` |
| token valid | 200 | `Hello user-1` |
| token kadaluarsa | **401** | `{"errors":"Unauthorized"}` |
| payload diubah (`role` user → admin) | **401** | `{"errors":"Unauthorized"}` |
| token dengan `alg: none` | **401** | `{"errors":"Unauthorized"}` |
| user biasa ke route admin | **403** | `{"errors":"Forbidden"}` |
| admin ke route admin | 200 | dari handler |
| `RequireRole` tanpa `NewJWT` | **500** | kosong (panic `MustGet` ditangkap `gin.Recovery()`) |
| secret kurang dari 32 byte | aplikasi gagal start | `jwt secret kosong atau kurang dari 32 byte` |

Token dari sistem lain (secret berbeda atau `audience` berbeda) dan token tanpa `exp` juga ditolak oleh `Parse`. Setiap `401` dari `NewJWT` membawa header `WWW-Authenticate`: `Bearer` kalau token tidak ada, `Bearer error="invalid_token"` kalau token ditolak.

## Cek dengan curl

```bash
# 1. login, ambil token dari response
curl -s -X POST localhost:3000/api/users/_login \
  -H 'Content-Type: application/json' -d '{"id":"budi","password":"rahasia"}'

# 2. pakai token
TOKEN='eyJhbGciOiJIUzI1NiIs...'
curl -s localhost:3000/api/users/_current -H "Authorization: Bearer $TOKEN"

# 3. tanpa token: harus 401
curl -s -i localhost:3000/api/users/_current
```

Untuk melihat isi token, decode bagian tengahnya di terminal sendiri:

```bash
echo "$TOKEN" | cut -d. -f2 | tr '_-' '/+' | base64 -d 2>/dev/null; echo
# {"role":"user","iss":"golang-clean-architecture","sub":"budi","aud":["golang-clean-architecture-api"],"exp":...,"jti":"..."}
```

Isinya memang bisa dibaca siapa saja; yang tidak bisa adalah **mengubahnya** tanpa secret. Jangan tempel token production ke situs decoder online, karena token itu sama dengan kunci login.

## Kalau butuh lebih

| Kebutuhan | Dibahas di |
| --- | --- |
| User tidak perlu login ulang setiap 15 menit | [Access Token & Refresh Token](#/jwt/refresh-token) |
| Logout yang langsung berlaku | [Logout & Mencabut Token](#/jwt/logout-revoke) |
| Banyak service memverifikasi token (RS256), ganti kunci | [Algoritma & Kunci](#/jwt/algoritma-kunci) |
| Menyimpan token di browser dengan aman | [Menyimpan Token di Client](#/jwt/penyimpanan-client) |

## Checklist

- `JWT_SECRET` diambil dari environment, minimal 32 byte, dan tidak masuk git?
- Umur access token pendek (5–15 menit)?
- `Parse` memakai `WithValidMethods`, `WithIssuer`, `WithAudience`, dan `WithExpirationRequired`?
- Route login dan register **tidak** dipasangi `NewJWT`?
- Token tidak berisi password atau data pribadi?
- Token tidak ditulis lengkap di log, dan tidak dikirim lewat query string?
