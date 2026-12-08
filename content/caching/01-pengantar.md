**Cache** adalah tempat menyimpan **salinan** data di lokasi yang lebih cepat. Tujuannya supaya saat data yang sama diminta lagi, kita tidak perlu mengambilnya dari sumber yang lambat.

Contoh sehari-hari: kamu mencatat nomor telepon teman di kertas kecil di meja. Lain kali tidak perlu buka buku telepon tebal lagi, cukup lihat kertasnya. Masalahnya, kalau teman ganti nomor, catatan di kertas bisa **ketinggalan**.

Jadi cache itu tukar-tambah: kita dapat **kecepatan**, tapi datanya bisa sedikit **tidak segar** (ketinggalan dari aslinya).

Yang perlu selalu diingat: database (atau API eksternal) tetap jadi **sumber kebenaran** (*source of truth*), yaitu tempat data yang asli dan pasti benar. Cache hanya jalan pintas. Kalau seluruh isi cache hilang, aplikasi harus tetap memberi jawaban yang benar, hanya lebih lambat.

## Kenapa lebih cepat

Bagian ini menunjukkan seberapa besar beda kecepatannya. Berikut perkiraan waktu untuk satu kali baca data:

| Asal data | Waktu biasanya |
| --- | --- |
| Memori di dalam proses (Go `map`) | ~100 ns |
| Redis di jaringan yang sama | ~0,2–1 ms |
| Query database sederhana dengan index | ~1–10 ms |
| Query berat (join, `GROUP BY`, banyak baris) | 50 ms – beberapa detik |
| API HTTP eksternal | 100 ms – beberapa detik |

(1 ms = 1.000.000 ns. Jadi membaca dari memori bisa ribuan kali lebih cepat daripada query database.)

Cache juga **melindungi database** dari beban berlebih. Misalnya 1.000 request meminta data yang sama. Database cukup menjawab sekali, lalu 999 request sisanya dijawab oleh Redis.

## Kapan cache membantu

Cache tidak selalu berguna. Cache paling terasa manfaatnya dalam situasi seperti ini:

- **Data jauh lebih sering dibaca daripada diubah.** Contoh: halaman produk dibaca 10.000 kali, tapi diedit hanya sekali sehari.
- **Hasilnya mahal (lama) dibuat.** Contoh: query berat, perhitungan total/rata-rata (agregasi), panggilan ke API yang lambat.
- **Banyak user meminta hal yang sama.** Contoh: daftar kategori, homepage, konfigurasi.
- **Data yang sedikit telat masih bisa diterima.** Contoh: tidak ada yang rugi kalau deskripsi produk telat berubah 1 menit.

## Kapan JANGAN pakai cache

Ada juga situasi di mana cache justru merugikan:

- **Nilainya harus tepat saat itu juga.** Contoh: saldo, stok saat checkout, status pembayaran. Data seperti ini selalu dibaca dari database.
- **Datanya berubah hampir setiap kali dibaca.** Cache-nya akan selalu ketinggalan.
- **Setiap request berbeda-beda.** Contoh: pencarian dengan banyak filter bebas. Hampir tidak ada hasil yang dipakai ulang, jadi *hit ratio* rendah (dijelaskan di bawah).
- **Query-nya sudah cepat dan database tidak sibuk.** Cache hanya menambah kode, bug, dan data basi tanpa manfaat. Ukur dulu sebelum memutuskan.
- **Nilainya sangat besar.** Contoh: file, gambar, laporan beberapa MB. Untuk ini pakai object storage atau CDN.

## Lima pertanyaan sebelum meng-cache sesuatu

Sebelum memasukkan data ke cache, jawab dulu lima pertanyaan ini. Setiap jawaban menentukan satu keputusan desain.

| Pertanyaan | Yang ditentukan oleh jawabannya |
| --- | --- |
| Seberapa lama data ini boleh ketinggalan? 5 detik? 1 jam? | TTL |
| Siapa yang mengubahnya, dan bagaimana saya tahu? | strategi invalidasi |
| Apa yang terjadi kalau Redis mati? | penanganan error (biasanya: kembali ke database) |
| Berapa banyak key yang berbeda, dan seberapa besar tiap key? | memori Redis |
| Seberapa sering key yang sama dibaca lagi? | apakah cache ini layak dibuat (hit ratio) |

Arti istilah di tabel:

- **Key**: nama yang dipakai untuk menyimpan dan mengambil data di cache, misalnya `product:42`.
- **TTL** (*time to live*): umur data di cache. Setelah TTL habis, data otomatis dihapus.
- **Invalidasi**: membuang salinan di cache karena data aslinya sudah berubah.

## Kandidat yang cocok dan tidak

Tabel ini memberi gambaran data apa yang biasanya di-cache dan bagaimana caranya:

| Data | Cocok di-cache? | Pendekatan biasanya |
| --- | --- | --- |
| Kategori, pengaturan, feature flag | ya, jarang berubah, dibaca di mana-mana | TTL 1 jam – 1 hari + hapus saat berubah |
| Detail produk | ya, sering dibaca, jarang diedit | TTL 10–30 menit + hapus saat update |
| Profil user, role, permission | ya, dibaca di setiap request | TTL 5–15 menit + hapus saat berubah |
| Kurs, cuaca, API eksternal lain | ya, lambat dan dibatasi rate limit | TTL selama yang diizinkan penyedia |
| Angka dashboard, laporan | ya, query-nya mahal | TTL 1–5 menit, tanpa invalidasi |
| Saldo, stok saat checkout | **tidak** | selalu dari database |
| Data sekali pakai (OTP, token reset password) | disimpan di Redis, tapi ini penyimpanan, bukan cache | TTL = masa berlaku |

Catatan baris terakhir: OTP disimpan di Redis, tapi itu bukan cache. Kalau hilang, tidak ada "sumber asli" untuk mengambilnya lagi. Jadi itu penyimpanan biasa yang kebetulan pakai Redis.

## Hit ratio

*Hit ratio* adalah angka untuk mengukur seberapa berguna sebuah cache. Rumusnya:

```text
hit ratio = hit / (hit + miss)
```

- **Hit**: data yang diminta ada di cache.
- **Miss**: data tidak ada di cache, jadi harus diambil dari database.

Contoh: hit ratio 95% berarti 1 dari 20 request masih sampai ke database.

Kalau rasionya tetap rendah (misalnya di bawah 50%), cache lebih banyak membebani daripada membantu. Periksa desain key dan TTL, atau jangan cache data itu.

## Apa yang disimpan

Ada beberapa pilihan bentuk data yang dimasukkan ke cache. Masing-masing punya untung-rugi:

| Yang disimpan | Kelebihan | Kekurangan |
| --- | --- | --- |
| Response JSON final | paling cepat: langsung dikirim ke client | terikat ke satu format API, tidak bisa dipakai ulang |
| Objek domain (struct sebagai JSON) | bisa dipakai banyak endpoint | encode/decode di setiap baca |
| Hanya ID hasil query (daftar ID) | kecil, tiap item di-cache terpisah | perlu lookup kedua per item |

(*Encode/decode* artinya mengubah struct Go menjadi teks JSON dan sebaliknya.)

**Gampangnya:** untuk mulai, simpan struct sebagai JSON. Cara inilah yang dipakai di bab-bab berikutnya.
