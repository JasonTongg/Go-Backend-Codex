"""Words for the struct tag popups (gen.py): the tag key, the name inside its value, and every option.

Every behaviour described here was checked in the library sources in the module cache:
- binding: go-playground/validator v10.30.1 baked_in.go. required = not the zero value (hasValue); min/max/
  gte/lte/gt on a string count characters with utf8.RuneCountInString, on numbers compare the value.
- form default=: gin v1.12.0 binding/form_mapping.go uses the default when the key is missing *or* empty.
- gorm: gorm v1.31.2 schema (an int/uint primary key becomes autoIncrement; default:N is parsed for ints and
  used when the field is zero on Create), naming.go (index idx_<table>_<column>), postgres driver v1.6.3
  (size:N on a string = varchar(N), an auto-increment uint = bigserial).
- bcrypt (x/crypto v0.62.0): GenerateFromPassword returns ErrPasswordTooLong above 72 bytes.
An unknown key or option stops gen.py, so nothing here is guessed.
"""
import re

LIB = {
    'json': 'encoding/json',
    'binding': 'github.com/go-playground/validator/v10',
    'gorm': 'gorm.io/gorm',
    'form': 'github.com/gin-gonic/gin/binding',
    'mapstructure': 'github.com/go-viper/mapstructure/v2',
}
EXAMPLE = {
    'json': 'json:"name"', 'binding': 'binding:"required,min=2"', 'gorm': 'gorm:"size:100;not null"',
    'form': 'form:"limit,default=10"', 'mapstructure': 'mapstructure:"request_timeout"',
}
KEY = {
    'json': ('Tag json dibaca encoding/json: nama key di JSON untuk field ini. Gin memakainya saat c.JSON menulis response '
             'dan saat ShouldBindJSON membaca body; project ini juga memakainya saat menyimpan dan membaca cache Redis '
             '(json.Marshal / json.Unmarshal), dan validation.fieldName memakainya sebagai nama field di pesan error. '
             'Contoh: Price int64 `json:"price"` menjadi {"price": 15000}.',
             'Read by encoding/json: the key name in JSON for this field. Gin uses it when c.JSON writes a response and '
             'when ShouldBindJSON reads a body; this project also uses it for the Redis cache (json.Marshal / '
             'json.Unmarshal), and validation.fieldName uses it as the field name in error messages. '
             'Example: Price int64 `json:"price"` becomes {"price": 15000}.'),
    'binding': ('Tag binding berisi aturan validasi go-playground/validator v10 (Gin memakai nama tag binding, bukan validate). '
                'Aturan dicek setelah ShouldBindJSON atau ShouldBindQuery mengisi struct. Kalau ada yang gagal, hasilnya '
                'validator.ValidationErrors, yang di project ini dijawab 400 oleh ErrorHandler dengan kalimat per field dalam '
                'bahasa client. Aturan dipisah koma.',
                'Validation rules for go-playground/validator v10 (Gin uses the tag name binding, not validate). They run after '
                'ShouldBindJSON or ShouldBindQuery fill the struct. If one fails the result is validator.ValidationErrors, '
                'which ErrorHandler answers here with 400 and one sentence per field in the client\'s language. Rules are '
                'separated by commas.'),
    'gorm': ('Tag gorm dibaca GORM saat menyusun schema model: AutoMigrate memakainya untuk tipe kolom, NOT NULL, DEFAULT, '
             'primary key, dan index; Create dan query memakainya untuk primary key dan nilai default. Opsi dipisah titik koma.',
             'Read by GORM when it builds the model schema: AutoMigrate uses it for column types, NOT NULL, DEFAULT, the '
             'primary key and indexes; Create and queries use it for the primary key and defaults. Options are separated by semicolons.'),
    'form': ('Tag form dibaca Gin saat ShouldBindQuery (query string) dan ShouldBind untuk form: field diisi dari parameter '
             'dengan nama itu. Opsi default= dipakai kalau parameter tidak ada atau kosong. validation.fieldName juga memakai '
             'namanya di pesan error.',
             'Read by Gin in ShouldBindQuery (query string) and ShouldBind for forms: the field is filled from the parameter '
             'with that name. The default= option is used when the parameter is missing or empty. validation.fieldName also '
             'uses the name in error messages.'),
    'mapstructure': ('Tag mapstructure dibaca viper.Unmarshal (lewat library go-viper/mapstructure): nama key config yang '
                     'mengisi field ini. Contoh: `mapstructure:"request_timeout"` membaca request_timeout di config.yaml.',
                     'Read by viper.Unmarshal (through the go-viper/mapstructure library): the config key that fills this '
                     'field. Example: `mapstructure:"request_timeout"` reads request_timeout from config.yaml.'),
}
TABLE = {'User': 'users', 'Product': 'products'}


def snake(s):
    return re.sub(r'(?<=[a-z0-9])([A-Z])', r'_\1', s).lower()


def kind_of(under):
    if under == 'string':
        return 'string'
    if re.fullmatch(r'u?int(8|16|32|64)?', under):
        return 'number'
    return 'other'


def key_words(key):
    return KEY[key]


def name_words(key, t, v, sections):
    F = t['field']
    if key == 'json':
        if v == '-':
            base = (f'"-" berarti field {F} tidak pernah ikut JSON: tidak ditulis ke response atau cache, dan tidak dibaca dari body.',
                    f'"-" means field {F} never takes part in JSON: it is not written to responses or the cache and not read from a body.')
            if F == 'PasswordHash':
                why = ('Di sini dipakai supaya hash password tidak pernah terkirim ke client.',
                       'Here it keeps the password hash from ever reaching a client.')
            else:
                why = (f'Di test ini: fieldName harus mengembalikan "" untuk field seperti ini, jadi pesan error memakai nama Go ({F}).',
                       f'In this test: fieldName must return "" for such a field, so error messages use the Go name ({F}).')
            return base[0] + ' ' + why[0], base[1] + ' ' + why[1]
        return (f'Di JSON, field {F} ditulis dan dibaca dengan nama "{v}", misalnya {{"{v}": …}}.',
                f'In JSON, field {F} is written and read under the name "{v}", e.g. {{"{v}": …}}.')
    if key == 'form':
        ex = {'q': 'kopi'}.get(v, '2')
        return (f'Field {F} diisi dari query string ?{v}=…, misalnya /products?{v}={ex}.',
                f'Field {F} is filled from the query string ?{v}=…, e.g. /products?{v}={ex}.')
    if key == 'mapstructure':
        if t['owner'] == 'Config':
            return (f'Field {F} diisi dari bagian {v}: di config.yaml.', f'Field {F} is filled from the {v}: section of config.yaml.')
        sec = sections[t['owner']]
        env = f'APP_{sec}_{v}'.upper()
        return (f'Field {F} diisi dari key {sec}.{v} di config.yaml, dan bisa ditimpa environment variable {env}.',
                f'Field {F} is filled from the key {sec}.{v} in config.yaml, and can be overridden by the environment variable {env}.')
    raise KeyError(f'no words for the name in tag {key}')


def opt_words(key, opt, param, t, name):
    F, k = t['field'], kind_of(t['under'])
    if key == 'binding':
        if opt == 'required' and k == 'string':
            return (f'required: {F} wajib diisi; string kosong "" ditolak.', f'required: {F} must be set; an empty string "" is rejected.')
        if opt == 'required' and k == 'number':
            return (f'required: {F} wajib diisi dan tidak boleh 0, karena validator menganggap nilai nol sebagai kosong.',
                    f'required: {F} must be set and cannot be 0, because the validator treats the zero value as empty.')
        if opt == 'email':
            return (f'email: {F} harus berupa alamat email yang valid, misalnya budi@example.com.',
                    f'email: {F} must be a valid email address, e.g. budi@example.com.')
        if opt in ('min', 'max') and k == 'string':
            word = ('minimal', 'at least') if opt == 'min' else ('maksimal', 'at most')
            i = (f'{opt}={param}: panjang {F} {word[0]} {param} karakter. Untuk string, validator menghitung karakter (rune), bukan byte.',
                 f'{opt}={param}: {F} must be {word[1]} {param} characters long. For strings the validator counts characters (runes), not bytes.')
            if opt == 'max' and t['field'] == 'Password' and param == '72':
                i = (i[0] + ' Perhatikan: bcrypt menolak password di atas 72 byte (ErrPasswordTooLong), dan huruf non-ASCII memakai lebih '
                     'dari 1 byte, jadi 72 karakter belum tentu ≤ 72 byte.',
                     i[1] + ' Note: bcrypt rejects passwords over 72 bytes (ErrPasswordTooLong), and non-ASCII letters take more than '
                     '1 byte, so 72 characters are not always ≤ 72 bytes.')
            return i
        if opt in ('min', 'max', 'gt', 'gte', 'lte') and k == 'number':
            sym = {'min': '≥', 'gte': '≥', 'max': '≤', 'lte': '≤', 'gt': '>'}[opt]
            return (f'{opt}={param}: nilai {F} harus {sym} {param}.', f'{opt}={param}: {F} must be {sym} {param}.')
    if key == 'form' and opt == 'default':
        return (f'default={param}: kalau ?{name} tidak dikirim atau kosong (?{name}=), Gin mengisi {F} dengan {param}.',
                f'default={param}: if ?{name} is missing or empty (?{name}=), Gin sets {F} to {param}.')
    if key == 'gorm':
        table, col = TABLE[t['owner']], snake(F)
        if opt == 'primaryKey':
            return (f'primaryKey: {F} adalah primary key tabel {table}. Karena tipenya {t["type"]}, GORM juga menjadikannya auto increment; '
                    'di PostgreSQL kolomnya bigserial dan ID diisi database saat Create.',
                    f'primaryKey: {F} is the primary key of table {table}. Since its type is {t["type"]}, GORM also makes it auto-increment; '
                    'in PostgreSQL the column is bigserial and the database fills the ID on Create.')
        if opt == 'size' and k == 'string':
            return (f'size:{param}: kolom {col} bertipe varchar({param}) di PostgreSQL; teks lebih dari {param} karakter ditolak database.',
                    f'size:{param}: column {col} is varchar({param}) in PostgreSQL; text longer than {param} characters is rejected by the database.')
        if opt == 'uniqueIndex':
            return (f'uniqueIndex: AutoMigrate membuat unique index idx_{table}_{col}, jadi tidak boleh ada dua baris {table} dengan {col} '
                    'yang sama. Insert yang kembar menghasilkan gorm.ErrDuplicatedKey (karena TranslateError: true).',
                    f'uniqueIndex: AutoMigrate creates the unique index idx_{table}_{col}, so no two {table} rows may share a {col}. '
                    'A duplicate insert returns gorm.ErrDuplicatedKey (because of TranslateError: true).')
        if opt == 'not null':
            return (f'not null: kolom {col} diberi NOT NULL, jadi database menolak NULL. String kosong "" atau angka 0 tetap boleh, karena itu bukan NULL.',
                    f'not null: column {col} gets NOT NULL, so the database rejects NULL. An empty string "" or 0 is still allowed: they are not NULL.')
        if opt == 'default':
            return (f'default:{param}: AutoMigrate membuat kolom {col} dengan DEFAULT {param}. Saat Create, kalau {F} bernilai nol, GORM mengisinya dengan {param}.',
                    f'default:{param}: AutoMigrate creates column {col} with DEFAULT {param}. On Create, if {F} is zero, GORM uses {param}.')
    if key == 'json' and opt == 'omitempty':
        return (f'omitempty: kalau {F} kosong ("" untuk string), key "{name}" tidak ditulis ke JSON sama sekali.',
                f'omitempty: if {F} is empty ("" for a string), the key "{name}" is left out of the JSON entirely.')
    if key == 'json' and opt == 'omitzero':
        return (f'omitzero (Go 1.24+): kalau {F} bernilai nol, key "{name}" tidak ditulis ke JSON. Untuk time.Time, "nol" dicek dengan '
                'method IsZero (waktu kosong), hal yang tidak bisa dilakukan omitempty.',
                f'omitzero (Go 1.24+): if {F} is the zero value, the key "{name}" is left out of the JSON. For time.Time, "zero" is checked '
                'with its IsZero method (an empty time), which omitempty cannot do.')
    if key == 'binding' and opt == 'required' and t['under'].startswith('[]'):
        return (f'required: {F} wajib ada. Untuk slice artinya tidak nil: key yang tidak dikirim atau null ditolak, tapi daftar kosong [] lolos.',
                f'required: {F} must be present. For a slice this means not nil: a missing key or null is rejected, but an empty list [] passes.')
    if key == 'binding' and opt == 'dive':
        return (f'dive: validator juga masuk ke setiap elemen {F} dan mengecek aturan di dalamnya (di sini tag binding struct elemennya). '
                'Kesalahan elemen dilaporkan dengan nomornya, misalnya items[2].qty. Tanpa dive, isi slice tidak dicek.',
                f'dive: the validator also goes into every element of {F} and checks the rules inside it (here the binding tags of the element struct). '
                'Element mistakes are reported with their number, e.g. items[2].qty. Without dive, the slice contents are not checked.')
    raise KeyError(f'no words for option {opt!r} of tag {key} on {t["owner"]}.{F} ({t["under"]})')


def parse(raw):
    """reflect.StructTag rules: key:"value" pairs separated by spaces. Yields (key, key_offset, value, value_offset),
    offsets counted in the raw literal (the opening backtick is 0)."""
    s, i = raw[1:-1], 0
    while i < len(s):
        while i < len(s) and s[i] == ' ':
            i += 1
        if i >= len(s):
            break
        k0 = i
        while i < len(s) and s[i] not in ':" ':
            i += 1
        key = s[k0:i]
        assert s[i:i + 2] == ':"', raw
        j = i = i + 2
        while s[i] != '"':
            i += 2 if s[i] == '\\' else 1
        yield key, k0 + 1, s[j:i], j + 1
        i += 1


def parts(key, value, voff):
    """the pieces of one tag value: [(role, text, offset, option, param)]; role is name, opt or param"""
    sep, eq = (';', ':') if key == 'gorm' else (',', '=')
    out, at = [], voff
    for n, p in enumerate(value.split(sep)):
        if n == 0 and key in ('json', 'form', 'mapstructure'):
            if p:
                out.append(('name', p, at, None, None))
        elif p:
            opt, _, param = p.partition(eq)
            out.append(('opt', opt, at, opt, param or None))
            if param:
                out.append(('param', param, at + len(opt) + 1, opt, param))
        at += len(p) + 1
    return out
