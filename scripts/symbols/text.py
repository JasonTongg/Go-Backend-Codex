# Explanations for the hover popups of the Shop API example project (examples/gin-project).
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
S("context.Context", "Interface pembawa batas waktu dan sinyal batal antar fungsi. Di project ini setiap fungsi repository dan service menerimanya sebagai parameter pertama, supaya query berhenti saat request dibatalkan.",
  "Interface that carries a deadline and a cancel signal between functions. In this project every repository and service function takes it as its first parameter, so queries stop when the request is cancelled.")
S("context.Context.Done", "Channel yang tertutup saat context dibatalkan atau waktunya habis. Di main dipakai dalam select untuk menunggu Ctrl+C / SIGTERM.",
  "A channel that is closed when the context is cancelled or its deadline passes. In main it is used in a select to wait for Ctrl+C / SIGTERM.",
  results=[("channel yang tertutup saat context selesai", "a channel closed when the context is done")])
S("context.WithTimeout", "Membuat context turunan yang otomatis dibatalkan setelah waktu tertentu. Di project ini membatasi graceful shutdown dan health check (2 detik).",
  "Creates a child context that is cancelled automatically after the given time. Here it limits graceful shutdown and the health check (2 seconds).",
  [("context induk", "the parent context"), ("lama waktu sebelum dibatalkan, misalnya 2*time.Second", "how long until it is cancelled, e.g. 2*time.Second")],
  [("context baru dengan batas waktu", "the new context with a deadline"), ("fungsi cancel; panggil dengan defer cancel() supaya resource dilepas", "the cancel func; call it with defer cancel() to release resources")])
S("sql.DB.Close", "Menutup pool koneksi database. Dipanggil oleh fungsi cleanup saat aplikasi berhenti.",
  "Closes the database connection pool. Called by the cleanup func when the app stops.", results=[ERR_NIL])
S("sql.DB.PingContext", "Mengecek apakah database masih bisa dihubungi. Dipakai health check /healthz.",
  "Checks that the database can still be reached. Used by the /healthz health check.",
  [("context dengan batas waktu ping", "context that limits how long the ping may take")], [("nil kalau database hidup", "nil if the database is up")])
S("json.Marshal", "Mengubah nilai Go (struct, slice, map) menjadi JSON. Di sini dipakai untuk menyimpan produk ke cache Redis.",
  "Turns a Go value (struct, slice, map) into JSON. Here it stores products in the Redis cache.",
  [("nilai yang mau diubah ke JSON", "the value to encode")], [("hasil JSON dalam bentuk byte", "the JSON bytes"), ("error kalau nilai tidak bisa diubah", "an error if the value cannot be encoded")])
S("json.Unmarshal", "Mengisi variabel Go dari data JSON. Di sini membaca produk dari cache Redis.",
  "Fills a Go variable from JSON data. Here it reads products back from the Redis cache.",
  [("data JSON", "the JSON data"), ("pointer ke variabel tujuan, misalnya &p", "pointer to the destination, e.g. &p")], [ERR_NIL])
S("json.SyntaxError", "Error saat JSON rusak (misalnya kurang kurung kurawal). ErrorHandler mengubahnya menjadi 400 bad_request.",
  "Error for malformed JSON (e.g. a missing brace). ErrorHandler turns it into 400 bad_request.")
S("errors.As", "Mengecek apakah err (atau error yang dibungkusnya) bertipe tertentu, lalu mengisinya ke target. Dipakai ErrorHandler untuk mengenali error validasi, JSON rusak, dan angka tidak valid.",
  "Checks whether err (or an error it wraps) has a given type and, if so, stores it in target. ErrorHandler uses it to recognise validation errors, broken JSON and bad numbers.",
  [("error yang diperiksa", "the error to inspect"), ("pointer ke variabel bertipe error yang dicari, misalnya &verrs", "pointer to a variable of the wanted error type, e.g. &verrs")],
  [("true kalau cocok dan target sudah terisi", "true if it matched and target was set")])
S("errors.Is", "Mengecek apakah err sama dengan error tertentu, termasuk kalau sudah dibungkus dengan %w. Contoh: errors.Is(err, gorm.ErrRecordNotFound).",
  "Checks whether err is a given error, even when wrapped with %w. Example: errors.Is(err, gorm.ErrRecordNotFound).",
  [("error yang diperiksa", "the error to inspect"), ("error pembanding, biasanya variabel seperti model.ErrNotFound", "the error to compare with, usually a variable such as model.ErrNotFound")],
  [("true kalau sama", "true if it matches")])
S("errors.Join", "Menggabungkan beberapa error menjadi satu. Dipakai validasi config supaya semua field yang kurang dilaporkan sekaligus. Kalau semua nil, hasilnya nil.",
  "Combines several errors into one. Config validation uses it to report every missing field at once. If all are nil, the result is nil.",
  [("daftar error; nil diabaikan", "the errors; nil ones are ignored")], [("satu error gabungan, atau nil", "one combined error, or nil")])
S("errors.New", "Membuat error baru dengan pesan tetap. Di model.go dipakai untuk error domain seperti ErrNotFound.",
  "Creates a new error with a fixed message. model.go uses it for domain errors such as ErrNotFound.",
  [("pesan error", "the error message")], [("error baru", "the new error")])
S("fmt.Errorf", "Membuat error dengan format, dan bisa membungkus error lain memakai %w supaya errors.Is/As tetap bisa mengenalinya.",
  "Builds a formatted error; %w wraps another error so errors.Is/As can still find it.",
  [("teks format, misalnya \"read config: %w\"", "the format text, e.g. \"read config: %w\""), ("nilai untuk mengisi format", "values for the format")],
  [("error baru", "the new error")])
S("fmt.Sprintf", "Menyusun string dari format. Di sini membuat key Redis seperti shop:product:7.",
  "Builds a string from a format. Here it builds Redis keys such as shop:product:7.",
  [("teks format, misalnya \"shop:product:%d\"", "the format text, e.g. \"shop:product:%d\""), ("nilai untuk mengisi format", "values for the format")], [("string hasil", "the resulting string")])
S("io.EOF", "Error \"tidak ada data lagi\". Saat body request kosong, ShouldBindJSON mengembalikan io.EOF, lalu ErrorHandler menjawab 400.",
  "The \"no more data\" error. With an empty request body ShouldBindJSON returns io.EOF, and ErrorHandler answers 400.")
S("slog.Error", "Menulis log level ERROR terstruktur: pesan diikuti pasangan key-value.",
  "Writes a structured ERROR log: a message followed by key-value pairs.",
  [("pesan log", "the log message"), ("pasangan key, value, misalnya \"err\", err", "key, value pairs, e.g. \"err\", err")])
S("slog.Info", "Menulis log level INFO terstruktur, misalnya alamat server yang sedang listen.",
  "Writes a structured INFO log, e.g. the address the server listens on.",
  [("pesan log", "the log message"), ("pasangan key, value", "key, value pairs")])
S("slog.Warn", "Menulis log level WARN. Dipakai saat Redis rate limit gagal: request tetap dilayani.",
  "Writes a WARN log. Used when the Redis rate limiter fails: the request is still served.",
  [("pesan log", "the log message"), ("pasangan key, value", "key, value pairs")])
S("math.Ceil", "Membulatkan ke atas. Retry-After harus bilangan bulat detik, jadi 0.3 detik menjadi 1.",
  "Rounds up. Retry-After must be whole seconds, so 0.3 s becomes 1.", [("angka yang dibulatkan", "the number to round")], [("hasil pembulatan ke atas", "the rounded-up value")])
S("http.ErrServerClosed", "Error yang dikembalikan ListenAndServe setelah Shutdown dipanggil. Ini tanda berhenti normal, bukan kegagalan.",
  "The error ListenAndServe returns after Shutdown is called. It means a normal stop, not a failure.")
S("http.Header.Set", "Mengisi satu header response (menimpa nilai lama). Dipakai untuk header X-RateLimit-* dan Retry-After.",
  "Sets one response header (replacing any old value). Used for the X-RateLimit-* and Retry-After headers.",
  [("nama header", "the header name"), ("nilai header", "the header value")])
S("http.Request.Context", "Context milik request HTTP. Dibatalkan otomatis kalau client memutus koneksi, jadi diteruskan ke service dan database.",
  "The HTTP request's context. It is cancelled when the client disconnects, so it is passed on to services and the database.",
  results=[("context request ini", "this request's context")])
S("http.ResponseWriter.Header", "Map header response yang belum terkirim. Isi sebelum body ditulis.",
  "The map of response headers not yet sent. Fill it before the body is written.", results=[("header response", "the response headers")])
S("http.Server", "Server HTTP standar Go. Di project ini dibuat oleh NewHTTPServer dengan alamat, handler Gin, dan timeout.",
  "Go's standard HTTP server. Here NewHTTPServer builds it with the address, the Gin handler and timeouts.")
S("http.Server.ListenAndServe", "Mulai menerima request di alamat Addr. Fungsi ini terus berjalan sampai server berhenti.",
  "Starts accepting requests on Addr. It keeps running until the server stops.",
  results=[("selalu error; http.ErrServerClosed berarti berhenti normal lewat Shutdown", "always an error; http.ErrServerClosed means a normal stop via Shutdown")])
S("http.Server.Shutdown", "Graceful shutdown: berhenti menerima request baru dan menunggu request yang sedang jalan selesai.",
  "Graceful shutdown: stops accepting new requests and waits for running ones to finish.",
  [("batas waktu menunggu; kalau habis, Shutdown menyerah", "how long to wait; when it runs out, Shutdown gives up")], [ERR_NIL])
for code, name, id_, en in [
    (400, "StatusBadRequest", "request tidak bisa dibaca (JSON rusak, body kosong)", "the request cannot be read (broken JSON, empty body)"),
    (409, "StatusConflict", "bentrok dengan data yang ada, misalnya email sudah terdaftar", "conflicts with existing data, e.g. the email is taken"),
    (201, "StatusCreated", "data baru berhasil dibuat", "new data was created"),
    (500, "StatusInternalServerError", "kesalahan di server yang tidak terduga", "an unexpected server error"),
    (204, "StatusNoContent", "berhasil, tanpa body (dipakai setelah DELETE)", "success with no body (used after DELETE)"),
    (404, "StatusNotFound", "data tidak ditemukan", "the data was not found"),
    (200, "StatusOK", "berhasil", "success"),
    (503, "StatusServiceUnavailable", "layanan sedang tidak siap, misalnya database mati", "the service is not ready, e.g. the database is down"),
    (429, "StatusTooManyRequests", "terlalu banyak request, kena rate limit", "too many requests, rate limited"),
    (401, "StatusUnauthorized", "belum login atau token tidak valid", "not logged in or the token is invalid"),
    (422, "StatusUnprocessableEntity", "JSON terbaca tapi isinya tidak lolos validasi", "the JSON was read but failed validation"),
]:
    S("http." + name, f"Kode status HTTP {code}: {id_}.", f"HTTP status code {code}: {en}.")
S("os.Exit", "Menghentikan program dengan kode keluar. Kode selain 0 berarti gagal.",
  "Stops the program with an exit code. Anything but 0 means failure.", [("kode keluar; 1 = gagal", "the exit code; 1 = failure")])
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
S("strconv.FormatUint", "Mengubah angka uint64 menjadi teks. Dipakai untuk menyusun header Location /api/v1/products/7.",
  "Turns a uint64 into text. Used to build the Location header /api/v1/products/7.",
  [("angkanya", "the number"), ("basis bilangan; 10 = desimal", "the base; 10 = decimal")], [("angka dalam bentuk string", "the number as a string")])
S("strconv.Itoa", "Mengubah int menjadi string. Nilai header harus string.", "Turns an int into a string. Header values must be strings.",
  [("angkanya", "the number")], [("angka dalam bentuk string", "the number as a string")])
S("strconv.NumError", "Error saat teks tidak bisa diubah menjadi angka, misalnya /products/abc. ErrorHandler menjawab 400.",
  "Error when text cannot become a number, e.g. /products/abc. ErrorHandler answers 400.")
S("strings.Cut", "Memotong string di pemisah pertama. Dipakai untuk memisah \"Bearer <token>\".",
  "Splits a string at the first separator. Used to split \"Bearer <token>\".",
  [("string asal", "the source string"), ("pemisah", "the separator")],
  [("bagian sebelum pemisah", "the part before the separator"), ("bagian sesudah pemisah", "the part after it"), ("true kalau pemisah ditemukan", "true if the separator was found")])
S("strings.EqualFold", "Membandingkan dua string tanpa memedulikan huruf besar/kecil: \"bearer\" sama dengan \"Bearer\".",
  "Compares two strings ignoring case: \"bearer\" equals \"Bearer\".", [("string pertama", "the first string"), ("string kedua", "the second string")], [("true kalau sama", "true if equal")])
S("strings.NewReplacer", "Membuat pengganti teks. Di config, titik diganti garis bawah supaya server.addr dibaca dari APP_SERVER_ADDR.",
  "Builds a text replacer. In config, dots become underscores so server.addr is read from APP_SERVER_ADDR.",
  [("pasangan lama, baru: \".\", \"_\"", "old, new pairs: \".\", \"_\"")], [("replacer siap pakai", "the replacer")])
S("strings.ToLower", "Mengubah ke huruf kecil. Email disimpan huruf kecil supaya A@x.com dan a@x.com dianggap sama.",
  "Lower-cases a string. Emails are stored lower-case so A@x.com and a@x.com count as the same.", [("string asal", "the source string")], [("versi huruf kecil", "the lower-case version")])
S("strings.TrimSpace", "Membuang spasi di awal dan akhir string.", "Removes spaces at both ends of a string.", [("string asal", "the source string")], [("string tanpa spasi di ujung", "the trimmed string")])
S("time.Duration", "Lama waktu dalam nanodetik. Viper bisa membaca teks seperti \"5s\" atau \"10m\" dari config langsung menjadi Duration.",
  "A length of time in nanoseconds. Viper reads text such as \"5s\" or \"10m\" from config straight into a Duration.")
S("time.Duration.Seconds", "Lama waktu dalam detik (desimal).", "The duration in seconds (fractional).", results=[("jumlah detik", "the number of seconds")])
S("time.Now", "Waktu saat ini.", "The current time.", results=[("waktu sekarang", "the current time")])
S("time.Second", "Satu detik. 2*time.Second berarti dua detik.", "One second. 2*time.Second means two seconds.")
S("time.Time", "Satu titik waktu (tanggal + jam). GORM mengisi CreatedAt/UpdatedAt otomatis.", "A point in time (date + clock). GORM fills CreatedAt/UpdatedAt automatically.")
S("time.Time.Add", "Menambah lama waktu ke sebuah waktu. Dipakai untuk menghitung kapan token kedaluwarsa.",
  "Adds a duration to a time. Used to compute when the token expires.", [("lama waktu yang ditambahkan", "the duration to add")], [("waktu baru", "the new time")])

# ---------------- gin ----------------
S("gin.Context", "Objek utama Gin untuk satu request: membaca input (param, query, body, header) dan menulis response. Setiap handler menerimanya sebagai c.",
  "Gin's main object for one request: read input (params, query, body, headers) and write the response. Every handler receives it as c.")
S("gin.Context.Abort", "Menghentikan rantai handler: handler berikutnya tidak dijalankan. Response tidak ditulis otomatis.",
  "Stops the handler chain: later handlers do not run. It does not write a response.")
S("gin.Context.AbortWithStatusJSON", "Abort ditambah langsung menulis status dan body JSON. Dipakai ErrorHandler untuk mengirim error.",
  "Abort plus writing a status and a JSON body at once. ErrorHandler uses it to send errors.",
  [("kode status HTTP", "the HTTP status code"), ("isi body, misalnya gin.H{\"error\": ...}", "the body, e.g. gin.H{\"error\": ...}")])
S("gin.Context.ClientIP", "Alamat IP client. Karena SetTrustedProxies(nil), ini alamat koneksi asli dan header X-Forwarded-For diabaikan, jadi tidak bisa dipalsukan untuk lolos rate limit.",
  "The client's IP. Because of SetTrustedProxies(nil) it is the real connection address and X-Forwarded-For is ignored, so it cannot be faked to dodge the rate limit.",
  results=[("alamat IP", "the IP address")])
S("gin.Context.Error", "Mencatat error ke c.Errors tanpa menulis response. ErrorHandler membaca error terakhir lalu menentukan status dan pesannya di satu tempat.",
  "Records an error in c.Errors without writing a response. ErrorHandler reads the last one and picks the status and message in one place.",
  [("error yang dicatat", "the error to record")], [("error versi Gin; biasanya diabaikan dengan _ =", "Gin's wrapped error; usually ignored with _ =")])
S("gin.Context.GetHeader", "Membaca satu header request. Nama header tidak peka huruf besar/kecil.",
  "Reads one request header. Header names are case-insensitive.", [("nama header, misalnya \"Authorization\"", "the header name, e.g. \"Authorization\"")], [("isi header, atau string kosong", "the header value, or an empty string")])
S("gin.Context.Header", "Mengisi header response. Harus dipanggil sebelum c.JSON. Di sini menandai X-Cache: HIT/MISS dan Location.",
  "Sets a response header. Must be called before c.JSON. Here it sets X-Cache: HIT/MISS and Location.",
  [("nama header", "the header name"), ("nilai header", "the header value")])
S("gin.Context.JSON", "Menulis status dan body JSON ke client.", "Writes a status and a JSON body to the client.",
  [("kode status, misalnya http.StatusOK", "the status code, e.g. http.StatusOK"), ("data yang diubah ke JSON, misalnya gin.H{\"data\": p}", "the data to encode, e.g. gin.H{\"data\": p}")])
S("gin.Context.Next", "Di middleware: jalankan handler berikutnya dulu, lalu lanjutkan kode setelah Next. ErrorHandler memakainya untuk memeriksa error setelah handler selesai.",
  "In middleware: run the next handlers first, then continue after Next. ErrorHandler uses it to inspect errors once the handler is done.")
S("gin.Context.ShouldBindJSON", "Membaca body JSON ke struct lalu menjalankan validasi tag binding. Tidak menulis response sendiri; error dikembalikan.",
  "Reads the JSON body into a struct and runs the binding tag validation. It writes no response; it returns the error.",
  [("pointer ke struct tujuan, misalnya &in", "pointer to the target struct, e.g. &in")], [("nil kalau berhasil; error JSON atau validator.ValidationErrors kalau gagal", "nil on success; a JSON error or validator.ValidationErrors on failure")])
S("gin.Context.ShouldBindQuery", "Mengisi struct dari query string (?page=2&per_page=10) memakai tag form, lalu memvalidasinya.",
  "Fills a struct from the query string (?page=2&per_page=10) using form tags, then validates it.",
  [("pointer ke struct tujuan", "pointer to the target struct")], [ERR_NIL])
S("gin.Context.ShouldBindUri", "Mengisi struct dari path parameter (/products/:id) memakai tag uri, lalu memvalidasinya.",
  "Fills a struct from path parameters (/products/:id) using uri tags, then validates it.",
  [("pointer ke struct tujuan", "pointer to the target struct")], [ERR_NIL])
S("gin.Context.Status", "Menulis status saja tanpa body, misalnya 204 setelah delete.", "Writes only a status, no body, e.g. 204 after a delete.",
  [("kode status HTTP", "the HTTP status code")])
S("gin.Engine", "Router utama Gin. Mendaftarkan route dan middleware, lalu dipasang sebagai Handler di http.Server.",
  "Gin's main router. It holds routes and middleware and is set as the Handler of http.Server.")
S("gin.Engine.SetTrustedProxies", "Menentukan proxy yang dipercaya untuk header X-Forwarded-For. nil = tidak percaya siapa pun.",
  "Sets which proxies are trusted for X-Forwarded-For. nil = trust nobody.",
  [("daftar IP/CIDR proxy; nil = tidak ada", "proxy IPs/CIDRs; nil = none")], [("error kalau alamat tidak valid", "an error if an address is invalid")])
S("gin.Engine.Use", "Memasang middleware global untuk semua route.", "Adds global middleware for every route.", [VARIADIC_H], [IROUTES])
S("gin.H", "Singkatan map[string]any untuk menyusun JSON dengan cepat: gin.H{\"data\": p}.", "Shorthand for map[string]any to build JSON quickly: gin.H{\"data\": p}.")
S("gin.HandlerFunc", "Tipe fungsi handler dan middleware Gin: func(c *gin.Context).", "The type of Gin handlers and middleware: func(c *gin.Context).")
S("gin.New", "Membuat router Gin kosong tanpa middleware bawaan. Berbeda dengan gin.Default yang sudah memasang Logger dan Recovery.",
  "Creates an empty Gin router with no default middleware, unlike gin.Default which adds Logger and Recovery.",
  [("opsi tambahan (jarang dipakai)", "extra options (rarely used)")], [("router baru", "the new router")])
S("gin.Recovery", "Middleware yang menangkap panic di handler dan menjawab 500, supaya server tidak mati.",
  "Middleware that catches a panic in a handler and answers 500, so the server keeps running.", results=[("middleware recovery", "the recovery middleware")])
for m in ["DELETE", "GET", "POST", "PUT"]:
    S("gin.RouterGroup." + m, f"Mendaftarkan route untuk method {m}.", f"Registers a route for the {m} method.",
      [("path relatif, boleh memakai :param", "the relative path; may use :param"), VARIADIC_H], [IROUTES])
S("gin.RouterGroup.Group", "Membuat kelompok route dengan awalan path dan middleware yang sama, misalnya /api/v1 dengan rate limit.",
  "Creates a group of routes sharing a path prefix and middleware, e.g. /api/v1 with a rate limit.",
  [("awalan path", "the path prefix"), ("middleware khusus grup ini", "middleware for this group only")], [("grup baru; daftarkan route di sini", "the new group; register routes on it")])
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
S("validator.FieldError.Field", "Nama field yang gagal. Karena UseJSONFieldNames, namanya sesuai tag json (price, bukan Price).",
  "The name of the failing field. Because of UseJSONFieldNames it is the json name (price, not Price).", results=[("nama field", "the field name")])
S("validator.FieldError.Param", "Parameter aturan, misalnya 3 pada min=3.", "The rule's parameter, e.g. 3 in min=3.", results=[("parameter aturan, atau kosong", "the parameter, or empty")])
S("validator.FieldError.Tag", "Nama aturan yang gagal, misalnya required atau min.", "The name of the failed rule, e.g. required or min.", results=[("nama aturan", "the rule name")])
S("validator.Validate", "Mesin validasi go-playground yang dipakai Gin untuk tag binding.", "The go-playground validation engine Gin uses for binding tags.")
S("validator.Validate.RegisterTagNameFunc", "Mengatur nama field di pesan error. Di sini memakai nama dari tag json.",
  "Sets how field names appear in errors. Here they come from the json tag.",
  [("fungsi yang menerima field struct dan mengembalikan namanya", "a func that gets a struct field and returns its name")])
S("validator.ValidationErrors", "Daftar error validasi, satu per field. ErrorHandler mengubahnya menjadi 422 dengan detail per field.",
  "The list of validation errors, one per field. ErrorHandler turns it into 422 with per-field details.")

# ---------------- redis_rate ----------------
S("redis_rate.Limit", "Aturan rate limit: berapa request per periode. Dibuat dengan PerMinute, PerSecond, dll.",
  "A rate-limit rule: how many requests per period. Built with PerMinute, PerSecond, etc.")
S("redis_rate.Limiter", "Rate limiter yang menyimpan hitungannya di Redis, jadi batasnya berlaku untuk semua instance API.",
  "A rate limiter that keeps its counters in Redis, so the limit holds across every API instance.")
S("redis_rate.Limiter.Allow", "Meminta izin untuk satu request. Hitungan disimpan di Redis per key.",
  "Asks permission for one request. The count is kept in Redis per key.",
  [(CTX_ID, CTX_EN), ("key penghitung, misalnya shop:rl:api:<ip>", "the counter key, e.g. shop:rl:api:<ip>"), ("aturan batasnya", "the limit rule")],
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
  [("algoritma tanda tangan, misalnya jwt.SigningMethodHS256", "the signing algorithm, e.g. jwt.SigningMethodHS256"), ("isi token: subject, issuer, waktu kedaluwarsa, dll.", "the token's claims: subject, issuer, expiry, etc."), ("opsi tambahan (jarang dipakai)", "extra options (rarely used)")],
  [("token; tanda tangani dengan SignedString", "the token; sign it with SignedString")])
S("jwt.ParseWithClaims", "Membaca dan memverifikasi token: tanda tangan, algoritma, issuer, dan masa berlaku.",
  "Parses and verifies a token: signature, algorithm, issuer and expiry.",
  [("token dari header Authorization", "the token from the Authorization header"), ("pointer struct klaim yang akan diisi", "pointer to the claims struct to fill"), ("fungsi yang mengembalikan kunci rahasia", "a func that returns the secret key"), ("aturan pemeriksaan tambahan (WithIssuer, dll.)", "extra checks (WithIssuer, etc.)")],
  [("token hasil parse", "the parsed token"), ("error kalau token tidak valid atau kedaluwarsa", "an error if the token is invalid or expired")])
S("jwt.RegisteredClaims", "Klaim standar JWT: Subject (id user), Issuer, IssuedAt, ExpiresAt, dll.", "The standard JWT claims: Subject (user id), Issuer, IssuedAt, ExpiresAt, etc.")
S("jwt.SigningMethodHS256", "Algoritma HMAC-SHA256: token ditandatangani dan diperiksa dengan satu kunci rahasia yang sama.",
  "The HMAC-SHA256 algorithm: tokens are signed and checked with one shared secret.")
S("jwt.Token", "Token JWT: header, klaim, dan tanda tangan.", "A JWT: header, claims and signature.")
S("jwt.Token.SignedString", "Menandatangani token dan menghasilkan string yang dikirim ke client.",
  "Signs the token and produces the string sent to the client.",
  [("kunci rahasia; untuk HS256 berupa []byte", "the secret key; []byte for HS256")], [("token siap pakai", "the signed token"), ("error kalau penandatanganan gagal", "an error if signing fails")])
S("jwt.WithExpirationRequired", "Menolak token yang tidak punya waktu kedaluwarsa (exp).", "Rejects tokens without an expiry (exp).",
  results=[("opsi parser", "a parser option")])
S("jwt.WithIssuer", "Menolak token yang issuer-nya berbeda.", "Rejects tokens from a different issuer.", [("issuer yang diharapkan", "the expected issuer")], [("opsi parser", "a parser option")])
S("jwt.WithValidMethods", "Hanya menerima algoritma tertentu. Mencegah serangan ganti algoritma (misalnya alg: none).",
  "Accepts only the given algorithms. Stops algorithm-switch attacks (e.g. alg: none).",
  [("algoritma yang diizinkan, misalnya []string{\"HS256\"}", "allowed algorithms, e.g. []string{\"HS256\"}")], [("opsi parser", "a parser option")])

# ---------------- wire ----------------
S("wire.Bind", "Memberi tahu Wire: kalau ada yang butuh interface ini, berikan tipe konkret itu. Di sini middleware.TokenVerifier diisi *service.AuthService.",
  "Tells Wire: whoever needs this interface gets that concrete type. Here middleware.TokenVerifier is filled by *service.AuthService.",
  [("pointer ke interface, misalnya new(middleware.TokenVerifier)", "pointer to the interface, e.g. new(middleware.TokenVerifier)"), ("pointer ke tipe konkret", "pointer to the concrete type")], [("aturan binding untuk NewSet", "a binding for NewSet")])
S("wire.Build", "Penanda di fungsi injector: daftar provider yang dirakit Wire. Fungsi ini tidak pernah benar-benar dijalankan; wire membaca dan menghasilkan wire_gen.go.",
  "Marker in an injector func: the providers Wire should assemble. It never really runs; wire reads it and generates wire_gen.go.",
  [("provider atau set provider", "providers or provider sets")], [("tidak dipakai", "unused")])
S("wire.FieldsOf", "Menjadikan field struct sebagai provider. Di sini cfg.Server, cfg.Database, dll. bisa langsung dipakai fungsi lain.",
  "Turns struct fields into providers. Here cfg.Server, cfg.Database, etc. can be used directly by other funcs.",
  [("pointer ke tipe struct, misalnya new(*config.Config)", "pointer to the struct type, e.g. new(*config.Config)"), ("nama field yang disediakan", "the field names to provide")], [("provider field", "the field providers")])
S("wire.NewSet", "Mengelompokkan provider menjadi satu set.", "Groups providers into one set.", [("provider, binding, atau set lain", "providers, bindings or other sets")], [("set provider", "the provider set")])
S("wire.Struct", "Provider yang mengisi field struct secara otomatis. \"*\" = semua field.", "A provider that fills a struct's fields automatically. \"*\" = all fields.",
  [("pointer ke tipe struct, misalnya new(App)", "pointer to the struct type, e.g. new(App)"), ("field yang diisi; \"*\" = semua", "fields to fill; \"*\" = all")], [("provider struct", "the struct provider")])

# ---------------- go-redis ----------------
S("redis.Client", "Client Redis dengan pool koneksi. Aman dipakai bersama oleh banyak goroutine.", "A Redis client with a connection pool. Safe to share between goroutines.")
S("redis.Client.Close", "Menutup semua koneksi ke Redis.", "Closes every connection to Redis.", results=[ERR_NIL])
S("redis.NewClient", "Membuat client Redis. Belum langsung terhubung; koneksi dibuat saat perintah pertama.",
  "Creates a Redis client. It does not connect yet; the first command opens a connection.", [("alamat, password, nomor DB", "address, password, DB number")], [("client baru", "the new client")])
S("redis.Options", "Pengaturan client Redis: Addr, Password, DB, ukuran pool, timeout.", "Redis client settings: Addr, Password, DB, pool size, timeouts.")
S("redis.StringCmd.Bytes", "Hasil GET dalam bentuk byte. Kalau key tidak ada, errornya redis.Nil.",
  "The GET result as bytes. If the key does not exist, the error is redis.Nil.", results=[("isi key", "the value"), ("redis.Nil kalau tidak ada, atau error koneksi", "redis.Nil if missing, or a connection error")])
S("redis.StringCmd.Int64", "Hasil GET sebagai angka. Kalau key tidak ada, hasilnya 0 dengan error redis.Nil.",
  "The GET result as a number. If the key does not exist you get 0 and redis.Nil.", results=[("angkanya", "the number"), ("redis.Nil atau error lain", "redis.Nil or another error")])
S("redis.baseCmd.Err", "Error dari perintah Redis, tanpa membaca nilainya.", "The command's error, without reading its value.", results=[ERR_NIL])
S("redis.cmdable.Del", "DEL: menghapus key. Dipakai untuk membuang cache produk setelah update/delete.",
  "DEL: deletes keys. Used to drop a product's cache after an update or delete.", [(CTX_ID, CTX_EN), ("key yang dihapus", "the keys to delete")], [("perintah; .Val() = jumlah key yang terhapus", "the command; .Val() = how many keys were deleted")])
S("redis.cmdable.Get", "GET: membaca nilai sebuah key. Method ini milik *redis.Client.", "GET: reads a key's value. A method of *redis.Client.",
  [(CTX_ID, CTX_EN), ("nama key", "the key")], [("perintah; ambil hasil dengan .Bytes(), .Int64(), dll.", "the command; read it with .Bytes(), .Int64(), etc.")])
S("redis.cmdable.Incr", "INCR: menambah angka di key sebanyak 1 (key baru dimulai dari 0). Dipakai untuk menaikkan versi cache daftar produk.",
  "INCR: adds 1 to the number in a key (a new key starts at 0). Used to bump the product-list cache version.", [(CTX_ID, CTX_EN), ("nama key", "the key")], [("perintah; .Val() = nilai baru", "the command; .Val() = the new value")])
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
  [("DSN, misalnya host=... user=... dbname=...", "the DSN, e.g. host=... user=... dbname=...")], [("dialector untuk gorm.Open", "a dialector for gorm.Open")])
S("gorm.Config", "Pengaturan GORM, misalnya Logger dan TranslateError.", "GORM settings such as Logger and TranslateError.")
S("gorm.DB", "Koneksi GORM. Setiap method berantai (Where, Order, ...) menghasilkan *gorm.DB baru; error dibaca dari .Error.",
  "A GORM handle. Each chained method (Where, Order, ...) returns a new *gorm.DB; read errors from .Error.")
S("gorm.DB.AutoMigrate", "Membuat atau menyesuaikan tabel dari struct. Cocok untuk contoh; di produksi biasanya memakai file migrasi.",
  "Creates or updates tables from structs. Fine for examples; production usually uses migration files.", [("pointer ke model, misalnya &model.User{}", "pointers to models, e.g. &model.User{}")], [ERR_NIL])
S("gorm.DB.Count", "Menghitung jumlah baris yang cocok (SELECT count(*)).", "Counts matching rows (SELECT count(*)).", [("pointer ke variabel int64 penampung hasil", "pointer to an int64 to receive the count")], [(TX_ID, TX_EN)])
S("gorm.DB.Create", "INSERT satu baris (atau slice). ID dan CreatedAt terisi otomatis ke struct.", "INSERTs a row (or a slice). ID and CreatedAt are filled back into the struct.",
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
S("gorm.DB.Model", "Menentukan tabel yang dipakai dari tipe struct, misalnya sebelum Count.", "Picks the table from a struct type, e.g. before Count.",
  [("pointer ke model, misalnya &model.Product{}", "pointer to a model, e.g. &model.Product{}")], [(TX_ID, TX_EN)])
S("gorm.DB.Offset", "OFFSET: lewati sejumlah baris (untuk pagination).", "OFFSET: skip some rows (for pagination).", [("jumlah baris yang dilewati", "rows to skip")], [(TX_ID, TX_EN)])
S("gorm.DB.Order", "ORDER BY: urutan hasil.", "ORDER BY: the result order.", [("kolom dan arah, misalnya \"id\" atau \"price desc\"", "column and direction, e.g. \"id\" or \"price desc\"")], [(TX_ID, TX_EN)])
S("gorm.DB.Save", "UPDATE semua kolom berdasarkan primary key (INSERT kalau ID kosong).", "UPDATEs every column by primary key (INSERT if the ID is zero).",
  [("pointer ke data", "pointer to the data")], [(TX_ID, TX_EN)])
S("gorm.DB.Where", "WHERE: kondisi query. Pakai ? supaya nilai di-escape (aman dari SQL injection).",
  "WHERE: query conditions. Use ? so values are escaped (safe from SQL injection).", [("kondisi, misalnya \"email = ?\"", "the condition, e.g. \"email = ?\""), ("nilai untuk setiap ?", "values for each ?")], [(TX_ID, TX_EN)])
S("gorm.DB.WithContext", "Menempelkan context ke query: kalau request dibatalkan, query ikut berhenti.",
  "Attaches a context to the query: if the request is cancelled, the query stops too.", [(CTX_ID, CTX_EN)], [("*gorm.DB yang membawa context", "a *gorm.DB carrying the context")])
S("gorm.ErrDuplicatedKey", "Error unique constraint dilanggar (misalnya email kembar). Muncul karena TranslateError: true.",
  "Unique constraint violation (e.g. a duplicate email). Returned because of TranslateError: true.")
S("gorm.ErrRecordNotFound", "Error saat First/Take tidak menemukan baris.", "The error when First/Take finds no row.")
S("gorm.Open", "Membuka koneksi database lewat GORM.", "Opens a database connection through GORM.",
  [("driver, misalnya postgres.Open(dsn)", "the driver, e.g. postgres.Open(dsn)"), ("pengaturan, misalnya &gorm.Config{...}", "settings, e.g. &gorm.Config{...}")], [("koneksi GORM", "the GORM handle"), ("error kalau gagal terhubung", "an error if it cannot connect")])
S("logger.Default", "Logger bawaan GORM.", "GORM's default logger.")
S("logger.Interface.LogMode", "Membuat salinan logger dengan level log tertentu.", "Returns a copy of the logger with the given log level.",
  [("level log, misalnya logger.Silent", "the log level, e.g. logger.Silent")], [("logger baru", "the new logger")])
S("logger.Silent", "Level log GORM: tidak menulis apa pun (query SQL tidak dicetak).", "GORM log level: print nothing (SQL is not logged).")

# ---------------- this project ----------------
OWN_CFG = ("berisi bagian config untuk {id}", "the config section for {en}")
for name, id_, en in [("Cache", "cache (TTL produk)", "the cache (product TTL)"), ("Config", "seluruh aplikasi; diisi config.Load", "the whole app; filled by config.Load"),
                      ("Database", "database (DSN)", "the database (DSN)"), ("JWT", "JWT (secret, issuer, TTL)", "JWT (secret, issuer, TTL)"),
                      ("RateLimit", "rate limit (batas per menit)", "the rate limit (per-minute limits)"), ("Redis", "Redis (alamat, password, DB)", "Redis (address, password, DB)"),
                      ("Server", "server HTTP (alamat, mode, timeout)", "the HTTP server (address, mode, timeouts)")]:
    S("config." + name, "Struct " + OWN_CFG[0].format(id=id_) + ".", "Struct for " + OWN_CFG[1].format(en=en) + ".")
S("config.Load", "Membaca config.yaml, menimpanya dengan environment variable APP_*, lalu memvalidasi field wajib.",
  "Reads config.yaml, overrides it with APP_* environment variables, then checks required fields.",
  [("path file config", "the config file path")], [("config yang sudah terisi", "the filled config"), ("error kalau file, format, atau field wajib bermasalah", "an error for a bad file, format or missing field")])
S("di.InitializeApp", "Injector buatan Wire: merakit semua dependency dari config sampai *http.Server.",
  "The Wire-generated injector: builds every dependency from config up to *http.Server.",
  [("config aplikasi", "the app config")], [("aplikasi siap jalan", "the ready app"), ("cleanup: menutup database dan Redis", "cleanup: closes the database and Redis"), ("error kalau ada yang gagal dibuat", "an error if anything fails to build")])
for h, ms in [("AuthHandler", [("Login", "POST /auth/login: cek email dan password, kirim access token.", "POST /auth/login: checks email and password, returns an access token."),
                                ("Register", "POST /auth/register: daftar user baru.", "POST /auth/register: signs up a new user.")]),
              ("HealthHandler", [("Check", "GET /healthz: cek database dan Redis; 503 kalau salah satunya mati.", "GET /healthz: checks the database and Redis; 503 if either is down.")]),
              ("ProductHandler", [("Create", "POST /products (admin): tambah produk.", "POST /products (admin): adds a product."),
                                  ("Delete", "DELETE /products/:id (admin): hapus produk.", "DELETE /products/:id (admin): deletes a product."),
                                  ("Get", "GET /products/:id: satu produk, dengan cache.", "GET /products/:id: one product, cached."),
                                  ("List", "GET /products: daftar produk per halaman, dengan cache.", "GET /products: products page by page, cached."),
                                  ("Update", "PUT /products/:id (admin): ubah produk.", "PUT /products/:id (admin): updates a product.")])]:
    S("handler." + h, f"Handler HTTP untuk {h.replace('Handler', '').lower()}.", f"HTTP handlers for {h.replace('Handler', '').lower()}.")
    for m, id_, en in ms:
        S(f"handler.{h}.{m}", "Handler " + id_, "Handler " + en, [GIN_C])
S("handler.NewAuthHandler", "Constructor AuthHandler (dipanggil Wire).", "AuthHandler constructor (called by Wire).", [("service auth", "the auth service")], [("handler baru", "the new handler")])
S("handler.NewHealthHandler", "Constructor HealthHandler (dipanggil Wire).", "HealthHandler constructor (called by Wire).",
  [("koneksi database", "the database handle"), ("client Redis", "the Redis client")], [("handler baru", "the new handler")])
S("handler.NewProductHandler", "Constructor ProductHandler (dipanggil Wire).", "ProductHandler constructor (called by Wire).", [("service produk", "the product service")], [("handler baru", "the new handler")])
S("middleware.Auth", "Middleware JWT: membaca \"Authorization: Bearer <token>\" dan menolak dengan 401 kalau tidak valid.",
  "JWT middleware: reads \"Authorization: Bearer <token>\" and rejects with 401 when invalid.", [("pemeriksa token (diisi *service.AuthService)", "the token checker (filled by *service.AuthService)")], [("middleware Gin", "the Gin middleware")])
S("middleware.ErrorHandler", "Middleware yang mengubah error dari c.Error menjadi response JSON dengan status yang tepat, di satu tempat.",
  "Middleware that turns errors from c.Error into a JSON response with the right status, in one place.", results=[("middleware Gin", "the Gin middleware")])
S("middleware.RateLimit", "Middleware rate limit per IP dengan Redis. Mengirim header X-RateLimit-* dan 429 + Retry-After kalau melewati batas.",
  "Per-IP rate-limit middleware backed by Redis. Sends X-RateLimit-* headers and 429 + Retry-After when over the limit.",
  [("limiter Redis", "the Redis limiter"), ("nama grup batas, bagian dari key Redis", "the limit group's name, part of the Redis key"), ("aturan batas", "the limit rule")], [("middleware Gin", "the Gin middleware")])
S("middleware.TokenVerifier", "Interface kecil yang dibutuhkan middleware Auth: cukup method Verify. Dengan begitu middleware tidak bergantung pada service.",
  "The small interface the Auth middleware needs: just Verify. So middleware does not depend on the service package.")
S("middleware.UseJSONFieldNames", "Mengatur validator supaya nama field di error memakai nama json (price, bukan Price).",
  "Makes the validator report json field names (price, not Price).")
for name, id_, en in [("ErrEmailTaken", "email sudah terdaftar → 409", "email already registered → 409"), ("ErrInvalidCredentials", "email atau password salah → 401", "wrong email or password → 401"),
                      ("ErrNotFound", "data tidak ada → 404", "data not found → 404"), ("ErrTooManyRequests", "kena rate limit → 429", "rate limited → 429"),
                      ("ErrUnauthorized", "token tidak ada atau tidak valid → 401", "missing or invalid token → 401")]:
    S("model." + name, f"Error domain: {id_}. ErrorHandler memetakannya ke status HTTP.", f"Domain error: {en}. ErrorHandler maps it to an HTTP status.")
S("model.Product", "Model tabel products: ID, Name, Price, Stock, waktu dibuat/diubah.", "The products table model: ID, Name, Price, Stock, timestamps.")
S("model.User", "Model tabel users: ID, Email (unik), PasswordHash, Role.", "The users table model: ID, Email (unique), PasswordHash, Role.")
S("platform.NewDB", "Membuka PostgreSQL lewat GORM dan menjalankan AutoMigrate.", "Opens PostgreSQL through GORM and runs AutoMigrate.",
  [("config database", "the database config")], [("koneksi GORM", "the GORM handle"), ("cleanup yang menutup koneksi", "a cleanup that closes it"), ("error kalau gagal", "an error on failure")])
S("platform.NewLimiter", "Membungkus redis_rate.NewLimiter supaya bisa dipakai Wire.", "Wraps redis_rate.NewLimiter so Wire can use it.", [("client Redis", "the Redis client")], [("rate limiter", "the rate limiter")])
S("platform.NewRedis", "Membuat client Redis lalu PING untuk memastikan terhubung.", "Creates a Redis client and PINGs it to make sure it is reachable.",
  [("config Redis", "the Redis config")], [("client Redis", "the Redis client"), ("cleanup yang menutup client", "a cleanup that closes it"), ("error kalau Redis tidak bisa dihubungi", "an error if Redis is unreachable")])
S("repository.NewProductRepository", "Constructor repository produk berbasis GORM.", "Constructor for the GORM-backed product repository.", [("koneksi GORM", "the GORM handle")], [("repository produk", "the product repository")])
S("repository.NewUserRepository", "Constructor repository user berbasis GORM.", "Constructor for the GORM-backed user repository.", [("koneksi GORM", "the GORM handle")], [("repository user", "the user repository")])
S("repository.ProductRepository", "Interface akses data produk. Service hanya mengenal interface ini, bukan GORM.", "The product data-access interface. The service only knows this interface, not GORM.")
S("repository.ProductRepository.Create", "Menyimpan produk baru.", "Saves a new product.", [(CTX_ID, CTX_EN), ("produk; ID terisi setelah berhasil", "the product; its ID is set on success")], [ERR_NIL])
S("repository.ProductRepository.Delete", "Menghapus produk; model.ErrNotFound kalau tidak ada.", "Deletes a product; model.ErrNotFound if missing.", [(CTX_ID, CTX_EN), ("id produk", "the product id")], [ERR_NIL])
S("repository.ProductRepository.Get", "Mengambil satu produk; model.ErrNotFound kalau tidak ada.", "Gets one product; model.ErrNotFound if missing.",
  [(CTX_ID, CTX_EN), ("id produk", "the product id")], [("produknya", "the product"), ("model.ErrNotFound atau error database", "model.ErrNotFound or a database error")])
S("repository.ProductRepository.List", "Mengambil satu halaman produk dan jumlah totalnya.", "Gets one page of products and the total count.",
  [(CTX_ID, CTX_EN), ("jumlah baris yang dilewati", "rows to skip"), ("jumlah baris maksimal", "the maximum rows")], [("produk di halaman ini", "the products on this page"), ("total semua produk", "the total number of products"), ("error database", "a database error")])
S("repository.ProductRepository.Update", "Menyimpan perubahan produk.", "Saves changes to a product.", [(CTX_ID, CTX_EN), ("produk yang sudah diubah", "the changed product")], [ERR_NIL])
S("repository.UserRepository", "Interface akses data user.", "The user data-access interface.")
S("repository.UserRepository.Create", "Menyimpan user baru; model.ErrEmailTaken kalau email sudah ada.", "Saves a new user; model.ErrEmailTaken if the email exists.",
  [(CTX_ID, CTX_EN), ("user baru", "the new user")], [ERR_NIL])
S("repository.UserRepository.FindByEmail", "Mencari user dari email; model.ErrNotFound kalau tidak ada.", "Finds a user by email; model.ErrNotFound if missing.",
  [(CTX_ID, CTX_EN), ("email (huruf kecil)", "the email (lower-case)")], [("user-nya", "the user"), ("model.ErrNotFound atau error database", "model.ErrNotFound or a database error")])
S("server.NewHTTPServer", "Membuat *http.Server dengan alamat, router Gin, dan timeout dari config.", "Builds the *http.Server with the address, Gin router and timeouts from config.",
  [("config server", "the server config"), ("router Gin", "the Gin router")], [("server HTTP", "the HTTP server")])
S("server.NewRouter", "Menyusun router Gin: middleware global, rate limit, dan semua route.", "Builds the Gin router: global middleware, rate limits and every route.",
  [("config server", "the server config"), ("config rate limit", "the rate-limit config"), ("limiter Redis", "the Redis limiter"), ("pemeriksa token JWT", "the JWT checker"),
   ("handler auth", "the auth handlers"), ("handler produk", "the product handlers"), ("handler health", "the health handler")], [("router siap pakai", "the ready router")])
S("service.AuthService", "Logika register, login (membuat JWT), dan verifikasi token.", "Logic for register, login (issuing JWTs) and token verification.")
S("service.AuthService.Login", "Mengecek email dan password, lalu membuat access token JWT. Email salah dan password salah sengaja memberi error yang sama.",
  "Checks email and password, then issues a JWT. A wrong email and a wrong password deliberately give the same error.",
  [(CTX_ID, CTX_EN), ("email", "the email"), ("password asli", "the plain password")], [("access token", "the access token"), ("model.ErrInvalidCredentials atau error lain", "model.ErrInvalidCredentials or another error")])
S("service.AuthService.Register", "Membuat user baru dengan password yang di-hash bcrypt.", "Creates a new user with a bcrypt-hashed password.",
  [(CTX_ID, CTX_EN), ("email", "the email"), ("password asli", "the plain password")], [("user baru", "the new user"), ("model.ErrEmailTaken atau error lain", "model.ErrEmailTaken or another error")])
S("service.NewAuthService", "Constructor AuthService (dipanggil Wire).", "AuthService constructor (called by Wire).", [("repository user", "the user repository"), ("config JWT", "the JWT config")], [("service baru", "the new service")])
S("service.NewProductService", "Constructor ProductService (dipanggil Wire).", "ProductService constructor (called by Wire).",
  [("repository produk", "the product repository"), ("client Redis untuk cache", "the Redis client for caching"), ("config cache (TTL)", "the cache config (TTL)")], [("service baru", "the new service")])
S("service.ProductInput", "Data produk dari client (name, price, stock) beserta aturan validasinya.", "Product data from the client (name, price, stock) with its validation rules.")
S("service.ProductService", "Logika produk dengan cache-aside Redis: baca cache dulu, kalau tidak ada ambil dari database lalu simpan ke cache.",
  "Product logic with a Redis cache-aside: read the cache first; on a miss load from the database and cache it.")
S("service.ProductService.Create", "Membuat produk lalu membatalkan cache daftar.", "Creates a product, then invalidates the list cache.",
  [(CTX_ID, CTX_EN), ("data produk", "the product data")], [("produk baru", "the new product"), ("error kalau gagal", "an error on failure")])
S("service.ProductService.Delete", "Menghapus produk lalu membatalkan cache-nya.", "Deletes a product, then invalidates its cache.", [(CTX_ID, CTX_EN), ("id produk", "the product id")], [ERR_NIL])
S("service.ProductService.Get", "Mengambil satu produk, dari cache kalau ada.", "Gets one product, from the cache when possible.",
  [(CTX_ID, CTX_EN), ("id produk", "the product id")], [("produknya", "the product"), ("true kalau dari cache (X-Cache: HIT)", "true if it came from the cache (X-Cache: HIT)"), ("model.ErrNotFound atau error lain", "model.ErrNotFound or another error")])
S("service.ProductService.List", "Mengambil satu halaman produk, dari cache kalau ada.", "Gets one page of products, from the cache when possible.",
  [(CTX_ID, CTX_EN), ("nomor halaman, mulai 1", "the page number, from 1"), ("jumlah per halaman", "items per page")],
  [("halaman produk beserta total", "the page with its total"), ("true kalau dari cache", "true if it came from the cache"), ("error kalau gagal", "an error on failure")])
S("service.ProductService.Update", "Mengubah produk lalu membatalkan cache-nya.", "Updates a product, then invalidates its cache.",
  [(CTX_ID, CTX_EN), ("id produk", "the product id"), ("data baru", "the new data")], [("produk setelah diubah", "the updated product"), ("model.ErrNotFound atau error lain", "model.ErrNotFound or another error")])

# ---------------- Go builtins (signatures from $GOROOT/src/builtin/builtin.go) ----------------
BUILTIN_SIG = {
    "append": ("func append(slice []Type, elems ...Type) []Type", [("slice", "[]Type"), ("elems", "...Type")], [("", "[]Type")]),
    "len": ("func len(v Type) int", [("v", "Type")], [("", "int")]),
    "make": ("func make(t Type, size ...IntegerType) Type", [("t", "Type"), ("size", "...IntegerType")], [("", "Type")]),
    "new": ("func new(Type) *Type", [("", "Type")], [("", "*Type")]),
    "any": ("type any = interface{}",), "bool": ("type bool bool",), "byte": ("type byte = uint8",),
    "error": ("type error interface {\n\tError() string\n}",), "int": ("type int int",), "int64": ("type int64 int64",),
    "uint": ("type uint uint",), "uint64": ("type uint64 uint64",), "string": ("type string string",),
    "true": ("const true = 0 == 0 // untyped bool",), "false": ("const false = 0 != 0 // untyped bool",), "nil": ("var nil Type",),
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
S("builtin.uint", "Tipe bawaan Go: bilangan bulat tanpa tanda (tidak bisa negatif). Dipakai untuk ID.", "Go builtin type: an unsigned integer (never negative). Used for IDs.")
S("builtin.uint64", "Tipe bawaan Go: bilangan bulat 64 bit tanpa tanda.", "Go builtin type: an unsigned 64-bit integer.")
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
S("redis_rate.Limit.Rate", "Jumlah request yang diizinkan per periode.", "How many requests are allowed per period.")
S("redis_rate.Result.Allowed", "Berapa request yang diizinkan; 0 berarti ditolak.", "How many requests were allowed; 0 means denied.")
S("redis_rate.Result.Remaining", "Sisa jatah request di periode ini.", "Requests left in this period.")
S("redis_rate.Result.RetryAfter", "Berapa lama harus menunggu sebelum boleh mencoba lagi; dipakai untuk header Retry-After.",
  "How long to wait before trying again; used for the Retry-After header.")
S("jwt.RegisteredClaims.ExpiresAt", "Klaim exp: kapan token kedaluwarsa.", "The exp claim: when the token expires.")
S("jwt.RegisteredClaims.IssuedAt", "Klaim iat: kapan token dibuat.", "The iat claim: when the token was issued.")
S("jwt.RegisteredClaims.Issuer", "Klaim iss: siapa yang membuat token; dicek dengan WithIssuer.", "The iss claim: who issued the token; checked with WithIssuer.")
S("jwt.RegisteredClaims.Subject", "Klaim sub: untuk siapa token ini, biasanya ID user.", "The sub claim: who the token is about, usually the user ID.")
S("redis.Options.Addr", "Alamat Redis host:port, misalnya localhost:6379.", "The Redis address host:port, e.g. localhost:6379.")
S("redis.Options.DB", "Nomor database Redis (0–15).", "The Redis database number (0–15).")
S("redis.Options.Password", "Password Redis; kosong kalau tidak ada.", "The Redis password; empty if none.")
S("gorm.Config.Logger", "Logger untuk query GORM.", "The logger for GORM queries.")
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

# ---------------- this project: the rest ----------------
S("main.main", "Titik awal program: menjalankan run dan keluar dengan kode 1 kalau gagal.", "The program's entry point: calls run and exits with code 1 on failure.")
S("main.run", "Memuat config, merakit aplikasi lewat Wire, menjalankan server, lalu graceful shutdown saat Ctrl+C / SIGTERM.",
  "Loads config, builds the app with Wire, runs the server, then shuts down gracefully on Ctrl+C / SIGTERM.", results=[ERR_NIL])
S("config.Config.validate", "Mengecek field config yang wajib diisi; semua yang kurang dilaporkan sekaligus.", "Checks the required config fields; reports every missing one at once.",
  results=[("nil kalau lengkap, atau gabungan semua error", "nil if complete, or all errors joined")])
S("di.App", "Hasil rakitan Wire: cukup *http.Server.", "What Wire builds: just the *http.Server.")
S("di.providers", "Set provider Wire: semua constructor yang dibutuhkan untuk merakit App.", "The Wire provider set: every constructor needed to build App.")
S("handler.cacheHeader", "Mengisi header X-Cache: HIT kalau data dari cache, MISS kalau dari database.", "Sets X-Cache: HIT if the data came from the cache, MISS if from the database.",
  [GIN_C, ("true kalau dari cache", "true if it came from the cache")])
S("handler.credentials", "Body JSON register/login: email dan password, dengan aturan validasi.", "The register/login JSON body: email and password, with validation rules.")
S("handler.listQuery", "Query string daftar produk: page dan per_page, dengan nilai default dan batas.", "The product list query string: page and per_page, with defaults and limits.")
S("handler.productBody", "Body JSON produk dari client beserta aturan validasinya.", "The product JSON body from the client with its validation rules.")
S("handler.productBody.input", "Mengubah body request menjadi service.ProductInput.", "Turns the request body into a service.ProductInput.", results=[("input untuk service", "the input for the service")])
S("handler.productURI", "Path parameter :id dengan aturan validasi (angka ≥ 1).", "The :id path parameter with its validation rule (a number ≥ 1).")
S("middleware.TokenVerifier.Verify", "Memeriksa token JWT; nil kalau valid.", "Checks a JWT; nil if valid.", [("token dari header Authorization", "the token from the Authorization header")], [ERR_NIL])
S("repository.productRepository", "Implementasi ProductRepository dengan GORM.", "The GORM implementation of ProductRepository.")
S("repository.userRepository", "Implementasi UserRepository dengan GORM.", "The GORM implementation of UserRepository.")
for m in ["Create", "Delete", "Get", "List", "Update"]:
    base = T["repository.ProductRepository." + m]
    S("repository.productRepository." + m, "Implementasi GORM: " + base["id"][0].lower() + base["id"][1:], "GORM implementation: " + base["en"][0].lower() + base["en"][1:],
      [tuple(x) for x in base["p"]], [tuple(x) for x in base["r"]])
for m in ["Create", "FindByEmail"]:
    base = T["repository.UserRepository." + m]
    S("repository.userRepository." + m, "Implementasi GORM: " + base["id"][0].lower() + base["id"][1:], "GORM implementation: " + base["en"][0].lower() + base["en"][1:],
      [tuple(x) for x in base["p"]], [tuple(x) for x in base["r"]])
S("service.AuthService.Verify", "Memeriksa tanda tangan, algoritma, issuer, dan masa berlaku token. Memenuhi interface middleware.TokenVerifier.",
  "Checks the token's signature, algorithm, issuer and expiry. Satisfies middleware.TokenVerifier.",
  [("token dari header Authorization", "the token from the Authorization header")], [("nil kalau valid, model.ErrUnauthorized kalau tidak", "nil if valid, model.ErrUnauthorized if not")])
S("service.ProductPage", "Satu halaman daftar produk: items, page, per_page, total.", "One page of products: items, page, per_page, total.")
S("service.ProductService.fromCache", "Membaca dari Redis ke dst. Error Redis dianggap MISS, jadi API tetap jalan walau cache mati.",
  "Reads from Redis into dst. A Redis error counts as a MISS, so the API keeps working if the cache is down.",
  [(CTX_ID, CTX_EN), ("key Redis", "the Redis key"), ("pointer tujuan", "the destination pointer")], [("true kalau ada di cache dan berhasil dibaca", "true if cached and decoded")])
S("service.ProductService.invalidate", "Dipanggil setelah database berubah: hapus cache produk itu dan naikkan versi cache daftar.",
  "Called after the database changes: drops that product's cache and bumps the list cache version.", [(CTX_ID, CTX_EN), ("id produk", "the product id")])
S("service.ProductService.listKey", "Menyusun key cache daftar yang memuat nomor versi, halaman, dan ukuran halaman.",
  "Builds the list cache key with the version number, page and page size.", [(CTX_ID, CTX_EN), ("nomor halaman", "the page number"), ("jumlah per halaman", "items per page")], [("key Redis", "the Redis key")])
S("service.ProductService.toCache", "Menyimpan nilai ke Redis sebagai JSON dengan TTL. Kegagalan diabaikan.", "Stores a value in Redis as JSON with the TTL. Failures are ignored.",
  [(CTX_ID, CTX_EN), ("key Redis", "the Redis key"), ("nilai yang disimpan", "the value to store")])
S("service.listVersionKey", "Key Redis yang menyimpan nomor versi cache daftar produk.", "The Redis key holding the product-list cache version.")
S("service.productKey", "Key Redis untuk satu produk: shop:product:<id>.", "The Redis key for one product: shop:product:<id>.", [("id produk", "the product id")], [("key Redis", "the Redis key")])

# ---------------- package names ----------------
PKG = {
    "context": ("batas waktu dan pembatalan antar fungsi", "deadlines and cancellation across functions"),
    "encoding/json": ("mengubah nilai Go ke JSON dan sebaliknya", "turning Go values into JSON and back"),
    "errors": ("membuat dan memeriksa error (New, Is, As, Join)", "creating and inspecting errors (New, Is, As, Join)"),
    "fmt": ("format teks (Sprintf, Errorf)", "formatting text (Sprintf, Errorf)"),
    "io": ("dasar baca/tulis data; di sini untuk io.EOF", "basic reading/writing; here for io.EOF"),
    "log/slog": ("log terstruktur (key-value)", "structured logging (key-value)"),
    "math": ("fungsi matematika", "math functions"),
    "net/http": ("server dan client HTTP, kode status", "HTTP server and client, status codes"),
    "os": ("akses sistem operasi: exit, sinyal, environment", "operating system access: exit, signals, environment"),
    "os/signal": ("menangkap sinyal seperti Ctrl+C", "catching signals such as Ctrl+C"),
    "reflect": ("membaca tipe dan tag struct saat program berjalan", "reading types and struct tags at run time"),
    "strconv": ("mengubah angka ke teks dan sebaliknya", "converting numbers to text and back"),
    "strings": ("mengolah string", "string helpers"),
    "syscall": ("konstanta sistem operasi tingkat rendah, misalnya SIGTERM", "low-level OS constants such as SIGTERM"),
    "time": ("waktu dan durasi", "time and durations"),
    "github.com/gin-gonic/gin": ("framework HTTP Gin: router, Context, middleware", "the Gin HTTP framework: router, Context, middleware"),
    "github.com/gin-gonic/gin/binding": ("binding dan validasi request di Gin", "Gin's request binding and validation"),
    "github.com/go-playground/validator/v10": ("validasi struct lewat tag (dipakai Gin)", "struct validation via tags (used by Gin)"),
    "github.com/go-redis/redis_rate/v10": ("rate limit berbasis Redis", "Redis-backed rate limiting"),
    "github.com/golang-jwt/jwt/v5": ("membuat dan memverifikasi JSON Web Token", "creating and verifying JSON Web Tokens"),
    "github.com/google/wire": ("dependency injection lewat generate kode", "dependency injection by code generation"),
    "github.com/redis/go-redis/v9": ("client Redis resmi untuk Go", "the official Redis client for Go"),
    "github.com/spf13/viper": ("membaca config dari file dan environment variable", "reading config from files and environment variables"),
    "golang.org/x/crypto/bcrypt": ("hash password dengan bcrypt", "password hashing with bcrypt"),
    "gorm.io/driver/postgres": ("driver PostgreSQL untuk GORM", "the PostgreSQL driver for GORM"),
    "gorm.io/gorm": ("ORM GORM: query database lewat struct Go", "the GORM ORM: database queries through Go structs"),
    "gorm.io/gorm/logger": ("logger query GORM", "GORM's query logger"),
    "example.com/shop/cmd/api": ("program utama: main.go", "the main program: main.go"),
    "example.com/shop/internal/config": ("membaca dan memvalidasi config (Viper)", "loading and validating config (Viper)"),
    "example.com/shop/internal/di": ("perakitan dependency dengan Wire", "dependency wiring with Wire"),
    "example.com/shop/internal/handler": ("handler HTTP: baca request, panggil service, tulis response", "HTTP handlers: read the request, call a service, write the response"),
    "example.com/shop/internal/middleware": ("middleware: error handler, JWT auth, rate limit", "middleware: error handler, JWT auth, rate limit"),
    "example.com/shop/internal/model": ("model tabel dan error domain", "table models and domain errors"),
    "example.com/shop/internal/platform": ("koneksi ke PostgreSQL dan Redis", "connections to PostgreSQL and Redis"),
    "example.com/shop/internal/repository": ("akses database lewat GORM", "database access through GORM"),
    "example.com/shop/internal/server": ("router Gin dan http.Server", "the Gin router and http.Server"),
    "example.com/shop/internal/service": ("logika bisnis: auth dan produk dengan cache", "business logic: auth and cached products"),
}
for path, (id_, en) in PKG.items():
    own = path.startswith("example.com/shop/")
    S("pkg:" + path, ("Package project ini: " if own else ("Package standar Go: " if "." not in path.split("/")[0] else "Library: ")) + id_ + ".",
      ("This project's package: " if own else ("Go standard library: " if "." not in path.split("/")[0] else "Library: ")) + en + ".")
