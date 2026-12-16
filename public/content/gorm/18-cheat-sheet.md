Ringkasan syntax GORM untuk dicari cepat. Setiap bagian menampilkan beberapa versi syntax untuk pekerjaan yang sama dalam bentuk kartu, jadi mudah dibandingkan. **Klik kartu untuk membuka kode dan penjelasannya dalam ukuran besar.** Dengan mouse, cukup arahkan kursor ke kartu untuk mengintip penjelasannya. Kartu bertanda ★ dengan garis berwarna adalah versi yang disarankan. Penjelasan lengkapnya ada di bab masing-masing.

Semua SQL di halaman ini adalah hasil GORM v1.31 dengan driver PostgreSQL (`gorm.io/driver/postgres`), dicatat saat query dijalankan di PostgreSQL 16. GORM mengubah setiap `?` yang kamu tulis menjadi placeholder PostgreSQL `$1`, `$2`, dan seterusnya. Angka `LIMIT` dan `OFFSET` juga dikirim sebagai placeholder.

```guide
{
  "q": "Mau cari kode untuk apa?",
  "options": [
    {
      "label": "Menyimpan data baru",
      "hint": "Create · CreateInBatches · FirstOrCreate",
      "q": "Datanya seperti apa?",
      "options": [
        {
          "label": "Satu data saja",
          "hint": "Create",
          "cards": [
            "Create (INSERT) / Satu data ★"
          ]
        },
        {
          "label": "Banyak data sekaligus",
          "hint": "Create(&users)",
          "cards": [
            "Create (INSERT) / Banyak data sekaligus ★"
          ]
        },
        {
          "label": "Data yang sangat banyak, dipotong per bagian",
          "hint": "CreateInBatches",
          "cards": [
            "Create (INSERT) / Dipecah per batch"
          ]
        },
        {
          "label": "Hanya mengisi kolom tertentu",
          "hint": "Select + Create",
          "cards": [
            "Create (INSERT) / Hanya kolom tertentu"
          ]
        },
        {
          "label": "Mengisi semua kolom kecuali beberapa",
          "hint": "Omit + Create",
          "cards": [
            "Create (INSERT) / Semua kecuali kolom tertentu"
          ]
        },
        {
          "label": "Data masih berupa map",
          "hint": "Model + Create(map)",
          "cards": [
            "Create (INSERT) / Dari map"
          ]
        },
        {
          "label": "Datanya mungkin sudah ada",
          "hint": "FirstOrCreate · Assign · OnConflict",
          "q": "Kalau sudah ada, mau diapakan?",
          "options": [
            {
              "label": "Ambil saja, jangan buat dobel",
              "hint": "Where + Attrs + FirstOrCreate",
              "cards": [
                "Create (INSERT) / Ambil atau buat"
              ]
            },
            {
              "label": "Ambil lalu perbarui, kalau tidak ada baru buat",
              "hint": "Where + Assign + FirstOrCreate",
              "cards": [
                "Create (INSERT) / Ambil dan perbarui, atau buat"
              ]
            },
            {
              "label": "Lewati saja, tanpa error",
              "hint": "OnConflict + DoNothing",
              "cards": [
                "Upsert lanjutan / Lewati kalau sudah ada ★"
              ]
            },
            {
              "label": "Timpa dengan data baru",
              "hint": "OnConflict · UpdateAll · Where · OnConstraint",
              "q": "Kolom mana yang ditimpa?",
              "options": [
                {
                  "label": "Kolom tertentu saja",
                  "hint": "OnConflict + AssignmentColumns",
                  "cards": [
                    "Create (INSERT) / Upsert"
                  ]
                },
                {
                  "label": "Semua kolom dari struct",
                  "hint": "OnConflict + UpdateAll",
                  "cards": [
                    "Upsert lanjutan / Timpa semua kolom"
                  ]
                },
                {
                  "label": "Kolom tertentu, hanya kalau syaratnya terpenuhi",
                  "hint": "OnConflict + DoUpdates + Where",
                  "cards": [
                    "Upsert lanjutan / Update dengan syarat"
                  ]
                },
                {
                  "label": "Bentrok dicek lewat nama constraint",
                  "hint": "OnConflict + OnConstraint",
                  "cards": [
                    "Upsert lanjutan / Lewat nama constraint"
                  ]
                }
              ]
            },
            {
              "label": "Tambah ke nilai lama, misalnya counter",
              "hint": "OnConflict + Assignments + gorm.Expr",
              "cards": [
                "Upsert lanjutan / Counter: tambah ke nilai lama ★"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Mengambil satu data",
      "hint": "First · Take · Last",
      "q": "Kamu tahu apa tentang data itu?",
      "options": [
        {
          "label": "Id-nya",
          "hint": "First(&user, id)",
          "cards": [
            "Ambil satu data / Berdasarkan id ★"
          ]
        },
        {
          "label": "Kondisi, misalnya email",
          "hint": "Where + First",
          "cards": [
            "Ambil satu data / Dengan kondisi ★",
            "Ambil satu data / Kondisi langsung di First"
          ]
        },
        {
          "label": "Tidak perlu diurutkan",
          "hint": "Take",
          "cards": [
            "Ambil satu data / Tanpa ORDER BY"
          ]
        },
        {
          "label": "Saya mau data yang paling akhir",
          "hint": "Last",
          "cards": [
            "Ambil satu data / Data terakhir"
          ]
        }
      ]
    },
    {
      "label": "Mencari banyak data dengan kondisi",
      "hint": "Where · Find · Or · Not · In · clause.Eq",
      "q": "Kondisinya seperti apa?",
      "options": [
        {
          "label": "Tulis kondisi sendiri dengan tanda tanya",
          "hint": "Where(\"... = ?\") + Find",
          "cards": [
            "Ambil banyak data dengan kondisi / String dengan ? ★"
          ]
        },
        {
          "label": "Cocokkan dengan isi struct atau map",
          "hint": "Where(User{}) · Where(map)",
          "cards": [
            "Ambil banyak data dengan kondisi / Struct",
            "Ambil banyak data dengan kondisi / Map"
          ]
        },
        {
          "label": "Nilainya salah satu dari daftar",
          "hint": "Where(\"id IN ?\") · Find(&u, ids)",
          "cards": [
            "Ambil banyak data dengan kondisi / IN",
            "Ambil banyak data dengan kondisi / Daftar primary key"
          ]
        },
        {
          "label": "Mencari teks yang mirip",
          "hint": "ILIKE · LIKE",
          "cards": [
            "Ambil banyak data dengan kondisi / ILIKE / LIKE"
          ]
        },
        {
          "label": "Salah satu kondisi boleh terpenuhi",
          "hint": "Where + Or",
          "cards": [
            "Ambil banyak data dengan kondisi / OR"
          ]
        },
        {
          "label": "Kebalikan dari kondisi",
          "hint": "Not",
          "cards": [
            "Ambil banyak data dengan kondisi / NOT"
          ]
        },
        {
          "label": "Gabungan AND dan OR yang berlapis",
          "hint": "Where(db.Where().Or())",
          "cards": [
            "Ambil banyak data dengan kondisi / Kurung: AND (... OR ...)"
          ]
        },
        {
          "label": "Filter yang boleh kosong, dari input user",
          "hint": "if + q.Where · Count + Find",
          "cards": [
            "Ambil banyak data dengan kondisi / Filter opsional ★"
          ]
        },
        {
          "label": "Kondisi disusun dari kode, nama kolom dari variabel",
          "hint": "clause.Eq · clause.Or · clause.Not · IN",
          "q": "Mau menyusun kondisi apa?",
          "options": [
            {
              "label": "Filter dari input, kolomnya berubah-ubah",
              "hint": "clause.Eq + clause.And",
              "cards": [
                "Kondisi dengan clause / Filter dinamis ★"
              ]
            },
            {
              "label": "Gabungan OR, NOT, dan IN",
              "hint": "clause.Or · clause.Not · clause.IN",
              "cards": [
                "Kondisi dengan clause / OR, NOT, IN"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Memilih kolom, mengurutkan, dan membagi halaman",
      "hint": "Select · Pluck · Order · Limit · Offset",
      "q": "Mau yang mana?",
      "options": [
        {
          "label": "Mengambil kolom tertentu saja",
          "hint": "Select · Pluck · Distinct",
          "q": "Hasilnya mau ditampung di mana?",
          "options": [
            {
              "label": "Cukup sebut nama kolomnya",
              "hint": "Select(\"name\", \"email\")",
              "cards": [
                "Pilih kolom (SELECT) / Sebutkan kolomnya"
              ]
            },
            {
              "label": "Di struct kecil khusus",
              "hint": "Model + Select + Find(&views)",
              "cards": [
                "Pilih kolom (SELECT) / Struct kecil ★"
              ]
            },
            {
              "label": "Satu kolom saja, jadi slice",
              "hint": "Pluck",
              "cards": [
                "Pilih kolom (SELECT) / Satu kolom ke slice ★"
              ]
            },
            {
              "label": "Satu kolom tanpa nilai kembar",
              "hint": "Distinct + Pluck",
              "cards": [
                "Pilih kolom (SELECT) / Tanpa duplikat"
              ]
            }
          ]
        },
        {
          "label": "Membagi hasil per halaman",
          "hint": "Limit + Offset · keyset",
          "q": "Halamannya seperti apa?",
          "options": [
            {
              "label": "Halaman bernomor, bisa loncat ke halaman mana saja",
              "hint": "Order + Limit + Offset",
              "cards": [
                "Urutan dan pagination / OFFSET ★"
              ]
            },
            {
              "label": "Scroll terus tanpa henti atau data sangat besar",
              "hint": "Where(\"id < ?\") + Order + Limit",
              "cards": [
                "Urutan dan pagination / Keyset (cursor)"
              ]
            }
          ]
        },
        {
          "label": "Mengurutkan dengan cara khusus",
          "hint": "OrderByColumn · OrderBy + Expr",
          "q": "Urut berdasarkan apa?",
          "options": [
            {
              "label": "Kolom yang namanya kata kunci SQL, misalnya order",
              "hint": "OrderByColumn + Column",
              "cards": [
                "Urutan dengan clause / Kolom bernama kata kunci"
              ]
            },
            {
              "label": "Kolom pilihan user dari query string",
              "hint": "allowed + OrderByColumn",
              "cards": [
                "Urutan dengan clause / Kolom sort dari input user ★"
              ]
            },
            {
              "label": "Mengikuti urutan daftar id",
              "hint": "OrderBy + Expr + array_position",
              "cards": [
                "Urutan dengan clause / Urut sesuai daftar id"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Menghitung dan merangkum data",
      "hint": "Count · Group · Having · Scan",
      "q": "Mau menghitung apa?",
      "options": [
        {
          "label": "Jumlah baris",
          "hint": "Model + Where + Count",
          "cards": [
            "Count, Group, dan agregasi / Hitung baris ★"
          ]
        },
        {
          "label": "Total atau rata-rata per kelompok",
          "hint": "Select + Group + Having + Scan",
          "cards": [
            "Count, Group, dan agregasi / GROUP BY ke struct ★"
          ]
        }
      ]
    },
    {
      "label": "Mengambil data dari tabel yang berhubungan",
      "hint": "Preload · Joins · InnerJoins",
      "q": "Mau digabung dengan cara apa?",
      "options": [
        {
          "label": "Isi field relasi di struct lewat query terpisah",
          "hint": "Preload",
          "q": "Relasinya perlu disaring?",
          "options": [
            {
              "label": "Tidak, ambil semuanya",
              "hint": "Preload(\"Orders\")",
              "cards": [
                "Ambil data relasi / Preload ★"
              ]
            },
            {
              "label": "Ya, hanya sebagian",
              "hint": "Preload(\"Orders\", cond)",
              "cards": [
                "Ambil data relasi / Preload dengan kondisi"
              ]
            }
          ]
        },
        {
          "label": "Gabung tabel dalam satu query",
          "hint": "Joins · InnerJoins · JOIN",
          "q": "Data tanpa relasi bagaimana?",
          "options": [
            {
              "label": "Tetap ditampilkan",
              "hint": "Joins(\"Company\")",
              "cards": [
                "Ambil data relasi / Joins ★"
              ]
            },
            {
              "label": "Jangan ditampilkan",
              "hint": "InnerJoins(\"Company\")",
              "cards": [
                "Ambil data relasi / InnerJoins"
              ]
            },
            {
              "label": "Saya tulis sendiri kalimat JOIN-nya",
              "hint": "Joins(\"JOIN ... ON ...\")",
              "cards": [
                "Ambil data relasi / JOIN manual"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Mengubah data",
      "hint": "Save · Update · Updates · gorm.Expr · Returning",
      "q": "Apa yang mau diubah?",
      "options": [
        {
          "label": "Semua kolom dari data yang sudah diambil",
          "hint": "Save",
          "cards": [
            "Update / Save: semua kolom"
          ]
        },
        {
          "label": "Satu kolom",
          "hint": "Model + Update",
          "cards": [
            "Update / Satu kolom ★"
          ]
        },
        {
          "label": "Beberapa kolom",
          "hint": "Updates · Select",
          "cards": [
            "Update / Beberapa kolom dari struct",
            "Update / Beberapa kolom dari map ★",
            "Update / Struct + Select"
          ]
        },
        {
          "label": "Banyak data sekaligus lewat kondisi",
          "hint": "Model + Where + Update",
          "cards": [
            "Update / Berdasarkan kondisi ★"
          ]
        },
        {
          "label": "Nilai baru dihitung dari nilai lama",
          "hint": "gorm.Expr",
          "cards": [
            "Update / Hitung di database ★"
          ]
        },
        {
          "label": "Tanpa mengubah kolom updated_at",
          "hint": "UpdateColumn",
          "cards": [
            "Update / Tanpa updated_at"
          ]
        },
        {
          "label": "Ubah lalu langsung ambil nilai barunya",
          "hint": "Returning + Update",
          "cards": [
            "Ambil hasil langsung (RETURNING) / UPDATE + nilai baru ★",
            "Ambil hasil langsung (RETURNING) / Banyak baris, kolom tertentu"
          ]
        }
      ]
    },
    {
      "label": "Menghapus data",
      "hint": "Delete · Unscoped · Returning",
      "q": "Menghapus yang mana?",
      "options": [
        {
          "label": "Data yang sudah saya ambil",
          "hint": "Delete(&user)",
          "cards": [
            "Delete / Hapus data yang sudah diambil ★"
          ]
        },
        {
          "label": "Satu data dari id",
          "hint": "Delete(&User{}, id)",
          "cards": [
            "Delete / Berdasarkan id ★"
          ]
        },
        {
          "label": "Semua data yang cocok dengan kondisi",
          "hint": "Where + Delete",
          "cards": [
            "Delete / Berdasarkan kondisi"
          ]
        },
        {
          "label": "Ikut mengambil data yang sudah dihapus",
          "hint": "Unscoped + Find",
          "cards": [
            "Delete / Ikut ambil yang sudah dihapus"
          ]
        },
        {
          "label": "Menghapus selamanya dari tabel",
          "hint": "Unscoped + Delete",
          "cards": [
            "Delete / Hapus permanen"
          ]
        },
        {
          "label": "Hapus lalu ambil baris yang dihapus",
          "hint": "Returning + Delete",
          "cards": [
            "Ambil hasil langsung (RETURNING) / DELETE + baris yang dihapus"
          ]
        }
      ]
    },
    {
      "label": "SQL sendiri, transaksi, dan kunci baris",
      "hint": "Raw · Exec · Transaction · Locking",
      "q": "Mau apa?",
      "options": [
        {
          "label": "Menulis SQL SELECT sendiri",
          "hint": "Raw + Scan",
          "cards": [
            "Raw SQL / SELECT ke struct ★"
          ]
        },
        {
          "label": "Menulis SQL dengan parameter bernama",
          "hint": "Raw + sql.Named",
          "cards": [
            "Raw SQL / Parameter bernama"
          ]
        },
        {
          "label": "Menjalankan INSERT, UPDATE, atau DELETE sendiri",
          "hint": "Exec",
          "cards": [
            "Raw SQL / INSERT / UPDATE / DELETE ★"
          ]
        },
        {
          "label": "Beberapa langkah harus berhasil semua, rollback otomatis",
          "hint": "db.Transaction",
          "cards": [
            "Transaction / Callback ★"
          ]
        },
        {
          "label": "Beberapa langkah, commit dan rollback saya atur sendiri",
          "hint": "Begin · Commit · Rollback",
          "cards": [
            "Transaction / Manual"
          ]
        },
        {
          "label": "Mengunci baris supaya tidak diubah transaksi lain",
          "hint": "Locking · FOR UPDATE · SKIP LOCKED",
          "q": "Kalau baris sedang dikunci transaksi lain?",
          "options": [
            {
              "label": "Tunggu, lalu ubah barisnya",
              "hint": "Transaction + FOR UPDATE",
              "cards": [
                "Kunci baris (Locking) / FOR UPDATE ★"
              ]
            },
            {
              "label": "Tunggu; saya hanya membaca dan baris tidak boleh berubah",
              "hint": "Locking + FOR SHARE",
              "cards": [
                "Kunci baris (Locking) / FOR SHARE"
              ]
            },
            {
              "label": "Jangan tunggu, langsung error",
              "hint": "FOR UPDATE NOWAIT",
              "cards": [
                "Kunci baris (Locking) / NOWAIT"
              ]
            },
            {
              "label": "Lewati, ambil baris lain (antrian job)",
              "hint": "FOR UPDATE SKIP LOCKED",
              "cards": [
                "Kunci baris (Locking) / SKIP LOCKED: antrian job ★"
              ]
            }
          ]
        }
      ]
    }
  ]
}
```

## Model yang dipakai

```go
type Company struct {
	ID   uint
	Name string `gorm:"size:100;uniqueIndex"`
}

type Order struct {
	ID     uint
	UserID uint
	Total  int64
}

type User struct {
	ID        uint
	Name      string `gorm:"size:100"`
	Email     string `gorm:"size:100;uniqueIndex"`
	Age       int
	Active    bool
	CompanyID *uint // pointer supaya boleh NULL (user tanpa perusahaan)
	Company   Company
	Orders    []Order
	CreatedAt time.Time
	UpdatedAt time.Time
	DeletedAt gorm.DeletedAt `gorm:"index"` // soft delete
}

// struct kecil untuk hasil query
type UserView struct {
	ID   uint
	Name string
}

type CompanyTotal struct {
	CompanyID uint
	Total     int64
}

// model tambahan untuk bagian clause
type Product struct {
	ID    uint
	Name  string `gorm:"size:100"`
	Stock int
}

// primary key gabungan (path, day), nama
// constraint-nya page_views_pkey.
// Day = tanggal, jamnya selalu 00:00.
type PageView struct {
	Path  string    `gorm:"primaryKey"`
	Day   time.Time `gorm:"primaryKey"`
	Count int
}

type Job struct {
	ID     uint
	Status string // pending, running, done
}

// order adalah kata kunci SQL
type Menu struct {
	ID    uint
	Name  string
	Order int // posisi tampil
}
```

Karena `User` punya `DeletedAt`, GORM otomatis menambahkan `AND users.deleted_at IS NULL` ke setiap SELECT, UPDATE, dan DELETE. Supaya pendek, bagian itu tidak ditulis di komentar SQL di bawah. Tanda kutip ganda di nama tabel dan kolom (GORM menulis `"users"."id"`) juga dihilangkan, kecuali di bagian Joins karena di sana tanda kutipnya penting.

## Create (INSERT)

**Kegunaan:** menyimpan data baru, misalnya registrasi user, membuat pesanan, atau import data dari file CSV.

**Input:** data yang disimpan biasanya datang dari form atau body request API. Di contoh ini isinya:

`name`, `email`, `age` (dipakai untuk membuat `user`)

| name | email | age |
|---|---|---|
| Andi | andi@mail.com | 25 |

`users` (`[]User`, misalnya hasil baca file CSV)

| Name | Email | Age |
|---|---|---|
| Budi | budi@mail.com | 30 |
| Cici | cici@mail.com | 22 |
| Dodi | dodi@mail.com | 28 |

`n` = 2 (ukuran batch).

<div class="versions">

#### Satu data ★

`Create` membuat satu INSERT dari semua field struct. Field yang bernilai nol (misalnya `Age` 0) tetap dikirim sebagai 0, bukan memakai DEFAULT database.

- Kirim **pointer** (`&user`) supaya GORM bisa mengisi balik `user.ID` (dari `RETURNING id`), `CreatedAt`, dan `UpdatedAt`.
- Hook `BeforeCreate`/`AfterCreate` di model ikut berjalan.

**Pakai kalau:** menyimpan satu data dari form atau request API. Ini cara standar.

**Hati-hati:** kalau email sudah ada (UNIQUE), hasilnya error `duplicate key value violates unique constraint "idx_users_email" (SQLSTATE 23505)`. Cek `err`, jangan dianggap pasti berhasil.

```go
user := User{
	Name:  name,
	Email: email,
	Age:   age,
}
err := db.Create(&user).Error
// INSERT INTO users
//   (name,email,age,active,company_id,
//   created_at,updated_at,deleted_at)
// VALUES
//   ('Andi','andi@mail.com',25,false,NULL,
//   '2026-12-16 10:00:00','2026-12-16
//   10:00:00',NULL)
// RETURNING id
// user.ID diisi dari RETURNING id, di sini
// 1
```

#### Banyak data sekaligus ★

Isi slice dikirim dalam **satu** INSERT dengan banyak `VALUES`. Setelah selesai, `ID` setiap elemen slice ikut terisi, dan hook berjalan untuk setiap elemen.

**Pakai kalau:** menyimpan puluhan sampai ratusan data sekaligus, misalnya item-item pesanan. Jauh lebih cepat daripada `Create` di dalam loop (satu query, bukan N query).

**Hati-hati:** slice kosong menghasilkan error `empty slice found`, jadi cek `len(users) > 0` dulu. Kalau satu baris gagal (misalnya email dobel), seluruh INSERT gagal.

```go
// users = 3 data di tabel Input (Budi,
// Cici, Dodi)
err := db.Create(&users).Error
// INSERT INTO users (name,email,age,...)
//   VALUES
//   ('Budi','budi@mail.com',30,...),
//   ('Cici','cici@mail.com',22,...),
//   ('Dodi','dodi@mail.com',28,...)
// RETURNING id
// sesudahnya ID terisi: users[0].ID = 2,
// users[1].ID = 3, users[2].ID = 4
```

#### Dipecah per batch

Sama seperti "Banyak data sekaligus", tapi slice dipotong per `n` baris dan setiap potongan dikirim sebagai satu INSERT.

- Semua batch dijalankan di dalam **satu transaksi**. Kalau batch ke-2 gagal, batch ke-1 ikut dibatalkan, jadi tidak ada data setengah masuk.
- `n` yang umum: 100 sampai 1000.

**Pakai kalau:** import ribuan baris (CSV, sinkronisasi). Satu INSERT di PostgreSQL maksimal 65535 placeholder. Dengan 8 kolom per baris, 9000 baris (72000 placeholder) dalam satu INSERT ditolak dengan error `extended protocol limited to 65535 parameters`.

```go
// n = 2, users = 3 data (Budi, Cici, Dodi)
err := db.CreateInBatches(&users, n).Error
// INSERT INTO users (...) VALUES
//   ('Budi',...),('Cici',...) RETURNING id
// INSERT INTO users (...) VALUES
//   ('Dodi',...) RETURNING id
```

#### Hanya kolom tertentu

`Select` membatasi kolom yang ikut di INSERT. Nama boleh nama field Go (`"Name"`) atau nama kolom (`"name"`). `created_at`/`updated_at` tetap diisi otomatis oleh GORM.

**Pakai kalau:** kolom lain harus memakai nilai DEFAULT dari database, misalnya `status DEFAULT 'pending'` atau `active DEFAULT 1`. Tanpa `Select`, GORM mengirim nilai nol (`""`, `false`) dan DEFAULT-nya tidak terpakai.

**Hati-hati:** kolom NOT NULL tanpa DEFAULT yang tidak disebut akan membuat INSERT gagal.

```go
user := User{
	Name:  name,
	Email: email,
	Age:   age,
}
err := db.Select("Name", "Email").
	Create(&user).Error
// INSERT INTO users
//   (name,email,created_at,updated_at)
// VALUES ('Andi','andi@mail.com',
//   '2026-12-16 10:00:00','2026-12-16
//   10:00:00')
// RETURNING id
// age (25) tidak dikirim: kolom age
// memakai DEFAULT database (tanpa DEFAULT:
// NULL)
```

#### Semua kecuali kolom tertentu

`Omit` adalah kebalikan `Select`: semua field dikirim kecuali yang disebut.

- `Omit("Company")` mencegah relasi ikut disimpan.
- `Omit(clause.Associations)` mencegah **semua** relasi ikut disimpan.

**Pakai kalau:** hanya satu atau dua kolom yang harus memakai DEFAULT, atau kamu mengisi `CompanyID` sendiri dan tidak mau GORM ikut INSERT ke tabel `companies`.

```go
user := User{
	Name:  name,
	Email: email,
	Age:   age,
}
err := db.Omit("Age").Create(&user).Error
// INSERT INTO users
//   (name,email,active,company_id,
//   created_at,updated_at,deleted_at)
// VALUES
//   ('Andi','andi@mail.com',false,NULL,
//   '2026-12-16 10:00:00','2026-12-16
//   10:00:00',NULL)
// RETURNING id
```

#### Dari map

Data diambil dari `map[string]any`. Key-nya adalah **nama kolom**. `Model(&User{})` memberi tahu GORM nama tabelnya (`users`).

Bedanya dengan struct:

- `created_at` dan `updated_at` **tidak** terisi otomatis. Tambahkan sendiri ke map kalau perlu.
- Hook tidak berjalan. ID baru dari `RETURNING id` dimasukkan ke map dengan key `"id"`, jadi simpan map-nya di variabel kalau butuh ID itu.

**Pakai kalau:** tabel tidak punya struct, misalnya tabel penghubung many-to-many, atau kolomnya ditentukan saat program berjalan.

```go
err := db.Model(&User{}).
	Create(map[string]any{
		"name":  name,
		"email": email,
	}).Error
// INSERT INTO users (email,name)
// VALUES ('andi@mail.com','Andi')
//   RETURNING id
// created_at dan updated_at tidak ikut
// diisi
```

#### Ambil atau buat

Mencari data dulu. Kalau tidak ketemu, baru dibuat.

- `Where(User{Email: email})`: kondisi pencarian. Nilainya **juga** ikut disimpan kalau data baru dibuat (email terisi otomatis).
- `Attrs(User{Name: name})`: nilai tambahan yang **hanya dipakai saat membuat** data baru. Tidak masuk WHERE.
- Kalau data **ketemu**, `Attrs` diabaikan: `user` berisi data dari database apa adanya, tidak ada UPDATE.

Contoh: email `andi@mail.com` belum ada → INSERT dengan email itu dan nama dari `Attrs`. Sudah ada → `user` berisi nama lama dari database.

**Pakai kalau:** "ambil kalau ada, buat kalau belum", seperti tag, kategori, atau user dari login Google.

**Hati-hati:** ini dua query terpisah. Dua request bersamaan bisa sama-sama tidak ketemu lalu sama-sama INSERT. Kolom UNIQUE akan menolak yang kedua dengan error `duplicate key value violates unique constraint`, jadi tetap cek `err`.

```go
var user User
err := db.Where(User{Email: email}).
	Attrs(User{Name: name}).
	FirstOrCreate(&user).Error
// 1. SELECT * FROM users
//    WHERE users.email = 'andi@mail.com'
//    ORDER BY users.id LIMIT 1
// 2a. tidak ketemu: INSERT INTO users
// (name,email,age,...)
//     VALUES ('Andi','andi@mail.com',0,...)
//     RETURNING id
//     name dari Attrs, email dari Where
// 2b. ketemu: tidak ada query lagi,
//     user berisi data lama dari database
```

#### Ambil dan perbarui, atau buat

Mirip "Ambil atau buat", tapi memakai `Assign`, bukan `Attrs`.

- `Assign(User{Name: name})` **selalu** dipakai. Kalau data ketemu, GORM menjalankan UPDATE untuk kolom itu. Kalau tidak ketemu, nilainya ikut di INSERT.
- Ringkasnya: `Attrs` = nilai awal untuk data baru, `Assign` = nilai yang wajib berlaku, baik data lama maupun baru.

**Pakai kalau:** data yang harus selalu diperbarui saat login atau sinkronisasi, misalnya nama dan foto profil dari Google yang bisa berubah.

**Hati-hati:** sama seperti `Attrs`, ini bukan satu query atomik. Untuk sinkronisasi massal, pakai upsert.

```go
var user User
err := db.Where(User{Email: email}).
	Assign(User{Name: name}).
	FirstOrCreate(&user).Error
// 1. SELECT * FROM users
//    WHERE users.email = 'andi@mail.com'
//    ORDER BY users.id LIMIT 1
// 2a. ketemu (id 1): UPDATE users
//     SET
//     name='Andi',updated_at='2026-12-16
//     10:00:00'
//     WHERE users.email = 'andi@mail.com'
//     AND id = 1
// 2b. tidak ketemu: INSERT INTO users
// (name,email,...)
//     VALUES ('Andi','andi@mail.com',...)
//     RETURNING id
```

#### Upsert

Satu INSERT dengan tambahan `ON CONFLICT (email) DO UPDATE`. Database sendiri yang memutuskan insert atau update.

- `Columns`: kolom UNIQUE yang dicek bentrok, menjadi `ON CONFLICT (email)`. Di PostgreSQL bagian ini **wajib**: tanpa `Columns`, query ditolak dengan `ON CONFLICT DO UPDATE requires inference specification or constraint name`.
- `DoUpdates`: kolom yang diperbarui kalau bentrok. `AssignmentColumns` mengambil nilainya dari data yang baru dikirim (`excluded.name`, `excluded.age`).
- `RETURNING id` mengisi `user.ID`, baik untuk baris baru maupun baris lama yang diperbarui.

**Pakai kalau:** sinkronisasi atau import ulang data yang mungkin sudah ada. Aman dipanggil bersamaan karena hanya satu query.

**Hati-hati:** kolom di `Columns` harus punya index UNIQUE atau PRIMARY KEY. Kalau tidak, PostgreSQL menolak dengan `there is no unique or exclusion constraint matching the ON CONFLICT specification`. Upsert yang berakhir UPDATE tetap memakai satu nomor dari sequence id, jadi id baris baru berikutnya bisa melompat. Detail di bab Clause.

```go
user := User{
	Name:  name,
	Email: email,
	Age:   age,
}
err := db.Clauses(clause.OnConflict{
	Columns: []clause.Column{
		{Name: "email"},
	},
	DoUpdates: clause.AssignmentColumns(
		[]string{"name", "age"},
	),
}).Create(&user).Error
// INSERT INTO users (name,email,age,...)
// VALUES ('Andi','andi@mail.com',25,...)
// ON CONFLICT (email) DO UPDATE SET
//   name=excluded.name,age=excluded.age
// RETURNING id
// andi@mail.com belum ada: baris baru
// dibuat
// sudah ada: baris itu diperbarui,
// name jadi Andi dan age jadi 25
```

</div>

**Hasil:** isi tabel `users` setelah kartu "Satu data" lalu "Banyak data sekaligus" dijalankan:

| id | name | email | age | active | created_at |
|---|---|---|---|---|---|
| 1 | Andi | andi@mail.com | 25 | false | 2026-12-16 10:00:00+00 |
| 2 | Budi | budi@mail.com | 30 | false | 2026-12-16 10:00:00+00 |
| 3 | Cici | cici@mail.com | 22 | false | 2026-12-16 10:00:00+00 |
| 4 | Dodi | dodi@mail.com | 28 | false | 2026-12-16 10:00:00+00 |

`id` diisi oleh sequence PostgreSQL (`users_id_seq`). `updated_at` sama dengan `created_at`, sedangkan `company_id` dan `deleted_at` bernilai NULL. `active` bernilai false karena field itu tidak diisi di struct (nilai nol untuk `bool`).

**Rekomendasi:** pakai "Satu data" atau "Banyak data sekaligus". Untuk "buat kalau belum ada" yang bisa dipanggil bersamaan, pakai upsert daripada `FirstOrCreate`.

Kalau struct punya relasi yang terisi (misalnya `user.Company.Name`), `Create` ikut menyimpan relasinya lebih dulu: `INSERT INTO companies (name) VALUES (...) ON CONFLICT DO NOTHING RETURNING id`, lalu `company_id` di user diisi dengan id itu. Hati-hati: kalau perusahaan dengan nama itu sudah ada, `DO NOTHING` tidak mengembalikan id, sehingga `company_id` menjadi 0 dan INSERT user gagal dengan `violates foreign key constraint "fk_users_company"`. Untuk perusahaan yang sudah ada, isi `CompanyID` sendiri dan pakai `Omit("Company")`.

## Ambil satu data

**Kegunaan:** halaman detail (`GET /users/:id`), login (cari berdasarkan email), cek apakah data ada.

**Input:** `id` = id user, `email` = email yang dicari. **Hasil:** `var user User`.

<div class="versions">

#### Berdasarkan id ★

`First(&user, id)` mencari berdasarkan primary key. Angka di argumen kedua otomatis menjadi `WHERE users.id = $1`.

- `First` selalu menambahkan `ORDER BY` primary key dan `LIMIT 1`.
- Kalau tidak ketemu, `err` berisi `gorm.ErrRecordNotFound`.

**Pakai kalau:** halaman detail atau endpoint `GET /users/:id`.

**Hati-hati:** kalau tidak ada data, `user` tetap berisi nilai nol. Selalu cek `err` dulu sebelum memakai `user`.

```go
err := db.First(&user, id).Error
// SELECT * FROM users WHERE users.id = $1
//   ORDER BY users.id LIMIT $2
```

#### Dengan kondisi ★

`Where` menulis kondisi, lalu `First` mengambil baris pertama yang cocok (diurutkan berdasarkan id).

- Nilai dikirim lewat `?`, jadi aman dari SQL injection.
- Bisa disambung beberapa `Where`: semuanya digabung dengan AND.

**Pakai kalau:** mencari berdasarkan kolom selain id, misalnya login dengan email, atau mencari pesanan milik user tertentu (`Where("id = ? AND user_id = ?", ...)`).

```go
err := db.Where("email = ?", email).
	First(&user).Error
// SELECT * FROM users WHERE email = $1
//   ORDER BY users.id LIMIT $2
```

#### Kondisi langsung di First

Kondisi ditulis langsung sebagai argumen `First`. SQL yang dihasilkan sama persis dengan versi `Where(...).First(...)`.

**Pakai kalau:** kondisinya cuma satu dan kamu mau kode lebih pendek.

**Hati-hati:** untuk kondisi lebih dari satu, versi `Where` lebih mudah dibaca dan bisa disusun bertahap.

```go
err := db.First(
	&user,
	"email = ?",
	email,
).Error
// SELECT * FROM users WHERE email = $1
//   ORDER BY users.id LIMIT $2
```

#### Tanpa ORDER BY

`Take` sama seperti `First`, tapi tanpa `ORDER BY`. Database mengembalikan baris mana saja yang cocok.

**Pakai kalau:** kolomnya UNIQUE (email, username, kode voucher), jadi hasilnya pasti satu. Tanpa ORDER BY, query sedikit lebih ringan.

**Hati-hati:** jangan pakai `Take` untuk kondisi yang bisa cocok dengan banyak baris. Baris yang terambil bisa berbeda-beda setiap kali query dijalankan.

```go
err := db.Where("email = ?", email).
	Take(&user).Error
// SELECT * FROM users
//   WHERE email = $1 LIMIT $2
```

#### Data terakhir

`Last` mengurutkan primary key dari besar ke kecil (`ORDER BY id DESC`), lalu mengambil satu baris.

**Pakai kalau:** butuh data yang paling baru dibuat, misalnya pesanan terakhir user (`Where("user_id = ?", id).Last(&order)`).

**Hati-hati:** "terakhir" di sini berarti id terbesar. Kalau yang dimaksud waktu terbaru di kolom lain, pakai `Order("created_at DESC").First(...)`.

```go
err := db.Last(&user).Error
// SELECT * FROM users
//   ORDER BY users.id DESC LIMIT $1
```

</div>

**Rekomendasi:** `First`. Ketiganya (`First`, `Take`, `Last`) mengembalikan error `gorm.ErrRecordNotFound` kalau data tidak ada. Cek dengan `errors.Is(err, gorm.ErrRecordNotFound)` untuk membalas 404.

Hati-hati memakai ulang variabel: kalau `user.ID` sudah berisi 3, `db.First(&user)` menjadi `WHERE users.id = 3`. Pakai variabel baru (`var user User`) untuk setiap pencarian.

## Ambil banyak data dengan kondisi

**Kegunaan:** halaman daftar, pencarian, filter dari query string (`?active=true&min_age=18`).

**Input:** `minAge` = umur minimal, `name` = nama, `ids` = `[]uint`, `kw` = kata kunci. **Hasil:** `var users []User`.

<div class="versions">

#### String dengan ? ★

Kondisi ditulis seperti SQL biasa. Setiap `?` diganti dengan argumen setelahnya, sesuai urutan.

- Driver yang mengirim nilainya secara terpisah dari SQL, jadi input user tidak bisa mengubah query.
- Bisa memakai operator apa pun: `>`, `<`, `BETWEEN ? AND ?`, `DATE(created_at) = ?`.

**Pakai kalau:** hampir semua kondisi. Paling jelas karena SQL-nya terlihat apa adanya.

**Hati-hati:** jangan menyambung input dengan `+` (`"name = '" + name + "'"`). Itu membuka celah SQL injection.

```go
err := db.Where(
	"age >= ? AND active = ?",
	minAge,
	true,
).Find(&users).Error
// SELECT * FROM users
//   WHERE (age >= $1 AND active = $2)
```

#### Struct

GORM mengubah setiap field yang terisi menjadi `kolom = ?`, digabung dengan AND.

- Field bernilai nol (`0`, `""`, `false`, `nil`) **diabaikan**, karena GORM tidak bisa membedakan "sengaja 0" dengan "tidak diisi".
- Pada contoh ini `Age: 0` hilang, jadi query mencari semua umur.

**Pakai kalau:** mencocokkan dengan nilai yang pasti tidak nol, misalnya nama atau email.

**Hati-hati:** filter `Active: false` atau `Age: 0` tidak akan berjalan. Pakai map atau string untuk nilai seperti itu.

```go
err := db.Where(&User{Name: name, Age: 0}).
	Find(&users).Error
// SELECT * FROM users WHERE users.name = $1
// age = 0 hilang dari WHERE
```

#### Map

Setiap key menjadi `kolom = ?`, digabung dengan AND. Berbeda dengan struct, **semua** key dipakai, termasuk nilai nol.

- Key adalah nama kolom (`"age"`), bukan nama field Go.
- Urutan kondisi di SQL mengikuti urutan abjad key.

**Pakai kalau:** pencocokan `=` yang nilainya bisa 0/false, atau kondisinya dibangun dinamis dari input (`filters["active"] = false`).

```go
err := db.Where(map[string]any{
	"name": name,
	"age":  0,
}).Find(&users).Error
// SELECT * FROM users
//   WHERE (users.age = $1 AND users.name =
//   $2)
```

#### IN

Slice di posisi `?` otomatis diubah menjadi daftar `($1,$2,$3)` sesuai panjangnya.

**Pakai kalau:** mengambil banyak data berdasarkan daftar id, misalnya id dari request `?ids=1,2,3` atau dari hasil query lain.

**Hati-hati:** slice kosong menjadi `IN (NULL)` dan hasilnya selalu kosong (tidak error). Kalau slice kosong artinya "tanpa filter", lewati `Where`-nya.

```go
err := db.Where("id IN ?", ids).
	Find(&users).Error
// SELECT * FROM users
//   WHERE id IN ($1,$2,$3)
```

#### Daftar primary key

Slice id dikirim langsung sebagai argumen kedua `Find`. GORM tahu itu primary key dan membuat `users.id IN (...)`.

**Pakai kalau:** cukup memfilter berdasarkan id, tanpa kondisi lain. Lebih pendek daripada `Where("id IN ?", ids)`.

**Hati-hati:** hanya untuk primary key. Untuk kolom lain, pakai versi `Where("kolom IN ?", ...)`.

```go
err := db.Find(&users, ids).Error
// SELECT * FROM users
//   WHERE users.id IN ($1,$2,$3)
```

#### ILIKE / LIKE

Mencari teks yang cocok dengan pola. `%` berarti "teks apa saja".

- Di PostgreSQL `LIKE` membedakan huruf besar dan kecil: `"%an%"` cocok dengan Dani dan Hanna, tapi **tidak** dengan Andi. `ILIKE` mengabaikan besar/kecil, jadi Andi ikut.
- `%` ditaruh di **nilai** (`"%"+kw+"%"`), bukan di string SQL. Nilainya tetap lewat `?`, jadi aman.
- `"%"+kw+"%"` selalu membaca seluruh tabel. Pencarian awalan (`kw+"%"`) baru bisa memakai index kalau index-nya dibuat dengan `varchar_pattern_ops` (atau database memakai collation `C`).

**Pakai kalau:** kotak pencarian nama atau judul. Biasanya pakai `ILIKE`, karena user tidak peduli huruf besar atau kecil.

**Hati-hati:** kalau user mengetik `%` atau `_`, karakter itu ikut berlaku sebagai wildcard.

```go
err := db.Where("name ILIKE ?", "%"+kw+"%").
	Find(&users).Error
// SELECT * FROM users WHERE name ILIKE $1
// kw = "an": Andi, Dani, Hanna
// dengan LIKE: Dani, Hanna (Andi tidak)
```

#### OR

`Or` menyambung kondisi dengan OR. GORM membungkus semua kondisi di WHERE dengan satu kurung.

**Pakai kalau:** salah satu kondisi cukup, misalnya "user nonaktif atau masih di bawah umur".

**Hati-hati:** di SQL, AND lebih kuat daripada OR. `Where(a).Where(b).Or(c)` menjadi `(a AND b OR c)`, artinya `(a AND b) OR c`. Kalau maksudmu `a AND (b OR c)`, pakai versi "Kurung".

```go
err := db.Where("active = ?", false).
	Or("age < ?", minAge).Find(&users).Error
// SELECT * FROM users
//   WHERE (active = $1 OR age < $2)
```

#### NOT

`Not` membalik kondisi: hasilnya adalah baris yang **tidak** cocok.

- Bisa juga dengan struct atau map: `Not(map[string]any{"name": names})` menjadi `NOT IN`.

**Pakai kalau:** mengecualikan data, misalnya semua user kecuali yang aktif, atau semua produk kecuali kategori tertentu.

**Hati-hati:** baris dengan nilai NULL di kolom itu tidak ikut terambil, karena `NOT (NULL = x)` hasilnya NULL, bukan true.

```go
err := db.Not("active = ?", true).
	Find(&users).Error
// SELECT * FROM users WHERE NOT active = $1
```

#### Kurung: AND (... OR ...)

`db.Where(...).Or(...)` yang dimasukkan ke dalam `Where` lain menjadi satu grup dalam kurung.

- Grup dalam kurung dihitung lebih dulu, lalu digabung dengan AND ke kondisi luar.
- Hasilnya: `active = $1 AND (age < $2 OR name LIKE $3)`.

**Pakai kalau:** ada kondisi wajib dan beberapa kondisi pilihan, misalnya "harus aktif, dan (cocok nama atau cocok email)".

**Hati-hati:** grup di dalam harus diawali `db.Where(...)`, bukan disambung ke query luar.

```go
err := db.Where("active = ?", true).
	Where(db.Where("age < ?", minAge).
		Or("name LIKE ?", "%"+kw+"%")).
	Find(&users).Error
// SELECT * FROM users WHERE active = $1
//   AND (age < $2 OR name LIKE $3)
```

#### Filter opsional ★

Query dibangun bertahap di variabel `q`. Setiap `Where` hanya ditambahkan kalau inputnya diisi, lalu semua kondisi digabung dengan AND saat `Find` dijalankan.

- Tulis `q = q.Where(...)`, yaitu simpan kembali hasil setiap method ke `q`, supaya semua kondisi pasti tersambung.
- `q` yang sama bisa dipakai untuk `q.Count(&total)` lalu `q.Limit(size).Find(&users)`, sehingga kondisi total dan halaman sama.

**Pakai kalau:** endpoint list dengan filter opsional dari query string (`?name=&min_age=`).

```go
q := db.Model(&User{})
if name != "" {
	q = q.Where("name = ?", name)
}
err := q.Where("age >= ?", minAge).
	Find(&users).Error
// SELECT * FROM users
//   WHERE name = $1 AND age >= $2
```

</div>

**Rekomendasi:** string dengan `?` untuk kondisi tetap, filter opsional untuk input dari user. `Find` tidak pernah mengembalikan `ErrRecordNotFound`; kalau tidak ada data, hasilnya slice kosong dengan `err == nil`.

## Pilih kolom (SELECT)

**Kegunaan:** response API yang hanya butuh beberapa kolom, dropdown (id + nama), daftar email untuk dikirimi notifikasi.

**Hasil:** `var users []User`, `var views []UserView`, `var emails, names []string`.

<div class="versions">

#### Sebutkan kolomnya

`Select` mengganti `SELECT *` dengan kolom yang disebut saja. Hasilnya tetap di-scan ke `[]User`.

**Pakai kalau:** sesekali butuh beberapa kolom dan tidak mau membuat struct baru.

**Hati-hati:** field yang tidak di-SELECT tetap ada di `User`, tapi berisi nilai nol (`Email` = `""`). Kalau struct ini dikirim sebagai JSON atau disimpan dengan `Save`, nilai kosong itu bisa dikira data asli.

```go
err := db.Select("id", "name").
	Find(&users).Error
// SELECT id,name FROM users
```

#### Struct kecil ★

GORM melihat field di `UserView` (`ID`, `Name`) dan otomatis hanya mengambil kolom itu.

- `Model(&User{})` **wajib**: tabelnya diambil dari model. Tanpa `Model`, GORM mencari tabel `user_views` dan gagal dengan `relation "user_views" does not exist`.
- Bisa disambung dengan `Where`, `Order`, `Limit` seperti biasa.

**Pakai kalau:** response API. Kolom yang dikirim keluar jelas dari tipe datanya, dan kolom sensitif (password) tidak mungkin ikut terambil.

```go
err := db.Model(&User{}).Find(&views).Error
// SELECT users.id,users.name FROM users
```

#### Satu kolom ke slice ★

`Pluck` mengambil **satu** kolom dan langsung mengisinya ke slice biasa.

**Pakai kalau:** butuh daftar nilai saja, misalnya semua email untuk dikirimi notifikasi, atau id untuk query berikutnya.

**Hati-hati:** hanya untuk satu kolom. Untuk dua kolom atau lebih, pakai struct kecil. Kalau kolomnya bisa NULL (misalnya `company_id`), scan gagal dengan error `converting NULL to uint is unsupported`. Tambahkan `Where("company_id IS NOT NULL")` dulu.

```go
err := db.Model(&User{}).
	Pluck("email", &emails).Error
// SELECT email FROM users
```

#### Tanpa duplikat

`Distinct()` menambahkan `DISTINCT`, jadi nilai yang sama hanya muncul sekali.

- Bisa juga `Distinct("name")` untuk menyebut kolomnya langsung.
- `Distinct("company_id").Count(&n)` menjadi `COUNT(DISTINCT(company_id))`, berguna untuk menghitung jumlah nilai unik.

**Pakai kalau:** mengisi pilihan filter, misalnya daftar kota yang benar-benar ada di data.

```go
err := db.Model(&User{}).Distinct().
	Pluck("name", &names).Error
// SELECT DISTINCT name FROM users
```

</div>

**Rekomendasi:** struct kecil untuk data yang dikirim keluar, `Pluck` untuk satu kolom.

## Urutan dan pagination

**Kegunaan:** daftar terbaru di atas, halaman 1, 2, 3 di tabel admin, infinite scroll.

**Input:** `page` = nomor halaman (mulai 1), `size` = jumlah per halaman, `lastID` = id terakhir di halaman sebelumnya. **Hasil:** `var users []User`.

<div class="versions">

#### OFFSET ★

- `Order` dipanggil dua kali, jadi hasilnya digabung dengan koma (`created_at DESC, id DESC`).
- `Limit(size)` = jumlah baris per halaman.
- `Offset((page-1)*size)` = jumlah baris yang dilewati. Halaman 1 melewati 0 baris, halaman 2 melewati `size` baris, dan seterusnya.

**Pakai kalau:** tabel admin dengan nomor halaman dan total halaman. Hitung total dengan `Count` memakai kondisi yang sama.

**Hati-hati:** di halaman jauh (OFFSET 100000), database tetap membaca semua baris yang dilewati, jadi makin lambat. Offset negatif diabaikan GORM, jadi pastikan `page >= 1`.

```go
err := db.Order("created_at DESC").
	Order("id DESC").
	Limit(size).
	Offset((page - 1) * size).
	Find(&users).Error
// page 2, size 3:
// SELECT * FROM users
//   ORDER BY created_at DESC,id DESC
//   LIMIT $1 OFFSET $2 ($1 = 3, $2 = 3)
```

#### Keyset (cursor)

Bukan melewati N baris, tapi melanjutkan dari id terakhir yang sudah dilihat: `WHERE id < lastID`. Dengan index, database langsung melompat ke posisi itu.

- Halaman pertama: tanpa `Where`. Halaman berikutnya: kirim id terakhir dari halaman sebelumnya sebagai `lastID` (cursor).
- Kecepatannya sama di halaman mana pun.

**Pakai kalau:** infinite scroll, feed, API dengan "load more", atau tabel jutaan baris.

**Hati-hati:** tidak bisa langsung lompat ke halaman 50. Kalau diurutkan berdasarkan kolom lain (misalnya `created_at`), cursor-nya harus pasangan `(created_at, id)`. Lihat trik 23 di Tips & Trik SQL.

```go
err := db.Where("id < ?", lastID).
	Order("id DESC").
	Limit(size).
	Find(&users).Error
// SELECT * FROM users WHERE id < $1
//   ORDER BY id DESC LIMIT $2
```

</div>

**Rekomendasi:** OFFSET untuk kebanyakan halaman admin, keyset untuk feed atau tabel jutaan baris. Selalu tambahkan kolom unik (`id`) di akhir ORDER BY supaya urutan tidak berubah antar halaman.

## Count, Group, dan agregasi

**Kegunaan:** total data untuk pagination, jumlah user per perusahaan, laporan.

**Input:** `minAge` = umur minimal. **Hasil:** `var total int64`, `var totals []CompanyTotal`.

<div class="versions">

#### Hitung baris ★

`Count` menjalankan `SELECT count(*)` dengan kondisi yang sama, lalu menyimpan hasilnya ke variabel `int64`.

- `Model(&User{})` menentukan tabelnya.
- Kondisi `deleted_at IS NULL` tetap ikut, jadi data yang sudah di-soft delete tidak dihitung.

**Pakai kalau:** total data untuk pagination ("halaman 2 dari 10"), atau cek ada/tidaknya data (`total > 0`).

**Hati-hati:** variabelnya harus `int64`. Jangan pakai `Count` lalu `Find` hanya untuk cek ada atau tidak, karena itu dua query.

```go
err := db.Model(&User{}).
	Where("age >= ?", minAge).
	Count(&total).Error
// SELECT count(*) FROM users
//   WHERE age >= $1
```

#### GROUP BY ke struct ★

- `Select` menulis kolom dan fungsi agregat beserta aliasnya (`COUNT(*) AS total`).
- `Group` mengelompokkan baris, satu hasil per `company_id`.
- `Having` memfilter **hasil kelompok** (setelah dihitung). `Where` memfilter baris **sebelum** dihitung.
- `Scan` mengisi hasil ke `[]CompanyTotal`. Alias `total` masuk ke field `Total`, `company_id` masuk ke `CompanyID`.

**Pakai kalau:** laporan seperti jumlah user per perusahaan, omzet per bulan, atau rata-rata nilai per kelas.

**Hati-hati:** kalau alias tidak cocok dengan nama field, field itu diam-diam tetap 0 (tidak error). PostgreSQL juga menolak kolom di `Select` yang tidak ada di `Group` dan bukan agregat: `column "users.name" must appear in the GROUP BY clause or be used in an aggregate function`. User tanpa perusahaan (`company_id` NULL) menjadi satu kelompok sendiri dengan `CompanyID` 0.

```go
err := db.Model(&User{}).
	Select("company_id, COUNT(*) AS total").
	Group("company_id").
	Having("COUNT(*) > ?", 0).
	Scan(&totals).Error
// SELECT company_id, COUNT(*) AS total
//   FROM users
//   GROUP BY company_id
//   HAVING COUNT(*) > $1
```

</div>

**Rekomendasi:** `Count` untuk jumlah baris, `Select(...)` + `Scan` ke struct untuk agregasi lain.

## Ambil data relasi

**Kegunaan:** daftar user beserta nama perusahaannya, detail user beserta pesanannya.

**Input:** `minTotal` = total pesanan minimal, `companyName` = nama perusahaan. **Hasil:** `var users []User`.

<div class="versions">

#### Preload ★

`Preload("Company")` menjalankan dua query: pertama mengambil users, lalu mengambil semua company yang dibutuhkan sekaligus dengan `IN (...)`, dan memasangkannya ke `user.Company`.

- Nama di `Preload` adalah **nama field** struct (`"Company"`, `"Orders"`), bukan nama tabel.
- Relasi bertingkat: `Preload("Orders.Items")`. Semua relasi: `Preload(clause.Associations)`.
- Kalau query pertama kosong, query kedua tidak dijalankan.

**Pakai kalau:** relasi has-many (`Orders`) dan many-to-many. Mencegah masalah N+1 (satu query per user).

```go
err := db.Preload("Company").
	Find(&users).Error
// SELECT * FROM users
// SELECT * FROM companies
//   WHERE companies.id IN (...)
```

#### Preload dengan kondisi

Argumen tambahan di `Preload` menjadi kondisi untuk query **relasinya** saja (`orders`), bukan untuk users.

- Untuk urutan atau limit relasi, pakai fungsi: `Preload("Orders", func(db *gorm.DB) *gorm.DB { return db.Order("total DESC") })`.

**Pakai kalau:** hanya butuh sebagian relasi, misalnya pesanan yang masih aktif atau di atas nominal tertentu.

**Hati-hati:** user yang tidak punya pesanan cocok **tetap** ikut, dengan `Orders` kosong. Untuk memfilter user berdasarkan pesanannya, pakai `Joins` atau subquery.

```go
err := db.Preload(
	"Orders",
	"total > ?",
	minTotal,
).Find(&users).Error
// SELECT * FROM users
// SELECT * FROM orders
//   WHERE orders.user_id IN ($1,...)
//   AND total > $6
// (5 user: $1-$5 = id user, $6 = minTotal)
```

#### Joins ★

`Joins("Company")` membuat satu query dengan `LEFT JOIN`. Kolom company diambil dengan alias `"Company__id"`, `"Company__name"`, lalu GORM mengisinya ke `user.Company`.

- Alias tabelnya adalah nama field, dan GORM menulisnya dalam tanda kutip: `"Company"`. Di PostgreSQL nama dalam kutip membedakan huruf besar/kecil, jadi di `Where` tulis `"Company".name` (pakai string backtick di Go). Tanpa kutip, `Company.name` dibaca sebagai `company.name` dan gagal dengan `missing FROM-clause entry for table "company"`.
- LEFT JOIN: user tanpa perusahaan tetap ikut, dengan `Company` kosong.

**Pakai kalau:** relasi belongs-to atau has-one, terutama kalau perlu filter atau sort berdasarkan kolom relasi (misalnya urut berdasarkan `"Company".name`).

**Hati-hati:** jangan dipakai untuk has-many (`Joins("Orders")`). Di GORM v1.31 itu membuat program panic saat mengisi hasil. Pakai `Preload` untuk relasi banyak.

```go
err := db.Joins("Company").
	Where(
		`"Company".name = ?`,
		companyName,
	).
	Find(&users).Error
// SELECT users.id,..., "Company".id AS
//   "Company__id", ...
// FROM users LEFT JOIN companies "Company"
//   ON users.company_id = "Company".id
// WHERE "Company".name = $1
```

#### InnerJoins

Sama seperti `Joins("Company")`, tapi memakai `INNER JOIN`: hanya baris yang punya pasangan di tabel relasi yang diambil.

**Pakai kalau:** data tanpa relasi memang tidak boleh muncul, misalnya hanya user yang sudah terhubung ke perusahaan.

**Hati-hati:** kalau `company_id` NULL atau perusahaannya sudah dihapus, user itu hilang dari hasil tanpa error.

```go
err := db.InnerJoins("Company").
	Find(&users).Error
// ... FROM users
//   INNER JOIN companies "Company"
//   ON users.company_id = "Company".id
```

#### JOIN manual

`Joins` dengan string SQL lengkap menambahkan JOIN apa adanya. GORM tetap hanya mengambil kolom `users` dan **tidak** mengisi `user.Company`.

**Pakai kalau:** hanya perlu memfilter berdasarkan tabel lain, atau join yang tidak didefinisikan sebagai relasi di struct.

**Hati-hati:** kalau join ke relasi has-many (misalnya `orders`), satu user bisa muncul berkali-kali. Tambahkan `Distinct()` atau pakai `WHERE EXISTS`.

```go
err := db.Joins(
	"JOIN companies ON companies.id = users.company_id",
).
	Where(
		"companies.name = ?",
		companyName,
	).
	Find(&users).Error
// SELECT users.id,... FROM users
//   JOIN companies ON companies.id =
//   users.company_id
//   WHERE companies.name = $1
```

</div>

**Rekomendasi:** `Joins` untuk relasi tunggal (Company), `Preload` untuk relasi banyak (Orders). Detail di [Preload & Joins](#gorm--preload-joins).

## Update

**Kegunaan:** edit profil, ganti status pesanan, kurangi stok, aktifkan banyak akun sekaligus.

**Input:** `user` = `User` yang sudah diambil (ID terisi), `id` = id user, `name` = nama baru, `age` = umur baru.

<div class="versions">

#### Save: semua kolom

`Save` mengirim **semua** field struct sebagai UPDATE, termasuk yang bernilai nol dan `created_at`.

- Kalau `user.ID` = 0, `Save` menjadi INSERT.
- Kalau id terisi tapi barisnya tidak ada, UPDATE mengenai 0 baris, lalu GORM otomatis menjalankan `INSERT ... ON CONFLICT (id) DO UPDATE` (upsert).

**Pakai kalau:** struct baru saja diambil dari database (`First`), lalu beberapa field diubah, lalu disimpan lagi.

**Hati-hati:** jangan isi struct langsung dari request lalu `Save`. Field yang tidak dikirim client menjadi kosong, dan `created_at` tertimpa `0001-01-01 00:00:00+00` (nilai nol `time.Time`).

```go
user.Age = age
err := db.Save(&user).Error
// UPDATE users
//   SET name=$1,email=$2,age=$3,active=$4,
// company_id=$5,created_at=$6,updated_at=$7,
//   deleted_at=$8 WHERE id = $9
```

#### Satu kolom ★

- `Model(&user)` menentukan tabel dan baris yang diubah, dari `user.ID`.
- `Update("name", name)` mengubah satu kolom. Nilai nol tetap disimpan.
- `updated_at` diperbarui otomatis, dan hook `BeforeUpdate`/`AfterUpdate` berjalan.

**Pakai kalau:** mengubah satu hal, misalnya ganti status pesanan atau reset password.

**Hati-hati:** kalau `user.ID` = 0 dan tidak ada `Where`, GORM menolak dengan `WHERE conditions required`, supaya tidak mengubah seluruh tabel.

```go
err := db.Model(&user).
	Update("name", name).Error
// UPDATE users
//   SET name=$1,updated_at=$2 WHERE id = $3
```

#### Beberapa kolom dari struct

`Updates` dengan struct hanya mengubah field yang **tidak nol**. Field nol dianggap "tidak diisi" dan dilewati.

**Pakai kalau:** patch dari input (PATCH /users/:id) dan tidak ada field yang perlu diubah menjadi `0`, `""`, atau `false`.

**Hati-hati:** `Updates(User{Active: false})` tidak mengubah apa pun, karena `false` adalah nilai nol. Ini bug yang sering terjadi. Pakai map atau `Select`.

```go
err := db.Model(&user).
	Updates(User{Name: name, Age: 0}).Error
// UPDATE users
//   SET name=$1,updated_at=$2 WHERE id = $3
// age tidak diubah
```

#### Beberapa kolom dari map ★

`Updates` dengan map mengubah **semua** key yang ada di map, termasuk nilai nol.

- Key adalah nama kolom.
- Urutan kolom di SQL mengikuti urutan abjad key.
- `updated_at` tetap diperbarui otomatis.

**Pakai kalau:** patch yang nilainya bisa `false`/`0`, misalnya menonaktifkan akun, atau field yang diubah ditentukan dari input.

**Hati-hati:** jangan langsung memakai map dari JSON request. Client bisa mengirim kolom apa pun (misalnya `role`). Susun map-nya sendiri dari field yang diizinkan.

```go
err := db.Model(&user).
	Updates(map[string]any{
		"name": name,
		"age":  0,
	}).Error
// UPDATE users
//   SET age=$1,name=$2,updated_at=$3
//   WHERE id = $4
```

#### Struct + Select

`Select` menentukan kolom mana yang diambil dari struct. Kolom yang disebut **selalu** disimpan, termasuk yang bernilai nol. Kolom lain diabaikan.

- `Select("*")` berarti semua kolom, termasuk yang nol.

**Pakai kalau:** kamu sudah punya struct dari input (misalnya hasil bind JSON) dan tahu persis kolom mana yang boleh diubah. Ini juga melindungi kolom lain dari ikut berubah.

```go
err := db.Model(&user).
	Select("name", "age").
	Updates(User{Name: name, Age: 0}).Error
// UPDATE users
//   SET name=$1,age=$2,updated_at=$3
//   WHERE id = $4
```

#### Berdasarkan kondisi ★

`Model(&User{})` hanya memberi tahu nama tabel. Baris yang diubah ditentukan oleh `Where`.

- Bisa mengubah banyak baris sekaligus, misalnya `Where("active = ?", false).Update("active", true)`.
- `res.RowsAffected` berisi jumlah baris yang berubah.

**Pakai kalau:** update by id dari URL tanpa SELECT dulu (lebih hemat satu query), atau update massal.

**Hati-hati:** kalau `RowsAffected` = 0, berarti tidak ada baris yang cocok (misalnya id salah). Ini bukan error, jadi cek sendiri kalau perlu membalas 404.

```go
err := db.Model(&User{}).
	Where("id = ?", id).
	Update("name", name).Error
// UPDATE users
//   SET name=$1,updated_at=$2 WHERE id = $3
```

#### Hitung di database ★

`gorm.Expr("age + ?", 1)` menulis ekspresi SQL, bukan nilai. Jadi database yang menghitung `age = age + 1` dari nilai terbarunya.

- Kalau dua request berjalan bersamaan, keduanya tetap terhitung (tidak saling menimpa).
- Bisa ditambah syarat supaya tidak minus: `Where("stock >= ?", qty).Update("stock", gorm.Expr("stock - ?", qty))`. Kalau `RowsAffected` = 0, stok tidak cukup.

**Pakai kalau:** counter, saldo, stok, poin.

**Hati-hati:** jangan baca nilai ke Go, tambah, lalu simpan lagi. Dua request bersamaan akan saling menimpa (lost update).

```go
err := db.Model(&user).
	Update(
		"age",
		gorm.Expr("age + ?", 1),
	).Error
// UPDATE users
//   SET age=age + $1,updated_at=$2
//   WHERE id = $3
```

#### Tanpa updated_at

`UpdateColumn` mengubah kolom **tanpa** memperbarui `updated_at` dan **tanpa** menjalankan hook. Untuk banyak kolom: `UpdateColumns(map...)`.

**Pakai kalau:** update teknis yang bukan perubahan oleh user, misalnya jumlah view, waktu login terakhir, atau perbaikan data lewat script.

**Hati-hati:** hook seperti validasi atau audit log di `BeforeUpdate` ikut terlewati.

```go
err := db.Model(&user).
	UpdateColumn("age", age).Error
// UPDATE users SET age=$1 WHERE id = $2
```

</div>

**Rekomendasi:** `Updates(map)` atau `Update` untuk edit dari API, `gorm.Expr` untuk angka yang bertambah/berkurang. Hindari `Save` kecuali struct-nya baru saja diambil dari database. Update tanpa `Where` dan tanpa primary key ditolak dengan error `WHERE conditions required` (`gorm.ErrMissingWhereClause`). Detail di [Update & Delete](#gorm--update-delete).

## Delete

**Kegunaan:** hapus akun, hapus item keranjang, bersihkan data lama.

**Input:** `user` = `User` dengan ID terisi, `id` = id user, `ids` = `[]uint`. **Hasil:** `var users []User`.

<div class="versions">

#### Hapus data yang sudah diambil ★

Karena model punya `DeletedAt`, `Delete` tidak menghapus baris. GORM hanya mengisi `deleted_at` dengan waktu sekarang (soft delete).

- Setelah itu, data ini otomatis tidak muncul di `Find`/`First` (`deleted_at IS NULL`).
- `user.ID` harus terisi.

**Pakai kalau:** menghapus data yang sudah diambil sebelumnya, misalnya setelah mengecek data itu milik user yang login.

**Hati-hati:** baris yang di-soft delete tetap menempati index UNIQUE. User yang mendaftar ulang dengan email yang sama akan mendapat error `duplicate key value violates unique constraint "idx_users_email"`. Di PostgreSQL ini bisa diatasi dengan partial index: tag `uniqueIndex:idx_users_email,where:deleted_at IS NULL` hanya mengunci email yang belum dihapus.

```go
err := db.Delete(&user).Error
// UPDATE users SET deleted_at=$1
//   WHERE users.id = $2 AND
//   users.deleted_at IS NULL
```

#### Berdasarkan id ★

`&User{}` hanya memberi tahu model/tabelnya. Argumen kedua adalah id (atau slice id untuk `IN`).

**Pakai kalau:** endpoint `DELETE /users/:id`. Langsung hapus tanpa SELECT dulu.

**Hati-hati:** cek `RowsAffected` untuk tahu apakah id-nya ada. Kalau data harus dicek kepemilikannya, tambahkan `Where("user_id = ?", currentUserID)`.

```go
err := db.Delete(&User{}, id).Error
// UPDATE users SET deleted_at=$1
//   WHERE users.id = $2
err = db.Delete(&User{}, ids).Error
// ... WHERE users.id IN ($2,$3)
```

#### Berdasarkan kondisi

`Where` menentukan baris yang dihapus, dan `&User{}` menentukan tabelnya. Semua baris yang cocok di-soft delete sekaligus.

**Pakai kalau:** membersihkan banyak data, misalnya semua akun nonaktif atau semua item keranjang milik satu user.

**Hati-hati:** `Delete(&User{})` tanpa kondisi ditolak dengan `WHERE conditions required`. Ini perlindungan supaya tidak menghapus seluruh tabel.

```go
err := db.Where("active = ?", false).
	Delete(&User{}).Error
// UPDATE users SET deleted_at=$1
//   WHERE active = $2
```

#### Ikut ambil yang sudah dihapus

`Unscoped()` mematikan filter otomatis `deleted_at IS NULL`, jadi data yang sudah di-soft delete ikut terambil.

- Ambil **hanya** yang terhapus: `Unscoped().Where("deleted_at IS NOT NULL")`.
- Mengembalikan data: `Unscoped().Model(&user).Update("deleted_at", nil)`.

**Pakai kalau:** halaman "sampah", fitur restore, atau laporan audit.

```go
err := db.Unscoped().Find(&users).Error
// SELECT * FROM users
```

#### Hapus permanen

`Unscoped().Delete` menjalankan `DELETE FROM` sungguhan. Baris hilang dan tidak bisa dikembalikan.

**Pakai kalau:** permintaan hapus data pribadi, cron yang membersihkan data soft delete yang sudah lama, atau tabel yang memang tidak butuh riwayat.

**Hati-hati:** kalau ada foreign key dari tabel lain (misalnya `orders.user_id`), DELETE gagal dengan `violates foreign key constraint "fk_users_orders" on table "orders"`, atau ikut menghapus anaknya kalau FK-nya `ON DELETE CASCADE`.

```go
err := db.Unscoped().
	Delete(&User{}, id).Error
// DELETE FROM users WHERE users.id = $1
```

</div>

**Rekomendasi:** pakai soft delete (`gorm.DeletedAt`) untuk data penting supaya bisa dikembalikan. Tanpa field `DeletedAt`, tiga versi pertama langsung menjadi `DELETE FROM`. Delete tanpa kondisi juga ditolak dengan `WHERE conditions required`.

## Raw SQL

**Kegunaan:** query yang sulit ditulis dengan method GORM: CTE, window function, UNION, atau SQL hasil tuning.

**Input:** `minAge` = umur minimal, `name` = nama, `email` = email. **Hasil:** `var views []UserView`.

<div class="versions">

#### SELECT ke struct ★

`Raw` menjalankan SQL apa adanya, lalu `Scan` mengisi hasilnya ke struct. Kolom dicocokkan berdasarkan nama (`name` → `Name`).

- Nilai tetap lewat `?`, jadi aman. GORM mengubah setiap `?` menjadi `$1`, `$2`, dan seterusnya untuk PostgreSQL. Slice di `?` juga menjadi `IN ($1,$2,...)`.
- Bisa scan ke satu struct, slice struct, atau `map[string]any`.

**Pakai kalau:** query yang sulit ditulis dengan method GORM: CTE (`WITH`), window function, UNION, atau SQL yang sudah di-tuning.

**Hati-hati:** filter soft delete tidak ditambahkan otomatis. Tulis sendiri `AND deleted_at IS NULL`.

```go
err := db.Raw(
	"SELECT id, name FROM users WHERE age > ?",
	minAge,
).Scan(&views).Error
// SELECT id, name FROM users WHERE age > $1
```

#### Parameter bernama

Placeholder ditulis sebagai `@nama`, lalu nilainya dikirim dengan `sql.Named("nama", nilai)`. Bisa juga dengan satu `map[string]any{"name": name}`.

- Nilai yang sama bisa dipakai berkali-kali di SQL tanpa mengulang argumen.

**Pakai kalau:** query panjang dengan banyak parameter. Lebih mudah dibaca dan tidak salah urutan dibanding deretan `?`.

```go
err := db.Raw(
	"SELECT id, name FROM users WHERE name = @name OR email = @email",
	sql.Named("name", name),
	sql.Named("email", email),
).Scan(&views).Error
// SELECT id, name FROM users
//   WHERE name = $1 OR email = $2
```

#### INSERT / UPDATE / DELETE ★

`Exec` menjalankan perintah yang tidak mengembalikan baris.

- `res.Error` berisi error.
- `res.RowsAffected` berisi jumlah baris yang berubah.

**Pakai kalau:** UPDATE/DELETE massal dengan SQL khusus, perintah DDL, atau SQL yang tidak bisa dibuat dengan method GORM.

**Hati-hati:** `Exec` tidak menjalankan hook dan tidak mengisi `updated_at`. Semua harus ditulis sendiri di SQL.

```go
res := db.Exec(
	"UPDATE users SET active = ? WHERE age < ?",
	false,
	minAge,
)
// UPDATE users SET active = $1
//   WHERE age < $2
```

</div>

**Rekomendasi:** `Raw(...).Scan` untuk SELECT, `Exec` untuk perintah yang mengubah data. Raw SQL tidak menambahkan `deleted_at IS NULL` sendiri, jadi tulis kondisi itu sendiri kalau perlu. Detail di [Raw SQL](#gorm--raw-sql).

## Transaction

**Kegunaan:** beberapa query yang harus berhasil semua atau batal semua: checkout (buat order + kurangi stok), transfer saldo.

**Input:** `order` = `Order` baru, `userID` = id user.

<div class="versions">

#### Callback ★

GORM membuka transaksi, menjalankan fungsimu dengan `tx`, lalu:

- `return nil` → COMMIT.
- `return err` atau panic → ROLLBACK, dan error itu dikembalikan ke `err`.
- Transaksi di dalam transaksi memakai SAVEPOINT: kalau yang dalam gagal, hanya bagian dalam yang dibatalkan.

**Pakai kalau:** beberapa query yang harus berhasil semua atau batal semua, misalnya checkout atau transfer saldo.

**Hati-hati:** semua query di dalam harus lewat `tx`. Query lewat `db` berjalan di luar transaksi dan tidak ikut di-rollback. Di PostgreSQL, setelah satu query di `tx` gagal, semua query berikutnya ditolak dengan `current transaction is aborted, commands ignored until end of transaction block` sampai ROLLBACK, jadi langsung `return err`.

```go
err := db.Transaction(func(
	tx *gorm.DB,
) error {
	if err := tx.Create(
		&order,
	).Error; err != nil {
		return err
	}
	return tx.Model(&User{}).
		Where("id = ?", userID).
		Update(
			"age",
			gorm.Expr("age + ?", 1),
		).Error
})
```

#### Manual

`Begin` membuka transaksi dan mengembalikan `tx`. Setelah itu kamu sendiri yang memutuskan `Commit` (simpan) atau `Rollback` (batalkan).

**Pakai kalau:** transaksi dibuka dan ditutup di tempat berbeda, misalnya dibuka di middleware lalu di-commit setelah handler selesai.

**Hati-hati:** kalau ada jalur `return` yang lupa memanggil `Rollback`, koneksi tertahan dan bisa membuat pool koneksi habis. Banyak orang menambahkan `defer tx.Rollback()` tepat setelah `Begin`. Memanggilnya setelah `Commit` tidak membatalkan apa pun; hanya mengembalikan error `transaction has already been committed or rolled back` yang boleh diabaikan.

```go
tx := db.Begin()
err := tx.Create(&order).Error
if err == nil {
	err = tx.Model(&User{}).
		Where("id = ?", userID).
		Update(
			"age",
			gorm.Expr("age + ?", 1),
		).Error
}
if err != nil {
	tx.Rollback()
} else {
	err = tx.Commit().Error
}
```

</div>

**Rekomendasi:** `db.Transaction`. Query lewat `db` (bukan `tx`) berjalan di luar transaksi dan tidak ikut di-rollback. Detail di [Transaction](#gorm--transaction).

## Upsert lanjutan

**Kegunaan:** counter harian (jumlah view halaman per hari), menyimpan tag atau kategori cukup sekali tanpa error, sinkronisasi data dari sistem lain yang tidak boleh menghidupkan lagi data yang sudah dihapus. Upsert dasar (`AssignmentColumns`) ada di kartu "Upsert" di bagian Create.

**Input:** isi tabel sebelum query:

`companies` (`name` UNIQUE)

| id | name |
|---|---|
| 1 | Acme |
| 2 | Globex |

`users` (`email` UNIQUE)

| id | name | email | age | deleted_at |
|---|---|---|---|---|
| 1 | Andi | andi@mail.com | 25 | NULL |
| 2 | Budi | budi@mail.com | 30 | 2026-12-01 09:00:00+00 |

`page_views` (primary key `path, day`, nama constraint-nya `page_views_pkey`)

| path | day | count |
|---|---|---|
| /promo | 2026-12-16 00:00:00+00 | 41 |

Nilai yang dikirim:

| companyName | name | email | age | path | day |
|---|---|---|---|---|---|
| Acme | Andi Wijaya | andi@mail.com | 26 | /promo | 2026-12-16 00:00 |

<div class="versions">

#### Lewati kalau sudah ada ★

`DoNothing: true` membuat `ON CONFLICT ... DO NOTHING`: kalau nama perusahaan sudah ada, baris baru dilewati tanpa error.

- `Columns`: kolom UNIQUE yang dicek. Di sini boleh dikosongkan: `ON CONFLICT DO NOTHING` melewati bentrok di unique index mana pun.
- `res.RowsAffected`: 1 kalau baris baru dibuat, 0 kalau sudah ada.
- Ini pengganti `INSERT IGNORE` milik MySQL, yang tidak ada di PostgreSQL.

**Pakai kalau:** data yang cukup disimpan sekali, misalnya tag, kategori, token device, atau email newsletter.

**Hati-hati:** kalau datanya sudah ada, `RETURNING id` tidak mengembalikan baris apa pun, jadi `company.ID` tetap 0. Kalau butuh id-nya, ambil dengan `Where("name = ?", companyName).First(...)`. Kelebihannya di dalam transaksi: INSERT biasa yang kena duplikat membuat transaksi PostgreSQL batal (`current transaction is aborted`), sedangkan `DO NOTHING` tidak error sama sekali.

```go
company := Company{Name: companyName}
res := db.Clauses(clause.OnConflict{
	Columns: []clause.Column{
		{Name: "name"},
	},
	DoNothing: true,
}).Create(&company)
// INSERT INTO companies (name)
// VALUES ('Acme')
// ON CONFLICT (name) DO NOTHING
// RETURNING id
// Acme sudah ada: res.RowsAffected = 0,
// company.ID tetap 0, res.Error nil
```

#### Timpa semua kolom

`UpdateAll: true` mengisi **semua** kolom baris lama dengan nilai dari data baru (`excluded.kolom`), kecuali primary key dan `created_at`. `updated_at` diisi waktu sekarang.

- `Columns` wajib ditulis. Tanpa `Columns`, GORM memakai primary key (`ON CONFLICT (id)`), sehingga bentrok di email tidak tertangkap dan hasilnya error `duplicate key value violates unique constraint "idx_users_email"`.

**Pakai kalau:** sinkronisasi data lengkap, di mana struct dari sistem lain selalu berisi semua kolom.

**Hati-hati:** field yang tidak diisi ikut menimpa. Di contoh ini `active` menjadi false dan `company_id` menjadi NULL. `deleted_at=excluded.deleted_at` juga mengisi NULL, jadi user yang sudah di-soft delete (misalnya Budi) **hidup lagi**. Kalau tidak semua kolom terisi, pakai kartu "Upsert" (`AssignmentColumns`) dengan daftar kolom sendiri.

```go
user := User{
	Name:  name,
	Email: email,
	Age:   age,
}
err := db.Clauses(clause.OnConflict{
	Columns: []clause.Column{
		{Name: "email"},
	},
	UpdateAll: true,
}).Create(&user).Error
// INSERT INTO users (name,email,age,...)
// VALUES ('Andi Wijaya','andi@mail.com',
//   26,...)
// ON CONFLICT (email) DO UPDATE SET
//   updated_at='2026-12-16 10:00:00',
//   name=excluded.name,
//   email=excluded.email,
//   age=excluded.age,
//   active=excluded.active,
//   company_id=excluded.company_id,
//   deleted_at=excluded.deleted_at
// RETURNING id
// baris lama diperbarui, user.ID = 1
```

#### Counter: tambah ke nilai lama ★

`clause.Assignments` menulis rumus sendiri untuk kolom yang diperbarui. Dengan `gorm.Expr`, database yang menghitung dari nilai lama.

- `Columns` berisi dua kolom karena primary key-nya gabungan `(path, day)`.
- Baris belum ada: INSERT dengan `count` 1. Sudah ada: `count` lama ditambah 1.
- `page_views.count` = nilai lama di tabel, `excluded.count` = nilai yang baru dikirim. Untuk menambah sejumlah nilai yang dikirim, tulis `page_views.count + excluded.count`.

**Pakai kalau:** counter per hari (view, klik, download), atau stok masuk yang ditambahkan ke stok lama.

**Hati-hati:** tulis nama tabel di depan kolom. `count + 1` saja ditolak dengan `column reference "count" is ambiguous`. `PageView` tidak punya id otomatis, jadi tidak ada `RETURNING` dan `view.Count` di Go tetap 1. Tambahkan `clause.Returning{}` ke `Clauses` kalau butuh nilai terbarunya.

```go
view := PageView{
	Path:  path,
	Day:   day,
	Count: 1,
}
err := db.Clauses(clause.OnConflict{
	Columns: []clause.Column{
		{Name: "path"},
		{Name: "day"},
	},
	DoUpdates: clause.Assignments(
		map[string]any{
			"count": gorm.Expr(
				"page_views.count + 1",
			),
		},
	),
}).Create(&view).Error
// INSERT INTO page_views (path,day,count)
// VALUES ('/promo','2026-12-16 00:00:00',1)
// ON CONFLICT (path,day) DO UPDATE SET
//   count=page_views.count + 1
// /promo sudah ada: count 41 → 42
// path baru: baris baru dengan count 1
```

#### Update dengan syarat

`Where` di dalam `OnConflict` menjadi `DO UPDATE ... WHERE`. Baris lama hanya diperbarui kalau syaratnya benar. Kalau salah, tidak ada yang berubah dan tidak ada error.

- `clause.Where{Exprs: ...}` adalah wadah syarat, dan setiap `gorm.Expr` di dalamnya adalah satu syarat (lebih dari satu digabung dengan AND).
- Di syarat, `users.kolom` = nilai lama, `excluded.kolom` = nilai baru. Contoh lain: `users.age < excluded.age`.

**Pakai kalau:** sinkronisasi yang tidak boleh mengubah data tertentu, misalnya user yang sudah dihapus, atau data yang versinya lebih baru dari data kiriman.

**Hati-hati:** kalau syaratnya salah, `RETURNING id` tidak mengembalikan apa pun: `res.RowsAffected` = 0 dan `user.ID` tetap 0. Cek `RowsAffected` kalau perlu tahu datanya diperbarui atau tidak.

```go
user := User{
	Name:  name,
	Email: email,
	Age:   age,
}
res := db.Clauses(clause.OnConflict{
	Columns: []clause.Column{
		{Name: "email"},
	},
	DoUpdates: clause.AssignmentColumns(
		[]string{"name", "age"},
	),
	Where: clause.Where{
		Exprs: []clause.Expression{
			gorm.Expr(
				"users.deleted_at IS NULL",
			),
		},
	},
}).Create(&user)
// INSERT INTO users (name,email,age,...)
// VALUES ('Andi Wijaya','andi@mail.com',
//   26,...)
// ON CONFLICT (email) DO UPDATE SET
//   name=excluded.name,age=excluded.age
//   WHERE users.deleted_at IS NULL
// RETURNING id
// andi: diperbarui, RowsAffected 1
// budi@mail.com (sudah dihapus): tidak
// berubah, RowsAffected 0, user.ID 0
```

#### Lewat nama constraint

`OnConstraint` menunjuk unique key lewat **nama constraint**-nya, bukan daftar kolom: `ON CONFLICT ON CONSTRAINT page_views_pkey`. Hasilnya sama dengan kartu "Counter".

- Nama constraint primary key di PostgreSQL defaultnya `<tabel>_pkey`.

**Pakai kalau:** unique key-nya terdiri dari banyak kolom, atau nama constraint-nya sudah ditentukan di file migration.

**Hati-hati:** harus constraint sungguhan: PRIMARY KEY atau `UNIQUE` yang dibuat sebagai constraint (`ALTER TABLE ... ADD CONSTRAINT ... UNIQUE`). Tag `uniqueIndex` hanya membuat index, bukan constraint. `OnConstraint: "idx_companies_name"` ditolak dengan `constraint "idx_companies_name" for table "companies" does not exist`. Untuk index seperti itu, pakai `Columns`.

```go
view := PageView{
	Path:  path,
	Day:   day,
	Count: 1,
}
err := db.Clauses(clause.OnConflict{
	OnConstraint: "page_views_pkey",
	DoUpdates: clause.Assignments(
		map[string]any{
			"count": gorm.Expr(
				"page_views.count + 1",
			),
		},
	),
}).Create(&view).Error
// INSERT INTO page_views (path,day,count)
// VALUES ('/promo','2026-12-16 00:00:00',1)
// ON CONFLICT ON CONSTRAINT
//   page_views_pkey
// DO UPDATE SET count=page_views.count + 1
```

</div>

**Hasil:** isi `page_views` setelah kartu "Counter" dijalankan untuk `/promo`, lalu untuk path baru `/about`:

| path | day | count |
|---|---|---|
| /promo | 2026-12-16 00:00:00+00 | 42 |
| /about | 2026-12-16 00:00:00+00 | 1 |

**Rekomendasi:** `DoNothing` untuk "simpan kalau belum ada", `Assignments` + `gorm.Expr` untuk counter. Untuk sinkronisasi, sebut kolomnya sendiri (kartu "Upsert") daripada `UpdateAll`. Penjelasan lengkap di [Clause](#gorm--clause).

## Ambil hasil langsung (RETURNING)

**Kegunaan:** sisa stok atau saldo setelah dipotong untuk dikirim di response, job yang dihapus untuk dicatat di log, daftar user yang baru dinonaktifkan untuk dikirimi email. Semuanya tanpa SELECT tambahan.

**Input:** isi tabel sebelum query:

`products`

| id | name | stock |
|---|---|---|
| 1 | Kopi | 8 |
| 2 | Teh | 0 |

`jobs`

| id | status |
|---|---|
| 1 | pending |
| 2 | done |
| 3 | done |

`users`

| id | email | age | active |
|---|---|---|---|
| 1 | andi@mail.com | 25 | true |
| 2 | budi@mail.com | 30 | true |
| 3 | cici@mail.com | 17 | true |

Nilai yang dikirim: `id` = 1, `qty` = 3, `minAge` = 18.

<div class="versions">

#### UPDATE + nilai baru ★

`clause.Returning` menambahkan `RETURNING` ke UPDATE. Nilai yang dikembalikan database langsung diisi ke `p`.

- `Columns: {{Name: "stock"}}` hanya mengembalikan `stock`. `clause.Returning{}` tanpa kolom menjadi `RETURNING *` dan mengisi semua field.
- Syarat `stock >= ?` dan pengurangan terjadi dalam satu perintah, jadi stok tidak bisa minus walaupun ada request bersamaan.

**Pakai kalau:** potong stok, saldo, atau kuota, lalu kirim sisanya di response.

**Hati-hati:** kalau stok kurang, tidak ada baris yang berubah: `res.RowsAffected` = 0 dan `p.Stock` tetap 0 (nilai nol, bukan stok sebenarnya). Cek `RowsAffected` dulu. `Create` tidak butuh clause ini, karena GORM sudah menambahkan `RETURNING id` sendiri.

```go
var p Product
res := db.Model(&p).
	Clauses(clause.Returning{
		Columns: []clause.Column{
			{Name: "stock"},
		},
	}).
	Where("id = ? AND stock >= ?", id, qty).
	Update(
		"stock",
		gorm.Expr("stock - ?", qty),
	)
// UPDATE products
//   SET stock=stock - $1
//   WHERE id = $2 AND stock >= $3
//   RETURNING stock
// stok 8, qty 3: p.Stock = 5
// stok kurang: RowsAffected 0, p.Stock 0
```

#### DELETE + baris yang dihapus

`clause.Returning{}` pada DELETE mengembalikan semua kolom baris yang dihapus, lalu GORM mengisinya ke `jobs`.

- `Job` tidak punya `DeletedAt`, jadi ini `DELETE FROM` sungguhan.
- Model dengan soft delete (`User`) juga bisa: SQL-nya menjadi `UPDATE users SET deleted_at=$1 ... RETURNING ...`.

**Pakai kalau:** membersihkan data sambil mencatat apa yang dihapus (log, audit), atau memindahkan baris ke tabel lain.

**Hati-hati:** kalau tidak ada yang cocok, `jobs` kosong dan `err` tetap nil.

```go
var jobs []Job
err := db.Clauses(clause.Returning{}).
	Where("status = ?", "done").
	Delete(&jobs).Error
// DELETE FROM jobs WHERE status = $1
//   RETURNING *
// jobs berisi job 2 dan 3
```

#### Banyak baris, kolom tertentu

UPDATE yang mengenai banyak baris juga bisa memakai `RETURNING`. Setiap baris yang berubah menjadi satu elemen di `users`.

- `Model(&users)` menentukan tabel sekaligus tempat hasilnya.
- Hanya `id` dan `email` yang dikembalikan. Field lain (misalnya `Name`) kosong.

**Pakai kalau:** update massal lalu memproses baris yang kena, misalnya mengirim email ke user yang baru dinonaktifkan.

**Hati-hati:** `users` harus slice kosong. Kalau sudah berisi data dengan ID, GORM menambahkan `AND id = ...` (atau `id IN (...)`) ke WHERE, sehingga hanya baris itu yang diubah.

```go
var users []User
err := db.Model(&users).
	Clauses(clause.Returning{
		Columns: []clause.Column{
			{Name: "id"},
			{Name: "email"},
		},
	}).
	Where("age < ?", minAge).
	Update("active", false).Error
// UPDATE users
//   SET active=$1,updated_at=$2
//   WHERE age < $3
//   RETURNING id,email
// users = [{ID: 3, Email: cici@mail.com}]
```

</div>

**Rekomendasi:** `Returning` dengan kolom yang dibutuhkan saja, ditambah cek `RowsAffected`. Penjelasan lengkap di [Clause](#gorm--clause).

## Kunci baris (Locking)

**Kegunaan:** memotong stok atau saldo dengan beberapa langkah cek di Go, worker antrian yang tidak boleh mengambil job yang sama, request yang lebih baik langsung gagal daripada menunggu, menjaga data rujukan supaya tidak berubah selama transaksi.

**Input:** isi tabel sebelum query:

`products`

| id | name | stock |
|---|---|---|
| 1 | Kopi | 8 |

`companies`

| id | name |
|---|---|
| 1 | Acme |

`jobs`

| id | status |
|---|---|
| 1 | pending |
| 2 | pending |
| 3 | pending |
| 4 | pending |

Nilai yang dipakai: `id` = 1, `qty` = 2, `companyID` = 1, `n` = 2, `errStok` = `errors.New("stok tidak cukup")`. Di kartu tanpa `db.Transaction`, `tx` adalah transaksi dari `db.Transaction(func(tx *gorm.DB) error {...})`.

<div class="versions">

#### FOR UPDATE ★

`clause.Locking{Strength: "UPDATE"}` menambahkan `FOR UPDATE` ke SELECT. Baris yang terbaca dikunci sampai transaksi COMMIT atau ROLLBACK.

- Transaksi lain yang menjalankan `FOR UPDATE`, `FOR SHARE`, UPDATE, atau DELETE pada baris itu **menunggu**. Setelah transaksi ini selesai, mereka membaca nilai terbaru (stok 6, bukan 8).
- SELECT biasa tanpa lock tidak ikut menunggu.

**Pakai kalau:** ada beberapa langkah di Go antara membaca dan mengubah (cek stok, hitung diskon, catat riwayat), dan tidak boleh disela request lain.

**Hati-hati:** lock hanya berguna di dalam transaksi. Di luar transaksi, query tetap berhasil tapi lock-nya langsung lepas. Secara default PostgreSQL menunggu tanpa batas (`lock_timeout` = 0), jadi buat transaksinya singkat: jangan memanggil API luar di dalamnya. Kalau cukup satu UPDATE, kartu "Hitung di database" di bagian Update lebih ringan.

```go
err := db.Transaction(func(
	tx *gorm.DB,
) error {
	var p Product
	if err := tx.Clauses(clause.Locking{
		Strength: "UPDATE",
	}).First(&p, id).Error; err != nil {
		return err
	}
	if p.Stock < qty {
		return errStok
	}
	return tx.Model(&p).
		Update("stock", p.Stock-qty).Error
})
// SELECT * FROM products
//   WHERE products.id = $1
//   ORDER BY products.id LIMIT $2
//   FOR UPDATE
// UPDATE products SET stock=$1
//   WHERE id = $2
// stok 8, qty 2: stok menjadi 6
```

#### FOR SHARE

`Strength: "SHARE"` adalah kunci untuk **dibaca**. Transaksi lain boleh ikut membaca, juga dengan `FOR SHARE`, tapi tidak boleh mengubah baris itu sampai transaksi ini selesai.

- UPDATE, DELETE, dan `FOR UPDATE` pada perusahaan 1 menunggu.
- INSERT user dengan `company_id` = 1 tidak menunggu.

**Pakai kalau:** membuat data yang merujuk ke baris lain, dan isi baris itu (misalnya status atau kuota perusahaan) tidak boleh berubah sampai transaksi selesai.

**Hati-hati:** jangan dipakai untuk "baca lalu ubah". Kalau dua transaksi sama-sama `FOR SHARE` lalu sama-sama UPDATE baris itu, salah satunya gagal dengan `deadlock detected (SQLSTATE 40P01)`. Untuk itu pakai `FOR UPDATE`.

```go
var company Company
err := tx.Clauses(clause.Locking{
	Strength: "SHARE",
}).First(&company, companyID).Error
// SELECT * FROM companies
//   WHERE companies.id = $1
//   ORDER BY companies.id LIMIT $2
//   FOR SHARE
```

#### NOWAIT

`Options: "NOWAIT"`: kalau baris sedang dikunci transaksi lain, query **langsung error**, tidak menunggu.

- Error-nya `could not obtain lock on row in relation "products" (SQLSTATE 55P03)`. Kode 55P03 bisa dicek untuk membalas "sedang diproses, coba lagi" (misalnya HTTP 409).

**Pakai kalau:** request yang tidak boleh menggantung, misalnya tombol bayar yang diklik dua kali, atau job yang lebih baik dicoba lagi nanti.

**Hati-hati:** di PostgreSQL error ini membatalkan transaksi. Query berikutnya di `tx` ditolak, jadi langsung `return err`.

```go
var p Product
err := tx.Clauses(clause.Locking{
	Strength: "UPDATE",
	Options:  "NOWAIT",
}).First(&p, id).Error
// SELECT * FROM products
//   WHERE products.id = $1
//   ORDER BY products.id LIMIT $2
//   FOR UPDATE NOWAIT
```

#### SKIP LOCKED: antrian job ★

`Options: "SKIP LOCKED"` melewati baris yang sedang dikunci transaksi lain, lalu mengambil baris berikutnya. Tidak menunggu dan tidak error.

- Worker A mengunci job 1 dan 2. Worker B yang berjalan bersamaan mendapat job 3 dan 4. Worker C mendapat slice kosong.
- `Update("status", "running")` menandai job yang didapat. Setelah COMMIT, worker lain tidak mengambilnya lagi karena statusnya bukan `pending`.

**Pakai kalau:** beberapa worker mengambil job dari tabel yang sama (kirim email, proses pembayaran), dan satu job tidak boleh dikerjakan dua kali.

**Hati-hati:** cek `len(jobs) == 0`. `Model(&jobs).Update` dengan slice kosong tidak punya WHERE, dan GORM menolaknya dengan `WHERE conditions required`. Tanpa `SKIP LOCKED`, worker B menunggu worker A selesai. Kalau dipakai dengan `First`, semua baris yang terkunci menghasilkan `record not found`.

```go
var jobs []Job
err := db.Transaction(func(
	tx *gorm.DB,
) error {
	if err := tx.
		Where("status = ?", "pending").
		Order("id").
		Limit(n).
		Clauses(clause.Locking{
			Strength: "UPDATE",
			Options:  "SKIP LOCKED",
		}).
		Find(&jobs).Error; err != nil {
		return err
	}
	if len(jobs) == 0 {
		return nil
	}
	return tx.Model(&jobs).
		Update("status", "running").Error
})
// SELECT * FROM jobs WHERE status = $1
//   ORDER BY id LIMIT $2
//   FOR UPDATE SKIP LOCKED
// UPDATE jobs SET status=$1
//   WHERE id IN ($2,$3)
```

</div>

**Hasil:** isi `jobs` setelah worker A dan B menjalankan kartu "SKIP LOCKED" bersamaan:

| id | status |
|---|---|
| 1 | running |
| 2 | running |
| 3 | running |
| 4 | running |

**Rekomendasi:** `FOR UPDATE` di dalam `db.Transaction` untuk baca-cek-ubah, `SKIP LOCKED` untuk antrian. Penjelasan lengkap di [Clause](#gorm--clause) dan [Transaction](#gorm--transaction).

## Urutan dengan clause

**Kegunaan:** fitur sort di API (`?sort=age&desc=true`), kolom yang namanya kata kunci SQL (`order`), hasil yang harus mengikuti urutan id dari service rekomendasi atau mesin pencari.

**Input:** isi tabel sebelum query:

`menus`

| id | name | order |
|---|---|---|
| 1 | Produk | 2 |
| 2 | Beranda | 1 |
| 3 | Kontak | 3 |

`users`

| id | name | age |
|---|---|---|
| 1 | Andi | 25 |
| 2 | Budi | 30 |
| 3 | Cici | 17 |

Nilai yang dikirim: `sortBy` = `"age"`, `desc` = true, `allowed` = `map[string]bool{"name": true, "age": true}`, `ids` = `[]uint{3, 1, 2}`. **Hasil:** `var menus []Menu`, `var users []User`.

<div class="versions">

#### Kolom bernama kata kunci

`clause.Column{Name: "order"}` membuat GORM menulis nama kolom dalam tanda kutip ganda (`"order"`), sehingga PostgreSQL membacanya sebagai nama kolom, bukan kata kunci.

- `OrderByColumn` = satu kolom untuk ORDER BY. Tambahkan `Desc: true` untuk urutan menurun.
- Di WHERE caranya sama: `clause.Gt{Column: "order", Value: 1}` menjadi `"order" > $1`.

**Pakai kalau:** kolom bernama `order`, `group`, `user`, atau `key`.

**Hati-hati:** `Order("order")` ditempel apa adanya dan ditolak dengan `syntax error at or near "order"`.

```go
err := db.Order(clause.OrderByColumn{
	Column: clause.Column{Name: "order"},
}).Find(&menus).Error
// SELECT * FROM menus ORDER BY "order"
// hasil: Beranda, Produk, Kontak
```

#### Kolom sort dari input user ★

Nama kolom dari query string dicocokkan dulu dengan `allowed`. Yang tidak dikenal diganti `id`. Setelah itu `clause.Column` mengutip namanya.

- `Desc: desc` mengatur arah urutan dari input.
- `?` hanya untuk nilai, bukan nama kolom, jadi `Order` tidak bisa memakai `?`.

**Pakai kalau:** endpoint list dengan `?sort=` dan `?desc=`.

**Hati-hati:** kutip saja tidak cukup. Input `x; DROP TABLE users` memang hanya menjadi satu nama kolom yang tidak ada (error, bukan SQL yang dijalankan), tapi tanpa `allowed` user bisa mengurutkan berdasarkan kolom rahasia. Nama dalam kutip juga membedakan huruf besar: `"Age"` gagal dengan `column "Age" does not exist`.

```go
if !allowed[sortBy] {
	sortBy = "id"
}
err := db.Order(clause.OrderByColumn{
	Column: clause.Column{Name: sortBy},
	Desc:   desc,
}).Find(&users).Error
// SELECT * FROM users ORDER BY "age" DESC
// sortBy tidak dikenal:
//   ORDER BY "id" DESC
```

#### Urut sesuai daftar id

`array_position(ARRAY[...], id)` mengembalikan posisi `id` di dalam daftar (id 3 = 1, id 1 = 2, id 2 = 3), lalu ORDER BY mengurutkan berdasarkan posisi itu.

- `clause.Expr`: potongan SQL dengan `?` (`SQL`) dan nilainya (`Vars`).
- `WithoutParentheses: true` menulis slice sebagai `$4,$5,$6`. Tanpa ini, GORM menulis `ARRAY[($4,$5,$6)]` dan PostgreSQL menolak dengan `cannot cast type record to bigint`.
- `::bigint[]` wajib. Tanpa itu, nilainya dianggap teks: `function array_position(text[], bigint) does not exist`.

**Pakai kalau:** id sudah diurutkan service lain (rekomendasi, hasil pencarian) dan datanya diambil dari database.

**Hati-hati:** `FIELD(id, ...)` milik MySQL tidak ada di PostgreSQL. Jangan tambahkan `.Order(...)` setelahnya, karena ORDER BY ini akan diganti tanpa error.

```go
err := db.Where("id IN ?", ids).
	Clauses(clause.OrderBy{
		Expression: clause.Expr{
			SQL: "array_position(" +
				"ARRAY[?]::bigint[], id)",
			Vars:               []any{ids},
			WithoutParentheses: true,
		},
	}).
	Find(&users).Error
// SELECT * FROM users
//   WHERE id IN ($1,$2,$3)
//   ORDER BY array_position(
//   ARRAY[$4,$5,$6]::bigint[], id)
// hasil: Cici, Andi, Budi
```

</div>

**Rekomendasi:** untuk kolom yang ditulis sendiri di kode, `Order("age DESC")` sudah cukup. Pakai `clause` untuk kolom dari input user (selalu dengan daftar `allowed`), kolom bernama kata kunci, dan urutan yang butuh nilai dari variabel.

## Kondisi dengan clause

**Kegunaan:** filter dinamis di API, di mana kolom yang difilter bergantung pada query string (`?company_id=null&active=true`), cek NULL yang benar, dan gabungan OR/NOT yang disusun dari kode.

**Input:** isi tabel sebelum query:

`users`

| id | name | age | active | company_id |
|---|---|---|---|---|
| 1 | Andi | 25 | true | 1 |
| 2 | Budi | 30 | true | 1 |
| 3 | Cici | 17 | false | 2 |
| 4 | Dani | 22 | true | NULL |

Nilai yang dikirim: `filters` = `map[string]any{"company_id": nil, "active": true}`, `allowed` = `[]string{"company_id", "active", "age"}`, `minAge` = 18, `skipIDs` = `[]any{1, 2}`. **Hasil:** `var users []User`.

<div class="versions">

#### Filter dinamis ★

Setiap filter yang ada di `allowed` diubah menjadi `clause.Eq`, lalu semuanya digabung dengan `clause.And`.

- `clause.Eq` mengutip nama kolom, jadi nama kolom dari variabel aman ditulis.
- `Value: nil` otomatis menjadi `IS NULL` (`= NULL` tidak pernah benar). `clause.Neq` dengan nil menjadi `IS NOT NULL`, dan `Value` berupa slice menjadi `IN (...)`.
- Loop berjalan di `allowed`, bukan di `filters`, jadi key lain dari user (misalnya `password`) diabaikan.

**Pakai kalau:** endpoint list yang kolom filternya ditentukan dari input.

**Hati-hati:** kalau tidak ada filter, `conds` kosong dan query berjalan **tanpa WHERE** (semua user). Kalau itu tidak boleh, cek `len(conds)` dulu.

```go
var conds []clause.Expression
for _, col := range allowed {
	if v, ok := filters[col]; ok {
		conds = append(conds, clause.Eq{
			Column: col,
			Value:  v,
		})
	}
}
err := db.Where(clause.And(conds...)).
	Find(&users).Error
// SELECT * FROM users
//   WHERE (company_id IS NULL
//   AND active = $1)
// hasil: Dani
```

#### OR, NOT, IN

- `clause.Or(a, b)` menjadi `(a OR b)`, selalu dalam kurung.
- `clause.Not(...)` membalik kondisi. `Not` + `clause.IN` menjadi `NOT IN`.
- Beberapa `Where` tetap digabung dengan AND.

**Pakai kalau:** kondisi OR atau NOT yang disusun dari kode, misalnya daftar kondisi yang jumlahnya berubah. Untuk kondisi tetap, `Where("active = ? OR age < ?", ...)` lebih mudah dibaca.

**Hati-hati:** `clause.IN` menerima `Values []any`. Slice `[]uint` yang dibungkus (`[]any{ids}`) menjadi `id = ($1,$2)` dan ditolak dengan `operator does not exist: bigint = record`. Untuk `[]uint`, pakai `clause.Eq{Column: "id", Value: ids}`, yang menjadi `id IN (...)`.

```go
err := db.Where(clause.Or(
	clause.Eq{
		Column: "active",
		Value:  false,
	},
	clause.Lt{
		Column: "age",
		Value:  minAge,
	},
)).
	Where(clause.Not(clause.IN{
		Column: "id",
		Values: skipIDs,
	})).
	Find(&users).Error
// SELECT * FROM users
//   WHERE (active = $1 OR age < $2)
//   AND id NOT IN ($3,$4)
// hasil: Cici
```

</div>

**Rekomendasi:** pakai string dengan `?` untuk kondisi yang ditulis sendiri. Pakai kondisi `clause` kalau nama kolom datang dari variabel, selalu bersama daftar `allowed`. Penjelasan lengkap di [Clause](#gorm--clause).
