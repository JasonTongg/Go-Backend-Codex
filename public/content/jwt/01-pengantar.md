**JWT** (*JSON Web Token*) adalah token berisi data user yang sudah **ditandatangani** oleh server. Data di dalamnya disebut **claims**, misalnya "user ini ID-nya `user-123` dan role-nya `admin`".

Bayangkan seperti tiket konser yang ada cap resminya. Siapa pun bisa membaca tulisan di tiket itu. Tapi hanya panitia yang punya stempel asli, jadi tiket palsu langsung ketahuan. Sama dengan JWT: siapa pun bisa membaca isinya, tapi hanya pemegang kunci yang bisa membuat tanda tangan yang valid. Karena itu server bisa percaya isi token **tanpa perlu menyimpannya di database**.

**Biasanya dipakai untuk:**

- autentikasi API (mengecek "siapa yang memanggil API ini")
- login antar service (microservice)
- aplikasi mobile
- single sign-on (sekali login, bisa masuk ke beberapa aplikasi)
- link sekali pakai, misalnya link reset password

## Bentuk JWT

Bagian ini menjelaskan isi sebuah JWT, supaya kamu tahu apa yang sebenarnya dikirim di setiap request.

Satu JWT terdiri dari **tiga bagian yang dipisah titik**: `header.payload.signature`. Setiap bagian di-encode dengan **base64url**, yaitu cara mengubah data menjadi teks yang aman ditaruh di URL atau header. Ini bukan enkripsi, cuma mengubah bentuk.

Contoh token utuh:

```text
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1c2VyLTEyMyIsInJvbGUiOiJhZG1pbiIsImlhdCI6MTc5NjExMjAwMCwiZXhwIjoxNzk2MTEyOTAwfQ.qwTM9p3zUjSr0I9yyCpMgs9K7z8QU0jlFLcnHYGjPKo
```

Kalau di-decode (token contoh ini ditandatangani dengan secret `contoh-secret-jangan-dipakai`):

```json
// header: algoritma dan tipe token
{ "alg": "HS256", "typ": "JWT" }

// payload: claims
{ "sub": "user-123", "role": "admin", "iat": 1796112000, "exp": 1796112900 }
```

Tanda tangannya dihitung dari header dan payload, ditambah secret yang hanya diketahui server:

```text
signature = HMAC-SHA256( base64url(header) + "." + base64url(payload), secret )
```

| Bagian | Isi | Bisa dibaca orang lain? |
| --- | --- | --- |
| Header | algoritma tanda tangan (`alg`), tipe (`typ`), kadang ID kunci (`kid`) | ya |
| Payload | claims: siapa user-nya, kapan kadaluarsa, dan data lain | **ya** |
| Signature | bukti bahwa header dan payload dibuat oleh pemilik kunci dan tidak diubah | – |

> **Payload hanya di-encode, tidak dienkripsi.** Siapa pun bisa menempelkan token ke jwt.io dan membaca isinya. Jangan simpan password, nomor kartu, atau data rahasia di dalam JWT.

Lalu apa gunanya tanda tangan? Untuk mencegah isi token diubah. Kalau satu karakter saja di payload diubah (misalnya `"role":"user"` diganti `"admin"`), tanda tangannya tidak cocok lagi dan server menolak token itu.

**Gampangnya:** isi JWT bisa **dibaca** siapa saja, tapi tidak bisa **diubah** tanpa ketahuan.

## Alur login dengan JWT

Begini cara JWT dipakai dari login sampai request berikutnya:

1. Client mengirim username dan password ke `POST /auth/login`.
2. Server mengecek password, lalu membuat JWT yang umurnya pendek dan menandatanganinya.
3. Client menyimpan token itu dan mengirimnya di setiap request, lewat header: `Authorization: Bearer <token>`.
4. Server mengecek tanda tangan dan waktu kadaluarsa **tanpa query ke database**, lalu memakai claim `sub` sebagai ID user.

```anim
{
  "title": "Alur login dengan JWT",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "server", "label": "server"}
  ],
  "edges": [
    {"id": "login", "from": "client", "to": "server", "label": "`POST /auth/login`"},
    {"id": "make", "from": "server", "to": "server", "label": "cek password, buat JWT"},
    {"id": "tok", "from": "server", "to": "client", "label": "JWT", "dashed": true},
    {"id": "store", "from": "client", "to": "client", "label": "simpan token"},
    {"id": "req", "from": "client", "to": "server", "label": "`Authorization: Bearer <token>`"},
    {"id": "verify", "from": "server", "to": "server", "label": "cek tanda tangan + `exp`"}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["login"], "token": {"edge": "login", "label": "login"}, "text": "Client mengirim username dan password ke `POST /auth/login`."},
    {"nodes": ["server"], "edges": ["make"], "text": "Server mengecek password, lalu membuat JWT yang umurnya pendek dan menandatanganinya."},
    {"nodes": ["client"], "edges": ["tok"], "token": {"edge": "tok", "label": "JWT"}, "text": "Server mengirim token itu ke client."},
    {"nodes": ["client"], "edges": ["store"], "text": "Client menyimpan token itu."},
    {"nodes": ["server"], "edges": ["req"], "token": {"edge": "req", "label": "JWT"}, "text": "Di setiap request, client mengirim token lewat header `Authorization: Bearer <token>`."},
    {"nodes": ["server"], "edges": ["verify"], "text": "Server mengecek tanda tangan dan waktu kadaluarsa **tanpa query ke database**, lalu memakai claim `sub` sebagai ID user."}
  ]
}
```

## JWT vs session token

Sebelum JWT, cara umum login adalah **session token**: server memberi string acak, lalu menyimpan "string ini milik user siapa" di database atau Redis. Tabel ini membandingkan keduanya.

| | Session token | JWT |
| --- | --- | --- |
| Isi token | string acak tanpa arti | data user dan tanda tangan |
| Cek di setiap request | lookup ke database atau Redis | verifikasi tanda tangan di memori |
| Logout dan cabut akses | hapus session, langsung berlaku | sulit: token tetap valid sampai `exp` |
| Ukuran di header | sekitar 32–64 byte | sekitar 200–1.000 byte |
| Cocok untuk | satu aplikasi web | API, banyak service, mobile |

Kelemahan utama JWT: **token tidak bisa ditarik kembali** setelah dibuat. Seperti tiket yang sudah dibagikan, tiket itu tetap berlaku sampai tanggalnya habis.

Karena itu desain JWT yang benar hampir selalu memakai dua hal:

- access token yang umurnya pendek, ditambah refresh token (bab 5, Access Token & Refresh Token)
- kalau perlu, denylist, yaitu daftar token yang ditolak (bab 6, Logout & Mencabut Token)

## Claim standar

Ada nama-nama claim yang sudah disepakati bersama, supaya semua library mengerti artinya. Claim berikut didefinisikan di RFC 7519 (dokumen standar resmi JWT). Pakai nama ini, jangan membuat versi sendiri.

| Claim | Nama | Isi |
| --- | --- | --- |
| `iss` | Issuer | siapa yang membuat token, misalnya `"auth.example.com"` |
| `sub` | Subject | pemilik token, biasanya ID user |
| `aud` | Audience | untuk siapa token ini, misalnya `"api.example.com"` |
| `exp` | Expiration Time | kapan token kadaluarsa |
| `nbf` | Not Before | token belum berlaku sebelum waktu ini |
| `iat` | Issued At | kapan token dibuat |
| `jti` | JWT ID | ID unik token, dipakai untuk mencabut token |

Contoh payload yang memakai semua claim di tabel:

```json
{
  "iss": "auth.example.com", // server yang membuat token
  "sub": "user-123",         // ID user pemilik token
  "aud": "api.example.com",  // API yang boleh menerima token
  "exp": 1796112900,         // kadaluarsa 15 menit setelah iat
  "nbf": 1796112000,         // mulai berlaku saat dibuat
  "iat": 1796112000,         // waktu token dibuat (Unix detik)
  "jti": "9f1c2e7a-4b3d-4c8e-a1f0-2d6b5e8c7a91" // ID unik token
}
```

**Jebakan:** waktu di JWT selalu dalam **Unix detik** (jumlah detik sejak 1 Januari 1970), bukan milidetik. Kalau `exp` diisi milidetik, token baru kadaluarsa ribuan tahun lagi.
