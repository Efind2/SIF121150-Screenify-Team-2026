# Screenify

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.0-black?logo=flask)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-336791?logo=postgresql&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Machine%20Learning-F7931E?logo=scikitlearn&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-To%20Be%20Determined-lightgrey)

**Screenify** adalah aplikasi web screening Curriculum Vitae berbasis AI untuk mendukung proses rekrutmen HRD. Sistem membaca CV PDF, mengekstrak identitas dan data penting, mengecek kecocokan kata kunci, menghitung skor hybrid dari aturan rule-based dan model machine learning, serta menyediakan laporan kandidat dan keputusan HRD.

---

## Daftar Isi

- [Identitas Proyek](#identitas-proyek)
- [Latar Belakang dan Tujuan](#latar-belakang-dan-tujuan)
- [Fitur Utama](#fitur-utama)
- [Pratinjau Antarmuka](#pratinjau-antarmuka)
- [Tech Stack dan Arsitektur](#tech-stack-dan-arsitektur)
- [Prasyarat](#prasyarat)
- [Instalasi Lokal](#instalasi-lokal)
- [Konfigurasi Environment](#konfigurasi-environment)
- [Inisialisasi Database](#inisialisasi-database)
- [Akses Demo dan Pengujian](#akses-demo-dan-pengujian)
- [Deployment di Server Kampus](#deployment-di-server-kampus)
- [Dokumentasi API](#dokumentasi-api)
- [Struktur Direktori](#struktur-direktori)
- [Kontribusi](#kontribusi)
- [Lisensi](#lisensi)

---

## Identitas Proyek

| Item | Keterangan |
|---|---|
| Nama aplikasi | Screenify |
| Tipe | AI-Powered Recruitment / CV Screening |
| Backend | Python dan Flask |
| Database | PostgreSQL |
| Pustaka AI/ML | scikit-learn, joblib |
| Pemrosesan dokumen | pdfplumber |
| Penyimpanan CV | Sistem file lokal pada folder `uploads/` |
| Environment deployment | Portainer, environment `[53] AST-RSC-ALL-DOCKER` |
| Repository contoh | `<kode-mata-kuliah>-screenify-<tim-atau-individu>-2026` |
| CI/CD | GitHub Actions → GitHub Container Registry |

### Pengembang

Tambahkan nama, NIM, dan tanggung jawab anggota tim sebelum submission:

| Nama | NIM | Peran dan Tanggung Jawab |
|---|---|---|
| `<Nama mahasiswa 1>` | `<NIM>` | `<Backend / deployment / fitur>` |
| `<Nama mahasiswa 2>` | `<NIM>` | `<Frontend / AI / database>` |
| `<Nama mahasiswa 3>` | `<NIM>` | `<Testing / dokumentasi / UI>` |

## Latar Belakang dan Tujuan

Proses seleksi CV manual membutuhkan waktu dan rentan menghasilkan penilaian yang tidak konsisten. Screenify dirancang untuk membantu tim HRD melakukan screening awal terhadap banyak kandidat secara lebih terukur.

Tujuan proyek:

- Mempercepat proses ekstraksi data kandidat dari CV PDF.
- Membantu pencocokan CV dengan posisi dan kata kunci rekrutmen.
- Memberikan skor kecocokan gabungan berdasarkan aturan dan model ML.
- Mendukung filter batas usia minimum dan maksimum.
- Menyediakan halaman detail, keputusan HRD, serta ekspor laporan kandidat.

> Skor AI merupakan alat bantu screening dan bukan pengganti penilaian profesional HRD.

## Fitur Utama

- Autentikasi HRD dengan session Flask.
- Dashboard rekrutmen untuk melihat sesi, kandidat, status screening, dan keputusan.
- Upload batch maksimal 50 CV PDF dalam satu sesi.
- Ekstraksi teks PDF menggunakan `pdfplumber`.
- Ekstraksi identitas seperti nama, email, telepon, usia, pendidikan, jurusan, NIK, NPWP, dan data pendukung.
- Batas usia kandidat pada proses screening.
- Hybrid scoring dari pencocokan kata kunci dan skor prediksi ML.
- Diskualifikasi umur otomatis jika usia tidak berada dalam rentang.
- Review detail CV dan perubahan keputusan HRD.
- Ekspor CSV untuk satu sesi atau seluruh kandidat yang lolos.
- Penyimpanan CV lokal pada folder `uploads/`.

## Pratinjau Antarmuka

### Halaman Login

Halaman gerbang akses untuk staf HRD.

![Halaman login Screenify](docs/screenshots/login.png)

### Dashboard Rekrutmen

Dashboard menampilkan statistik sesi, pelamar, kandidat terscreening, kandidat yang perlu ditinjau, serta formulir pembuatan sesi baru.

![Dashboard rekrutmen Screenify](docs/screenshots/dashboard.png)

## Tech Stack dan Arsitektur

### Teknologi

| Lapisan | Teknologi |
|---|---|
| Bahasa | Python 3.11 |
| Framework web | Flask 3.1.0 |
| Database | PostgreSQL melalui `psycopg2` |
| ML inference | scikit-learn 1.6.1 dan joblib |
| Pemrosesan PDF | pdfplumber |
| Penyimpanan file | Sistem file lokal |
| Server produksi | Gunicorn |
| Frontend | Jinja2, HTML, Tailwind CSS, CSS, Font Awesome |
| Container | Docker |
| Deployment | Portainer Repository Stack pada server kampus |

### Alur Arsitektur

```mermaid
flowchart LR
    A[Browser HRD] --> B[Reverse Proxy / Port Assigned]
    B --> C[Screenify Container]
    C --> D[Flask & Session Auth]
    D --> E{Upload CV PDF}
    E --> F[pdfplumber]
    F --> G[Ekstraksi Identitas]
    G --> H[Rule-Based Matching]
    G --> I[Model joblib/scikit-learn]
    H --> J[Hybrid Match Score]
    I --> J
    J --> K[(Database PostgreSQL Terbagi)]
    E --> L[Volume uploads]
```

Database PostgreSQL berada sebagai layanan bersama kampus. Jangan menambahkan service `postgres`, `mysql`, atau `mariadb` ke Docker Compose project.

## Prasyarat

Untuk menjalankan secara lokal:

- Python 3.11
- PostgreSQL 14 atau lebih baru
- Git
- `pip` dan virtual environment
- Docker dan Docker Compose

Untuk deployment kampus:

- Akun SINF Gate aktif untuk mahasiswa (`NIM`) atau dosen (`NIP`)
- Akses ke Portainer melalui `https://portainer.sinflab.my.id`
- Repository GitHub dan GitHub Actions yang berhasil membuat package
- Kredensial database bersama dari laboratorium melalui Passbolt
- Port eksternal yang sudah dialokasikan

## Instalasi Lokal

### 1. Clone repository

```bash
git clone <URL_REPOSITORY_ANDA>
cd <NAMA_REPOSITORY>
```

### 2. Buat virtual environment

**Windows PowerShell**

```powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

**Linux/macOS**

```bash
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

## Konfigurasi Environment

Salin `.env.example` menjadi `.env`, lalu isi nilai yang sesuai:

| Variabel | Wajib | Keterangan |
|---|---:|---|
| `DB_HOST` | Ya | Host database bersama yang diberikan laboratorium |
| `DB_PORT` | Ya | Port database |
| `DB_NAME` | Ya | Nama database atau schema alokasi project |
| `DB_USER` | Ya | User database project |
| `DB_PASSWORD` | Ya | Password database; jangan commit nilainya |
| `DB_SSLMODE` | Tidak | SSL mode koneksi; default otomatis berdasarkan host, gunakan `disable` hanya untuk PostgreSQL lokal tanpa TLS |
| `SECRET_KEY` | Ya | String acak untuk session Flask |
| `PORT` | Ya | Port container aplikasi, default `8080` |

Contoh format lokal:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=screenify
DB_USER=postgres
DB_PASSWORD=replace-with-local-password
SECRET_KEY=replace-with-random-secret-key
PORT=8080
```

Untuk deployment kampus, seluruh credential rahasia diisi pada **Environment variables Portainer**, bukan pada repository atau Docker Compose.

## Inisialisasi Database

Untuk database lokal:

```bash
psql -U postgres -d screenify -f schema.sql
psql -U postgres -d screenify -f update_schema.sql
```

Untuk server kampus:

1. Minta database dan kredensial melalui administrator laboratorium atau Passbolt.
2. Gunakan hanya database/schema yang dialokasikan untuk project.
3. Jalankan schema yang diperlukan jika akses migrasi telah disetujui.
4. Jangan mengakses database milik project lain.

Masukkan akun HRD awal ke tabel `hrd_staff`. Password sebaiknya disimpan sebagai hash `scrypt:` atau `pbkdf2:` menggunakan `werkzeug.security.generate_password_hash`.

## Menjalankan Aplikasi

### Mode development

```bash
python app.py
```

Buka <http://127.0.0.1:5000/> atau <http://localhost:5000/login>.

### Mode Gunicorn

```bash
gunicorn app:app --bind 0.0.0.0:8080 --workers 1 --threads 8 --timeout 120
```

### Menjalankan dengan Docker

```bash
docker build -t screenify .
docker run --env-file .env -p 8080:8080 screenify
```

Buka <http://localhost:8080/>.

## Akses Demo dan Pengujian

### Akses demo

Isi URL yang diperoleh setelah deployment kampus pada kolom berikut:

- URL aplikasi: `<https://host-atau-ip:port/>`
- Endpoint login: `<https://host-atau-ip:port/login>`

Kredensial demo hanya diberikan oleh tim pengembang atau disimpan di database. Jangan menulis password atau data rahasia pada README.

### Skenario pengujian manual

1. Buka `/login` dan masuk menggunakan akun HRD.
2. Verifikasi dashboard menampilkan sesi dan statistik kandidat.
3. Buat sesi dengan nama posisi, kata kunci, dan batas usia.
4. Unggah satu atau beberapa file PDF dengan total maksimum 50 file.
5. Pastikan PDF yang gagal dibaca dilaporkan sebagai kegagalan.
6. Buka detail sesi dan periksa match score serta prediksi AI.
7. Buka detail CV dan ubah keputusan HRD.
8. Verifikasi kandidat di luar batas umur berstatus **Diskualifikasi Umur**.
9. Ekspor laporan sesi dan kandidat lolos ke CSV.
10. Logout dan pastikan halaman terlindungi tidak dapat diakses tanpa session.

### Checklist pengujian

- Login berhasil dan session terbentuk.
- Login gagal menampilkan pesan kesalahan.
- Upload tanpa PDF menghasilkan HTTP `400`.
- Lebih dari 50 PDF menghasilkan HTTP `400`.
- Rentang umur invalid menghasilkan HTTP `400`.
- Tanpa kata kunci menghasilkan HTTP `400`.
- Database tidak dapat diakses tidak menyebabkan kegagalan yang diam-diam.
- Semua CV gagal diproses menghasilkan HTTP `422`.
- Container dapat restart tanpa kehilangan environment database.

## Deployment di Server Kampus

### Persiapan repository

Gunakan format nama repository:

```text
<kode-mata-kuliah>-<nama-aplikasi>-<team/individual>-2026
```

Contoh: `SIF121150-screenify-team-2026`. Nama stack Portainer harus sesuai nama repository GitHub.

Pastikan repository berisi:

- `README.md`
- `Dockerfile`
- `docker-compose.yml`
- `.env.example`
- `.github/workflows/docker-package.yml`
- GitHub Actions yang menghasilkan Docker package/image
- Schema database yang diperlukan

Untuk package GHCR yang private, konfigurasi akses registry GHCR di Portainer menggunakan Personal Access Token (PAT) dengan izin membaca package. Jika package dibuat public, Portainer dapat menarik image tanpa autentikasi registry.

### Docker Compose

Docker Compose tidak boleh berisi service database. Repository sudah menyediakan
[`docker-compose.yml`](docker-compose.yml) yang menggunakan image GHCR dari GitHub Actions dan menyimpan
CV pada named volume `screenify_uploads`.

Port diterima dari `PORT_ALOKASI`, sedangkan kredensial database dan `SECRET_KEY`
diisi sebagai environment variable Portainer. Jangan hard-code password atau credential.

### Aktivasi dan login Portainer

1. Aktifkan akun SINF Gate menggunakan NIM mahasiswa atau NIP dosen melalui OTP email.
2. Buka `https://portainer.sinflab.my.id`.
3. Masuk dengan akun SINF Gate.
4. Pilih environment `[53] AST-RSC-ALL-Docker` atau nilai environment yang persis ditetapkan guide kampus.
5. Pastikan akses Docker Engine tersedia.

### Deploy melalui Portainer

1. Buka **Stacks** → **Add stack**.
2. Pilih metode **Repository**.
3. Isi nama stack sesuai nama repository GitHub.
4. Masukkan URL repository dan branch, misalnya `main`.
5. Isi Compose path yang benar, misalnya `docker-compose.yml`.
6. Untuk repository private, isi credential repository/PAT sesuai prosedur laboratorium.
7. Isi environment variables:
   - `DB_HOST`
   - `DB_PORT`
   - `DB_NAME`
   - `DB_USER`
   - `DB_PASSWORD`
   - `SECRET_KEY`
   - `PORT_ALOKASI`
   - `DB_SSLMODE` hanya jika administrator meminta nilai tertentu; jika tidak diisi, Compose memakai `require` untuk Shared Database kampus.
8. Klik **Deploy the stack**.

Jika deploy gagal maksimal lima kali, catat log container dan Compose error, lalu hubungi laboratorium/asisten.

### Pengiriman environment

Kirim file `.env` berisi credential kepada `labsifst@gmail.com` sesuai format guide kampus:

```text
Subject: [NAMA-REPOSITORY] - Env File - Project
```

Contoh: `[SIF121150-screenify-team-2026] - Env File - Project`.

Jangan lampirkan credential melalui issue, pull request, atau README publik.

### Verifikasi deployment

Periksa hal berikut setelah stack berjalan:

- Container memiliki status `running`.
- Tidak ada error koneksi database pada log.
- Aplikasi dapat dibuka melalui port yang dialokasikan.
- Login dan screening dasar dapat dijalankan.
- Host database adalah database bersama eksternal, bukan container lokal.
- Tidak ada database milik project lain yang diakses.
- Stack tidak menggunakan port yang konflik.

## Dokumentasi API

Seluruh route pengelolaan data kandidat memerlukan session HRD.

| Method | Route | Fungsi |
|---|---|---|
| `GET` | `/` | Redirect ke halaman login |
| `GET`, `POST` | `/login` | Login HRD |
| `GET` | `/logout` | Menghapus session |
| `GET` | `/dashboard` | Dashboard sesi rekrutmen |
| `GET` | `/laporan` | Laporan kandidat lolos |
| `GET` | `/export-lolos` | Unduh kandidat lolos dalam CSV |
| `GET` | `/detail/<id_lowongan>` | Detail kandidat dalam satu sesi |
| `POST` | `/api/upload-cv` | Upload batch CV dan jalankan screening |
| `GET` | `/cv/<id_pelamar>` | Detail satu kandidat |
| `GET` | `/cv-file/<id_pelamar>` | Lihat atau unduh file PDF |
| `POST` | `/update_status/<id_pelamar>` | Perbarui keputusan HRD |
| `GET` | `/hapus_sesi/<id_lowongan>` | Menghapus sesi rekrutmen |
| `GET` | `/export/<id_lowongan>` | Unduh laporan satu sesi dalam CSV |

Endpoint `/api/upload-cv` menerima `multipart/form-data`:

| Field | Tipe | Keterangan |
|---|---|---|
| `file_cv` | File[] | Satu atau banyak PDF; maksimum 50 |
| `nama_sesi` | Text | Nama posisi atau sesi |
| `keywords_hrd` | Text | Kata kunci dipisahkan koma |
| `usia_min` | Text/Number | Batas usia minimum; boleh dikosongkan |
| `usia_max` | Text/Number | Batas usia maksimum; boleh dikosongkan |

Contoh menggunakan `curl`:

```bash
curl -X POST http://localhost:8080/api/upload-cv \
  -H "Cookie: session=<SESSION_COOKIE>" \
  -F "nama_sesi=Staff IT Batch 1" \
  -F "keywords_hrd=Python,SQL,Java,Leadership" \
  -F "usia_min=21" \
  -F "usia_max=35" \
  -F "file_cv=@contoh-cv.pdf"
```

Autentikasi menggunakan cookie session Flask, bukan token API.

## Struktur Direktori

```text
SAD/
├── app.py                  # Route dan alur aplikasi Flask
├── ai_engine.py            # Ekstraksi CV, rule-based score, dan prediksi ML
├── database.py             # Koneksi PostgreSQL
├── buat_akun_hrd.py        # Membuat akun HRD awal
├── model_cv_indonesia_cms.joblib
├── schema.sql              # Schema PostgreSQL awal
├── update_schema.sql       # Migrasi schema
├── requirements.txt        # Dependency Python
├── Dockerfile              # Image aplikasi produksi
├── docker-compose.yml      # Stack Portainer
├── .env.example            # Template environment tanpa credential
├── .github/
│   └── workflows/
│       └── docker-package.yml
├── docs/
│   └── screenshots/        # Screenshot antarmuka README
├── static/
│   ├── css/
│   └── screenifyHrd.avif
├── templates/
│   ├── login.html
│   ├── dashboard.html
│   ├── detail.html
│   ├── cv_detail.html
│   └── laporan.html
└── uploads/                # Named volume menyimpan CV saat runtime
```

## Kontribusi

1. Fork atau buat branch dari repository.
2. Buat branch fitur: `git checkout -b fitur/nama-fitur`.
3. Lakukan perubahan yang terukur.
4. Jalankan pengujian login, upload PDF, screening, dan ekspor laporan.
5. Pastikan tidak ada `.env`, password, PAT, data CV pribadi, atau credential database dalam commit.
6. Periksa Docker build dan Compose sebelum membuka pull request.
7. Buat commit yang jelas dan ajukan pull request.

## Lisensi

Lisensi proyek belum ditentukan dalam repository ini. Gunakan, distribusikan, atau ubah proyek setelah memperoleh izin dari pemilik atau penulis proyek sesuai ketentuan kampus dan tim pengembang.
