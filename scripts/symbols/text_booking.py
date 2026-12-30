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


# ---------------- words being written (merged into this file when done) ----------------
for _f in ('lib.py', 'own.py'):
    _p = '/home/jason/golang-development/dari-nol-wip/booking/sym/' + _f
    try:
        exec(open(_p, encoding='utf-8').read())
    except FileNotFoundError:
        pass
