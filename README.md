# JejakPacil

Website untuk mencatat dan menelusuri riwayat magang dan kerja mahasiswa serta alumni Fasilkom UI.
Proyek kelompok Dasar-Dasar Pemrograman 1, Semester Gasal 2026/2027.

![Tes](https://github.com/jamesariana/jejakpacil/actions/workflows/tes.yml/badge.svg)

| | |
| --- | --- |
| Website | https://chrss.pythonanywhere.com |
| Video demo | (menyusul) |
| Repositori | https://github.com/jamesariana/jejakpacil |

| Anggota | NPM | Bagian yang dikerjakan |
| --- | --- | --- |
| James Ariana Rahardja | 2606859300 | Akun dan keamanan, profil, simpanan (bookmark), notifikasi email |
| Daniel Christo Adi Wicaksono | 2606748175 | Pengalaman dan perusahaan, data dan privasi, Terbuka untuk ditanya, hapus akun |
| Faros Rezaldi Wangsa | 2606887714 | Forum, statistik, panel admin, tes, kalender rekrutmen (dalam pengerjaan) |

Daftar isi: [Masalah](#1-masalah-yang-diangkat) ·
[Solusi dan keunikannya](#2-solusi-dan-keunikannya) · [Fitur](#3-fitur) ·
[Hal baru di luar kelas](#4-hal-baru-di-luar-materi-kelas) ·
[Kompleksitas](#5-kompleksitas-fitur-yang-saling-terhubung) ·
[Cara menjalankan](#6-cara-menjalankan) · [Tes dan kualitas kode](#7-tes-dan-kualitas-kode) ·
[Struktur folder](#8-struktur-folder) · [Cara kerja](#9-cara-kerja-bagian-penting) ·
[Keamanan](#10-keamanan-dan-privasi) · [Batasan](#11-batasan-dan-ide-pengembangan) ·
[Pengerjaan](#12-pengerjaan-kelompok-dan-penggunaan-ai)

## 1. Masalah yang diangkat

**Masalahnya.** Info "siapa pernah magang di mana, dan lewat jalur apa" sebenarnya ada, tapi tidak
bisa dicari. Info itu tersebar di grup chat angkatan (dan cepat tenggelam), beredar dari mulut ke
mulut, atau tersimpan di profil media sosial masing-masing orang. Akibatnya:

- Mahasiswa baru sulit menemukan kakak tingkat yang pernah magang di perusahaan incarannya, apalagi
  yang bersedia ditanya.
- Cerita proses seleksi (tahapan, lama proses, contoh soal, tips) hilang begitu saja setiap tahun,
  padahal itu yang paling dibutuhkan adik tingkat.
- Fakultas tidak punya gambaran menyeluruh tentang ke mana mahasiswanya magang dan bekerja.

**Pengguna sasaran.**

| Pengguna | Kebutuhan |
| --- | --- |
| Mahasiswa aktif, terutama angkatan baru | Mencari tempat magang, jalur masuk, dan kakak tingkat yang bisa ditanya |
| Alumni dan mahasiswa tingkat akhir | Berbagi pengalaman dan menjawab pertanyaan adik tingkat tanpa harus aktif di banyak grup |
| Fakultas (admin) | Melihat sebaran tempat berkarya mahasiswa dan memverifikasi data |

**Pengalaman kami sendiri.** Ide ini berangkat dari pengalaman anggota kelompok kami sendiri:

> "Saya masih kurang tahu harus mencari informasi magang dan pekerjaan dari mana. Akhirnya kami harus
> menghubungi kakak tingkat, tapi mencari kontak mereka juga sulit. Kalau lewat LinkedIn, balasannya
> biasanya lebih lama. Oleh karena itu, kami membuat aplikasi ini."
>
> James Ariana Rahardja, anggota kelompok

> "Sebagai mahasiswa semester pertama, saya tidak begitu mengenal kakak tingkat dan mana yang pernah
> magang di bidang yang saya minati. Hal apa saja yang harus saya persiapkan untuk magang juga tidak
> begitu mengerti. Biasanya info seperti jalur apa mereka diterima atau tes apa saja yang keluar hanya
> beredar dari mulut ke mulut. Karena itu, kami memutuskan untuk membuat aplikasi ini."
>
> Daniel Christo Adi Wicaksono, anggota kelompok

> "Sebagai mahasiswa baru, saya belum begitu mengenal kakak tingkat yang pernah magang di bidang yang
> saya minati. Saya juga belum tahu banyak tentang persiapan dan proses untuk mendapatkan kesempatan
> magang. Informasi seperti perusahaan yang menerima mahasiswa Fasilkom dan pengalaman seleksinya
> masih sulit ditemukan. Karena itu, kami memutuskan untuk membuat aplikasi ini."
>
> Faros Rezaldi Wangsa, anggota kelompok

Ketiga anggota kelompok mengalami hal yang mirip. Dari pengalaman itu, ada lima hambatan yang ingin
diselesaikan JejakPacil:

1. Tidak tahu harus mulai mencari magang dari mana.
2. Tidak tahu kakak tingkat mana yang pernah magang di bidang yang diminati.
3. Sulit menemukan kontak kakak tingkat, dan balasan di platform umum seperti LinkedIn lama.
4. Tidak tahu apa yang harus dipersiapkan, misalnya tes apa saja yang akan keluar.
5. Info jalur masuk dan proses seleksi hanya beredar dari mulut ke mulut, jadi mudah hilang.

## 2. Solusi dan keunikannya

JejakPacil mengumpulkan riwayat magang dan kerja di satu tempat yang khusus untuk sivitas Fasilkom.
Kelima hambatan di atas dijawab langsung:

| Hambatan | Jawaban JejakPacil |
| --- | --- |
| 1. Tidak tahu harus mencari magang dari mana | **Jelajahi** dan **Direktori perusahaan**: lihat di mana saja kakak tingkat pernah magang dan bekerja |
| 2. Tidak tahu siapa yang pernah magang di bidang yang diminati | Filter **bidang pekerjaan**, posisi, dan skill di Jelajahi, misalnya semua yang pernah menjadi Data Analyst |
| 3. Sulit menemukan kontak, balasan LinkedIn lama | Setiap pengalaman terhubung ke profil pemiliknya, dengan tombol **Kirim pesan** dan lencana **Terbuka untuk ditanya**. Ada juga **notifikasi email**, supaya kakak tingkat yang jarang membuka situs tetap tahu ada pertanyaan untuknya |
| 4. Tidak tahu apa yang harus dipersiapkan | **Cerita seleksi**: tahapan yang dilalui, lama proses, tingkat kesulitan, contoh pertanyaan atau soal, dan tips dari kakak tingkat |
| 5. Info jalur masuk hanya dari mulut ke mulut | Jalur masuk dicatat di setiap pengalaman dan dirangkum per perusahaan ("Jalur paling umum", "Proses seleksi di ..."), jadi tersimpan dan bisa dibaca angkatan berikutnya |

Bedanya dengan tempat yang sudah ada:

| Dibandingkan dengan | Kekurangannya | JejakPacil |
| --- | --- | --- |
| Grup chat angkatan | Pesan tenggelam, tidak bisa dicari, hilang saat angkatan berganti | Data tersimpan rapi dan bisa dicari per posisi, perusahaan, prodi, angkatan, skill, dan bidang |
| LinkedIn | Terbuka untuk umum, tidak ada cerita proses seleksi, sulit menyaring khusus anak Fasilkom | Hanya email `@ui.ac.id`, ada cerita seleksi per perusahaan, dan pencarian khusus sivitas Fasilkom |
| Bertanya langsung ke kenalan | Bergantung pada siapa yang kita kenal | Lencana "Terbuka untuk ditanya", chat pribadi, dan forum yang boleh anonim |

Hal yang tidak ada di tempat lain:

- **Cerita seleksi yang dirangkum per perusahaan**: tahapan yang paling sering dilalui, lama proses,
  tingkat kesulitan, contoh pertanyaan, dan tips.
- **Privasi bertingkat per pengalaman**: publik, sivitas (hanya yang masuk), atau privat.
- **Verifikasi bukti oleh admin**: pengalaman dengan bukti diberi tanda ✓ Terverifikasi, jadi datanya
  bisa dipercaya.
- **Forum yang boleh anonim**, untuk pertanyaan yang canggung ditanyakan dengan nama asli.

## 3. Fitur

| Kelompok | Fitur |
| --- | --- |
| Akun | Daftar hanya dengan email `@ui.ac.id`, verifikasi email, lupa dan ganti kata sandi, hapus akun beserta seluruh datanya, peran anggota dan admin |
| Profil | Prodi, angkatan, status (aktif/alumni), bio, skill, tautan, foto, CV (PDF), lencana "Terbuka untuk ditanya" beserta topiknya |
| Riwayat pengalaman | Tambah, ubah, hapus. Jenis: magang, full-time, part-time, freelance, riset, asdos. Bidang pekerjaan menyatukan nama posisi yang berbeda ("BE Intern", "Backend Engineer") |
| Privasi dan verifikasi | Tiap pengalaman bisa publik, sivitas, atau privat. Unggah bukti, lalu admin memberi tanda Terverifikasi |
| Cerita seleksi | Tahapan, lama proses, tingkat kesulitan, contoh pertanyaan, dan tips, dirangkum per perusahaan |
| Direktori perusahaan | Semua perusahaan yang pernah ditempati, dengan logo otomatis, jumlah orang, posisi terbanyak, dan jalur masuk paling umum |
| Jelajahi | Cari pengalaman (posisi, perusahaan, jenis, prodi, angkatan, skill, bidang, terverifikasi, ada cerita seleksi) dan cari orang |
| Forum | Kategori, thread, balasan dua tingkat, suara, posting anonim, tag perusahaan, laporan, lampiran foto dan PDF, pencarian teks penuh |
| Chat pribadi | Pesan teks, foto, dan PDF, penanda belum dibaca, balas, ubah, hapus, blokir, dan laporkan |
| Simpanan | Simpan thread, pengalaman, atau orang, lalu buka lagi di halaman Tersimpan. Hanya pemiliknya yang bisa melihat |
| Notifikasi | Lonceng di navbar (balasan, suara, keputusan admin), ditambah ringkasan lewat email yang bisa dimatikan |
| Buat CV | Riwayat di profil diunduh jadi CV PDF (Indonesia atau Inggris) dengan pratinjau langsung. Bisa ditambah proyek, organisasi, prestasi, dan sertifikasi |
| Statistik | Perusahaan terbanyak, jenis pengalaman, jalur masuk, skill, bidang, tahapan seleksi, sebaran per angkatan, dan tren per tahun |
| Panel admin | Verifikasi bukti, setujui dan gabungkan perusahaan, moderasi forum dan chat yang dilaporkan, kelola pengguna, ekspor CSV |
| Tampilan | Dua bahasa (ID/EN), mode gelap, nyaman di HP, pop-up konfirmasi, pembesar foto, dan kartu pratinjau saat tautan dibagikan |

## 4. Hal baru di luar materi kelas

DDP1 mengajarkan dasar Python: tipe data, percabangan, perulangan, fungsi, dan file. Proyek ini
memakai beberapa teknologi yang tidak diajarkan di kelas. Inti aplikasinya bergantung pada
teknologi-teknologi ini, bukan sekadar tempelan.

| Teknologi | Dipakai untuk | Kenapa dipilih | Cara kerjanya di proyek ini |
| --- | --- | --- | --- |
| **Flask** (kerangka web) | Seluruh website | Kecil dan tidak menyembunyikan banyak hal, jadi kami paham setiap bagian: routing, sesi, dan keamanan. Django terlalu banyak "sulap" untuk proyek pertama | `create_app()` di `app/__init__.py` merakit aplikasi. Tiap fitur adalah satu *blueprint* di `app/blueprints/`, berisi fungsi-fungsi yang dipetakan ke alamat dengan decorator `@bp.route(...)` |
| **SQLite dan SQL** | Menyimpan semua data | Sudah bawaan Python, tidak butuh server database. SQL ditulis sendiri tanpa ORM supaya kami belajar JOIN, GROUP BY, dan subquery secara langsung | 20 tabel di `app/schema.sql` yang saling terhubung dengan *foreign key*. Semua akses lewat `query()` dan `execute()` di `app/db.py` dengan parameter `?`. Ada juga FTS5 untuk pencarian forum, *trigger*, dan migrasi bernomor |
| **Jinja2** (template HTML) | Menyusun halaman | Bawaan Flask, dan otomatis meng-*escape* teks dari pengguna | Template per fitur di `app/templates/`, dengan potongan yang dipakai ulang (kartu, tombol, ikon) di `_macros.html` |
| **Keamanan web** (hash kata sandi, token bertanda tangan, CSRF) | Akun dan setiap form | Website yang menyimpan data orang lain wajib aman | Kata sandi disimpan sebagai hash (`werkzeug.security`). Tautan verifikasi, atur ulang sandi, dan berhenti langganan memakai token `itsdangerous` yang tidak bisa dipalsukan. Setiap POST diperiksa token CSRF-nya di `security.py` |
| **Pillow** | Foto profil dan lampiran | Gambar dari pengguna tidak boleh dipercaya begitu saja | Setiap gambar dibuka, dikecilkan, lalu ditulis ulang. File yang hanya menyamar sebagai gambar otomatis tertolak |
| **requests** (memanggil API luar) | Logo perusahaan | Logo tidak perlu diunggah manual satu per satu | `logos.py` meminta logo dari layanan logo berdasarkan domain perusahaan, dengan batas waktu, lalu menyimpannya di server sendiri. Kalau layanannya gagal, aplikasi tetap jalan tanpa logo |
| **ReportLab** | Buat CV PDF | Bisa menyusun PDF langsung dari Python | `app/cv.py` menyusun CV dari potongan `Paragraph` dan `Table`. ReportLab yang membaginya ke beberapa halaman |
| **SMTP** (`smtplib`) | Email verifikasi, lupa sandi, dan ringkasan notifikasi | Bawaan Python dan bisa memakai Gmail | `mailer.py` mengirim email. `email_digest.py` menyusun satu email ringkasan per pengguna dan dijalankan terjadwal (lihat bagian 9) |
| **unittest dan mock** | 174 tes otomatis | Bawaan Python. Dengan *mock*, tes tidak perlu internet atau server email sungguhan | Setiap tes memakai database sementara. Layanan logo dan Gmail diganti tiruan |
| **GitHub Actions dan ruff** | Pemeriksaan otomatis setiap push | Kesalahan ketahuan sebelum sampai ke website | `.github/workflows/tes.yml` menjalankan ruff dan semua tes di Python 3.11–3.13 |
| **JavaScript** (`fetch`, `<dialog>`) | Chat tanpa muat ulang, tombol Simpan, pop-up, toast | Interaksi terasa cepat. Situs tetap berfungsi kalau JavaScript mati | Satu file per fitur di `app/static/js/`. Semua validasi yang sebenarnya tetap dilakukan di server |

## 5. Kompleksitas: fitur yang saling terhubung

Fitur-fiturnya tidak berdiri sendiri. Contoh satu alur:

1. Mahasiswa mendaftar dengan email UI, memverifikasi email, lalu melengkapi profil. Beranda menampilkan
   daftar cek kelengkapan profil, dan ada perayaan kecil saat profilnya lengkap 5 dari 5.
2. Ia menambah pengalaman magang beserta cerita seleksi dan bukti PDF. Kalau perusahaannya belum
   ada, perusahaan itu dibuat otomatis lengkap dengan logonya, lalu menunggu persetujuan admin.
3. Admin memverifikasi bukti dan menyetujui perusahaannya. Pemiliknya mendapat notifikasi, dan kalau
   belum membukanya di website, notifikasi itu dikirim juga lewat email.
4. Pengalaman itu muncul di Jelajahi, di halaman perusahaan (ikut dirangkum di "Proses seleksi di
   ..."), dan di Statistik. Semuanya tetap mengikuti pilihan privasinya.
5. Adik tingkat menemukannya, menyimpannya, lalu bertanya lewat chat atau forum.

**Validasi dan penanganan error** (semuanya diperiksa di server, di `app/forms.py` dan blueprint
masing-masing):

- Email harus `@ui.ac.id`. Kata sandi minimal 8 karakter dan tidak mudah ditebak.
- Tanggal selesai tidak boleh sebelum tanggal mulai, dan isian wajib tidak boleh kosong. Pesan error
  muncul di samping isian yang salah, dan isian lain tidak hilang.
- Unggahan dibatasi jenis dan ukurannya (foto atau PDF, maksimal 5 MB), dan pesan error-nya
  menyebutkan penyebabnya.
- Halaman yang tidak ada, tidak boleh dilihat, atau error server menampilkan halaman error yang rapi
  (404, 403, 500), bukan pesan teknis.
- Percobaan masuk yang gagal berkali-kali dibatasi.
- Tombol kirim tidak bisa terkirim dua kali saat internet lambat.

## 6. Cara menjalankan

Butuh Python 3.11 atau lebih baru.

```bash
# 1. Buat dan aktifkan lingkungan virtual
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux

# 2. Pasang pustaka
pip install -r requirements.txt

# 3. (Opsional) Isi data contoh. --with-logos mengambil logo dari internet.
flask --app app seed-demo --with-logos

# 4. Jalankan
python run.py
```

Buka http://127.0.0.1:5000.

Di macOS, port 5000 sering dipakai AirPlay Receiver, sehingga halaman menampilkan "403 Forbidden".
Kalau begitu, jalankan di port lain:

```bash
flask --app run.py run --debug --port 5055
```

Database dibuat otomatis saat aplikasi pertama kali dijalankan, di folder `instance/`. Untuk mengulang
dari nol, hapus folder `instance/`. Setiap membuka terminal baru, aktifkan dulu venv-nya (langkah 1).
Kalau tidak, akan muncul `command not found: flask`.

### Akun demo (setelah `seed-demo`)

| Peran | Email | Kata sandi |
| --- | --- | --- |
| Admin | `admin@ui.ac.id` | `admin12345` |
| Anggota | `salsa.demo@ui.ac.id` (dan 11 akun `*.demo@ui.ac.id` lain) | `pacil12345` |

Semua orang, riwayat, dan isi forum di data demo adalah **fiktif**. Nama perusahaan asli dipakai hanya
supaya fitur logo bisa dicoba.

### Perintah terminal

| Perintah | Kegunaan |
| --- | --- |
| `flask --app run.py seed-demo` | Isi data contoh |
| `flask --app run.py create-admin` | Buat akun admin pertama (tanpa data demo) |
| `flask --app run.py test-email alamat@gmail.com` | Cek pengaturan email |
| `flask --app run.py backup-db` | Salin database ke `instance/backups/` |
| `flask --app run.py email-notifikasi --coba` | Lihat isi email ringkasan tanpa mengirim |

Di laptop, email tidak dikirim. Tautan verifikasi dan atur ulang kata sandi ditampilkan di halaman dan
dicetak di terminal. Admin juga bisa memverifikasi email pengguna secara manual di panel admin.

### Menaruh website online

Website kami berjalan di https://chrss.pythonanywhere.com. Langkah lengkapnya untuk PythonAnywhere
(gratis), termasuk email lewat Gmail dan tugas terjadwal, ada di [DEPLOY.md](DEPLOY.md). Pengaturan
server disimpan di `instance/config.py` (contohnya di `config.example.py`), jadi kata sandi email
tidak ikut masuk ke GitHub.

## 7. Tes dan kualitas kode

```bash
python -m unittest discover -s tests -v       # semua tes
python -m unittest tests.test_forum -v        # satu file saja
```

Ada 174 tes, satu file per fitur di folder `tests/`, dengan pembantu bersama di `tests/base.py`.
Tesnya mencakup pendaftaran, login, lupa dan ganti kata sandi, hapus akun, CSRF, pengalaman dan aturan
privasinya, cerita seleksi, unggahan, perusahaan dan panel admin, pengambilan logo, forum dan
lampirannya, chat, notifikasi dan email ringkasan, simpanan, terjemahan Inggris, migrasi dan cadangan
database, serta file CSS dan JavaScript. Pengambilan logo dan pengiriman email diganti tiruan (*mock*),
jadi tes tidak butuh internet.

**Linter.** `ruff` memeriksa kesalahan yang tidak sampai membuat error, misalnya import atau variabel
yang tidak terpakai. Aturannya ada di `ruff.toml`.

```bash
pip install ruff
ruff check .          # periksa
ruff check . --fix    # perbaiki otomatis yang bisa diperbaiki
```

**Tes otomatis di GitHub.** Setiap `git push` atau pull request menjalankan `.github/workflows/tes.yml`:
memasang dependensi, memeriksa sintaks Python dan JavaScript, menjalankan ruff dan semua tes di
Python 3.11, 3.12, dan 3.13, lalu mencoba mengisi data demo. Hasilnya ada di tab **Actions** dan
pada badge di atas README ini.

## 8. Struktur folder

```
jejakpacil/
├── run.py                  titik masuk: python run.py
├── requirements.txt        pustaka yang dibutuhkan (versinya dikunci)
├── DEPLOY.md               langkah menaruh website di PythonAnywhere
├── app/
│   ├── __init__.py         create_app(): merakit aplikasi
│   ├── schema.sql          struktur tabel database
│   ├── db.py               koneksi SQLite, query(), execute(), dan migrasi (MIGRATIONS)
│   ├── constants.py        pilihan tetap (prodi, jenis pengalaman, industri, ...)
│   ├── security.py         sesi login, login_required, CSRF, token verifikasi
│   ├── forms.py            validasi masukan form
│   ├── queries.py          query bersama: aturan privasi, skill, perusahaan
│   ├── logos.py            ambil logo dari layanan luar
│   ├── utils.py            slug, tanggal, unggahan file, paginasi
│   ├── attachments.py      lampiran foto/PDF untuk forum dan chat
│   ├── notifications.py    notifikasi di website
│   ├── email_digest.py     ringkasan notifikasi lewat email
│   ├── mailer.py           mengirim email lewat SMTP (Gmail)
│   ├── i18n.py             dua bahasa: fungsi _() dan tombol ID/EN
│   ├── translations_en.py  kamus terjemahan Inggris
│   ├── cli.py              perintah terminal (seed-demo, backup-db, email-notifikasi, ...)
│   ├── cv.py               menyusun CV PDF
│   ├── fonts/              font DejaVu Sans untuk CV PDF (beserta lisensinya)
│   ├── blueprints/         satu file per fitur
│   │   ├── main.py         beranda, penyajian file unggahan
│   │   ├── auth.py         daftar, verifikasi, masuk, keluar, kata sandi, hapus akun
│   │   ├── profiles.py     profil dan direktori orang
│   │   ├── experiences.py  riwayat pengalaman
│   │   ├── companies.py    direktori perusahaan
│   │   ├── forum.py        forum
│   │   ├── messages.py     chat pribadi (/pesan)
│   │   ├── bookmarks.py    simpanan (/tersimpan)
│   │   ├── cv.py           buat CV (/akun/cv)
│   │   ├── stats.py        statistik
│   │   └── admin.py        panel admin
│   ├── templates/          HTML (Jinja2), satu folder per fitur
│   └── static/
│       ├── css/            16 file CSS, dimuat berurutan (01-dasar.css ... 16-animasi.css)
│       └── js/             satu file per fitur (form, navigasi, filter, chat, tampilan, ...)
├── tests/                  tes otomatis, satu file per fitur
├── ruff.toml               aturan linter
├── .github/workflows/      tes otomatis di GitHub setiap push
└── instance/               database, unggahan, kunci rahasia (tidak masuk Git)
```

## 9. Cara kerja bagian penting

### Alur satu permintaan

1. Browser meminta sebuah alamat, misalnya `/perusahaan/tokopedia`.
2. Sebelum masuk ke fungsi halaman, Flask menjalankan dua pemeriksaan di `security.py`: memuat
   pengguna dari sesi (`g.user`) dan mencocokkan token CSRF untuk setiap POST.
3. Flask mencocokkan alamat dengan fungsi di salah satu blueprint, di sini `companies.detail`.
4. Fungsi itu mengambil data lewat `query()` dengan SQL berparameter (`?`).
5. Hasilnya dikirim ke template `templates/companies/detail.html`, yang menghasilkan HTML.

Aturan privasi pengalaman ada di satu tempat, `visibility_sql()` di `queries.py`, dan dipakai oleh semua
halaman yang menampilkan pengalaman. Jadi aturannya pasti sama di mana pun.

### Database dan migrasi (`db.py`)

`schema.sql` selalu berisi bentuk database terbaru dan dipakai saat database dibuat pertama kali.
Database yang sudah berisi data (di laptop atau di website) diperbarui lewat daftar `MIGRATIONS` di
`db.py`. SQLite menyimpan angka `PRAGMA user_version` di dalam file database, dan angka itu mencatat
sudah berapa migrasi yang dijalankan. Saat aplikasi mulai, migrasi yang belum dijalankan dikerjakan
berurutan, jadi data lama tidak hilang.

Tabel **baru** cukup ditambahkan ke `schema.sql` dengan `CREATE TABLE IF NOT EXISTS`. Kalau mengubah
tabel yang **sudah ada**: (1) ubah `schema.sql`, lalu (2) tambahkan satu fungsi migrasi di **akhir**
`MIGRATIONS`, misalnya `add_column_if_missing(db, "users", "kolom_baru", "TEXT")`. Migrasi yang sudah
masuk Git jangan diubah lagi, karena database orang lain mungkin sudah menjalankannya.

### Pencarian forum (FTS5)

Pencarian forum memakai FTS5, fitur pencarian teks penuh bawaan SQLite. Tabel `threads_fts` menyimpan
indeks kata dari judul dan isi thread, dan tiga *trigger* di `schema.sql` memperbaruinya setiap kali
thread dibuat, diubah, atau dihapus. Setiap kata yang diketik harus ada dan boleh berupa awalan, jadi
"tokop wawan" menemukan "Persiapan wawancara Tokopedia". Cara ini lebih cepat daripada
`LIKE '%...%'`, yang harus membaca seluruh isi tabel.

### Chat pribadi (`blueprints/messages.py`)

Setiap pasangan pengguna punya satu percakapan (tabel `conversations`). Pesan baru muncul tanpa memuat
ulang halaman: `chat.js` bertanya ke server setiap 4 detik (*polling*), dan berhenti saat tab tidak
dibuka. Cara ini sengaja dipilih supaya tetap sederhana dan sepenuhnya Python, tanpa server WebSocket
terpisah.

### Simpanan (`blueprints/bookmarks.py`)

Tabel `bookmarks` punya tiga kolom terpisah (`thread_id`, `experience_id`, `person_id`) dengan
`ON DELETE CASCADE`. Akibatnya, kalau thread, pengalaman, atau akun dihapus, simpanannya ikut hilang
tanpa kode tambahan. Hal yang tidak boleh dilihat pengguna (misalnya pengalaman privat) tidak bisa
disimpan dan tidak ditampilkan di halaman Tersimpan.

### Notifikasi email (`email_digest.py`)

Email tidak dikirim satu per satu saat ada balasan, karena mengirim email butuh 1–3 detik dan akan
memperlambat halaman orang yang membalas. Sebagai gantinya, perintah `flask --app run.py
email-notifikasi` dijadwalkan di PythonAnywhere. Untuk setiap pengguna, perintah itu mengumpulkan
balasan, chat, dan keputusan admin yang **belum dibaca** sejak email terakhirnya, lalu mengirim
**satu** email ringkasan. Setiap email punya tautan untuk berhenti berlangganan.

### Dua bahasa (`i18n.py`)

Semua teks ditulis dalam bahasa Indonesia dan dibungkus `_()`, misalnya `{{ _('Perusahaan') }}`. Kalau
pengguna memilih EN, `_()` mencari terjemahannya di `translations_en.py`. Tes `LanguageTest` gagal
kalau ada teks di halaman utama yang belum punya terjemahan.

### CV PDF (`cv.py`)

`/akun/cv` menampilkan pilihan isi CV beserta pratinjaunya. Setiap pilihan berubah, `cv.js` meminta PDF
baru dan menampilkannya di `<iframe>`. CV hanya bisa memuat pengalaman dan isian milik sendiri.

### CSS dan JavaScript

Daftar file ada di `CSS_FILES` dan `JS_FILES` di `app/__init__.py`. Urutan CSS penting karena aturan di
file belakang menimpa file depan, jadi file baru ditambahkan di akhir daftar. Setiap alamat file diberi
`?v=<waktu ubah>`, sehingga browser langsung memakai versi terbaru. Tes `StaticFilesTest` memastikan tidak
ada file yang lupa didaftarkan.

## 10. Keamanan dan privasi

- Kata sandi disimpan sebagai hash, tidak pernah apa adanya.
- Semua query memakai parameter `?`, jadi masukan pengguna tidak bisa mengubah SQL (*SQL injection*).
- Jinja2 meng-*escape* semua teks dari pengguna, jadi HTML atau skrip sisipan tampil sebagai teks.
- Setiap form POST membawa token CSRF.
- Gambar unggahan ditulis ulang dengan Pillow, PDF diperiksa tanda awalnya, dan nama file diganti acak.
- Tautan atur ulang kata sandi berlaku 1 jam dan hanya bisa dipakai sekali. Pesan yang ditampilkan sama
  untuk email terdaftar maupun tidak, supaya daftar pengguna tidak bisa ditebak.
- Ganti kata sandi otomatis mengeluarkan akun dari semua perangkat lain.
- Percobaan masuk dibatasi 5 kali gagal per email atau 20 kali per alamat IP dalam 15 menit.
- File bukti hanya bisa dibuka pemiliknya dan admin. CV hanya untuk pengguna yang masuk.
- Pesan pribadi hanya bisa dibuka dua orang di percakapan itu. Admin hanya melihat pesan yang
  dilaporkan.
- Simpanan bersifat pribadi, dan pemilik thread atau profil tidak diberi tahu.
- Hapus akun menghapus seluruh data pengguna, termasuk file unggahannya di server.
- Gaji sengaja tidak dikumpulkan. Statistik hanya menampilkan angka gabungan dan tidak menghitung
  pengalaman privat.

## 11. Batasan dan ide pengembangan

**Batasan saat ini**

- Dengan akun gratis PythonAnywhere, email ringkasan dikirim sekali sehari, karena tugas terjadwal
  hanya boleh harian.
- Email baru terkirim kalau `MAIL_*` diisi di `instance/config.py`. Tanpa itu, tautan verifikasi hanya
  tampil di layar (mode pengembangan).
- Chat memakai *polling* setiap 4 detik, bukan WebSocket, jadi pesan bisa terlambat beberapa detik.
- Kalender rekrutmen dan fitur ikuti perusahaan masih dalam pengerjaan dan belum tersambung ke
  website.
- Logo adalah merek dagang pemiliknya. Di sini logo dipakai hanya sebagai penanda perusahaan.

**Ide pengembangan**

- Kalender rekrutmen: kapan biasanya pendaftaran magang di tiap perusahaan dibuka.
- Ikuti perusahaan, lalu dapat notifikasi saat ada pengalaman atau diskusi baru tentang perusahaan itu.
- Info lowongan dan tawaran referral dari alumni.
- Isi profil otomatis dari CV PDF.
- Rekomendasi perusahaan berdasarkan kemiripan skill.

## 12. Pengerjaan kelompok dan penggunaan AI

**Riwayat pengerjaan.** Pekerjaan dilakukan bertahap dan bisa dilihat di
[riwayat commit](https://github.com/jamesariana/jejakpacil/commits/main). Setiap fitur dikerjakan di
blueprint dan file tesnya sendiri, sehingga ketiga anggota bisa bekerja bersamaan tanpa saling
menimpa.

**Penggunaan AI.** Sesuai aturan proyek yang mengizinkannya, kami memakai AI (Claude) sebagai alat
bantu. Pembagian perannya:

| Dikerjakan kelompok | Dibantu AI |
| --- | --- |
| Memilih masalah dan menentukan fitur apa yang dibuat, misalnya simpanan dan notifikasi email | Menyusun kerangka awal kode dan menulis kode untuk fitur yang sudah kami tentukan |
| Mencoba setiap fitur langsung di browser (laptop dan HP) dan melaporkan yang terasa janggal | Mencari penyebab bug, misalnya filter Jelajahi yang bertumpuk dan form yang melebar di HP, lalu memperbaikinya |
| Memutuskan saran mana yang diterima, misalnya fitur gaji sengaja tidak dibuat demi privasi | Memberi saran perbaikan tampilan dan fitur yang masih kurang |
| Menjalankan tes, memeriksa perubahan, lalu meng-commit dan mengunggah ke PythonAnywhere sendiri | Menulis tes otomatis dan dokumentasi (README, DEPLOY.md) |

Setiap perubahan kami jalankan dan periksa dulu sebelum di-commit. Setiap anggota mempelajari kode di
bagian yang dipegangnya (lihat tabel anggota di atas), sehingga bisa menjelaskan cara kerjanya di
video demo. Penjelasan "kenapa" di bagian atas setiap file kode juga sengaja ditulis supaya mudah
dipelajari.
