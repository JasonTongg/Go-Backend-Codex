**Rate limiting** artinya membatasi **berapa banyak request** yang boleh dikirim satu client dalam waktu tertentu. Contohnya: maksimal 100 request per menit untuk setiap user.

Kalau user mengirim lebih dari batas itu, request berikutnya ditolak dengan status `429 Too Many Requests`. Client juga diberi tahu kapan boleh mencoba lagi.

Mirip batas tarik tunai ATM per hari: kalau jatahnya habis, kamu ditolak dan harus menunggu sampai jatahnya kembali.

## Untuk apa

Rate limiting menjaga supaya satu client tidak bisa memakai server seenaknya. Ini contoh kegunaannya:

| Tujuan | Contoh |
| --- | --- |
| Melindungi server dari lonjakan traffic | bot atau script yang mengirim ribuan request per detik |
| Mencegah tebak-tebakan | brute force password, OTP, kode voucher |
| Membagi kapasitas secara adil | satu user yang berat tidak memperlambat user lain |
| Membuat paket API | gratis 1.000 request/hari, berbayar 100.000 request/hari |
| Mengendalikan biaya | API pihak ketiga yang dibayar per request (SMS, email, AI) |

**Brute force** artinya mencoba semua kemungkinan satu per satu, misalnya menebak password berkali-kali sampai benar. Kalau percobaannya dibatasi, cara ini jadi terlalu lambat untuk berhasil.

Rate limiting **bukan** pengganti autentikasi (mengecek siapa user-nya), validasi input, atau proteksi DDoS di level jaringan. Ia hanya lapisan tambahan di dalam aplikasi.

## Kenapa pakai Redis

Masalahnya begini. Aplikasi produksi biasanya berjalan di beberapa server sekaligus. Setiap salinan aplikasi yang berjalan disebut **instance**.

Kalau **counter** (angka hitungan request) disimpan di memori masing-masing instance, setiap instance menghitung sendiri-sendiri. Akibatnya batasnya bocor:

| Counter disimpan di | 3 instance, batas 100/menit | Yang terjadi |
| --- | --- | --- |
| `map` di memori aplikasi | setiap instance mengizinkan 100 | user bisa mengirim **300**/menit |
| Redis | semua instance menghitung di key yang sama | tepat **100**/menit |

Redis cocok untuk ini karena:

- **Satu tempat hitung** untuk semua instance.
- **Perintahnya atomic.** Atomic artinya satu perintah dikerjakan utuh dalam satu langkah, tanpa bisa diselipi perintah lain di tengahnya. `INCR` menambah angka dan langsung mengembalikan angka barunya. Jadi dua request yang datang bersamaan tidak pernah mendapat angka yang sama.
- **TTL** (time to live, yaitu umur key). Key otomatis terhapus saat umurnya habis, jadi counter lama bersih sendiri.
- **Cepat.** Satu perintah biasanya selesai di bawah 1 ms, jadi request tidak terasa lebih lambat.
- **Lua script**, yaitu potongan kode kecil yang dijalankan di dalam Redis. Ini membuat logika yang lebih rumit tetap atomic.

## Lima keputusan sebelum menulis kode

Sebelum mulai menulis kode, jawab dulu lima pertanyaan ini:

| Keputusan | Pertanyaan | Contoh jawaban |
| --- | --- | --- |
| 1. Identitas | siapa yang dihitung? | user id (sudah login), API key, IP (belum login) |
| 2. Batas | berapa request per berapa lama? | login 5/menit, API baca 100/menit |
| 3. Algoritma | boleh ada burst? harus seberapa tepat? | fixed window, sliding window, token bucket |
| 4. Respons | apa yang dikirim saat ditolak? | `429` + header `Retry-After` |
| 5. Redis error | loloskan semua, atau tolak semua? | fail open atau fail closed |

Beberapa istilah di tabel:

- **Burst**: banyak request datang sekaligus dalam waktu singkat, misalnya 10 request dalam 1 detik.
- **`Retry-After`**: header yang memberi tahu client berapa detik lagi boleh mencoba.
- **Fail open**: kalau Redis error, semua request diloloskan. **Fail closed**: kalau Redis error, semua request ditolak.

## Memilih identitas

**Identitas** adalah "siapa" yang dihitung. Setiap identitas punya counter sendiri. Pilihannya:

| Identitas | Kelebihan | Kekurangan | Cocok untuk |
| --- | --- | --- | --- |
| User id | adil per orang | hanya ada setelah login | API setelah login |
| API key | per aplikasi client, mudah dibedakan per paket | key bisa dibagi ke banyak orang | API publik untuk developer |
| IP address | bisa dipakai sebelum login | satu kantor atau NAT berbagi satu IP; penyerang bisa berganti IP | login, register, lupa password |
| Kombinasi | paling ketat | lebih banyak key | login: per IP **dan** per username |

**NAT** artinya banyak perangkat keluar ke internet lewat satu IP yang sama, misalnya semua laptop di Wi-Fi kantor. Kalau dibatasi per IP, mereka semua berbagi satu jatah.

Untuk login, batasi dua hal sekaligus:

- **per IP**: satu mesin mencoba banyak akun.
- **per username**: banyak IP berbeda menebak satu akun.

## Desain key

**Key** adalah nama tempat counter disimpan di Redis. Supaya rapi dan tidak bentrok, pakai format yang seragam:

```text
rate:{nama-limit}:{jenis-identitas}:{nilai}

rate:login:ip:203.0.113.7
rate:login:user:budi
rate:api:user:42
rate:sms:user:42
```

Arti setiap bagian:

- Awalan `rate:` memisahkan key rate limit dari data lain di Redis yang sama.
- **Nama limit** (`login`, `api`, `sms`) membuat batas tiap endpoint terpisah. Tanpa itu, request ke `/login` dan `/products` menghabiskan kuota yang sama.
- **Jenis identitas** (`ip`, `user`) mencegah bentrok antara user id dan IP yang kebetulan teksnya sama.

## Algoritma yang dibahas

Ada beberapa cara menghitung request. Bab-bab berikutnya membahasnya satu per satu:

| Bab | Algoritma | Intinya |
| --- | --- | --- |
| [Fixed Window Counter](#rate-limit--fixed-window) | fixed window | hitung per jendela waktu, mulai dari nol saat jendela habis |
| [Sliding Window](#rate-limit--sliding-window) | sliding window log dan counter | jendela selalu "N detik terakhir dari sekarang" |
| [Token Bucket](#rate-limit--token-bucket) | token bucket dan leaky bucket | ember token yang terisi pelan-pelan, boleh burst |
| [Library redis_rate](#rate-limit--library) | GCRA | siap pakai untuk produksi |

Semua contoh memakai go-redis v9 dan sudah dicoba di Redis 7.0.
