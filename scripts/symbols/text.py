# Explanations for the hover popups of "API Toko Online: Project Jadi" (examples/gin-project, module toko).
# Key = package name + receiver/struct (for methods and fields) + name, as gen.py shows them; builtins are
# builtin.<name>, packages pkg:<import path>. Signatures, parameter names and types come from the type
# checker (symtool), not from here: this file only holds the words, in Indonesian and English.
T = {}


def S(key, id_, en, params=(), results=()):
    T[key] = {"id": id_, "en": en, "p": list(params), "r": list(results)}


CTX_ID, CTX_EN = ("context dari request: kalau client memutus koneksi atau waktu habis, operasi ikut dibatalkan",
                  "the request's context: if the client disconnects or time runs out, the operation is cancelled too")
GIN_C = ("context Gin untuk request ini: dipakai untuk membaca request dan menulis response",
         "the Gin context of this request: used to read the request and write the response")
TX_ID, TX_EN = ("*gorm.DB baru yang membawa kondisi ini; panggil method lain atau baca .Error",
                "a new *gorm.DB carrying this step; chain more calls or read .Error")
ERR_NIL = ("nil kalau berhasil, atau error yang menjelaskan kegagalannya", "nil on success, or an error describing what failed")
VARIADIC_H = ("satu atau lebih handler/middleware, dijalankan berurutan", "one or more handlers/middleware, run in order")
IROUTES = ("route yang terdaftar; biasanya tidak dipakai", "the registered routes; usually ignored")

# ---------------- stdlib ----------------
S("context.Background", "Context kosong paling dasar: tidak punya batas waktu dan tidak pernah dibatalkan. Dipakai sebagai titik awal, misalnya di main sebelum membuat context dengan timeout atau sinyal.",
  "The most basic empty context: no deadline and never cancelled. Used as the starting point, e.g. in main before deriving a context with a timeout or signals.",
  results=[("context kosong", "an empty context")])
S("context.Context", "Interface pembawa batas waktu dan sinyal batal antar fungsi. Di project ini fungsi repository dan service produk/auth menerimanya sebagai parameter pertama, supaya query berhenti saat request dibatalkan atau waktunya habis.",
  "Interface that carries a deadline and a cancel signal between functions. In this project the repository and the product/auth service funcs take it as their first parameter, so queries stop when the request is cancelled or times out.")
S("context.Context.Done", "Channel yang tertutup saat context dibatalkan atau waktunya habis. Di main dipakai dalam select untuk menunggu Ctrl+C / SIGTERM.",
  "A channel that is closed when the context is cancelled or its deadline passes. In main it is used in a select to wait for Ctrl+C / SIGTERM.",
  results=[("channel yang tertutup saat context selesai", "a channel closed when the context is done")])
S("context.WithTimeout", "Membuat context turunan yang otomatis dibatalkan setelah waktu tertentu. Di project ini dipakai middleware Timeout (batas waktu per request) dan graceful shutdown (10 detik).",
  "Creates a child context that is cancelled automatically after the given time. Here the Timeout middleware uses it (a time limit per request), and so does graceful shutdown (10 seconds).",
  [("context induk", "the parent context"), ("lama waktu sebelum dibatalkan, misalnya 10*time.Second", "how long until it is cancelled, e.g. 10*time.Second")],
  [("context baru dengan batas waktu", "the new context with a deadline"), ("fungsi cancel; panggil dengan defer cancel() supaya resource dilepas", "the cancel func; call it with defer cancel() to release resources")])
S("sql.DB.Close", "Menutup pool koneksi database. Dipanggil oleh fungsi cleanup saat aplikasi berhenti.",
  "Closes the database connection pool. Called by the cleanup func when the app stops.", results=[ERR_NIL])
S("json.Marshal", "Mengubah nilai Go (struct, slice, map) menjadi JSON. Di sini dipakai untuk menyimpan produk ke cache Redis.",
  "Turns a Go value (struct, slice, map) into JSON. Here it stores products in the Redis cache.",
  [("nilai yang mau diubah ke JSON", "the value to encode")], [("hasil JSON dalam bentuk byte", "the JSON bytes"), ("error kalau nilai tidak bisa diubah", "an error if the value cannot be encoded")])
S("json.Unmarshal", "Mengisi variabel Go dari data JSON. Di sini membaca produk dari cache Redis.",
  "Fills a Go variable from JSON data. Here it reads products back from the Redis cache.",
  [("data JSON", "the JSON data"), ("pointer ke variabel tujuan, misalnya &p", "pointer to the destination, e.g. &p")], [ERR_NIL])
S("errors.As", "Mengecek apakah err (atau error yang dibungkusnya) bertipe tertentu, lalu mengisinya ke target. ErrorHandler memakainya untuk mengenali *apperror.AppError dan error validasi; formError untuk mengenali *http.MaxBytesError.",
  "Checks whether err (or an error it wraps) has a given type and, if so, stores it in target. ErrorHandler uses it to recognise *apperror.AppError and validation errors; formError uses it for *http.MaxBytesError.",
  [("error yang diperiksa", "the error to inspect"), ("pointer ke variabel bertipe error yang dicari, misalnya &appErr", "pointer to a variable of the wanted error type, e.g. &appErr")],
  [("true kalau cocok dan target sudah terisi", "true if it matched and target was set")])
S("errors.Is", "Mengecek apakah err sama dengan error tertentu, termasuk kalau sudah dibungkus dengan %w. Contoh: errors.Is(err, gorm.ErrRecordNotFound).",
  "Checks whether err is a given error, even when wrapped with %w. Example: errors.Is(err, gorm.ErrRecordNotFound).",
  [("error yang diperiksa", "the error to inspect"), ("error pembanding, biasanya variabel seperti model.ErrNotFound", "the error to compare with, usually a variable such as model.ErrNotFound")],
  [("true kalau sama", "true if it matches")])
S("errors.New", "Membuat error baru dengan pesan tetap. Di package model dipakai untuk error sentinel seperti ErrNotFound dan ErrEmailTaken.",
  "Creates a new error with a fixed message. The model package uses it for sentinel errors such as ErrNotFound and ErrEmailTaken.",
  [("pesan error", "the error message")], [("error baru", "the new error")])
S("fmt.Errorf", "Membuat error dengan format, dan bisa membungkus error lain memakai %w supaya errors.Is/As tetap bisa mengenalinya.",
  "Builds a formatted error; %w wraps another error so errors.Is/As can still find it.",
  [("teks format, misalnya \"read config: %w\"", "the format text, e.g. \"read config: %w\""), ("nilai untuk mengisi format", "values for the format")],
  [("error baru", "the new error")])
S("fmt.Sprintf", "Menyusun string dari format. Di sini membuat key Redis seperti product:7 dan pesan error upload.",
  "Builds a string from a format. Here it builds Redis keys such as product:7 and upload error messages.",
  [("teks format, misalnya \"product:%d\"", "the format text, e.g. \"product:%d\""), ("nilai untuk mengisi format", "values for the format")], [("string hasil", "the resulting string")])
S("math.Ceil", "Membulatkan ke atas. Retry-After harus bilangan bulat detik, jadi 0.3 detik menjadi 1.",
  "Rounds up. Retry-After must be whole seconds, so 0.3 s becomes 1.", [("angka yang dibulatkan", "the number to round")], [("hasil pembulatan ke atas", "the rounded-up value")])
S("http.ErrServerClosed", "Error yang dikembalikan ListenAndServe setelah Shutdown dipanggil. Ini tanda berhenti normal, bukan kegagalan.",
  "The error ListenAndServe returns after Shutdown is called. It means a normal stop, not a failure.")
S("http.Header.Set", "Mengisi satu header (menimpa nilai lama). Di test dipakai untuk mengisi header request seperti Content-Type dan Authorization.",
  "Sets one header (replacing any old value). The tests use it to set request headers such as Content-Type and Authorization.",
  [("nama header", "the header name"), ("nilai header", "the header value")])
S("http.Request.Context", "Context milik request HTTP. Dibatalkan otomatis kalau client memutus koneksi, jadi diteruskan ke service dan database.",
  "The HTTP request's context. It is cancelled when the client disconnects, so it is passed on to services and the database.",
  results=[("context request ini", "this request's context")])
S("http.Server", "Server HTTP standar Go. Di project ini dibuat oleh NewHTTPServer dengan alamat, handler Gin, dan timeout.",
  "Go's standard HTTP server. Here NewHTTPServer builds it with the address, the Gin handler and timeouts.")
S("http.Server.ListenAndServe", "Mulai menerima request di alamat Addr. Fungsi ini terus berjalan sampai server berhenti.",
  "Starts accepting requests on Addr. It keeps running until the server stops.",
  results=[("selalu error; http.ErrServerClosed berarti berhenti normal lewat Shutdown", "always an error; http.ErrServerClosed means a normal stop via Shutdown")])
S("http.Server.Shutdown", "Graceful shutdown: berhenti menerima request baru dan menunggu request yang sedang jalan selesai.",
  "Graceful shutdown: stops accepting new requests and waits for running ones to finish.",
  [("batas waktu menunggu; kalau habis, Shutdown menyerah", "how long to wait; when it runs out, Shutdown gives up")], [ERR_NIL])
for code, name, id_, en in [
    (400, "StatusBadRequest", "request tidak valid (JSON rusak, input gagal validasi, id bukan angka)", "the request is not valid (broken JSON, failed validation, an id that is not a number)"),
    (504, "StatusGatewayTimeout", "server terlalu lama menjawab (batas waktu middleware Timeout habis)", "the server took too long (the Timeout middleware's limit ran out)"),
    (405, "StatusMethodNotAllowed", "path-nya ada tapi method-nya salah, misalnya PATCH /products", "the path exists but the method is wrong, e.g. PATCH /products"),
    (413, "StatusRequestEntityTooLarge", "body atau file terlalu besar", "the body or a file is too large"),
    (415, "StatusUnsupportedMediaType", "jenis file tidak diizinkan (bukan PNG/JPEG)", "the file type is not allowed (not PNG/JPEG)"),
    (409, "StatusConflict", "bentrok dengan data yang ada, misalnya email sudah terdaftar", "conflicts with existing data, e.g. the email is taken"),
    (201, "StatusCreated", "data baru berhasil dibuat", "new data was created"),
    (500, "StatusInternalServerError", "kesalahan di server yang tidak terduga", "an unexpected server error"),
    (204, "StatusNoContent", "berhasil, tanpa body (dipakai setelah DELETE)", "success with no body (used after DELETE)"),
    (404, "StatusNotFound", "data tidak ditemukan", "the data was not found"),
    (200, "StatusOK", "berhasil", "success"),
    (429, "StatusTooManyRequests", "terlalu banyak request, kena rate limit", "too many requests, rate limited"),
    (401, "StatusUnauthorized", "belum login atau token tidak valid", "not logged in or the token is invalid"),
]:
    S("http." + name, f"Kode status HTTP {code}: {id_}.", f"HTTP status code {code}: {en}.")
S("os.Interrupt", "Sinyal Ctrl+C dari terminal.", "The Ctrl+C signal from the terminal.")
S("syscall.SIGTERM", "Sinyal berhenti yang dikirim Docker, Kubernetes, atau systemd saat mematikan aplikasi.",
  "The stop signal Docker, Kubernetes or systemd send when shutting an app down.")
S("signal.NotifyContext", "Membuat context yang dibatalkan saat program menerima sinyal tertentu (Ctrl+C, SIGTERM). Dipakai untuk memicu graceful shutdown.",
  "Creates a context that is cancelled when the program gets one of the given signals (Ctrl+C, SIGTERM). Used to trigger graceful shutdown.",
  [("context induk", "the parent context"), ("sinyal yang ditunggu", "the signals to watch")],
  [("context yang selesai saat sinyal datang", "a context that is done when a signal arrives"), ("fungsi untuk berhenti mendengarkan sinyal; panggil dengan defer", "a func to stop listening; call it with defer")])
S("reflect.StructField", "Keterangan satu field struct (nama, tipe, tag). Diterima fungsi yang mendaftarkan nama field validasi.",
  "Describes one struct field (name, type, tag). It is what the validation field-name func receives.")
S("reflect.StructTag.Get", "Mengambil isi satu tag dari field struct, misalnya tag json dari `json:\"name\"`.",
  "Reads one tag of a struct field, e.g. the json tag from `json:\"name\"`.",
  [("nama tag, misalnya \"json\"", "the tag name, e.g. \"json\"")], [("isi tag, atau string kosong", "the tag value, or an empty string")])
S("strconv.Itoa", "Mengubah int menjadi string. Nilai header harus string.", "Turns an int into a string. Header values must be strings.",
  [("angkanya", "the number")], [("angka dalam bentuk string", "the number as a string")])
S("strings.NewReplacer", "Membuat pengganti teks. Di config, titik diganti garis bawah supaya server.addr dibaca dari APP_SERVER_ADDR.",
  "Builds a text replacer. In config, dots become underscores so server.addr is read from APP_SERVER_ADDR.",
  [("pasangan lama, baru: \".\", \"_\"", "old, new pairs: \".\", \"_\"")], [("replacer siap pakai", "the replacer")])
S("strings.ToLower", "Mengubah ke huruf kecil. Email disimpan huruf kecil supaya A@x.com dan a@x.com dianggap sama; repository memory memakainya supaya pencarian tidak peka huruf besar/kecil.",
  "Lower-cases a string. Emails are stored lower-case so A@x.com and a@x.com count as the same; the memory repository uses it for case-insensitive search.", [("string asal", "the source string")], [("versi huruf kecil", "the lower-case version")])
S("strings.TrimSpace", "Membuang spasi di awal dan akhir string.", "Removes spaces at both ends of a string.", [("string asal", "the source string")], [("string tanpa spasi di ujung", "the trimmed string")])
S("time.Duration", "Lama waktu dalam nanodetik. Viper bisa membaca teks seperti \"5s\" atau \"10m\" dari config langsung menjadi Duration.",
  "A length of time in nanoseconds. Viper reads text such as \"5s\" or \"10m\" from config straight into a Duration.")
S("time.Duration.Seconds", "Lama waktu dalam detik (desimal).", "The duration in seconds (fractional).", results=[("jumlah detik", "the number of seconds")])
S("time.Now", "Waktu saat ini.", "The current time.", results=[("waktu sekarang", "the current time")])
S("time.Second", "Satu detik. 2*time.Second berarti dua detik.", "One second. 2*time.Second means two seconds.")
S("time.Time.Add", "Menambah lama waktu ke sebuah waktu. Dipakai untuk menghitung kapan token kedaluwarsa.",
  "Adds a duration to a time. Used to compute when the token expires.", [("lama waktu yang ditambahkan", "the duration to add")], [("waktu baru", "the new time")])

# ---------------- gin ----------------
S("gin.Context", "Objek utama Gin untuk satu request: membaca input (param, query, body, header) dan menulis response. Setiap handler menerimanya sebagai c.",
  "Gin's main object for one request: read input (params, query, body, headers) and write the response. Every handler receives it as c.")
S("gin.Context.Abort", "Menghentikan rantai handler: handler berikutnya tidak dijalankan. Response tidak ditulis otomatis.",
  "Stops the handler chain: later handlers do not run. It does not write a response.")
S("gin.Context.ClientIP", "Alamat IP client. Karena SetTrustedProxies(nil), ini alamat koneksi asli dan header X-Forwarded-For diabaikan, jadi tidak bisa dipalsukan untuk lolos rate limit.",
  "The client's IP. Because of SetTrustedProxies(nil) it is the real connection address and X-Forwarded-For is ignored, so it cannot be faked to dodge the rate limit.",
  results=[("alamat IP", "the IP address")])
S("gin.Context.Error", "Mencatat error ke c.Errors tanpa menulis response. ErrorHandler membaca error terakhir lalu menentukan status dan pesannya di satu tempat.",
  "Records an error in c.Errors without writing a response. ErrorHandler reads the last one and picks the status and message in one place.",
  [("error yang dicatat", "the error to record")], [("error versi Gin; error binding ditandai dengan .SetType(gin.ErrorTypeBind)", "Gin's wrapped error; binding errors are marked with .SetType(gin.ErrorTypeBind)")])
S("gin.Context.GetHeader", "Membaca satu header request. Nama header tidak peka huruf besar/kecil.",
  "Reads one request header. Header names are case-insensitive.", [("nama header, misalnya \"Authorization\"", "the header name, e.g. \"Authorization\"")], [("isi header, atau string kosong", "the header value, or an empty string")])
S("gin.Context.Header", "Mengisi header response. Harus dipanggil sebelum c.JSON. Di sini untuk X-Cache (HIT/MISS), X-Request-ID, X-RateLimit-Remaining, dan Retry-After.",
  "Sets a response header. Must be called before c.JSON. Here it sets X-Cache (HIT/MISS), X-Request-ID, X-RateLimit-Remaining and Retry-After.",
  [("nama header", "the header name"), ("nilai header", "the header value")])
S("gin.Context.JSON", "Menulis status dan body JSON ke client.", "Writes a status and a JSON body to the client.",
  [("kode status, misalnya http.StatusOK", "the status code, e.g. http.StatusOK"), ("data yang diubah ke JSON, misalnya gin.H{\"token\": token}", "the data to encode, e.g. gin.H{\"token\": token}")])
S("gin.Context.Next", "Di middleware: jalankan handler berikutnya dulu, lalu lanjutkan kode setelah Next. ErrorHandler memakainya untuk memeriksa error setelah handler selesai.",
  "In middleware: run the next handlers first, then continue after Next. ErrorHandler uses it to inspect errors once the handler is done.")
S("gin.Context.ShouldBindJSON", "Membaca body JSON ke struct lalu menjalankan validasi tag binding. Tidak menulis response sendiri; error dikembalikan.",
  "Reads the JSON body into a struct and runs the binding tag validation. It writes no response; it returns the error.",
  [("pointer ke struct tujuan, misalnya &in", "pointer to the target struct, e.g. &in")], [("nil kalau berhasil; error JSON atau validator.ValidationErrors kalau gagal", "nil on success; a JSON error or validator.ValidationErrors on failure")])
S("gin.Context.ShouldBindQuery", "Mengisi struct dari query string (?q=kopi&limit=5) memakai tag form (termasuk default=10), lalu memvalidasinya.",
  "Fills a struct from the query string (?q=kopi&limit=5) using form tags (default=10 included), then validates it.",
  [("pointer ke struct tujuan, misalnya &q", "pointer to the target struct, e.g. &q")], [("nil kalau berhasil; error binding atau validator.ValidationErrors kalau gagal", "nil on success; a binding error or validator.ValidationErrors on failure")])
S("gin.Context.Status", "Menulis status saja tanpa body, misalnya 204 setelah delete.", "Writes only a status, no body, e.g. 204 after a delete.",
  [("kode status HTTP", "the HTTP status code")])
S("gin.Engine", "Router utama Gin. Mendaftarkan route dan middleware, lalu dipasang sebagai Handler di http.Server.",
  "Gin's main router. It holds routes and middleware and is set as the Handler of http.Server.")
S("gin.Engine.SetTrustedProxies", "Menentukan proxy yang dipercaya untuk header X-Forwarded-For. nil = tidak percaya siapa pun.",
  "Sets which proxies are trusted for X-Forwarded-For. nil = trust nobody.",
  [("daftar IP/CIDR proxy; nil = tidak ada", "proxy IPs/CIDRs; nil = none")], [("error kalau alamat tidak valid", "an error if an address is invalid")])
S("gin.Engine.Use", "Memasang middleware global untuk semua route.", "Adds global middleware for every route.", [VARIADIC_H], [IROUTES])
S("gin.H", "Singkatan map[string]any untuk menyusun JSON dengan cepat: gin.H{\"token\": token}.", "Shorthand for map[string]any to build JSON quickly: gin.H{\"token\": token}.")
S("gin.HandlerFunc", "Tipe fungsi handler dan middleware Gin: func(c *gin.Context).", "The type of Gin handlers and middleware: func(c *gin.Context).")
S("gin.New", "Membuat router Gin kosong tanpa middleware bawaan. Berbeda dengan gin.Default yang sudah memasang Logger dan Recovery.",
  "Creates an empty Gin router with no default middleware, unlike gin.Default which adds Logger and Recovery.",
  [("opsi tambahan (jarang dipakai)", "extra options (rarely used)")], [("router baru", "the new router")])
for m in ["DELETE", "GET", "POST", "PUT"]:
    S("gin.RouterGroup." + m, f"Mendaftarkan route untuk method {m}.", f"Registers a route for the {m} method.",
      [("path relatif, boleh memakai :param", "the relative path; may use :param"), VARIADIC_H], [IROUTES])
S("gin.SetMode", "Mengatur mode Gin: debug, release, atau test. Mode release mematikan log debug.",
  "Sets Gin's mode: debug, release or test. Release mode turns off debug logs.", [("\"debug\", \"release\", atau \"test\"", "\"debug\", \"release\" or \"test\"")])
S("gin.errorMsgs.Last", "Error terakhir yang dicatat lewat c.Error. Tipe c.Errors.", "The last error recorded with c.Error. The type of c.Errors.",
  results=[("error terakhir, atau nil kalau kosong", "the last error, or nil if none")])
S("binding.Validator", "Validator yang dipakai Gin saat binding. Engine()-nya adalah *validator.Validate dari go-playground.",
  "The validator Gin uses during binding. Its Engine() is go-playground's *validator.Validate.")
S("binding.StructValidator.Engine", "Mengembalikan mesin validator asli supaya bisa dikonfigurasi, misalnya mendaftarkan nama field.",
  "Returns the underlying validator so it can be configured, e.g. registering field names.",
  results=[("mesin validator; di-cast ke *validator.Validate", "the validator engine; cast to *validator.Validate")])

# ---------------- validator ----------------
S("validator.FieldError.Field", "Nama field yang gagal. Karena RegisterTagNameFunc(fieldName), namanya diambil dari tag json/form (price, bukan Price).",
  "The name of the failing field. Because of RegisterTagNameFunc(fieldName) it comes from the json/form tag (price, not Price).", results=[("nama field", "the field name")])
S("validator.Validate", "Mesin validasi go-playground yang dipakai Gin untuk tag binding.", "The go-playground validation engine Gin uses for binding tags.")
S("validator.Validate.RegisterTagNameFunc", "Mengatur nama field di pesan error. Di sini memakai nama dari tag json.",
  "Sets how field names appear in errors. Here they come from the json tag.",
  [("fungsi yang menerima field struct dan mengembalikan namanya", "a func that gets a struct field and returns its name")])
S("validator.ValidationErrors", "Daftar error validasi, satu per field. ErrorHandler mengubahnya menjadi 400 dengan kalimat per field dalam bahasa client.",
  "The list of validation errors, one per field. ErrorHandler turns it into 400 with one sentence per field in the client's language.")

# ---------------- redis_rate ----------------
S("redis_rate.Limiter", "Rate limiter yang menyimpan hitungannya di Redis, jadi batasnya berlaku untuk semua instance API.",
  "A rate limiter that keeps its counters in Redis, so the limit holds across every API instance.")
S("redis_rate.Limiter.Allow", "Meminta izin untuk satu request. Hitungan disimpan di Redis per key.",
  "Asks permission for one request. The count is kept in Redis per key.",
  [(CTX_ID, CTX_EN), ("key penghitung, di sini IP client dari c.ClientIP()", "the counter key, here the client IP from c.ClientIP()"), ("aturan batasnya", "the limit rule")],
  [("hasil: Allowed (0 = ditolak), Remaining, RetryAfter", "the result: Allowed (0 = denied), Remaining, RetryAfter"), ("error kalau Redis gagal", "an error if Redis fails")])
S("redis_rate.NewLimiter", "Membuat rate limiter dari client Redis.", "Creates a rate limiter from a Redis client.",
  [("client Redis (tipenya interface yang tidak diekspor, karena itu dibungkus platform.NewLimiter)", "the Redis client (its type is an unexported interface, which is why platform.NewLimiter wraps it)")], [("limiter baru", "the new limiter")])
S("redis_rate.PerMinute", "Membuat aturan N request per menit.", "Builds a rule of N requests per minute.",
  [("jumlah request per menit", "requests per minute")], [("aturan limit", "the limit rule")])

# ---------------- jwt ----------------
S("jwt.NewNumericDate", "Mengubah time.Time menjadi format tanggal JWT (detik sejak 1970).", "Turns a time.Time into the JWT date format (seconds since 1970).",
  [("waktunya", "the time")], [("tanggal untuk klaim JWT", "the date for a JWT claim")])
S("jwt.NewWithClaims", "Membuat token JWT (belum ditandatangani) dengan algoritma dan klaim tertentu.",
  "Creates an unsigned JWT with the given algorithm and claims.",
  [("algoritma tanda tangan, misalnya jwt.SigningMethodHS256", "the signing algorithm, e.g. jwt.SigningMethodHS256"), ("isi token: subject, waktu dibuat, waktu kedaluwarsa", "the token's claims: subject, issued-at, expiry"), ("opsi tambahan (jarang dipakai)", "extra options (rarely used)")],
  [("token; tanda tangani dengan SignedString", "the token; sign it with SignedString")])
S("jwt.ParseWithClaims", "Membaca dan memverifikasi token: tanda tangan, algoritma, dan masa berlaku.",
  "Parses and verifies a token: signature, algorithm and expiry.",
  [("token dari header Authorization", "the token from the Authorization header"), ("pointer struct klaim yang akan diisi", "pointer to the claims struct to fill"), ("fungsi yang mengembalikan kunci rahasia", "a func that returns the secret key"), ("aturan pemeriksaan tambahan, di sini WithValidMethods", "extra checks, here WithValidMethods")],
  [("token hasil parse", "the parsed token"), ("error kalau token tidak valid atau kedaluwarsa", "an error if the token is invalid or expired")])
S("jwt.RegisteredClaims", "Klaim standar JWT: Subject (id user), IssuedAt, ExpiresAt, dll.", "The standard JWT claims: Subject (user id), IssuedAt, ExpiresAt, etc.")
S("jwt.SigningMethodHS256", "Algoritma HMAC-SHA256: token ditandatangani dan diperiksa dengan satu kunci rahasia yang sama.",
  "The HMAC-SHA256 algorithm: tokens are signed and checked with one shared secret.")
S("jwt.Token", "Token JWT: header, klaim, dan tanda tangan.", "A JWT: header, claims and signature.")
S("jwt.Token.SignedString", "Menandatangani token dan menghasilkan string yang dikirim ke client.",
  "Signs the token and produces the string sent to the client.",
  [("kunci rahasia; untuk HS256 berupa []byte", "the secret key; []byte for HS256")], [("token siap pakai", "the signed token"), ("error kalau penandatanganan gagal", "an error if signing fails")])
S("jwt.WithValidMethods", "Hanya menerima algoritma tertentu. Mencegah serangan ganti algoritma (misalnya alg: none).",
  "Accepts only the given algorithms. Stops algorithm-switch attacks (e.g. alg: none).",
  [("algoritma yang diizinkan, misalnya []string{\"HS256\"}", "allowed algorithms, e.g. []string{\"HS256\"}")], [("opsi parser", "a parser option")])

# ---------------- wire ----------------
S("wire.Build", "Penanda di fungsi injector: daftar provider yang dirakit Wire. Fungsi ini tidak pernah benar-benar dijalankan; wire membaca dan menghasilkan wire_gen.go.",
  "Marker in an injector func: the providers Wire should assemble. It never really runs; wire reads it and generates wire_gen.go.",
  [("provider atau set provider", "providers or provider sets")], [("tidak dipakai", "unused")])
S("wire.FieldsOf", "Menjadikan field struct sebagai provider. Di sini cfg.Server, cfg.Database, dll. bisa langsung dipakai fungsi lain.",
  "Turns struct fields into providers. Here cfg.Server, cfg.Database, etc. can be used directly by other funcs.",
  [("pointer ke tipe struct, misalnya new(*config.Config)", "pointer to the struct type, e.g. new(*config.Config)"), ("nama field yang disediakan", "the field names to provide")], [("provider field", "the field providers")])

# ---------------- go-redis ----------------
S("redis.Client", "Client Redis dengan pool koneksi. Aman dipakai bersama oleh banyak goroutine.", "A Redis client with a connection pool. Safe to share between goroutines.")
S("redis.Client.Close", "Menutup semua koneksi ke Redis.", "Closes every connection to Redis.", results=[ERR_NIL])
S("redis.NewClient", "Membuat client Redis. Belum langsung terhubung; koneksi dibuat saat perintah pertama.",
  "Creates a Redis client. It does not connect yet; the first command opens a connection.", [("pengaturan; di aplikasi hanya Addr", "the settings; the app sets only Addr")], [("client baru", "the new client")])
S("redis.Options", "Pengaturan client Redis: Addr, Password, DB, ukuran pool, timeout, retry, dll.", "Redis client settings: Addr, Password, DB, pool size, timeouts, retries, etc.")
S("redis.StringCmd.Bytes", "Hasil GET dalam bentuk byte. Kalau key tidak ada, errornya redis.Nil.",
  "The GET result as bytes. If the key does not exist, the error is redis.Nil.", results=[("isi key", "the value"), ("redis.Nil kalau tidak ada, atau error koneksi", "redis.Nil if missing, or a connection error")])
S("redis.baseCmd.Err", "Error dari perintah Redis, tanpa membaca nilainya.", "The command's error, without reading its value.", results=[ERR_NIL])
S("redis.cmdable.Del", "DEL: menghapus key. Dipakai untuk membuang cache produk setelah update/delete.",
  "DEL: deletes keys. Used to drop a product's cache after an update or delete.", [(CTX_ID, CTX_EN), ("key yang dihapus", "the keys to delete")], [("perintah; .Val() = jumlah key yang terhapus", "the command; .Val() = how many keys were deleted")])
S("redis.cmdable.Get", "GET: membaca nilai sebuah key. Method ini milik *redis.Client.", "GET: reads a key's value. A method of *redis.Client.",
  [(CTX_ID, CTX_EN), ("nama key", "the key")], [("perintah; ambil hasil dengan .Bytes(), .Int64(), dll.", "the command; read it with .Bytes(), .Int64(), etc.")])
S("redis.cmdable.Ping", "PING: mengecek Redis hidup.", "PING: checks Redis is alive.", [(CTX_ID, CTX_EN)], [("perintah; cek dengan .Err()", "the command; check it with .Err()")])
S("redis.cmdable.Set", "SET: menyimpan nilai dengan masa berlaku (TTL).", "SET: stores a value with an expiry (TTL).",
  [(CTX_ID, CTX_EN), ("nama key", "the key"), ("nilai; di sini JSON dalam []byte", "the value; here JSON bytes"), ("TTL; 0 = tidak kedaluwarsa", "the TTL; 0 = never expires")], [("perintah; cek dengan .Err()", "the command; check it with .Err()")])

# ---------------- viper ----------------
S("viper.New", "Membuat instance Viper baru (tidak memakai instance global).", "Creates a new Viper instance (not the global one).", results=[("instance Viper", "the Viper instance")])
S("viper.Viper.AutomaticEnv", "Setiap key juga dicari di environment variable. Bersama prefix APP_, server.addr bisa ditimpa APP_SERVER_ADDR.",
  "Every key is also looked up in environment variables. With the APP_ prefix, server.addr can be overridden by APP_SERVER_ADDR.")
S("viper.Viper.ReadInConfig", "Membaca file config yang sudah ditentukan.", "Reads the chosen config file.", results=[("error kalau file tidak ada atau formatnya salah", "an error if the file is missing or malformed")])
S("viper.Viper.SetConfigFile", "Menentukan path file config secara langsung, misalnya config.yaml.", "Sets the config file path directly, e.g. config.yaml.",
  [("path file", "the file path")])
S("viper.Viper.SetEnvKeyReplacer", "Mengubah nama key sebelum dicari di environment: titik menjadi garis bawah.",
  "Rewrites key names before the env lookup: dots become underscores.", [("replacer, misalnya strings.NewReplacer(\".\", \"_\")", "a replacer, e.g. strings.NewReplacer(\".\", \"_\")")])
S("viper.Viper.SetEnvPrefix", "Awalan nama environment variable: APP menjadi APP_....", "Prefix for env var names: APP gives APP_....", [("awalan tanpa garis bawah", "the prefix without underscore")])
S("viper.Viper.Unmarshal", "Mengisi struct dari semua config yang terbaca, memakai tag mapstructure.",
  "Fills a struct from all loaded config, using mapstructure tags.",
  [("pointer ke struct tujuan, misalnya &cfg", "pointer to the target struct, e.g. &cfg"), ("opsi decoder (jarang dipakai)", "decoder options (rarely used)")], [ERR_NIL])

# ---------------- bcrypt ----------------
S("bcrypt.CompareHashAndPassword", "Mengecek apakah password cocok dengan hash yang tersimpan.", "Checks whether a password matches a stored hash.",
  [("hash dari database", "the hash from the database"), ("password yang diketik user", "the password the user typed")], [("nil kalau cocok", "nil if it matches")])
S("bcrypt.DefaultCost", "Tingkat kerja default bcrypt (10). Makin tinggi makin lambat ditebak, juga makin lambat dihitung.",
  "bcrypt's default work factor (10). Higher is harder to crack but slower to compute.")
S("bcrypt.GenerateFromPassword", "Membuat hash bcrypt dari password. Password asli tidak pernah disimpan.",
  "Hashes a password with bcrypt. The plain password is never stored.",
  [("password asli", "the plain password"), ("tingkat kerja, biasanya bcrypt.DefaultCost", "the work factor, usually bcrypt.DefaultCost")], [("hash untuk disimpan", "the hash to store"), ("error kalau gagal (misalnya password > 72 byte)", "an error on failure (e.g. password over 72 bytes)")])

# ---------------- gorm ----------------
S("postgres.Open", "Menyiapkan driver PostgreSQL untuk GORM dari DSN.", "Prepares GORM's PostgreSQL driver from a DSN.",
  [("DSN, misalnya postgres://toko:toko@localhost:5432/toko?sslmode=disable", "the DSN, e.g. postgres://toko:toko@localhost:5432/toko?sslmode=disable")], [("dialector untuk gorm.Open", "a dialector for gorm.Open")])
S("gorm.Config", "Pengaturan GORM; di sini hanya TranslateError.", "GORM settings; here only TranslateError.")
S("gorm.DB", "Koneksi GORM. Setiap method berantai (Where, Order, ...) menghasilkan *gorm.DB baru; error dibaca dari .Error.",
  "A GORM handle. Each chained method (Where, Order, ...) returns a new *gorm.DB; read errors from .Error.")
S("gorm.DB.Create", "INSERT satu baris (atau slice). ID terisi otomatis ke struct.", "INSERTs a row (or a slice). The ID is filled back into the struct.",
  [("pointer ke data, misalnya u", "pointer to the data, e.g. u")], [(TX_ID, TX_EN)])
S("gorm.DB.DB", "Mengambil *sql.DB di bawah GORM, untuk Ping, Close, atau mengatur pool.", "Gets the *sql.DB under GORM, for Ping, Close or pool settings.",
  results=[("pool koneksi database/sql", "the database/sql pool"), ("error kalau tidak tersedia", "an error if unavailable")])
S("gorm.DB.Delete", "DELETE berdasarkan primary key atau kondisi. Cek RowsAffected untuk tahu apakah ada yang terhapus.",
  "DELETE by primary key or conditions. Check RowsAffected to see whether anything was deleted.",
  [("model yang dihapus, misalnya &model.Product{}", "the model, e.g. &model.Product{}"), ("kondisi atau primary key, misalnya id", "conditions or a primary key, e.g. id")], [(TX_ID, TX_EN)])
S("gorm.DB.Find", "SELECT banyak baris ke slice. Tidak error kalau kosong.", "SELECTs many rows into a slice. No error when empty.",
  [("pointer ke slice tujuan", "pointer to the destination slice"), ("kondisi tambahan (opsional)", "extra conditions (optional)")], [(TX_ID, TX_EN)])
S("gorm.DB.First", "SELECT satu baris pertama (urut primary key). Kalau tidak ada: gorm.ErrRecordNotFound.",
  "SELECTs the first row (by primary key). If none: gorm.ErrRecordNotFound.", [("pointer ke struct tujuan", "pointer to the destination struct"), ("kondisi atau primary key (opsional)", "conditions or a primary key (optional)")], [(TX_ID, TX_EN)])
S("gorm.DB.Limit", "LIMIT: jumlah baris maksimal.", "LIMIT: the maximum number of rows.", [("jumlah maksimal", "the maximum")], [(TX_ID, TX_EN)])
S("gorm.DB.Model", "Menentukan baris yang diubah dari struct (tabel dari tipenya, baris dari ID-nya), di sini sebelum Select dan Updates.", "Picks what to change from a struct (the table from its type, the row from its ID), here before Select and Updates.",
  [("pointer ke model, di sini p", "pointer to a model, here p")], [(TX_ID, TX_EN)])
S("gorm.DB.Order", "ORDER BY: urutan hasil.", "ORDER BY: the result order.", [("kolom dan arah, misalnya \"id\" atau \"price desc\"", "column and direction, e.g. \"id\" or \"price desc\"")], [(TX_ID, TX_EN)])
S("gorm.DB.Where", "WHERE: kondisi query. Pakai ? supaya nilai di-escape (aman dari SQL injection).",
  "WHERE: query conditions. Use ? so values are escaped (safe from SQL injection).", [("kondisi, misalnya \"email = ?\"", "the condition, e.g. \"email = ?\""), ("nilai untuk setiap ?", "values for each ?")], [(TX_ID, TX_EN)])
S("gorm.DB.WithContext", "Menempelkan context ke query: kalau request dibatalkan, query ikut berhenti.",
  "Attaches a context to the query: if the request is cancelled, the query stops too.", [(CTX_ID, CTX_EN)], [("*gorm.DB yang membawa context", "a *gorm.DB carrying the context")])
S("gorm.ErrDuplicatedKey", "Error unique constraint dilanggar (misalnya email kembar). Muncul karena TranslateError: true.",
  "Unique constraint violation (e.g. a duplicate email). Returned because of TranslateError: true.")
S("gorm.ErrRecordNotFound", "Error saat First/Take tidak menemukan baris.", "The error when First/Take finds no row.")
S("gorm.Open", "Membuka koneksi database lewat GORM.", "Opens a database connection through GORM.",
  [("driver, misalnya postgres.Open(dsn)", "the driver, e.g. postgres.Open(dsn)"), ("pengaturan, misalnya &gorm.Config{...}", "settings, e.g. &gorm.Config{...}")], [("koneksi GORM", "the GORM handle"), ("error kalau gagal terhubung", "an error if it cannot connect")])

# ---------------- more stdlib ----------------
S("bytes.Buffer", "Penampung byte di memori yang bisa ditulisi dan dibaca. Di test dipakai sebagai body request multipart.",
  "An in-memory byte buffer you can write to and read from. The tests use it as a multipart request body.")
S("bytes.Buffer.Bytes", "Isi buffer dalam bentuk []byte.", "The buffer's content as []byte.", results=[("isi buffer", "the buffer's content")])
S("bytes.Buffer.String", "Isi buffer dalam bentuk string. Di test dipakai untuk membandingkan body response.",
  "The buffer's content as a string. The tests use it to compare response bodies.", results=[("isi buffer sebagai teks", "the content as text")])
S("context.DeadlineExceeded", "Error saat batas waktu context habis. ErrorHandler mengubahnya menjadi 504.",
  "The error when a context's deadline passes. ErrorHandler turns it into 504.")
S("rand.Read", "Mengisi slice dengan byte acak yang aman (crypto/rand). Dipakai untuk nama file upload dan request ID.",
  "Fills a slice with secure random bytes (crypto/rand). Used for upload file names and request IDs.",
  [("slice yang diisi byte acak", "the slice to fill with random bytes")], [("jumlah byte yang terisi", "how many bytes were filled"), ("selalu nil di Go versi baru", "always nil in recent Go versions")])
S("hex.EncodeToString", "Mengubah byte menjadi teks hex: 8 byte menjadi 16 karakter 0-9a-f.", "Turns bytes into hex text: 8 bytes become 16 characters 0-9a-f.",
  [("byte yang diubah", "the bytes to encode")], [("teks hex", "the hex text")])
S("io.Closer.Close", "Menutup file atau stream supaya resource-nya dilepas.", "Closes a file or stream so its resources are released.", results=[ERR_NIL])
S("io.Copy", "Menyalin semua data dari src ke dst, sedikit demi sedikit (tidak memuat semuanya ke memori).",
  "Copies all data from src to dst, a chunk at a time (it does not load everything into memory).",
  [("tujuan, di sini file baru", "the destination, here the new file"), ("sumber, di sini file upload", "the source, here the uploaded file")],
  [("jumlah byte yang disalin", "how many bytes were copied"), ("error pertama, kalau ada", "the first error, if any")])
S("io.ReadFull", "Membaca tepat sebanyak panjang buf. Kalau datanya lebih pendek, n lebih kecil dan ada error (yang di sini diabaikan).",
  "Reads exactly len(buf) bytes. If the data is shorter, n is smaller and there is an error (ignored here).",
  [("sumber data", "the data source"), ("tempat menampung, di sini 512 byte", "where to put it, here 512 bytes")],
  [("jumlah byte yang terbaca", "how many bytes were read"), ("error kalau kurang dari panjang buf", "an error if fewer than len(buf) bytes")])
S("io.Writer.Write", "Menulis byte ke tujuan. Di test menulis isi file ke bagian multipart.", "Writes bytes to the destination. The tests write file content into a multipart part.",
  [("byte yang ditulis", "the bytes to write")], [("jumlah byte yang tertulis", "how many bytes were written"), ("error kalau gagal", "an error on failure")])
S("log.Fatalf", "Menulis log lalu menghentikan program dengan kode 1. Hanya dipakai di main saat aplikasi tidak bisa mulai.",
  "Logs a message, then stops the program with code 1. Only used in main when the app cannot start.",
  [("teks format", "the format text"), ("nilai untuk format", "values for the format")])
S("log.Printf", "Menulis satu baris log dengan format. Dipakai saat Redis bermasalah tapi request tetap dilayani.",
  "Writes one formatted log line. Used when Redis has a problem but the request is still served.",
  [("teks format, misalnya \"cache get %s: %v\"", "the format text, e.g. \"cache get %s: %v\""), ("nilai untuk format", "values for the format")])
S("slog.LevelError", "Level log ERROR: dipakai untuk status 5xx.", "The ERROR log level: used for 5xx statuses.")
S("slog.LevelInfo", "Level log INFO: dipakai untuk status 2xx dan 3xx.", "The INFO log level: used for 2xx and 3xx statuses.")
S("slog.LevelWarn", "Level log WARN: dipakai untuk status 4xx.", "The WARN log level: used for 4xx statuses.")
S("slog.Logger", "Logger terstruktur: setiap baris berisi pesan dan pasangan key=value.", "A structured logger: every line holds a message and key=value pairs.")
S("slog.Logger.Error", "Menulis log level ERROR dengan pasangan key, value.", "Writes an ERROR log line with key, value pairs.",
  [("pesan log", "the log message"), ("pasangan key, value, misalnya \"error\", err", "key, value pairs, e.g. \"error\", err")])
S("slog.Logger.Log", "Menulis log dengan level yang dipilih saat program berjalan.", "Writes a log line with a level chosen at run time.",
  [(CTX_ID, CTX_EN), ("level log", "the log level"), ("pesan log", "the log message"), ("pasangan key, value", "key, value pairs")])
S("slog.New", "Membuat logger dari sebuah handler (penentu format).", "Creates a logger from a handler (which picks the format).", [("handler format", "the format handler")], [("logger baru", "the new logger")])
S("slog.NewTextHandler", "Handler yang menulis log sebagai teks key=value.", "A handler that writes logs as key=value text.",
  [("tujuan log, misalnya os.Stdout", "where logs go, e.g. os.Stdout"), ("opsi; nil = default (level INFO ke atas)", "options; nil = defaults (INFO and up)")], [("handler baru", "the new handler")])
S("multipart.FileHeader", "Keterangan satu file upload: nama, ukuran, dan cara membukanya.", "Describes one uploaded file: its name, size and how to open it.")
S("multipart.FileHeader.Filename", "Nama file dari client. Hanya untuk pesan; file disimpan dengan nama acak.",
  "The file name sent by the client. Only for messages; the file is saved under a random name.")
S("multipart.FileHeader.Open", "Membuka isi file upload untuk dibaca.", "Opens the uploaded file's content for reading.",
  results=[("file yang bisa dibaca; tutup dengan Close", "a readable file; close it with Close"), ("error kalau gagal dibuka", "an error if it cannot be opened")])
S("multipart.FileHeader.Size", "Ukuran file dalam byte.", "The file's size in bytes.")
S("multipart.Form.File", "Semua file di form, dikelompokkan per nama field. form.File[\"images\"] = semua file di field images.",
  "Every file in the form, grouped by field name. form.File[\"images\"] = all files in the images field.")
S("multipart.Form.RemoveAll", "Menghapus file sementara yang dibuat saat membaca form besar.", "Deletes the temporary files made while reading a large form.", results=[ERR_NIL])
S("multipart.NewWriter", "Membuat penulis body multipart/form-data. Di test dipakai untuk membuat request upload.",
  "Creates a multipart/form-data body writer. The tests use it to build upload requests.", [("tujuan tulis", "where to write")], [("writer baru", "the new writer")])
S("multipart.Writer.Close", "Menulis penutup body multipart. Wajib dipanggil sebelum body dikirim.",
  "Writes the closing boundary. Must be called before the body is sent.", results=[ERR_NIL])
S("multipart.Writer.CreateFormFile", "Menambah satu bagian file ke form.", "Adds one file part to the form.",
  [("nama field, di sini \"image\"", "the field name, here \"image\""), ("nama file", "the file name")], [("tempat menulis isi file", "where to write the file's content"), ("error kalau gagal", "an error on failure")])
S("multipart.Writer.FormDataContentType", "Header Content-Type yang cocok, lengkap dengan boundary.", "The matching Content-Type header, boundary included.",
  results=[("contoh: multipart/form-data; boundary=...", "e.g. multipart/form-data; boundary=...")])
S("multipart.Writer.WriteField", "Menambah satu field teks biasa ke form.", "Adds one plain text field to the form.",
  [("nama field", "the field name"), ("isi field", "the field value")], [ERR_NIL])
S("net.Conn", "Satu koneksi jaringan. Di test, Dialer palsu tidak pernah mengembalikannya.", "One network connection. In the tests the fake Dialer never returns one.")
S("http.DetectContentType", "Menebak jenis file dari byte pertamanya (maksimal 512), bukan dari nama file.",
  "Guesses the file type from its first bytes (up to 512), not from the file name.", [("byte pertama file", "the file's first bytes")], [("jenis file, misalnya image/png", "the type, e.g. image/png")])
S("http.ErrMissingFile", "Error saat field file tidak ada di form.", "The error when the file field is missing from the form.")
S("http.Header.Get", "Membaca satu header. Di test dipakai untuk mengecek X-Cache dan X-Request-ID.",
  "Reads one header. The tests use it to check X-Cache and X-Request-ID.", [("nama header", "the header name")], [("isi header, atau string kosong", "the value, or an empty string")])
S("http.MaxBytesError", "Error saat body melewati batas http.MaxBytesReader.", "The error when the body goes over the http.MaxBytesReader limit.")
S("http.MaxBytesReader", "Membungkus body supaya pembacaan berhenti dengan error setelah n byte. Melindungi server dari upload raksasa.",
  "Wraps a body so reading stops with an error after n bytes. Protects the server from huge uploads.",
  [("penulis response", "the response writer"), ("body asli", "the original body"), ("batas byte", "the byte limit")], [("body yang sudah dibatasi", "the limited body")])
S("http.MethodGet", "Konstanta \"GET\".", "The constant \"GET\".")
S("http.MethodPost", "Konstanta \"POST\".", "The constant \"POST\".")
S("http.Request.Body", "Isi body request.", "The request body.")
S("http.Request.Header", "Header request.", "The request headers.")
S("http.Request.Method", "Method HTTP: GET, POST, dll.", "The HTTP method: GET, POST, etc.")
S("http.Request.MultipartForm", "Form multipart yang sudah dibaca (setelah FormFile atau MultipartForm).", "The parsed multipart form (after FormFile or MultipartForm).")
S("http.Request.URL", "URL request: path dan query.", "The request URL: path and query.")
S("http.Request.WithContext", "Salinan request dengan context baru. Dipakai middleware Timeout.", "A copy of the request with a new context. Used by the Timeout middleware.",
  [("context baru", "the new context")], [("request baru", "the new request")])
S("http.Server.IdleTimeout", "Berapa lama koneksi keep-alive yang menganggur dibiarkan terbuka.", "How long an idle keep-alive connection stays open.")
S("httptest.NewRecorder", "Membuat penangkap response palsu: status, header, dan body bisa diperiksa tanpa membuka port.",
  "Creates a fake response recorder: its status, headers and body can be checked without opening a port.", results=[("recorder baru", "the new recorder")])
S("httptest.NewRequest", "Membuat request palsu untuk dikirim langsung ke router dengan ServeHTTP.", "Creates a fake request to send straight to the router with ServeHTTP.",
  [("method, misalnya \"GET\"", "the method, e.g. \"GET\""), ("path, misalnya \"/products/1\"", "the path, e.g. \"/products/1\""), ("body; nil kalau kosong", "the body; nil if empty")], [("request baru", "the new request")])
S("httptest.ResponseRecorder.Body", "Body response yang tertangkap.", "The captured response body.")
S("httptest.ResponseRecorder.Code", "Status response yang tertangkap.", "The captured response status.")
S("httptest.ResponseRecorder.Header", "Header response yang tertangkap.", "The captured response headers.", results=[("header response", "the response headers")])
S("url.URL.Path", "Bagian path dari URL, misalnya /products/1.", "The path part of the URL, e.g. /products/1.")
S("os.File.Close", "Menutup file. Error-nya dicek, karena data bisa saja gagal tertulis saat ditutup.",
  "Closes the file. Its error is checked, because data can fail to be written on close.", results=[ERR_NIL])
S("os.MkdirAll", "Membuat folder beserta induknya; tidak error kalau sudah ada.", "Creates a folder and its parents; no error if it exists.",
  [("path folder", "the folder path"), ("izin folder, di sini 0o755", "the folder permissions, here 0o755")], [ERR_NIL])
S("os.O_CREATE", "Flag OpenFile: buat file kalau belum ada.", "OpenFile flag: create the file if it does not exist.")
S("os.O_EXCL", "Flag OpenFile: gagal kalau file sudah ada, jadi file lama tidak pernah tertimpa.", "OpenFile flag: fail if the file exists, so an old file is never overwritten.")
S("os.O_WRONLY", "Flag OpenFile: buka untuk menulis saja.", "OpenFile flag: open for writing only.")
S("os.OpenFile", "Membuka file dengan flag dan izin tertentu.", "Opens a file with the given flags and permissions.",
  [("path file", "the file path"), ("flag, misalnya os.O_WRONLY|os.O_CREATE|os.O_EXCL", "flags, e.g. os.O_WRONLY|os.O_CREATE|os.O_EXCL"), ("izin file baru, di sini 0o644", "the new file's permissions, here 0o644")],
  [("file yang terbuka", "the open file"), ("error kalau gagal", "an error on failure")])
S("os.Remove", "Menghapus file.", "Deletes a file.", [("path file", "the file path")], [ERR_NIL])
S("os.Stdout", "Output standar (terminal). Log aplikasi ditulis ke sini.", "Standard output (the terminal). The app's logs go here.")
S("filepath.Join", "Menggabungkan bagian path dengan pemisah yang benar untuk OS ini.", "Joins path parts with the right separator for this OS.",
  [("bagian-bagian path", "the path parts")], [("path lengkap", "the full path")])
S("reflect.Type.Field", "Field ke-i dari tipe struct.", "The i-th field of a struct type.", [("nomor field, mulai 0", "the field index, from 0")], [("keterangan field", "the field's description")])
S("reflect.TypeOf", "Tipe dari sebuah nilai, untuk dibaca saat program berjalan.", "The type of a value, to inspect at run time.", [("nilainya", "the value")], [("tipenya", "its type")])
S("strconv.FormatInt", "Mengubah int64 menjadi teks. Dipakai untuk mengisi klaim sub di JWT.", "Turns an int64 into text. Used for the JWT sub claim.",
  [("angkanya", "the number"), ("basis, biasanya 10", "the base, usually 10")], [("angka sebagai teks", "the number as text")])
S("strconv.ParseInt", "Mengubah teks menjadi int64. Gagal kalau teksnya bukan angka, misalnya \"abc\".", "Turns text into an int64. Fails if the text is not a number, e.g. \"abc\".",
  [("teksnya", "the text"), ("basis, biasanya 10", "the base, usually 10"), ("ukuran bit, di sini 64", "the bit size, here 64")], [("angkanya", "the number"), ("error kalau bukan angka", "an error if it is not a number")])
S("strings.Contains", "true kalau substr ada di dalam s.", "true if substr is inside s.", [("teks yang dicari di dalamnya", "the text to search in"), ("teks yang dicari", "the text to look for")], [("true kalau ketemu", "true if found")])
S("strings.CutPrefix", "Membuang awalan kalau ada. Dipakai untuk mengambil token dari \"Bearer <token>\".", "Removes a prefix if present. Used to take the token out of \"Bearer <token>\".",
  [("teks asal", "the source text"), ("awalan, di sini \"Bearer \"", "the prefix, here \"Bearer \"")], [("teks tanpa awalan", "the text without the prefix"), ("true kalau awalannya ada", "true if the prefix was there")])
S("strings.NewReader", "Membuat reader dari string. Di test dipakai sebagai body request JSON.", "Creates a reader from a string. The tests use it as a JSON request body.",
  [("teksnya", "the text")], [("reader baru", "the new reader")])
S("strings.Repeat", "Mengulang teks n kali. Di test membuat file yang sengaja terlalu besar.", "Repeats text n times. The tests use it to make a file that is deliberately too big.",
  [("teks yang diulang", "the text to repeat"), ("jumlah ulangan", "how many times")], [("teks hasil", "the result")])
S("strings.Split", "Memecah teks di setiap pemisah. Dipakai untuk membaca header Accept-Language.", "Splits text at every separator. Used to read the Accept-Language header.",
  [("teks asal", "the source text"), ("pemisah, di sini \",\"", "the separator, here \",\"")], [("potongan-potongan", "the pieces")])
S("strings.SplitN", "Memecah teks menjadi paling banyak n potongan. [0] = bagian sebelum pemisah pertama.",
  "Splits text into at most n pieces. [0] = the part before the first separator.",
  [("teks asal", "the source text"), ("pemisah", "the separator"), ("jumlah potongan maksimal", "the maximum number of pieces")], [("potongan-potongan", "the pieces")])
S("sync.RWMutex", "Kunci untuk data yang dipakai banyak goroutine: banyak pembaca boleh bersamaan, penulis harus sendirian.",
  "A lock for data shared by goroutines: many readers at once, but a writer must be alone.")
S("sync.RWMutex.Lock", "Kunci untuk menulis: menunggu sampai tidak ada pembaca atau penulis lain.", "Locks for writing: waits until no other reader or writer is in.")
S("sync.RWMutex.RLock", "Kunci untuk membaca: boleh bersamaan dengan pembaca lain.", "Locks for reading: other readers may hold it too.")
S("sync.RWMutex.RUnlock", "Melepas kunci baca.", "Releases the read lock.")
S("sync.RWMutex.Unlock", "Melepas kunci tulis.", "Releases the write lock.")
S("testing.T", "Objek test: dipakai untuk melaporkan kegagalan dan membuat subtest.", "The test object: used to report failures and make subtests.")
S("testing.T.Run", "Menjalankan subtest dengan nama sendiri, jadi setiap kasus di tabel tampil terpisah di output go test.",
  "Runs a named subtest, so every table case shows up separately in the go test output.",
  [("nama subtest", "the subtest name"), ("fungsi subtest", "the subtest func")], [("true kalau subtest lulus", "true if the subtest passed")])
S("testing.common.Error", "Mencatat kegagalan lalu lanjut ke baris berikutnya.", "Records a failure and keeps going.", [("pesannya", "the message")])
S("testing.common.Errorf", "Mencatat kegagalan dengan format lalu lanjut ke baris berikutnya.", "Records a formatted failure and keeps going.",
  [("teks format", "the format text"), ("nilai untuk format", "values for the format")])
S("testing.common.Fatal", "Mencatat kegagalan lalu menghentikan test ini.", "Records a failure and stops this test.", [("pesannya", "the message")])
S("testing.common.Fatalf", "Mencatat kegagalan dengan format lalu menghentikan test ini.", "Records a formatted failure and stops this test.",
  [("teks format", "the format text"), ("nilai untuk format", "values for the format")])
S("testing.common.TempDir", "Folder sementara yang dihapus otomatis setelah test selesai. Dipakai sebagai folder upload di test.",
  "A temporary folder removed automatically after the test. The tests use it as the upload folder.", results=[("path folder", "the folder path")])
S("time.Hour", "Satu jam.", "One hour.")
S("time.Minute", "Satu menit.", "One minute.")
S("time.Since", "Berapa lama sejak waktu tertentu. Dipakai untuk mengukur latency request.", "How long since a given time. Used to measure request latency.",
  [("waktu mulai", "the start time")], [("lama waktu", "the duration")])

# ---------------- more libraries ----------------
S("cors.Config", "Aturan CORS: origin, method, dan header mana yang boleh dipakai browser dari domain lain.",
  "The CORS rules: which origins, methods and headers a browser on another domain may use.")
S("cors.Config.AllowHeaders", "Header request yang boleh dikirim browser.", "The request headers the browser may send.")
S("cors.Config.AllowMethods", "Method HTTP yang boleh dipakai browser.", "The HTTP methods the browser may use.")
S("cors.Config.AllowOrigins", "Website (origin) yang boleh memanggil API dari browser.", "The websites (origins) allowed to call the API from a browser.")
S("cors.Config.ExposeHeaders", "Header response yang boleh dibaca JavaScript.", "The response headers JavaScript may read.")
S("cors.Config.MaxAge", "Berapa lama browser menyimpan hasil preflight (OPTIONS).", "How long the browser keeps a preflight (OPTIONS) result.")
S("cors.New", "Membuat middleware CORS dari aturan. Ia menjawab preflight OPTIONS dan menambah header Access-Control-*.",
  "Creates the CORS middleware from the rules. It answers OPTIONS preflights and adds the Access-Control-* headers.",
  [("aturan CORS", "the CORS rules")], [("middleware Gin", "the Gin middleware")])
S("gin.Context.FormFile", "Mengambil satu file dari form multipart berdasarkan nama field.", "Gets one file from a multipart form by field name.",
  [("nama field, di sini \"image\"", "the field name, here \"image\"")], [("keterangan file", "the file's header"), ("error, misalnya http.ErrMissingFile", "an error, e.g. http.ErrMissingFile")])
S("gin.Context.FullPath", "Pola route yang cocok, misalnya /products/:id (bukan /products/7). Kosong kalau route tidak ada.",
  "The matched route pattern, e.g. /products/:id (not /products/7). Empty if no route matched.", results=[("pola route", "the route pattern")])
S("gin.Context.GetString", "Membaca nilai string yang disimpan dengan c.Set. Kosong kalau tidak ada.", "Reads a string stored with c.Set. Empty if missing.",
  [("key, misalnya \"request_id\"", "the key, e.g. \"request_id\"")], [("nilainya", "the value")])
S("gin.Context.MultipartForm", "Membaca seluruh form multipart (semua field dan file).", "Reads the whole multipart form (every field and file).",
  results=[("form yang terbaca", "the parsed form"), ("error kalau body bukan multipart atau terlalu besar", "an error if the body is not multipart or too big")])
S("gin.Context.Param", "Membaca path parameter, misalnya :id di /products/:id.", "Reads a path parameter, e.g. :id in /products/:id.",
  [("nama parameter tanpa titik dua", "the parameter name without the colon")], [("isinya sebagai teks", "its value as text")])
S("gin.Context.Set", "Menyimpan nilai untuk handler berikutnya di request yang sama, misalnya user_id atau request_id.",
  "Stores a value for later handlers in the same request, e.g. user_id or request_id.", [("key", "the key"), ("nilai", "the value")])
S("gin.CustomRecovery", "Middleware penangkap panic dengan fungsi buatan sendiri. Di sini panic diteruskan ke ErrorHandler lewat handler.Panic.",
  "Panic-catching middleware with your own func. Here the panic goes to ErrorHandler through handler.Panic.",
  [("fungsi yang dipanggil saat panic", "the func called on a panic")], [("middleware Gin", "the Gin middleware")])
S("gin.Engine.HandleMethodNotAllowed", "Kalau true, path yang ada dengan method salah dijawab 405, bukan 404.", "When true, a known path with the wrong method gets 405, not 404.")
S("gin.Engine.NoMethod", "Handler untuk method yang tidak diizinkan (butuh HandleMethodNotAllowed = true).", "The handler for a method that is not allowed (needs HandleMethodNotAllowed = true).",
  [VARIADIC_H])
S("gin.Engine.NoRoute", "Handler untuk path yang tidak terdaftar (404).", "The handler for unknown paths (404).", [VARIADIC_H])
S("gin.Engine.ServeHTTP", "Menjawab satu request. Di test dipanggil langsung dengan request dan recorder palsu.",
  "Answers one request. The tests call it directly with a fake request and recorder.", [("penulis response", "the response writer"), ("request", "the request")])
S("gin.Error.IsType", "Mengecek jenis error Gin, misalnya gin.ErrorTypeBind.", "Checks the Gin error's type, e.g. gin.ErrorTypeBind.",
  [("jenis yang dicek", "the type to check")], [("true kalau cocok", "true if it matches")])
S("gin.Error.SetType", "Menandai jenis error. Handler menandai error binding supaya ErrorHandler menjawab 400.",
  "Marks the error's type. Handlers mark binding errors so ErrorHandler answers 400.", [("jenis error", "the error type")], [("error yang sama", "the same error")])
S("gin.ErrorTypeBind", "Jenis error Gin untuk kegagalan binding (JSON rusak, tipe salah).", "The Gin error type for binding failures (broken JSON, wrong type).")
S("gin.IRouter", "Interface untuk mendaftarkan route dan grup. *gin.Engine memenuhinya.", "The interface for registering routes and groups. *gin.Engine satisfies it.")
S("gin.IRouter.Group", "Membuat grup route dengan awalan path yang sama, misalnya /products.", "Creates a route group with a shared path prefix, e.g. /products.",
  [("awalan path", "the path prefix"), VARIADIC_H], [("grup route", "the route group")])
S("gin.IRoutes.POST", "Mendaftarkan route untuk method POST.", "Registers a route for the POST method.", [("path relatif", "the relative path"), VARIADIC_H], [IROUTES])
S("gin.ResponseWriter.Status", "Status yang sudah (atau akan) dikirim.", "The status that was (or will be) sent.", results=[("kode status", "the status code")])
S("gin.ResponseWriter.Written", "true kalau response sudah ditulis. ErrorHandler tidak menulis dua kali.", "true if the response was already written. ErrorHandler never writes twice.",
  results=[("true kalau sudah ditulis", "true if already written")])
S("gin.RouterGroup.Static", "Menyajikan file dari folder, di sini /uploads/... dari folder upload.", "Serves files from a folder, here /uploads/... from the upload folder.",
  [("awalan URL", "the URL prefix"), ("folder di disk", "the folder on disk")], [IROUTES])
S("gin.TestMode", "Konstanta mode \"test\" untuk gin.SetMode.", "The \"test\" mode constant for gin.SetMode.")
S("en.New", "Data bahasa Inggris (angka, plural) untuk penerjemah.", "English locale data (numbers, plurals) for the translator.", results=[("locale en", "the en locale")])
S("id.New", "Data bahasa Indonesia untuk penerjemah.", "Indonesian locale data for the translator.", results=[("locale id", "the id locale")])
S("ut.New", "Membuat kumpulan penerjemah. Argumen pertama adalah bahasa cadangan.", "Creates the set of translators. The first argument is the fallback language.",
  [("bahasa cadangan", "the fallback language"), ("bahasa yang didukung", "the supported languages")], [("kumpulan penerjemah", "the translator set")])
S("ut.Translator", "Penerjemah untuk satu bahasa.", "The translator for one language.")
S("ut.UniversalTranslator", "Kumpulan penerjemah untuk semua bahasa yang didukung (en dan id).", "The set of translators for every supported language (en and id).")
S("ut.UniversalTranslator.FindTranslator", "Mencari penerjemah pertama yang cocok dari daftar bahasa; kalau tidak ada, memakai bahasa cadangan.",
  "Finds the first matching translator from a list of languages; if none, it uses the fallback.",
  [("bahasa yang diinginkan, urut prioritas", "the wanted languages, in priority order")], [("penerjemahnya", "the translator"), ("true kalau ketemu", "true if one was found")])
S("ut.UniversalTranslator.GetTranslator", "Mengambil penerjemah satu bahasa.", "Gets the translator for one language.",
  [("kode bahasa, misalnya \"id\"", "the language code, e.g. \"id\"")], [("penerjemahnya", "the translator"), ("true kalau ketemu", "true if found")])
S("validator.FieldError.Translate", "Kalimat error untuk field ini dalam bahasa penerjemah, misalnya \"name is a required field\".",
  "The error sentence for this field in the translator's language, e.g. \"name is a required field\".", [("penerjemah", "the translator")], [("kalimat error", "the error sentence")])
S("en.RegisterDefaultTranslations", "Mendaftarkan kalimat error bahasa Inggris untuk semua aturan validasi.", "Registers the English error sentences for every validation rule.",
  [("validator", "the validator"), ("penerjemah en", "the en translator")], [ERR_NIL])
S("id.RegisterDefaultTranslations", "Mendaftarkan kalimat error bahasa Indonesia untuk semua aturan validasi.", "Registers the Indonesian error sentences for every validation rule.",
  [("validator", "the validator"), ("penerjemah id", "the id translator")], [ERR_NIL])
S("redis.Nil", "Error khusus dari GET saat key tidak ada. Ini normal (cache miss), bukan kerusakan.", "The special GET error when the key does not exist. It is normal (a cache miss), not a failure.")
S("redis.Options.Dialer", "Fungsi pembuka koneksi. Di test diganti dengan fungsi yang selalu gagal, supaya test tidak butuh Redis.",
  "The func that opens connections. The tests replace it with one that always fails, so they need no Redis.")
S("redis.Options.DialerRetries", "Berapa kali mencoba membuka koneksi.", "How many times to try opening a connection.")
S("redis.Options.MaxRetries", "Berapa kali perintah diulang setelah gagal; -1 = tidak diulang.", "How many times a failed command is retried; -1 = never.")
S("logging.Disable", "Mematikan log bawaan library go-redis.", "Turns off the go-redis library's own logs.")
S("gorm.DB.Select", "Memilih kolom yang dipakai. Bersama Updates: hanya name dan price yang diubah.", "Picks the columns to use. With Updates: only name and price change.",
  [("kolom pertama", "the first column"), ("kolom lainnya", "more columns")], [(TX_ID, TX_EN)])
S("gorm.DB.Updates", "UPDATE kolom dari struct, untuk baris yang dipilih Model.", "UPDATEs columns from a struct, for the row chosen by Model.",
  [("nilai baru, di sini p", "the new values, here p")], [(TX_ID, TX_EN)])

# ---------------- this project (toko, step 53 of the slides) ----------------
OWN_CFG = ("berisi bagian config untuk {id}", "the config section for {en}")
S("config.Config", "Struct seluruh config aplikasi. Setiap field adalah satu bagian config.yaml; diisi oleh config.Load.",
  "The struct for the whole app config. Each field is one section of config.yaml; filled by config.Load.")
for name, id_, en in [("ServerConfig", "server HTTP (alamat, mode Gin, batas waktu request, jeda drain saat berhenti)", "the HTTP server (address, Gin mode, request time limit, drain delay when stopping)"),
                      ("DatabaseConfig", "database (DSN PostgreSQL dan connection pool)", "the database (PostgreSQL DSN and connection pool)"),
                      ("RedisConfig", "Redis (alamat dan batas waktu)", "Redis (address and time limits)"),
                      ("CacheConfig", "cache (berapa lama produk, dan tanda \"tidak ada\", disimpan di Redis)", "the cache (how long a product, and the \"missing\" marker, stays in Redis)"),
                      ("CORSConfig", "CORS (website yang boleh memanggil API dari browser)", "CORS (websites allowed to call the API from a browser)"),
                      ("RateConfig", "rate limit (batas per menit: umum, login per IP, login per email)", "the rate limit (per minute: general, login per IP, login per email)"),
                      ("AuthConfig", "login (kunci rahasia JWT, umur access token dan refresh token)", "login (the JWT secret, access and refresh token lifetimes)"),
                      ("UploadConfig", "upload (folder, ukuran maksimal, jumlah file)", "uploads (folder, maximum size, number of files)")]:
    S("config." + name, "Struct " + OWN_CFG[0].format(id=id_) + ".", "Struct for " + OWN_CFG[1].format(en=en) + ".")
S("config.Load", "Membaca config.yaml lalu menimpanya dengan environment variable APP_* (misalnya APP_DATABASE_DSN).",
  "Reads config.yaml, then overrides it with APP_* environment variables (e.g. APP_DATABASE_DSN).",
  [("path file config", "the config file path")], [("config yang sudah terisi", "the filled config"), ("error kalau file atau formatnya bermasalah", "an error for a bad file or format")])

S("apperror.AppError", "Error yang sudah membawa jawabannya sendiri: status HTTP, code, dan pesan untuk client. ErrorHandler tinggal mengirimnya.",
  "An error that carries its own answer: the HTTP status, a code and a message for the client. ErrorHandler just sends it.")
S("apperror.AppError.Error", "Teks error untuk log: code ditambah penyebab aslinya (atau pesannya).", "The error text for logs: the code plus the original cause (or the message).",
  results=[("teks error", "the error text")])
S("apperror.AppError.Unwrap", "Mengembalikan penyebab asli, supaya errors.Is/As tetap bisa menemukannya.", "Returns the original cause, so errors.Is/As can still find it.",
  results=[("penyebab asli, boleh nil", "the original cause, may be nil")])
S("apperror.New", "Membuat *AppError. Contoh: apperror.New(400, \"bad_request\", \"id must be a number\", err).",
  "Creates an *AppError. Example: apperror.New(400, \"bad_request\", \"id must be a number\", err).",
  [("status HTTP, misalnya http.StatusBadRequest", "the HTTP status, e.g. http.StatusBadRequest"), ("code untuk program client, misalnya \"no_file\"", "a code for client programs, e.g. \"no_file\""),
   ("pesan untuk manusia", "a message for people"), ("penyebab asli untuk log; boleh nil", "the original cause, for logs; may be nil")], [("error baru", "the new error")])

S("model.ProductInput", "Body JSON untuk POST dan PUT /products, dengan aturan validasi di tag binding. Client tidak bisa mengirim ID.",
  "The JSON body for POST and PUT /products, with validation rules in the binding tags. The client cannot send an ID.")
S("model.ErrNotFound", "Error sentinel: produk (atau user) tidak ada. ErrorHandler mengubahnya menjadi 404.", "Sentinel error: the product (or user) does not exist. ErrorHandler turns it into 404.")
S("model.AuthInput", "Body JSON untuk register dan login: email dan password, dengan aturan validasi.", "The JSON body for register and login: email and password, with validation rules.")
S("model.ErrEmailTaken", "Error sentinel: email sudah terdaftar. AuthService mengubahnya menjadi AppError 409.", "Sentinel error: the email is already registered. AuthService turns it into a 409 AppError.")

S("repository.ProductRepository", "Interface penyimpanan produk. Service hanya mengenal interface ini, jadi isinya bisa GORM (aplikasi) atau memory (test).",
  "The product storage interface. The service only knows this interface, so behind it can be GORM (the app) or memory (tests).")
PR = {
    "List": ("Mengambil produk yang namanya mengandung q dan id-nya lebih besar dari afterID, urut id, paling banyak limit (pagination keyset).",
             "Gets products whose name contains q and whose id is greater than afterID, ordered by id, at most limit (keyset pagination).",
             [(CTX_ID, CTX_EN), ("teks pencarian; kosong = semua", "the search text; empty = all"), ("id terakhir yang sudah dilihat; 0 = dari awal", "the last id already seen; 0 = from the start"), ("jumlah maksimal", "the maximum count")],
             [("daftar produk (slice kosong, bukan nil)", "the products (an empty slice, never nil)"), ("error database", "a database error")]),
    "Get": ("Mengambil satu produk; model.ErrNotFound kalau tidak ada.", "Gets one product; model.ErrNotFound if missing.",
            [(CTX_ID, CTX_EN), ("id produk", "the product id")], [("produknya", "the product"), ("model.ErrNotFound atau error database", "model.ErrNotFound or a database error")]),
    "Create": ("Menyimpan produk baru; p.ID terisi setelah berhasil.", "Saves a new product; p.ID is set on success.",
               [(CTX_ID, CTX_EN), ("produk baru", "the new product")], [ERR_NIL]),
    "Update": ("Mengubah name dan price; model.ErrNotFound kalau id tidak ada.", "Changes name and price; model.ErrNotFound if the id does not exist.",
               [(CTX_ID, CTX_EN), ("produk dengan ID dan data baru", "the product with its ID and new data")], [ERR_NIL]),
    "Delete": ("Menghapus produk; model.ErrNotFound kalau tidak ada.", "Deletes a product; model.ErrNotFound if missing.",
               [(CTX_ID, CTX_EN), ("id produk", "the product id")], [ERR_NIL]),
}
for m, (id_, en, ps, rs) in PR.items():
    S("repository.ProductRepository." + m, id_, en, ps, rs)
    S("repository.gormRepo." + m, "Versi PostgreSQL (GORM): " + id_[0].lower() + id_[1:], "PostgreSQL (GORM) version: " + en[0].lower() + en[1:], ps, rs)
    S("repository.memoryRepo." + m, "Versi memory: " + id_[0].lower() + id_[1:], "Memory version: " + en[0].lower() + en[1:], ps, rs)
S("repository.gormRepo", "ProductRepository yang menyimpan produk di PostgreSQL lewat GORM. Dipakai aplikasi.",
  "The ProductRepository that keeps products in PostgreSQL through GORM. Used by the app.")
S("repository.NewGorm", "Constructor gormRepo (dipanggil Wire). Mengembalikan interface, bukan struct.", "The gormRepo constructor (called by Wire). Returns the interface, not the struct.",
  [("koneksi GORM", "the GORM handle")], [("repository produk", "the product repository")])
S("repository.memoryRepo", "ProductRepository yang menyimpan produk di slice di memori. Dipakai test, jadi test tidak butuh database.",
  "The ProductRepository that keeps products in a slice in memory. Used by the tests, so they need no database.")
S("repository.NewMemory", "Membuat repository memory berisi dua produk awal: Kopi dan Teh.", "Creates a memory repository with two starting products: Kopi and Teh.",
  results=[("repository produk", "the product repository")])
S("repository.memoryRepo.index", "Posisi produk dengan id itu di slice, atau -1 kalau tidak ada.", "The position of the product with that id in the slice, or -1 if missing.",
  [("id produk", "the product id")], [("posisi di slice, atau -1", "the slice position, or -1")])
S("repository.UserRepository", "Interface penyimpanan user.", "The user storage interface.")
for name, lead_id, lead_en in [("UserRepository", "", ""), ("gormUserRepo", "Versi GORM: ", "GORM version: ")]:
    def low(x, lead):
        return lead + (x[0].lower() + x[1:] if lead else x)
    S(f"repository.{name}.Create", low("Menyimpan user baru; model.ErrEmailTaken kalau email sudah ada.", lead_id),
      low("Saves a new user; model.ErrEmailTaken if the email exists.", lead_en), [(CTX_ID, CTX_EN), ("user baru; ID terisi setelah berhasil", "the new user; its ID is set on success")], [ERR_NIL])
    S(f"repository.{name}.ByEmail", low("Mencari user berdasarkan email; model.ErrNotFound kalau tidak ada.", lead_id),
      low("Finds a user by email; model.ErrNotFound if missing.", lead_en), [(CTX_ID, CTX_EN), ("email (huruf kecil)", "the email (lower-case)")],
      [("user-nya", "the user"), ("model.ErrNotFound atau error database", "model.ErrNotFound or a database error")])
S("repository.gormUserRepo", "UserRepository yang menyimpan user di PostgreSQL lewat GORM.", "The UserRepository that keeps users in PostgreSQL through GORM.")
S("repository.NewGormUser", "Constructor gormUserRepo (dipanggil Wire).", "The gormUserRepo constructor (called by Wire).", [("koneksi GORM", "the GORM handle")], [("repository user", "the user repository")])

S("platform.NewRedis", "Membuat client Redis lalu PING untuk memastikan Redis bisa dihubungi.", "Creates a Redis client and PINGs it to make sure Redis is reachable.",
  [("config Redis", "the Redis config")], [("client Redis", "the Redis client"), ("cleanup yang menutup client", "a cleanup that closes it"), ("error kalau Redis tidak bisa dihubungi", "an error if Redis is unreachable")])
S("platform.NewLimiter", "Membuat rate limiter dari client Redis. Dibungkus fungsi sendiri supaya Wire bisa memakainya.",
  "Creates the rate limiter from the Redis client. Wrapped in its own func so Wire can use it.", [("client Redis", "the Redis client")], [("rate limiter", "the rate limiter")])

S("validation.Setup", "Menyiapkan validator Gin: nama field dari tag json/form, dan kalimat error dalam bahasa Inggris dan Indonesia.",
  "Sets up Gin's validator: field names from the json/form tags, and error sentences in English and Indonesian.",
  results=[("kumpulan penerjemah en + id", "the en + id translators"), ("error kalau validator Gin bukan go-playground", "an error if Gin's validator is not go-playground")])
S("validation.fieldName", "Nama field untuk pesan error: dari tag json, lalu form. Kosong berarti memakai nama Go.",
  "The field name for error messages: from the json tag, then form. Empty means the Go name is used.", [("field struct", "the struct field")], [("nama untuk pesan error", "the name for error messages")])
S("validation.Translator", "Memilih penerjemah dari header Accept-Language, misalnya \"id-ID,id;q=0.9\" memilih id. Bahasa lain memakai en.",
  "Picks a translator from the Accept-Language header, e.g. \"id-ID,id;q=0.9\" picks id. Other languages use en.",
  [("kumpulan penerjemah dari Setup", "the translators from Setup"), ("isi header Accept-Language", "the Accept-Language header")], [("penerjemah yang dipilih", "the chosen translator")])
S("validation.TestFieldName", "Test fieldName: memeriksa nama yang dihasilkan untuk tag json, form, json:\"-\", dan tanpa tag.",
  "Tests fieldName: checks the names it gives for json, form, json:\"-\" and no tag.", [("objek test", "the test object")])
S("validation.sample", "Struct contoh di dalam TestFieldName, satu field untuk setiap jenis tag.", "The sample struct inside TestFieldName, one field for each kind of tag.")

S("service.errBadLogin", "AppError 401 yang sama untuk email tidak terdaftar dan password salah, supaya orang tidak bisa menebak email mana yang terdaftar.",
  "The same 401 AppError for an unknown email and a wrong password, so nobody can guess which emails are registered.")
S("service.AuthService.Register", "Membuat user baru: email huruf kecil, password di-hash bcrypt. Email kembar menjadi AppError 409.",
  "Creates a new user: lower-case email, bcrypt-hashed password. A duplicate email becomes a 409 AppError.",
  [(CTX_ID, CTX_EN), ("email dan password dari body", "the email and password from the body")], [("user baru", "the new user"), ("AppError 409 atau error lain", "a 409 AppError or another error")])
S("service.ProductService.forget", "Menghapus cache satu produk setelah diubah atau dihapus. Gagal hapus hanya dicatat di log.",
  "Deletes one product's cache after it is changed or deleted. A failed delete is only logged.", [(CTX_ID, CTX_EN), ("id produk", "the product id")])
S("service.ProductService.Update", "Mengubah produk lalu menghapus cache-nya.", "Updates a product, then deletes its cache.",
  [(CTX_ID, CTX_EN), ("id produk", "the product id"), ("data baru dari body", "the new data from the body")], [("produk setelah diubah", "the updated product"), ("model.ErrNotFound atau error lain", "model.ErrNotFound or another error")])
S("service.ProductService.Delete", "Menghapus produk lalu menghapus cache-nya.", "Deletes a product, then deletes its cache.", [(CTX_ID, CTX_EN), ("id produk", "the product id")], [ERR_NIL])
S("service.allowedTypes", "Jenis file yang boleh di-upload dan ekstensi yang dipakai: PNG → .png, JPEG → .jpg.", "The file types allowed for upload and the extension used: PNG → .png, JPEG → .jpg.")
S("service.UploadService", "Logika upload gambar: cek jumlah, ukuran, dan jenis file, lalu simpan dengan nama acak.",
  "The image upload logic: check the count, size and type of the files, then save them under random names.")
S("service.NewUploadService", "Constructor UploadService (dipanggil Wire).", "The UploadService constructor (called by Wire).", [("config upload", "the upload config")], [("service baru", "the new service")])
S("service.UploadService.MaxBody", "Batas ukuran body request: jumlah file × ukuran maksimal + 1 MiB untuk sisa form.", "The request body limit: files × maximum size + 1 MiB for the rest of the form.",
  results=[("batas dalam byte", "the limit in bytes")])
S("service.UploadService.check", "Memeriksa satu file: ukuran, lalu jenisnya dari 512 byte pertama (bukan dari nama file).",
  "Checks one file: its size, then its type from the first 512 bytes (not from the file name).", [("file", "the file")], [("ekstensi, misalnya .png", "the extension, e.g. .png"), ("AppError 413/415 atau error lain", "a 413/415 AppError or another error")])
S("service.UploadService.save", "Menyimpan satu file dengan nama acak. File yang tertulis sebagian dihapus.", "Saves one file under a random name. A half-written file is deleted.",
  [("file", "the file"), ("ekstensi", "the extension")], [("nama file baru", "the new file name"), ("error kalau gagal", "an error on failure")])
S("service.randomName", "Nama file acak: 16 karakter hex ditambah ekstensi, misalnya 3f9a…c1.png.", "A random file name: 16 hex characters plus the extension, e.g. 3f9a…c1.png.",
  [("ekstensi", "the extension")], [("nama file", "the file name")])

MW = ("middleware Gin", "the Gin middleware")
S("middleware.unauthorized", "Menolak request dengan 401 dan body error JSON.", "Rejects the request with 401 and a JSON error body.", [GIN_C, ("pesan untuk client", "the message for the client")])
S("middleware.RequestID", "Middleware yang memberi setiap request sebuah ID (dari header X-Request-ID atau acak) untuk log dan response.",
  "The middleware that gives every request an ID (from the X-Request-ID header, or random) for logs and the response.", results=[MW])
S("middleware.Timeout", "Middleware batas waktu: context request dibatalkan setelah d, jadi query database ikut berhenti.",
  "The time-limit middleware: the request context is cancelled after d, so database queries stop too.", [("batas waktu, misalnya 5s", "the time limit, e.g. 5s")], [MW])
S("middleware_test.TestErrorHandler", "Test tabel untuk ErrorHandler: setiap jenis error harus menghasilkan status dan body yang tepat.",
  "A table test for ErrorHandler: each kind of error must give the right status and body.", [("objek test", "the test object")])

S("handler.NewAuthHandler", "Constructor AuthHandler (dipanggil Wire).", "The AuthHandler constructor (called by Wire).", [("service auth", "the auth service")], [("handler baru", "the new handler")])
S("handler.AuthHandler.register", "POST /auth/register: bind body, panggil service, jawab 201 dengan user baru.", "POST /auth/register: binds the body, calls the service, answers 201 with the new user.", [GIN_C])
S("handler.ProductHandler", "Handler HTTP untuk produk.", "The HTTP handlers for products.")
for m, id_, en in [("list", "GET /products: daftar produk (query q dan limit).", "GET /products: the product list (q and limit query)."),
                   ("get", "GET /products/:id: satu produk, dengan header X-Cache.", "GET /products/:id: one product, with an X-Cache header."),
                   ("create", "POST /products (admin): tambah produk, jawab 201.", "POST /products (admin): adds a product, answers 201."),
                   ("update", "PUT /products/:id (admin): ubah produk.", "PUT /products/:id (admin): updates a product."),
                   ("delete", "DELETE /products/:id (admin): hapus produk, jawab 204.", "DELETE /products/:id (admin): deletes a product, answers 204.")]:
    S("handler.ProductHandler." + m, "Handler " + id_, "Handler " + en, [GIN_C])
S("handler.paramID", "Membaca :id dari path sebagai angka. Kalau bukan angka, mencatat AppError 400 dan mengembalikan false.",
  "Reads :id from the path as a number. If it is not a number, it records a 400 AppError and returns false.", [GIN_C], [("id-nya", "the id"), ("false kalau bukan angka", "false if it is not a number")])
S("handler.Panic", "Dipanggil gin.CustomRecovery saat panic: panic dicatat sebagai error biasa supaya ErrorHandler menjawab 500 JSON.",
  "Called by gin.CustomRecovery on a panic: it records the panic as a normal error so ErrorHandler answers a 500 JSON.", [GIN_C, ("nilai panic", "the panic value")])
S("handler.NoRoute", "Handler untuk path yang tidak ada: AppError 404 route_not_found.", "The handler for unknown paths: a 404 route_not_found AppError.", [GIN_C])
S("handler.NoMethod", "Handler untuk method yang salah: AppError 405 method_not_allowed.", "The handler for a wrong method: a 405 method_not_allowed AppError.", [GIN_C])
S("handler.UploadHandler", "Handler HTTP untuk upload gambar.", "The HTTP handlers for image uploads.")
S("handler.NewUploadHandler", "Constructor UploadHandler (dipanggil Wire).", "The UploadHandler constructor (called by Wire).", [("service upload", "the upload service")], [("handler baru", "the new handler")])
S("handler.UploadHandler.single", "POST /images: satu file di field image, jawab 201 dengan url-nya.", "POST /images: one file in the image field, answers 201 with its url.", [GIN_C])
S("handler.UploadHandler.many", "POST /images/many: beberapa file di field images, jawab 201 dengan daftar url.", "POST /images/many: several files in the images field, answers 201 with the urls.", [GIN_C])
S("handler.formError", "Mengubah error baca form menjadi AppError: 413 terlalu besar, 400 tanpa file, 400 bukan multipart.",
  "Turns a form-reading error into an AppError: 413 too large, 400 no file, 400 not multipart.", [("error dari FormFile/MultipartForm", "the error from FormFile/MultipartForm")], [("AppError", "the AppError")])

S("server.NewHTTPServer", "Membuat *http.Server dengan alamat dari config, router Gin, dan empat batas waktu.", "Builds the *http.Server with the address from config, the Gin router and four timeouts.",
  [("config server", "the server config"), ("router Gin", "the Gin router")], [("server HTTP", "the HTTP server")])
S("server_test.secret", "Kunci JWT khusus test.", "The JWT secret used only in tests.")
S("server_test.newTestRouter", "Router lengkap untuk test: repository memory dan Redis palsu yang selalu gagal, jadi test tidak butuh database atau Redis.",
  "A full router for tests: a memory repository and a fake Redis that always fails, so the tests need no database or Redis.", [("objek test", "the test object")], [("router", "the router")])
S("server_test.TestProductRoutes", "Test tabel untuk route produk dan error: status dan body harus persis sama.", "A table test for the product routes and errors: the status and body must match exactly.", [("objek test", "the test object")])
S("server_test.TestValidationLanguage", "Test pesan validasi mengikuti header Accept-Language (en, id, header browser, bahasa yang tidak didukung).",
  "Tests that validation messages follow the Accept-Language header (en, id, a browser header, an unsupported language).", [("objek test", "the test object")])
S("server_test.TestGetSetsCacheHeader", "Test GET /products/1 mengirim X-Cache: MISS dan X-Request-ID.", "Tests that GET /products/1 sends X-Cache: MISS and X-Request-ID.", [("objek test", "the test object")])
S("server_test.pngHead", "8 byte pertama setiap file PNG. Cukup untuk membuat http.DetectContentType menjawab image/png.",
  "The first 8 bytes of every PNG file. Enough for http.DetectContentType to answer image/png.")
S("server_test.multipartBody", "Membuat body multipart untuk test upload: dengan satu file, atau hanya field teks.", "Builds a multipart body for the upload tests: with one file, or only a text field.",
  [("objek test", "the test object"), ("nama file; kosong = tanpa file", "the file name; empty = no file"), ("isi file", "the file content")], [("body", "the body"), ("header Content-Type", "the Content-Type header")])
S("server_test.TestUpload", "Test tabel untuk POST /images: file valid, file teks bernama .png, file terlalu besar, tanpa file, tanpa token.",
  "A table test for POST /images: a valid file, a text file named .png, a file too large, no file, no token.", [("objek test", "the test object")])

S("builtin.error.Error", "Method satu-satunya di interface error: teks error.", "The only method of the error interface: the error text.", results=[("teks error", "the error text")])

# ---------------- this project, steps 34 to 53 of the slides ----------------
S("config.Config.Validate", "Memeriksa semua nilai config saat start (alamat, mode, pool, TTL, secret, batas upload, dll.). Semua kesalahan dikumpulkan dengan errors.Join, jadi bisa diperbaiki sekaligus.",
  "Checks every config value at start (addresses, mode, pool, TTLs, secret, upload limits, etc.). All mistakes are collected with errors.Join, so they can be fixed at once.",
  results=[("nil kalau semua benar, atau gabungan semua kesalahan", "nil if everything is right, or all the mistakes joined")])
S("config.exampleSecret", "Nilai contoh auth.secret di config.yaml. Semua orang bisa membacanya, jadi Validate menolaknya: secret asli diisi lewat APP_AUTH_SECRET.",
  "The example auth.secret value in config.yaml. Anyone can read it, so Validate rejects it: the real secret comes from APP_AUTH_SECRET.")
S("di.InitializeApp", "Merakit seluruh aplikasi dari config: database (dengan migration), Redis, repository, service, handler, router, health check, sampai *server.App. Isinya dibuat Wire di wire_gen.go.",
  "Assembles the whole app from config: the database (with migrations), Redis, repositories, services, handlers, the router, health checks, up to *server.App. Its body is generated by Wire in wire_gen.go.",
  [("config dari config.Load", "the config from config.Load")],
  [("aplikasi: http.Server dan Health", "the app: http.Server and Health"), ("cleanup: tutup database lalu Redis", "the cleanup: close the database, then Redis"), ("error kalau satu langkah gagal", "an error if a step fails")])

S("logging.ctxKey", "Tipe kosong khusus untuk key context. Karena tipenya milik package ini, key-nya tidak bisa bentrok dengan key package lain.",
  "An empty type used only as a context key. Because the type belongs to this package, the key cannot clash with keys from other packages.")
S("logging.With", "Menitipkan logger ke context. Dipanggil middleware Logger, dengan logger yang sudah membawa request_id.",
  "Stores a logger in the context. Called by the Logger middleware, with a logger that already carries request_id.",
  [(CTX_ID, CTX_EN), ("logger yang dititipkan", "the logger to store")], [("context baru yang membawa logger", "a new context carrying the logger")])
S("logging.From", "Mengambil logger dari context, misalnya di service. Kalau tidak ada, memakai slog.Default().",
  "Gets the logger from the context, e.g. in a service. If there is none, slog.Default() is used.",
  [(CTX_ID, CTX_EN)], [("logger request ini (dengan request_id), atau logger bawaan", "this request's logger (with request_id), or the default logger")])

S("migrations.files", "Semua file .sql di folder migrations, dimasukkan ke dalam program saat build lewat //go:embed. Program tidak butuh folder itu saat dijalankan.",
  "Every .sql file in the migrations folder, built into the program through //go:embed. The program does not need that folder at run time.")
S("migrations.Up", "Menjalankan file migration yang belum pernah dijalankan, urut dari nomor terkecil. goose mencatat yang sudah jalan di tabel goose_db_version, dan kunci PostgreSQL mencegah dua server migrate bersamaan.",
  "Runs the migration files that have not run yet, in number order. goose records the ones already run in the goose_db_version table, and a PostgreSQL lock stops two servers from migrating at once.",
  [(CTX_ID, CTX_EN), ("koneksi *sql.DB di balik GORM", "the *sql.DB connection behind GORM")], [ERR_NIL])

S("model.RoleCustomer", "Role pembeli: setiap user baru mendapat role ini.", "The buyer role: every new user gets this role.")
S("model.RoleAdmin", "Role admin: satu-satunya yang boleh membuat, mengubah, dan menghapus produk serta upload gambar. Dipasang langsung di database.",
  "The admin role: the only one allowed to create, change and delete products and upload images. Set directly in the database.")
S("model.Tokens", "Response login dan refresh: access_token (JWT), refresh_token, token_type (Bearer), dan expires_in (umur access token dalam detik).",
  "The login and refresh response: access_token (JWT), refresh_token, token_type (Bearer) and expires_in (the access token's lifetime in seconds).")
S("model.RefreshInput", "Body JSON untuk POST /auth/refresh dan /auth/logout: refresh_token, wajib diisi.",
  "The JSON body for POST /auth/refresh and /auth/logout: refresh_token, required.")

for name, lead_id, lead_en in [("ProductRepository", "", ""), ("gormRepo", "Versi PostgreSQL (GORM): ", "PostgreSQL (GORM) version: "), ("memoryRepo", "Versi memory: ", "Memory version: ")]:
    i_ = "Mengisi image_url satu produk dan mengembalikan produk terbaru; model.ErrNotFound kalau id tidak ada."
    e_ = "Sets one product's image_url and returns the updated product; model.ErrNotFound if the id does not exist."
    S(f"repository.{name}.UpdateImage", lead_id + (i_[0].lower() + i_[1:] if lead_id else i_), lead_en + (e_[0].lower() + e_[1:] if lead_en else e_),
      [(CTX_ID, CTX_EN), ("id produk", "the product id"), ("URL gambar, misalnya /uploads/3f9a….png", "the image URL, e.g. /uploads/3f9a….png")],
      [("produk setelah diubah", "the updated product"), ("model.ErrNotFound atau error database", "model.ErrNotFound or a database error")])
for name, lead_id, lead_en in [("UserRepository", "", ""), ("gormUserRepo", "Versi GORM: ", "GORM version: ")]:
    S(f"repository.{name}.ByID", lead_id + ("m" if lead_id else "M") + "encari user berdasarkan id; model.ErrNotFound kalau tidak ada. Dipakai saat refresh, supaya role selalu yang terbaru.",
      lead_en + ("f" if lead_en else "F") + "inds a user by id; model.ErrNotFound if missing. Used on refresh, so the role is always the latest.",
      [(CTX_ID, CTX_EN), ("id user", "the user id")], [("user-nya", "the user"), ("model.ErrNotFound atau error database", "model.ErrNotFound or a database error")])

S("validation.indonesian", "Terjemahan bahasa Indonesia untuk pesan error buatan kita. Key-nya kalimat bahasa Inggris yang ditulis di kode; {0}, {1} adalah isian, misalnya nama file.",
  "Indonesian translations of our own error messages. The keys are the English sentences written in the code; {0}, {1} are values filled in, e.g. a file name.")
S("validation.Message", "Menerjemahkan satu pesan error ke bahasa trans dan mengisi {0}, {1}. Kalau tidak ada terjemahan (misalnya bahasa Inggris), kalimat aslinya dipakai.",
  "Translates one error message into trans's language and fills in {0}, {1}. If there is no translation (e.g. English), the original sentence is used.",
  [("penerjemah bahasa client", "the client's language translator"), ("kalimat bahasa Inggris", "the English sentence"), ("isian untuk {0}, {1}, …", "values for {0}, {1}, …")],
  [("pesan dalam bahasa client", "the message in the client's language")])

S("service.AuthService", "Logika akun: register, login (dengan batas percobaan per email), refresh token, logout, dan memeriksa access token JWT.",
  "The account logic: register, login (with an attempt limit per email), refresh tokens, logout, and checking JWT access tokens.")
S("service.errBadRefresh", "AppError 401 untuk refresh token yang tidak dikenal, sudah dipakai, sudah logout, atau kedaluwarsa. Semua dijawab sama.",
  "The 401 AppError for a refresh token that is unknown, already used, logged out or expired. All get the same answer.")
S("service.NewAuthService", "Constructor AuthService (dipanggil Wire). Sekali saat start, membuat hash bcrypt palsu untuk login dengan email yang tidak terdaftar.",
  "The AuthService constructor (called by Wire). Once at start, it makes a fake bcrypt hash for logins with an unregistered email.",
  [("repository user", "the user repository"), ("client Redis, tempat refresh token", "the Redis client, where refresh tokens live"), ("limiter Redis untuk batas login per email", "the Redis limiter for the per-email login limit"),
   ("config rate (login_email_per_minute)", "the rate config (login_email_per_minute)"), ("config auth: secret dan umur token", "the auth config: secret and token lifetimes")], [("service baru", "the new service")])
S("service.AuthService.Login", "Mengecek batas percobaan per email, lalu email dan password. Email tidak terdaftar tetap menjalankan bcrypt dengan hash palsu, supaya lamanya sama.",
  "Checks the per-email attempt limit, then the email and password. An unregistered email still runs bcrypt against a fake hash, so it takes as long.",
  [(CTX_ID, CTX_EN), ("email dan password dari body", "the email and password from the body")], [("access token dan refresh token", "the access token and refresh token"), ("errBadLogin, AppError 429, atau error lain", "errBadLogin, a 429 AppError, or another error")])
S("service.AuthService.Refresh", "Menukar refresh token dengan pasangan token baru. GETDEL membuat token lama langsung tidak berlaku (rotasi), dan role dibaca ulang dari database.",
  "Exchanges a refresh token for a new token pair. GETDEL makes the old token stop working at once (rotation), and the role is read again from the database.",
  [(CTX_ID, CTX_EN), ("refresh token dari body", "the refresh token from the body")], [("pasangan token baru", "the new token pair"), ("errBadRefresh atau error lain", "errBadRefresh or another error")])
S("service.AuthService.Logout", "Menghapus refresh token dari Redis. Access token yang sudah ada tetap berlaku sampai kedaluwarsa (paling lama token_ttl).",
  "Deletes the refresh token from Redis. An access token already handed out stays valid until it expires (at most token_ttl).",
  [(CTX_ID, CTX_EN), ("refresh token dari body", "the refresh token from the body")], [ERR_NIL])
S("service.AuthService.issue", "Membuat access token (JWT) dan refresh token acak untuk user. Yang disimpan di Redis hanya hash SHA-256 refresh token, dengan TTL refresh_ttl.",
  "Creates an access token (JWT) and a random refresh token for the user. Only the refresh token's SHA-256 hash is stored in Redis, with a refresh_ttl TTL.",
  [(CTX_ID, CTX_EN), ("user yang login", "the user logging in")], [("pasangan token", "the token pair"), ("error kalau penandatanganan atau Redis gagal", "an error if signing or Redis fails")])
S("service.refreshKey", "Key Redis untuk satu refresh token: toko:refresh: ditambah hash SHA-256-nya. Kalau isi Redis bocor, token aslinya tetap tidak diketahui.",
  "The Redis key for one refresh token: toko:refresh: plus its SHA-256 hash. If Redis contents leak, the real tokens stay unknown.",
  [("refresh token", "the refresh token")], [("key Redis, misalnya toko:refresh:3f2a…", "the Redis key, e.g. toko:refresh:3f2a…")])
S("service.claims", "Isi access token: role ditambah klaim standar (sub = id user, exp, iat).", "The access token's contents: role plus the standard claims (sub = user id, exp, iat).")
S("service.AuthService.newToken", "Membuat JWT HS256 berisi id user (sub), role, waktu dibuat, dan waktu kedaluwarsa (token_ttl).",
  "Creates an HS256 JWT holding the user id (sub), role, issued-at and expiry (token_ttl).", [("user pemilik token", "the token's user")], [("token", "the token"), ("error kalau penandatanganan gagal", "an error if signing fails")])
S("service.AuthService.ParseToken", "Memeriksa access token (tanda tangan, algoritma HS256, exp wajib ada) lalu mengambil id user dan role.",
  "Checks an access token (signature, HS256 algorithm, exp required), then reads the user id and role.",
  [("token dari header Authorization", "the token from the Authorization header")], [("id user", "the user id"), ("role, misalnya admin", "the role, e.g. admin"), ("error kalau token tidak valid", "an error if the token is invalid")])
S("service.AuthService.allowLogin", "Batas percobaan login per email (rate.login_email_per_minute). Tetap berlaku walaupun penyerang berganti IP. Kalau Redis bermasalah, login tetap dilayani.",
  "The login attempt limit per email (rate.login_email_per_minute). It still holds when an attacker switches IPs. If Redis has a problem, login is still served.",
  [(CTX_ID, CTX_EN), ("email (huruf kecil)", "the email (lower-case)")], [("nil, atau AppError 429 too_many_attempts", "nil, or a 429 too_many_attempts AppError")])

S("service.ProductService", "Logika produk. Get memakai cache-aside Redis: cek cache dulu; kalau MISS, singleflight memastikan hanya satu query ke database untuk banyak request bersamaan. Produk yang tidak ada juga diingat sebentar.",
  "The product logic. Get uses a Redis cache-aside: check the cache first; on a MISS, singleflight makes sure many simultaneous requests cause only one database query. Missing products are remembered for a while too.")
S("service.NewProductService", "Constructor ProductService (dipanggil Wire).", "The ProductService constructor (called by Wire).",
  [("repository produk", "the product repository"), ("client Redis untuk cache", "the Redis client for the cache"), ("config cache (ttl, negative_ttl)", "the cache config (ttl, negative_ttl)"), ("service upload, untuk gambar produk", "the upload service, for product images")],
  [("service baru", "the new service")])
S("service.notFound", "Isi cache \"-\" untuk produk yang tidak ada. Disimpan selama negative_ttl, supaya id yang sama tidak terus ditanyakan ke database.",
  "The cache value \"-\" for a missing product. Kept for negative_ttl, so the same id does not keep hitting the database.")
S("service.cacheKey", "Key Redis untuk satu produk: awalan aplikasi, versi bentuk data, lalu id, misalnya toko:product:v2:7. Versi dinaikkan kalau struct Product berubah.",
  "The Redis key for one product: the app prefix, the version of the data shape, then the id, e.g. toko:product:v2:7. The version goes up when the Product struct changes.",
  [("id produk", "the product id")], [("key Redis", "the Redis key")])
S("service.ProductService.ttl", "TTL cache satu produk: cache.ttl ditambah acak sampai 10%, supaya key yang dibuat bersamaan tidak kedaluwarsa bersamaan.",
  "The cache TTL for one product: cache.ttl plus up to 10% at random, so keys created together do not expire together.", results=[("TTL", "the TTL")])
S("service.ProductService.List", "Daftar produk, langsung dari repository (tanpa cache): pencarian q, halaman sesudah after_id, paling banyak limit.",
  "The product list, straight from the repository (no cache): search q, the page after after_id, at most limit.",
  [(CTX_ID, CTX_EN), ("query q, after_id, dan limit", "the q, after_id and limit query")], [("daftar produk", "the products"), ("error kalau gagal", "an error on failure")])
S("service.ProductService.Get", "Satu produk dengan cache-aside. HIT dari Redis (termasuk tanda \"tidak ada\"); MISS digabung lewat singleflight. Kalau Redis bermasalah, tetap dilayani dari database.",
  "One product with cache-aside. A HIT comes from Redis (including the \"missing\" marker); MISSes are merged through singleflight. If Redis has a problem, it is still served from the database.",
  [(CTX_ID, CTX_EN), ("id produk", "the product id")], [("produknya", "the product"), ("true kalau dari cache (X-Cache: HIT)", "true if it came from the cache (X-Cache: HIT)"), ("model.ErrNotFound atau error lain", "model.ErrNotFound or another error")])
S("service.ProductService.load", "Dijalankan singleflight saat MISS: ambil dari database lalu simpan ke Redis. Produk yang tidak ada disimpan sebagai \"-\" selama negative_ttl.",
  "Run by singleflight on a MISS: load from the database, then save to Redis. A missing product is saved as \"-\" for negative_ttl.",
  [(CTX_ID, CTX_EN), ("key Redis", "the Redis key"), ("id produk", "the product id")], [("produknya", "the product"), ("model.ErrNotFound atau error lain", "model.ErrNotFound or another error")])
S("service.ProductService.save", "Menyimpan nilai ke Redis dengan TTL. Kalau gagal, cukup dicatat di log: cache hanya mempercepat.",
  "Saves a value to Redis with a TTL. A failure is only logged: the cache only speeds things up.",
  [(CTX_ID, CTX_EN), ("key Redis", "the Redis key"), ("nilai: JSON produk atau \"-\"", "the value: the product JSON or \"-\""), ("berapa lama disimpan", "how long to keep it")])
S("service.ProductService.Create", "Membuat produk (nama dirapikan dengan TrimSpace), lalu menghapus tanda \"tidak ada\" untuk id itu kalau pernah dicari.",
  "Creates a product (the name is trimmed with TrimSpace), then deletes the \"missing\" marker for that id if it was ever looked up.",
  [(CTX_ID, CTX_EN), ("data dari body", "the data from the body")], [("produk baru dengan ID", "the new product with its ID"), ("error kalau gagal", "an error on failure")])
S("service.ProductService.SetImage", "Memasang gambar ke produk: cek produknya dulu, simpan file (pemeriksaan sama seperti POST /images), isi image_url, hapus gambar lama, lalu hapus cache.",
  "Attaches an image to a product: check the product first, save the file (the same checks as POST /images), set image_url, delete the old image, then delete the cache.",
  [(CTX_ID, CTX_EN), ("id produk", "the product id"), ("file dari field image", "the file from the image field")], [("produk dengan image_url baru", "the product with its new image_url"), ("model.ErrNotFound, AppError upload, atau error lain", "model.ErrNotFound, an upload AppError, or another error")])
S("service.UploadService.Save", "Memeriksa jumlah dan setiap file dulu, baru menyimpan. Kalau satu gagal disimpan, file yang sudah tersimpan dihapus lagi.",
  "Checks the count and every file first, then saves. If one fails to save, the files already saved are deleted again.",
  [("file dari form", "the files from the form")], [("nama file yang tersimpan", "the saved file names"), ("AppError (400/413/415) atau error lain", "an AppError (400/413/415) or another error")])
S("service.UploadService.Remove", "Menghapus file yang sudah tersimpan: saat batch gagal di tengah, saat database gagal, atau saat gambar lama produk diganti.",
  "Deletes files already saved: when a batch fails halfway, when the database fails, or when a product's old image is replaced.", [("nama-nama file", "the file names")])

S("middleware.Authenticate", "Dipasang untuk semua route: kalau ada \"Authorization: Bearer <token>\" yang sah, id dan role user disimpan lewat c.Set. Tanpa header, request jalan terus sebagai tamu; token rusak atau kedaluwarsa: 401.",
  "Installed for every route: with a valid \"Authorization: Bearer <token>\", the user's id and role are stored with c.Set. Without the header the request goes on as a guest; a broken or expired token: 401.",
  [("service auth (untuk ParseToken)", "the auth service (for ParseToken)")], [MW])
S("middleware.RequireLogin", "Hanya user yang sudah login (diisi Authenticate) yang boleh lewat. Selain itu 401 login required.",
  "Only users already logged in (set by Authenticate) may pass. Otherwise 401 login required.", results=[MW])
S("middleware.RequireAdmin", "Hanya role admin yang boleh lewat; dipasang sesudah RequireLogin. User lain mendapat 403 admin only.",
  "Only the admin role may pass; installed after RequireLogin. Other users get 403 admin only.", results=[MW])
S("middleware.ErrorHandler", "Middleware yang menjawab semua error dari c.Error di satu tempat: AppError, validasi, binding, not found, timeout, lalu 500. Semua pesan memakai bahasa dari Accept-Language, dengan header Content-Language.",
  "The middleware that answers every error from c.Error in one place: AppError, validation, binding, not found, timeout, then 500. Every message uses the language from Accept-Language, with a Content-Language header.",
  [("penerjemah en + id dari validation.Setup", "the en + id translators from validation.Setup")], [MW])
S("middleware.writeError", "Menulis body error standar {\"error\": {\"code\", \"message\"}}. message ditulis dalam bahasa Inggris lalu diterjemahkan ke bahasa client.",
  "Writes the standard error body {\"error\": {\"code\", \"message\"}}. The message is written in English, then translated into the client's language.",
  [GIN_C, ("penerjemah bahasa client", "the client's language translator"), ("status HTTP", "the HTTP status"), ("code untuk program client", "the code for client programs"),
   ("pesan bahasa Inggris", "the English message"), ("isian untuk {0}, {1}", "values for {0}, {1}")])
S("middleware.fieldError", "Satu kesalahan validasi untuk satu field: field (path lengkap), rule, param, dan message. Hanya message yang diterjemahkan.",
  "One validation mistake for one field: field (the full path), rule, param and message. Only message is translated.")
S("middleware.fieldErrors", "Mengubah error validasi menjadi daftar fieldError, satu objek per kesalahan.", "Turns validation errors into a list of fieldError, one object per mistake.",
  [("error validasi", "the validation errors"), ("penerjemah bahasa client", "the client's language translator")], [("daftar kesalahan per field", "the list of field mistakes")])
S("middleware.fieldPath", "Path field tanpa nama struct di depan: \"orderInput.items[1].qty\" menjadi \"items[1].qty\".",
  "The field path without the struct name in front: \"orderInput.items[1].qty\" becomes \"items[1].qty\".",
  [("satu kesalahan validasi", "one validation mistake")], [("path field", "the field path")])
S("middleware.Logger", "Middleware log: membuat logger per request yang membawa request_id, menitipkannya ke context, lalu menulis satu baris per request (4xx WARN, 5xx ERROR).",
  "The logging middleware: makes a per-request logger carrying request_id, stores it in the context, then writes one line per request (4xx WARN, 5xx ERROR).", [("logger aplikasi", "the app logger")], [MW])
S("middleware.RateLimit", "Middleware rate limit dengan Redis. Mengirim X-RateLimit-Limit dan X-RateLimit-Remaining, lalu 429 + Retry-After kalau melewati batas. Kalau Redis mati, request tetap dilayani.",
  "The Redis-backed rate-limit middleware. Sends X-RateLimit-Limit and X-RateLimit-Remaining, then 429 + Retry-After when over the limit. If Redis is down, requests are still served.",
  [("limiter Redis", "the Redis limiter"), ("nama hitungan, misalnya api atau login", "the counter's name, e.g. api or login"), ("batas request per menit", "the request limit per minute"), ("pemilik hitungan: ByIP atau ByUser", "who the count belongs to: ByIP or ByUser")], [MW])
S("middleware.ByIP", "Pemilik hitungan rate limit: IP client, misalnya ip:::1.", "The rate-limit counter's owner: the client IP, e.g. ip:::1.", [GIN_C], [("bagian key, misalnya ip:203.0.113.9", "the key part, e.g. ip:203.0.113.9")])
S("middleware.ByUser", "Pemilik hitungan rate limit: user yang login (user:1), atau IP untuk tamu. User di belakang IP yang sama tidak saling menghabiskan jatah.",
  "The rate-limit counter's owner: the logged-in user (user:1), or the IP for guests. Users behind the same IP do not use up each other's allowance.", [GIN_C], [("bagian key, misalnya user:1", "the key part, e.g. user:1")])
S("middleware_test.orderItem", "Contoh elemen input bertingkat: satu barang dalam pesanan.", "A sample nested input element: one item in an order.")
S("middleware_test.orderInput", "Contoh input bertingkat untuk test: pesanan berisi daftar barang, dicek dengan dive.", "A sample nested input for the test: an order with a list of items, checked with dive.")
S("middleware_test.TestNestedFieldPath", "Test: setiap barang yang salah dilaporkan sendiri, lengkap dengan nomornya, misalnya items[0].qty dan items[2].qty.",
  "Tests that every wrong item is reported on its own, with its number, e.g. items[0].qty and items[2].qty.", [("objek test", "the test object")])
S("middleware_test.TestErrorLanguage", "Test: pesan dengan isian {0} mengikuti Accept-Language (en, id, dan bahasa yang tidak didukung menjadi en), begitu juga Content-Language.",
  "Tests that a message with a {0} value follows Accept-Language (en, id, and an unsupported language becomes en), and so does Content-Language.", [("objek test", "the test object")])

S("handler.AuthHandler", "Handler HTTP untuk register, login, refresh, dan logout.", "The HTTP handlers for register, login, refresh and logout.")
S("handler.AuthHandler.Register", "Mendaftarkan route /auth/register, /auth/login (dengan batas login per IP), /auth/refresh, dan /auth/logout.",
  "Registers the /auth/register, /auth/login (with the per-IP login limit), /auth/refresh and /auth/logout routes.", [("router", "the router"), ("middleware batas login per IP", "the per-IP login limit middleware")])
S("handler.AuthHandler.login", "POST /auth/login: bind body, panggil service, jawab 200 dengan access token dan refresh token.", "POST /auth/login: binds the body, calls the service, answers 200 with the access and refresh tokens.", [GIN_C])
S("handler.AuthHandler.refresh", "POST /auth/refresh: tukar refresh token dengan pasangan token baru, jawab 200.", "POST /auth/refresh: exchanges a refresh token for a new token pair, answers 200.", [GIN_C])
S("handler.AuthHandler.logout", "POST /auth/logout: hapus refresh token, jawab 204 tanpa body.", "POST /auth/logout: deletes the refresh token, answers 204 without a body.", [GIN_C])
S("handler.NewProductHandler", "Constructor ProductHandler (dipanggil Wire).", "The ProductHandler constructor (called by Wire).",
  [("service produk", "the product service"), ("service upload, untuk batas ukuran body gambar", "the upload service, for the image body size limit")], [("handler baru", "the new handler")])
S("handler.ProductHandler.Register", "Mendaftarkan route /products. GET terbuka; POST, PUT, DELETE, dan POST /products/:id/image wajib login sebagai admin.",
  "Registers the /products routes. GET is open; POST, PUT, DELETE and POST /products/:id/image need an admin login.",
  [("router", "the router"), ("middleware wajib login", "the login-required middleware"), ("middleware wajib admin", "the admin-only middleware")])
S("handler.ProductHandler.image", "Handler POST /products/:id/image (admin): satu file di field image dipasang ke produk, jawab 200 dengan produknya.",
  "Handler POST /products/:id/image (admin): one file in the image field is attached to the product, answers 200 with the product.", [GIN_C])
S("handler.UploadHandler.Register", "Mendaftarkan POST /images dan POST /images/many, keduanya wajib login sebagai admin.", "Registers POST /images and POST /images/many, both admin-only.",
  [("router", "the router"), ("middleware wajib login", "the login-required middleware"), ("middleware wajib admin", "the admin-only middleware")])
S("handler.limitBody", "Membatasi ukuran body sebelum form dibaca, dengan http.MaxBytesReader. Dipakai upload dan gambar produk.",
  "Limits the body size before the form is read, with http.MaxBytesReader. Used by uploads and product images.", [GIN_C, ("batas dalam byte", "the limit in bytes")])

S("server.Health", "Menjawab load balancer: /healthz (proses hidup?) dan /readyz (siap menerima request?). Menyimpan tanda draining sejak server mulai berhenti.",
  "Answers the load balancer: /healthz (is the process alive?) and /readyz (ready for requests?). Keeps a draining flag from the moment the server starts stopping.")
S("server.NewHealth", "Constructor Health (dipanggil Wire): mengambil *sql.DB dari GORM untuk PingContext.", "The Health constructor (called by Wire): takes the *sql.DB from GORM for PingContext.",
  [("koneksi GORM", "the GORM handle"), ("client Redis", "the Redis client")], [("Health baru", "the new Health"), ("error kalau *sql.DB tidak bisa diambil", "an error if the *sql.DB cannot be taken")])
S("server.Health.Live", "GET /healthz: selama proses bisa menjawab, jawabannya 200 {\"status\":\"ok\"}.", "GET /healthz: as long as the process can answer, the answer is 200 {\"status\":\"ok\"}.", [GIN_C])
S("server.Health.Ready", "GET /readyz: 200 hanya kalau PostgreSQL dan Redis menjawab dalam 1 detik dan server tidak sedang berhenti. Selain itu 503.",
  "GET /readyz: 200 only if PostgreSQL and Redis answer within 1 second and the server is not stopping. Otherwise 503.", [GIN_C])
S("server.Health.Drain", "Dipanggil saat sinyal berhenti datang: /readyz mulai menjawab 503, tapi request biasa tetap dilayani sampai Shutdown.",
  "Called when the stop signal arrives: /readyz starts answering 503, but normal requests are still served until Shutdown.")
S("server.App", "Hasil rakitan Wire untuk main: http.Server dan Health (untuk Drain saat berhenti).", "What Wire assembles for main: the http.Server and Health (for Drain when stopping).")
S("server.NewApp", "Constructor App (dipanggil Wire).", "The App constructor (called by Wire).", [("server HTTP", "the HTTP server"), ("health check", "the health checks")], [("App baru", "the new App")])
S("server.NewRouter", "Menyusun router Gin: health check tanpa middleware, 8 middleware global berurutan, handler 404/405, semua route, dan folder /uploads.",
  "Builds the Gin router: health checks without middleware, 8 global middleware in order, the 404/405 handlers, every route and the /uploads folder.",
  [("seluruh config", "the whole config"), ("logger", "the logger"), ("penerjemah en + id", "the en + id translators"), ("limiter Redis", "the Redis limiter"),
   ("service auth, untuk Authenticate", "the auth service, for Authenticate"), ("handler produk", "the product handlers"), ("handler auth", "the auth handlers"), ("handler upload", "the upload handlers"), ("health check", "the health checks")],
  [("router siap pakai", "the ready router")])
S("server_test.token", "Membuat JWT valid untuk user 1 dengan role tertentu, ditandatangani dengan secret test.", "Creates a valid JWT for user 1 with a given role, signed with the test secret.",
  [("objek test", "the test object"), ("role, misalnya admin atau customer", "the role, e.g. admin or customer")], [("token", "the token")])
S("main.main", "Titik awal program: baca config, rakit aplikasi dengan Wire, jalankan server. Saat Ctrl+C / SIGTERM: Drain (readyz 503) selama drain_delay, lalu graceful shutdown.",
  "The program's entry point: read config, assemble the app with Wire, run the server. On Ctrl+C / SIGTERM: Drain (readyz 503) for drain_delay, then graceful shutdown.")
S("platform.NewDB", "Membuka PostgreSQL lewat GORM, mengatur connection pool, lalu menjalankan migration yang belum pernah jalan.",
  "Opens PostgreSQL through GORM, sets up the connection pool, then runs the migrations that have not run yet.",
  [("config database", "the database config")], [("koneksi GORM", "the GORM handle"), ("cleanup yang menutup koneksi", "a cleanup that closes it"), ("error kalau gagal", "an error on failure")])
S("platform.NewLogger", "Membuat logger slog: key=value saat development, JSON saat mode release. Juga dipasang sebagai slog.Default.",
  "Creates the slog logger: key=value in development, JSON in release mode. Also installed as slog.Default.", [("config server (mode)", "the server config (mode)")], [("logger", "the logger")])
S("model.Product", "Model tabel products: ID, Name, Price, ImageURL, CreatedAt, UpdatedAt. Juga bentuk JSON produk di response dan di cache Redis.",
  "The products table model: ID, Name, Price, ImageURL, CreatedAt, UpdatedAt. Also the product's JSON shape in responses and in the Redis cache.")
S("model.ListQuery", "Query string GET /products: q (cari nama), after_id (halaman berikutnya), dan limit (default 10, 1 sampai 100).",
  "The GET /products query string: q (name search), after_id (the next page) and limit (default 10, 1 to 100).")
S("model.User", "Model tabel users: ID, Email (unik), PasswordHash (tidak pernah dikirim ke client), dan Role.", "The users table model: ID, Email (unique), PasswordHash (never sent to the client) and Role.")

S("service_test.countingRepo", "Repository memori untuk test yang menghitung berapa kali Get dipanggil, dan bisa dibuat lambat. Method lain diambil dari repository memori (embedding).",
  "A memory repository for tests that counts how often Get is called and can be made slow. The other methods come from the memory repository (embedding).")
S("service_test.countingRepo.Get", "Menambah hitungan, menunggu delay, lalu memanggil Get repository memori.", "Adds to the count, waits for the delay, then calls the memory repository's Get.",
  [(CTX_ID, CTX_EN), ("id produk", "the product id")], [("produknya", "the product"), ("model.ErrNotFound kalau tidak ada", "model.ErrNotFound if missing")])
S("service_test.newService", "ProductService untuk test, dengan Redis palsu di memori (miniredis) dan repository yang dihitung.", "A ProductService for tests, with a fake in-memory Redis (miniredis) and a counting repository.",
  [("objek test", "the test object")], [("service", "the service"), ("repository yang dihitung", "the counting repository"), ("Redis palsu, untuk memeriksa TTL", "the fake Redis, to check TTLs")])
S("service_test.TestGetUsesCache", "Test: Get pertama MISS, kedua HIT, database hanya ditanya sekali, dan TTL antara 60 dan 66 detik.",
  "Tests that the first Get is a MISS, the second a HIT, the database is asked once, and the TTL is between 60 and 66 seconds.", [("objek test", "the test object")])
S("service_test.TestUpdateForgetsCache", "Test: setelah Update, Get membaca data baru (MISS), bukan isi cache lama.", "Tests that after Update, Get reads the new data (MISS), not the old cache.", [("objek test", "the test object")])
S("service_test.TestNotFoundIsCached", "Test: tiga kali Get untuk produk yang tidak ada hanya sekali ke database.", "Tests that three Gets for a missing product hit the database only once.", [("objek test", "the test object")])
S("service_test.TestConcurrentMissLoadsOnce", "Test singleflight: 20 Get bersamaan untuk produk yang sama hanya menjalankan satu query ke database.",
  "Tests singleflight: 20 simultaneous Gets for the same product run only one database query.", [("objek test", "the test object")])
S("service_test.fakeUsers", "Repository user palsu di memori, cukup untuk test AuthService.", "A fake in-memory user repository, enough for the AuthService tests.")
S("service_test.fakeUsers.Create", "Menyimpan user di map; model.ErrEmailTaken kalau email sudah ada.", "Stores the user in a map; model.ErrEmailTaken if the email exists.",
  [(CTX_ID, CTX_EN), ("user baru", "the new user")], [ERR_NIL])
S("service_test.fakeUsers.ByEmail", "Mencari user di map berdasarkan email.", "Finds a user in the map by email.", [(CTX_ID, CTX_EN), ("email", "the email")], [("user-nya", "the user"), ("model.ErrNotFound kalau tidak ada", "model.ErrNotFound if missing")])
S("service_test.fakeUsers.ByID", "Mencari user di map berdasarkan id.", "Finds a user in the map by id.", [(CTX_ID, CTX_EN), ("id user", "the user id")], [("user-nya", "the user"), ("model.ErrNotFound kalau tidak ada", "model.ErrNotFound if missing")])
S("service_test.newAuth", "AuthService untuk test dengan miniredis dan satu user terdaftar, budi@example.com.", "An AuthService for tests with miniredis and one registered user, budi@example.com.",
  [("objek test", "the test object")], [("service", "the service")])
S("service_test.code", "Mengambil AppError.Code dari error; kosong kalau bukan AppError.", "Gets AppError.Code from an error; empty if it is not an AppError.", [("error", "the error")], [("code, misalnya invalid_login", "the code, e.g. invalid_login")])
S("service_test.TestRefreshTokenWorksOnce", "Test rotasi: refresh token bisa ditukar sekali; yang kedua kali ditolak invalid_refresh_token.",
  "Tests rotation: a refresh token can be exchanged once; the second time it is rejected with invalid_refresh_token.", [("objek test", "the test object")])
S("service_test.TestLogoutRevokesRefreshToken", "Test: setelah Logout, refresh token yang sama ditolak.", "Tests that after Logout, the same refresh token is rejected.", [("objek test", "the test object")])
S("service_test.TestLoginLimitPerEmail", "Test: setelah 5 password salah, percobaan ke-6 ditolak too_many_attempts walaupun password-nya benar.",
  "Tests that after 5 wrong passwords, the 6th attempt is rejected with too_many_attempts even with the right password.", [("objek test", "the test object")])

# ---------------- libraries and standard library used since step 34 ----------------
S("context.Context.Err", "Alasan context selesai: nil kalau masih berjalan, context.Canceled kalau dibatalkan, context.DeadlineExceeded kalau waktunya habis.",
  "Why the context is done: nil while it is still running, context.Canceled if cancelled, context.DeadlineExceeded if time ran out.", results=[("alasan, atau nil", "the reason, or nil")])
S("context.Context.Value", "Mengambil nilai yang dititipkan dengan context.WithValue, atau nil kalau tidak ada.", "Gets a value stored with context.WithValue, or nil if there is none.",
  [("key, biasanya tipe khusus milik package", "the key, usually a package's own type")], [("nilainya, atau nil", "the value, or nil")])
S("context.WithValue", "Context baru yang membawa satu pasangan key → nilai, misalnya logger per request.", "A new context carrying one key → value pair, e.g. the per-request logger.",
  [("context asal", "the parent context"), ("key", "the key"), ("nilai", "the value")], [("context baru", "the new context")])
S("context.WithoutCancel", "Context baru yang tetap membawa nilai parent (misalnya logger) tapi tidak ikut batal dan tidak punya batas waktu. Di sini: query singleflight tetap selesai walaupun request pertama batal.",
  "A new context that keeps the parent's values (e.g. the logger) but is never cancelled and has no deadline. Here: the singleflight query finishes even if the first request is cancelled.",
  [("context asal", "the parent context")], [("context yang tidak bisa batal", "a context that cannot be cancelled")])
S("rand.Text", "Teks acak 26 karakter (128 bit, huruf A-Z dan angka 2-7) dari crypto/rand. Aman dipakai sebagai token.",
  "Random 26-character text (128 bits, letters A-Z and digits 2-7) from crypto/rand. Safe to use as a token.", results=[("teks acak", "the random text")])
S("rand.N", "Angka acak dari 0 sampai n-1 (math/rand/v2, bukan untuk keamanan). Di sini untuk menambah sedikit acak pada TTL.",
  "A random number from 0 to n-1 (math/rand/v2, not for security). Here it adds a little randomness to the TTL.", [("batas atas (tidak termasuk), harus > 0", "the upper bound (excluded), must be > 0")], [("angka acak", "the random number")])
S("sha256.Sum256", "Hash SHA-256 dari data: 32 byte. Satu arah: dari hash, data aslinya tidak bisa ditemukan.", "The SHA-256 hash of the data: 32 bytes. One-way: the original data cannot be found from the hash.",
  [("data", "the data")], [("hash 32 byte", "the 32-byte hash")])
S("sql.DB", "Kumpulan koneksi database dari database/sql. GORM memakainya di dalam; goose dan health check memakainya langsung.",
  "A pool of database connections from database/sql. GORM uses it inside; goose and the health check use it directly.")
S("sql.DB.PingContext", "Memastikan database bisa dihubungi, dengan batas waktu dari ctx.", "Makes sure the database is reachable, with the time limit from ctx.", [(CTX_ID, CTX_EN)], [ERR_NIL])
S("sql.DB.SetMaxOpenConns", "Paling banyak koneksi yang boleh terbuka sekaligus (database.max_open_conns).", "The most connections that may be open at once (database.max_open_conns).", [("jumlah", "the count")])
S("sql.DB.SetMaxIdleConns", "Berapa koneksi menganggur yang disimpan untuk dipakai lagi (database.max_idle_conns).", "How many idle connections are kept for reuse (database.max_idle_conns).", [("jumlah", "the count")])
S("sql.DB.SetConnMaxLifetime", "Umur maksimal satu koneksi; sesudahnya diganti koneksi baru (database.conn_max_lifetime).", "The maximum age of one connection; after that it is replaced (database.conn_max_lifetime).", [("umur", "the age")])
S("embed.FS", "Kumpulan file yang dimasukkan ke dalam program saat build lewat komentar //go:embed. Bisa dibaca seperti folder (fs.FS).",
  "A set of files built into the program through a //go:embed comment. It can be read like a folder (fs.FS).")
S("errors.Join", "Menggabungkan beberapa error menjadi satu; Error() berisi semua pesannya, satu per baris. Hasilnya nil kalau semua nil.",
  "Joins several errors into one; Error() holds all their messages, one per line. The result is nil if all are nil.", [("error-error", "the errors")], [("error gabungan, atau nil", "the joined error, or nil")])
S("miniredis.Miniredis", "Server Redis palsu di memori untuk test. Bicara protokol Redis asli, jadi go-redis bisa memakainya tanpa Redis sungguhan.",
  "A fake in-memory Redis server for tests. It speaks the real Redis protocol, so go-redis can use it without a real Redis.")
S("miniredis.RunT", "Menjalankan miniredis untuk satu test; berhenti sendiri saat test selesai.", "Starts miniredis for one test; it stops by itself when the test ends.",
  [("objek test", "the test object")], [("server Redis palsu", "the fake Redis server")])
S("miniredis.Miniredis.Addr", "Alamat host:port miniredis, untuk redis.Options.Addr.", "miniredis's host:port address, for redis.Options.Addr.", results=[("alamat", "the address")])
S("miniredis.Miniredis.TTL", "Sisa TTL satu key di miniredis.", "The remaining TTL of one key in miniredis.", [("key", "the key")], [("sisa TTL; 0 kalau tanpa TTL", "the remaining TTL; 0 if none")])
S("gin.Context.Get", "Mengambil nilai yang disimpan dengan c.Set, misalnya user_id dari Authenticate.", "Gets a value stored with c.Set, e.g. user_id from Authenticate.",
  [("key", "the key")], [("nilainya", "the value"), ("true kalau ada", "true if it exists")])
S("locales.Translator.Locale", "Kode bahasa penerjemah ini, misalnya en atau id. Dipakai untuk header Content-Language.", "This translator's language code, e.g. en or id. Used for the Content-Language header.",
  results=[("kode bahasa", "the language code")])
S("ut.Translator.Add", "Menambah satu terjemahan: key (di sini kalimat bahasa Inggris) → teks bahasa ini. {0}, {1} adalah isian.",
  "Adds one translation: key (here the English sentence) → text in this language. {0}, {1} are values filled in.",
  [("key terjemahan", "the translation key"), ("teks terjemahan", "the translated text"), ("true untuk menimpa yang sudah ada", "true to override an existing one")], [ERR_NIL])
S("ut.Translator.T", "Mengambil terjemahan untuk key dan mengisi {0}, {1} dengan params.", "Gets the translation for key and fills {0}, {1} with params.",
  [("key terjemahan", "the translation key"), ("isian", "the values")], [("teks terjemahan", "the translated text"), ("error kalau key tidak ada", "an error if the key is missing")])
S("validator.FieldError", "Satu kesalahan validasi: field mana, aturan apa, dan nilai aturannya.", "One validation mistake: which field, which rule and the rule's value.")
S("validator.FieldError.Namespace", "Path lengkap field dengan nama struct di depan, misalnya orderInput.items[1].qty.", "The field's full path with the struct name in front, e.g. orderInput.items[1].qty.",
  results=[("path", "the path")])
S("validator.FieldError.Tag", "Nama aturan yang gagal, misalnya required atau min.", "The name of the failed rule, e.g. required or min.", results=[("nama aturan", "the rule name")])
S("validator.FieldError.Param", "Nilai aturan yang gagal, misalnya 8 untuk min=8. Kosong untuk aturan tanpa nilai.", "The failed rule's value, e.g. 8 for min=8. Empty for rules without a value.",
  results=[("nilai aturan", "the rule value")])
S("redis_rate.Limit", "Aturan batas redis_rate: berapa request per periode. Dibuat dengan redis_rate.PerMinute(n).", "A redis_rate limit rule: how many requests per period. Made with redis_rate.PerMinute(n).")
S("jwt.MapClaims", "Klaim JWT sebagai map biasa, misalnya {\"sub\": \"1\", \"role\": \"admin\", \"exp\": …}.", "JWT claims as a plain map, e.g. {\"sub\": \"1\", \"role\": \"admin\", \"exp\": …}.")
S("jwt.WithExpirationRequired", "Opsi parser: token tanpa klaim exp ditolak, karena token seperti itu berlaku selamanya.", "A parser option: a token without an exp claim is rejected, because such a token would be valid forever.",
  results=[("opsi parser", "the parser option")])
S("goose.DialectPostgres", "Dialek SQL PostgreSQL untuk goose.", "The PostgreSQL SQL dialect for goose.")
S("goose.NewProvider", "Membuat penjalan migration goose dari daftar file (di sini embed.FS) untuk satu database.", "Creates a goose migration runner from a set of files (here an embed.FS) for one database.",
  [("dialek database", "the database dialect"), ("koneksi database", "the database connection"), ("file migration", "the migration files"), ("opsi, misalnya kunci sesi", "options, e.g. a session lock")],
  [("penjalan migration", "the migration runner"), ("error kalau file migration bermasalah", "an error if a migration file is bad")])
S("goose.Provider.Up", "Menjalankan semua migration yang belum jalan, urut nomor, lalu mencatatnya di tabel goose_db_version.", "Runs every migration not yet run, in number order, and records them in the goose_db_version table.",
  [(CTX_ID, CTX_EN)], [("hasil per file (nama, lama)", "the result per file (name, duration)"), ("error kalau satu migration gagal", "an error if a migration fails")])
S("goose.WithSessionLocker", "Opsi goose: pakai kunci ini selama migrate, supaya dua server yang start bersamaan tidak migrate bersamaan.",
  "A goose option: hold this lock while migrating, so two servers starting together do not migrate at the same time.", [("kunci sesi", "the session lock")], [("opsi provider", "the provider option")])
S("lock.NewPostgresSessionLocker", "Kunci sesi berbasis advisory lock PostgreSQL, untuk goose.WithSessionLocker.", "A session lock based on a PostgreSQL advisory lock, for goose.WithSessionLocker.",
  [("opsi kunci", "lock options")], [("kunci sesi", "the session lock"), ("error kalau opsi salah", "an error for bad options")])
S("redis.Options.DialTimeout", "Batas waktu membuka koneksi ke Redis.", "The time limit for opening a connection to Redis.")
S("redis.Options.ReadTimeout", "Batas waktu menunggu jawaban Redis.", "The time limit for waiting for Redis's answer.")
S("redis.Options.WriteTimeout", "Batas waktu mengirim perintah ke Redis.", "The time limit for sending a command to Redis.")
S("redis.cmdable.GetDel", "Perintah GETDEL: ambil nilai key lalu hapus key itu dalam satu langkah. Dua request bersamaan tidak bisa sama-sama mendapatkannya.",
  "The GETDEL command: get a key's value and delete the key in one step. Two simultaneous requests cannot both get it.",
  [(CTX_ID, CTX_EN), ("key", "the key")], [("perintah; baca hasilnya dengan .Int64() atau .Result()", "the command; read the result with .Int64() or .Result()")])
S("redis.StringCmd.Int64", "Hasil perintah sebagai angka. Error redis.Nil kalau key tidak ada.", "The command's result as a number. Error redis.Nil if the key does not exist.",
  results=[("angka", "the number"), ("redis.Nil, error Redis, atau error konversi", "redis.Nil, a Redis error, or a conversion error")])
S("singleflight.Group", "Menggabungkan pemanggilan yang bersamaan dengan key yang sama: hanya satu yang benar-benar jalan, yang lain menunggu dan mendapat hasil yang sama.",
  "Merges simultaneous calls with the same key: only one really runs, the others wait and get the same result.")
S("singleflight.Group.DoChan", "Seperti Do, tapi hasilnya dikirim lewat channel, jadi pemanggil bisa berhenti menunggu saat ctx batal.",
  "Like Do, but the result arrives on a channel, so the caller can stop waiting when ctx is cancelled.",
  [("key, di sini key cache produk", "the key, here the product's cache key"), ("fungsi yang dijalankan sekali", "the function run once")], [("channel yang menerima satu Result", "a channel that receives one Result")])
S("singleflight.Result.Val", "Nilai yang dikembalikan fungsi (bertipe any).", "The value the function returned (of type any).")
S("singleflight.Result.Err", "Error yang dikembalikan fungsi.", "The error the function returned.")
S("gorm.DB.Clauses", "Menambah klausa SQL ke query, misalnya clause.Returning{}.", "Adds SQL clauses to the query, e.g. clause.Returning{}.", [("klausa", "the clauses")], [(TX_ID, TX_EN)])
S("gorm.DB.Update", "UPDATE satu kolom untuk baris yang dipilih Model; updated_at ikut diisi GORM.", "UPDATEs one column for the row chosen by Model; GORM fills updated_at too.",
  [("nama kolom", "the column name"), ("nilai baru", "the new value")], [(TX_ID, TX_EN)])
S("clause.Returning", "Klausa RETURNING PostgreSQL. Kosong berarti semua kolom: baris terbaru langsung diisi ke struct, tanpa query kedua.",
  "PostgreSQL's RETURNING clause. Empty means every column: the updated row is filled into the struct right away, without a second query.")
S("slog.Handler", "Penulis log di balik slog.Logger, misalnya TextHandler (key=value) atau JSONHandler.", "The writer behind a slog.Logger, e.g. TextHandler (key=value) or JSONHandler.")
S("slog.NewJSONHandler", "Handler yang menulis setiap baris log sebagai satu objek JSON.", "A handler that writes every log line as one JSON object.",
  [("tujuan, misalnya os.Stdout", "the destination, e.g. os.Stdout"), ("opsi; nil = bawaan", "options; nil = defaults")], [("handler JSON", "the JSON handler")])
S("slog.DiscardHandler", "Handler yang membuang semua log. Dipakai di test supaya output bersih.", "A handler that throws away every log. Used in tests to keep the output clean.")
S("slog.SetDefault", "Memasang logger sebagai logger bawaan: dipakai slog.Info, slog.Warn, dan juga log.Printf.", "Installs a logger as the default: used by slog.Info, slog.Warn and log.Printf too.", [("logger", "the logger")])
S("slog.Default", "Logger bawaan saat ini (yang dipasang dengan slog.SetDefault).", "The current default logger (the one installed with slog.SetDefault).", results=[("logger bawaan", "the default logger")])
for lvl, li, le in [("Info", "INFO", "INFO"), ("Warn", "WARN", "WARN"), ("Error", "ERROR", "ERROR")]:
    S("slog." + lvl, f"Menulis satu baris log level {li} lewat logger bawaan.", f"Writes one {le} log line through the default logger.",
      [("pesan", "the message"), ("pasangan key, nilai", "key, value pairs")])
S("slog.Logger.Warn", "Menulis satu baris log level WARN.", "Writes one WARN log line.", [("pesan", "the message"), ("pasangan key, nilai", "key, value pairs")])
S("slog.Logger.With", "Logger baru yang selalu menambahkan pasangan key, nilai ini ke setiap baris, misalnya request_id.", "A new logger that always adds these key, value pairs to every line, e.g. request_id.",
  [("pasangan key, nilai", "key, value pairs")], [("logger baru", "the new logger")])
S("http.Header.Add", "Menambah satu nilai header tanpa menghapus nilai yang sudah ada (berbeda dengan Set).", "Adds one header value without removing existing ones (unlike Set).",
  [("nama header", "the header name"), ("nilai", "the value")])
S("http.ResponseWriter.Header", "Header response yang akan dikirim; harus diubah sebelum status ditulis.", "The response headers to be sent; change them before the status is written.",
  results=[("header", "the headers")])
S("http.StatusForbidden", "Kode status 403 Forbidden: server tahu siapa kamu, tapi kamu tidak boleh.", "Status code 403 Forbidden: the server knows who you are, but you are not allowed.")
S("http.StatusServiceUnavailable", "Kode status 503 Service Unavailable: server belum atau sudah tidak siap menerima request.", "Status code 503 Service Unavailable: the server is not (or no longer) ready for requests.")
S("os.Exit", "Menghentikan program dengan kode keluar; defer tidak dijalankan. 0 = sukses, selain itu gagal.", "Stops the program with an exit code; defers do not run. 0 = success, anything else = failure.",
  [("kode keluar", "the exit code")])
S("path.Base", "Bagian terakhir path dengan garis miring, misalnya /uploads/a.png menjadi a.png.", "The last part of a slash-separated path, e.g. /uploads/a.png becomes a.png.",
  [("path", "the path")], [("bagian terakhir", "the last part")])
S("slices.Contains", "true kalau v ada di slice s.", "true if v is in the slice s.", [("slice", "the slice"), ("nilai yang dicari", "the value to look for")], [("true kalau ada", "true if found")])
S("strings.Cut", "Memotong s di kemunculan pertama sep.", "Cuts s at the first occurrence of sep.", [("teks", "the text"), ("pemisah", "the separator")],
  [("bagian sebelum sep", "the part before sep"), ("bagian sesudah sep", "the part after sep"), ("true kalau sep ditemukan", "true if sep was found")])
S("strings.ReplaceAll", "Mengganti semua old di s dengan new.", "Replaces every old in s with new.", [("teks", "the text"), ("yang diganti", "what to replace"), ("penggantinya", "the replacement")], [("teks hasil", "the resulting text")])
S("sync.WaitGroup", "Penghitung goroutine: Wait menunggu sampai semua goroutine yang dimulai dengan Go selesai.", "A goroutine counter: Wait blocks until every goroutine started with Go has finished.")
S("sync.WaitGroup.Go", "Menjalankan f di goroutine baru dan menghitungnya (Go 1.25+).", "Runs f in a new goroutine and counts it (Go 1.25+).", [("fungsi", "the function")])
S("sync.WaitGroup.Wait", "Menunggu sampai semua goroutine selesai.", "Waits until every goroutine has finished.")
S("atomic.Bool", "Boolean yang aman dibaca dan ditulis dari banyak goroutine tanpa mutex.", "A boolean that is safe to read and write from many goroutines without a mutex.")
S("atomic.Bool.Load", "Membaca nilainya.", "Reads its value.", results=[("nilainya", "the value")])
S("atomic.Bool.Store", "Menulis nilai baru.", "Writes a new value.", [("nilai baru", "the new value")])
S("atomic.Int64", "Angka int64 yang aman diubah dari banyak goroutine tanpa mutex.", "An int64 that is safe to change from many goroutines without a mutex.")
S("atomic.Int64.Add", "Menambah delta dan mengembalikan nilai barunya.", "Adds delta and returns the new value.", [("tambahan", "the amount to add")], [("nilai baru", "the new value")])
S("atomic.Int64.Load", "Membaca nilainya.", "Reads its value.", results=[("nilainya", "the value")])
S("time.Millisecond", "Durasi satu milidetik; 50 * time.Millisecond = 50ms.", "A duration of one millisecond; 50 * time.Millisecond = 50ms.")
S("time.Sleep", "Menunggu selama d.", "Waits for d.", [("lama menunggu", "how long to wait")])
S("time.Time", "Satu titik waktu (tanggal dan jam).", "One point in time (date and time).")
S("time.Time.Unix", "Waktu sebagai detik sejak 1 Januari 1970 UTC, misalnya untuk klaim exp JWT.", "The time as seconds since 1 January 1970 UTC, e.g. for a JWT exp claim.", results=[("detik", "the seconds")])
S("builtin.panic", "Fungsi bawaan Go: menghentikan fungsi saat ini dan naik terus sampai ditangkap recover; kalau tidak ditangkap, program berhenti.",
  "Go builtin: stops the current function and unwinds until recover catches it; if nothing does, the program stops.", [("nilai panic, biasanya error", "the panic value, usually an error")])

# ---------------- Go builtins (signatures from $GOROOT/src/builtin/builtin.go) ----------------
BUILTIN_SIG = {
    "append": ("func append(slice []Type, elems ...Type) []Type", [("slice", "[]Type"), ("elems", "...Type")], [("", "[]Type")]),
    "len": ("func len(v Type) int", [("v", "Type")], [("", "int")]),
    "make": ("func make(t Type, size ...IntegerType) Type", [("t", "Type"), ("size", "...IntegerType")], [("", "Type")]),
    "new": ("func new(Type) *Type", [("", "Type")], [("", "*Type")]),
    "any": ("type any = interface{}",), "bool": ("type bool bool",), "byte": ("type byte = uint8",),
    "error": ("type error interface {\n\tError() string\n}",), "int": ("type int int",), "int64": ("type int64 int64",),
    "string": ("type string string",), "Error": ("func (error) Error() string", [], [("", "string")]),
    "true": ("const true = 0 == 0 // untyped bool",), "false": ("const false = 0 != 0 // untyped bool",), "nil": ("var nil Type",),
    "panic": ("func panic(v any)", [("v", "any")], []),
}
S("builtin.append", "Fungsi bawaan Go: menambah elemen ke ujung slice. Hasilnya harus disimpan lagi, karena slice bisa pindah ke array baru: errs = append(errs, err).",
  "Go builtin: adds elements to the end of a slice. Keep the result, because the slice may move to a new array: errs = append(errs, err).",
  [("slice asal", "the original slice"), ("elemen yang ditambahkan", "the elements to add")], [("slice hasil", "the resulting slice")])
S("builtin.len", "Fungsi bawaan Go: panjang string (dalam byte), slice, map, array, atau channel.", "Go builtin: the length of a string (in bytes), slice, map, array or channel.",
  [("nilai yang diukur", "the value to measure")], [("panjangnya", "its length")])
S("builtin.make", "Fungsi bawaan Go: membuat slice, map, atau channel yang siap dipakai. Contoh: make(map[string]string).",
  "Go builtin: creates a ready-to-use slice, map or channel. Example: make(map[string]string).",
  [("tipe: slice, map, atau channel", "the type: slice, map or channel"), ("ukuran awal (opsional)", "initial size (optional)")], [("nilai baru yang sudah siap dipakai", "the new, ready value")])
S("builtin.new", "Fungsi bawaan Go: membuat nilai nol dari sebuah tipe dan mengembalikan pointer-nya. Wire memakai new(T) untuk menyebut tipe.",
  "Go builtin: creates a zero value of a type and returns a pointer to it. Wire uses new(T) to name a type.",
  [("tipenya", "the type")], [("pointer ke nilai nol", "a pointer to the zero value")])
S("builtin.any", "Tipe bawaan Go: nama lain interface{}, bisa menampung nilai apa pun.", "Go builtin type: another name for interface{}, holds any value.")
S("builtin.bool", "Tipe bawaan Go: true atau false.", "Go builtin type: true or false.")
S("builtin.byte", "Tipe bawaan Go: nama lain uint8. []byte dipakai untuk data mentah, misalnya JSON atau password.",
  "Go builtin type: another name for uint8. []byte holds raw data such as JSON or a password.")
S("builtin.error", "Tipe bawaan Go untuk error: interface dengan satu method Error() string. nil berarti tidak ada error.",
  "Go's builtin error type: an interface with one method, Error() string. nil means no error.")
S("builtin.int", "Tipe bawaan Go: bilangan bulat (64 bit di mesin 64 bit).", "Go builtin type: an integer (64 bits on a 64-bit machine).")
S("builtin.int64", "Tipe bawaan Go: bilangan bulat 64 bit.", "Go builtin type: a 64-bit integer.")
S("builtin.string", "Tipe bawaan Go: teks (urutan byte UTF-8, tidak bisa diubah).", "Go builtin type: text (an immutable sequence of UTF-8 bytes).")
S("builtin.true", "Nilai boolean benar.", "The boolean value true.")
S("builtin.false", "Nilai boolean salah.", "The boolean value false.")
S("builtin.nil", "Nilai kosong untuk pointer, slice, map, channel, fungsi, dan interface. err == nil berarti tidak ada error.",
  "The zero value for pointers, slices, maps, channels, funcs and interfaces. err == nil means no error.")

# ---------------- library fields ----------------
S("gin.Context.Errors", "Daftar error yang dicatat lewat c.Error selama request.", "The errors recorded with c.Error during the request.")
S("gin.Context.Request", "*http.Request asli: header, body, URL, dan Context().", "The underlying *http.Request: headers, body, URL and Context().")
S("gin.Context.Writer", "Penulis response: status, header, dan body.", "The response writer: status, headers and body.")
S("gin.Error.Err", "Error asli yang dibungkus Gin.", "The original error Gin wraps.")
S("redis_rate.Result.Allowed", "Berapa request yang diizinkan; 0 berarti ditolak.", "How many requests were allowed; 0 means denied.")
S("redis_rate.Result.Remaining", "Sisa jatah request di periode ini.", "Requests left in this period.")
S("redis_rate.Result.RetryAfter", "Berapa lama harus menunggu sebelum boleh mencoba lagi; dipakai untuk header Retry-After.",
  "How long to wait before trying again; used for the Retry-After header.")
S("jwt.RegisteredClaims.ExpiresAt", "Klaim exp: kapan token kedaluwarsa.", "The exp claim: when the token expires.")
S("jwt.RegisteredClaims.IssuedAt", "Klaim iat: kapan token dibuat.", "The iat claim: when the token was issued.")
S("jwt.RegisteredClaims.Subject", "Klaim sub: untuk siapa token ini, biasanya ID user.", "The sub claim: who the token is about, usually the user ID.")
S("redis.Options.Addr", "Alamat Redis host:port, misalnya localhost:6379.", "The Redis address host:port, e.g. localhost:6379.")
S("gorm.Config.TranslateError", "Kalau true, error khusus database diterjemahkan ke error GORM, misalnya unique violation menjadi gorm.ErrDuplicatedKey.",
  "When true, database-specific errors become GORM errors, e.g. a unique violation becomes gorm.ErrDuplicatedKey.")
S("gorm.DB.Error", "Error dari query terakhir di rantai ini; nil kalau berhasil.", "The error of the last query in this chain; nil on success.")
S("gorm.DB.RowsAffected", "Jumlah baris yang terkena query; 0 setelah Delete berarti datanya tidak ada.", "How many rows the query touched; 0 after Delete means nothing was there.")
S("http.Server.Addr", "Alamat listen, misalnya :8080.", "The listen address, e.g. :8080.")
S("http.Server.Handler", "Yang menjawab setiap request; di sini router Gin.", "What answers every request; here the Gin router.")
S("http.Server.ReadHeaderTimeout", "Batas waktu membaca header request. Melindungi dari client yang sengaja lambat (Slowloris).",
  "The time limit for reading request headers. Protects against deliberately slow clients (Slowloris).")
S("http.Server.ReadTimeout", "Batas waktu membaca seluruh request, termasuk body.", "The time limit for reading the whole request, body included.")
S("http.Server.WriteTimeout", "Batas waktu menulis response.", "The time limit for writing the response.")
S("reflect.StructField.Name", "Nama field di kode Go, misalnya Price.", "The field's name in Go code, e.g. Price.")
S("reflect.StructField.Tag", "Tag field, misalnya `json:\"price\" binding:\"gte=0\"`.", "The field's tag, e.g. `json:\"price\" binding:\"gte=0\"`.")

# ---------------- package names ----------------
PKG = {
    "bytes": ("buffer byte di memori", "in-memory byte buffers"),
    "context": ("batas waktu dan pembatalan antar fungsi", "deadlines and cancellation across functions"),
    "crypto/rand": ("byte acak yang aman", "secure random bytes"),
    "encoding/hex": ("mengubah byte menjadi teks hex", "turning bytes into hex text"),
    "encoding/json": ("mengubah nilai Go ke JSON dan sebaliknya", "turning Go values into JSON and back"),
    "errors": ("membuat dan memeriksa error (New, Is, As)", "creating and inspecting errors (New, Is, As)"),
    "fmt": ("format teks (Sprintf, Errorf)", "formatting text (Sprintf, Errorf)"),
    "io": ("dasar baca/tulis data (Copy, ReadFull, Discard)", "basic reading/writing (Copy, ReadFull, Discard)"),
    "log": ("log sederhana (Printf, Fatalf)", "simple logging (Printf, Fatalf)"),
    "log/slog": ("log terstruktur (key=value)", "structured logging (key=value)"),
    "math": ("fungsi matematika", "math functions"),
    "mime/multipart": ("membaca dan menulis form multipart/form-data (upload file)", "reading and writing multipart/form-data forms (file uploads)"),
    "net": ("dasar jaringan: koneksi", "networking basics: connections"),
    "net/http": ("server dan client HTTP, kode status", "HTTP server and client, status codes"),
    "net/http/httptest": ("request dan response palsu untuk test HTTP", "fake requests and responses for HTTP tests"),
    "os": ("akses sistem operasi: file, folder, sinyal", "operating system access: files, folders, signals"),
    "os/signal": ("menangkap sinyal seperti Ctrl+C", "catching signals such as Ctrl+C"),
    "path/filepath": ("menyusun path file", "building file paths"),
    "reflect": ("membaca tipe dan tag struct saat program berjalan", "reading types and struct tags at run time"),
    "strconv": ("mengubah angka ke teks dan sebaliknya", "converting numbers to text and back"),
    "strings": ("mengolah string", "string helpers"),
    "sync": ("kunci (mutex) untuk data yang dipakai banyak goroutine", "locks (mutexes) for data shared by goroutines"),
    "syscall": ("konstanta sistem operasi tingkat rendah, misalnya SIGTERM", "low-level OS constants such as SIGTERM"),
    "testing": ("menulis test untuk go test", "writing tests for go test"),
    "time": ("waktu dan durasi", "time and durations"),
    "crypto/sha256": ("hash SHA-256", "SHA-256 hashing"),
    "database/sql": ("koneksi database standar Go (dipakai GORM dan goose)", "Go's standard database connections (used by GORM and goose)"),
    "embed": ("memasukkan file ke dalam program saat build (//go:embed)", "building files into the program (//go:embed)"),
    "math/rand/v2": ("angka acak biasa (bukan untuk keamanan)", "ordinary random numbers (not for security)"),
    "path": ("mengolah path dengan garis miring, misalnya URL", "slash-separated paths such as URLs"),
    "slices": ("fungsi bantu untuk slice", "slice helpers"),
    "sync/atomic": ("nilai yang aman dipakai banyak goroutine tanpa mutex", "values safe for many goroutines without a mutex"),
    "github.com/gin-contrib/cors": ("middleware CORS untuk Gin", "CORS middleware for Gin"),
    "github.com/gin-gonic/gin": ("framework HTTP Gin: router, Context, middleware", "the Gin HTTP framework: router, Context, middleware"),
    "github.com/gin-gonic/gin/binding": ("binding dan validasi request di Gin", "Gin's request binding and validation"),
    "github.com/go-playground/locales/en": ("data bahasa Inggris untuk penerjemah", "English locale data for the translator"),
    "github.com/go-playground/locales/id": ("data bahasa Indonesia untuk penerjemah", "Indonesian locale data for the translator"),
    "github.com/go-playground/universal-translator": ("penerjemah banyak bahasa", "a multi-language translator"),
    "github.com/go-playground/validator/v10": ("validasi struct lewat tag (dipakai Gin)", "struct validation via tags (used by Gin)"),
    "github.com/go-playground/validator/v10/translations/en": ("kalimat error validasi bahasa Inggris", "English validation error sentences"),
    "github.com/go-playground/validator/v10/translations/id": ("kalimat error validasi bahasa Indonesia", "Indonesian validation error sentences"),
    "github.com/go-redis/redis_rate/v10": ("rate limit berbasis Redis", "Redis-backed rate limiting"),
    "github.com/golang-jwt/jwt/v5": ("membuat dan memverifikasi JSON Web Token", "creating and verifying JSON Web Tokens"),
    "github.com/google/wire": ("dependency injection lewat generate kode", "dependency injection by code generation"),
    "github.com/alicebob/miniredis/v2": ("server Redis palsu di memori untuk test", "a fake in-memory Redis server for tests"),
    "github.com/pressly/goose/v3": ("migration database dari file SQL", "database migrations from SQL files"),
    "github.com/pressly/goose/v3/lock": ("kunci supaya migration tidak jalan bersamaan", "locks so migrations do not run at the same time"),
    "golang.org/x/sync/singleflight": ("menggabungkan pemanggilan yang bersamaan", "merging simultaneous calls"),
    "gorm.io/gorm/clause": ("klausa SQL untuk GORM, misalnya RETURNING", "SQL clauses for GORM such as RETURNING"),
    "github.com/redis/go-redis/v9": ("client Redis resmi untuk Go", "the official Redis client for Go"),
    "github.com/redis/go-redis/v9/logging": ("pengaturan log library go-redis", "the go-redis library's log settings"),
    "github.com/spf13/viper": ("membaca config dari file dan environment variable", "reading config from files and environment variables"),
    "golang.org/x/crypto/bcrypt": ("hash password dengan bcrypt", "password hashing with bcrypt"),
    "gorm.io/driver/postgres": ("driver PostgreSQL untuk GORM", "the PostgreSQL driver for GORM"),
    "gorm.io/gorm": ("ORM GORM: query database lewat struct Go", "the GORM ORM: database queries through Go structs"),
    "toko/cmd/api": ("program utama: main.go", "the main program: main.go"),
    "toko/internal/apperror": ("AppError: error yang membawa status, code, dan pesan", "AppError: an error carrying a status, code and message"),
    "toko/internal/config": ("membaca config (Viper)", "loading config (Viper)"),
    "toko/internal/di": ("perakitan dependency dengan Wire", "dependency wiring with Wire"),
    "toko/internal/handler": ("handler HTTP: baca request, panggil service, tulis response", "HTTP handlers: read the request, call a service, write the response"),
    "toko/internal/middleware": ("middleware: request ID, log, error, auth, rate limit, timeout", "middleware: request ID, logging, errors, auth, rate limit, timeout"),
    "toko/internal/middleware_test": ("test middleware dari luar package", "middleware tests from outside the package"),
    "toko/internal/model": ("model tabel, input request, dan error sentinel", "table models, request inputs and sentinel errors"),
    "toko/internal/platform": ("koneksi ke PostgreSQL dan Redis, rate limiter, logger", "connections to PostgreSQL and Redis, the rate limiter, the logger"),
    "toko/internal/repository": ("penyimpanan data: GORM dan memory", "data storage: GORM and memory"),
    "toko/internal/server": ("router Gin, http.Server, dan health check", "the Gin router, http.Server and health checks"),
    "toko/internal/logging": ("logger per request lewat context", "the per-request logger through the context"),
    "toko/internal/migrations": ("file migration SQL dan cara menjalankannya", "the SQL migration files and how they run"),
    "toko/internal/service_test": ("test service dari luar package", "service tests from outside the package"),
    "toko/internal/server_test": ("test router dari luar package", "router tests from outside the package"),
    "toko/internal/service": ("logika bisnis: produk (cache), akun dan token, upload", "business logic: products (cache), accounts and tokens, uploads"),
    "toko/internal/validation": ("nama field dan bahasa pesan validasi", "field names and the language of validation messages"),
}
for path, (id_, en) in PKG.items():
    own = path.startswith("toko/")
    S("pkg:" + path, ("Package project ini: " if own else ("Package standar Go: " if "." not in path.split("/")[0] else "Library: ")) + id_ + ".",
      ("This project's package: " if own else ("Go standard library: " if "." not in path.split("/")[0] else "Library: ")) + en + ".")
