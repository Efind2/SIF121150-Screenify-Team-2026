# Screenify

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.0-black?logo=flask)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-336791?logo=postgresql&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Machine%20Learning-F7931E?logo=scikitlearn&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-To%20Be%20Determined-lightgrey)

**Screenify** adalah aplikasi web screening Curriculum Vitae berbasis AI untuk mendukung proses rekrutmen HRD. Sistem membaca CV PDF, mengekstrak identitas dan data penting, mengecek kecocokan kata kunci, menghitung skor hybrid dari rule-based analysis dan model machine learning, serta menyediakan laporan kandidat dan keputusan HRD.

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
- [Menjalankan Aplikasi](#menjalankan-aplikasi)
- [Akses Demo dan Pengujian](#akses-demo-dan-pengujian)
- [Deployment](#deployment)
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
| Penyimpanan CV | Lokal atau Google Cloud Storage |
| Deployment | Gunicorn, Docker, Render |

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

- **Autentikasi HRD** dengan session Flask.
- **Dashboard rekrutmen** untuk melihat sesi, kandidat, status screening, dan keputusan.
- **Upload batch maksimal 50 CV PDF** dalam satu sesi.
- **Ekstraksi teks PDF** menggunakan `pdfplumber`.
- **Ekstraksi identitas** seperti nama, email, telepon, usia, pendidikan, jurusan, NIK, NPWP, dan data pendukung.
- **Batas usia kandidat** pada proses screening.
- **Hybrid scoring**: gabungan skor pencocokan kata kunci dan skor prediksi ML.
- **Diskualifikasi umur** otomatis jika usia tidak berada dalam rentang.
- **Review detail CV** dan keputusan: lolos, ditolak, atau status HRD lainnya.
- **Ekspor CSV** untuk satu sesi atau seluruh kandidat yang lolos.
- **Penyimpanan CV lokal** atau melalui Google Cloud Storage.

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
| Database | PostgreSQL melalui psycopg2 |
| ML inference | scikit-learn 1.6.1 dan joblib |
| PDF processing | pdfplumber |
| Penyimpanan objek | Google Cloud Storage |
| Server produksi | Gunicorn |
| Frontend | Jinja2, HTML, Tailwind CSS, CSS, Font Awesome |
| Deployment | Docker dan Render |

### Alur Arsitektur

```mermaid
flowchart LR
    A[Browser HRD] --> B[Flask App]
    B --> C[Session & Route Auth]
    C --> D{Upload CV PDF}
    D --> E[pdfplumber]
    E --> F[Ekstraksi Identitas]
    F --> G[Rule-Based Keyword Matching]
    F --> H[Model joblib/scikit-learn]
    G --> I[Hybrid Match Score]
    H --> I
    I --> J[(PostgreSQL)]
    D --> K[CV Storage]
    K -->|Lokal| L[Folder uploads]
    K -->|Cloud| M[Google Cloud Storage]
```

## Prasyarat

- Python **3.11**
- PostgreSQL **14+** direkomendasikan
- `pip` dan `venv`
- Git
- Docker opsional untuk containerisasi
- Akun Google Cloud dengan bucket dan service account hanya jika menggunakan penyimpanan GCS

## Instalasi Lokal

### 1. Clone repository

```bash
git clone <URL_REPOSITORY_ANDA>
cd SAD
```

### 2. Buat dan aktifkan virtual environment

**Windows PowerShell**

```powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
```

**Linux/macOS**

```bash
python3.11 -m venv venv
source venv/bin/activate
```

### 3. Instal dependency

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Siapkan environment dan database

Salin template:

```bash
cp .env.example .env
```

Untuk Windows Command Prompt:

```cmd
copy .env.example .env
```

## Konfigurasi Environment

Konfigurasi utama berada pada file `.env`:

| Variabel | Wajib | Contoh | Keterangan |
|---|---:|---|---|
| `DB_HOST` | Ya | `localhost` | Host PostgreSQL |
| `DB_NAME` | Ya | `screenify` | Nama database |
| `DB_USER` | Ya | `postgres` | User PostgreSQL |
| `DB_PASSWORD` | Ya | `password` | Password database |
| `DB_PORT` | Ya | `5432` | Port PostgreSQL |
| `SECRET_KEY` | Ya | string acak | Secret untuk session Flask |
| `GCS_BUCKET` | Tidak | `nama-bucket` | Nama bucket untuk penyimpanan CV cloud |
| `GOOGLE_APPLICATION_CREDENTIALS` | Tidak | `/path/credentials.json` | Kredensial GCS pada lingkungan non-Cloud |

Contoh `.env`:

```dotenv
DB_HOST=localhost
DB_NAME=screenify
DB_USER=postgres
DB_PASSWORD=your-db-password
DB_PORT=5432
SECRET_KEY=replace-with-a-random-secret-key
GCS_BUCKET=
```

Jika `GCS_BUCKET` dikosongkan atau tidak diatur, CV disimpan ke folder `uploads/`.

## Inisialisasi Database

Buat database PostgreSQL bernama `screenify`, lalu jalankan schema awal:

```bash
psql -U postgres -d screenify -f schema.sql
```

Untuk database lama yang belum memiliki kolom identitas tambahan:

```bash
psql -U postgres -d screenify -f update_schema.sql
```

Masukkan akun HRD awal pada tabel `hrd_staff`. Password dapat disimpan sebagai hash `scrypt:`/`pbkdf2:` melalui `werkzeug.security.generate_password_hash`, atau sebagai string legacy untuk migrasi otomatis saat login. Jangan gunakan password mentah pada environment produksi.

## Menjalankan Aplikasi

### Mode development

```bash
python app.py
```

Aplikasi tersedia di:

- <http://127.0.0.1:5000/>
- <http://localhost:5000/login>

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

URL demo publik bergantung pada deployment dan belum disematkan dalam source code. Gunakan endpoint `/login` pada host yang telah dideploy.

Akun demo tidak tersedia secara otomatis. Buat akun HRD melalui database PostgreSQL atau alur administrasi yang disiapkan untuk deployment.

### Skenario pengujian manual

1. Buka `/login` dan masuk menggunakan akun HRD.
2. Verifikasi dashboard menampilkan sesi dan statistik kandidat.
3. Buat sesi baru dengan nama posisi, kata kunci dipisahkan koma, serta batas usia.
4. Unggah satu atau beberapa file PDF maksimal 50 file.
5. Pastikan PDF yang gagal dibaca dilaporkan sebagai kegagalan.
6. Buka detail sesi dan periksa match score, prediksi AI, serta rincian kandidat.
7. Buka detail satu CV dan ubah keputusan HRD.
8. Verifikasi kandidat di luar batas umur berstatus **Diskualifikasi Umur**.
9. Ekspor laporan sesi dan laporan kandidat lolos ke CSV.
10. Logout dan pastikan halaman terlindungi tidak dapat diakses tanpa session.

### Checklist pengujian API

- Login berhasil dan session terbentuk.
- Login gagal mengembalikan pesan kesalahan.
- Upload tanpa PDF menghasilkan HTTP `400`.
- Lebih dari 50 PDF menghasilkan HTTP `400`.
- Rentang umur tidak lengkap atau invalid menghasilkan HTTP `400`.
- Tanpa kata kunci menghasilkan HTTP `400`.
- Penyimpanan database gagal menghasilkan HTTP `503` atau `500`.
- Semua CV gagal diproses menghasilkan HTTP `422`.

## Deployment

### Render

Konfigurasi [render.yaml](render.yaml) mendefinisikan service web Python:

- Build: `pip install -r requirements.txt`
- Start: `gunicorn app:app --bind 0.0.0.0:$PORT`
- Region: Oregon
- Python: 3.11.9

Langkah umum:

1. Buat PostgreSQL database dan catat informasi koneksi.
2. Buat Web Service dari repository.
3. Pastikan Render membaca `render.yaml`.
4. Isi `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, dan `DB_PORT`.
5. Biarkan `SECRET_KEY` dibuat otomatis.
6. Tambahkan `GCS_BUCKET` jika menggunakan Cloud Storage.
7. Jalankan `schema.sql` terhadap database PostgreSQL.
8. Deploy dan akses `/login`.

### Docker

[Dockerfile](Dockerfile) menggunakan image `python:3.11-slim`, user non-root, satu worker Gunicorn, dan port default `8080`.

Saat deployment container, proses aplikasi perlu akses ke PostgreSQL dan, jika digunakan, kredensial Google Cloud Storage.

## Dokumentasi API

Aplikasi menggunakan route berbasis HTML dan API JSON/redirect. Seluruh route yang mengelola data kandidat memerlukan session HRD.

| Method | Route | Fungsi |
|---|---|---|
| `GET` | `/` | Redirect ke halaman login |
| `GET`, `POST` | `/login` | Login HRD |
| `GET` | `/logout` | Menghapus session dan logout |
| `GET` | `/dashboard` | Dashboard sesi rekrutmen |
| `GET` | `/laporan` | Laporan kandidat lolos |
| `GET` | `/export-lolos` | Unduh kandidat lolos dalam CSV |
| `GET` | `/detail/<id_lowongan>` | Detail kandidat dalam satu sesi |
| `POST` | `/api/upload-cv` | Upload batch CV dan jalankan screening |
| `GET` | `/cv/<id_pelamar>` | Detail satu kandidat |
| `GET` | `/cv-file/<id_pelamar>` | Lihat atau unduh file PDF kandidat |
| `POST` | `/update_status/<id_pelamar>` | Perbarui keputusan HRD |
| `GET` | `/hapus_sesi/<id_lowongan>` | Menghapus sesi rekrutmen |
| `GET` | `/export/<id_lowongan>` | Unduh laporan satu sesi dalam CSV |

### Contoh payload upload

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
curl -X POST http://localhost:5000/api/upload-cv \
  -H "Cookie: session=<SESSION_COOKIE>" \
  -F "nama_sesi=Staff IT Batch 1" \
  -F "keywords_hrd=Python,SQL,Java,Leadership" \
  -F "usia_min=21" \
  -F "usia_max=35" \
  -F "file_cv=@cv_tes1.pdf"
```

Catatan: status autentikasi menggunakan cookie session Flask, bukan token API.

## Struktur Direktori

```text
SAD/
├── app.py                  # Aplikasi Flask, route, dan alur upload
├── ai_engine.py            # Ekstraksi CV, rule-based score, dan prediksi ML
├── database.py             # Koneksi PostgreSQL
├── model_cv_indonesia_cms.joblib
├── schema.sql              # Schema PostgreSQL awal
├── update_schema.sql       # Migrasi kolom identitas tambahan
├── requirements.txt        # Dependency Python
├── Dockerfile
├── render.yaml             # Konfigurasi deployment Render
├── .env.example
├── docs/
│   └── screenshots/        # Pratinjau antarmuka README
├── static/
│   ├── css/
│   └── screenifyHrd.avif
├── templates/
│   ├── login.html
│   ├── dashboard.html
│   ├── detail.html
│   ├── cv_detail.html
│   └── laporan.html
├── uploads/                # Penyimpanan lokal CV
└── dummy_cv_pdfs/          # Contoh data CV untuk pengujian
```

## Kontribusi

Kontribusi dipersilakan untuk perbaikan, pengujian, dan dokumentasi.

1. Fork atau buat branch dari repository.
2. Buat branch fitur: `git checkout -b fitur/nama-fitur`.
3. Lakukan perubahan yang terukur dan hindari menambahkan data rahasia.
4. Jalankan aplikasi dan lakukan pengujian minimal pada alur login dan screening.
5. Jangan memasukkan `.env`, kredensial GCS, password, atau data CV pribadi.
6. Buat commit yang jelas dan ajukan pull request.

## Lisensi

Lisensi proyek belum ditentukan dalam repository ini. Gunakan, distribusikan, atau ubah proyek setelah mendapatkan izin dari pemilik proyek atau penulis. Jika proyek ini merupakan tugas akademik, bagian lisensi dapat diperbarui sesuai ketentuan kampus atau tim pengembang.
