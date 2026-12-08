| Gejala / error | Penyebab | Solusi |
| --- | --- | --- |
| `[no test files]` | Test ditulis di file yang tidak berakhiran `_test.go` | Ganti nama file, misalnya `nama_test.go` |
| `dial tcp: lookup 127.0.0: no such host` | IP di DSN kurang satu angka | `127.0.0.1` |
| `reflect: ... unaddressable value` (panic) | Struct dikirim tanpa pointer: `db.Create(user)` | `db.Create(&user)` |
| `Duplicate entry '1' for key 'users.PRIMARY'` | Test dengan ID tetap dijalankan dua kali | Hapus datanya dulu, atau pakai ID lain |
| Data tetap tersimpan padahal transaksi error | Query di dalam transaksi memakai `db`, bukan `tx` | Ganti semua jadi `tx.Create`, `tx.Save`, dll. |
| `Unknown column '9d' in 'field list'` | Salah ketik nama kolom di SQL | Cek ejaan kolom |
| Test PASS tapi database tidak berubah | Hasil diambil dari cache `go test` | Tambahkan `-count=1` |
| `Column 'user_id' cannot be null` saat `Replace` | Has one `Replace` mengisi foreign key lama dengan `NULL` | `Association(...).Unscoped().Replace(...)` atau izinkan `NULL` |
| Relasi berisi `""`, `0`, `0001-01-01` | Relasi tidak di-preload | Tambahkan `Preload("NamaRelasi")` |
| `id > "5"` tidak menghitung `"10"` | Kolom `varchar` dibandingkan sebagai teks | Kirim angka (`5`) supaya MySQL membandingkan sebagai angka |
| `Error Code: 1175` di MySQL Workbench saat `DELETE FROM tabel` | Safe Updates aktif | `SET SQL_SAFE_UPDATES = 0;` … `SET SQL_SAFE_UPDATES = 1;` atau `TRUNCATE TABLE` |
| `assert.Equal` gagal: `expected: 3, actual: 4` | Angka yang diharapkan ditulis untuk data yang berbeda | Sesuaikan angka dengan data di database sendiri |
| Gagal hapus user karena foreign key | Masih ada `wallets` / `addresses` yang menunjuk user itu | Hapus tabel anak dulu, baru `users` |

**Urutan menghapus data yang saling terhubung** (tabel anak dulu):

```sql
DELETE FROM user_like_product WHERE user_id = '50';
DELETE FROM addresses WHERE user_id = '50';
DELETE FROM wallets WHERE user_id = '50';
DELETE FROM users WHERE id = '50';
```
