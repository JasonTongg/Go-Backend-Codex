# Explanations for the hover popups of "API Booking Tiket: Project Jadi" (examples/booking-project, module booking).
T = {}


def S(key, id_, en, params=(), results=()):
    T[key] = {"id": id_, "en": en, "p": list(params), "r": list(results)}


# ---------------- struct tags ----------------
# gen.py uses TAG_KEY and tag_opt before tags.py, because this project differs from the Toko one: its tables
# come from goose migrations (no AutoMigrate) and a validation error is answered with the failed rule per
# field ({"seats": "min=1"}). Checked in the library sources: validator v10.30.1 baked_in.go (unique on a
# slice = no two equal elements; min/max on a slice = its length; oneof = one of the space separated
# values; required on a struct such as time.Time = not the zero value), gorm v1.31.2 schema/field.go and
# callbacks/create.go (default:X is parsed and written into the INSERT when the field is zero; "-" = no read,
# no write; primaryKey on a string is not auto-increment).
TAG_KEY = {
    'json': ('Tag json dibaca encoding/json: nama key di JSON untuk field ini. Gin memakainya saat c.JSON menulis response '
             'dan saat ShouldBindJSON membaca body; project ini juga memakainya saat menyimpan event ke cache Redis '
             '(json.Marshal / json.Unmarshal). Contoh: Quota int `json:"quota"` menjadi {"quota": 100}.',
             'Read by encoding/json: the key name in JSON for this field. Gin uses it when c.JSON writes a response and '
             'when ShouldBindJSON reads a body; this project also uses it when it stores events in the Redis cache '
             '(json.Marshal / json.Unmarshal). Example: Quota int `json:"quota"` becomes {"quota": 100}.'),
    'binding': ('Tag binding berisi aturan validasi go-playground/validator v10 (Gin memakai nama tag binding, bukan validate). '
                'Aturan dicek setelah ShouldBindJSON mengisi struct. Kalau ada yang gagal, hasilnya validator.ValidationErrors, '
                'yang dijawab ErrorHandler dengan 400 validation_failed dan aturan yang gagal per field, misalnya '
                '{"seats": "min=1"}. Aturan dipisah koma.',
                'Validation rules for go-playground/validator v10 (Gin uses the tag name binding, not validate). They run after '
                'ShouldBindJSON fills the struct. If one fails the result is validator.ValidationErrors, which ErrorHandler '
                'answers with 400 validation_failed and the failed rule per field, e.g. {"seats": "min=1"}. Rules are '
                'separated by commas.'),
    'gorm': ('Tag gorm dibaca GORM saat menyusun schema model: primary key, nilai default saat Create, dan field yang '
             'dilewati. Tabelnya sendiri dibuat oleh migration goose (internal/migrations), bukan AutoMigrate. Opsi dipisah titik koma.',
             'Read by GORM when it builds the model schema: the primary key, defaults on Create, and fields to skip. The tables '
             'themselves are created by goose migrations (internal/migrations), not AutoMigrate. Options are separated by semicolons.'),
}
TABLE = {'Event': 'events', 'User': 'users', 'IdempotencyKey': 'idempotency_keys', 'Booking': 'bookings'}


def tag_opt(key, opt, param, t, name):
    F, under = t['field'], t['under']
    if key == 'binding':
        if opt == 'required' and t['type'] == 'time.Time':
            return (f'required: {F} wajib diisi. Untuk time.Time artinya bukan waktu nol (0001-01-01), jadi key yang tidak dikirim ditolak.',
                    f'required: {F} must be set. For a time.Time this means not the zero time (0001-01-01), so a missing key is rejected.')
        if opt in ('min', 'max') and under.startswith('[]'):
            word = ('minimal', 'at least') if opt == 'min' else ('maksimal', 'at most')
            return (f'{opt}={param}: {F} berisi {word[0]} {param} elemen. Untuk slice, validator menghitung panjangnya.',
                    f'{opt}={param}: {F} holds {word[1]} {param} elements. For a slice the validator checks its length.')
        if opt == 'unique' and under.startswith('[]'):
            return (f'unique: tidak boleh ada dua nomor yang sama di {F}, jadi [3, 3] ditolak sebelum menyentuh database.',
                    f'unique: no two equal numbers in {F}, so [3, 3] is rejected before it reaches the database.')
        if opt == 'dive' and under.startswith('[]'):
            return (f'dive: aturan sesudah dive berlaku untuk setiap elemen {F}, bukan untuk slice-nya. Di sini: setiap nomor kursi harus gt=0.',
                    f'dive: the rules after dive apply to every element of {F}, not to the slice itself. Here: every seat number must be gt=0.')
        if opt == 'gt' and under.startswith('[]'):
            return (f'gt={param} (sesudah dive): setiap nomor di {F} harus > {param}. Batas atasnya (quota event) dicek service, karena validator tidak tahu quota.',
                    f'gt={param} (after dive): every number in {F} must be > {param}. The upper limit (the event quota) is checked by the service, because the validator does not know the quota.')
        if opt == 'oneof':
            vals = param.split(' ')
            return (f'oneof={param}: {F} harus salah satu dari ' + ' atau '.join(vals) + '; nilai lain ditolak 400.',
                    f'oneof={param}: {F} must be one of ' + ' or '.join(vals) + '; any other value is rejected with 400.')
    if key == 'gorm':
        table = TABLE[t['owner']]
        if opt == 'default':
            return (f'default:{param}: saat Create, kalau {F} masih bernilai nol, GORM menulis {param} ke INSERT dan juga ke struct. '
                    f'Kolomnya di tabel {table} juga punya DEFAULT {param} dari migration.',
                    f'default:{param}: on Create, if {F} is still the zero value, GORM writes {param} into the INSERT and into the struct. '
                    f'Its column in table {table} also has DEFAULT {param} from the migration.')
        if opt == '-':
            return (f'"-": GORM melewati field {F}: tidak dibaca dan tidak ditulis ke tabel {table}. Nomor kursi disimpan di tabel seats, '
                    'dan repository mengisinya sendiri.',
                    f'"-": GORM skips field {F}: it is not read from or written to table {table}. Seat numbers live in table seats, '
                    'and the repository fills them itself.')
        if opt == 'primaryKey':
            return (f'primaryKey: {F} adalah primary key tabel {table}. Perlu ditulis karena struct ini tidak punya field ID. Karena '
                    'tipenya string, tidak ada auto increment; GORM memakainya untuk WHERE saat Model(&k).Update(...).',
                    f'primaryKey: {F} is the primary key of table {table}. It has to be written because this struct has no ID field. '
                    'Since it is a string there is no auto-increment; GORM uses it for the WHERE in Model(&k).Update(...).')
    return None



# ======================= libraries, standard library, builtins =======================
# Words for the library, standard library and builtin symbols of examples/booking-project (module booking).
# Exec'd at the end of scripts/symbols/text_booking.py, so S(...) is available here.
# Library behaviour checked in the module cache: gin v1.12.0 (context.go getTyped, recovery.go, errors.go,
# response_writer.go, binding/json.go), gorm v1.31.2 (finisher_api.go Transaction, logger/slog.go Trace,
# clause/locking.go, clause/on_conflict.go), gorm postgres v1.6.3 (error_translator.go: 23505 -> ErrDuplicatedKey,
# 23514 -> ErrCheckConstraintViolated), goose v3.30.2 (provider.go, lock/postgres.go), redis_rate v10.0.1
# (rate.go: prefix "rate:", GCRA, PerMinute burst = rate), wire v0.7.0 (wire.go), x/crypto bcrypt v0.62.0,
# Go 1.26 (crypto/rand Text, sync.WaitGroup.Go, io.LimitReader, time.NewTicker).

LIB_CTX = ("context dari request: kalau client memutus koneksi atau waktu habis, operasi ikut dibatalkan",
           "the request's context: if the client disconnects or time runs out, the operation is cancelled too")
LIB_ERR_NIL = ("nil kalau berhasil, atau error yang menjelaskan kegagalannya", "nil on success, or an error describing what failed")
LIB_TX = ("*gorm.DB baru yang membawa langkah ini; sambung method lain atau baca .Error",
          "a new *gorm.DB carrying this step; chain more calls or read .Error")
LIB_HANDLERS = ("satu atau lebih handler/middleware, dijalankan berurutan", "one or more handlers/middleware, run in order")
LIB_IROUTES = ("route yang terdaftar; di project ini tidak dipakai", "the registered routes; not used in this project")
LIB_PATH = ("path route, boleh memakai :id", "the route path; may use :id")
LIB_FMT = ("teks format, misalnya \"%d\" untuk angka dan %w untuk membungkus error", "the format text, e.g. \"%d\" for a number and %w to wrap an error")
LIB_FMT_PLAIN = ("teks format, misalnya \"migrate: %s\"", "the format text, e.g. \"migrate: %s\"")
LIB_FMT_ARGS = ("nilai untuk mengisi format", "values for the format")
LIB_KV = ("pasangan key, value tambahan, misalnya \"error\", err", "extra key, value pairs, e.g. \"error\", err")
LIB_MSG = ("pesan log singkat", "a short log message")
LIB_NAME = ("nama flag, ditulis -nama di command line", "the flag name, written -name on the command line")
LIB_DEF = ("nilai kalau flag tidak diisi", "the value when the flag is not given")
LIB_USAGE = ("penjelasan flag untuk -h", "the flag's description for -h")

# ---------------- Go builtins (signatures come from text.py's BUILTIN_SIG) ----------------
S("builtin.any", "Tipe bawaan Go: nama lain interface{}, bisa menampung nilai apa pun. Contoh di project ini: map[string]any untuk body webhook di fakepay, dan args ...any di Config.Validate.",
  "Go builtin type: another name for interface{}, holds any value. Examples here: map[string]any for the webhook body in fakepay, and args ...any in Config.Validate.")
S("builtin.append", "Fungsi bawaan Go: menambah elemen ke ujung slice. Hasilnya harus disimpan lagi, karena slice bisa pindah ke array baru. Di sini mengumpulkan kesalahan config (errs = append(errs, ...)) dan nomor kursi tiap booking.",
  "Go builtin: adds elements to the end of a slice. Keep the result, because the slice may move to a new array. Here it collects config mistakes (errs = append(errs, ...)) and the seat numbers of each booking.",
  [("slice asal", "the original slice"), ("elemen yang ditambahkan", "the elements to add")], [("slice hasil", "the resulting slice")])
S("builtin.bool", "Tipe bawaan Go: true atau false.", "Go builtin type: true or false.")
S("builtin.byte", "Tipe bawaan Go: nama lain uint8. []byte dipakai untuk data mentah: body webhook, password untuk bcrypt, secret JWT, dan tanda tangan HMAC.",
  "Go builtin type: another name for uint8. []byte holds raw data: the webhook body, passwords for bcrypt, the JWT secret and HMAC signatures.")
S("builtin.error", "Tipe bawaan Go untuk error: interface dengan satu method Error() string. nil berarti tidak ada error. Error di project ini akhirnya dijawab oleh middleware ErrorHandler.",
  "Go's builtin error type: an interface with one method, Error() string. nil means no error. Errors in this project are finally answered by the ErrorHandler middleware.")
S("builtin.error.Error", "Method satu-satunya di interface error: teks error. AppError.Error memakainya untuk menyertakan teks penyebab aslinya.",
  "The only method of the error interface: the error text. AppError.Error uses it to include the text of the original cause.",
  results=[("teks error", "the error text")])
S("builtin.false", "Nilai boolean salah.", "The boolean value false.")
S("builtin.int", "Tipe bawaan Go: bilangan bulat (64 bit di mesin 64 bit). Dipakai untuk jumlah, misalnya Quota, Sold, nomor kursi, dan kode status HTTP.",
  "Go builtin type: an integer (64 bits on a 64-bit machine). Used for counts such as Quota, Sold, seat numbers and HTTP status codes.")
S("builtin.int64", "Tipe bawaan Go: bilangan bulat 64 bit. Dipakai untuk semua id (BIGSERIAL di PostgreSQL) dan harga dalam rupiah.",
  "Go builtin type: a 64-bit integer. Used for every id (BIGSERIAL in PostgreSQL) and for prices in rupiah.")
S("builtin.len", "Fungsi bawaan Go: panjang string (dalam byte), slice, map, array, atau channel. Di sini misalnya mengecek panjang secret di config, panjang Idempotency-Key, dan jumlah kursi.",
  "Go builtin: the length of a string (in bytes), slice, map, array or channel. Here it checks e.g. the secret length in config, the Idempotency-Key length and the number of seats.",
  [("nilai yang diukur", "the value to measure")], [("panjangnya", "its length")])
S("builtin.make", "Fungsi bawaan Go: membuat slice, map, atau channel yang siap dipakai. Di sini membuat slice dengan panjang tertentu (kursi, id, key Redis) dan channel error berkapasitas 1 di App.Run.",
  "Go builtin: creates a ready-to-use slice, map or channel. Here it makes slices of a given length (seats, ids, Redis keys) and an error channel with room for 1 in App.Run.",
  [("tipe: slice, map, atau channel", "the type: slice, map or channel"), ("panjang atau kapasitas", "the length or capacity")], [("nilai baru yang siap dipakai", "the new, ready value")])
S("builtin.new", "Fungsi bawaan Go: membuat nilai nol dari sebuah tipe dan mengembalikan pointer-nya. Di wire.go hanya dipakai untuk menyebut tipe: new(repository.EventRepository) artinya \"tipe interface ini\".",
  "Go builtin: creates a zero value of a type and returns a pointer to it. In wire.go it only names a type: new(repository.EventRepository) means \"this interface type\".",
  [("tipenya", "the type")], [("pointer ke nilai nol", "a pointer to the zero value")])
S("builtin.nil", "Nilai kosong untuk pointer, slice, map, channel, fungsi, dan interface. err == nil berarti tidak ada error; UserID dan ExpiresAt bernilai nil untuk booking lama.",
  "The zero value for pointers, slices, maps, channels, funcs and interfaces. err == nil means no error; UserID and ExpiresAt are nil for old bookings.")
S("builtin.string", "Tipe bawaan Go: teks (urutan byte UTF-8, tidak bisa diubah).", "Go builtin type: text (an immutable sequence of UTF-8 bytes).")
S("builtin.true", "Nilai boolean benar.", "The boolean value true.")

# ---------------- bcrypt ----------------
S("bcrypt.CompareHashAndPassword", "Mengecek apakah password cocok dengan hash bcrypt yang tersimpan. Login memanggilnya juga saat email tidak ada (dengan dummyHash), supaya waktu jawabnya sama dan orang tidak bisa menebak email mana yang terdaftar.",
  "Checks whether a password matches a stored bcrypt hash. Login also calls it when the email does not exist (with dummyHash), so the answer takes the same time and nobody can guess which emails are registered.",
  [("hash yang tersimpan (users.password_hash)", "the stored hash (users.password_hash)"), ("password yang dikirim client", "the password the client sent")],
  [("nil kalau cocok; error kalau tidak cocok, dan Login menjawab ErrBadLogin (401)", "nil if it matches; an error otherwise, and Login answers ErrBadLogin (401)")])
S("bcrypt.DefaultCost", "Tingkat kerja bawaan bcrypt (10). Makin tinggi makin sulit ditebak, tapi makin lambat dihitung.",
  "bcrypt's default work factor (10). Higher is harder to crack but slower to compute.")
S("bcrypt.GenerateFromPassword", "Membuat hash bcrypt dari password (dengan salt acak). Register menyimpan hash-nya saja, tidak pernah password aslinya. Password lebih dari 72 byte ditolak, karena itu RegisterInput membatasi max=72.",
  "Hashes a password with bcrypt (with a random salt). Register stores only the hash, never the password itself. Passwords over 72 bytes are rejected, which is why RegisterInput sets max=72.",
  [("password asli", "the plain password"), ("tingkat kerja, di sini bcrypt.DefaultCost", "the work factor, here bcrypt.DefaultCost")],
  [("hash, disimpan sebagai string di PasswordHash", "the hash, stored as a string in PasswordHash"), ("error, misalnya password terlalu panjang", "an error, e.g. the password is too long")])

# ---------------- gin binding / validator ----------------
S("binding.BindingBody.BindBody", "Mengisi struct dari byte JSON yang sudah dibaca, lalu menjalankan validasi tag binding. Webhook memakainya karena body harus dibaca mentah dulu untuk dicek tanda tangannya, jadi ShouldBindJSON tidak bisa dipakai.",
  "Fills a struct from JSON bytes that were already read, then runs the binding tag validation. The webhook uses it because the body must first be read raw to check its signature, so ShouldBindJSON cannot be used.",
  [("byte body yang sudah dibaca", "the body bytes already read"), ("pointer ke struct tujuan, di sini &ev", "pointer to the target struct, here &ev")],
  [("nil kalau berhasil; error JSON atau validator.ValidationErrors kalau gagal (dijawab 400)", "nil on success; a JSON error or validator.ValidationErrors on failure (answered with 400)")])
S("binding.JSON", "Binding JSON milik Gin: membaca JSON lalu memvalidasi tag binding. Di sini dipakai lewat BindBody untuk body webhook.",
  "Gin's JSON binding: reads JSON and then validates the binding tags. Here it is used through BindBody for the webhook body.")
S("binding.StructValidator.Engine", "Mengembalikan mesin validator asli supaya bisa diatur. JSONFieldNames memakainya untuk mendaftarkan nama field dari tag json.",
  "Returns the underlying validator so it can be configured. JSONFieldNames uses it to register field names from the json tag.",
  results=[("mesin validator; di-cast ke *validator.Validate", "the validator engine; cast to *validator.Validate")])
S("binding.Validator", "Validator yang dipakai Gin saat binding. Engine()-nya adalah *validator.Validate dari go-playground.",
  "The validator Gin uses during binding. Its Engine() is go-playground's *validator.Validate.")
S("validator.FieldError.Field", "Nama field yang gagal. Karena JSONFieldNames, namanya diambil dari tag json (starts_at, bukan StartsAt).",
  "The name of the failing field. Because of JSONFieldNames it comes from the json tag (starts_at, not StartsAt).",
  results=[("nama field", "the field name")])
S("validator.FieldError.Param", "Nilai aturan yang gagal, misalnya 1 untuk min=1. Kosong untuk aturan tanpa nilai seperti required.",
  "The failed rule's value, e.g. 1 for min=1. Empty for rules without a value such as required.",
  results=[("nilai aturan, atau string kosong", "the rule's value, or an empty string")])
S("validator.FieldError.Tag", "Nama aturan yang gagal, misalnya required, min, atau unique. fieldErrors menggabungkannya dengan Param menjadi \"min=1\".",
  "The name of the failed rule, e.g. required, min or unique. fieldErrors joins it with Param into \"min=1\".",
  results=[("nama aturan", "the rule name")])
S("validator.Validate", "Mesin validasi go-playground yang dipakai Gin untuk tag binding.", "The go-playground validation engine Gin uses for binding tags.")
S("validator.Validate.RegisterTagNameFunc", "Mengatur nama field di error validasi. Di sini memakai nama dari tag json, jadi client melihat nama yang sama dengan yang ia kirim.",
  "Sets how field names appear in validation errors. Here they come from the json tag, so the client sees the same names it sent.",
  [("fungsi yang menerima field struct dan mengembalikan namanya", "a func that gets a struct field and returns its name")])
S("validator.ValidationErrors", "Daftar error validasi, satu per field yang gagal. ErrorHandler mengenalinya dengan errors.As lalu menjawab 400 validation_failed dengan aturan yang gagal per field, misalnya {\"seats\": \"min=1\"}.",
  "The list of validation errors, one per failing field. ErrorHandler recognises it with errors.As and answers 400 validation_failed with the failed rule per field, e.g. {\"seats\": \"min=1\"}.")

# ---------------- gorm clause ----------------
S("clause.Locking", "Klausa FOR ... di SELECT: mengunci baris yang dibaca sampai transaksi selesai. Dipakai Cancel dan Confirm (FOR UPDATE: dua request untuk baris yang sama diproses satu per satu) dan ExpireDue (FOR UPDATE SKIP LOCKED).",
  "The FOR ... clause of a SELECT: locks the rows it reads until the transaction ends. Used by Cancel and Confirm (FOR UPDATE: two requests for the same row run one after the other) and by ExpireDue (FOR UPDATE SKIP LOCKED).")
S("clause.Locking.Options", "Tambahan setelah kekuatan kunci. \"SKIP LOCKED\": baris yang sedang dikunci transaksi lain dilewati, jadi dua worker expirer tidak memproses booking yang sama dan tidak saling menunggu.",
  "Extra words after the lock strength. \"SKIP LOCKED\": rows locked by another transaction are skipped, so two expirer workers never process the same booking and never wait for each other.")
S("clause.Locking.Strength", "Kekuatan kunci. \"UPDATE\" menghasilkan FOR UPDATE: transaksi lain yang mau mengubah atau mengunci baris ini harus menunggu.",
  "The lock strength. \"UPDATE\" gives FOR UPDATE: other transactions that want to change or lock this row must wait.")
S("clause.OnConflict", "Klausa ON CONFLICT di INSERT: apa yang terjadi kalau baris dengan key yang sama sudah ada. CreateWithKey memakainya untuk Idempotency-Key.",
  "The ON CONFLICT clause of an INSERT: what happens when a row with the same key already exists. CreateWithKey uses it for the Idempotency-Key.")
S("clause.OnConflict.DoNothing", "true: ON CONFLICT DO NOTHING. Key yang sudah ada tidak menimbulkan error; RowsAffected = 0, dan CreateWithKey tahu ini request ulangan lalu mengembalikan pembayaran yang lama.",
  "true: ON CONFLICT DO NOTHING. An existing key causes no error; RowsAffected = 0, so CreateWithKey knows it is a repeated request and returns the old payment.")
S("clause.Returning", "Klausa RETURNING di PostgreSQL. Kosong berarti semua kolom: EventGorm.Update langsung mendapat baris yang baru (termasuk version + 1 dan sold) tanpa query kedua.",
  "PostgreSQL's RETURNING clause. Empty means every column: EventGorm.Update gets the new row right away (version + 1 and sold included) without a second query.")

# ---------------- context ----------------
S("context.Background", "Context kosong paling dasar: tidak punya batas waktu dan tidak pernah dibatalkan. Di sini titik awal di main (untuk sinyal), saat migration dan ping Redis di startup, di tes, dan untuk batas waktu shutdown (ctx lama sudah batal saat itu).",
  "The most basic empty context: no deadline and never cancelled. Here it is the starting point in main (for signals), for migrations and the Redis ping at startup, in tests, and for the shutdown time limit (the old ctx is already cancelled by then).",
  results=[("context kosong", "an empty context")])
S("context.Context", "Interface pembawa batas waktu, sinyal batal, dan nilai antar fungsi. Di project ini setiap method repository dan service menerimanya sebagai parameter pertama, dan logger per request ikut dititipkan di dalamnya (package logging).",
  "Interface that carries a deadline, a cancel signal and values between functions. In this project every repository and service method takes it as its first parameter, and the per-request logger rides along in it (package logging).")
S("context.Context.Done", "Channel yang tertutup saat context dibatalkan atau waktunya habis. App.Run dan Expirer.Run menunggunya di select untuk tahu kapan harus berhenti (Ctrl+C / SIGTERM).",
  "A channel that is closed when the context is cancelled or its deadline passes. App.Run and Expirer.Run wait on it in a select to know when to stop (Ctrl+C / SIGTERM).",
  results=[("channel yang tertutup saat context selesai", "a channel closed when the context is done")])
S("context.Context.Value", "Mengambil nilai yang dititipkan dengan context.WithValue, atau nil kalau tidak ada. logging.From memakainya untuk mengambil logger request.",
  "Gets a value stored with context.WithValue, or nil if there is none. logging.From uses it to get the request's logger.",
  [("key yang dipakai saat menyimpan, di sini ctxKey{}", "the key used when storing, here ctxKey{}")], [("nilainya, atau nil", "the value, or nil")])
S("context.WithTimeout", "Membuat context turunan yang otomatis dibatalkan setelah waktu tertentu. Di sini dipakai /readyz (cek database dan Redis paling lama 1 detik) dan graceful shutdown (10 detik).",
  "Creates a child context that is cancelled automatically after the given time. Here /readyz uses it (database and Redis checks take at most 1 second), and so does graceful shutdown (10 seconds).",
  [("context induk", "the parent context"), ("lama waktu sebelum dibatalkan, misalnya time.Second", "how long until it is cancelled, e.g. time.Second")],
  [("context baru dengan batas waktu", "the new context with a deadline"), ("fungsi cancel; panggil dengan defer cancel() supaya resource dilepas", "the cancel func; call it with defer cancel() to release resources")])
S("context.WithCancel", "Membuat context turunan beserta fungsi untuk membatalkannya sendiri. App.Run memakainya supaya worker juga berhenti saat server gagal jalan (misalnya port terpakai), bukan hanya saat Ctrl+C.",
  "Creates a child context together with a func to cancel it yourself. App.Run uses it so the worker also stops when the server fails to run (e.g. the port is in use), not only on Ctrl+C.",
  [("context induk; kalau induknya batal, context ini ikut batal", "the parent context; when it is cancelled, this one is too")],
  [("context baru", "the new context"), ("fungsi cancel (di sini bernama stop); panggil juga dengan defer supaya resource dilepas", "the cancel func (named stop here); also call it with defer to release resources")])
S("context.WithValue", "Membuat context baru yang membawa satu pasangan key dan nilai. logging.With memakainya untuk menitipkan logger yang sudah membawa request_id.",
  "Creates a new context carrying one key and value pair. logging.With uses it to store the logger that already carries the request_id.",
  [("context induk", "the parent context"), ("key; tipe struct tidak diekspor (ctxKey{}) supaya tidak bentrok dengan package lain", "the key; an unexported struct type (ctxKey{}) so it cannot clash with other packages"), ("nilai yang dititipkan, di sini *slog.Logger", "the value to store, here a *slog.Logger")],
  [("context baru", "the new context")])

# ---------------- embed ----------------
S("embed.FS", "Kumpulan file yang dimasukkan ke dalam program saat build lewat komentar //go:embed. Di sini semua file .sql migration, jadi program tidak butuh folder migrations saat dijalankan.",
  "A set of files built into the program through a //go:embed comment. Here it holds every .sql migration file, so the program does not need the migrations folder at run time.")

# ---------------- errors ----------------
S("errors.As", "Mengecek apakah err (atau error yang dibungkusnya) bertipe tertentu, lalu mengisinya ke target. ErrorHandler memakainya untuk mengenali *apperror.AppError dan validator.ValidationErrors.",
  "Checks whether err (or an error it wraps) has a given type and, if so, stores it in target. ErrorHandler uses it to recognise *apperror.AppError and validator.ValidationErrors.",
  [("error yang diperiksa", "the error to inspect"), ("pointer ke variabel bertipe error yang dicari, misalnya &appErr", "pointer to a variable of the wanted error type, e.g. &appErr")],
  [("true kalau cocok dan target sudah terisi", "true if it matched and target was set")])
S("errors.Is", "Mengecek apakah err sama dengan error tertentu, termasuk kalau sudah dibungkus dengan %w. Repository memakainya untuk gorm.ErrRecordNotFound dan gorm.ErrDuplicatedKey; ErrorHandler untuk mencocokkan error model dengan daftar known.",
  "Checks whether err is a given error, even when wrapped with %w. The repositories use it for gorm.ErrRecordNotFound and gorm.ErrDuplicatedKey; ErrorHandler uses it to match model errors against the known list.",
  [("error yang diperiksa", "the error to inspect"), ("error pembanding, misalnya model.ErrSeatTaken", "the error to compare with, e.g. model.ErrSeatTaken")],
  [("true kalau sama", "true if it matches")])
S("errors.Join", "Menggabungkan beberapa error menjadi satu; teksnya berisi semua pesan, satu per baris. Hasilnya nil kalau tidak ada error. Config.Validate memakainya supaya semua kesalahan config terlihat sekaligus.",
  "Joins several errors into one; its text holds all their messages, one per line. The result is nil if there are none. Config.Validate uses it so every config mistake shows at once.",
  [("error-error yang digabung", "the errors to join")], [("satu error gabungan, atau nil", "one joined error, or nil")])
S("errors.New", "Membuat error baru dengan pesan tetap. Package model memakainya untuk error sentinel seperti ErrSoldOut dan ErrSeatTaken, yang kemudian dicocokkan ErrorHandler dengan errors.Is.",
  "Creates a new error with a fixed message. The model package uses it for sentinel errors such as ErrSoldOut and ErrSeatTaken, which ErrorHandler then matches with errors.Is.",
  [("pesan error", "the error message")], [("error baru", "the new error")])

# ---------------- flag (cmd/fakepay) ----------------
S("flag.Duration", "Mendaftarkan flag berisi lama waktu, misalnya -age 10m. fakepay memakainya untuk membuat webhook yang seolah-olah dikirim di masa lalu, untuk mencoba penolakan timestamp lama.",
  "Registers a flag holding a duration, e.g. -age 10m. fakepay uses it to make a webhook that looks as if it was sent in the past, to try the rejection of old timestamps.",
  [LIB_NAME, LIB_DEF, LIB_USAGE], [("pointer ke nilainya; baca dengan *age setelah flag.Parse", "a pointer to its value; read it with *age after flag.Parse")])
S("flag.Int64", "Mendaftarkan flag berisi angka int64. Di fakepay: -payment, id pembayaran yang dikirim di webhook.",
  "Registers a flag holding an int64. In fakepay: -payment, the payment id sent in the webhook.",
  [LIB_NAME, LIB_DEF, LIB_USAGE], [("pointer ke nilainya; baca dengan *id setelah flag.Parse", "a pointer to its value; read it with *id after flag.Parse")])
S("flag.Parse", "Membaca argumen command line (misalnya -payment 1 -status succeeded) ke flag yang sudah didaftarkan. Harus dipanggil sebelum nilai flag dibaca.",
  "Reads the command-line arguments (e.g. -payment 1 -status succeeded) into the registered flags. Must be called before any flag value is read.")
S("flag.String", "Mendaftarkan flag berisi teks. Di fakepay: -url (alamat webhook API) dan -status (succeeded atau failed).",
  "Registers a flag holding text. In fakepay: -url (the API's webhook address) and -status (succeeded or failed).",
  [LIB_NAME, LIB_DEF, LIB_USAGE], [("pointer ke nilainya; baca dengan *url setelah flag.Parse", "a pointer to its value; read it with *url after flag.Parse")])

# ---------------- fmt ----------------
S("fmt.Errorf", "Membuat error dengan format; %w membungkus error lain supaya errors.Is/As tetap bisa mengenalinya. Contoh: Verify membungkus model.ErrBadSignature, NewDB membungkus error database dengan \"open database: %w\".",
  "Builds a formatted error; %w wraps another error so errors.Is/As can still find it. Examples: Verify wraps model.ErrBadSignature, NewDB wraps the database error with \"open database: %w\".",
  [LIB_FMT, LIB_FMT_ARGS], [("error baru", "the new error")])
S("fmt.Printf", "Mencetak teks berformat ke terminal. fakepay memakainya untuk menampilkan body yang dikirim dan jawaban API.",
  "Prints formatted text to the terminal. fakepay uses it to show the body it sent and the API's answer.",
  [LIB_FMT_PLAIN, LIB_FMT_ARGS], [("jumlah byte yang ditulis", "the number of bytes written"), ("error kalau gagal menulis", "an error if writing failed")])
S("fmt.Sprintf", "Menyusun string dari format. Di sini membuat key Redis: \"booking:event:v1:7\" untuk cache event dan \"booking:book:user:7\" untuk rate limit.",
  "Builds a string from a format. Here it builds Redis keys: \"booking:event:v1:7\" for the event cache and \"booking:book:user:7\" for the rate limit.",
  [("teks format, misalnya \"booking:event:v1:%d\"", "the format text, e.g. \"booking:event:v1:%d\""), LIB_FMT_ARGS], [("string hasil", "the resulting string")])

# ---------------- gin ----------------
S("gin.Context", "Objek utama Gin untuk satu request: membaca input (param, header, body) dan menulis response. Setiap handler dan middleware menerimanya sebagai c.",
  "Gin's main object for one request: read input (params, headers, body) and write the response. Every handler and middleware receives it as c.")
S("gin.Context.Abort", "Menghentikan rantai handler: handler berikutnya tidak dijalankan. Tidak menulis response dan tidak keluar dari fungsi saat ini, jadi setelahnya tetap perlu return. Dipakai RequireLogin, RequireAdmin, rate limit, dan Recovery.",
  "Stops the handler chain: later handlers do not run. It writes no response and does not leave the current func, so a return is still needed after it. Used by RequireLogin, RequireAdmin, the rate limit and Recovery.")
S("gin.Context.Error", "Mencatat error ke c.Errors tanpa menulis response. Handler cukup memanggil c.Error(err) lalu return; ErrorHandler membaca error terakhir dan menentukan status serta pesannya di satu tempat.",
  "Records an error in c.Errors without writing a response. A handler just calls c.Error(err) and returns; ErrorHandler reads the last one and picks the status and message in one place.",
  [("error yang dicatat; tidak boleh nil (Gin panic)", "the error to record; must not be nil (Gin panics)")],
  [("error versi Gin; badInput menandainya dengan .SetType(gin.ErrorTypeBind)", "Gin's wrapped error; badInput marks it with .SetType(gin.ErrorTypeBind)")])
S("gin.Context.Errors", "Daftar error yang dicatat lewat c.Error selama request. ErrorHandler mengecek panjangnya, lalu memakai yang terakhir.",
  "The errors recorded with c.Error during the request. ErrorHandler checks its length, then uses the last one.")
S("gin.Context.GetHeader", "Membaca satu header request (nama header tidak peka huruf besar/kecil). Di sini: Authorization, Idempotency-Key, X-Webhook-Timestamp, X-Webhook-Signature, dan X-Request-ID.",
  "Reads one request header (header names are case-insensitive). Here: Authorization, Idempotency-Key, X-Webhook-Timestamp, X-Webhook-Signature and X-Request-ID.",
  [("nama header", "the header name")], [("isi header, atau string kosong kalau tidak ada", "the header value, or an empty string if missing")])
S("gin.Context.GetInt64", "Membaca nilai int64 yang disimpan dengan c.Set. Hasilnya 0 kalau key tidak ada atau tipenya bukan int64. UserID memakainya untuk \"userID\" yang diisi RequireLogin.",
  "Reads an int64 stored with c.Set. It returns 0 if the key is missing or the value is not an int64. UserID uses it for \"userID\", set by RequireLogin.",
  [("key, di sini \"userID\"", "the key, here \"userID\"")], [("nilainya, atau 0", "the value, or 0")])
S("gin.Context.GetString", "Membaca string yang disimpan dengan c.Set; kosong kalau tidak ada. Di sini untuk \"role\" (RequireAdmin) dan \"requestID\" (Logger).",
  "Reads a string stored with c.Set; empty if missing. Here for \"role\" (RequireAdmin) and \"requestID\" (Logger).",
  [("key yang dibaca", "the key to read")], [("nilainya, atau string kosong", "the value, or an empty string")])
S("gin.Context.Header", "Mengisi header response; harus sebelum c.JSON. Di sini untuk X-Request-ID, X-Cache (HIT/MISS), Idempotent-Replayed, X-RateLimit-Remaining, dan Retry-After.",
  "Sets a response header; must come before c.JSON. Here it sets X-Request-ID, X-Cache (HIT/MISS), Idempotent-Replayed, X-RateLimit-Remaining and Retry-After.",
  [("nama header", "the header name"), ("nilai header (selalu string)", "the header value (always a string)")])
S("gin.Context.JSON", "Menulis status dan body JSON ke client.", "Writes a status and a JSON body to the client.",
  [("kode status, misalnya http.StatusCreated", "the status code, e.g. http.StatusCreated"), ("data yang diubah ke JSON, misalnya booking atau gin.H{...}", "the data to encode, e.g. a booking or gin.H{...}")])
S("gin.Context.Next", "Di middleware: jalankan handler berikutnya dulu, lalu lanjutkan kode setelah Next. ErrorHandler memeriksa error setelah handler selesai; Logger mencatat status dan lama request setelahnya.",
  "In middleware: run the next handlers first, then continue after Next. ErrorHandler inspects errors once the handler is done; Logger records the status and duration afterwards.")
S("gin.Context.Param", "Membaca parameter path, misalnya :id di /bookings/:id. Hasilnya selalu string, karena itu parseID mengubahnya dengan strconv.ParseInt.",
  "Reads a path parameter, e.g. :id in /bookings/:id. It is always a string, which is why parseID converts it with strconv.ParseInt.",
  [("nama parameter tanpa titik dua, di sini \"id\"", "the parameter name without the colon, here \"id\"")], [("isi parameter", "the parameter value")])
S("gin.Context.Request", "*http.Request asli: header, body, URL, method, dan Context(). Logger menggantinya dengan salinan yang context-nya membawa logger request.",
  "The underlying *http.Request: headers, body, URL, method and Context(). Logger replaces it with a copy whose context carries the request's logger.")
S("gin.Context.Set", "Menyimpan nilai untuk handler berikutnya di request yang sama. RequireLogin menyimpan \"userID\" dan \"role\" dari token; RequestID menyimpan \"requestID\".",
  "Stores a value for later handlers in the same request. RequireLogin stores \"userID\" and \"role\" from the token; RequestID stores \"requestID\".",
  [("key, misalnya \"userID\"", "the key, e.g. \"userID\""), ("nilainya", "the value")])
S("gin.Context.ShouldBindJSON", "Membaca body JSON ke struct lalu menjalankan validasi tag binding. Tidak menulis response sendiri; kalau gagal, handler memanggil badInput dan ErrorHandler menjawab 400.",
  "Reads the JSON body into a struct and runs the binding tag validation. It writes no response; on failure the handler calls badInput and ErrorHandler answers 400.",
  [("pointer ke struct tujuan, misalnya &in", "pointer to the target struct, e.g. &in")],
  [("nil kalau berhasil; error JSON atau validator.ValidationErrors kalau gagal", "nil on success; a JSON error or validator.ValidationErrors on failure")])
S("gin.Context.Writer", "Penulis response: status, header, dan body. ErrorHandler memakai Written(), Logger memakai Status().",
  "The response writer: status, headers and body. ErrorHandler uses Written(), Logger uses Status().")
S("gin.CustomRecovery", "Middleware penangkap panic dengan fungsi buatan sendiri. Recovery memakainya supaya panic dijawab JSON 500 yang sama seperti error lain, dan detailnya hanya masuk log.",
  "Panic-catching middleware with your own func. Recovery uses it so a panic is answered with the same JSON 500 as other errors, and the details go only to the log.",
  [("fungsi yang dipanggil saat ada panic, menerima c dan nilai panic-nya", "the func called on a panic; it gets c and the panic value")], [("middleware siap pasang", "the ready-to-use middleware")])
S("gin.Engine", "Router utama Gin. Menyimpan route dan middleware, lalu dipasang sebagai Handler di http.Server. Dibuat oleh NewRouter.",
  "Gin's main router. It holds routes and middleware and is set as the Handler of http.Server. NewRouter builds it.")
S("gin.Engine.NoRoute", "Handler untuk path yang tidak ada. Di sini middleware.NotFound, supaya 404 juga berbentuk JSON {\"error\": ...}. Middleware global dari Use tetap jalan lebih dulu.",
  "The handler for unknown paths. Here middleware.NotFound, so a 404 is also JSON {\"error\": ...}. The global middleware from Use still runs first.",
  [LIB_HANDLERS])
S("gin.Engine.Use", "Memasang middleware global untuk semua route, sesuai urutan: RequestID, Logger, ErrorHandler, lalu Recovery.",
  "Adds global middleware for every route, in order: RequestID, Logger, ErrorHandler, then Recovery.", [LIB_HANDLERS], [LIB_IROUTES])
S("gin.Error.Err", "Error asli yang dibungkus Gin. ErrorHandler memeriksanya dengan errors.As dan errors.Is.", "The original error Gin wraps. ErrorHandler inspects it with errors.As and errors.Is.")
S("gin.Error.IsType", "Mengecek jenis error Gin. ErrorHandler memakainya untuk gin.ErrorTypeBind: JSON rusak, tipe salah, atau body kosong dijawab 400 bad_request.",
  "Checks the Gin error's type. ErrorHandler uses it for gin.ErrorTypeBind: broken JSON, a wrong type or an empty body is answered with 400 bad_request.",
  [("jenis yang dicek", "the type to check")], [("true kalau jenisnya cocok", "true if the type matches")])
S("gin.Error.SetType", "Menandai jenis error. badInput menandai error binding dengan gin.ErrorTypeBind supaya ErrorHandler menjawab 400, bukan 500.",
  "Marks the error's type. badInput marks binding errors with gin.ErrorTypeBind so ErrorHandler answers 400, not 500.",
  [("jenis error, di sini gin.ErrorTypeBind", "the error type, here gin.ErrorTypeBind")], [("error yang sama, supaya bisa disambung", "the same error, so calls can be chained")])
S("gin.ErrorTypeBind", "Jenis error Gin untuk kegagalan binding (JSON rusak, tipe salah).", "The Gin error type for binding failures (broken JSON, wrong type).")
S("gin.H", "Singkatan map[string]any untuk menyusun JSON dengan cepat, misalnya gin.H{\"token\": token} atau body error {\"error\": {\"code\", \"message\"}}.",
  "Shorthand for map[string]any to build JSON quickly, e.g. gin.H{\"token\": token} or the error body {\"error\": {\"code\", \"message\"}}.")
S("gin.HandlerFunc", "Tipe fungsi handler dan middleware Gin: func(c *gin.Context). Middleware project ini (RequireLogin, rate limit, dll.) mengembalikan tipe ini.",
  "The type of Gin handlers and middleware: func(c *gin.Context). This project's middleware (RequireLogin, the rate limit, etc.) return this type.")
S("gin.IRouter", "Interface untuk mendaftarkan route. HealthHandler.Register menerimanya (bukan *gin.Engine), dan *gin.Engine memenuhinya.",
  "The interface for registering routes. HealthHandler.Register takes it (not *gin.Engine), and *gin.Engine satisfies it.")
S("gin.IRoutes.GET", "Mendaftarkan route GET lewat interface. Dipakai HealthHandler untuk /healthz dan /readyz.",
  "Registers a GET route through the interface. HealthHandler uses it for /healthz and /readyz.",
  [LIB_PATH, LIB_HANDLERS], [LIB_IROUTES])
S("gin.New", "Membuat router Gin kosong tanpa middleware bawaan. Berbeda dengan gin.Default; di sini semua middleware dipasang sendiri lewat Use.",
  "Creates an empty Gin router with no default middleware, unlike gin.Default; here every middleware is added by hand with Use.",
  [("opsi tambahan (tidak dipakai)", "extra options (not used)")], [("router baru", "the new router")])
S("gin.ReleaseMode", "Nama mode release Gin (\"release\"): Gin tidak mencetak log debug seperti daftar route.",
  "The name of Gin's release mode (\"release\"): Gin does not print debug logs such as the route list.")
S("gin.ResponseWriter.Status", "Status yang sudah (atau akan) dikirim; 200 kalau belum diatur. Logger mencatatnya di setiap baris log request.",
  "The status that was (or will be) sent; 200 if none was set. Logger records it in every request log line.",
  results=[("kode status", "the status code")])
S("gin.ResponseWriter.Written", "true kalau response sudah mulai ditulis. ErrorHandler tidak menulis lagi kalau sudah, supaya tidak ada dua response.",
  "true if the response has already started. ErrorHandler then writes nothing, so there are never two responses.",
  results=[("true kalau sudah ditulis", "true if already written")])
for m, ex_id, ex_en in [("GET", "/events, /bookings/:id, atau /events/:id/seats", "/events, /bookings/:id or /events/:id/seats"),
                        ("POST", "/auth/login, /events/:id/bookings, atau /webhooks/payments", "/auth/login, /events/:id/bookings or /webhooks/payments"),
                        ("PUT", "/events/:id (mengubah event, khusus admin)", "/events/:id (changing an event, admins only)")]:
    S("gin.RouterGroup." + m, f"Mendaftarkan route untuk method {m}, misalnya {ex_id}. Handler dijalankan berurutan: middleware seperti auth dulu, handler terakhir.",
      f"Registers a route for the {m} method, e.g. {ex_en}. Handlers run in order: middleware such as auth first, the handler last.",
      [LIB_PATH, LIB_HANDLERS], [LIB_IROUTES])
S("gin.SetMode", "Mengatur mode Gin: debug, release, atau test. NewLogger memilih release saat server.mode = release.",
  "Sets Gin's mode: debug, release or test. NewLogger picks release when server.mode = release.",
  [("\"debug\", \"release\", atau \"test\"; nilai lain membuat panic", "\"debug\", \"release\" or \"test\"; anything else panics")])
S("gin.errorMsgs.Last", "Error terakhir yang dicatat lewat c.Error. Tipe c.Errors.", "The last error recorded with c.Error. The type of c.Errors.",
  results=[("error terakhir, atau nil kalau kosong", "the last error, or nil if none")])

# ---------------- goose ----------------
S("goose.DialectPostgres", "Dialek SQL PostgreSQL untuk goose.", "The PostgreSQL SQL dialect for goose.")
S("goose.NewProvider", "Membuat penjalan migration goose dari kumpulan file (di sini embed.FS) untuk satu database.",
  "Creates a goose migration runner from a set of files (here an embed.FS) for one database.",
  [("dialek database, di sini goose.DialectPostgres", "the database dialect, here goose.DialectPostgres"), ("pool koneksi *sql.DB dari GORM", "the *sql.DB connection pool from GORM"),
   ("file migration, di sini files (embed.FS)", "the migration files, here files (embed.FS)"), ("opsi tambahan, di sini kunci sesi", "extra options, here the session lock")],
  [("provider siap pakai", "the ready provider"), ("error kalau file atau opsi tidak valid", "an error if the files or options are invalid")])
S("goose.Provider.Up", "Menjalankan semua migration yang belum jalan, urut dari nomor terkecil, dan mencatatnya di tabel goose_db_version. Kalau semuanya sudah jalan, hasilnya kosong.",
  "Runs every migration not yet run, in number order, and records them in the goose_db_version table. If all have run, the result is empty.",
  [("context", "the context")], [("hasil per migration yang dijalankan, dicetak dengan log.Printf", "one result per migration run, printed with log.Printf"), ("error kalau ada migration yang gagal", "an error if a migration failed")])
S("goose.WithSessionLocker", "Opsi goose: pegang kunci ini selama migrate, supaya dua server yang start bersamaan tidak menjalankan migration yang sama dua kali.",
  "A goose option: hold this lock while migrating, so two servers starting together do not run the same migrations twice.",
  [("kunci, dari lock.NewPostgresSessionLocker", "the lock, from lock.NewPostgresSessionLocker")], [("opsi untuk NewProvider", "an option for NewProvider")])
S("lock.NewPostgresSessionLocker", "Membuat kunci berbasis advisory lock PostgreSQL untuk goose. Server lain yang menunggu mencoba lagi setiap 5 detik, paling lama sekitar 5 menit.",
  "Creates a lock based on a PostgreSQL advisory lock for goose. Another server that waits retries every 5 seconds, for about 5 minutes at most.",
  [("opsi tambahan (tidak dipakai)", "extra options (not used)")], [("kunci untuk goose.WithSessionLocker", "the lock for goose.WithSessionLocker"), ("error kalau opsi tidak valid", "an error if an option is invalid")])

# ---------------- gorm ----------------
S("gorm.Config", "Pengaturan GORM. Di sini TranslateError (error PostgreSQL menjadi error GORM) dan Logger (log query lewat slog).",
  "GORM settings. Here TranslateError (PostgreSQL errors become GORM errors) and Logger (query logs through slog).")
S("gorm.Config.Logger", "Logger yang dipakai GORM untuk mencatat query. NewDB memakai gormlogger.NewSlogLogger; tes memakai logger.Discard supaya error yang sengaja dipancing tidak tercetak.",
  "The logger GORM uses to record queries. NewDB uses gormlogger.NewSlogLogger; the tests use logger.Discard so errors caused on purpose are not printed.")
S("gorm.Config.TranslateError", "Kalau true, error khusus PostgreSQL diterjemahkan ke error GORM: UNIQUE yang dilanggar menjadi gorm.ErrDuplicatedKey, CHECK yang dilanggar menjadi gorm.ErrCheckConstraintViolated.",
  "When true, PostgreSQL-specific errors become GORM errors: a broken UNIQUE becomes gorm.ErrDuplicatedKey, a broken CHECK becomes gorm.ErrCheckConstraintViolated.")
S("gorm.DB", "Pegangan GORM ke database (di baliknya pool koneksi). Setiap method berantai (Where, Order, ...) mengembalikan *gorm.DB baru; errornya dibaca dari .Error. Di dalam Transaction, tx juga *gorm.DB.",
  "A GORM handle to the database (a connection pool underneath). Each chained method (Where, Order, ...) returns a new *gorm.DB; read errors from .Error. Inside Transaction, tx is a *gorm.DB too.")
S("gorm.DB.Clauses", "Menambah klausa SQL ke query: clause.Locking (FOR UPDATE), clause.OnConflict (ON CONFLICT DO NOTHING), atau clause.Returning (RETURNING).",
  "Adds SQL clauses to the query: clause.Locking (FOR UPDATE), clause.OnConflict (ON CONFLICT DO NOTHING) or clause.Returning (RETURNING).",
  [("klausa yang ditambahkan", "the clauses to add")], [LIB_TX])
S("gorm.DB.Count", "SELECT count(*): menghitung baris yang cocok. Tes memakainya untuk memastikan jumlah kursi tersimpan tepat 10.",
  "SELECT count(*): counts the matching rows. The test uses it to check that exactly 10 seats were stored.",
  [("pointer ke int64 tujuan", "pointer to the target int64")], [LIB_TX])
S("gorm.DB.Create", "INSERT satu baris, atau satu slice sekaligus dalam satu INSERT. ID dari database diisi kembali ke struct. Book menyimpan semua kursi dalam satu INSERT, jadi satu kursi yang sudah dipesan membatalkan semuanya.",
  "INSERTs a row, or a whole slice in one INSERT. The database id is filled back into the struct. Book stores all seats in one INSERT, so one already-taken seat cancels them all.",
  [("pointer ke struct atau slice yang disimpan", "pointer to the struct or slice to store")], [LIB_TX])
S("gorm.DB.DB", "Mengambil *sql.DB di balik GORM: pool koneksi. Dipakai untuk mengatur jumlah koneksi, menjalankan goose, menutup pool, dan ping di /readyz.",
  "Gets the *sql.DB under GORM: the connection pool. Used to set the number of connections, run goose, close the pool and ping in /readyz.",
  results=[("pool koneksi *sql.DB", "the *sql.DB connection pool"), ("error kalau tidak bisa diambil", "an error if it cannot be obtained")])
S("gorm.DB.Delete", "DELETE baris yang cocok dengan kondisi. release memakainya untuk menghapus kursi milik booking yang dilepas, supaya kursinya bisa dipesan lagi.",
  "DELETEs the rows that match the conditions. release uses it to delete the seats of a released booking, so they can be booked again.",
  [("model yang menentukan tabel, di sini &model.Seat{}", "the model that picks the table, here &model.Seat{}"), ("kondisi tambahan (tidak dipakai; kondisinya dari Where)", "extra conditions (not used; the condition comes from Where)")], [LIB_TX])
S("gorm.DB.Error", "Error dari query terakhir di rantai ini; nil kalau berhasil.", "The error of the last query in this chain; nil on success.")
S("gorm.DB.Find", "SELECT banyak baris ke dalam slice. Tidak error kalau hasilnya kosong.", "SELECTs many rows into a slice. No error when there are none.",
  [("pointer ke slice tujuan", "pointer to the target slice"), ("kondisi tambahan (tidak dipakai)", "extra conditions (not used)")], [LIB_TX])
S("gorm.DB.First", "SELECT baris pertama (urut primary key), biasanya berdasarkan id. Kalau tidak ada: gorm.ErrRecordNotFound, yang repository ubah menjadi model.ErrNotFound (404).",
  "SELECTs the first row (by primary key), usually by id. If none: gorm.ErrRecordNotFound, which the repositories turn into model.ErrNotFound (404).",
  [("pointer ke struct tujuan", "pointer to the target struct"), ("id yang dicari", "the id to look for")], [LIB_TX])
S("gorm.DB.Limit", "LIMIT: paling banyak sekian baris. ExpireDue mengambil paling banyak 100 booking per putaran, supaya transaksinya tidak terlalu besar.",
  "LIMIT: at most that many rows. ExpireDue takes at most 100 bookings per round, so its transaction stays small.",
  [("jumlah baris maksimum", "the maximum number of rows")], [LIB_TX])
S("gorm.DB.Model", "Memilih tabel dari tipe struct, dan barisnya dari primary key kalau terisi. Model(&model.Event{}) = tabel events (barisnya dari Where); Model(&b) = baris booking b.",
  "Picks the table from the struct type, and the row from its primary key if set. Model(&model.Event{}) = table events (the row comes from Where); Model(&b) = booking b's row.",
  [("pointer ke struct model", "pointer to the model struct")], [LIB_TX])
S("gorm.DB.Order", "ORDER BY: urutan hasil. Misalnya \"seat_no\" untuk nomor kursi, \"id DESC\" untuk booking terbaru dulu, dan \"event_id, id\" di ExpireDue supaya urutan kunci selalu sama dan tidak deadlock.",
  "ORDER BY: the result order. E.g. \"seat_no\" for seat numbers, \"id DESC\" for newest bookings first, and \"event_id, id\" in ExpireDue so locks are always taken in the same order and never deadlock.",
  [("kolom urutan, misalnya \"seat_no\"", "the order columns, e.g. \"seat_no\"")], [LIB_TX])
S("gorm.DB.Pluck", "SELECT satu kolom ke dalam slice. Dipakai untuk mengambil daftar nomor kursi (seat_no) tanpa mengisi struct Seat utuh.",
  "SELECTs one column into a slice. Used to read the list of seat numbers (seat_no) without filling whole Seat structs.",
  [("nama kolom, di sini \"seat_no\"", "the column name, here \"seat_no\""), ("pointer ke slice tujuan, misalnya &b.Seats", "pointer to the target slice, e.g. &b.Seats")], [LIB_TX])
S("gorm.DB.RowsAffected", "Jumlah baris yang terkena query. 0 setelah UPDATE bersyarat berarti syaratnya tidak terpenuhi: tiket tidak cukup (Book), versi sudah berubah (Update), atau key sudah ada (ON CONFLICT DO NOTHING).",
  "How many rows the query touched. 0 after a conditional UPDATE means the condition failed: not enough tickets (Book), the version changed (Update), or the key already exists (ON CONFLICT DO NOTHING).")
S("gorm.DB.Transaction", "Menjalankan fungsi di dalam satu transaksi database. Fungsi mengembalikan nil: COMMIT. Mengembalikan error (atau panic): ROLLBACK, jadi tidak ada yang tersimpan setengah, misalnya sold naik tapi kursi gagal disimpan.",
  "Runs a func inside one database transaction. The func returns nil: COMMIT. It returns an error (or panics): ROLLBACK, so nothing is saved halfway, e.g. sold going up while the seats fail to save.",
  [("fungsi berisi query; pakai tx di dalamnya, bukan r.db", "the func holding the queries; use tx inside it, not r.db"), ("opsi transaksi (tidak dipakai)", "transaction options (not used)")],
  [("nil kalau COMMIT berhasil; kalau tidak, error dari fungsi atau dari COMMIT", "nil if the COMMIT succeeded; otherwise the error from the func or from COMMIT")])
S("gorm.DB.Update", "UPDATE satu kolom untuk baris yang dipilih Model dan Where. Nilainya boleh gorm.Expr, misalnya sold = sold + n, supaya perhitungannya terjadi di database dalam satu langkah.",
  "UPDATEs one column for the rows chosen by Model and Where. The value may be a gorm.Expr, e.g. sold = sold + n, so the math happens in the database in one step.",
  [("nama kolom, misalnya \"status\" atau \"sold\"", "the column name, e.g. \"status\" or \"sold\""), ("nilai baru, atau gorm.Expr", "the new value, or a gorm.Expr")], [LIB_TX])
S("gorm.DB.Updates", "UPDATE beberapa kolom sekaligus dari map. EventGorm.Update memakainya untuk nama, waktu, harga, quota, dan version + 1.",
  "UPDATEs several columns at once from a map. EventGorm.Update uses it for name, time, price, quota and version + 1.",
  [("map kolom ke nilai baru", "a map of columns to new values")], [LIB_TX])
S("gorm.DB.Where", "WHERE: kondisi query. Nilai ditulis dengan ? supaya di-escape (aman dari SQL injection). Book memakai kondisi \"sold + ? <= quota\", jadi pengecekan dan penambahan terjadi dalam satu UPDATE dan tidak bisa balapan.",
  "WHERE: query conditions. Values use ? so they are escaped (safe from SQL injection). Book uses the condition \"sold + ? <= quota\", so the check and the increment happen in one UPDATE and cannot race.",
  [("kondisi SQL dengan ?", "the SQL condition with ?"), ("nilai untuk setiap ?", "the values for each ?")], [LIB_TX])
S("gorm.DB.WithContext", "Memasang context ke query: kalau request dibatalkan atau waktunya habis, query ikut berhenti.",
  "Attaches a context to the query: if the request is cancelled or times out, the query stops too.",
  [LIB_CTX], [("*gorm.DB yang membawa context", "a *gorm.DB carrying the context")])
S("gorm.ErrCheckConstraintViolated", "Error saat CHECK di tabel dilanggar (karena TranslateError: true). EventGorm.Update mengubahnya menjadi model.ErrQuotaBelowSold (409): CHECK events_sold_check menolak quota baru yang lebih kecil dari sold.",
  "The error when a table CHECK is broken (because of TranslateError: true). EventGorm.Update turns it into model.ErrQuotaBelowSold (409): CHECK events_sold_check rejects a new quota lower than sold.")
S("gorm.ErrDuplicatedKey", "Error saat UNIQUE dilanggar (karena TranslateError: true). Di sini menjadi model.ErrSeatTaken (kursi sudah dipesan), model.ErrPaymentExists (sudah ada pembayaran aktif), atau model.ErrEmailTaken.",
  "The error when a UNIQUE is broken (because of TranslateError: true). Here it becomes model.ErrSeatTaken (seat already taken), model.ErrPaymentExists (an active payment already exists) or model.ErrEmailTaken.")
S("gorm.ErrRecordNotFound", "Error saat First tidak menemukan baris. Repository mengubahnya menjadi model.ErrNotFound, yang dijawab 404.",
  "The error when First finds no row. The repositories turn it into model.ErrNotFound, answered with 404.")
S("gorm.Expr", "Potongan SQL mentah sebagai nilai, misalnya \"sold + ?\" atau \"version + 1\". Nilainya dihitung PostgreSQL dari isi baris saat itu, bukan dari salinan lama di Go.",
  "A raw SQL piece used as a value, e.g. \"sold + ?\" or \"version + 1\". PostgreSQL computes it from the row's current content, not from an old copy in Go.",
  [("potongan SQL dengan ?", "the SQL piece with ?"), ("nilai untuk setiap ?", "the values for each ?")], [("ekspresi untuk Update/Updates", "the expression for Update/Updates")])
S("gorm.Open", "Membuka koneksi database lewat GORM dan langsung ping; gagal kalau PostgreSQL tidak bisa dihubungi.",
  "Opens a database connection through GORM and pings it right away; it fails if PostgreSQL cannot be reached.",
  [("driver database, di sini postgres.Open(dsn)", "the database driver, here postgres.Open(dsn)"), ("pengaturan, di sini &gorm.Config{...}", "settings, here &gorm.Config{...}")],
  [("pegangan *gorm.DB", "the *gorm.DB handle"), ("error kalau gagal terhubung", "an error if it cannot connect")])
S("postgres.Open", "Menyiapkan driver PostgreSQL untuk GORM dari DSN (database.dsn di config). Belum menghubungi database; itu dilakukan gorm.Open.",
  "Prepares GORM's PostgreSQL driver from a DSN (database.dsn in config). It does not contact the database yet; gorm.Open does.",
  [("alamat database, misalnya postgres://booking:booking@localhost:5432/booking", "the database address, e.g. postgres://booking:booking@localhost:5432/booking")], [("driver untuk gorm.Open", "the driver for gorm.Open")])

# ---------------- gorm logger ----------------
S("logger.Config", "Pengaturan logger GORM: level, batas query lambat, dan apakah \"tidak ditemukan\" dianggap error.",
  "GORM logger settings: the level, the slow-query limit, and whether \"not found\" counts as an error.")
S("logger.Config.IgnoreRecordNotFoundError", "true: gorm.ErrRecordNotFound tidak dicatat sebagai error. Booking atau event yang tidak ada itu hal biasa (404), bukan masalah server.",
  "true: gorm.ErrRecordNotFound is not logged as an error. A booking or event that does not exist is normal (404), not a server problem.")
S("logger.Config.LogLevel", "Level log GORM. Dengan Warn, query yang error dan query lambat dicatat, query biasa tidak.",
  "GORM's log level. With Warn, failed queries and slow queries are logged, ordinary queries are not.")
S("logger.Config.SlowThreshold", "Query yang lebih lama dari ini dicatat sebagai WARN. Di sini 200ms.",
  "Queries slower than this are logged as WARN. Here 200ms.")
S("logger.Discard", "Logger GORM yang membuang semua log. Tes memakainya supaya error yang sengaja dipancing (kursi sudah dipesan) tidak memenuhi output.",
  "A GORM logger that throws every log away. The tests use it so errors caused on purpose (seat already taken) do not flood the output.")
S("logger.NewSlogLogger", "Membuat logger GORM yang menulis lewat *slog.Logger, jadi log query keluar dengan format yang sama dengan log aplikasi (teks atau JSON).",
  "Creates a GORM logger that writes through a *slog.Logger, so query logs come out in the same format as the app's logs (text or JSON).",
  [("logger aplikasi dari NewLogger", "the app's logger from NewLogger"), ("pengaturan level dan batas query lambat", "the level and slow-query settings")], [("logger untuk gorm.Config.Logger", "the logger for gorm.Config.Logger")])
S("logger.Warn", "Level log GORM Warn: catat query error dan query lambat saja.", "GORM's Warn log level: log only failed and slow queries.")

# ---------------- crypto / encoding ----------------
S("hash.Hash.Sum", "Mengambil hasil hash (di sini HMAC-SHA256: 32 byte) dari semua data yang sudah ditulis. Sum(nil) berarti hasilnya di slice baru.",
  "Gets the hash result (here HMAC-SHA256: 32 bytes) of all data written so far. Sum(nil) means the result goes in a new slice.",
  [("slice tempat hasil ditambahkan; nil = slice baru", "a slice to append the result to; nil = a new slice")], [("hasil hash", "the hash result")])
S("hex.EncodeToString", "Mengubah byte menjadi teks hex. 32 byte HMAC menjadi 64 huruf 0-9a-f, yang dikirim di header X-Webhook-Signature.",
  "Turns bytes into hex text. The 32 HMAC bytes become 64 characters 0-9a-f, sent in the X-Webhook-Signature header.",
  [("byte asal", "the source bytes")], [("teks hex", "the hex text")])
S("hmac.Equal", "Membandingkan dua tanda tangan dengan waktu yang sama panjang, berapa pun huruf yang cocok. Perbandingan biasa (==) berhenti di huruf pertama yang beda, dan waktunya bisa dipakai menebak tanda tangan.",
  "Compares two signatures in the same amount of time, however many characters match. An ordinary comparison (==) stops at the first different character, and that timing can be used to guess the signature.",
  [("tanda tangan yang dihitung sendiri", "the signature we computed"), ("tanda tangan dari header", "the signature from the header")], [("true kalau sama persis", "true if exactly equal")])
S("hmac.New", "Membuat penghitung HMAC: hash yang hanya bisa dibuat oleh yang tahu secret. Sign memakai HMAC-SHA256 dengan webhook secret yang sama dengan payment gateway.",
  "Creates an HMAC calculator: a hash only someone who knows the secret can produce. Sign uses HMAC-SHA256 with the webhook secret shared with the payment gateway.",
  [("fungsi hash, di sini sha256.New", "the hash func, here sha256.New"), ("secret sebagai byte", "the secret as bytes")], [("penghitung HMAC; isi dengan Write, ambil hasil dengan Sum", "the HMAC calculator; feed it with Write, get the result with Sum")])
S("sha256.New", "Membuat penghitung hash SHA-256. Di sini tidak dipanggil langsung, tapi diberikan ke hmac.New.",
  "Creates a SHA-256 hash calculator. Here it is not called directly but passed to hmac.New.",
  results=[("penghitung SHA-256", "a SHA-256 calculator")])
S("io.Writer.Write", "Menulis byte ke tujuan. Di Sign, menulis timestamp + \".\" lalu body ke penghitung HMAC. Write pada hash tidak pernah gagal.",
  "Writes bytes to the destination. In Sign it writes timestamp + \".\" and then the body into the HMAC calculator. Write on a hash never fails.",
  [("byte yang ditulis", "the bytes to write")], [("jumlah byte yang ditulis", "the number of bytes written"), ("error (selalu nil untuk hash)", "an error (always nil for a hash)")])
S("rand.Text", "Teks acak 26 huruf (A-Z dan 2-7, 128 bit) dari crypto/rand. RequestID memakainya sebagai ID request kalau client tidak mengirim X-Request-ID yang valid.",
  "Random 26-character text (A-Z and 2-7, 128 bits) from crypto/rand. RequestID uses it as the request ID when the client sends no valid X-Request-ID.",
  results=[("teks acak", "the random text")])
S("json.Marshal", "Mengubah nilai Go (struct, map) menjadi JSON. Di sini menyimpan event ke cache Redis, dan di fakepay menyusun body webhook.",
  "Turns a Go value (struct, map) into JSON. Here it stores events in the Redis cache, and in fakepay it builds the webhook body.",
  [("nilai yang mau diubah ke JSON", "the value to encode")], [("hasil JSON dalam bentuk byte", "the JSON bytes"), ("error kalau nilai tidak bisa diubah", "an error if the value cannot be encoded")])
S("json.Unmarshal", "Mengisi variabel Go dari data JSON. EventCache.Get membaca event dari Redis; kalau JSON-nya rusak, dianggap MISS dan event dibaca dari database.",
  "Fills a Go variable from JSON data. EventCache.Get reads an event back from Redis; if the JSON is broken it counts as a MISS and the event is read from the database.",
  [("data JSON", "the JSON data"), ("pointer ke variabel tujuan, di sini &e", "pointer to the destination, here &e")], [LIB_ERR_NIL])

# ---------------- net/http ----------------
S("http.Client.Do", "Mengirim request HTTP dan menunggu jawabannya. Error hanya untuk masalah jaringan; status seperti 401 bukan error, jadi fakepay mencetak StatusCode-nya.",
  "Sends an HTTP request and waits for the answer. The error is only for network problems; a status such as 401 is not an error, so fakepay prints the StatusCode.",
  [("request yang dikirim", "the request to send")], [("response; Body-nya harus ditutup", "the response; its Body must be closed"), ("error kalau tidak bisa terhubung", "an error if it cannot connect")])
S("http.DefaultClient", "Client HTTP bawaan Go, tanpa batas waktu. Cukup untuk alat uji seperti fakepay.",
  "Go's default HTTP client, with no time limit. Good enough for a test tool such as fakepay.")
S("http.ErrServerClosed", "Error yang dikembalikan ListenAndServe setelah Shutdown dipanggil. Ini tanda berhenti normal, jadi App.Run tidak menganggapnya kegagalan.",
  "The error ListenAndServe returns after Shutdown is called. It means a normal stop, so App.Run does not treat it as a failure.")
S("http.Header.Set", "Mengisi satu header (menimpa nilai lama). fakepay mengisi Content-Type, X-Webhook-Timestamp, dan X-Webhook-Signature.",
  "Sets one header (replacing any old value). fakepay sets Content-Type, X-Webhook-Timestamp and X-Webhook-Signature.",
  [("nama header", "the header name"), ("nilai header", "the header value")])
S("http.MethodPost", "Konstanta \"POST\".", "The constant \"POST\".")
S("http.NewRequest", "Menyusun request HTTP (belum dikirim). fakepay membuat POST ke alamat webhook dengan body JSON.",
  "Builds an HTTP request (not sent yet). fakepay builds a POST to the webhook address with a JSON body.",
  [("method HTTP, di sini http.MethodPost", "the HTTP method, here http.MethodPost"), ("alamat tujuan", "the target URL"), ("body request", "the request body")],
  [("request siap kirim", "the request, ready to send"), ("error kalau method atau alamat tidak valid", "an error if the method or URL is invalid")])
S("http.Request.Body", "Body request. Webhook membacanya mentah (paling banyak 64 KiB) karena tanda tangan dihitung dari byte body yang persis.",
  "The request body. The webhook reads it raw (at most 64 KiB) because the signature is computed from the exact body bytes.")
S("http.Request.Context", "Context milik request HTTP. Dibatalkan otomatis kalau client memutus koneksi, jadi diteruskan ke service dan database; logger request juga dititipkan di sini.",
  "The HTTP request's context. It is cancelled when the client disconnects, so it is passed on to services and the database; the request's logger rides in it too.",
  results=[("context request ini", "this request's context")])
S("http.Request.Header", "Header request. fakepay mengisinya dengan Header.Set.", "The request headers. fakepay fills them with Header.Set.")
S("http.Request.Method", "Method HTTP: GET, POST, PUT. Logger mencatatnya.", "The HTTP method: GET, POST, PUT. Logger records it.")
S("http.Request.URL", "URL request: path dan query. Logger mencatat path-nya.", "The request URL: path and query. Logger records its path.")
S("http.Request.WithContext", "Salinan request dengan context baru. Logger memakainya untuk memasang context yang membawa logger dengan request_id.",
  "A copy of the request with a new context. Logger uses it to attach a context carrying the logger with the request_id.",
  [("context baru", "the new context")], [("salinan request", "the request copy")])
S("http.Response.Body", "Body response. Harus ditutup setelah dibaca (defer resp.Body.Close()), supaya koneksinya dilepas.",
  "The response body. It must be closed after reading (defer resp.Body.Close()) so the connection is released.")
S("http.Response.StatusCode", "Kode status jawaban, misalnya 200 atau 401.", "The answer's status code, e.g. 200 or 401.")
S("http.Server", "Server HTTP standar Go. NewHTTPServer membuatnya dengan alamat, router Gin, dan batas waktu, supaya client yang lambat tidak bisa menahan koneksi selamanya.",
  "Go's standard HTTP server. NewHTTPServer builds it with the address, the Gin router and time limits, so slow clients cannot hold a connection forever.")
S("http.Server.Addr", "Alamat listen dari server.addr, misalnya :8080.", "The listen address from server.addr, e.g. :8080.")
S("http.Server.Handler", "Yang menjawab setiap request; di sini router Gin.", "What answers every request; here the Gin router.")
S("http.Server.IdleTimeout", "Berapa lama koneksi keep-alive yang menganggur dibiarkan terbuka. Di sini 60 detik.",
  "How long an idle keep-alive connection stays open. Here 60 seconds.")
S("http.Server.ListenAndServe", "Mulai menerima request di alamat Addr. Fungsi ini terus berjalan sampai server berhenti, karena itu App.Run menjalankannya di goroutine sendiri.",
  "Starts accepting requests on Addr. It keeps running until the server stops, which is why App.Run runs it in its own goroutine.",
  results=[("selalu error; http.ErrServerClosed berarti berhenti normal lewat Shutdown", "always an error; http.ErrServerClosed means a normal stop via Shutdown")])
S("http.Server.ReadHeaderTimeout", "Batas waktu membaca header request (5 detik). Melindungi dari client yang sengaja lambat (Slowloris).",
  "The time limit for reading request headers (5 seconds). Protects against deliberately slow clients (Slowloris).")
S("http.Server.ReadTimeout", "Batas waktu membaca seluruh request, termasuk body (10 detik).", "The time limit for reading the whole request, body included (10 seconds).")
S("http.Server.Shutdown", "Graceful shutdown: berhenti menerima request baru dan menunggu request yang sedang jalan selesai.",
  "Graceful shutdown: stops accepting new requests and waits for running ones to finish.",
  [("batas waktu menunggu (10 detik); kalau habis, Shutdown menyerah", "how long to wait (10 seconds); when it runs out, Shutdown gives up")], [LIB_ERR_NIL])
S("http.Server.WriteTimeout", "Batas waktu menulis response (15 detik).", "The time limit for writing the response (15 seconds).")
for code, name, id_, en in [
    (400, "StatusBadRequest", "request tidak valid: JSON rusak, input gagal validasi, id bukan angka positif, Idempotency-Key tidak ada, atau nomor kursi melebihi quota",
     "the request is not valid: broken JSON, failed validation, an id that is not a positive number, a missing Idempotency-Key, or a seat number above the quota"),
    (409, "StatusConflict", "bentrok dengan data yang ada: tiket habis, kursi sudah dipesan, versi event sudah berubah, email sudah terdaftar, atau booking tidak bisa dibayar",
     "conflicts with existing data: sold out, seat taken, the event version changed, the email is taken, or the booking cannot be paid"),
    (201, "StatusCreated", "data baru berhasil dibuat: akun, event, booking, atau pembayaran", "new data was created: an account, an event, a booking or a payment"),
    (403, "StatusForbidden", "sudah login, tapi tidak boleh: RequireAdmin menolak user yang bukan admin", "logged in but not allowed: RequireAdmin rejects users who are not admins"),
    (500, "StatusInternalServerError", "kesalahan di server yang tidak terduga (atau panic); detailnya hanya di log", "an unexpected server error (or a panic); the details are only in the log"),
    (404, "StatusNotFound", "data tidak ditemukan (juga booking milik orang lain), atau route tidak ada", "the data was not found (also someone else's booking), or the route does not exist"),
    (200, "StatusOK", "berhasil", "success"),
    (503, "StatusServiceUnavailable", "belum siap menerima request: /readyz menjawabnya kalau database tidak bisa dihubungi", "not ready for requests: /readyz answers it when the database cannot be reached"),
    (429, "StatusTooManyRequests", "terlalu banyak request booking dari user yang sama, kena rate limit", "too many booking requests from the same user, rate limited"),
    (401, "StatusUnauthorized", "belum login, token tidak valid, email atau password salah, atau tanda tangan webhook tidak cocok", "not logged in, an invalid token, a wrong email or password, or a webhook signature that does not match"),
    (422, "StatusUnprocessableEntity", "Idempotency-Key yang sama dipakai untuk booking lain (ErrKeyReused)", "the same Idempotency-Key was used for another booking (ErrKeyReused)"),
]:
    S("http." + name, f"Kode status HTTP {code}: {id_}.", f"HTTP status code {code}: {en}.")
S("url.URL.Path", "Bagian path dari URL, misalnya /events/1/bookings. Logger mencatatnya.", "The path part of the URL, e.g. /events/1/bookings. Logger records it.")

# ---------------- io ----------------
S("io.Closer.Close", "Menutup stream supaya resource-nya dilepas. fakepay menutup body response dengan defer.",
  "Closes a stream so its resources are released. fakepay closes the response body with defer.", results=[LIB_ERR_NIL])
S("io.LimitReader", "Pembaca yang berhenti (EOF) setelah n byte. Webhook membaca paling banyak 64 KiB, supaya body raksasa tidak menghabiskan memori; body yang terpotong tanda tangannya tidak cocok.",
  "A reader that stops (EOF) after n bytes. The webhook reads at most 64 KiB, so a huge body cannot eat the memory; a cut-off body fails the signature check.",
  [("sumber data, di sini body request", "the data source, here the request body"), ("jumlah byte maksimum, di sini 64<<10 (64 KiB)", "the maximum bytes, here 64<<10 (64 KiB)")], [("pembaca yang dibatasi", "the limited reader")])
S("io.ReadAll", "Membaca semua data dari pembaca sampai habis. Webhook memakainya untuk mendapatkan byte body yang persis; fakepay untuk membaca jawaban API.",
  "Reads everything from a reader until the end. The webhook uses it to get the exact body bytes; fakepay uses it to read the API's answer.",
  [("sumber data", "the data source")], [("semua byte yang dibaca", "all bytes read"), ("error kalau pembacaan gagal", "an error if reading failed")])

# ---------------- jwt ----------------
S("jwt.NewNumericDate", "Mengubah time.Time menjadi format tanggal JWT (detik sejak 1970).", "Turns a time.Time into the JWT date format (seconds since 1970).",
  [("waktunya", "the time")], [("tanggal untuk klaim JWT", "the date for a JWT claim")])
S("jwt.NewWithClaims", "Membuat token JWT (belum ditandatangani) dengan algoritma dan klaim tertentu. Login mengisinya dengan role, id user, dan waktu kedaluwarsa.",
  "Creates an unsigned JWT with the given algorithm and claims. Login fills it with the role, the user id and the expiry time.",
  [("algoritma tanda tangan, di sini HS256", "the signing algorithm, here HS256"), ("isi token, di sini claims{Role, RegisteredClaims}", "the token's content, here claims{Role, RegisteredClaims}"), ("opsi tambahan (tidak dipakai)", "extra options (not used)")],
  [("token yang belum ditandatangani", "the unsigned token")])
S("jwt.ParseWithClaims", "Membaca dan memeriksa token: tanda tangan, algoritma, dan masa berlaku. Kalau lolos, isinya diisi ke claims. ParseToken memakainya; token yang gagal membuat RequireLogin menjawab 401.",
  "Parses and verifies a token: signature, algorithm and expiry. If it passes, its content is filled into claims. ParseToken uses it; a failing token makes RequireLogin answer 401.",
  [("teks token dari header Authorization", "the token text from the Authorization header"), ("pointer ke struct claims tujuan, di sini &c", "pointer to the target claims struct, here &c"),
   ("fungsi yang memberi kunci untuk memeriksa tanda tangan, di sini s.secret", "a func that returns the key to check the signature, here s.secret"), ("aturan tambahan, misalnya hanya HS256 dan exp wajib ada", "extra rules, e.g. HS256 only and exp required")],
  [("token yang sudah dibaca (tidak dipakai; isinya sudah ada di claims)", "the parsed token (not used; its content is already in claims)"), ("error kalau token tidak valid atau sudah kedaluwarsa", "an error if the token is invalid or expired")])
S("jwt.RegisteredClaims", "Klaim standar JWT: Subject (id user), IssuedAt, ExpiresAt, dll. Di-embed di struct claims milik project ini, bersama Role.",
  "The standard JWT claims: Subject (user id), IssuedAt, ExpiresAt, etc. Embedded in this project's claims struct, next to Role.")
S("jwt.RegisteredClaims.ExpiresAt", "Klaim exp: kapan token kedaluwarsa (sekarang + auth.token_ttl, 15 menit).", "The exp claim: when the token expires (now + auth.token_ttl, 15 minutes).")
S("jwt.RegisteredClaims.IssuedAt", "Klaim iat: kapan token dibuat.", "The iat claim: when the token was issued.")
S("jwt.RegisteredClaims.Subject", "Klaim sub: untuk siapa token ini. Di sini id user sebagai teks; ParseToken mengubahnya kembali menjadi int64.",
  "The sub claim: who the token is about. Here the user id as text; ParseToken turns it back into an int64.")
S("jwt.SigningMethodHS256", "Algoritma HMAC-SHA256: token ditandatangani dan diperiksa dengan satu secret yang sama (auth.secret).",
  "The HMAC-SHA256 algorithm: tokens are signed and checked with one shared secret (auth.secret).")
S("jwt.Token", "Token JWT: header, klaim, dan tanda tangan. Di ParseToken hanya muncul sebagai parameter fungsi kunci.",
  "A JWT: header, claims and signature. In ParseToken it only appears as the key func's parameter.")
S("jwt.Token.SignedString", "Menandatangani token dan menghasilkan teks yang dikirim ke client sebagai {\"token\": ...}.",
  "Signs the token and produces the text sent to the client as {\"token\": ...}.",
  [("kunci, untuk HS256 berupa []byte (s.secret)", "the key, a []byte for HS256 (s.secret)")], [("token dalam bentuk teks", "the token as text"), ("error kalau penandatanganan gagal", "an error if signing failed")])
S("jwt.WithExpirationRequired", "Opsi parser: token tanpa klaim exp ditolak, karena token seperti itu berlaku selamanya.",
  "A parser option: a token without an exp claim is rejected, because such a token would be valid forever.",
  results=[("opsi untuk ParseWithClaims", "an option for ParseWithClaims")])
S("jwt.WithValidMethods", "Opsi parser: hanya algoritma yang disebut yang diterima. Mencegah serangan ganti algoritma (misalnya alg: none).",
  "A parser option: only the listed algorithms are accepted. Stops algorithm-switch attacks (e.g. alg: none).",
  [("daftar algoritma, di sini []string{\"HS256\"}", "the algorithm list, here []string{\"HS256\"}")], [("opsi untuk ParseWithClaims", "an option for ParseWithClaims")])

# ---------------- log / slog ----------------
S("log.Fatal", "Mencetak pesan lalu menghentikan program dengan kode 1 (defer tidak dijalankan). fakepay memakainya kalau API tidak bisa dihubungi.",
  "Prints a message and stops the program with code 1 (defers do not run). fakepay uses it when the API cannot be reached.",
  [("nilai yang dicetak, di sini err", "the values to print, here err")])
S("log.Printf", "Menulis satu baris log berformat. Migration memakainya untuk setiap file yang dijalankan. Karena NewLogger memanggil slog.SetDefault, barisnya ikut keluar lewat slog.",
  "Writes one formatted log line. Migrations use it for every file that runs. Because NewLogger calls slog.SetDefault, the line goes out through slog too.",
  [LIB_FMT_PLAIN, LIB_FMT_ARGS])
S("slog.Default", "Logger bawaan saat ini (yang dipasang dengan slog.SetDefault). logging.From memakainya kalau context tidak membawa logger.",
  "The current default logger (the one installed with slog.SetDefault). logging.From falls back to it when the context carries no logger.",
  results=[("logger bawaan", "the default logger")])
S("slog.Error", "Menulis satu baris log ERROR lewat logger bawaan. Dipakai di main, saat shutdown gagal, dan saat expirer gagal.",
  "Writes one ERROR log line through the default logger. Used in main, when shutdown fails and when the expirer fails.", [LIB_MSG, LIB_KV])
S("slog.Handler", "Penulis di balik slog.Logger yang menentukan format: TextHandler (key=value) saat debug, JSONHandler saat release.",
  "The writer behind a slog.Logger that picks the format: TextHandler (key=value) in debug, JSONHandler in release.")
S("slog.Info", "Menulis satu baris log INFO lewat logger bawaan, misalnya \"listening\", \"shutting down\", dan \"expired bookings released\".",
  "Writes one INFO log line through the default logger, e.g. \"listening\", \"shutting down\" and \"expired bookings released\".", [LIB_MSG, LIB_KV])
S("slog.Logger", "Logger terstruktur: setiap baris berisi pesan dan pasangan key=value. NewLogger membuatnya; Logger middleware membuat salinan yang selalu membawa request_id.",
  "A structured logger: every line holds a message and key=value pairs. NewLogger builds it; the Logger middleware makes a copy that always carries the request_id.")
S("slog.Logger.Error", "Menulis baris log ERROR. Di sini untuk error 500, panic, dan database yang mati di /readyz; detailnya hanya di log, tidak dikirim ke client.",
  "Writes an ERROR log line. Here for 500 errors, panics and a database that is down in /readyz; the details stay in the log, never sent to the client.", [LIB_MSG, LIB_KV])
S("slog.Logger.Info", "Menulis baris log INFO. Logger middleware menulis satu baris \"request\" per request: method, path, status, dan latency.",
  "Writes an INFO log line. The Logger middleware writes one \"request\" line per request: method, path, status and latency.", [LIB_MSG, LIB_KV])
S("slog.Logger.Warn", "Menulis baris log WARN untuk masalah yang tidak menggagalkan request: cache Redis gagal, rate limit dilewati, Redis mati di /readyz, atau webhook ditolak.",
  "Writes a WARN log line for problems that do not fail the request: the Redis cache failed, the rate limit was skipped, Redis is down in /readyz, or a webhook was rejected.", [LIB_MSG, LIB_KV])
S("slog.Logger.With", "Logger baru yang selalu menambahkan pasangan key, value ini ke setiap baris. Logger middleware menambahkan request_id, jadi semua log satu request bisa dicari bersama.",
  "A new logger that adds these key, value pairs to every line. The Logger middleware adds request_id, so all logs of one request can be found together.",
  [("pasangan key, value, di sini \"request_id\", id", "key, value pairs, here \"request_id\", id")], [("logger baru", "the new logger")])
S("slog.New", "Membuat logger dari sebuah handler (yang menentukan format).", "Creates a logger from a handler (which picks the format).",
  [("handler, teks atau JSON", "the handler, text or JSON")], [("logger baru", "the new logger")])
S("slog.NewJSONHandler", "Handler yang menulis setiap baris log sebagai satu objek JSON. Dipakai saat server.mode = release, karena mudah diolah program pengumpul log.",
  "A handler that writes every log line as one JSON object. Used when server.mode = release, because log collectors can process it easily.",
  [("tujuan tulis, di sini os.Stdout", "where to write, here os.Stdout"), ("opsi; nil = level INFO ke atas", "options; nil = level INFO and up")], [("handler JSON", "the JSON handler")])
S("slog.NewTextHandler", "Handler yang menulis log sebagai teks key=value, mudah dibaca saat development (server.mode = debug).",
  "A handler that writes logs as key=value text, easy to read during development (server.mode = debug).",
  [("tujuan tulis, di sini os.Stdout", "where to write, here os.Stdout"), ("opsi; nil = level INFO ke atas", "options; nil = level INFO and up")], [("handler teks", "the text handler")])
S("slog.SetDefault", "Memasang logger sebagai logger bawaan: dipakai slog.Info, slog.Error, dan juga log.Printf.",
  "Installs a logger as the default: used by slog.Info, slog.Error and log.Printf too.", [("logger yang dipasang", "the logger to install")])

# ---------------- math / os / signal / syscall ----------------
S("math.Ceil", "Membulatkan ke atas. Header Retry-After harus bilangan bulat detik, jadi 0.3 detik menjadi 1.",
  "Rounds up. The Retry-After header must be whole seconds, so 0.3 s becomes 1.", [("angka yang dibulatkan", "the number to round")], [("hasil pembulatan ke atas", "the rounded-up value")])
S("os.Exit", "Menghentikan program dengan kode keluar; defer tidak dijalankan. Karena itu main memanggil cleanup() sendiri sebelum os.Exit(1) saat server gagal.",
  "Stops the program with an exit code; defers do not run. That is why main calls cleanup() itself before os.Exit(1) when the server fails.",
  [("kode keluar: 0 = berhasil, selain itu = gagal", "the exit code: 0 = success, anything else = failure")])
S("os.Getenv", "Membaca environment variable; string kosong kalau tidak ada. fakepay membaca APP_PAYMENT_WEBHOOK_SECRET; tes repository membaca APP_TEST_DATABASE_DSN.",
  "Reads an environment variable; an empty string if it is not set. fakepay reads APP_PAYMENT_WEBHOOK_SECRET; the repository tests read APP_TEST_DATABASE_DSN.",
  [("nama variabel", "the variable name")], [("isinya, atau string kosong", "its value, or an empty string")])
S("os.Interrupt", "Sinyal Ctrl+C dari terminal (SIGINT).", "The Ctrl+C signal from the terminal (SIGINT).")
S("os.Stdout", "Output standar (terminal). Semua log aplikasi ditulis ke sini; di production platform yang mengumpulkannya.",
  "Standard output (the terminal). All app logs are written here; in production the platform collects them.")
S("signal.NotifyContext", "Membuat context yang dibatalkan saat program menerima sinyal tertentu (Ctrl+C, SIGTERM). main meneruskannya ke App.Run untuk memicu graceful shutdown.",
  "Creates a context that is cancelled when the program gets one of the given signals (Ctrl+C, SIGTERM). main passes it to App.Run to trigger graceful shutdown.",
  [("context induk", "the parent context"), ("sinyal yang ditunggu", "the signals to watch")],
  [("context yang selesai saat sinyal datang", "a context that is done when a signal arrives"), ("fungsi untuk berhenti mendengarkan sinyal; panggil dengan defer", "a func to stop listening; call it with defer")])
S("syscall.SIGTERM", "Sinyal berhenti yang dikirim Docker, Kubernetes, atau systemd saat mematikan aplikasi.",
  "The stop signal Docker, Kubernetes or systemd send when shutting an app down.")

# ---------------- redis ----------------
S("redis.Client", "Client Redis dengan pool koneksi, aman dipakai banyak goroutine. Dipakai untuk cache event, rate limit, dan cek /readyz.",
  "A Redis client with a connection pool, safe to share between goroutines. Used for the event cache, the rate limit and the /readyz check.")
S("redis.Client.Close", "Menutup semua koneksi ke Redis. Dipanggil saat ping awal gagal dan oleh cleanup saat aplikasi berhenti.",
  "Closes every connection to Redis. Called when the first ping fails and by the cleanup func when the app stops.", results=[LIB_ERR_NIL])
S("redis.NewClient", "Membuat client Redis. Belum terhubung; koneksi dibuka saat perintah pertama, karena itu NewRedis langsung mengirim Ping.",
  "Creates a Redis client. It does not connect yet; the first command opens a connection, which is why NewRedis sends a Ping right away.",
  [("pengaturan: alamat dan batas waktu", "the settings: address and time limits")], [("client baru", "the new client")])
S("redis.Nil", "Error khusus GET saat key tidak ada. Itu normal (cache MISS), bukan kegagalan, jadi EventCache.Get tidak mencatatnya di log.",
  "The special GET error when the key does not exist. It is normal (a cache MISS), not a failure, so EventCache.Get does not log it.")
S("redis.Options", "Pengaturan client Redis. Di sini alamat dan batas waktu pendek: cache hanya mempercepat, jadi lebih baik cepat menyerah lalu ke database.",
  "Redis client settings. Here the address and short time limits: the cache only speeds things up, so it is better to give up fast and use the database.")
S("redis.Options.Addr", "Alamat Redis host:port dari redis.addr, misalnya localhost:6379.", "The Redis address host:port from redis.addr, e.g. localhost:6379.")
S("redis.Options.DialTimeout", "Batas waktu membuka koneksi ke Redis (di sini 1 detik).", "The time limit for opening a connection to Redis (here 1 second).")
S("redis.Options.ReadTimeout", "Batas waktu menunggu jawaban Redis (di sini 200ms).", "The time limit for waiting for Redis's answer (here 200ms).")
S("redis.Options.WriteTimeout", "Batas waktu mengirim perintah ke Redis (di sini 200ms).", "The time limit for sending a command to Redis (here 200ms).")
S("redis.StringCmd.Bytes", "Hasil GET dalam bentuk byte. Kalau key tidak ada, errornya redis.Nil.",
  "The GET result as bytes. If the key does not exist, the error is redis.Nil.",
  results=[("isi key (JSON event)", "the key's value (the event JSON)"), ("error; redis.Nil kalau key tidak ada", "an error; redis.Nil if the key does not exist")])
S("redis.baseCmd.Err", "Error dari perintah Redis, tanpa membaca nilainya. Dipakai untuk Ping, Set, dan Del.",
  "The Redis command's error, without reading its value. Used for Ping, Set and Del.", results=[LIB_ERR_NIL])
S("redis.cmdable.Del", "DEL: menghapus key. EventCache.Forget memakainya setiap kali sold atau isi event berubah, supaya cache tidak menampilkan angka lama.",
  "DEL: deletes keys. EventCache.Forget uses it whenever sold or the event's content changes, so the cache does not show old numbers.",
  [LIB_CTX, ("key yang dihapus", "the keys to delete")], [("perintah; errornya dibaca dengan .Err()", "the command; read its error with .Err()")])
S("redis.cmdable.Get", "GET: membaca isi sebuah key. EventCache.Get memakainya untuk detail event.",
  "GET: reads a key's value. EventCache.Get uses it for event details.",
  [LIB_CTX, ("key, misalnya booking:event:v1:7", "the key, e.g. booking:event:v1:7")], [("perintah; baca hasilnya dengan .Bytes()", "the command; read its result with .Bytes()")])
S("redis.cmdable.Ping", "PING: memastikan Redis hidup. NewRedis memakainya saat startup, /readyz memakainya setiap kali dicek.",
  "PING: checks that Redis is alive. NewRedis uses it at startup, /readyz on every check.",
  [("context dengan batas waktu", "a context with a time limit")], [("perintah; errornya dibaca dengan .Err()", "the command; read its error with .Err()")])
S("redis.cmdable.Set", "SET: menyimpan nilai dengan masa berlaku. EventCache.Set menyimpan JSON event selama cache.event_ttl (5 detik).",
  "SET: stores a value with an expiry. EventCache.Set stores the event JSON for cache.event_ttl (5 seconds).",
  [LIB_CTX, ("key, misalnya booking:event:v1:7", "the key, e.g. booking:event:v1:7"), ("nilai, di sini byte JSON", "the value, here JSON bytes"), ("masa berlaku; setelah itu Redis menghapusnya", "the expiry; after it Redis deletes the key")],
  [("perintah; errornya dibaca dengan .Err()", "the command; read its error with .Err()")])

# ---------------- redis_rate ----------------
S("redis_rate.Limiter", "Rate limiter yang menyimpan hitungannya di Redis, jadi batasnya tetap benar walaupun API berjalan di beberapa server.",
  "A rate limiter that keeps its counters in Redis, so the limit holds even when the API runs on several servers.")
S("redis_rate.Limiter.Allow", "Meminta izin untuk satu request. Hitungannya disimpan di Redis per key (redis_rate menambah awalan \"rate:\").",
  "Asks permission for one request. The count is kept in Redis per key (redis_rate adds the prefix \"rate:\").",
  [LIB_CTX, ("key penghitung per user, misalnya booking:book:user:7", "the counter key per user, e.g. booking:book:user:7"), ("aturan batasnya", "the limit rule")],
  [("hasil: Allowed (0 = ditolak), Remaining, RetryAfter", "the result: Allowed (0 = denied), Remaining, RetryAfter"), ("error kalau Redis gagal; request tetap dilayani", "an error if Redis fails; the request is still served")])
S("redis_rate.NewLimiter", "Membuat rate limiter dari client Redis.", "Creates a rate limiter from a Redis client.",
  [("client Redis (tipenya interface yang tidak diekspor, karena itu dibungkus platform.NewLimiter)", "the Redis client (its type is an unexported interface, which is why platform.NewLimiter wraps it)")], [("limiter baru", "the new limiter")])
S("redis_rate.PerMinute", "Membuat aturan N request per menit. Boleh N sekaligus, lalu jatahnya terisi lagi sedikit demi sedikit (untuk 10 per menit: satu tiap 6 detik).",
  "Builds a rule of N requests per minute. N may come at once, then the allowance refills little by little (for 10 per minute: one every 6 seconds).",
  [("jumlah request per menit, dari rate.book_per_minute", "requests per minute, from rate.book_per_minute")], [("aturan limit", "the limit rule")])
S("redis_rate.Result.Allowed", "Berapa request yang diizinkan; 0 berarti ditolak dan dijawab 429.", "How many requests were allowed; 0 means denied and answered with 429.")
S("redis_rate.Result.Remaining", "Sisa jatah request saat ini; dikirim di header X-RateLimit-Remaining.", "Requests left right now; sent in the X-RateLimit-Remaining header.")
S("redis_rate.Result.RetryAfter", "Berapa lama harus menunggu sebelum boleh mencoba lagi; dipakai untuk header Retry-After.",
  "How long to wait before trying again; used for the Retry-After header.")

# ---------------- reflect / regexp ----------------
S("reflect.StructField", "Keterangan satu field struct (nama, tipe, tag). Inilah yang diterima fungsi nama field di JSONFieldNames.",
  "Describes one struct field (name, type, tag). It is what the field-name func in JSONFieldNames receives.")
S("reflect.StructField.Tag", "Tag field, misalnya `json:\"seats\" binding:\"required,min=1\"`.", "The field's tag, e.g. `json:\"seats\" binding:\"required,min=1\"`.")
S("reflect.StructTag.Get", "Mengambil isi satu tag dari field struct, misalnya \"starts_at\" dari `json:\"starts_at\"`.",
  "Reads one tag of a struct field, e.g. \"starts_at\" from `json:\"starts_at\"`.",
  [("nama tag, di sini \"json\"", "the tag name, here \"json\"")], [("isi tag, atau string kosong", "the tag value, or an empty string")])
S("regexp.MustCompile", "Menyiapkan regular expression; panic kalau polanya salah, jadi kesalahan terlihat saat program start. Di sini validID: ID request hanya huruf, angka, _ dan -, 1 sampai 64 karakter.",
  "Prepares a regular expression; it panics if the pattern is wrong, so the mistake shows at program start. Here validID: request IDs may only hold letters, digits, _ and -, 1 to 64 characters.",
  [("pola regular expression", "the regular expression pattern")], [("regexp siap pakai", "the ready regexp")])
S("regexp.Regexp.MatchString", "Mengecek apakah teks cocok dengan pola. RequestID memakai X-Request-ID dari client hanya kalau cocok, supaya teks aneh tidak masuk ke log.",
  "Checks whether text matches the pattern. RequestID only uses the client's X-Request-ID if it matches, so odd text never gets into the log.",
  [("teks yang dicek", "the text to check")], [("true kalau cocok", "true if it matches")])

# ---------------- slices ----------------
S("slices.Contains", "true kalau v ada di dalam slice s. CanMove dan CanMovePayment memakainya untuk mengecek state machine: status akhir tidak punya daftar, jadi hasilnya selalu false.",
  "true if v is in the slice s. CanMove and CanMovePayment use it to check the state machine: final statuses have no list, so the answer is always false.",
  [("slice yang dicari, di sini daftar status tujuan", "the slice to search, here the list of target statuses"), ("nilai yang dicari", "the value to look for")], [("true kalau ada", "true if found")])
S("slices.Max", "Nilai terbesar di slice. Book memakainya untuk nomor kursi terbesar, yang tidak boleh melebihi quota. Panic kalau slice kosong, tapi binding min=1 memastikan minimal satu kursi.",
  "The largest value in a slice. Book uses it for the highest seat number, which must not exceed the quota. It panics on an empty slice, but binding min=1 guarantees at least one seat.",
  [("slice angka, di sini nomor kursi", "a slice of numbers, here the seat numbers")], [("nilai terbesar", "the largest value")])

# ---------------- database/sql ----------------
S("sql.DB", "Pool koneksi database dari database/sql. GORM memakainya di dalam; goose dan /readyz memakainya langsung.",
  "A pool of database connections from database/sql. GORM uses it inside; goose and /readyz use it directly.")
S("sql.DB.Close", "Menutup pool koneksi database. Dipanggil oleh cleanup saat aplikasi berhenti (dan oleh t.Cleanup di tes).",
  "Closes the database connection pool. Called by the cleanup func when the app stops (and by t.Cleanup in the tests).", results=[LIB_ERR_NIL])
S("sql.DB.PingContext", "Memastikan database bisa dihubungi, dengan batas waktu dari ctx. /readyz menjawab 503 kalau gagal.",
  "Makes sure the database is reachable, with the time limit from ctx. /readyz answers 503 if it fails.",
  [("context dengan batas waktu 1 detik", "a context with a 1-second limit")], [LIB_ERR_NIL])
S("sql.DB.SetMaxOpenConns", "Jumlah koneksi terbanyak yang boleh terbuka sekaligus. Di aplikasi dari database.max_open_conns; di test repository 20, supaya 100 goroutine tidak membuka 100 koneksi. Yang berikutnya menunggu koneksi kosong.",
  "The most connections that may be open at once. In the app it comes from database.max_open_conns; in the repository test it is 20, so 100 goroutines do not open 100 connections. Anything more waits for a free connection.",
  [("jumlah koneksi maksimum", "the maximum number of connections")])

# ---------------- strconv / strings ----------------
S("strconv.FormatInt", "Mengubah int64 menjadi teks dalam basis tertentu. Dipakai untuk klaim sub JWT (id user) dan timestamp webhook (detik Unix).",
  "Turns an int64 into text in a given base. Used for the JWT sub claim (the user id) and the webhook timestamp (Unix seconds).",
  [("angkanya", "the number"), ("basis, di sini 10", "the base, here 10")], [("angka dalam bentuk teks", "the number as text")])
S("strconv.Itoa", "Mengubah int menjadi string. Nilai header harus string: X-RateLimit-Remaining dan Retry-After.",
  "Turns an int into a string. Header values must be strings: X-RateLimit-Remaining and Retry-After.",
  [("angkanya", "the number")], [("angka dalam bentuk string", "the number as a string")])
S("strconv.ParseInt", "Mengubah teks menjadi int64; gagal kalau teksnya bukan angka, misalnya \"abc\". Dipakai untuk :id di path, timestamp webhook, dan klaim sub token.",
  "Turns text into an int64; it fails if the text is not a number, e.g. \"abc\". Used for :id in the path, the webhook timestamp and the token's sub claim.",
  [("teks angka", "the number text"), ("basis, di sini 10", "the base, here 10"), ("ukuran bit, di sini 64", "the bit size, here 64")],
  [("angkanya", "the number"), ("error kalau bukan angka atau terlalu besar", "an error if it is not a number or too big")])
S("strings.CutPrefix", "Membuang awalan kalau ada. RequireLogin mengambil token dari \"Bearer <token>\"; found = false kalau awalannya tidak ada.",
  "Removes a prefix if present. RequireLogin takes the token out of \"Bearer <token>\"; found = false if the prefix is missing.",
  [("teks asal, di sini header Authorization", "the source text, here the Authorization header"), ("awalan, di sini \"Bearer \"", "the prefix, here \"Bearer \"")],
  [("sisa teks setelah awalan", "the text after the prefix"), ("true kalau awalannya ada", "true if the prefix was there")])
S("strings.NewReader", "Membuat pembaca dari string. fakepay memakainya sebagai body request webhook.",
  "Creates a reader from a string. fakepay uses it as the webhook request body.",
  [("isi teks", "the text")], [("pembaca", "the reader")])
S("strings.NewReplacer", "Membuat pengganti teks. Di config, titik diganti garis bawah supaya server.addr dibaca dari APP_SERVER_ADDR.",
  "Builds a text replacer. In config, dots become underscores so server.addr is read from APP_SERVER_ADDR.",
  [("pasangan lama, baru: \".\", \"_\"", "old, new pairs: \".\", \"_\"")], [("replacer siap pakai", "the replacer")])
S("strings.SplitN", "Memecah teks menjadi paling banyak n bagian. JSONFieldNames mengambil bagian pertama, jadi \"seats,omitempty\" menjadi \"seats\".",
  "Splits text into at most n pieces. JSONFieldNames takes the first piece, so \"seats,omitempty\" becomes \"seats\".",
  [("teks asal", "the source text"), ("pemisah, di sini \",\"", "the separator, here \",\""), ("jumlah bagian maksimum, di sini 2", "the maximum pieces, here 2")], [("bagian-bagiannya", "the pieces")])
S("strings.ToLower", "Mengubah ke huruf kecil. Email disimpan dan dicari dalam huruf kecil, supaya Ani@x.com dan ani@x.com dianggap sama.",
  "Lower-cases a string. Emails are stored and looked up in lower case, so Ani@x.com and ani@x.com count as the same.",
  [("string asal", "the source string")], [("versi huruf kecil", "the lower-case version")])
S("strings.TrimSpace", "Membuang spasi di awal dan akhir string. Dipakai untuk email dan nama event.", "Removes spaces at both ends of a string. Used for emails and event names.",
  [("string asal", "the source string")], [("string tanpa spasi di ujung", "the trimmed string")])

# ---------------- sync ----------------
S("sync.Mutex", "Kunci supaya hanya satu goroutine yang mengubah data pada satu waktu. TestBookConcurrent memakainya untuk penghitung ok dan rejected dari 100 goroutine.",
  "A lock so only one goroutine changes data at a time. TestBookConcurrent uses it for the ok and rejected counters of 100 goroutines.")
S("sync.Mutex.Lock", "Mengambil kunci; goroutine lain yang memanggil Lock menunggu sampai Unlock.", "Takes the lock; other goroutines that call Lock wait until Unlock.")
S("sync.Mutex.Unlock", "Melepas kunci. Di tes dipanggil dengan defer setelah Lock.", "Releases the lock. In the test it is called with defer right after Lock.")
S("sync.WaitGroup", "Penghitung goroutine: Wait menunggu sampai semua goroutine yang dijalankan dengan Go selesai. App.Run memakainya untuk worker expirer, tes untuk 100 request bersamaan.",
  "A goroutine counter: Wait blocks until every goroutine started with Go has finished. App.Run uses it for the expirer worker, the test for 100 simultaneous requests.")
S("sync.WaitGroup.Go", "Menjalankan f di goroutine baru dan menghitungnya (Go 1.25+).", "Runs f in a new goroutine and counts it (Go 1.25+).",
  [("fungsi yang dijalankan", "the func to run")])
S("sync.WaitGroup.Wait", "Menunggu sampai semua goroutine selesai. App.Run menunggu worker expirer berhenti sebelum keluar.",
  "Waits until every goroutine has finished. App.Run waits for the expirer worker to stop before returning.")

# ---------------- testing ----------------
S("testing.T", "Objek tes: untuk melaporkan kegagalan, melewati tes, dan membuat subtest.", "The test object: used to report failures, skip tests and make subtests.")
S("testing.T.Run", "Menjalankan subtest bernama, jadi setiap baris tabel tes muncul sendiri di output go test.",
  "Runs a named subtest, so every table row shows up separately in the go test output.",
  [("nama subtest, misalnya \"too old\"", "the subtest name, e.g. \"too old\""), ("fungsi subtest", "the subtest func")], [("true kalau subtest lulus", "true if the subtest passed")])
S("testing.common.Cleanup", "Mendaftarkan fungsi yang dijalankan setelah tes selesai. testDB memakainya untuk menutup pool database.",
  "Registers a func to run after the test finishes. testDB uses it to close the database pool.",
  [("fungsi pembersih", "the cleanup func")])
S("testing.common.Errorf", "Mencatat kegagalan berformat dan tes tetap lanjut.", "Records a formatted failure and keeps going.",
  [("teks format", "the format text"), ("nilai untuk format", "values for the format")])
S("testing.common.Fatal", "Mencatat kegagalan dan langsung menghentikan tes ini.", "Records a failure and stops this test.",
  [("nilai yang dicetak, biasanya err", "the values to print, usually err")])
S("testing.common.Fatalf", "Mencatat kegagalan berformat dan langsung menghentikan tes ini.", "Records a formatted failure and stops this test.",
  [("teks format", "the format text"), ("nilai untuk format", "values for the format")])
S("testing.common.Helper", "Menandai fungsi sebagai pembantu tes, jadi baris yang dilaporkan saat gagal adalah baris pemanggilnya, bukan baris di dalam testDB atau newEvent.",
  "Marks the func as a test helper, so a failure reports the caller's line, not a line inside testDB or newEvent.")
S("testing.common.Name", "Nama tes yang sedang berjalan, misalnya TestBookConcurrent. newEvent memakainya sebagai nama event, jadi data tiap tes mudah dikenali.",
  "The name of the running test, e.g. TestBookConcurrent. newEvent uses it as the event name, so each test's data is easy to recognise.",
  results=[("nama tes", "the test name")])
S("testing.common.Skip", "Melewati tes (SKIP) dan menghentikannya. Tes repository dilewati kalau APP_TEST_DATABASE_DSN tidak diisi, jadi go test ./... tetap jalan tanpa database.",
  "Skips the test (SKIP) and stops it. The repository tests are skipped when APP_TEST_DATABASE_DSN is not set, so go test ./... still runs without a database.",
  [("alasan yang dicetak", "the reason to print")])

# ---------------- time ----------------
S("time.Duration", "Lama waktu dalam nanodetik. Viper membaca teks seperti \"10m\" atau \"5s\" dari config langsung menjadi Duration, misalnya hold_ttl, token_ttl, dan event_ttl.",
  "A length of time in nanoseconds. Viper reads text such as \"10m\" or \"5s\" from config straight into a Duration, e.g. hold_ttl, token_ttl and event_ttl.")
S("time.Duration.Seconds", "Lama waktu dalam detik (desimal).", "The duration in seconds (fractional).", results=[("jumlah detik", "the number of seconds")])
S("time.Hour", "Satu jam. Tes membuat event yang mulai 24 jam lagi.", "One hour. The tests make an event that starts in 24 hours.")
S("time.Millisecond", "Satu milidetik; 200 * time.Millisecond = 200ms.", "One millisecond; 200 * time.Millisecond = 200ms.")
S("time.Minute", "Satu menit. Dipakai di tes, misalnya toleransi webhook 5 menit dan webhook yang 6 menit terlalu tua.",
  "One minute. Used in the tests, e.g. a 5-minute webhook tolerance and a webhook that is 6 minutes too old.")
S("time.NewTicker", "Membuat ticker yang mengirim waktu ke channel C setiap d. Expirer memakainya untuk bekerja setiap booking.expire_every (30 detik). d harus lebih dari 0, karena itu config mewajibkan minimal 1 detik.",
  "Creates a ticker that sends the time on channel C every d. The Expirer uses it to work every booking.expire_every (30 seconds). d must be more than 0, which is why config requires at least 1 second.",
  [("jarak antar tik", "the time between ticks")], [("ticker; hentikan dengan Stop", "the ticker; stop it with Stop")])
S("time.Now", "Waktu saat ini.", "The current time.", results=[("waktu sekarang", "the current time")])
S("time.Second", "Satu detik. 10*time.Second berarti sepuluh detik.", "One second. 10*time.Second means ten seconds.")
S("time.Since", "Berapa lama sejak waktu tertentu. Logger memakainya untuk mengukur latency setiap request.",
  "How long since a given time. Logger uses it to measure each request's latency.",
  [("waktu mulai", "the start time")], [("lama waktu yang sudah lewat", "the time elapsed")])
S("time.Ticker.C", "Channel tempat ticker mengirim waktu setiap tik. Expirer menunggunya di select.", "The channel the ticker sends the time on at every tick. The Expirer waits on it in a select.")
S("time.Ticker.Stop", "Menghentikan ticker; tidak ada tik lagi. Expirer memanggilnya dengan defer saat berhenti.",
  "Stops the ticker; no more ticks. The Expirer calls it with defer when it stops.")
S("time.Time", "Satu titik waktu (tanggal dan jam), misalnya StartsAt event dan ExpiresAt booking.",
  "One point in time (date and time), e.g. an event's StartsAt and a booking's ExpiresAt.")
S("time.Time.Add", "Menambah lama waktu ke sebuah waktu. Dipakai untuk batas bayar booking (sekarang + hold_ttl) dan kedaluwarsa token; dengan nilai minus, untuk waktu di masa lalu.",
  "Adds a duration to a time. Used for a booking's payment deadline (now + hold_ttl) and the token expiry; with a negative value, for a time in the past.",
  [("lama waktu yang ditambahkan", "the duration to add")], [("waktu baru", "the new time")])
S("time.Time.After", "true kalau waktu ini sesudah u. Pay memakainya: kalau sekarang sudah lewat ExpiresAt, booking tidak bisa dibayar (ErrNotPayable, 409).",
  "true if this time is after u. Pay uses it: if now is past ExpiresAt, the booking cannot be paid (ErrNotPayable, 409).",
  [("waktu pembanding", "the time to compare with")], [("true kalau sesudah u", "true if after u")])
S("time.Time.Sub", "Selisih dua waktu. Verify menghitung umur webhook; yang lebih tua (atau lebih jauh di masa depan) dari toleransi ditolak.",
  "The difference between two times. Verify computes the webhook's age; anything older (or further in the future) than the tolerance is rejected.",
  [("waktu yang dikurangkan", "the time to subtract")], [("selisihnya", "the difference")])
S("time.Time.Unix", "Waktu sebagai detik sejak 1 Januari 1970 UTC. Dipakai untuk timestamp webhook.",
  "The time as seconds since 1 January 1970 UTC. Used for the webhook timestamp.", results=[("detik", "the seconds")])
S("time.Unix", "Membuat time.Time dari detik Unix. Verify mengubah timestamp webhook kembali menjadi waktu.",
  "Builds a time.Time from Unix seconds. Verify turns the webhook timestamp back into a time.",
  [("detik sejak 1970", "seconds since 1970"), ("nanodetik tambahan, di sini 0", "extra nanoseconds, here 0")], [("waktunya", "the time")])

# ---------------- viper ----------------
S("viper.New", "Membuat Viper baru (bukan yang global).", "Creates a new Viper instance (not the global one).", results=[("Viper baru", "the new Viper")])
S("viper.Viper.AutomaticEnv", "Setiap key juga dicari di environment variable. Dengan awalan APP, server.addr bisa ditimpa APP_SERVER_ADDR; secret di production diisi lewat env ini.",
  "Every key is also looked up in environment variables. With the APP prefix, server.addr can be overridden by APP_SERVER_ADDR; production secrets are set this way.")
S("viper.Viper.ReadInConfig", "Membaca file config yang sudah dipilih.", "Reads the chosen config file.",
  results=[("error kalau file tidak ada atau YAML-nya rusak", "an error if the file is missing or its YAML is broken")])
S("viper.Viper.SetConfigFile", "Menentukan path file config secara langsung, di sini config.yaml.", "Sets the config file path directly, here config.yaml.",
  [("path file", "the file path")])
S("viper.Viper.SetEnvKeyReplacer", "Mengganti nama key sebelum dicari di env: titik menjadi garis bawah.",
  "Rewrites key names before the env lookup: dots become underscores.", [("replacer, dari strings.NewReplacer", "the replacer, from strings.NewReplacer")])
S("viper.Viper.SetEnvPrefix", "Awalan nama env: APP menjadi APP_....", "Prefix for env var names: APP gives APP_....", [("awalan, di sini \"APP\"", "the prefix, here \"APP\"")])
S("viper.Viper.Unmarshal", "Mengisi struct Config dari semua config yang sudah dibaca, memakai tag mapstructure. Teks seperti \"10m\" otomatis menjadi time.Duration.",
  "Fills the Config struct from all loaded config, using mapstructure tags. Text such as \"10m\" becomes a time.Duration automatically.",
  [("pointer ke struct tujuan, di sini &cfg", "pointer to the target struct, here &cfg"), ("opsi decoder (tidak dipakai)", "decoder options (not used)")], [LIB_ERR_NIL])

# ---------------- wire ----------------
S("wire.Bind", "Memberi tahu Wire: kalau ada yang minta interface ini, berikan tipe konkret itu. Di sini setiap repository interface diisi struct GORM-nya, misalnya EventRepository dengan *EventGorm.",
  "Tells Wire: when something asks for this interface, give it that concrete type. Here each repository interface is filled by its GORM struct, e.g. EventRepository by *EventGorm.",
  [("pointer ke interface, misalnya new(repository.EventRepository)", "pointer to the interface, e.g. new(repository.EventRepository)"), ("pointer ke tipe konkret, misalnya new(*repository.EventGorm)", "pointer to the concrete type, e.g. new(*repository.EventGorm)")],
  [("penanda untuk Wire", "a marker for Wire")])
S("wire.Build", "Penanda di fungsi injector: daftar provider yang harus dirakit Wire. Tidak pernah benar-benar dijalankan; perintah wire membacanya lalu menulis wire_gen.go.",
  "Marker in an injector func: the providers Wire should assemble. It never really runs; the wire command reads it and writes wire_gen.go.",
  [("provider, Bind, dan FieldsOf", "providers, Binds and FieldsOfs")], [("pesan \"implementation not generated, run wire\"", "the message \"implementation not generated, run wire\"")])
S("wire.FieldsOf", "Menjadikan field struct sebagai provider. Di sini Config dipecah menjadi ServerConfig, DatabaseConfig, dll., jadi setiap provider hanya menerima bagian config yang ia perlu.",
  "Turns struct fields into providers. Here Config is split into ServerConfig, DatabaseConfig, etc., so each provider only gets the part of the config it needs.",
  [("pointer ke tipe struct, di sini new(*config.Config)", "pointer to the struct type, here new(*config.Config)"), ("nama field yang dipakai", "the field names to use")], [("penanda untuk Wire", "a marker for Wire")])

# ---------------- package names ----------------
LIB_PKG = {
    "context": ("batas waktu, pembatalan, dan nilai per request antar fungsi", "deadlines, cancellation and per-request values across functions"),
    "crypto/hmac": ("HMAC, untuk tanda tangan webhook pembayaran", "HMAC, for the payment webhook signature"),
    "crypto/rand": ("angka dan teks acak yang aman, untuk ID request", "secure random numbers and text, for request IDs"),
    "crypto/sha256": ("hash SHA-256", "SHA-256 hashing"),
    "database/sql": ("koneksi database standar Go (dipakai GORM dan goose)", "Go's standard database connections (used by GORM and goose)"),
    "embed": ("memasukkan file ke dalam program saat build (//go:embed)", "building files into the program (//go:embed)"),
    "encoding/hex": ("mengubah byte menjadi teks hex", "turning bytes into hex text"),
    "encoding/json": ("mengubah nilai Go ke JSON dan sebaliknya", "turning Go values into JSON and back"),
    "errors": ("membuat dan memeriksa error (New, Is, As, Join)", "creating and inspecting errors (New, Is, As, Join)"),
    "flag": ("membaca flag command line, misalnya -payment 1", "reading command-line flags such as -payment 1"),
    "fmt": ("format teks (Sprintf, Errorf, Printf)", "formatting text (Sprintf, Errorf, Printf)"),
    "io": ("dasar baca/tulis data (ReadAll, LimitReader)", "basic reading/writing (ReadAll, LimitReader)"),
    "log": ("log sederhana (Printf, Fatal)", "simple logging (Printf, Fatal)"),
    "log/slog": ("log terstruktur (key=value atau JSON)", "structured logging (key=value or JSON)"),
    "math": ("fungsi matematika", "math functions"),
    "net/http": ("server dan client HTTP, kode status", "HTTP server and client, status codes"),
    "os": ("akses sistem operasi: environment variable, sinyal, output, exit", "operating system access: environment variables, signals, output, exit"),
    "os/signal": ("menangkap sinyal seperti Ctrl+C", "catching signals such as Ctrl+C"),
    "reflect": ("membaca tipe dan tag struct saat program berjalan", "reading types and struct tags at run time"),
    "regexp": ("regular expression untuk mencocokkan pola teks", "regular expressions for matching text patterns"),
    "slices": ("fungsi bantu untuk slice (Contains, Max)", "slice helpers (Contains, Max)"),
    "strconv": ("mengubah angka ke teks dan sebaliknya", "converting numbers to text and back"),
    "strings": ("mengolah string", "string helpers"),
    "sync": ("WaitGroup dan Mutex untuk goroutine", "WaitGroup and Mutex for goroutines"),
    "syscall": ("konstanta sistem operasi tingkat rendah, misalnya SIGTERM", "low-level OS constants such as SIGTERM"),
    "testing": ("menulis test untuk go test", "writing tests for go test"),
    "time": ("waktu dan durasi", "time and durations"),
    "github.com/gin-gonic/gin": ("framework HTTP Gin: router, Context, middleware", "the Gin HTTP framework: router, Context, middleware"),
    "github.com/gin-gonic/gin/binding": ("binding dan validasi request di Gin", "Gin's request binding and validation"),
    "github.com/go-playground/validator/v10": ("validasi struct lewat tag (dipakai Gin)", "struct validation via tags (used by Gin)"),
    "github.com/go-redis/redis_rate/v10": ("rate limit berbasis Redis", "Redis-backed rate limiting"),
    "github.com/golang-jwt/jwt/v5": ("membuat dan memverifikasi JSON Web Token", "creating and verifying JSON Web Tokens"),
    "github.com/google/wire": ("dependency injection lewat generate kode", "dependency injection by code generation"),
    "github.com/pressly/goose/v3": ("migration database dari file SQL", "database migrations from SQL files"),
    "github.com/pressly/goose/v3/lock": ("kunci supaya migration tidak jalan bersamaan", "locks so migrations do not run at the same time"),
    "github.com/redis/go-redis/v9": ("client Redis resmi untuk Go", "the official Redis client for Go"),
    "github.com/spf13/viper": ("membaca config dari file dan environment variable", "reading config from files and environment variables"),
    "golang.org/x/crypto/bcrypt": ("hash password dengan bcrypt", "password hashing with bcrypt"),
    "gorm.io/driver/postgres": ("driver PostgreSQL untuk GORM", "the PostgreSQL driver for GORM"),
    "gorm.io/gorm": ("ORM GORM: query database lewat struct Go", "the GORM ORM: database queries through Go structs"),
    "gorm.io/gorm/clause": ("klausa SQL untuk GORM: FOR UPDATE, ON CONFLICT, RETURNING", "SQL clauses for GORM: FOR UPDATE, ON CONFLICT, RETURNING"),
    "gorm.io/gorm/logger": ("logger query GORM", "GORM's query logger"),
}
for _path, (_id, _en) in LIB_PKG.items():
    _std = "." not in _path.split("/")[0]
    S("pkg:" + _path, ("Package standar Go: " if _std else "Library: ") + _id + ".",
      ("Go standard library: " if _std else "Library: ") + _en + ".")


# ======================= this project (module booking) =======================
# Words for this project's own symbols (module booking). Exec'd at the end of scripts/symbols/text_booking.py.
# Each text was written from the code in examples/booking-project; HTTP answers come from
# internal/middleware/errors.go (known) and the handlers.

OWN_CTX = ("context dari request: kalau client memutus koneksi atau waktu habis, query ikut dibatalkan",
           "the request's context: if the client disconnects or time runs out, the query is cancelled too")
OWN_ERR = ("nil kalau berhasil, atau error yang menjelaskan kegagalannya", "nil on success, or an error describing what failed")
OWN_DBERR = ("error database", "a database error")
OWN_C = ("context Gin untuk request ini: dipakai untuk membaca request dan menulis response",
         "the Gin context of this request: used to read the request and write the response")
OWN_T = ("objek test", "the test object")
OWN_GDB = ("koneksi GORM ke PostgreSQL", "the GORM handle for PostgreSQL")
OWN_TX = ("transaksi yang sedang berjalan (tx dari Transaction)", "the running transaction (tx from Transaction)")
OWN_HF = ("middleware siap dipasang di router atau route", "the middleware, ready to attach to the router or a route")
OWN_R = ("router Gin tempat route didaftarkan", "the Gin router the routes are registered on")
OWN_AUTH = ("middleware RequireLogin: route di belakangnya hanya untuk user yang login", "the RequireLogin middleware: the route behind it is only for logged-in users")
OWN_UID = ("id user yang login (dari middleware.UserID)", "the logged-in user's id (from middleware.UserID)")
OWN_EID = ("id event", "the event id")
OWN_BID = ("id booking", "the booking id")
OWN_KEY = ("isi header Idempotency-Key", "the value of the Idempotency-Key header")
OWN_CACHE = ("cache event di Redis, untuk menghapus salinan event saat sold berubah",
             "the event cache in Redis, to drop an event's copy when sold changes")
OWN_BOOKCFG = ("bagian booking dari config", "the booking section of the config")

# ---------------- programs ----------------
S("api.main", "Titik awal server API: baca config.yaml (dan env APP_*), rakit aplikasi dengan Wire, lalu jalankan server HTTP dan worker sampai Ctrl+C / SIGTERM. "
  "Kalau ada yang gagal, error ditulis ke log dan program keluar dengan kode 1; cleanup dipanggil dulu, karena defer tidak jalan saat os.Exit.",
  "The entry point of the API server: read config.yaml (and the APP_* env), assemble the app with Wire, then run the HTTP server and the worker until Ctrl+C / SIGTERM. "
  "If something fails, the error is logged and the program exits with code 1; cleanup is called first, because defer does not run on os.Exit.")
S("fakepay.main", "Payment gateway palsu untuk mencoba webhook: membuat body {\"payment_id\", \"status\"}, menandatanganinya dengan payment.Sign dan secret dari env APP_PAYMENT_WEBHOOK_SECRET, "
  "lalu mengirimnya ke POST /webhooks/payments dan mencetak jawabannya. Flag -age membuat timestamp seolah-olah lama, untuk mencoba penolakan webhook basi.",
  "A fake payment gateway for trying the webhook: it builds the body {\"payment_id\", \"status\"}, signs it with payment.Sign and the secret from the APP_PAYMENT_WEBHOOK_SECRET env, "
  "then sends it to POST /webhooks/payments and prints the answer. The -age flag makes the timestamp look old, to try the rejection of stale webhooks.")

# ---------------- apperror ----------------
S("apperror.AppError", "Error yang sudah membawa jawabannya sendiri: status HTTP, code, dan pesan untuk client. Dipakai untuk kesalahan di sisi HTTP: id bukan angka, header Idempotency-Key hilang, "
  "token tidak valid, tanda tangan webhook salah, rate limit. ErrorHandler mengirim status dan pesannya apa adanya.",
  "An error that carries its own answer: the HTTP status, a code and a message for the client. Used for mistakes on the HTTP side: an id that is not a number, a missing Idempotency-Key header, "
  "an invalid token, a wrong webhook signature, the rate limit. ErrorHandler sends its status and message as they are.")
S("apperror.AppError.Error", "Teks error untuk log: code ditambah penyebab aslinya, atau code ditambah pesannya kalau tidak ada penyebab.",
  "The error text for logs: the code plus the original cause, or the code plus the message if there is no cause.",
  results=[("teks error, misalnya \"bad_signature: ...\"", "the error text, e.g. \"bad_signature: ...\"")])
S("apperror.AppError.Unwrap", "Mengembalikan penyebab asli, supaya errors.Is dan errors.As tetap bisa melihatnya, misalnya model.ErrBadSignature di dalam AppError bad_signature.",
  "Returns the original cause, so errors.Is and errors.As can still see it, e.g. model.ErrBadSignature inside the bad_signature AppError.",
  results=[("penyebab asli, boleh nil", "the original cause, may be nil")])
S("apperror.New", "Membuat *AppError. Contoh: apperror.New(http.StatusBadRequest, \"bad_request\", \"id must be a positive number\", err). Hasilnya dicatat dengan c.Error, lalu ErrorHandler yang menjawab.",
  "Creates an *AppError. Example: apperror.New(http.StatusBadRequest, \"bad_request\", \"id must be a positive number\", err). The result is recorded with c.Error and ErrorHandler answers.",
  [("status HTTP, misalnya http.StatusUnauthorized", "the HTTP status, e.g. http.StatusUnauthorized"), ("code untuk program client, misalnya \"bad_signature\"", "a code for client programs, e.g. \"bad_signature\""),
   ("pesan untuk manusia", "a message for people"), ("penyebab asli, hanya untuk log; boleh nil", "the original cause, for logs only; may be nil")],
  [("error baru", "the new error")])

# ---------------- config ----------------
S("config.Config", "Struct seluruh config aplikasi. Setiap field adalah satu bagian config.yaml (server, database, booking, payment, auth, redis, cache, rate); diisi oleh config.Load. "
  "Wire memecahnya dengan wire.FieldsOf, jadi setiap provider hanya menerima bagian yang ia perlu.",
  "The struct for the whole app config. Each field is one section of config.yaml (server, database, booking, payment, auth, redis, cache, rate); filled by config.Load. "
  "Wire splits it with wire.FieldsOf, so each provider only gets the section it needs.")
for _name, _id, _en in [
    ("ServerConfig", "server HTTP: alamat (addr) dan mode (debug = log teks, release = log JSON). Dipakai NewHTTPServer dan NewLogger",
     "the HTTP server: address (addr) and mode (debug = text logs, release = JSON logs). Used by NewHTTPServer and NewLogger"),
    ("DatabaseConfig", "database: DSN PostgreSQL dan jumlah koneksi maksimal di pool. Dipakai platform.NewDB",
     "the database: the PostgreSQL DSN and the maximum number of connections in the pool. Used by platform.NewDB"),
    ("BookingConfig", "booking: berapa lama kursi ditahan menunggu dibayar (hold_ttl, 10m) dan seberapa sering worker mencari booking yang kedaluwarsa (expire_every, 30s). "
     "Dipakai BookingService dan worker Expirer",
     "bookings: how long seats are held waiting for payment (hold_ttl, 10m) and how often the worker looks for expired bookings (expire_every, 30s). "
     "Used by BookingService and the Expirer worker"),
    ("PaymentConfig", "webhook pembayaran: secret bersama payment gateway untuk memeriksa tanda tangan, dan umur maksimal webhook (webhook_tolerance, 5m). Dipakai PaymentHandler",
     "payment webhooks: the secret shared with the payment gateway for checking signatures, and the maximum webhook age (webhook_tolerance, 5m). Used by PaymentHandler"),
    ("AuthConfig", "login: kunci rahasia untuk menandatangani token JWT dan umur token (token_ttl, 15m). Dipakai AuthService",
     "login: the secret key that signs JWT tokens and the token lifetime (token_ttl, 15m). Used by AuthService"),
    ("RedisConfig", "Redis: alamatnya. Dipakai platform.NewRedis", "Redis: its address. Used by platform.NewRedis"),
    ("CacheConfig", "cache: berapa lama detail event disimpan di Redis (event_ttl, 5s; pendek karena sold terus berubah). Dipakai EventCache",
     "the cache: how long event details stay in Redis (event_ttl, 5s; short because sold keeps changing). Used by EventCache"),
    ("RateConfig", "rate limit: berapa request booking yang boleh dikirim satu user per menit (book_per_minute, 10). Dipakai NewRouter untuk RateLimitPerUser",
     "the rate limit: how many booking requests one user may send per minute (book_per_minute, 10). Used by NewRouter for RateLimitPerUser"),
]:
    S("config." + _name, "Struct berisi bagian config untuk " + _id + ".", "Struct for the config section for " + _en + ".")
S("config.Config.Validate", "Memeriksa semua nilai config saat start: alamat wajib ada, mode debug atau release, pool minimal 1, hold_ttl, expire_every dan event_ttl minimal 1 detik, "
  "secret webhook dan secret JWT minimal 32 karakter dan bukan contoh dari config.yaml, batas booking per menit minimal 1. Semua kesalahan dikumpulkan dengan errors.Join, jadi bisa diperbaiki sekaligus.",
  "Checks every config value at start: addresses must be set, mode is debug or release, the pool is at least 1, hold_ttl, expire_every and event_ttl are at least 1 second, "
  "the webhook and JWT secrets have at least 32 characters and are not the examples from config.yaml, the bookings per minute are at least 1. All mistakes are collected with errors.Join, so they can be fixed at once.",
  results=[("nil kalau semua benar, atau gabungan semua kesalahan", "nil if everything is right, or all the mistakes joined")])
S("config.Load", "Membaca config.yaml lalu menimpanya dengan environment variable APP_* (server.addr menjadi APP_SERVER_ADDR, payment.webhook_secret menjadi APP_PAYMENT_WEBHOOK_SECRET), "
  "lalu menjalankan Validate. Server tidak start dengan config yang salah.",
  "Reads config.yaml, then overrides it with APP_* environment variables (server.addr becomes APP_SERVER_ADDR, payment.webhook_secret becomes APP_PAYMENT_WEBHOOK_SECRET), "
  "then runs Validate. The server does not start with a wrong config.",
  [("path file config, di main \"config.yaml\"", "the config file path, \"config.yaml\" in main")],
  [("config yang sudah terisi dan lolos Validate", "the filled config that passed Validate"), ("error kalau file tidak terbaca, formatnya salah, atau ada nilai yang tidak valid", "an error if the file cannot be read, the format is wrong, or a value is invalid")])
S("config.exampleSecret", "Nilai contoh payment.webhook_secret di config.yaml. Semua orang bisa membacanya di repo, jadi Validate menolaknya: secret asli diisi lewat APP_PAYMENT_WEBHOOK_SECRET.",
  "The example payment.webhook_secret value in config.yaml. Anyone can read it in the repo, so Validate rejects it: the real secret comes from APP_PAYMENT_WEBHOOK_SECRET.")
S("config.exampleJWTSecret", "Nilai contoh auth.secret di config.yaml. Dengan secret ini siapa pun bisa membuat token palsu, jadi Validate menolaknya: secret asli diisi lewat APP_AUTH_SECRET.",
  "The example auth.secret value in config.yaml. With this secret anyone could forge tokens, so Validate rejects it: the real secret comes from APP_AUTH_SECRET.")

# ---------------- di ----------------
S("di.InitializeApp", "Merakit seluruh aplikasi dari config: logger, database (dengan migration), Redis, rate limiter, repository, service, handler, router, http.Server, worker Expirer, sampai *server.App. "
  "Di wire.go isinya hanya daftar bahan; perintah wire menulis kode rakitannya di wire_gen.go.",
  "Assembles the whole app from config: the logger, the database (with migrations), Redis, the rate limiter, repositories, services, handlers, the router, http.Server, the Expirer worker, up to *server.App. "
  "In wire.go its body is only the list of ingredients; the wire command writes the assembly code into wire_gen.go.",
  [("config dari config.Load", "the config from config.Load")],
  [("aplikasi: server HTTP dan worker Expirer", "the app: the HTTP server and the Expirer worker"), ("cleanup: tutup Redis lalu database", "the cleanup: close Redis, then the database"),
   ("error kalau database atau Redis tidak bisa dibuka", "an error if the database or Redis cannot be opened")])

# ---------------- handler ----------------
S("handler.AuthHandler", "Handler HTTP untuk membuat akun dan login. Isinya hanya *service.AuthService.", "The HTTP handlers for creating an account and logging in. It only holds *service.AuthService.")
S("handler.AuthHandler.Register", "Mendaftarkan POST /auth/register dan POST /auth/login. Keduanya terbuka, tanpa token.",
  "Registers POST /auth/register and POST /auth/login. Both are open, no token needed.", [OWN_R])
S("handler.AuthHandler.register", "POST /auth/register: membaca dan memvalidasi body (email, password 8 sampai 72 karakter), membuat akun, menjawab 201 dengan user baru (tanpa hash password). Email yang sudah ada menjadi 409 email_taken.",
  "POST /auth/register: reads and validates the body (email, password of 8 to 72 characters), creates the account, answers 201 with the new user (without the password hash). An email that exists becomes 409 email_taken.", [OWN_C])
S("handler.AuthHandler.login", "POST /auth/login: membaca body, memeriksa email dan password, menjawab 200 {\"token\": ...}. Client mengirim token itu di header Authorization: Bearer. Salah email atau password menjadi 401 bad_login.",
  "POST /auth/login: reads the body, checks email and password, answers 200 {\"token\": ...}. The client sends that token in the Authorization: Bearer header. A wrong email or password becomes 401 bad_login.", [OWN_C])
S("handler.NewAuthHandler", "Constructor AuthHandler (dipanggil Wire).", "The AuthHandler constructor (called by Wire).",
  [("service login", "the login service")], [("handler auth", "the auth handler")])

S("handler.BookingHandler", "Handler HTTP untuk memesan kursi, melihat kursi terisi, melihat dan membatalkan booking. Isinya hanya *service.BookingService.",
  "The HTTP handlers for booking seats, viewing taken seats, and viewing and cancelling bookings. It only holds *service.BookingService.")
S("handler.BookingHandler.Register", "Mendaftarkan route booking: POST /events/:id/bookings (login + rate limit), GET /events/:id/seats (terbuka), GET /bookings, GET /bookings/:id dan POST /bookings/:id/cancel (login).",
  "Registers the booking routes: POST /events/:id/bookings (login + rate limit), GET /events/:id/seats (open), GET /bookings, GET /bookings/:id and POST /bookings/:id/cancel (login).",
  [OWN_R, OWN_AUTH, ("middleware RateLimitPerUser: membatasi jumlah booking per user per menit", "the RateLimitPerUser middleware: limits bookings per user per minute")])
S("handler.BookingHandler.book", "POST /events/:id/bookings: membaca {\"seats\": [...]}, memesan kursi itu untuk user yang login, menjawab 201 dengan booking pending dan expires_at. "
  "Kursi sudah dipesan menjadi 409 seat_taken, tiket habis 409 sold_out, nomor kursi di atas quota 400 invalid_seat, event tidak ada 404.",
  "POST /events/:id/bookings: reads {\"seats\": [...]}, books those seats for the logged-in user, answers 201 with a pending booking and expires_at. "
  "A taken seat becomes 409 seat_taken, no tickets left 409 sold_out, a seat number above the quota 400 invalid_seat, a missing event 404.", [OWN_C])
S("handler.BookingHandler.get", "GET /bookings/:id: satu booking beserta nomor kursinya, 200. Booking milik orang lain dijawab 404, sama seperti id yang tidak ada.",
  "GET /bookings/:id: one booking with its seat numbers, 200. Someone else's booking is answered 404, the same as an id that does not exist.", [OWN_C])
S("handler.BookingHandler.listMine", "GET /bookings: semua booking milik user yang login, yang terbaru dulu, 200.",
  "GET /bookings: all bookings of the logged-in user, newest first, 200.", [OWN_C])
S("handler.BookingHandler.cancel", "POST /bookings/:id/cancel: membatalkan booking pending dan melepas kursinya, 200 dengan status cancelled. Booking yang sudah paid, expired, atau cancelled menjadi 409 invalid_transition.",
  "POST /bookings/:id/cancel: cancels a pending booking and frees its seats, 200 with status cancelled. A booking that is already paid, expired or cancelled becomes 409 invalid_transition.", [OWN_C])
S("handler.BookingHandler.seats", "GET /events/:id/seats: nomor kursi yang sudah dipesan, {\"event_id\": 4, \"taken\": [1, 2]}, supaya client bisa memilih kursi yang masih kosong. Terbuka tanpa login.",
  "GET /events/:id/seats: the seat numbers already booked, {\"event_id\": 4, \"taken\": [1, 2]}, so the client can pick a free seat. Open without login.", [OWN_C])
S("handler.NewBookingHandler", "Constructor BookingHandler (dipanggil Wire).", "The BookingHandler constructor (called by Wire).",
  [("service booking", "the booking service")], [("handler booking", "the booking handler")])

S("handler.EventHandler", "Handler HTTP untuk membaca, membuat, dan mengubah event. Isinya hanya *service.EventService.",
  "The HTTP handlers for reading, creating and changing events. It only holds *service.EventService.")
S("handler.EventHandler.Register", "Mendaftarkan route event: GET /events dan GET /events/:id terbuka untuk siapa saja; POST /events dan PUT /events/:id harus login sebagai admin.",
  "Registers the event routes: GET /events and GET /events/:id are open to anyone; POST /events and PUT /events/:id need a login as admin.",
  [OWN_R, ("middleware RequireLogin: mengisi id dan role user", "the RequireLogin middleware: fills the user's id and role"),
   ("middleware RequireAdmin: user yang bukan admin mendapat 403", "the RequireAdmin middleware: a user who is not an admin gets 403")])
S("handler.EventHandler.list", "GET /events: semua event, urut id, 200.", "GET /events: all events, ordered by id, 200.", [OWN_C])
S("handler.EventHandler.get", "GET /events/:id: detail satu event, 200. Header X-Cache menunjukkan asalnya: HIT dari Redis, MISS dari database. Id yang tidak ada menjadi 404.",
  "GET /events/:id: one event's details, 200. The X-Cache header shows where it came from: HIT from Redis, MISS from the database. An id that does not exist becomes 404.", [OWN_C])
S("handler.EventHandler.create", "POST /events (admin): membaca dan memvalidasi body (name, starts_at, price, quota), menyimpan event baru, 201 dengan version 1.",
  "POST /events (admin): reads and validates the body (name, starts_at, price, quota), saves the new event, 201 with version 1.", [OWN_C])
S("handler.EventHandler.update", "PUT /events/:id (admin): mengubah event, dengan version yang terakhir dibaca client. Kalau orang lain sudah mengubahnya lebih dulu, 409 version_conflict; "
  "quota di bawah tiket terjual, 409 quota_below_sold. Berhasil: 200 dengan version baru.",
  "PUT /events/:id (admin): changes an event, with the version the client last read. If someone else changed it first, 409 version_conflict; "
  "a quota below tickets sold, 409 quota_below_sold. On success: 200 with the new version.", [OWN_C])
S("handler.NewEventHandler", "Constructor EventHandler (dipanggil Wire).", "The EventHandler constructor (called by Wire).",
  [("service event", "the event service")], [("handler event", "the event handler")])

S("handler.HealthHandler", "Handler untuk load balancer dan orchestrator (misalnya Kubernetes): /healthz (prosesnya hidup?) dan /readyz (boleh dikirimi request?). Memegang koneksi database dan Redis untuk dicek.",
  "The handlers for load balancers and orchestrators (e.g. Kubernetes): /healthz (is the process alive?) and /readyz (may it get requests?). It holds the database and Redis connections to check them.")
S("handler.HealthHandler.Register", "Mendaftarkan GET /healthz dan GET /readyz, tanpa login.", "Registers GET /healthz and GET /readyz, without login.",
  [("router Gin (gin.IRouter, jadi bisa juga sebuah group)", "the Gin router (gin.IRouter, so a group works too)")])
S("handler.HealthHandler.live", "GET /healthz: selalu 200 {\"status\": \"ok\"} selama proses masih menjawab. Sengaja tidak mengecek database: kalau database mati, me-restart API tidak menolong.",
  "GET /healthz: always 200 {\"status\": \"ok\"} while the process still answers. It deliberately does not check the database: if the database is down, restarting the API does not help.", [OWN_C])
S("handler.HealthHandler.ready", "GET /readyz: PING database dan Redis dengan batas waktu 1 detik. Database mati: 503 \"unavailable\". Redis mati: tetap 200 \"degraded\", karena cache dan rate limit fail-open. "
  "Detail error hanya ke log, response hanya ok atau down.",
  "GET /readyz: PINGs the database and Redis with a 1 second limit. Database down: 503 \"unavailable\". Redis down: still 200 \"degraded\", because the cache and rate limit fail open. "
  "Error details only go to the log; the response only says ok or down.", [OWN_C])
S("handler.NewHealthHandler", "Constructor HealthHandler (dipanggil Wire).", "The HealthHandler constructor (called by Wire).",
  [("koneksi GORM, untuk PING database", "the GORM handle, to PING the database"), ("client Redis, untuk PING Redis", "the Redis client, to PING Redis")],
  [("handler health", "the health handler")])

S("handler.PaymentHandler", "Handler HTTP untuk membayar booking dan menerima webhook dari payment gateway. Memegang PaymentService dan config payment (secret webhook dan toleransi waktu).",
  "The HTTP handlers for paying a booking and receiving webhooks from the payment gateway. It holds PaymentService and the payment config (the webhook secret and time tolerance).")
S("handler.PaymentHandler.Register", "Mendaftarkan POST /bookings/:id/pay (harus login) dan POST /webhooks/payments. Webhook tidak memakai login: yang memanggilnya payment gateway, dan buktinya tanda tangan HMAC.",
  "Registers POST /bookings/:id/pay (login required) and POST /webhooks/payments. The webhook does not use login: the payment gateway calls it, and the proof is the HMAC signature.",
  [OWN_R, OWN_AUTH])
S("handler.PaymentHandler.pay", "POST /bookings/:id/pay: wajib header Idempotency-Key (1 sampai 100 karakter), kalau tidak 400 idempotency_key_required. Membuat pembayaran pending, 201. "
  "Request ulang dengan key yang sama mendapat pembayaran yang sama plus header Idempotent-Replayed: true, jadi klik dua kali tidak membuat dua pembayaran.",
  "POST /bookings/:id/pay: the Idempotency-Key header (1 to 100 characters) is required, otherwise 400 idempotency_key_required. Creates a pending payment, 201. "
  "A repeated request with the same key gets the same payment plus the Idempotent-Replayed: true header, so a double click does not create two payments.", [OWN_C])
S("handler.PaymentHandler.webhook", "POST /webhooks/payments: membaca body mentah (maks. 64 KiB), memeriksa tanda tangan dan timestamp dengan payment.Verify (gagal: 401 bad_signature), "
  "baru membaca JSON-nya dan mencatat hasil pembayaran. Menjawab 200 dengan result updated atau ignored, supaya payment gateway tidak mengirim ulang.",
  "POST /webhooks/payments: reads the raw body (max 64 KiB), checks the signature and timestamp with payment.Verify (failure: 401 bad_signature), "
  "only then reads its JSON and records the payment result. Answers 200 with result updated or ignored, so the payment gateway does not resend.", [OWN_C])
S("handler.NewPaymentHandler", "Constructor PaymentHandler (dipanggil Wire).", "The PaymentHandler constructor (called by Wire).",
  [("service pembayaran", "the payment service"), ("bagian payment dari config: secret webhook dan toleransi waktu", "the payment section of the config: the webhook secret and time tolerance")],
  [("handler pembayaran", "the payment handler")])

S("handler.JSONFieldNames", "Membuat error validasi memakai nama field di JSON (\"starts_at\"), bukan nama di Go (\"StartsAt\"): validator membaca nama dari tag json. Dipanggil sekali oleh NewRouter.",
  "Makes validation errors use the field name in JSON (\"starts_at\"), not the Go name (\"StartsAt\"): the validator reads the name from the json tag. Called once by NewRouter.")
S("handler.badInput", "Mencatat error dari ShouldBindJSON dengan tipe gin.ErrorTypeBind. ErrorHandler menjawabnya 400: validation_failed dengan aturan yang gagal per field, atau bad_request untuk JSON rusak.",
  "Records an error from ShouldBindJSON with type gin.ErrorTypeBind. ErrorHandler answers it with 400: validation_failed with the failed rule per field, or bad_request for broken JSON.",
  [OWN_C, ("error dari ShouldBindJSON atau BindBody", "the error from ShouldBindJSON or BindBody")])
S("handler.parseID", "Membaca :id dari path sebagai angka. Kalau bukan angka positif, mencatat AppError 400 bad_request dan mengembalikan false, jadi handler cukup return.",
  "Reads :id from the path as a number. If it is not a positive number, it records a 400 bad_request AppError and returns false, so the handler just returns.",
  [OWN_C], [("id-nya, atau 0 kalau tidak valid", "the id, or 0 if invalid"), ("true kalau id valid", "true if the id is valid")])

# ---------------- logging ----------------
S("logging.ctxKey", "Tipe kosong khusus untuk key context. Karena tipenya milik package ini, key-nya tidak bisa bentrok dengan key dari package lain.",
  "An empty type used only as a context key. Because the type belongs to this package, the key cannot clash with keys from other packages.")
S("logging.With", "Menitipkan logger ke context. Dipanggil middleware Logger dengan logger yang sudah membawa request_id, jadi semua log selama request itu membawa ID yang sama.",
  "Stores a logger in the context. Called by the Logger middleware with a logger that already carries request_id, so every log line during that request has the same ID.",
  [("context induk (context request)", "the parent context (the request's context)"), ("logger yang dititipkan", "the logger to store")],
  [("context baru yang membawa logger", "a new context carrying the logger")])
S("logging.From", "Mengambil logger dari context, misalnya di handler webhook, EventCache, dan ErrorHandler. Kalau tidak ada, memakai slog.Default().",
  "Gets the logger from the context, e.g. in the webhook handler, EventCache and ErrorHandler. If there is none, slog.Default() is used.",
  [("context yang mungkin membawa logger", "a context that may carry a logger")], [("logger request ini (dengan request_id), atau logger bawaan", "this request's logger (with request_id), or the default logger")])

# ---------------- middleware ----------------
S("middleware.ErrorHandler", "Satu tempat yang mengubah error menjadi response JSON {\"error\": {\"code\", \"message\"}}. Handler cukup memanggil c.Error(err) lalu return. Urutannya: AppError dikirim apa adanya, "
  "error validasi menjadi 400 validation_failed, JSON rusak 400 bad_request, error model dicocokkan dengan tabel known (misalnya ErrSoldOut menjadi 409 sold_out), sisanya 500 internal dan detailnya hanya ke log.",
  "The one place that turns errors into the JSON response {\"error\": {\"code\", \"message\"}}. Handlers just call c.Error(err) and return. The order: an AppError is sent as it is, "
  "a validation error becomes 400 validation_failed, broken JSON 400 bad_request, model errors are matched against the known table (e.g. ErrSoldOut becomes 409 sold_out), the rest becomes 500 internal with details only in the log.",
  results=[OWN_HF])
S("middleware.Logger", "Middleware yang mencatat satu baris log per request (method, path, status, latency). Logger yang membawa request_id dititipkan ke context request, jadi log dari service dan repository membawa request_id yang sama.",
  "Middleware that writes one log line per request (method, path, status, latency). A logger carrying request_id is stored in the request's context, so logs from services and repositories carry the same request_id.",
  [("logger dasar dari platform.NewLogger", "the base logger from platform.NewLogger")], [OWN_HF])
S("middleware.NotFound", "Handler untuk route yang tidak ada (r.NoRoute): menjawab 404 JSON {\"error\": {\"code\": \"not_found\", \"message\": \"route not found\"}}, bukan teks bawaan Gin.",
  "The handler for routes that do not exist (r.NoRoute): answers 404 JSON {\"error\": {\"code\": \"not_found\", \"message\": \"route not found\"}}, not Gin's default text.", [OWN_C])
S("middleware.RateLimitPerUser", "Middleware rate limit per user: paling banyak perMinute request per menit, dihitung di Redis dengan key booking:<name>:user:<id>, jadi tetap benar walaupun API berjalan di beberapa server. "
  "Mengisi X-RateLimit-Remaining; kalau habis, Retry-After dan 429 rate_limited. Kalau Redis bermasalah, request tetap dilayani (fail-open). Dipasang setelah RequireLogin, karena butuh id user.",
  "Per-user rate limit middleware: at most perMinute requests per minute, counted in Redis under the key booking:<name>:user:<id>, so it stays right even when the API runs on several servers. "
  "It sets X-RateLimit-Remaining; when used up, Retry-After and 429 rate_limited. If Redis has a problem, the request is still served (fail-open). Placed after RequireLogin, because it needs the user id.",
  [("rate limiter Redis dari platform.NewLimiter", "the Redis rate limiter from platform.NewLimiter"), ("nama batas di key Redis, misalnya \"book\"", "the limit's name in the Redis key, e.g. \"book\""),
   ("jumlah request per menit per user, dari rate.book_per_minute", "requests per minute per user, from rate.book_per_minute")],
  [OWN_HF])
S("middleware.Recovery", "Middleware penangkap panic: kalau handler panic, error ditulis ke log dan client tetap menerima JSON 500 internal, bukan koneksi terputus.",
  "Panic-catching middleware: if a handler panics, the error is logged and the client still gets a JSON 500 internal, not a dropped connection.", results=[OWN_HF])
S("middleware.RequestID", "Middleware yang memberi setiap request satu ID. Header X-Request-ID dari client dipakai kalau cocok dengan validID; kalau tidak, dibuat ID acak 26 huruf. "
  "ID disimpan di context Gin (requestID) dan dikirim balik di header X-Request-ID, jadi keluhan client bisa dicari di log.",
  "Middleware that gives every request an ID. The client's X-Request-ID header is used if it matches validID; otherwise a random 26-character ID is made. "
  "The ID is stored in the Gin context (requestID) and sent back in the X-Request-ID header, so a client's complaint can be found in the log.", results=[OWN_HF])
S("middleware.RequireAdmin", "Middleware yang dipasang setelah RequireLogin: role dari token harus admin, kalau tidak 403 forbidden \"admin only\". Dipakai untuk POST dan PUT event.",
  "Middleware placed after RequireLogin: the role from the token must be admin, otherwise 403 forbidden \"admin only\". Used for POST and PUT on events.", results=[OWN_HF])
S("middleware.RequireLogin", "Middleware login: route di belakangnya hanya untuk request dengan header Authorization: Bearer <token> yang valid. Token salah, kedaluwarsa, atau tidak ada menjadi 401 unauthorized. "
  "Kalau valid, id dan role user disimpan di context Gin (userID, role).",
  "Login middleware: the route behind it only accepts requests with a valid Authorization: Bearer <token> header. A wrong, expired or missing token becomes 401 unauthorized. "
  "If valid, the user's id and role are stored in the Gin context (userID, role).",
  [("service auth, untuk memeriksa token dengan ParseToken", "the auth service, to check the token with ParseToken")], [OWN_HF])
S("middleware.UserID", "Id user yang sedang login, yang diisi RequireLogin. Handler memakainya sebagai pemilik booking dan pembayaran.",
  "The id of the logged-in user, set by RequireLogin. Handlers use it as the owner of bookings and payments.",
  [OWN_C], [("id user, atau 0 kalau route ini tanpa RequireLogin", "the user id, or 0 if the route has no RequireLogin")])
S("middleware.fieldErrors", "Mengubah error validasi menjadi map nama field JSON ke aturan yang gagal, misalnya {\"seats\": \"min=1\", \"quota\": \"gt=0\"}. Dipakai untuk field \"fields\" di jawaban 400 validation_failed.",
  "Turns validation errors into a map from JSON field name to the failed rule, e.g. {\"seats\": \"min=1\", \"quota\": \"gt=0\"}. Used for the \"fields\" key of the 400 validation_failed answer.",
  [("error validasi dari validator", "the validation errors from the validator")], [("map field ke aturan yang gagal", "a map of field to failed rule")])
S("middleware.known", "Tabel error dari package model beserta jawabannya untuk client (status, code, pesan). ErrorHandler mencocokkan dengan errors.Is, yang cocok pertama dipakai. "
  "Contoh: ErrNotFound 404 not_found, ErrSoldOut 409 sold_out, ErrKeyReused 422 idempotency_key_reused, ErrInvalidSeat 400 invalid_seat.",
  "The table of errors from package model with their answers for the client (status, code, message). ErrorHandler matches with errors.Is, and the first match wins. "
  "Examples: ErrNotFound 404 not_found, ErrSoldOut 409 sold_out, ErrKeyReused 422 idempotency_key_reused, ErrInvalidSeat 400 invalid_seat.")
S("middleware.validID", "Regexp untuk X-Request-ID dari client: hanya huruf, angka, _ dan -, 1 sampai 64 karakter. ID lain diganti ID acak, supaya client tidak bisa menulis teks aneh atau sangat panjang ke log.",
  "The regexp for a client's X-Request-ID: only letters, digits, _ and -, 1 to 64 characters. Any other ID is replaced with a random one, so a client cannot write odd or very long text into the log.")
S("middleware.writeError", "Menulis error dalam bentuk yang sama untuk semua route: {\"error\": {\"code\": ..., \"message\": ...}}.",
  "Writes an error in the same shape for every route: {\"error\": {\"code\": ..., \"message\": ...}}.",
  [OWN_C, ("status HTTP", "the HTTP status"), ("code untuk program client, misalnya \"sold_out\"", "a code for client programs, e.g. \"sold_out\""), ("pesan untuk manusia", "a message for people")])

# ---------------- migrations ----------------
S("migrations.Up", "Menjalankan migration SQL yang belum pernah jalan, urut dari nomor terkecil (goose mencatatnya di tabel goose_db_version). Sebelumnya mengambil kunci di PostgreSQL (advisory lock), "
  "jadi kalau dua server start bersamaan, hanya satu yang migrate. Dipanggil platform.NewDB saat start, dan testDB di test.",
  "Runs the SQL migrations that have not run yet, from the lowest number (goose records them in the goose_db_version table). First it takes a lock in PostgreSQL (an advisory lock), "
  "so if two servers start at the same time, only one migrates. Called by platform.NewDB at start, and by testDB in the tests.",
  [("context; dibatalkan berarti migration berhenti", "the context; cancelling it stops the migration"), ("pool koneksi database/sql di balik GORM", "the database/sql pool behind GORM")],
  [OWN_ERR])
S("migrations.files", "Semua file .sql di folder migrations, dimasukkan ke dalam program saat build dengan //go:embed. Jadi program tidak butuh folder migrations saat berjalan.",
  "All .sql files in the migrations folder, built into the program with //go:embed. So the program does not need the migrations folder at run time.")

# ---------------- model ----------------
S("model.Event", "Satu acara dengan jumlah tiket terbatas: Quota tiket dijual, Sold sudah dipesan. Version naik 1 setiap kali event diubah, untuk mendeteksi dua admin yang mengedit bersamaan. "
  "Tabel events punya CHECK sold antara 0 dan quota sebagai penjaga terakhir.",
  "One event with a limited number of tickets: Quota tickets are sold, Sold are already booked. Version goes up by 1 every time the event changes, to detect two admins editing at once. "
  "Table events has a CHECK that sold stays between 0 and quota as the last line of defense.")
S("model.EventInput", "Body JSON untuk POST /events: name, starts_at, price, quota, dengan aturan validasi di tag binding. Client tidak bisa mengirim id, sold, atau version.",
  "The JSON body for POST /events: name, starts_at, price, quota, with validation rules in the binding tags. The client cannot send id, sold or version.")
S("model.EventUpdate", "Body JSON untuk PUT /events/:id: semua field EventInput (di-embed) ditambah version, yaitu versi event yang terakhir dibaca client. Kalau version-nya sudah berubah, update ditolak 409 version_conflict.",
  "The JSON body for PUT /events/:id: every EventInput field (embedded) plus version, the event version the client last read. If the version has changed, the update is rejected with 409 version_conflict.")
S("model.Booking", "Satu pesanan tiket untuk satu event: pemilik (UserID), jumlah tiket, nomor kursi, status, dan ExpiresAt (batas waktu bayar). Nomor kursi disimpan di tabel seats, bukan di bookings.",
  "One ticket order for one event: the owner (UserID), the number of tickets, the seat numbers, the status, and ExpiresAt (the payment deadline). Seat numbers live in table seats, not in bookings.")
S("model.BookingInput", "Body JSON untuk POST /events/:id/bookings: daftar nomor kursi, 1 sampai 10, tidak boleh dobel, setiap nomor > 0. Batas atasnya (quota) dicek repository.",
  "The JSON body for POST /events/:id/bookings: the list of seat numbers, 1 to 10, no duplicates, every number > 0. The upper limit (the quota) is checked by the repository.")
S("model.Seat", "Satu kursi yang sudah dipesan (tabel seats). UNIQUE (event_id, seat_no) membuat PostgreSQL menolak kursi yang sama dipesan dua kali, walaupun dua request datang bersamaan.",
  "One booked seat (table seats). UNIQUE (event_id, seat_no) makes PostgreSQL reject the same seat being booked twice, even when two requests arrive at the same time.")
S("model.User", "Akun pembeli atau admin (tabel users). PasswordHash berisi hash bcrypt dan bertag json:\"-\", jadi tidak pernah ikut dikirim ke client. Role baru default customer.",
  "A customer or admin account (table users). PasswordHash holds the bcrypt hash and has json:\"-\", so it is never sent to the client. A new role defaults to customer.")
S("model.RegisterInput", "Body JSON untuk POST /auth/register: email (maks. 254) dan password 8 sampai 72 karakter. Batas 72 karena bcrypt hanya membaca 72 byte pertama.",
  "The JSON body for POST /auth/register: email (max 254) and a password of 8 to 72 characters. The limit is 72 because bcrypt only reads the first 72 bytes.")
S("model.LoginInput", "Body JSON untuk POST /auth/login: email dan password, keduanya wajib.", "The JSON body for POST /auth/login: email and password, both required.")
S("model.Payment", "Satu pembayaran untuk satu booking (tabel payments): jumlah (harga tiket x jumlah kursi) dan status. Index unik payments_one_active_per_booking mengizinkan hanya satu pembayaran pending atau succeeded per booking.",
  "One payment for one booking (table payments): the amount (ticket price x number of seats) and the status. The unique index payments_one_active_per_booking allows only one pending or succeeded payment per booking.")
S("model.IdempotencyKey", "Satu baris tabel idempotency_keys: key dari header Idempotency-Key, booking-nya, dan pembayaran yang dibuat dengan key itu. Key adalah primary key, jadi request kedua dengan key yang sama tidak bisa membuat pembayaran baru.",
  "One row of table idempotency_keys: the key from the Idempotency-Key header, its booking, and the payment made with that key. Key is the primary key, so a second request with the same key cannot create a new payment.")
S("model.WebhookEvent", "Body JSON webhook dari payment gateway: payment_id dan status (succeeded atau failed). Dibaca setelah tanda tangannya terbukti benar.",
  "The JSON body of a webhook from the payment gateway: payment_id and status (succeeded or failed). Read only after its signature is proven right.")
S("model.WebhookResult", "Jawaban untuk payment gateway: result \"updated\" (status berubah) atau \"ignored\" (webhook ulangan atau terlambat), beserta pembayarannya.",
  "The answer for the payment gateway: result \"updated\" (the status changed) or \"ignored\" (a repeated or late webhook), with the payment.")
S("model.CanMove", "Bolehkah booking pindah dari status from ke status to? Hanya pending yang bisa pindah (ke paid, expired, atau cancelled); yang lain status akhir. Dipakai Cancel dan Confirm sebelum mengubah status.",
  "May a booking move from status from to status to? Only pending can move (to paid, expired or cancelled); the others are final. Used by Cancel and Confirm before changing a status.",
  [("status sekarang", "the current status"), ("status tujuan", "the target status")], [("true kalau perpindahan ada di bookingFlow", "true if the move is in bookingFlow")])
S("model.CanMovePayment", "Bolehkah pembayaran pindah dari status from ke status to? Hanya pending yang bisa pindah (ke succeeded, failed, atau refund_needed). Webhook yang tidak boleh mengubah status dijawab ignored.",
  "May a payment move from status from to status to? Only pending can move (to succeeded, failed or refund_needed). A webhook that may not change the status is answered ignored.",
  [("status sekarang", "the current status"), ("status tujuan", "the target status")], [("true kalau perpindahan ada di paymentFlow", "true if the move is in paymentFlow")])
S("model.bookingFlow", "State machine booking: dari setiap status, ke status mana booking boleh pindah. Hanya pending yang punya tujuan; paid, expired, dan cancelled adalah status akhir.",
  "The booking state machine: from each status, which statuses a booking may move to. Only pending has targets; paid, expired and cancelled are final.")
S("model.paymentFlow", "State machine pembayaran: hanya pending yang boleh berubah, ke succeeded, failed, atau refund_needed.",
  "The payment state machine: only pending may change, to succeeded, failed or refund_needed.")
S("model.TestCanMove", "Test tabel untuk CanMove: pending boleh ke paid, expired, dan cancelled; paid tidak bisa dibatalkan, expired tidak bisa dibayar, cancelled tidak bisa kembali ke pending.",
  "A table test for CanMove: pending may go to paid, expired and cancelled; paid cannot be cancelled, expired cannot be paid, cancelled cannot go back to pending.", [OWN_T])
for _name, _val, _id, _en in [
    ("StatusPending", "pending", "kursi ditahan, menunggu dibayar sampai ExpiresAt. Status awal setiap booking baru", "the seats are held, waiting for payment until ExpiresAt. The first status of every new booking"),
    ("StatusPaid", "paid", "sudah lunas lewat webhook succeeded. Status akhir", "paid through a succeeded webhook. Final"),
    ("StatusExpired", "expired", "tidak dibayar tepat waktu; worker Expirer sudah melepas kursinya. Status akhir", "not paid in time; the Expirer worker has freed its seats. Final"),
    ("StatusCancelled", "cancelled", "dibatalkan pembeli; kursinya sudah dilepas. Status akhir", "cancelled by the buyer; its seats have been freed. Final"),
]:
    S("model." + _name, f"Status booking \"{_val}\": {_id}.", f"Booking status \"{_val}\": {_en}.")
for _name, _val, _id, _en in [
    ("PaymentPending", "pending", "menunggu kabar dari payment gateway lewat webhook", "waiting for news from the payment gateway through a webhook"),
    ("PaymentSucceeded", "succeeded", "uang sudah diterima dan booking menjadi paid", "the money was received and the booking became paid"),
    ("PaymentFailed", "failed", "ditolak payment gateway, misalnya saldo kurang", "rejected by the payment gateway, e.g. not enough balance"),
    ("PaymentRefundNeeded", "refund_needed", "uang masuk, tapi booking-nya sudah expired atau cancelled (kursinya mungkin sudah milik orang lain), jadi uangnya harus dikembalikan",
     "the money arrived, but the booking was already expired or cancelled (its seats may belong to someone else), so the money must be returned"),
]:
    S("model." + _name, f"Status pembayaran \"{_val}\": {_id}.", f"Payment status \"{_val}\": {_en}.")
S("model.RoleCustomer", "Role \"customer\": pembeli, hanya mengurus booking miliknya sendiri. Default untuk user baru.",
  "Role \"customer\": a buyer, who only manages their own bookings. The default for new users.")
S("model.RoleAdmin", "Role \"admin\": pengelola, boleh membuat dan mengubah event. RequireAdmin membandingkan role dari token dengan nilai ini.",
  "Role \"admin\": a manager, who may create and change events. RequireAdmin compares the role from the token with this value.")
for _name, _id, _en in [
    ("ErrNotFound", "data tidak ada: event, booking, pembayaran, atau user. Booking milik orang lain juga dijawab dengan error ini. ErrorHandler menjadikannya 404 not_found",
     "the data does not exist: an event, booking, payment or user. Someone else's booking is answered with this error too. ErrorHandler turns it into 404 not_found"),
    ("ErrConflict", "event sudah diubah orang lain sejak dibaca (version berbeda). ErrorHandler menjadikannya 409 version_conflict: baca ulang lalu coba lagi",
     "the event was changed by someone else since it was read (a different version). ErrorHandler turns it into 409 version_conflict: read it again and retry"),
    ("ErrQuotaBelowSold", "quota baru lebih kecil dari tiket yang sudah terjual; PostgreSQL menolaknya lewat CHECK events_sold_check. ErrorHandler menjadikannya 409 quota_below_sold",
     "the new quota is lower than the tickets already sold; PostgreSQL rejects it through CHECK events_sold_check. ErrorHandler turns it into 409 quota_below_sold"),
    ("ErrSoldOut", "tiket yang tersisa tidak cukup untuk pesanan ini. ErrorHandler menjadikannya 409 sold_out",
     "not enough tickets left for this order. ErrorHandler turns it into 409 sold_out"),
    ("ErrSeatTaken", "salah satu kursi yang diminta sudah dipesan (UNIQUE di tabel seats), jadi seluruh pesanan dibatalkan. ErrorHandler menjadikannya 409 seat_taken",
     "one of the requested seats is already booked (the UNIQUE in table seats), so the whole order is rolled back. ErrorHandler turns it into 409 seat_taken"),
    ("ErrInvalidSeat", "nomor kursi lebih besar dari quota event, jadi kursinya tidak ada. ErrorHandler menjadikannya 400 invalid_seat",
     "a seat number is larger than the event's quota, so the seat does not exist. ErrorHandler turns it into 400 invalid_seat"),
    ("ErrInvalidTransition", "perpindahan status yang tidak ada di bookingFlow, misalnya membatalkan booking yang sudah paid. ErrorHandler menjadikannya 409 invalid_transition",
     "a status change that is not in bookingFlow, e.g. cancelling a booking that is already paid. ErrorHandler turns it into 409 invalid_transition"),
    ("ErrNotPayable", "booking tidak bisa dibayar: bukan pending lagi, atau batas waktu bayarnya sudah lewat. ErrorHandler menjadikannya 409 not_payable",
     "the booking cannot be paid: it is no longer pending, or its payment deadline has passed. ErrorHandler turns it into 409 not_payable"),
    ("ErrKeyReused", "Idempotency-Key yang sama dipakai untuk booking lain. ErrorHandler menjadikannya 422 idempotency_key_reused",
     "the same Idempotency-Key was used for another booking. ErrorHandler turns it into 422 idempotency_key_reused"),
    ("ErrPaymentExists", "booking ini sudah punya pembayaran pending atau succeeded (index payments_one_active_per_booking), misalnya dibayar lagi dengan key lain. ErrorHandler menjadikannya 409 payment_exists",
     "this booking already has a pending or succeeded payment (the payments_one_active_per_booking index), e.g. paid again with another key. ErrorHandler turns it into 409 payment_exists"),
    ("ErrBadSignature", "webhook tidak bisa dibuktikan berasal dari payment gateway: timestamp rusak, terlalu lama, atau tanda tangannya tidak cocok. Handler webhook membungkusnya menjadi AppError 401 bad_signature",
     "the webhook cannot be proven to come from the payment gateway: the timestamp is broken or too old, or the signature does not match. The webhook handler wraps it into a 401 bad_signature AppError"),
    ("ErrEmailTaken", "email sudah terdaftar (UNIQUE di tabel users). ErrorHandler menjadikannya 409 email_taken",
     "the email is already registered (the UNIQUE in table users). ErrorHandler turns it into 409 email_taken"),
    ("ErrBadLogin", "email atau password salah. Satu error untuk keduanya, supaya tidak bocor email mana yang terdaftar. ErrorHandler menjadikannya 401 bad_login",
     "wrong email or password. One error for both, so it does not leak which emails are registered. ErrorHandler turns it into 401 bad_login"),
]:
    S("model." + _name, "Error sentinel: " + _id + ".", "Sentinel error: " + _en + ".")

# ---------------- payment ----------------
S("payment.Sign", "Membuat tanda tangan webhook: HMAC-SHA256 dengan secret atas timestamp + \".\" + body, ditulis sebagai hex. Hanya yang tahu secret yang bisa membuatnya. Dipakai payment gateway (di sini cmd/fakepay) dan oleh Verify.",
  "Builds the webhook signature: HMAC-SHA256 with the secret over timestamp + \".\" + body, written as hex. Only someone who knows the secret can make it. Used by the payment gateway (here cmd/fakepay) and by Verify.",
  [("secret bersama payment gateway", "the secret shared with the payment gateway"), ("waktu kirim dalam detik Unix, sebagai teks", "the send time in Unix seconds, as text"), ("byte body yang persis dikirim", "the exact body bytes sent")],
  [("tanda tangan dalam hex", "the signature in hex")])
S("payment.Verify", "Memeriksa webhook di API: timestamp harus angka dan tidak lebih jauh dari tolerance (supaya webhook lama yang direkam orang tidak bisa dikirim ulang), lalu tanda tangan harus sama dengan Sign. "
  "Dibandingkan dengan hmac.Equal, yang waktunya tidak membocorkan berapa huruf yang cocok.",
  "Checks a webhook in the API: the timestamp must be a number and no further away than tolerance (so an old recorded webhook cannot be sent again), then the signature must equal Sign. "
  "It compares with hmac.Equal, whose timing does not leak how many characters match.",
  [("secret bersama payment gateway", "the secret shared with the payment gateway"), ("isi header X-Webhook-Timestamp", "the X-Webhook-Timestamp header"), ("isi header X-Webhook-Signature", "the X-Webhook-Signature header"),
   ("byte body mentah", "the raw body bytes"), ("waktu sekarang (parameter, supaya test bisa memakai waktu tetap)", "the current time (a parameter, so tests can use a fixed time)"), ("selisih waktu maksimal, dari payment.webhook_tolerance", "the maximum time difference, from payment.webhook_tolerance")],
  [("nil kalau valid, atau error yang membungkus model.ErrBadSignature", "nil if valid, or an error wrapping model.ErrBadSignature")])
S("payment.TestVerify", "Test tabel untuk Verify: tanda tangan benar lolos; secret lain, body yang diubah, timestamp 6 menit lalu (toleransi 5 menit), dan timestamp bukan angka harus gagal dengan ErrBadSignature.",
  "A table test for Verify: a correct signature passes; another secret, a changed body, a timestamp 6 minutes old (tolerance 5 minutes) and a timestamp that is not a number must fail with ErrBadSignature.", [OWN_T])
S("payment.secret", "Secret khusus test di TestVerify, panjang dan bukan secret asli.", "A test-only secret in TestVerify, long and not a real secret.")

# ---------------- platform ----------------
S("platform.NewLogger", "Membuat logger slog: key=value saat mode debug, JSON saat release (dan Gin ke release mode). Juga dipasang sebagai logger bawaan, jadi slog.Info dan log.Printf ikut lewat logger ini.",
  "Creates the slog logger: key=value in debug mode, JSON in release (and Gin goes to release mode). It is also set as the default logger, so slog.Info and log.Printf go through it too.",
  [("bagian server dari config (dipakai Mode-nya)", "the server section of the config (its Mode is used)")], [("logger aplikasi", "the app logger")])
S("platform.NewDB", "Membuka PostgreSQL lewat GORM (TranslateError aktif, jadi error UNIQUE dan CHECK bisa dicek dengan errors.Is), mengatur jumlah koneksi maksimal, lalu menjalankan migration. "
  "Log GORM lewat slog: hanya query error dan query yang lebih lambat dari 200ms.",
  "Opens PostgreSQL through GORM (TranslateError on, so UNIQUE and CHECK errors can be checked with errors.Is), sets the maximum connections, then runs the migrations. "
  "GORM logs through slog: only failed queries and queries slower than 200ms.",
  [("bagian database dari config", "the database section of the config"), ("logger aplikasi, untuk log GORM", "the app logger, for GORM's logs")],
  [("koneksi GORM", "the GORM handle"), ("cleanup yang menutup pool koneksi", "a cleanup that closes the connection pool"), ("error kalau database tidak bisa dibuka atau migration gagal", "an error if the database cannot be opened or a migration fails")])
S("platform.NewRedis", "Membuat client Redis dengan batas waktu pendek (dial 1 detik, baca/tulis 200ms: cache hanya mempercepat, lebih baik cepat menyerah lalu ke database), lalu PING untuk memastikan Redis menjawab.",
  "Creates the Redis client with short time limits (dial 1 second, read/write 200ms: the cache only speeds things up, so it is better to give up fast and go to the database), then PINGs to make sure Redis answers.",
  [("bagian redis dari config", "the redis section of the config")],
  [("client Redis", "the Redis client"), ("cleanup yang menutup client", "a cleanup that closes the client"), ("error kalau Redis tidak menjawab", "an error if Redis does not answer")])
S("platform.NewLimiter", "Membuat rate limiter redis_rate dari client Redis. Dibungkus fungsi sendiri supaya Wire bisa memakainya sebagai provider.",
  "Creates the redis_rate limiter from the Redis client. Wrapped in its own func so Wire can use it as a provider.",
  [("client Redis", "the Redis client")], [("rate limiter", "the rate limiter")])

# ---------------- repository: events ----------------
S("repository.EventRepository", "Interface penyimpanan event. Service hanya kenal interface ini, jadi test service bisa memakai repository palsu (fakeEvents).",
  "The event storage interface. Services only know this interface, so service tests can use a fake repository (fakeEvents).")
S("repository.EventGorm", "EventRepository yang menyimpan event di PostgreSQL lewat GORM (tabel events).", "The EventRepository that keeps events in PostgreSQL through GORM (table events).")
S("repository.NewEventGorm", "Constructor EventGorm (dipanggil Wire, dan newEvent di test).", "The EventGorm constructor (called by Wire, and by newEvent in the tests).",
  [OWN_GDB], [("repository event", "the event repository")])
OWN_EV = {
    "List": ("Semua event, urut id.", "All events, ordered by id.", [OWN_CTX], [("daftar event", "the events"), OWN_DBERR]),
    "Get": ("Satu event; model.ErrNotFound kalau id tidak ada.", "One event; model.ErrNotFound if the id does not exist.", [OWN_CTX, OWN_EID],
            [("event-nya", "the event"), ("model.ErrNotFound atau error database", "model.ErrNotFound or a database error")]),
    "Create": ("Menyimpan event baru; ID dan Version (1) terisi setelah berhasil.", "Saves a new event; ID and Version (1) are set on success.", [OWN_CTX, ("event baru", "the new event")], [OWN_ERR]),
}
for _m, (_id, _en, _p, _r) in OWN_EV.items():
    S("repository.EventRepository." + _m, _id, _en, _p, _r)
    S("repository.EventGorm." + _m, "Versi GORM: " + _id[0].lower() + _id[1:], "GORM version: " + _en[0].lower() + _en[1:], _p, _r)
S("repository.EventRepository.Update", "Mengubah event hanya kalau version-nya masih sama dengan yang dibaca client; version naik 1. Error: model.ErrConflict (version berubah), model.ErrQuotaBelowSold, model.ErrNotFound.",
  "Changes an event only if its version still equals the one the client read; version goes up by 1. Errors: model.ErrConflict (the version changed), model.ErrQuotaBelowSold, model.ErrNotFound.",
  [OWN_CTX, ("event dengan ID, data baru, dan version yang dibaca client; diisi ulang dengan baris baru", "the event with its ID, new data and the version the client read; refilled with the new row")], [OWN_ERR])
S("repository.EventGorm.Update", "Optimistic locking dalam satu perintah: UPDATE events SET ..., version = version + 1 WHERE id = ? AND version = ? RETURNING *. Kalau 0 baris berubah, Get membedakan id yang tidak ada (ErrNotFound) "
  "dari version yang sudah berubah (ErrConflict). Kalau CHECK events_sold_check menolak quota baru, ErrQuotaBelowSold.",
  "Optimistic locking in one statement: UPDATE events SET ..., version = version + 1 WHERE id = ? AND version = ? RETURNING *. If 0 rows change, Get tells a missing id (ErrNotFound) "
  "apart from a changed version (ErrConflict). If CHECK events_sold_check rejects the new quota, ErrQuotaBelowSold.",
  [OWN_CTX, ("event dengan ID, data baru, dan version yang dibaca client; diisi ulang lewat RETURNING", "the event with its ID, new data and the version the client read; refilled through RETURNING")], [OWN_ERR])

# ---------------- repository: bookings ----------------
S("repository.BookingRepository", "Interface penyimpanan booking dan kursi: memesan, membaca, membatalkan, melepas yang kedaluwarsa, dan daftar kursi terisi. Dipakai BookingService, PaymentService, dan worker Expirer.",
  "The booking and seat storage interface: book, read, cancel, release expired ones, and list taken seats. Used by BookingService, PaymentService and the Expirer worker.")
S("repository.BookingGorm", "BookingRepository yang menyimpan booking di PostgreSQL (tabel bookings, seats, dan kolom sold di events). Semua aturan anti-race ada di sini, dalam transaksi.",
  "The BookingRepository that keeps bookings in PostgreSQL (tables bookings, seats, and the sold column of events). All the anti-race rules live here, inside transactions.")
S("repository.NewBookingGorm", "Constructor BookingGorm (dipanggil Wire, dan di test).", "The BookingGorm constructor (called by Wire, and in the tests).",
  [OWN_GDB], [("repository booking", "the booking repository")])
OWN_B_BOOK_P = [OWN_CTX, ("booking baru, sudah berisi EventID, UserID, Status, dan ExpiresAt; ID, Quantity, dan Seats diisi di sini", "the new booking, already holding EventID, UserID, Status and ExpiresAt; ID, Quantity and Seats are set here"),
             ("nomor kursi yang dipesan", "the seat numbers to book")]
OWN_B_BOOK_R = [("nil, atau model.ErrSoldOut, ErrSeatTaken, ErrInvalidSeat, ErrNotFound, atau error database", "nil, or model.ErrSoldOut, ErrSeatTaken, ErrInvalidSeat, ErrNotFound, or a database error")]
S("repository.BookingRepository.Book", "Memesan beberapa kursi sekaligus: semuanya berhasil, atau tidak ada yang tersimpan.",
  "Books several seats at once: all of them succeed, or nothing is saved.", OWN_B_BOOK_P, OWN_B_BOOK_R)
S("repository.BookingGorm.Book", "Satu transaksi: (1) UPDATE events SET sold = sold + n WHERE sold + n <= quota AND kursi terbesar <= quota, jadi cek dan tambah tidak bisa diselip request lain; "
  "(2) INSERT booking; (3) INSERT semua kursi dalam satu perintah. Kursi dobel ditolak UNIQUE, menjadi ErrSeatTaken, dan semuanya di-ROLLBACK. Baris event selalu dikunci dulu, jadi tidak ada deadlock.",
  "One transaction: (1) UPDATE events SET sold = sold + n WHERE sold + n <= quota AND the highest seat <= quota, so the check and the add cannot be split by another request; "
  "(2) INSERT the booking; (3) INSERT all seats in one statement. A duplicate seat is rejected by UNIQUE, becomes ErrSeatTaken, and everything is rolled back. The event row is always locked first, so there is no deadlock.",
  OWN_B_BOOK_P, OWN_B_BOOK_R)
S("repository.BookingGorm.whyNot", "Dipanggil saat UPDATE di Book tidak mengubah baris apa pun, untuk mencari sebabnya: event tidak ada (ErrNotFound), nomor kursi di atas quota (ErrInvalidSeat), atau tiket tidak cukup (ErrSoldOut).",
  "Called when the UPDATE in Book changes no row, to find out why: the event does not exist (ErrNotFound), a seat number is above the quota (ErrInvalidSeat), or there are not enough tickets (ErrSoldOut).",
  [OWN_TX, OWN_EID, ("nomor kursi terbesar yang diminta", "the highest requested seat number")],
  [("model.ErrNotFound, ErrInvalidSeat, ErrSoldOut, atau error database", "model.ErrNotFound, ErrInvalidSeat, ErrSoldOut, or a database error")])
OWN_B_ONE = [("booking-nya", "the booking"), ("model.ErrNotFound atau error database", "model.ErrNotFound or a database error")]
S("repository.BookingRepository.Get", "Satu booking beserta nomor kursinya; model.ErrNotFound kalau tidak ada. Tidak memeriksa pemilik: itu tugas service.",
  "One booking with its seat numbers; model.ErrNotFound if missing. It does not check the owner: that is the service's job.", [OWN_CTX, OWN_BID], OWN_B_ONE)
S("repository.BookingGorm.Get", "Versi GORM: membaca baris bookings, lalu nomor kursinya dari tabel seats (urut seat_no) dengan Pluck.",
  "GORM version: reads the bookings row, then its seat numbers from table seats (ordered by seat_no) with Pluck.", [OWN_CTX, OWN_BID], OWN_B_ONE)
OWN_B_LIST = [("booking milik user, terbaru dulu (slice kosong kalau belum ada)", "the user's bookings, newest first (an empty slice if none)"), OWN_DBERR]
S("repository.BookingRepository.ListByUser", "Semua booking milik satu user, yang terbaru dulu, beserta nomor kursinya.",
  "All bookings of one user, newest first, with their seat numbers.", [OWN_CTX, ("id user pemilik", "the owner's user id")], OWN_B_LIST)
S("repository.BookingGorm.ListByUser", "Versi GORM: satu query untuk booking, satu query untuk semua kursinya (booking_id IN ...), bukan satu query per booking, lalu kursi dibagikan ke booking-nya masing-masing.",
  "GORM version: one query for the bookings, one query for all their seats (booking_id IN ...), not one query per booking, then the seats are handed to their bookings.",
  [OWN_CTX, ("id user pemilik", "the owner's user id")], OWN_B_LIST)
OWN_B_CANCEL = [("booking dengan status cancelled dan Seats kosong", "the booking with status cancelled and empty Seats"),
             ("model.ErrNotFound, ErrInvalidTransition, atau error database", "model.ErrNotFound, ErrInvalidTransition, or a database error")]
S("repository.BookingRepository.Cancel", "Membatalkan booking pending dan melepas kursinya. Booking yang bukan pending: model.ErrInvalidTransition.",
  "Cancels a pending booking and frees its seats. A booking that is not pending: model.ErrInvalidTransition.", [OWN_CTX, OWN_BID], OWN_B_CANCEL)
S("repository.BookingGorm.Cancel", "Satu transaksi: kunci baris booking (SELECT ... FOR UPDATE), cek CanMove ke cancelled, lalu release. Kuncinya membuat cancel dan webhook pembayaran untuk booking yang sama tidak bisa berjalan bersamaan.",
  "One transaction: lock the booking row (SELECT ... FOR UPDATE), check CanMove to cancelled, then release. The lock means a cancel and a payment webhook for the same booking cannot run at the same time.",
  [OWN_CTX, OWN_BID], OWN_B_CANCEL)
OWN_B_EXP_P = [OWN_CTX, ("waktu sekarang; booking pending dengan expires_at sebelum ini dilepas", "the current time; pending bookings with expires_at before it are released")]
OWN_B_EXP_R = [("booking yang baru dilepas (dipakai untuk menghapus cache event-nya)", "the bookings just released (used to drop their events' cache)"), OWN_DBERR]
S("repository.BookingRepository.ExpireDue", "Melepas kursi dari booking pending yang sudah lewat expires_at dan menandainya expired.",
  "Frees the seats of pending bookings past expires_at and marks them expired.", OWN_B_EXP_P, OWN_B_EXP_R)
S("repository.BookingGorm.ExpireDue", "Satu transaksi: ambil paling banyak 100 booking yang lewat waktu dengan FOR UPDATE SKIP LOCKED, lalu release masing-masing. Baris yang sedang dikunci worker lain dilewati, "
  "jadi dua worker tidak memproses booking yang sama dan tidak saling menunggu. Urut event_id supaya tidak deadlock.",
  "One transaction: take at most 100 overdue bookings with FOR UPDATE SKIP LOCKED, then release each one. Rows locked by another worker are skipped, "
  "so two workers never process the same booking and do not wait for each other. Ordered by event_id to avoid deadlocks.", OWN_B_EXP_P, OWN_B_EXP_R)
OWN_B_TAKEN = [("nomor kursi terisi, urut (slice kosong kalau belum ada)", "the taken seat numbers, in order (an empty slice if none)"), OWN_DBERR]
S("repository.BookingRepository.TakenSeats", "Nomor kursi yang sudah dipesan di satu event.", "The seat numbers already booked for one event.", [OWN_CTX, OWN_EID], OWN_B_TAKEN)
S("repository.BookingGorm.TakenSeats", "Versi GORM: seat_no dari tabel seats untuk event ini, urut nomor. Kursi dari booking yang dibatalkan atau kedaluwarsa sudah dihapus, jadi tidak ikut.",
  "GORM version: seat_no from table seats for this event, in order. Seats of cancelled or expired bookings were deleted, so they are not included.", [OWN_CTX, OWN_EID], OWN_B_TAKEN)
S("repository.release", "Melepas satu booking di dalam transaksi: kembalikan tiket (sold - quantity), hapus kursinya, lalu ganti status (expired atau cancelled). Urutannya sama dengan Book, baris event dulu baru kursi, supaya tidak deadlock.",
  "Releases one booking inside a transaction: give the tickets back (sold - quantity), delete its seats, then change the status (expired or cancelled). The order matches Book, the event row first and then the seats, to avoid deadlocks.",
  [OWN_TX, ("booking yang dilepas", "the booking to release"), ("status baru: model.StatusExpired atau model.StatusCancelled", "the new status: model.StatusExpired or model.StatusCancelled")], [OWN_ERR])

# ---------------- repository: payments ----------------
S("repository.PaymentRepository", "Interface penyimpanan pembayaran dan Idempotency-Key: mencari pembayaran dari key, menyimpan key dan pembayaran bersama, dan mencatat hasil webhook.",
  "The payment and Idempotency-Key storage interface: find a payment by key, save the key and the payment together, and record the webhook result.")
S("repository.PaymentGorm", "PaymentRepository di PostgreSQL (tabel payments dan idempotency_keys).", "The PaymentRepository in PostgreSQL (tables payments and idempotency_keys).")
S("repository.NewPaymentGorm", "Constructor PaymentGorm (dipanggil Wire).", "The PaymentGorm constructor (called by Wire).", [OWN_GDB], [("repository pembayaran", "the payment repository")])
OWN_P_FIND_R = [("pembayaran yang dulu dibuat dengan key ini", "the payment made earlier with this key"), ("false kalau key belum pernah dipakai", "false if the key was never used"), OWN_DBERR]
S("repository.PaymentRepository.FindByKey", "Pembayaran yang dulu dibuat dengan key ini, supaya request ulang mendapat jawaban yang sama.",
  "The payment made earlier with this key, so a repeated request gets the same answer.", [OWN_CTX, OWN_KEY], OWN_P_FIND_R)
S("repository.PaymentGorm.FindByKey", "Versi GORM: memanggil findByKey dengan koneksi biasa (di luar transaksi).", "GORM version: calls findByKey with the plain handle (outside a transaction).", [OWN_CTX, OWN_KEY], OWN_P_FIND_R)
S("repository.findByKey", "Mencari baris idempotency_keys yang sudah punya payment_id, lalu pembayarannya. Menerima *gorm.DB, jadi bisa dipakai dengan koneksi biasa maupun di dalam transaksi CreateWithKey.",
  "Looks up the idempotency_keys row that already has a payment_id, then its payment. It takes a *gorm.DB, so it works with the plain handle and inside the CreateWithKey transaction.",
  [("koneksi GORM atau transaksi", "the GORM handle or a transaction"), OWN_KEY], OWN_P_FIND_R)
OWN_P_CREATE_P = [OWN_CTX, OWN_KEY, ("pembayaran baru; kalau replayed, diganti dengan pembayaran lama", "the new payment; if replayed, it is replaced with the old payment")]
S("repository.PaymentRepository.CreateWithKey", "Menyimpan key dan pembayaran dalam satu transaksi. Kalau request lain dengan key yang sama lebih dulu, pembayarannya yang dikembalikan.",
  "Saves the key and the payment in one transaction. If another request with the same key came first, its payment is returned.",
  OWN_P_CREATE_P, [("true kalau pembayaran lama yang dikembalikan", "true if the old payment was returned"), ("nil, model.ErrKeyReused, model.ErrPaymentExists, atau error database", "nil, model.ErrKeyReused, model.ErrPaymentExists, or a database error")])
S("repository.PaymentGorm.CreateWithKey", "Satu transaksi: INSERT key ... ON CONFLICT DO NOTHING (kalau transaksi lain baru memasukkan key yang sama, PostgreSQL menunggu sampai selesai). Key sudah ada: kembalikan pembayaran lama. "
  "Belum: INSERT pembayaran, lalu catat payment_id di key. Index satu-pembayaran-aktif menolak pembayaran kedua: ErrPaymentExists, dan key ikut di-ROLLBACK.",
  "One transaction: INSERT the key ... ON CONFLICT DO NOTHING (if another transaction just inserted the same key, PostgreSQL waits until it finishes). Key already there: return the old payment. "
  "Not there: INSERT the payment, then record payment_id on the key. The one-active-payment index rejects a second payment: ErrPaymentExists, and the key is rolled back too.",
  OWN_P_CREATE_P, [("true kalau pembayaran lama yang dikembalikan", "true if the old payment was returned"), ("nil, model.ErrKeyReused, model.ErrPaymentExists, atau error database", "nil, model.ErrKeyReused, model.ErrPaymentExists, or a database error")])
OWN_P_CONF_P = [OWN_CTX, ("id pembayaran dari webhook", "the payment id from the webhook"), ("status dari webhook: succeeded atau failed", "the status from the webhook: succeeded or failed")]
OWN_P_CONF_R = [("result updated atau ignored, beserta pembayarannya", "result updated or ignored, with the payment"), ("model.ErrNotFound atau error database", "model.ErrNotFound or a database error")]
S("repository.PaymentRepository.Confirm", "Mencatat hasil dari webhook, hanya kalau perpindahan statusnya boleh menurut state machine.",
  "Records the result from a webhook, only if the status change is allowed by the state machine.", OWN_P_CONF_P, OWN_P_CONF_R)
S("repository.PaymentGorm.Confirm", "Satu transaksi yang mengunci baris pembayaran (FOR UPDATE), jadi dua webhook yang sama diproses satu per satu; yang kedua dijawab ignored. Kalau succeeded, booking juga dikunci dan menjadi paid; "
  "kalau booking-nya sudah expired atau cancelled, pembayaran menjadi refund_needed.",
  "One transaction that locks the payment row (FOR UPDATE), so two identical webhooks are processed one at a time; the second is answered ignored. If succeeded, the booking is locked too and becomes paid; "
  "if the booking is already expired or cancelled, the payment becomes refund_needed.", OWN_P_CONF_P, OWN_P_CONF_R)

# ---------------- repository: users ----------------
S("repository.UserRepository", "Interface penyimpanan user: membuat akun dan mencari berdasarkan email.", "The user storage interface: create an account and look one up by email.")
S("repository.UserGorm", "UserRepository di PostgreSQL (tabel users).", "The UserRepository in PostgreSQL (table users).")
S("repository.NewUserGorm", "Constructor UserGorm (dipanggil Wire).", "The UserGorm constructor (called by Wire).", [OWN_GDB], [("repository user", "the user repository")])
for _name, _lead_id, _lead_en in [("UserRepository", "", ""), ("UserGorm", "Versi GORM: ", "GORM version: ")]:
    def OWN_low(x, lead):
        return lead + (x[0].lower() + x[1:] if lead else x)
    S(f"repository.{_name}.Create", OWN_low("Menyimpan user baru; email yang sudah ada (UNIQUE) menjadi model.ErrEmailTaken.", _lead_id),
      OWN_low("Saves a new user; an email that exists (UNIQUE) becomes model.ErrEmailTaken.", _lead_en),
      [OWN_CTX, ("user baru; ID, Role, dan CreatedAt terisi setelah berhasil", "the new user; ID, Role and CreatedAt are set on success")],
      [("nil, model.ErrEmailTaken, atau error database", "nil, model.ErrEmailTaken, or a database error")])
    S(f"repository.{_name}.ByEmail", OWN_low("Mencari user berdasarkan email; model.ErrNotFound kalau tidak ada.", _lead_id),
      OWN_low("Finds a user by email; model.ErrNotFound if missing.", _lead_en),
      [OWN_CTX, ("email, sudah huruf kecil", "the email, already lower-case")], [("user-nya", "the user"), ("model.ErrNotFound atau error database", "model.ErrNotFound or a database error")])

# ---------------- repository tests ----------------
S("repository.testDB", "Membuka database khusus test dari env APP_TEST_DATABASE_DSN dan menjalankan migration. Kalau env tidak diisi, test dilewati (SKIP), jadi go test ./... tetap jalan di mana saja.",
  "Opens the test-only database from the APP_TEST_DATABASE_DSN env and runs the migrations. If the env is not set, the test is skipped (SKIP), so go test ./... still runs anywhere.",
  [OWN_T], [("koneksi GORM ke database test; ditutup otomatis setelah test", "the GORM handle for the test database; closed automatically after the test")])
S("repository.newEvent", "Membuat event baru untuk satu test (namanya nama test), jadi test tidak saling mengganggu.",
  "Creates a new event for one test (named after the test), so tests do not get in each other's way.",
  [OWN_T, ("koneksi GORM ke database test", "the GORM handle for the test database"), ("jumlah tiket event", "the event's number of tickets")], [("event yang tersimpan", "the saved event")])
S("repository.pending", "Booking pending untuk test, dengan batas bayar 10 menit lagi.", "A pending booking for tests, with a payment deadline 10 minutes from now.",
  [OWN_EID], [("booking baru, belum disimpan", "a new booking, not saved yet")])
S("repository.TestBookConcurrent", "Test race condition: 100 goroutine bersamaan memperebutkan 10 kursi. Harus tepat 10 berhasil, 90 ditolak ErrSeatTaken atau ErrSoldOut, dan sold = 10 dengan 10 baris kursi.",
  "Race condition test: 100 goroutines at once fight over 10 seats. Exactly 10 must succeed, 90 be rejected with ErrSeatTaken or ErrSoldOut, and sold = 10 with 10 seat rows.", [OWN_T])
S("repository.TestBookAllOrNothing", "Test semua-atau-tidak-sama-sekali: setelah [1, 2] dipesan, pesanan [2, 3] harus gagal ErrSeatTaken, dan kursi 3 tetap kosong serta sold tetap 2.",
  "All-or-nothing test: after [1, 2] is booked, the order [2, 3] must fail with ErrSeatTaken, and seat 3 stays free and sold stays 2.", [OWN_T])

# ---------------- server ----------------
S("server.App", "Semua yang berjalan terus selama aplikasi hidup: server HTTP dan worker Expirer. Dibuat Wire, dijalankan main lewat Run.",
  "Everything that keeps running while the app lives: the HTTP server and the Expirer worker. Built by Wire, run by main through Run.")
S("server.App.Run", "Menjalankan worker dan server HTTP sampai ctx batal (Ctrl+C / SIGTERM) atau server gagal start, lalu berhenti dengan rapi: stop() membatalkan ctx worker (juga saat server gagal start), Shutdown menunggu request yang sedang berjalan (maks. 10 detik), lalu menunggu worker selesai.",
  "Runs the worker and the HTTP server until ctx is cancelled (Ctrl+C / SIGTERM) or the server fails to start, then stops cleanly: stop() cancels the worker's ctx (also when the server failed to start), Shutdown waits for running requests (max 10 seconds), then waits for the worker to finish.",
  [("context dari signal.NotifyContext; batal saat sinyal berhenti datang", "the context from signal.NotifyContext; cancelled when a stop signal arrives")],
  [("nil kalau berhenti normal, atau error kalau server gagal jalan (misalnya port sudah dipakai)", "nil on a normal stop, or an error if the server failed to run (e.g. the port is taken)")])
S("server.NewApp", "Constructor App (dipanggil Wire).", "The App constructor (called by Wire).",
  [("server HTTP dari NewHTTPServer", "the HTTP server from NewHTTPServer"), ("worker yang melepas booking kedaluwarsa", "the worker that releases expired bookings")], [("aplikasi", "the app")])
S("server.NewHTTPServer", "Membuat http.Server dengan batas waktu (header 5 detik, request 10 detik, response 15 detik, keep-alive 60 detik), supaya client yang lambat atau nakal tidak bisa menahan koneksi selamanya.",
  "Creates the http.Server with time limits (headers 5 seconds, request 10 seconds, response 15 seconds, keep-alive 60 seconds), so slow or malicious clients cannot hold a connection forever.",
  [("bagian server dari config (dipakai Addr-nya)", "the server section of the config (its Addr is used)"), ("router Gin sebagai handler", "the Gin router as the handler")], [("server HTTP", "the HTTP server")])
S("server.NewRouter", "Membuat router Gin: nama field JSON untuk validasi, middleware global berurutan (RequestID, Logger, ErrorHandler, Recovery), 404 JSON, lalu route setiap handler dengan middleware login, admin, dan rate limit booking.",
  "Creates the Gin router: JSON field names for validation, the global middleware in order (RequestID, Logger, ErrorHandler, Recovery), a JSON 404, then each handler's routes with the login, admin and booking rate limit middleware.",
  [("logger aplikasi", "the app logger"), ("service auth, untuk RequireLogin", "the auth service, for RequireLogin"), ("rate limiter Redis", "the Redis rate limiter"), ("bagian rate dari config", "the rate section of the config"),
   ("handler health", "the health handler"), ("handler auth", "the auth handler"), ("handler event", "the event handler"), ("handler booking", "the booking handler"), ("handler pembayaran", "the payment handler")],
  [("router siap dipakai http.Server", "the router, ready for http.Server")])

# ---------------- service: auth ----------------
S("service.claims", "Isi token JWT: role user ditambah klaim standar (sub = id user, iat, exp). Role ikut disimpan, jadi middleware tidak perlu bertanya ke database di setiap request.",
  "The JWT token's content: the user's role plus the standard claims (sub = user id, iat, exp). The role is stored in it, so the middleware does not have to ask the database on every request.")
S("service.AuthService", "Logika akun: register, login, dan memeriksa token JWT. Memegang repository user, secret JWT, umur token, dan hash palsu untuk login dengan email yang tidak ada.",
  "The account logic: register, login, and checking JWT tokens. It holds the user repository, the JWT secret, the token lifetime, and a fake hash for logins with an unknown email.")
S("service.NewAuthService", "Constructor AuthService (dipanggil Wire). Membuat dummyHash sekali di awal dengan bcrypt.",
  "The AuthService constructor (called by Wire). It makes dummyHash once at the start with bcrypt.",
  [("repository user", "the user repository"), ("bagian auth dari config: secret dan umur token", "the auth section of the config: the secret and token lifetime")], [("service auth", "the auth service")])
S("service.AuthService.Register", "Membuat akun: password di-hash dengan bcrypt, email dirapikan (spasi dibuang, huruf kecil), lalu disimpan. Email yang sudah ada menjadi model.ErrEmailTaken (409).",
  "Creates an account: the password is hashed with bcrypt, the email is tidied (spaces trimmed, lower-case), then saved. An email that exists becomes model.ErrEmailTaken (409).",
  [OWN_CTX, ("email dan password dari body", "the email and password from the body")],
  [("user baru (role customer)", "the new user (role customer)"), ("model.ErrEmailTaken atau error lain", "model.ErrEmailTaken or another error")])
S("service.AuthService.Login", "Memeriksa email dan password, lalu membuat token JWT HS256 berisi id dan role, berlaku selama auth.token_ttl. Email yang tidak ada tetap menjalankan bcrypt dengan dummyHash, "
  "supaya waktu jawabnya sama dan penyerang tidak bisa menebak email mana yang terdaftar.",
  "Checks the email and password, then makes an HS256 JWT token holding the id and role, valid for auth.token_ttl. An unknown email still runs bcrypt with dummyHash, "
  "so the answer takes the same time and an attacker cannot guess which emails are registered.",
  [OWN_CTX, ("email dan password dari body", "the email and password from the body")],
  [("token JWT yang sudah ditandatangani", "the signed JWT token"), ("model.ErrBadLogin (401) atau error lain", "model.ErrBadLogin (401) or another error")])
S("service.AuthService.ParseToken", "Memeriksa tanda tangan dan masa berlaku token: hanya HS256, dan token tanpa exp ditolak. Dipakai RequireLogin.",
  "Checks the token's signature and expiry: only HS256, and a token without exp is rejected. Used by RequireLogin.",
  [("token dari header Authorization, tanpa \"Bearer \"", "the token from the Authorization header, without \"Bearer \"")],
  [("id user dari klaim sub", "the user id from the sub claim"), ("role user", "the user's role"), ("error kalau token palsu, kedaluwarsa, atau rusak", "an error if the token is forged, expired or broken")])

# ---------------- service: bookings ----------------
S("service.BookingService", "Aturan memesan tiket: booking baru berstatus pending dengan batas bayar, hanya pemilik yang boleh melihat dan membatalkan, dan cache event dihapus setiap kali sold berubah.",
  "The ticket booking rules: a new booking is pending with a payment deadline, only the owner may view and cancel it, and the event cache is dropped every time sold changes.")
S("service.NewBookingService", "Constructor BookingService (dipanggil Wire).", "The BookingService constructor (called by Wire).",
  [("repository booking", "the booking repository"), OWN_CACHE, (OWN_BOOKCFG[0] + " (dipakai hold_ttl-nya)", OWN_BOOKCFG[1] + " (its hold_ttl is used)")], [("service booking", "the booking service")])
S("service.BookingService.Book", "Membuat booking pending milik userID, dengan ExpiresAt = sekarang + hold_ttl, lalu memesan kursinya lewat repository. Berhasil: cache event dihapus karena sold berubah.",
  "Creates a pending booking owned by userID, with ExpiresAt = now + hold_ttl, then books its seats through the repository. On success the event cache is dropped because sold changed.",
  [OWN_CTX, OWN_UID, OWN_EID, ("nomor kursi dari body", "the seat numbers from the body")],
  [("booking baru dengan ID, kursi, dan expires_at", "the new booking with ID, seats and expires_at"), ("model.ErrSoldOut, ErrSeatTaken, ErrInvalidSeat, ErrNotFound, atau error database", "model.ErrSoldOut, ErrSeatTaken, ErrInvalidSeat, ErrNotFound, or a database error")])
S("service.BookingService.Get", "Satu booking, hanya untuk pemiliknya. Booking milik orang lain dijawab model.ErrNotFound (404), bukan 403, supaya tidak bocor bahwa id itu ada.",
  "One booking, only for its owner. Someone else's booking is answered model.ErrNotFound (404), not 403, so it does not leak that the id exists.",
  [OWN_CTX, OWN_UID, OWN_BID], [("booking-nya", "the booking"), ("model.ErrNotFound atau error database", "model.ErrNotFound or a database error")])
S("service.BookingService.ListMine", "Semua booking milik user yang login, terbaru dulu.", "All bookings of the logged-in user, newest first.",
  [OWN_CTX, OWN_UID], [("daftar booking", "the bookings"), OWN_DBERR])
S("service.BookingService.Cancel", "Membatalkan booking: cek pemilik dulu lewat Get, lalu repository membatalkan dan melepas kursinya (hanya kalau masih pending). Berhasil: cache event dihapus.",
  "Cancels a booking: first checks the owner through Get, then the repository cancels it and frees its seats (only while still pending). On success the event cache is dropped.",
  [OWN_CTX, OWN_UID, OWN_BID], [("booking yang sudah cancelled", "the cancelled booking"), ("model.ErrNotFound, ErrInvalidTransition (409), atau error database", "model.ErrNotFound, ErrInvalidTransition (409), or a database error")])
S("service.BookingService.TakenSeats", "Nomor kursi yang sudah dipesan di satu event, untuk GET /events/:id/seats.", "The seat numbers already booked for one event, for GET /events/:id/seats.",
  [OWN_CTX, OWN_EID], [("nomor kursi terisi", "the taken seat numbers"), OWN_DBERR])

# ---------------- service: cache ----------------
S("service.EventCache", "Salinan detail event di Redis (pola cache-aside). Umurnya pendek (cache.event_ttl) dan dihapus setiap kali sold atau isi event berubah. Redis bermasalah tidak membuat request gagal: hanya dicatat di log.",
  "A copy of event details in Redis (the cache-aside pattern). It lives briefly (cache.event_ttl) and is dropped every time sold or the event's content changes. A Redis problem does not fail the request: it is only logged.")
S("service.NewEventCache", "Constructor EventCache (dipanggil Wire).", "The EventCache constructor (called by Wire).",
  [("client Redis", "the Redis client"), ("bagian cache dari config (event_ttl)", "the cache section of the config (event_ttl)")], [("cache event", "the event cache")])
S("service.eventKey", "Key Redis untuk satu event: awalan nama app dan versi bentuk data, contoh \"booking:event:v1:7\". Kalau bentuk struct Event berubah, cukup naikkan v1 supaya salinan lama tidak terbaca.",
  "The Redis key for one event: the app name prefix and the data shape version, e.g. \"booking:event:v1:7\". If the Event struct changes shape, bump v1 so old copies are not read.",
  [OWN_EID], [("key Redis", "the Redis key")])
S("service.EventCache.Get", "Membaca event dari Redis. Tidak ada (redis.Nil), Redis bermasalah, atau JSON rusak semuanya dianggap MISS, jadi pemanggil membaca dari database.",
  "Reads an event from Redis. Missing (redis.Nil), a Redis problem, or broken JSON all count as a MISS, so the caller reads from the database.",
  [OWN_CTX, OWN_EID], [("event dari cache", "the event from the cache"), ("true kalau HIT", "true on a HIT")])
S("service.EventCache.Set", "Menyimpan event ke Redis sebagai JSON, dengan umur cache.event_ttl. Kalau gagal, hanya dicatat di log.",
  "Stores an event in Redis as JSON, with a lifetime of cache.event_ttl. If it fails, it is only logged.",
  [OWN_CTX, ("event yang disimpan", "the event to store")])
S("service.EventCache.Forget", "Menghapus salinan event dari Redis. Dipanggil setelah booking, cancel, expire, dan update event, supaya detail event (sold, quota) tidak basi lebih lama dari perlu.",
  "Deletes event copies from Redis. Called after a booking, cancel, expiry and event update, so the event details (sold, quota) do not stay stale longer than needed.",
  [OWN_CTX, ("satu atau lebih id event", "one or more event ids")])

# ---------------- service: events ----------------
S("service.EventService", "Aturan bisnis event: daftar, detail dengan cache Redis, membuat, dan mengubah dengan version. Tidak tahu apa-apa soal HTTP.",
  "The event business rules: list, details with the Redis cache, create, and change with a version. It knows nothing about HTTP.")
S("service.NewEventService", "Constructor EventService (dipanggil Wire).", "The EventService constructor (called by Wire).",
  [("repository event", "the event repository"), ("cache event di Redis", "the event cache in Redis")], [("service event", "the event service")])
S("service.EventService.List", "Semua event, langsung dari database.", "All events, straight from the database.", [OWN_CTX], [("daftar event", "the events"), OWN_DBERR])
S("service.EventService.Get", "Detail satu event: cek Redis dulu (hit = true); kalau tidak ada, baca database lalu simpan ke Redis. Handler memakai hit untuk header X-Cache.",
  "One event's details: check Redis first (hit = true); if missing, read the database and store it in Redis. The handler uses hit for the X-Cache header.",
  [OWN_CTX, OWN_EID], [("event-nya", "the event"), ("true kalau dari Redis", "true if it came from Redis"), ("model.ErrNotFound atau error database", "model.ErrNotFound or a database error")])
S("service.EventService.Create", "Membuat event baru dari input (nama dirapikan), sold 0 dan version 1.", "Creates a new event from the input (name trimmed), sold 0 and version 1.",
  [OWN_CTX, ("data event dari body", "the event data from the body")], [("event yang tersimpan", "the saved event"), OWN_DBERR])
S("service.EventService.Update", "Mengubah event dengan version dari client (optimistic locking). Berhasil: cache event dihapus. Gagal: ErrConflict (409), ErrQuotaBelowSold (409), atau ErrNotFound (404).",
  "Changes an event with the version from the client (optimistic locking). On success the event cache is dropped. On failure: ErrConflict (409), ErrQuotaBelowSold (409) or ErrNotFound (404).",
  [OWN_CTX, OWN_EID, ("data baru dan version yang dibaca client", "the new data and the version the client read")],
  [("event setelah diubah, dengan version baru", "the event after the change, with the new version"), ("model.ErrConflict, ErrQuotaBelowSold, ErrNotFound, atau error database", "model.ErrConflict, ErrQuotaBelowSold, ErrNotFound, or a database error")])

# ---------------- service: payments ----------------
S("service.PaymentService", "Aturan membayar booking: hanya pemilik, satu pembayaran per Idempotency-Key, dan mencatat hasil webhook dari payment gateway.",
  "The rules for paying a booking: only the owner, one payment per Idempotency-Key, and recording webhook results from the payment gateway.")
S("service.NewPaymentService", "Constructor PaymentService (dipanggil Wire, dan TestPay dengan repository palsu).", "The PaymentService constructor (called by Wire, and by TestPay with fake repositories).",
  [("repository booking", "the booking repository"), ("repository event, untuk harga tiket", "the event repository, for the ticket price"), ("repository pembayaran", "the payment repository")],
  [("service pembayaran", "the payment service")])
S("service.PaymentService.Pay", "Membuat pembayaran pending satu kali untuk satu key: (1) hanya pemilik booking, (2) key yang pernah dipakai mendapat pembayaran yang sama, (3) booking harus pending dan belum lewat batas waktu, "
  "(4) total = harga tiket x jumlah kursi, (5) key dan pembayaran disimpan bersama. Hasil akhirnya datang nanti lewat webhook.",
  "Creates a pending payment once per key: (1) only the booking's owner, (2) a key used before gets the same payment, (3) the booking must be pending and not past its deadline, "
  "(4) total = ticket price x number of seats, (5) the key and payment are saved together. The final result arrives later through the webhook.",
  [OWN_CTX, OWN_UID, OWN_KEY, OWN_BID],
  [("pembayaran (baru, atau yang dulu dibuat dengan key ini)", "the payment (new, or the one made earlier with this key)"), ("true kalau ini jawaban ulangan untuk key yang sama", "true if this is a replayed answer for the same key"),
   ("model.ErrNotFound, ErrNotPayable, ErrKeyReused, ErrPaymentExists, atau error database", "model.ErrNotFound, ErrNotPayable, ErrKeyReused, ErrPaymentExists, or a database error")])
S("service.sameBooking", "Satu key hanya untuk satu booking: kalau pembayaran dari key ini milik booking lain, model.ErrKeyReused (422).",
  "One key is for one booking only: if the payment of this key belongs to another booking, model.ErrKeyReused (422).",
  [("pembayaran yang ditemukan atau baru dibuat", "the payment found or just created"), ("id booking di URL", "the booking id in the URL"), ("diteruskan apa adanya kalau cocok", "passed through as is if it matches")],
  [("pembayaran, atau kosong kalau tidak cocok", "the payment, or empty if it does not match"), ("replayed, atau false kalau tidak cocok", "replayed, or false if it does not match"), ("nil atau model.ErrKeyReused", "nil or model.ErrKeyReused")])
S("service.PaymentService.HandleWebhook", "Mencatat hasil pembayaran dari webhook yang tanda tangannya sudah diperiksa handler. Logikanya (state machine, kunci baris, refund_needed) ada di repository Confirm.",
  "Records the payment result from a webhook whose signature the handler already checked. The logic (state machine, row locks, refund_needed) lives in the repository's Confirm.",
  [OWN_CTX, ("isi webhook: payment_id dan status", "the webhook content: payment_id and status")],
  [("result updated atau ignored, beserta pembayarannya", "result updated or ignored, with the payment"), ("model.ErrNotFound atau error database", "model.ErrNotFound or a database error")])

# ---------------- service tests ----------------
S("service.TestPay", "Test tabel untuk Pay dengan repository palsu: pemilik bisa bayar, key yang sama mendapat jawaban ulangan, key yang sama untuk booking lain ErrKeyReused, bukan pemilik ErrNotFound, "
  "hold lewat dan sudah paid ErrNotPayable. Jumlahnya harus 2 kursi x 150000.",
  "A table test for Pay with fake repositories: the owner can pay, the same key gets a replayed answer, the same key for another booking ErrKeyReused, not the owner ErrNotFound, "
  "an expired hold and an already paid booking ErrNotPayable. The amount must be 2 seats x 150000.", [OWN_T])
S("service.fakeBookings", "BookingRepository palsu di memori untuk TestPay. Interface-nya di-embed, jadi cukup menulis Get; method lain panic kalau terpanggil (tanda test-nya salah).",
  "A fake in-memory BookingRepository for TestPay. The interface is embedded, so only Get has to be written; other methods panic if called (a sign the test is wrong).")
S("service.fakeBookings.Get", "Booking dari map rows; model.ErrNotFound kalau id tidak ada.", "A booking from the rows map; model.ErrNotFound if the id is not there.",
  [("context (tidak dipakai)", "the context (unused)"), OWN_BID], [("booking-nya", "the booking"), ("nil atau model.ErrNotFound", "nil or model.ErrNotFound")])
S("service.fakeEvents", "EventRepository palsu untuk TestPay: setiap event berharga 150000.", "A fake EventRepository for TestPay: every event costs 150000.")
S("service.fakeEvents.Get", "Selalu mengembalikan event dengan id itu dan harga 150000.", "Always returns an event with that id and price 150000.",
  [("context (tidak dipakai)", "the context (unused)"), OWN_EID], [("event palsu", "the fake event"), ("selalu nil", "always nil")])
S("service.fakePayments", "PaymentRepository palsu untuk TestPay: pembayaran disimpan di map byKey.", "A fake PaymentRepository for TestPay: payments are kept in the byKey map.")
S("service.fakePayments.FindByKey", "Pembayaran dari map byKey.", "The payment from the byKey map.",
  [("context (tidak dipakai)", "the context (unused)"), OWN_KEY], [("pembayaran untuk key ini", "the payment for this key"), ("true kalau key ada di map", "true if the key is in the map"), ("selalu nil", "always nil")])
S("service.fakePayments.CreateWithKey", "Memberi pembayaran ID berikutnya dan menyimpannya di map byKey. Tidak pernah replayed.",
  "Gives the payment the next ID and stores it in the byKey map. Never replayed.",
  [("context (tidak dipakai)", "the context (unused)"), OWN_KEY, ("pembayaran baru; ID diisi di sini", "the new payment; its ID is set here")], [("selalu false", "always false"), ("selalu nil", "always nil")])

# ---------------- worker ----------------
S("worker.Expirer", "Pekerja di belakang layar yang melepas kursi dari booking yang tidak dibayar sampai batas waktunya, lalu menghapus cache event-nya.",
  "A background worker that frees the seats of bookings not paid before their deadline, then drops their events' cache.")
S("worker.NewExpirer", "Constructor Expirer (dipanggil Wire).", "The Expirer constructor (called by Wire).",
  [("repository booking", "the booking repository"), OWN_CACHE, (OWN_BOOKCFG[0] + " (dipakai expire_every-nya)", OWN_BOOKCFG[1] + " (its expire_every is used)")], [("worker Expirer", "the Expirer worker")])
S("worker.Expirer.Run", "Setiap booking.expire_every memanggil ExpireDue, lalu menghapus cache event dari booking yang dilepas. Berhenti saat ctx dibatalkan (server berhenti). Error hanya dicatat; putaran berikutnya mencoba lagi.",
  "Every booking.expire_every it calls ExpireDue, then drops the event cache of the released bookings. It stops when ctx is cancelled (the server stops). Errors are only logged; the next round tries again.",
  [("context aplikasi; batal saat server berhenti", "the app context; cancelled when the server stops")])

# ---------------- package names ----------------
for _path, _id, _en in [
    ("cmd/api", "program utama server API: main.go", "the main API server program: main.go"),
    ("cmd/fakepay", "payment gateway palsu yang mengirim webhook bertanda tangan", "a fake payment gateway that sends signed webhooks"),
    ("internal/apperror", "AppError: error yang membawa status HTTP, code, dan pesan", "AppError: an error carrying an HTTP status, code and message"),
    ("internal/config", "membaca dan memeriksa config (Viper)", "loading and checking the config (Viper)"),
    ("internal/di", "perakitan dependency dengan Wire", "dependency wiring with Wire"),
    ("internal/handler", "handler HTTP: baca request, panggil service, tulis response", "HTTP handlers: read the request, call a service, write the response"),
    ("internal/logging", "logger per request lewat context", "the per-request logger through the context"),
    ("internal/middleware", "middleware: request ID, log, error, login, admin, rate limit", "middleware: request ID, logging, errors, login, admin, rate limit"),
    ("internal/migrations", "file migration SQL dan cara menjalankannya (goose)", "the SQL migration files and how they run (goose)"),
    ("internal/model", "model tabel, input request, status, state machine, dan error sentinel", "table models, request inputs, statuses, state machines and sentinel errors"),
    ("internal/payment", "tanda tangan HMAC untuk webhook pembayaran", "HMAC signatures for payment webhooks"),
    ("internal/platform", "koneksi ke PostgreSQL dan Redis, rate limiter, logger", "connections to PostgreSQL and Redis, the rate limiter, the logger"),
    ("internal/repository", "penyimpanan data di PostgreSQL lewat GORM, termasuk transaksi anti-race", "data storage in PostgreSQL through GORM, including the anti-race transactions"),
    ("internal/server", "router Gin, http.Server, dan App yang menjalankan server dan worker", "the Gin router, http.Server, and the App that runs the server and worker"),
    ("internal/service", "logika bisnis: event (cache), booking, pembayaran, akun dan token", "business logic: events (cache), bookings, payments, accounts and tokens"),
    ("internal/worker", "worker di belakang layar yang melepas booking kedaluwarsa", "the background worker that releases expired bookings"),
]:
    S("pkg:booking/" + _path, "Package project ini: " + _id + ".", "This project's package: " + _en + ".")

# fields of the unnamed struct in var known (middleware/errors.go)
S("middleware.known.err", "Error dari package model yang dicari, misalnya model.ErrSoldOut. Dicocokkan dengan errors.Is, jadi error yang sudah dibungkus %w tetap dikenali.",
  "The model error to look for, e.g. model.ErrSoldOut. Matched with errors.Is, so an error wrapped with %w is still recognised.")
S("middleware.known.status", "Status HTTP untuk error itu, misalnya http.StatusConflict (409).", "The HTTP status for that error, e.g. http.StatusConflict (409).")
S("middleware.known.code", "Kode error yang stabil untuk program client, misalnya \"sold_out\". Client sebaiknya memeriksa ini, bukan message.",
  "A stable error code for client programs, e.g. \"sold_out\". Clients should check this, not the message.")
S("middleware.known.message", "Kalimat untuk manusia di response, misalnya \"not enough tickets left\".", "The human-readable sentence in the response, e.g. \"not enough tickets left\".")
