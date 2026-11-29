import os
import csv
import io
import hmac
import uuid
from flask import Flask, request, jsonify, render_template, session, redirect, url_for, Response, send_file
from google.cloud import storage
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from database import get_db_connection

# ==========================================
# IMPORT SEMUA FUNGSI AI_ENGINE 
# ==========================================
from ai_engine import (
    ambil_keyword_dari_db,
    baca_pdf,
    analisis_cv,
    simpan_hasil_screening,
    ekstrak_identitas,
    ambil_semua_pelamar,
    ambil_daftar_sesi,
    ambil_info_sesi,
    ambil_detail_pelamar,
    update_status_pelamar,
    hapus_sesi_lowongan,
    ambil_semua_pelamar_lolos,
    ambil_daftar_sesi_dropdown
)

app = Flask(__name__)
APP_DIR = os.path.dirname(os.path.abspath(__file__))
app.config['UPLOAD_FOLDER'] = os.path.join(APP_DIR, 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
GCS_BUCKET_NAME = os.getenv('GCS_BUCKET')

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'development-secret-key')
app.secret_key = app.config['SECRET_KEY']


def _save_cv(file):
    safe_filename = secure_filename(file.filename or '')
    if not safe_filename:
        raise ValueError("Nama file PDF tidak valid.")

    stored_filename = f"{uuid.uuid4().hex}_{safe_filename}"
    if GCS_BUCKET_NAME:
        object_name = f"uploads/{stored_filename}"
        blob = storage.Client().bucket(GCS_BUCKET_NAME).blob(object_name)
        file.stream.seek(0)
        blob.upload_from_file(file.stream, content_type='application/pdf')
        return f"gs://{GCS_BUCKET_NAME}/{object_name}"

    file_path = os.path.join(app.config['UPLOAD_FOLDER'], stored_filename)
    file.stream.seek(0)
    file.save(file_path)
    return file_path


def _read_cv_text(path_cv):
    if path_cv and path_cv.startswith('gs://'):
        bucket_and_object = path_cv[5:].split('/', 1)
        if len(bucket_and_object) != 2:
            raise ValueError("Path Cloud Storage CV tidak valid.")
        bucket_name, object_name = bucket_and_object
        data = storage.Client().bucket(bucket_name).blob(object_name).download_as_bytes()
        return baca_pdf(io.BytesIO(data))

    path_pdf = path_cv if os.path.isabs(path_cv) else os.path.join(APP_DIR, path_cv)
    if not os.path.isfile(path_pdf):
        path_pdf = os.path.join(app.config['UPLOAD_FOLDER'], os.path.basename(path_cv or ''))
    if not os.path.isfile(path_pdf):
        legacy_upload_folder = os.path.join(APP_DIR, os.pardir, 'uploads')
        path_pdf = os.path.join(legacy_upload_folder, os.path.basename(path_cv or ''))
    return baca_pdf(path_pdf) if os.path.isfile(path_pdf) else None


def _delete_cv(path_cv):
    if path_cv and path_cv.startswith('gs://'):
        bucket_and_object = path_cv[5:].split('/', 1)
        if len(bucket_and_object) == 2:
            bucket_name, object_name = bucket_and_object
            storage.Client().bucket(bucket_name).blob(object_name).delete()


# ==========================================
# ROUTE 0: REDIRECT ROOT KE LOGIN
# ==========================================
@app.route('/')
def root():
    return redirect(url_for('login'))

# ==========================================
# ROUTE 1: GERBANG LOGIN
# ==========================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    pesan_error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        if conn is None:
            pesan_error = "Database tidak dapat diakses. Periksa konfigurasi dan layanan database."
        else:
            cur = conn.cursor()
            try:
                cur.execute(
                    "SELECT id_hrd, nama_lengkap, password_hash FROM hrd_staff WHERE username = %s",
                    (username,)
                )
                hrd = cur.fetchone()

                password_hash = hrd[2] if hrd else None
                password_valid = False
                legacy_password = False
                if password_hash:
                    if password_hash.startswith(("scrypt:", "pbkdf2:")):
                        try:
                            password_valid = check_password_hash(password_hash, password)
                        except (TypeError, ValueError):
                            password_valid = False
                    else:
                        password_valid = hmac.compare_digest(password_hash, password)
                        legacy_password = password_valid

                if hrd and password_valid and legacy_password:
                    cur.execute(
                        "UPDATE hrd_staff SET password_hash = %s WHERE id_hrd = %s AND password_hash = %s",
                        (generate_password_hash(password), hrd[0], password_hash)
                    )
                    conn.commit()
            finally:
                cur.close()
                conn.close()

            if hrd and password_valid:
                session['id_hrd'] = hrd[0]
                session['nama_hrd'] = hrd[1]
                return redirect(url_for('dashboard_page'))
            else:
                pesan_error = "Login Gagal! NIP/Username atau Password salah."

    return render_template('login.html', error=pesan_error)

# ==========================================
# ROUTE 2: LOGOUT
# ==========================================
@app.route('/logout')
def logout():
    session.clear() 
    return redirect(url_for('login')) 

# ==========================================
# ROUTE 3: HALAMAN DASHBOARD (MENAMPILKAN KOTAK SESI)
# ==========================================
@app.route('/dashboard')
def dashboard_page():
    if 'id_hrd' not in session:
        return redirect(url_for('login'))

    daftar_kotak = ambil_daftar_sesi(session['id_hrd'])
    return render_template('dashboard.html', nama_hrd=session['nama_hrd'], daftar_sesi=daftar_kotak)

# ==========================================
# ROUTE 3.5: HALAMAN LAPORAN (DAFTAR KANDIDAT LOLOS)
# ==========================================
@app.route('/laporan')
def laporan_page():
    if 'id_hrd' not in session:
        return redirect(url_for('login'))

    daftar_sesi = ambil_daftar_sesi_dropdown(session['id_hrd'])
    daftar_lolos = ambil_semua_pelamar_lolos(session['id_hrd'])

    return render_template('laporan.html',
                           nama_hrd=session['nama_hrd'],
                           daftar_sesi=daftar_sesi,
                           daftar_lolos=daftar_lolos)


def _perbarui_data_export_dari_cv(daftar_pelamar):
    field_cv = (
        'nama', 'alamat', 'tempat_lahir', 'tanggal_lahir', 'jenis_kelamin',
        'usia', 'nik', 'npwp', 'pendidikan', 'asal_sekolah', 'jurusan',
        'kebutuhan', 'telepon', 'referensi'
    )
    for pelamar in daftar_pelamar:
        teks_cv = pelamar.get('cv_text')
        path_cv = pelamar.get('cv_path')

        if path_cv:
            teks_pdf = _read_cv_text(path_cv)
            if teks_pdf and teks_pdf.strip():
                teks_cv = teks_pdf

        if not teks_cv or not teks_cv.strip():
            continue

        hasil_cv = ekstrak_identitas(teks_cv)
        for field in field_cv:
            nilai = hasil_cv.get(field)
            if nilai is not None and str(nilai).strip():
                pelamar[field] = nilai


# ==========================================
# ROUTE 3.6: EXPORT LAPORAN LOLOS
# ==========================================
@app.route('/export-lolos')
def export_lolos():
    if 'id_hrd' not in session: return redirect(url_for('login'))

    # Ambil parameter filter
    filter_sesi = request.args.get('sesi', '')

    # Ambil data lolos
    daftar_lolos = ambil_semua_pelamar_lolos(session['id_hrd'])

    # Filter berdasarkan sesi jika ada
    if filter_sesi:
        daftar_lolos = [p for p in daftar_lolos if str(p['id_lowongan']) == filter_sesi]

    _perbarui_data_export_dari_cv(daftar_lolos)

    nama_file = "Laporan_Kandidat_Lolos.csv"

    si = io.StringIO()
    cw = csv.writer(si, delimiter=';', quoting=csv.QUOTE_ALL)

    cw.writerow([
        'NO', 'NAMA', 'ALAMAT', 'TEMPAT LAHIR', 'TANGGAL LAHIR', 'JENIS KELAMIN',
        'USIA', 'NIK', 'NPWP', 'PENDIDIKAN', 'ASAL SEKOLAH/UNIVERSITAS',
        'JURUSAN', 'KEBUTUHAN', 'NO. HP', 'REFERENSI', 'SESI', 'MATCH SCORE', 'STATUS HRD'
    ])

    for idx, p in enumerate(daftar_lolos, start=1):
        def safe(val, default='-'):
            return str(val).strip() if val and str(val).strip() else default

        cw.writerow([
            idx,
            safe(p.get('nama')),
            safe(p.get('alamat')),
            safe(p.get('tempat_lahir')),
            safe(p.get('tanggal_lahir')),
            safe(p.get('jenis_kelamin')),
            safe(p.get('usia')),
            '\t' + safe(p.get('nik')) if p.get('nik') else '-',
            '\t' + safe(p.get('npwp')) if p.get('npwp') else '-',
            safe(p.get('pendidikan')),
            safe(p.get('asal_sekolah')),
            safe(p.get('jurusan')),
            safe(p.get('kebutuhan')),
            '\t' + safe(p.get('telepon')) if p.get('telepon') else '-',
            safe(p.get('referensi')),
            safe(p.get('nama_sesi')),
            f"{p.get('skor', 0)}%",
            safe(p.get('status'), 'Lolos')
        ])

    output = Response(si.getvalue(), mimetype='text/csv')
    output.headers["Content-Disposition"] = f"attachment; filename={nama_file}"
    output.headers["Content-Type"] = "text/csv; charset=utf-8-sig"
    return output

# ==========================================
# ROUTE 4: HALAMAN DETAIL (TABEL CV + SUMMARIZER)
# ==========================================
@app.route('/detail/<int:id_lowongan>')
def detail_page(id_lowongan):
    if 'id_hrd' not in session:
        return redirect(url_for('login'))

    data_pelamar = ambil_semua_pelamar(id_lowongan)
    posisi, keywords = ambil_info_sesi(id_lowongan)
    top_kandidat = next(
        (
            pelamar for pelamar in data_pelamar
            if pelamar['skor'] > 0
            and pelamar['status'] != 'Diskualifikasi Umur'
        ),
        None
    )
    
    return render_template('detail.html', 
                           nama_hrd=session['nama_hrd'], 
                           daftar_pelamar=data_pelamar, 
                           id_lowongan=id_lowongan,
                           posisi=posisi,
                           keywords=keywords,
                           top_kandidat=top_kandidat)

# ==========================================
# ROUTE 5: API UNTUK BATCH SCREENING
# ==========================================
@app.route('/api/upload-cv', methods=['POST'])
def proses_cv_batch():
    if 'id_hrd' not in session:
        return jsonify({"status": "error", "pesan": "Akses Ditolak."}), 401

    files = request.files.getlist('file_cv')
    if not files or files[0].filename == '':
        return jsonify({"status": "error", "pesan": "Tidak ada file CV yang diunggah!"}), 400

    if len(files) > 50:
        return jsonify({"status": "error", "pesan": f"Batas file terlampaui! Maksimal 50 file PDF. Anda memilih {len(files)} file."}), 400
    
    nama_sesi = request.form.get('nama_sesi', 'Sesi Rekrutmen Baru').strip()
    keywords_input = request.form.get('keywords_hrd', '').strip()
    id_hrd = session['id_hrd']

    usia_min_input = request.form.get('usia_min', '').strip()
    usia_max_input = request.form.get('usia_max', '').strip()
    if bool(usia_min_input) != bool(usia_max_input):
        return jsonify({"status": "error", "pesan": "Isi umur minimum dan maksimum, atau kosongkan keduanya."}), 400

    usia_min = usia_max = None
    if usia_min_input:
        try:
            usia_min = int(usia_min_input)
            usia_max = int(usia_max_input)
        except ValueError:
            return jsonify({"status": "error", "pesan": "Batas umur harus berupa bilangan bulat."}), 400
        if not (0 <= usia_min <= 120 and 0 <= usia_max <= 120):
            return jsonify({"status": "error", "pesan": "Batas umur harus berada di antara 0 dan 120 tahun."}), 400
        if usia_min > usia_max:
            return jsonify({"status": "error", "pesan": "Umur minimum tidak boleh lebih besar dari umur maksimum."}), 400

    daftar_kata = [kata.strip() for kata in keywords_input.split(',') if kata.strip()]
    if not daftar_kata:
        return jsonify({"status": "error", "pesan": "Anda harus memasukkan minimal satu kata kunci kriteria!"}), 400

    conn = get_db_connection()
    if conn is None:
        return jsonify({"status": "error", "pesan": "Database tidak dapat diakses. Periksa konfigurasi dan layanan database."}), 503

    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO lowongan (id_hrd, posisi, kriteria_prodi, status) VALUES (%s, %s, %s, %s) RETURNING id_lowongan", (id_hrd, nama_sesi, 'Semua Jurusan', 'Aktif'))
        id_lowongan_baru = cur.fetchone()[0]

        kriteria_baru = []
        for kata in daftar_kata:
            cur.execute("INSERT INTO keyword (id_lowongan, kata_kunci) VALUES (%s, %s) RETURNING id_keyword", (id_lowongan_baru, kata))
            id_baru = cur.fetchone()[0]
            kriteria_baru.append((id_baru, kata))
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"Gagal membuat sesi screening: {e}")
        return jsonify({"status": "error", "pesan": "Gagal membuat sesi screening di database."}), 500
    finally:
        cur.close()
        conn.close()

    laporan_sukses = []
    laporan_gagal = []

    for file in files:
        if not file.filename.lower().endswith('.pdf'):
            laporan_gagal.append({"file": file.filename, "alasan": "Bukan file PDF"})
            continue
        
        file.stream.seek(0)
        teks_cv = baca_pdf(file.stream)
        if not teks_cv:
            laporan_gagal.append({"file": file.filename, "alasan": "Gagal membaca teks PDF"})
            continue

        data_cv = ekstrak_identitas(teks_cv)
        nama_pelamar = data_cv.get('nama') or file.filename
        email = data_cv['email']
        telepon = data_cv['telepon']

        usia = data_cv.get('usia')
        try:
            usia_terdeteksi = int(usia) if usia is not None else None
        except (TypeError, ValueError):
            usia_terdeteksi = None

        status_awal = None
        if usia_min is not None and usia_terdeteksi is not None and not (usia_min <= usia_terdeteksi <= usia_max):
            skor, rincian = 0, []
            skor_ai = 0.0
            prediksi_ai = "Tidak dianalisis karena diskualifikasi umur"
            basis_skor_ai = "diskualifikasi_umur"
            status_awal = 'Diskualifikasi Umur'
        else:
            skor, rincian, skor_ai, prediksi_ai, basis_skor_ai = analisis_cv(
                teks_cv, kriteria_baru, posisi_lowongan=nama_sesi
            )
            if skor_ai is None:
                laporan_gagal.append({
                    "file": file.filename,
                    "alasan": "Skor AI wajib, tetapi model gagal menghasilkan prediksi."
                })
                continue

        try:
            path_file_cv = _save_cv(file)
        except Exception as e:
            print(f"Gagal menyimpan CV {file.filename}: {e}")
            laporan_gagal.append({
                "file": file.filename,
                "alasan": "Gagal menyimpan file CV ke penyimpanan."
            })
            continue

        id_pelamar = simpan_hasil_screening(
            id_lowongan_baru, nama_pelamar, email, telepon, path_file_cv, teks_cv,
            skor, rincian, data_cv, status_awal=status_awal, skor_ai=skor_ai,
            prediksi_ai=prediksi_ai, basis_skor_ai=basis_skor_ai
        )
        
        if id_pelamar:
            laporan_sukses.append({
                "nama": nama_pelamar, "email": email, "telepon": telepon,
                "skor_persen": skor, "skor_ai": skor_ai
            })
        else:
            try:
                _delete_cv(path_file_cv)
            except Exception as e:
                print(f"Gagal membersihkan file CV yatim {path_file_cv}: {e}")
            laporan_gagal.append({"file": file.filename, "alasan": "Gagal simpan ke database"})

    if not laporan_sukses:
        detail_gagal = "; ".join(
            f"{item['file']}: {item['alasan']}" for item in laporan_gagal
        )
        pesan = "Tidak ada CV yang berhasil discreening."
        if detail_gagal:
            pesan = f"{pesan} {detail_gagal}"
        return jsonify({"status": "error", "pesan": pesan}), 422

    return redirect(url_for('detail_page', id_lowongan=id_lowongan_baru))

# ==========================================
# ROUTE 6: HALAMAN REVIEW SATU CV
# ==========================================
@app.route('/cv/<int:id_pelamar>')
def cv_detail_page(id_pelamar):
    if 'id_hrd' not in session: return redirect(url_for('login'))
    
    pelamar = ambil_detail_pelamar(id_pelamar)
    if not pelamar: return "Data pelamar tidak ditemukan", 404
    if pelamar['status'] == 'Diskualifikasi Umur':
        return redirect(url_for('detail_page', id_lowongan=pelamar['id_lowongan']))
        
    return render_template('cv_detail.html', pelamar=pelamar)

# ==========================================
# ROUTE 7: PENYEDIA FILE PDF UNTUK DITAMPILKAN
# ==========================================
@app.route('/cv-file/<int:id_pelamar>')
def tampilkan_pdf(id_pelamar):
    if 'id_hrd' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    if conn is None:
        return "Database tidak dapat diakses.", 503

    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT p.path_file_cv
            FROM pelamar p
            JOIN lowongan l ON l.id_lowongan = p.id_lowongan
            WHERE p.id_pelamar = %s AND l.id_hrd = %s
            """,
            (id_pelamar, session['id_hrd'])
        )
        row = cur.fetchone()
        cur.close()
    finally:
        conn.close()

    if not row or not row[0]:
        return "File CV tidak ditemukan.", 404

    path_cv = row[0]
    if path_cv.startswith('gs://'):
        try:
            bucket_and_object = path_cv[5:].split('/', 1)
            if len(bucket_and_object) != 2:
                return "Path file CV tidak valid.", 500
            bucket_name, object_name = bucket_and_object
            data = storage.Client().bucket(bucket_name).blob(object_name).download_as_bytes()
            return send_file(
                io.BytesIO(data),
                mimetype='application/pdf',
                download_name=os.path.basename(object_name)
            )
        except Exception as e:
            print(f"Gagal mengambil CV dari Cloud Storage: {e}")
            return "File CV tidak dapat diakses.", 503

    path_pdf = path_cv if os.path.isabs(path_cv) else os.path.join(APP_DIR, path_cv)
    if not os.path.isfile(path_pdf):
        path_pdf = os.path.join(app.config['UPLOAD_FOLDER'], os.path.basename(path_cv))
    if not os.path.isfile(path_pdf):
        legacy_upload_folder = os.path.join(APP_DIR, os.pardir, 'uploads')
        path_pdf = os.path.join(legacy_upload_folder, os.path.basename(path_cv))
    if not os.path.isfile(path_pdf):
        return "File CV tidak ditemukan.", 404
    return send_file(path_pdf, mimetype='application/pdf')

# ==========================================
# ROUTE 8: UPDATE STATUS KEPUTUSAN HRD
# ==========================================
@app.route('/update_status/<int:id_pelamar>', methods=['POST'])
def update_status(id_pelamar):
    if 'id_hrd' not in session: return redirect(url_for('login'))

    keputusan = request.form.get('keputusan')
    update_status_pelamar(id_pelamar, keputusan)
    return redirect(url_for('cv_detail_page', id_pelamar=id_pelamar))

# ==========================================
# ROUTE 9: API UNTUK MENGHAPUS SESI (DELETE)
# ==========================================
@app.route('/hapus_sesi/<int:id_lowongan>')
def hapus_sesi(id_lowongan):
    if 'id_hrd' not in session: return redirect(url_for('login'))
    
    sukses = hapus_sesi_lowongan(id_lowongan)
    
    return redirect(url_for('dashboard_page'))

# ==========================================
# ROUTE 10: UNDUH EXCEL (CSV) - BARU
# ==========================================
@app.route('/export/<int:id_lowongan>')
def export_excel(id_lowongan):
    if 'id_hrd' not in session: return redirect(url_for('login'))

    posisi, _ = ambil_info_sesi(id_lowongan)
    nama_file = f"Laporan_Screenify_{posisi.replace(' ', '_')}.csv"

    daftar_pelamar = ambil_semua_pelamar(id_lowongan)
    _perbarui_data_export_dari_cv(daftar_pelamar)

    def safe(nilai, default='-'):
        if nilai is None or str(nilai).strip() == '':
            return default
        return str(nilai).strip()

    def teks_angka(nilai):
        if nilai is None or str(nilai).strip() == '':
            return '-'
        return '\t' + str(nilai).strip()

    si = io.StringIO()
    cw = csv.writer(si, delimiter=';', quoting=csv.QUOTE_ALL)

    cw.writerow([
        'NO',
        'NAMA',
        'ALAMAT',
        'TEMPAT LAHIR',
        'TANGGAL LAHIR',
        'JENIS KELAMIN',
        'USIA',
        'NIK',
        'NPWP',
        'PENDIDIKAN',
        'ASAL SEKOLAH/UNIVERSITAS',
        'JURUSAN',
        'KEBUTUHAN',
        'NO. HP',
        'REFERENSI',
        'MATCH SCORE',
        'STATUS HRD'
    ])

    for idx, p in enumerate(daftar_pelamar, start=1):
        cw.writerow([
            idx,
            safe(p.get('nama')),
            safe(p.get('alamat')),
            safe(p.get('tempat_lahir')),
            safe(p.get('tanggal_lahir')),
            safe(p.get('jenis_kelamin')),
            safe(p.get('usia')),
            teks_angka(p.get('nik')),
            teks_angka(p.get('npwp')),
            safe(p.get('pendidikan')),
            safe(p.get('asal_sekolah')),
            safe(p.get('jurusan')),
            safe(p.get('kebutuhan')),
            teks_angka(p.get('telepon')),
            safe(p.get('referensi')),
            f"{p.get('skor', 0)}%",
            safe(p.get('status'), 'Belum Dinilai')
        ])

    output = Response(si.getvalue(), mimetype='text/csv')
    output.headers["Content-Disposition"] = f"attachment; filename={nama_file}"
    output.headers["Content-Type"] = "text/csv; charset=utf-8-sig"
    return output

# ==========================================
# MESIN PENGGERAK
# ==========================================
if __name__ == '__main__':
    app.run(debug=True)
