# HIMATIKA ARCHIVE — CRUD MySQL dengan Stream XOR

Aplikasi web (Flask + MySQL) untuk simulasi **Create, Read, Update, Delete** data anggota organisasi.
NIM, nama, dan email **dienkripsi dengan Stream XOR** sebelum disimpan ke MySQL dan didekripsi saat ditampilkan.
Dibuat untuk Tugas 1 mata kuliah kriptografi dan stegnografi.

## Fitur
- Login admin (password di-hash dengan Werkzeug, bukan XOR), proteksi CSRF.
- CRUD anggota dengan enkripsi/dekripsi otomatis.
- Halaman detail: plaintext berdampingan dengan ciphertext asli di database.
- Pencarian dan filter angkatan/status.
- Halaman **Demo Stream XOR**: tampilan XOR per byte (biner) untuk bahan presentasi.
- Responsif (HP dan laptop).

## Teknologi
Python 3, Flask, MySQL (driver MySQLdb/PyMySQL), Bootstrap 5.

## Algoritma Stream XOR
```
Ciphertext = Plaintext XOR Keystream
Plaintext  = Ciphertext XOR Keystream
```
Keystream dibangkitkan blok demi blok (32 byte):

```
blok_i = HMAC-SHA256(kunci_rahasia, nonce || label_kolom || "|" || counter_i)
keystream = blok_0 || blok_1 || ...   (dipotong sesuai panjang data)
```
- **Kunci rahasia** (`XOR_KEY`) disimpan di environment server, bukan di kode/GitHub.
- **Nonce** acak 16 byte dibuat baru setiap data disimpan atau diubah, lalu disimpan di kolom `encryption_nonce`.
- **Label kolom** (`nim`, `name`, `email`) membuat tiap kolom punya keystream berbeda walau nonce sama.
- Ciphertext disimpan sebagai teks hex. Versi algoritma di kolom `encryption_version`.

Alur CRUD:

| Operasi | Proses |
|---|---|
| Create | validasi input, buat nonce, enkripsi NIM/nama/email, `INSERT` ke MySQL |
| Read | `SELECT` ciphertext, dekripsi dengan kunci + nonce, tampilkan |
| Update | validasi, buat nonce baru, enkripsi ulang, `UPDATE` |
| Delete | `DELETE` baris dari tabel `members` |

## Struktur database
Lihat `database/himatika_archive_db.sql`: tabel `users` (admin) dan `members`
(`nim_ciphertext`, `name_ciphertext`, `email_ciphertext`, `encryption_nonce`, `encryption_version`,
`study_program`, `entry_year`, `status`, `created_at`, `updated_at`).
Tabel dibuat otomatis saat aplikasi pertama kali jalan.

## Menjalankan online di alwaysdata 

alwaysdata menyediakan hosting Python dan database MySQL/MariaDB pada paket gratis, lengkap dengan
phpMyAdmin dan terminal SSH berbasis browser. 


## dump database 

Skema / dump SQL terdapat di bagian dump.sql


## Skenario pengujian
| No | Pengujian | Hasil yang diharapkan |
|---|---|---|
| 1 | Login benar/salah | Benar masuk, salah ditolak |
| 2 | Create anggota | Data baru muncul; kolom DB berisi hex |
| 3 | Read | Nama/NIM/email tampil normal; detail menampilkan ciphertext |
| 4 | Update | Data berubah; nonce dan ciphertext berubah |
| 5 | Delete | Baris hilang dari tabel |
| 6 | NIM ganda | Ditolak |
| 7 | Cari/filter | Hasil sesuai |
| 8 | Demo XOR | Dekripsi sama dengan teks awal |
| 9 | Tampilan HP | Daftar tampil sebagai kartu, tanpa scroll horizontal |


## Untuk dikembangkan (di luar tugas)
Presensi, penugasan, arsip Google Drive, periode kepengurusan, role/permission, audit log, soft delete.
