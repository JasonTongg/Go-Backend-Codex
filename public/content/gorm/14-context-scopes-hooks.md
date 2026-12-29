Empat fitur tambahan yang tidak saling berhubungan. Pelajari satu per satu.

| Fitur | Gunanya |
| --- | --- |
| Context | Memberi batas waktu pada query |
| Scopes | Menyimpan kondisi `Where` supaya bisa dipakai ulang |
| Migrator | Membuat tabel otomatis dari struct |
| Hooks | Menjalankan kode otomatis sebelum atau sesudah data disimpan |

## Context

**Masalahnya:** query yang macet bisa menunggu terus tanpa batas.

**Solusinya:** context memberi batas waktu.

```go
ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
defer cancel()

err := db.WithContext(ctx).Find(&users).Error
// lebih dari 2 detik → query dihentikan, err berisi error timeout
```

`context.Background()` saja adalah context kosong tanpa batas waktu, jadi tidak membatasi apa pun. Supaya berguna, bungkus dengan `context.WithTimeout` atau `context.WithCancel`.

## Scopes

**Masalahnya:** kondisi yang sama ditulis berulang di banyak tempat.

```go
db.Where("balance > ?", 1000000).Find(&wallets)
db.Model(&Wallet{}).Where("balance > ?", 1000000).Count(&count)
```

**Solusinya:** simpan kondisinya di fungsi, lalu pakai dengan `Scopes`.

```go
func SultanWalletBalance(db *gorm.DB) *gorm.DB {
	return db.Where("balance > ?", 1000000)
}

db.Scopes(SultanWalletBalance).Find(&wallets)
db.Model(&Wallet{}).Scopes(SultanWalletBalance).Count(&count)
```

Bentuk fungsi scope selalu sama: menerima `*gorm.DB` dan mengembalikan `*gorm.DB`.

## Migrator

**Masalahnya:** setiap tabel baru harus dibuat manual dengan `CREATE TABLE`.

**Solusinya:** GORM membuat tabel dari struct.

**Langkah 1:** tulis struct-nya. Contohnya:

```go
type GuestBook struct {
	ID        int64  `gorm:"primary_key;column:id;autoIncrement"`
	Name      string `gorm:"column:name"`
	Email     string `gorm:"column:email"`
	Message   string `gorm:"column:message"`
	CreatedAt string `gorm:"column:created_at;autoCreateTime"`
	UpdatedAt string `gorm:"column:updated_at;autoCreateTime;autoUpdateTime"`
}

func (g *GuestBook) TableName() string {
	return "guest_books"
}
```

**Langkah 2:** jalankan Migrator:

```go
db.Migrator().AutoMigrate(&GuestBook{})
```

Kalau tabel `guest_books` belum ada, GORM menjalankan SQL ini:

```sql
CREATE TABLE `guest_books` (
  `id` bigint AUTO_INCREMENT,
  `name` longtext,
  `email` longtext,
  `message` longtext,
  `created_at` longtext,
  `updated_at` longtext,
  PRIMARY KEY (`id`)
)
```

| Field di struct | Tipe Go | Kolom di tabel | Tipe MySQL |
| --- | --- | --- | --- |
| `ID` | `int64` | `id` | `bigint AUTO_INCREMENT`, primary key |
| `Name` | `string` | `name` | `longtext` |
| `Email` | `string` | `email` | `longtext` |
| `Message` | `string` | `message` | `longtext` |
| `CreatedAt` | `string` | `created_at` | `longtext` |
| `UpdatedAt` | `string` | `updated_at` | `longtext` |

Nama tabel diambil dari `TableName()`, nama kolom dari tag `column`, dan tipe kolom dari tipe field Go. `CreatedAt` dan `UpdatedAt` jadi `longtext` karena di struct ini tipenya `string`. Kalau tipenya `time.Time`, kolomnya jadi `datetime(3)`.

### Kalau tabel sudah ada

GORM **tidak** membuat tabel baru. GORM membandingkan struct dengan kolom yang sudah ada di tabel, lalu hanya mengubah bagian yang berbeda.

| Keadaan | Yang dilakukan GORM |
| --- | --- |
| Field ada di struct, tapi kolomnya belum ada di tabel | Kolom ditambahkan (`ALTER TABLE ... ADD`) |
| Field dan kolom sama-sama ada, tapi tipenya beda (misalnya `size` diubah) | Tipe kolom diubah (`ALTER TABLE ... MODIFY COLUMN`) |
| Semuanya sudah sama | Tidak ada yang diubah |
| Kolom ada di tabel, tapi field-nya sudah dihapus dari struct | **Dibiarkan.** Kolom dan datanya tidak dihapus |

Contoh: tabel `guest_books` sudah ada, lalu struct-nya diubah. `Name` diberi `size:100`, dan ditambah field baru `Phone`:

```go
Name  string `gorm:"column:name;size:100"` // sebelumnya tanpa size
// ...
Phone string `gorm:"column:phone"`         // field baru
```

`AutoMigrate` menjalankan:

```sql
ALTER TABLE `guest_books` MODIFY COLUMN `name` varchar(100);
ALTER TABLE `guest_books` ADD `phone` longtext;
```

Data lama tetap ada. Baris-baris lama mendapat kolom `phone` yang isinya kosong (`NULL`).

```anim
{
  "title": "AutoMigrate: buat tabel, lalu ubah yang berbeda saja",
  "layout": "graph",
  "nodes": [
    {"id": "st", "label": "struct", "sub": "`GuestBook`"},
    {"id": "am", "label": "`AutoMigrate`"},
    {"id": "ex", "label": "tabel sudah ada?", "sub": "`guest_books`", "kind": "decision"},
    {"id": "create", "label": "`CREATE TABLE`", "kind": "end"},
    {"id": "cmp", "label": "bandingkan struct dengan kolom tabel"},
    {"id": "add", "label": "kolom belum ada", "sub": "`ADD`", "kind": "end"},
    {"id": "mod", "label": "tipe beda", "sub": "`MODIFY COLUMN`", "kind": "end"},
    {"id": "same", "label": "sudah sama", "sub": "tidak diubah", "kind": "end"},
    {"id": "gone", "label": "field dihapus", "sub": "kolom dibiarkan", "kind": "end"}
  ],
  "edges": [
    {"from": "st", "to": "am"},
    {"from": "am", "to": "ex"},
    {"from": "ex", "to": "create", "label": "tidak", "beside": true},
    {"from": "ex", "to": "cmp", "label": "ya"},
    {"from": "cmp", "to": "add"},
    {"from": "cmp", "to": "mod"},
    {"from": "cmp", "to": "same"},
    {"from": "cmp", "to": "gone"}
  ],
  "steps": [
    {"nodes": ["st"], "text": "Langkah 1: tulis struct-nya."},
    {"nodes": ["am"], "edges": ["st>am"], "token": {"edge": "st>am", "label": "struct"}, "text": "Langkah 2: jalankan `db.Migrator().AutoMigrate(&GuestBook{})`."},
    {"nodes": ["ex", "create"], "edges": ["am>ex", "ex>create"], "token": {"edge": "ex>create", "label": "CREATE TABLE"}, "text": "Tabel `guest_books` belum ada, jadi GORM menjalankan `CREATE TABLE`."},
    {"nodes": ["st"], "text": "Lalu struct diubah: `Name` diberi `size:100`, dan ada field baru `Phone`."},
    {"nodes": ["ex", "cmp"], "edges": ["st>am", "am>ex", "ex>cmp"], "token": {"edge": "ex>cmp", "label": "kolom"}, "text": "`AutoMigrate` lagi: tabel sudah ada, jadi GORM tidak membuat tabel baru, tapi membandingkan struct dengan kolom yang sudah ada."},
    {"nodes": ["add", "mod"], "edges": ["cmp>add", "cmp>mod"], "token": {"edge": "cmp>add", "label": "ALTER TABLE"}, "text": "Hanya bagian yang berbeda yang diubah: `ADD phone` untuk field baru, dan `MODIFY COLUMN name varchar(100)` karena tipenya beda."},
    {"nodes": ["same"], "edges": ["cmp>same"], "text": "Kolom yang sudah sama tidak diubah. Data lama tetap ada; baris lama mendapat kolom `phone` berisi `NULL`."},
    {"nodes": ["gone"], "edges": ["cmp>gone"], "text": "Kolom yang field-nya sudah dihapus dari struct dibiarkan: kolom dan datanya tidak dihapus."}
  ]
}
```

Dua hal yang perlu diperhatikan:

- **Mengecilkan ukuran kolom** bisa gagal kalau ada data lama yang lebih panjang dari ukuran barunya.
- **Mengganti nama field** dianggap sebagai kolom baru. Kolom baru ditambahkan dan kolom lama tetap ada. Untuk benar-benar mengganti nama kolom, pakai `db.Migrator().RenameColumn(&GuestBook{}, "name", "full_name")`.

Tipe kolom diambil dari tipe field. Misalnya `string` tanpa `size` jadi `longtext`. Periksa struct dulu sebelum menjalankannya.

## Hooks

**Masalahnya:** ada kode yang harus selalu jalan setiap kali data disimpan, misalnya mengisi ID otomatis.

**Solusinya:** buat method dengan nama khusus di struct. GORM memanggilnya sendiri.

Hook dibagi menurut aksi yang memicunya:

| Hook | Dipanggil saat |
| --- | --- |
| `BeforeSave`, `AfterSave` | Create **dan** Update |
| `BeforeCreate`, `AfterCreate` | Create saja |
| `BeforeUpdate`, `AfterUpdate` | Update saja |
| `BeforeDelete`, `AfterDelete` | Delete saja |
| `AfterFind` | Saat data diambil (`Find`, `First`, dan lainnya) |

Kalau kodenya harus jalan saat Create maupun Update, pakai `Save`. Kalau hanya saat data baru dibuat, pakai `Create`.

```go
func (u *User) BeforeCreate(db *gorm.DB) error {
	if u.ID == "" {
		u.ID = "user-" + time.Now().Format("20060102150405")
	}
	return nil
}
```

Urutan saat `db.Create(&user)` dipanggil:

1. GORM memanggil `BeforeCreate` dulu.
2. Kalau `ID` kosong, diisi otomatis.
3. Baru INSERT ke database.

Kalau method mengembalikan error, INSERT dibatalkan.

### Semua jenis hook

Ada 9 hook. Semuanya ditulis dengan bentuk yang sama, hanya namanya yang berbeda:

```go
func (u *User) NamaHook(tx *gorm.DB) error {
	// return nil supaya lanjut, return error supaya dibatalkan
	return nil
}
```

Urutan pemanggilannya untuk setiap aksi:

| Aksi | Urutan yang dipanggil |
| --- | --- |
| `Create` | `BeforeSave` → `BeforeCreate` → **INSERT** → `AfterCreate` → `AfterSave` |
| `Update`, `Updates`, `Save` (data sudah punya ID) | `BeforeSave` → `BeforeUpdate` → **UPDATE** → `AfterUpdate` → `AfterSave` |
| `Delete` | `BeforeDelete` → **DELETE** → `AfterDelete` |
| `Find`, `First`, `Take`, ... | **SELECT** → `AfterFind` (dipanggil sekali untuk setiap baris) |

`BeforeSave` dan `AfterSave` dipanggil saat Create **dan** saat Update. Pakai keduanya kalau ada kode yang harus jalan di kedua aksi itu.

```anim
{
  "title": "Urutan hook saat Create",
  "layout": "flow",
  "nodes": [
    {"id": "bs", "label": "`BeforeSave`"},
    {"id": "bc", "label": "`BeforeCreate`"},
    {"id": "ins", "label": "INSERT"},
    {"id": "ac", "label": "`AfterCreate`"},
    {"id": "as", "label": "`AfterSave`"}
  ],
  "edges": [
    {"from": "bs", "to": "bc"},
    {"from": "bc", "to": "ins"},
    {"from": "ins", "to": "ac"},
    {"from": "ac", "to": "as"}
  ],
  "steps": [
    {"nodes": ["bs"], "text": "`db.Create(&user)` memanggil `BeforeSave` dulu, misalnya untuk merapikan nama depan."},
    {"nodes": ["bc"], "edges": ["bs>bc"], "token": {"edge": "bs>bc", "label": "user"}, "text": "Lalu `BeforeCreate`, misalnya untuk mengisi `ID` kalau masih kosong."},
    {"nodes": ["ins"], "edges": ["bc>ins"], "token": {"edge": "bc>ins", "label": "user"}, "text": "Baru INSERT ke database."},
    {"nodes": ["ac"], "edges": ["ins>ac"], "token": {"edge": "ins>ac", "label": "user"}, "text": "`AfterCreate`, misalnya mencatat ke `user_logs` lewat `tx`, dalam transaction yang sama."},
    {"nodes": ["as"], "edges": ["ac>as"], "token": {"edge": "ac>as", "label": "user"}, "text": "Terakhir `AfterSave`, misalnya menghapus cache user."},
    {"nodes": ["bc"], "text": "Kalau `BeforeCreate` mengembalikan error, INSERT tidak dijalankan, dan `AfterCreate` serta `AfterSave` tidak dipanggil."}
  ]
}
```

### Contoh setiap hook

Contoh di bawah memakai struct User, Wallet, UserLog, dan Address dari tab sebelumnya. Kalau hook menulis ke tabel lain lewat `tx`, tulisan itu ikut transaction yang sama dengan aksi utamanya. Jadi kalau tulisan itu gagal, aksi utamanya juga dibatalkan.

#### 1. BeforeSave: sebelum Create dan Update

Merapikan nama depan sebelum disimpan:

```go
func (u *User) BeforeSave(tx *gorm.DB) error {
	u.Name.FirstName = strings.TrimSpace(u.Name.FirstName)
	return nil
}

db.Create(&User{ID: "60", Name: Name{FirstName: "  Budi  "}})
// INSERT INTO users (..., first_name, ...) VALUES (..., 'Budi', ...)
```

Spasi di depan dan belakang dibuang sebelum INSERT. Karena ini `BeforeSave`, hook ini juga jalan saat `Save` dan `Update`.

#### 2. BeforeCreate: sebelum INSERT

Mengisi ID otomatis kalau kosong (sama seperti contoh di awal bagian Hooks):

```go
func (u *User) BeforeCreate(tx *gorm.DB) error {
	if u.ID == "" {
		u.ID = "user-" + time.Now().Format("20060102150405")
	}
	return nil
}
```

Bedanya dengan `BeforeSave`: hook ini hanya jalan saat Create, tidak saat Update.

#### 3. AfterCreate: sesudah INSERT

Mencatat ke tabel `user_logs` setiap kali ada user baru:

```go
func (u *User) AfterCreate(tx *gorm.DB) error {
	return tx.Create(&UserLog{UserId: u.ID, Action: "Create"}).Error
}
```

Setelah user 60 dibuat, GORM juga menjalankan `INSERT INTO user_logs (user_id, action, ...) VALUES ('60', 'Create', ...)`. Pakai `tx`, bukan `db`, supaya log dan user berada dalam satu transaction. Kalau log gagal ditulis, user juga batal dibuat.

#### 4. BeforeUpdate: sebelum UPDATE

Menolak saldo minus:

```go
func (w *Wallet) BeforeUpdate(tx *gorm.DB) error {
	if w.Balance < 0 {
		return errors.New("saldo tidak boleh minus")
	}
	return nil
}

err := db.Save(&Wallet{ID: "60", UserId: "60", Balance: -5}).Error
// err: saldo tidak boleh minus, UPDATE tidak dijalankan
```

**Hati-hati:** `w` adalah struct yang kamu berikan ke GORM. Dengan `Save(&wallet)`, struct itu berisi nilai baru, jadi pengecekannya berjalan. Dengan `db.Model(&wallet).Update("balance", -5)`, nilai -5 tidak ada di struct `w`, sehingga pengecekannya **lolos** dan UPDATE tetap jalan.

#### 5. AfterUpdate: sesudah UPDATE

```go
func (w *Wallet) AfterUpdate(tx *gorm.DB) error {
	return tx.Create(&UserLog{UserId: w.UserId, Action: "Update Wallet"}).Error
}

// Updates juga memanggil BeforeUpdate dan AfterUpdate
var wallet Wallet
db.First(&wallet, "id = ?", "60")
db.Model(&wallet).Updates(Wallet{Balance: 2000000}) // log "Update Wallet" ikut ditulis
```

Setiap kali wallet berhasil diubah, ada catatan baru di `user_logs`. Kalau `BeforeUpdate` menolak, `AfterUpdate` tidak dipanggil.

#### 6. AfterSave: sesudah Create dan Update

```go
func (u *User) AfterSave(tx *gorm.DB) error {
	fmt.Println("hapus cache user", u.ID)
	return nil
}
```

Di aplikasi sungguhan, biasanya di sinilah cache dihapus supaya data yang ditampilkan selalu yang terbaru. Hook ini jalan setelah Create maupun Update.

#### 7. BeforeDelete: sebelum DELETE

```go
func (u *User) BeforeDelete(tx *gorm.DB) error {
	if u.ID == "1" {
		return errors.New("user admin tidak boleh dihapus")
	}
	return nil
}

err := db.Delete(&User{ID: "1"}).Error
// err: user admin tidak boleh dihapus, DELETE tidak dijalankan
```

Hook ini hanya bisa mengecek kalau struct-nya berisi ID (lihat catatan di bawah).

#### 8. AfterDelete: sesudah DELETE

Menghapus alamat milik user yang baru dihapus:

```go
func (u *User) AfterDelete(tx *gorm.DB) error {
	return tx.Where("user_id = ?", u.ID).Delete(&Address{}).Error
}

db.Delete(&User{ID: "60"})
// DELETE FROM users WHERE id = '60'
// DELETE FROM addresses WHERE user_id = '60'
```

#### 9. AfterFind: sesudah SELECT, untuk setiap baris

```go
func (u *User) AfterFind(tx *gorm.DB) error {
	u.Information = "Halo " + u.Name.FirstName
	return nil
}

var users []User
db.Find(&users)
// user 1 → Information = "Halo Joko"

var user User
db.Take(&user, "id = ?", "1") // Take juga memanggil AfterFind
// user.Information = "Halo Joko"
```

`Information` bertag `gorm:"-"`, jadi kolomnya tidak ada di tabel. `AfterFind` mengisinya setiap kali data diambil. Tidak ada `BeforeFind`.

### Hal yang perlu diperhatikan

- **Error membatalkan aksi.** Kalau `BeforeCreate` mengembalikan `errors.New("ditolak")`, INSERT tidak dijalankan, `AfterCreate` dan `AfterSave` tidak dipanggil, dan `.Error` berisi `ditolak`.
- **`UpdateColumn` dan `UpdateColumns` tidak memanggil hook apa pun.** Pakai keduanya kalau memang ingin melewati hook.
- **Mematikan semua hook untuk satu perintah:** `db.Session(&gorm.Session{SkipHooks: true}).Create(&user)`.
- **`Delete` dengan syarat:** `db.Delete(&User{}, "id = ?", "1")` tetap memanggil `BeforeDelete`, tapi struct-nya kosong (`ID` = `""`). Akibatnya hook tidak tahu data mana yang dihapus. Kalau hook butuh datanya, ambil dulu dengan `First`, lalu `db.Delete(&user)`.
