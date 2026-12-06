# HIMATIKA ARCHIVE — CRUD MySQL dengan Stream XOR

Aplikasi web (Flask + MySQL) untuk simulasi **Create, Read, Update, Delete** data anggota organisasi.
NIM, nama, dan email **dienkripsi dengan Stream XOR** sebelum disimpan ke MySQL dan didekripsi saat ditampilkan.
Dibuat untuk Tugas 1 Kriptografi (kriptografi simetris).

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

**Batasan (jelaskan jujur saat presentasi):** ini simulasi pembelajaran. Stream XOR buatan sendiri tidak
memberi autentikasi/integritas data dan tidak boleh dipakai untuk produksi; sistem nyata memakai AES-GCM.
Karena data terenkripsi, pencarian dilakukan di Python setelah dekripsi, bukan dengan `LIKE` di SQL.

## Struktur database
Lihat `database/himatika_archive_db.sql`: tabel `users` (admin) dan `members`
(`nim_ciphertext`, `name_ciphertext`, `email_ciphertext`, `encryption_nonce`, `encryption_version`,
`study_program`, `entry_year`, `status`, `created_at`, `updated_at`).
Tabel dibuat otomatis saat aplikasi pertama kali jalan.

## Menjalankan online di alwaysdata (gratis, tanpa install apa pun di laptop)

alwaysdata menyediakan hosting Python dan database MySQL/MariaDB pada paket gratis, lengkap dengan
phpMyAdmin dan terminal SSH berbasis browser. Catatan: PythonAnywhere tidak dipakai karena akun gratis
baru tidak mendapat MySQL.

1. **Daftar** di alwaysdata.com (paket Free). Ingat nama akun (`ACCOUNT`).
2. **Database**: menu *Databases > MySQL*. Akun baru biasanya sudah punya database `ACCOUNT_base`
   dan user bawaan. Boleh pakai itu, atau buat database `ACCOUNT_himatika` dan user baru.
   Catat: host `mysql-ACCOUNT.alwaysdata.net`, nama database, nama user, password.
   (Nama user yang terlalu panjang diganti ID otomatis; lihat di *Databases > MySQL > Users*.)
3. **Unggah kode ke GitHub** (juga dibutuhkan untuk pengumpulan tugas): buat repository `himatika-archive`,
   upload isi folder lewat browser (*Add file > Upload files*).
4. **Terminal browser**: buka `https://ssh-ACCOUNT.alwaysdata.net`, login dengan akun alwaysdata. Jalankan:
   ```
   git clone https://github.com/NAMAKAMU/himatika-archive.git
   python -m venv ~/himatika-venv
   source ~/himatika-venv/bin/activate
   python -m pip install -r ~/himatika-archive/requirements.txt
   ```
   (Gunakan perintah `python`, bukan `python3`, sesuai ketentuan alwaysdata. Repository privat memerlukan token.)
   Alternatif tanpa GitHub: upload zip lewat FTP web (net2ftp) lalu `unzip` di terminal.
5. **Buat site**: menu *Web > Sites*, edit site bawaan (atau *Add a site*):
   - Type: **Python WSGI**
   - Addresses: `ACCOUNT.alwaysdata.net`
   - Application path: `/himatika-archive/wsgi.py`
   - Working directory: `/himatika-archive`
   - Virtualenv directory: `/himatika-venv`
   - Environment variables (satu per baris):
     ```
     DB_HOST=mysql-ACCOUNT.alwaysdata.net
     DB_USER=NAMA_USER_MYSQL
     DB_PASSWORD=PASSWORD_MYSQL
     DB_NAME=NAMA_DATABASE
     SECRET_KEY=string-acak-panjang
     XOR_KEY=kunci-rahasia-stream-xor
     ADMIN_USERNAME=admin
     ADMIN_PASSWORD=password-admin-kuat
     ```
6. Simpan, buka `https://ACCOUNT.alwaysdata.net`, login, lalu klik **Isi data contoh**.
   Tabel dibuat otomatis saat aplikasi pertama kali berjalan.
7. Jika error: cek log di menu *Logs* pada panel alwaysdata, atau di terminal `~/admin/log/`.
   Setelah mengubah kode, jalankan `git pull` lalu *Restart* site.

Catatan: alwaysdata memakai MariaDB (kompatibel dengan MySQL; perintah dan skema di proyek ini sama).
Kuota paket gratis kecil dan ketentuannya bisa berubah, cek halaman harga saat mendaftar.

## Menjalankan di komputer sendiri (opsional)
```
pip install -r requirements.txt
# buat database kosong lebih dulu: CREATE DATABASE himatika_archive_db;
set DB_USER=root & set DB_PASSWORD=... & set XOR_KEY=... & set SECRET_KEY=...   (Windows)
python app.py
```

## Membuat dump database (wajib dikumpulkan)
Setelah ada beberapa data, pilih salah satu:

**Via phpMyAdmin (paling mudah):** menu *Databases > MySQL*, buka phpMyAdmin, pilih database,
tab **Export**, metode *Quick*, format SQL, klik **Export**. Ganti file `database/himatika_archive_db.sql`
dengan hasil unduhan (file bawaan hanya skema kosong).

**Via terminal browser:**
```
mysqldump -h mysql-ACCOUNT.alwaysdata.net -u NAMA_USER -p NAMA_DATABASE > himatika_archive_db.sql
```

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

Tambahkan screenshot ke folder `docs/screenshots/`.

## Untuk dikembangkan (di luar tugas)
Presensi, penugasan, arsip Google Drive, periode kepengurusan, role/permission, audit log, soft delete.
