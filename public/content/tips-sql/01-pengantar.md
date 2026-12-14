Koleksi ini berisi trik query yang muncul dari latihan soal. Banyak di antaranya adalah **jebakan**: query-nya jalan tanpa error dan hasilnya terlihat benar, padahal salah.

Setiap trik punya tiga solusi:

- **MySQL** (versi 8).
- **PostgreSQL** (versi 16 ke atas).
- **GORM** yang terhubung ke **PostgreSQL**.

## Cara membaca setiap trik

Setiap trik disusun dengan urutan yang sama:

1. **Masalahnya**: soal yang ingin dijawab.
2. **Data**: isi tabel contoh, dibuat kecil supaya mudah dibayangkan.
3. **MySQL**: query untuk MySQL.
4. **PostgreSQL**: query untuk PostgreSQL. Kalau query-nya sama persis dengan MySQL, cukup ditulis "Sama dengan MySQL".
5. **GORM (PostgreSQL)**: kode Go dengan GORM.
6. **Hasil**: hasil query dari data di atas. Hasilnya sama untuk ketiga solusi, kecuali disebutkan lain.
7. Penjelasan, lalu **bedanya MySQL dan PostgreSQL** kalau ada.

Contoh memakai tabel `merchants`, `customers`, `payments`, `users`, `orders`, `order_details`, `products`, dan `categories`, ditambah beberapa tabel kecil (`menus`, `product_views`, `guestbooks`, `email_queue`) di trik tertentu.

## Daftar trik

- **Join & Agregasi**: trik 1–7. `LEFT JOIN` + `COUNT`, filter di `ON`, hitungan bersyarat, pembagian integer, persentase, `GROUP BY` id, dan `COALESCE`.
- **Ranking & Top-N**: trik 8–12. Nilai tertinggi ke-N, data yang seri, top-N per kelompok, satu baris per kelompok, dan running total.
- **Filter & Pencarian**: trik 13–17. `NOT EXISTS`, `LIKE`, huruf besar-kecil, tanda kutip, dan posisi `NULL` saat mengurutkan.
- **Laporan per Tanggal**: trik 18–20. Total per bulan, tanggal yang tidak bolong, dan filter tanggal yang memakai index.
- **Index & Performa**: trik 21–24. Composite index, index foreign key, keyset pagination, dan cek "ada atau tidak".
- **Mengubah Data dengan Aman**: trik 25–29. Atomic update, `RETURNING`, upsert, hapus duplikat, dan cek hasil sebelum commit.
- **Kebiasaan Kecil**: daftar kebiasaan yang menghindari masalah besar.

## Model GORM (PostgreSQL)

Semua contoh GORM memakai struct di bawah ini, dan `db` adalah `*gorm.DB` yang sudah terhubung ke PostgreSQL (cara koneksinya ada di bab GORM "Koneksi"). Nama tabel ditebak GORM dari nama struct, misalnya `Payment` → `payments`. Contoh yang memakai `clause` butuh import `gorm.io/gorm/clause`. Semua keyword `clause` yang dipakai di sini (`OnConflict`, `Returning`, `Locking`, dan lainnya) dijelaskan di [bab GORM Clause](#gorm--clause).

```go
type Merchant struct {
	ID      int64
	Name    string
	Balance int64
}

type Customer struct {
	ID   int64
	Name string
}

type Payment struct {
	ID         int64
	MerchantID int64
	CustomerID *int64 // pointer karena boleh NULL (tamu tanpa akun)
	Amount     int64
	Status     string // success, failed, pending
	CreatedAt  time.Time
}

type User struct {
	ID    int64
	Name  string
	Email string
}

type Order struct {
	ID          int64
	UserID      int64
	Status      string `gorm:"default:PENDING"` // kosong = PENDING
	TotalAmount int64
	OrderedAt   time.Time
}

type OrderDetail struct {
	OrderID   int64
	ProductID int64
	Quantity  int
}

type Category struct {
	ID   int64
	Name string // unique
}

type Product struct {
	ID         int64
	Name       string
	CategoryID int64
	Price      *float64 // NUMERIC(12,2); pointer karena boleh NULL
	Stock      int
}

type Menu struct {
	ID   int64
	Name string
}

type ProductView struct {
	ProductID int64     `gorm:"primaryKey"`
	ViewDate  time.Time `gorm:"primaryKey;type:date"` // kolom DATE
	Views     int
}

type Guestbook struct {
	ID    int64
	Email string
}

type EmailQueue struct {
	ID      int64
	ToEmail string
}

// nama tabelnya email_queue, bukan email_queues
func (EmailQueue) TableName() string { return "email_queue" }

// nilai status yang dipakai di contoh, supaya tidak salah ketik di banyak tempat
const (
	PaymentSuccess = "success"
	OrderPaid      = "PAID"
)
```

Query yang memakai `JOIN`, `GROUP BY`, atau window function ditulis dengan `Table(...)`, `Select(...)`, `Joins(...)`, lalu hasilnya diambil dengan `Scan` ke struct kecil yang field-nya cocok dengan nama kolom hasil (`total_payment` → `TotalPayment`). Query yang terlalu panjang untuk query builder ditulis dengan `db.Raw`.

## Struct hasil query

Contoh GORM di setiap trik hanya berisi query-nya. Struct kecil penampung hasil query dikumpulkan di sini, ditandai nomor triknya:

```go
// Join & Agregasi
type MerchantCount struct { // trik 1
	Name         string
	TotalPayment int64
}

type UserPaid struct { // trik 2
	Name       string
	PaidOrders int64
}

type ProductSold struct { // trik 2
	Name string
	Sold int64
}

type MerchantSummary struct { // trik 3
	ID             int64
	Name           string
	Total          int64
	SuccessCount   int64
	FailedCount    int64
	SuccessAmount  int64
	SuccessRatePct *float64 // pointer: NULL kalau merchant belum punya payment
}

type StatusShare struct { // trik 5
	Status     string
	Total      int64
	Percentage float64
}

type MerchantPaymentCount struct { // trik 6
	ID           int64
	Name         string
	TotalPayment int64
}

type CategoryStock struct { // trik 7
	Name       string
	TotalStock int64
}

// Ranking & Top-N
type RankedPayment struct { // trik 8
	Payment     // semua kolom payments
	Rnk     int // kolom tambahan dari DENSE_RANK
}

type MerchantTotal struct { // trik 9
	ID    int64
	Name  string
	Total int64
}

type RankedRow struct { // trik 10
	Payment     // semua kolom payments
	Rn      int // nomor urut dari ROW_NUMBER
}

type OrderRunning struct { // trik 12
	ID           int64
	UserID       int64
	OrderedAt    time.Time
	TotalAmount  int64
	RunningTotal int64
	DiffPrev     *int64   // pointer: order pertama tiap user tidak punya order sebelumnya (NULL)
	GrowthPct    *float64 // pointer: NULL juga di order pertama
}

// Laporan per Tanggal
type MonthTotal struct { // trik 18
	Month time.Time
	Total int64
}

type DayRevenue struct { // trik 19
	Day     time.Time
	Revenue int64
}
```

## Input di contoh GORM

Contoh yang menerima input (id, jumlah, kata kunci, halaman) memakai variabel biasa, misalnya `merchantID` atau `n`. Variabel input ditulis di komentar paling atas, misalnya `// input: n = peringkat yang dicari`. Nilainya masuk lewat `?`. Untuk PostgreSQL, GORM mengubah setiap `?` menjadi `$1`, `$2`, dan seterusnya, lalu mengirim nilainya terpisah dari query, jadi aman dari SQL injection. Jangan menyambung nilai langsung ke string query.

## Kapan GORM otomatis, kapan menulis potongan SQL

GORM bisa menyusun query sendiri kalau bentuknya bisa ditebak dari struct:

- `db.Find(&merchants)` → `SELECT * FROM "merchants"`
- `db.First(&m, id)` → `SELECT * FROM "merchants" WHERE "merchants"."id" = $1 ORDER BY "merchants"."id" LIMIT 1`
- `db.Where(&Order{UserID: userID, Status: OrderPaid}).Find(&orders)` → `SELECT * FROM "orders" WHERE "orders"."user_id" = $1 AND "orders"."status" = $2`. Field yang bernilai nol (`0`, `""`) tidak ikut jadi syarat.
- `db.Create(&o)` → `INSERT INTO "orders" (...) VALUES (...) RETURNING "id"`. Di PostgreSQL, id baru langsung terisi ke `o.ID`.
- `db.Save(&p)` dan `db.Delete(&p)` untuk update dan delete satu baris.
- `db.Preload("Payments").Find(&merchants)` → dua query: ambil merchant, lalu ambil semua payment milik merchant itu.

Trik di koleksi ini memakai `COUNT` setelah `LEFT JOIN`, `FILTER`, window function, `EXISTS`, dan `ON CONFLICT`. GORM tidak punya method untuk semua itu, jadi bagian tersebut ditulis sebagai string di `Select`, `Joins`, `Where`, atau `Raw`. GORM tetap mengerjakan sisanya: menyusun urutan SQL, mengisi `?` dengan aman, dan memasukkan hasilnya ke struct.

Versi yang otomatis kadang terlihat lebih mudah, tapi lebih lambat. Contohnya untuk trik 1 (jumlah payment per merchant):

```go
type Merchant struct {
	ID       int64
	Name     string
	Balance  int64
	Payments []Payment // relasi has many: payments.merchant_id → merchants.id
}

var merchants []Merchant
err := db.Preload("Payments").Find(&merchants).Error
for _, m := range merchants {
	fmt.Println(m.Name, len(m.Payments)) // jumlah payment dihitung di Go
}
```

Hasilnya benar, tapi semua baris payment ditarik ke aplikasi hanya untuk dihitung. Kalau satu merchant punya 100.000 payment, 100.000 baris itu ikut dibaca. Dengan `COUNT(p.id)`, database hanya mengirim satu angka per merchant.

Kalau ingin menulis kolom sebagai field Go (bukan string), ada library `gorm.io/gen` yang membuat kode query dari struct. Library itu perlu langkah generate kode dulu, dan tidak dibahas di sini.

## `Model` vs `Table`

Contoh GORM di koleksi ini memakai `db.Model(&Payment{})` untuk memilih tabel. `db.Table("payments")` menghasilkan SQL yang sama, karena model di koleksi ini tidak punya soft delete (`DeletedAt`) dan hook. Di tabel yang punya soft delete, keduanya berbeda: `Model` otomatis menambahkan `deleted_at IS NULL`, mengisi `updated_at` saat update, dan menjalankan hook, sedangkan `Table` tidak. Penjelasan lengkap dan contohnya ada di [GORM: Model & Tag](#gorm--model-tag).
