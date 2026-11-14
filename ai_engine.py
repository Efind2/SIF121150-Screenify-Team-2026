import pdfplumber
import re
import os
import joblib
import unicodedata
from database import get_db_connection

# ==========================================
# INISIALISASI MODEL MACHINE LEARNING
# ==========================================
ML_MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model_cv_indonesia_cms.joblib')
try:
    ml_model = joblib.load(ML_MODEL_PATH)
    print("[OK] Model AI (Multi-Class) berhasil dimuat!")
except Exception as e:
    print(f"[WARNING] Gagal memuat model ML (Pastikan file .joblib ada dan dependensi kompatibel): {e}")
    ml_model = None

_AI_ROLE_GROUPS = {
    "it": {
        "Automation Testing", "Blockchain", "Business Analyst", "Data Science",
        "Database", "DevOps Engineer", "DotNet Developer", "ETL Developer",
        "Java Developer", "Network Security Engineer", "Python Developer",
        "SAP Developer", "Testing", "Web Designing",
    },
    "software engineer": {
        "DevOps Engineer", "DotNet Developer", "Java Developer",
        "Python Developer", "Web Designing",
    },
    "software developer": {
        "DotNet Developer", "Java Developer", "Python Developer", "Web Designing",
    },
    "qa engineer": {"Automation Testing", "Testing"},
    "quality assurance": {"Automation Testing", "Testing"},
    "data analyst": {"Business Analyst", "Data Science", "Database", "ETL Developer"},
    "cyber security": {"Network Security Engineer"},
    "cybersecurity": {"Network Security Engineer"},
    "finance": {
        "Accounting", "Accountant", "Finance", "Financial Analyst", "Finance Manager",
        "Treasury", "Auditor", "Tax", "Credit Analyst", "Risk Analyst"
    },
    "accounting": {
        "Accounting", "Accountant", "Finance", "Auditor", "Tax", "Tax Analyst",
        "Accounting Staff", "Finance Staff"
    },
    "marketing": {
        "Marketing", "Marketing Manager", "Digital Marketing", "Brand Manager",
        "SEO Specialist", "Content Marketing", "Social Media Specialist",
        "Sales Marketing", "Market Research", "Public Relations"
    },
    "sales": {
        "Sales", "Sales Executive", "Sales Representative", "Account Executive",
        "Business Development", "Area Sales", "Sales Manager", "Telemarketing",
        "Inside Sales", "Outside Sales"
    },
    "human resources": {
        "Human Resources", "HR", "HRD", "Recruitment", "Talent Acquisition",
        "HR Generalist", "People Development", "Compensation and Benefit",
        "Employee Relations", "Training"
    },
    "hr": {
        "Human Resources", "HR", "HRD", "Recruitment", "Talent Acquisition",
        "HR Generalist", "People Development", "Compensation and Benefit",
        "Employee Relations", "Training"
    },
    "customer service": {
        "Customer Service", "Customer Support", "Call Center", "CS", "Front Office",
        "Guest Service", "Service Representative", "Helpdesk"
    },
    "operations": {
        "Operations", "Operational Manager", "Operations Manager", "Logistics",
        "Warehouse", "Supply Chain", "Procurement", "Administration", "Office Admin"
    },
    "logistics": {
        "Logistics", "Supply Chain", "Warehouse", "Distribution", "Procurement",
        "Warehouse Supervisor", "Inventory Control", "Freight Forwarder", "Shipping"
    },
    "manufacturing": {
        "Manufacturing", "Production", "Production Operator", "Quality Control",
        "Maintenance", "Mechanical Engineer", "Electrical Engineer", "Industrial Engineer"
    },
    "healthcare": {
        "Healthcare", "Nurse", "Doctor", "Medical Assistant", "Pharmacist",
        "Midwife", "Nutritionist", "Clinical Staff", "Hospital Administration"
    },
    "education": {
        "Teacher", "Lecturer", "Tutor", "Education Staff", "School Administrator",
        "Academic", "Counselor", "Researcher", "Trainer"
    },
    "legal": {
        "Legal", "Lawyer", "Legal Staff", "Legal Officer", "Notary", "Paralegal",
        "Contract Administrator", "Compliance"
    },
    "administration": {
        "Administration", "Admin", "Office Administration", "Executive Assistant",
        "Secretary", "Personal Assistant", "General Affairs", "Office Staff"
    },
    "hospitality": {
        "Hospitality", "Hotel", "Front Office", "Housekeeping", "Reservation",
        "Guest Service", "Restaurant Manager", "Food and Beverage", "Chef"
    },
    "engineering": {
        "Mechanical Engineer", "Electrical Engineer", "Civil Engineer",
        "Industrial Engineer", "Architect", "Design Engineer", "Maintenance Engineer"
    },
    "design": {
        "Designer", "Graphic Designer", "UI Designer", "UX Designer",
        "Product Designer", "Interior Designer", "Fashion Designer", "Art Director"
    },
    "research": {
        "Researcher", "Research Analyst", "Market Research", "Data Research",
        "Scientist", "Analyst"
    },
}


def _normalisasi_label_pekerjaan(label):
    label = unicodedata.normalize("NFKD", str(label)).encode("ascii", "ignore").decode("ascii").lower()
    label = re.sub(r"\.net\b", " dotnet ", label)
    label = re.sub(r"[^a-z0-9]+", " ", label)
    kata_umum = {"batch", "junior", "lowongan", "position", "senior", "staff", "vacancy"}
    return " ".join(kata for kata in label.split() if kata not in kata_umum and not kata.isdigit())


def _hitung_match_score(skor_keahlian, skor_ai):
    if skor_ai is None:
        return float(skor_keahlian)
    return round((skor_keahlian + skor_ai) / 2, 2)


def prediksi_kelayakan_cv(teks_cv, kategori_lowongan_hrd):
    """Return probabilitas model untuk kategori lowongan, tanpa menaikkan skor prediksi."""
    if ml_model is None or not teks_cv:
        return None, "Model/Teks Kosong", "tidak_tersedia"
    
    try:
        daftar_profesi = list(ml_model.classes_)
        prediksi_profesi_ai = ml_model.predict([teks_cv])[0]
        probabilitas_semua = ml_model.predict_proba([teks_cv])[0]
        
        if len(daftar_profesi) == 2 and any(str(label) == "1" for label in daftar_profesi):
            indeks_positif = next(idx for idx, label in enumerate(daftar_profesi) if str(label) == "1")
            skor_ml = float(round(probabilitas_semua[indeks_positif] * 100, 2))
            tebakan_ai = "Cocok (IT)" if str(prediksi_profesi_ai) == "1" else "Tidak Cocok"
            return skor_ml, tebakan_ai, "kelas_positif"
        
        indeks_kategori = []
        if kategori_lowongan_hrd:
            label_target = _normalisasi_label_pekerjaan(kategori_lowongan_hrd)
            indeks_kategori = [
                idx for idx, label in enumerate(daftar_profesi)
                if _normalisasi_label_pekerjaan(label) == label_target
            ]
            if not indeks_kategori:
                kategori_grup = _AI_ROLE_GROUPS.get(label_target)
                if kategori_grup:
                    label_grup = {_normalisasi_label_pekerjaan(label) for label in kategori_grup}
                    indeks_kategori = [
                        idx for idx, label in enumerate(daftar_profesi)
                        if _normalisasi_label_pekerjaan(label) in label_grup
                    ]

        if indeks_kategori:
            skor_ml = sum(probabilitas_semua[idx] for idx in indeks_kategori) * 100
            basis_skor = "kategori_posisi"
        else:
            indeks_teratas = max(range(len(probabilitas_semua)), key=lambda idx: probabilitas_semua[idx])
            skor_ml = probabilitas_semua[indeks_teratas] * 100
            basis_skor = "keyakinan_prediksi"

        return float(round(skor_ml, 2)), str(prediksi_profesi_ai), basis_skor
            
    except Exception as e:
        print(f"Error saat prediksi ML: {e}")
        return None, "Error", "tidak_tersedia"

# ==========================================
# FUNGSI PEMROSESAN CV (HYBRID SCORING)
# ==========================================
def baca_pdf(file_path):
    teks_lengkap = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for halaman in pdf.pages:
                teks = halaman.extract_text()
                if teks: teks_lengkap += teks + "\n"
        return teks_lengkap
    except Exception as e:
        return None


_CV_LABELS = (
    r"full\s*name|nama|name|email|alamat|address|domisili|tempat\s+lahir|birth\s*place|born|"
    r"tempat\s*(?:,|/|dan|&)\s*(?:tanggal|tgl\.?)\s*lahir|tempat\s+tanggal\s+lahir|"
    r"tanggal\s+lahir|tgl\.?\s*lahir|birth\s*date|date\s+of\s+birth|dob|"
    r"jenis\s+kelamin|gender|sex|usia|umur|age|nik|npwp|"
    r"pendidikan\s+terakhir|pendidikan|education|asal\s+sekolah(?:\s*/?\s*universitas)?|"
    r"universitas|university|politeknik|institut|sekolah\s+tinggi|akademi|"
    r"jurusan|prodi|program\s+studi|major|field\s+of\s+study|"
    r"kebutuhan|lowongan|jabatan|posisi|position|apply\s+for|melamar|"
    r"referensi|source|info\s+dari|dapat\s+info|"
    r"no\.?\s*(?:hp|telepon|telp)|telepon|telp|handphone|mobile|phone|contact"
)

_POLA_TANGGAL_CV = (
    r"\b(?:0?[1-9]|[12]\d|3[01])\s+"
    r"(?:januari|februari|maret|april|mei|juni|juli|agustus|"
    r"september|oktober|november|desember|"
    r"jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|"
    r"jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|"
    r"oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+\d{4}\b|"
    r"\b(?:0?[1-9]|[12]\d|3[01])[/-](?:0?[1-9]|1[0-2])[/-](?:\d{2}|\d{4})\b"
)


def _ambil_nilai_label_cv(teks, label):
    pola = (
        rf"(?i)(?:^|[\s|;])(?:{label})\s*[:\-]\s*(.*?)"
        rf"(?=\s+(?:{_CV_LABELS})\s*[:\-]|[\s|;]+(?:{_CV_LABELS})\s*[:\-]|$)"
    )
    for baris in teks.splitlines():
        cocok = re.search(pola, baris.strip())
        if cocok:
            nilai = re.sub(r"\s+", " ", cocok.group(1)).strip(" \t|;,-")
            if nilai:
                return nilai
    return None


def ekstrak_identitas(teks_cv):
    """Ekstrak semua data penting dari CV"""
    data = {
        'email': None,
        'telepon': None,
        'nama': None,
        'alamat': None,
        'tempat_lahir': None,
        'tanggal_lahir': None,
        'jenis_kelamin': None,
        'usia': None,
        'nik': None,
        'npwp': None,
        'pendidikan': None,
        'asal_sekolah': None,
        'jurusan': None,
        'kebutuhan': None,
        'referensi': None
    }

    if not teks_cv:
        return data

    # Buat salinan teks dengan preserved case untuk analisis yang lebih baik
    teks_original = teks_cv

    # 1. Ekstrak Email
    pola_email = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    cocok_email = re.search(pola_email, teks_original)
    data['email'] = cocok_email.group(0) if cocok_email else None

    # 2. Ekstrak No. HP / Telepon - berbagai format Indonesia
    telepon_list = []

    # Ekstrak semua pola nomor HP yang mungkin
    # Pattern untuk +62, + 62, 62, 08, dll dengan berbagai separator
    semua_pattern = [
        r'\+\s*62[\s\-]*[0-9][0-9\s\-]{8,14}',           # + 62 xxx atau +62 xxx
        r'\+62[\-\s]*[0-9][0-9\s\-]{8,14}',              # +62-xxx atau +62 xxx
        r'\(\+62\)\s*[0-9][0-9\s\-]{8,14}',              # (+62) xxx
        r'(?<![0-9])62[0-9]{9,12}(?![0-9])',            # 62xxxxxxxxx (tanpa separator)
        r'\b08[0-9][0-9\s\-]{7,11}\b',                  # 08xx-xxxx-xxxx
        r'(?:telepon|telp|hp|no\.?\s*hp|no\.?\s*telp|mobile|handphone|cp|contact|tel\.)\s*:?\s*[\+\(\)0-9\s\-]{10,25}',
    ]

    for pattern in semua_pattern:
        for match in re.finditer(pattern, teks_original, re.IGNORECASE):
            tel = match.group(0)
            # Bersihkan: hapus semua karakter non-angka
            tel_clean = re.sub(r'[^0-9]', '', tel)
            # Validasi panjang (10-14 digit untuk nomor Indonesia)
            if 10 <= len(tel_clean) <= 15:
                # Normalisasi: jika dimulai dengan 62, ubah ke 0
                if tel_clean.startswith('62'):
                    tel_clean = '0' + tel_clean[2:]
                elif tel_clean.startswith('+62'):
                    tel_clean = '0' + tel_clean[3:]
                elif not tel_clean.startswith('0'):
                    # Jika tidak dimulai dengan 0 atau 62, tambahkan 0 di depan
                    if tel_clean.startswith('8') and len(tel_clean) >= 9:
                        tel_clean = '0' + tel_clean
                if tel_clean.startswith('0') and 10 <= len(tel_clean) <= 14:
                    telepon_list.append(tel_clean)

    # Ambil nomor HP yang valid
    if telepon_list:
        # Hapus duplikat
        telepon_list = list(set(telepon_list))
        # Urutkan dari yang terpanjang (biasanya yang lengkap)
        telepon_list.sort(key=len, reverse=True)
        data['telepon'] = telepon_list[0]

    # 3. Ekstrak NIK (16 digit)
    pola_nik = r'\b[1-9][0-9]{15}\b'
    cocok_nik = re.search(pola_nik, teks_original)
    data['nik'] = cocok_nik.group(0) if cocok_nik else None

    # 4. Ekstrak NPWP (format: XX.XXX.XXX.X.XXX.XXX)
    pola_npwp = r'\b\d{2}\.\d{3}\.\d{3}\.\d{1}\.\d{3}\.\d{3}\b'
    cocok_npwp = re.search(pola_npwp, teks_original)
    data['npwp'] = cocok_npwp.group(0) if cocok_npwp else None

    # 5. Ekstrak Tanggal Lahir (berbagai format)
    pola_tanggal = r'(?:tanggal\s+lahir|tgl\.?\s*lahir|birth\s*date|date\s*of\s*birth|dob)\s*:?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})'
    cocok_tanggal = re.search(pola_tanggal, teks_original, re.IGNORECASE)
    if cocok_tanggal:
        data['tanggal_lahir'] = cocok_tanggal.group(1)

    # 6. Ekstrak Tempat Lahir
    pola_tempat = r'(?:tempat\s+lahir|birth\s*place|born\s*:)\s*([A-Za-z\s]+?)(?:,|\n|$)'
    cocok_tempat = re.search(pola_tempat, teks_original, re.IGNORECASE)
    if cocok_tempat:
        data['tempat_lahir'] = cocok_tempat.group(1).strip()

    # 7. Ekstrak Jenis Kelamin
    if re.search(r'\b(laki-laki|laki|laki-2|pria|man|male)\b', teks_original, re.IGNORECASE):
        data['jenis_kelamin'] = 'Laki-laki'
    elif re.search(r'\b(perempuan|wanita|cewek|female|woman)\b', teks_original, re.IGNORECASE):
        data['jenis_kelamin'] = 'Perempuan'

    # 8. Ekstrak Usia
    pola_usia = r'(?:usia|age)\s*:?\s*(\d{1,3})\s*(?:tahun|thn|year|years)?'
    cocok_usia = re.search(pola_usia, teks_original, re.IGNORECASE)
    if cocok_usia:
        data['usia'] = cocok_usia.group(1)

    # 9. Ekstrak Pendidikan
    tingkat_pendidikan = ['doktor', 'magister', 's2', 's1', 'sarjana', 'diploma', 'd3', 'd4', 'smk', 'sma', 'slta', 'ma', 'mts', 'sd']
    for tingkat in tingkat_pendidikan:
        if re.search(rf'\b{tingkat}\b', teks_cv, re.IGNORECASE):
            data['pendidikan'] = tingkat.upper() if tingkat in ['s1', 's2', 'd3', 'd4'] else tingkat.title()
            break

    # 10. Ekstrak Nama (biasanya di baris pertama atau setelah "nama:")
    pola_nama = r'(?:nama\s*:|name\s*:)\s*([A-Za-z\s\.]+)'
    cocok_nama = re.search(pola_nama, teks_original, re.IGNORECASE)
    if cocok_nama:
        data['nama'] = cocok_nama.group(1).strip().title()
    else:
        # Coba ekstrak dari baris pertama yang terlihat seperti nama
        baris = teks_cv.split('\n')
        for line in baris[:5]:
            line_clean = line.strip()
            if len(line_clean) > 3 and len(line_clean) < 50 and not re.search(r'[@:]', line_clean):
                if not any(x in line_clean.lower() for x in ['alamat', 'telp', 'email', 'hp', 'cv', 'resume', 'technical', 'skill', 'education']):
                    data['nama'] = line_clean.title()
                    break

    # 11. Ekstrak Alamat
    pola_alamat = r'(?:alamat|address|domisili)\s*:?\s*(.+?)(?:\n|$)'
    cocok_alamat = re.search(pola_alamat, teks_original, re.IGNORECASE)
    if cocok_alamat:
        data['alamat'] = cocok_alamat.group(1).strip()
    else:
        # Cari alamat umum (mengandung jalan/kota)
        pola_kota = r'(?:jalan|jl\.?|jl)\s+([A-Za-z\s0-9,]+?)(?:,|\n|$)'
        cocok_alamat = re.search(pola_kota, teks_original, re.IGNORECASE)
        if cocok_alamat:
            data['alamat'] = cocok_alamat.group(0).strip()

    # 12. Ekstrak Asal Sekolah/Universitas
    pola_univ = r'(?:universitas|university|universitas|bahasa|politeknik|institut|sekolah\s+tinggi|akademi)\s+([A-Za-z\s\.]+)'
    cocok_univ = re.search(pola_univ, teks_original, re.IGNORECASE)
    if cocok_univ:
        data['asal_sekolah'] = cocok_univ.group(0).strip().title()

    # 13. Ekstrak Jurusan
    # Prioritas 1: Cari pattern eksplisit (prioritas lebih tinggi untuk jurusan, bukan konsentrasi)
    # Cari "Jurusan: XXX" atau "Major: XXX" atau "Program Studi: XXX" atau "Sarjana XXX"
    pola_jurusan_list = [
        r'(?:jurusan|prodi|program\s+studi|major|field\s+of\s+study|stream|specialization)\s*:?\s*([A-Za-z\s\-\&\/\.]+?)(?:,|\n|$)',
    ]

    for pola in pola_jurusan_list:
        cocok_jurusan = re.search(pola, teks_original, re.IGNORECASE)
        if cocok_jurusan:
            hasil = cocok_jurusan.group(1).strip()
            if hasil and len(hasil) > 2 and len(hasil) < 60:
                data['jurusan'] = hasil
                break

    # Prioritas 2: Cari jenjang + nama jurusan (misal "S1 Psikologi", "B.E Computer Science")
    # INI PRIORITAS TINGGI - Cari di section Education/Pendidikan dulu
    if not data['jurusan']:
        # Cari pattern spesifik yang sering muncul
        for pattern, group_idx in [
            # "Sarjana Sistem Informasi" atau "S1 Sistem Informasi"
            (r'\b(S1|S2|S3|Sarjana|Magister|Doktor)\s+(Sistem\s+Informasi|Information\s+System)', 2),
            # "Sarjana XXX" umum
            (r'\b(S1|S2|S3|Sarjana|Magister|Doktor)\s+([A-Za-z][A-Za-z\s\-]+?)(?:\s+-|\s+IPK|,|$|\n)', 2),
            # "Sistem Informasi" standalone
            (r'\b(Sistem\s+Informasi|Information\s+Systems?)', 1),
            # "Bachelor of Information Systems/Technology"
            (r'Bachelor\s+(?:of\s+)?(?:Information\s+(?:Systems?|Technology)|Systems?)\b', 0),
            # "B.E Computer Science and Engineering" - EXACT match
            (r'B\.?\s*E\.?\s+(Computer\s+Science\s+and\s+Engineering)\b', 1),
            # "B.E Electronics and Communication Engineering"
            (r'B\.?\s*E\.?\s+(Electronics\s+and\s+Communication\s+Engineering)\b', 1),
            # "B.E Computer Science" (fallback tanpa "and Engineering")
            (r'B\.?\s*E\.?\s+(Computer\s+Science)\b', 1),
            (r'B\.?\s*Tech\.?\s*(?:in\s+)?([A-Za-z][A-Za-z\s\-]+?)(?:\d|,|$|\n)', 1),
            (r'B\.?\s*Sc\.?\s*(?:in\s+)?([A-Za-z][A-Za-z\s\-]+?)(?:\d|,|$|\n)', 1),
            (r'M\.?\s*Tech\.?\s*(?:in\s+)?([A-Za-z][A-Za-z\s\-]+?)(?:\d|,|$|\n)', 1),
            (r'M\.?\s*Sc\.?\s*(?:in\s+)?([A-Za-z][A-Za-z\s\-]+?)(?:\d|,|$|\n)', 1),
            # "Bachelor of Technology in ..."
            (r'\b(Bachelor\s+of\s+(?:Technology|Science|Engineering|Arts|Commerce))\s+(?:in\s+)?([A-Za-z][A-Za-z\s\-]+?)(?:\d|,|$|\n)', 2),
        ]:
            match = re.search(pattern, teks_original, re.IGNORECASE)
            if match:
                if group_idx == 0:
                    hasil = match.group(0).strip()
                else:
                    hasil = match.group(group_idx).strip()
                # Skip jika mengandung kata yang tidak relevan
                if len(hasil) > 3 and not any(x in hasil.lower() for x in ['university', 'institute', 'school', 'gpa', 'ipk', 'from', 'fakultas', 'faculty', 'bem', 'osis', 'rate', 'univ', 'of', 'the']):
                    data['jurusan'] = hasil.title()
                    break

    # Prioritas 3: Cari di section Pendidikan/Education saja (exclude organisasi)
    if not data['jurusan']:
        # Cari hanya di section pendidikan (biasanya setelah kata PENDIDIKAN/EDUCATION)
        pola_edu_section = r'(?:PENDIDIKAN|EDUCATION|EDUCATION\s+DETAILS)\s*:\s*(.+?)(?:\n\n|\nPENGALAMAN|\nORGAN|\Z)'
        match = re.search(pola_edu_section, teks_original, re.IGNORECASE | re.DOTALL)
        if match:
            section_edu = match.group(1)
            # Cari pattern S1/Sarjana + nama
            for pattern in [
                r'(?:Sarjana|S1)\s+([A-Za-z][A-Za-z\s\-]+?)(?:\s+-|\s+IPK|,|$|\n)',
            ]:
                m = re.search(pattern, section_edu, re.IGNORECASE)
                if m:
                    hasil = m.group(1).strip()
                    if len(hasil) > 3:
                        data['jurusan'] = hasil.title()
                        break

    # Prioritas 3: Cari konsentrasi/hard skill sebagai fallback
    if not data['jurusan']:
        pola_konsentrasi = r'(?:konsentrasi|concentration)\s*:?\s*([A-Za-z\s\-]+?)(?:,|\n|$)'
        match = re.search(pola_konsentrasi, teks_original, re.IGNORECASE)
        if match:
            data['jurusan'] = match.group(1).strip()

    # Prioritas 3: Fallback - cari kata spesifik
    if not data['jurusan']:
        # Daftar jurusan spesifik yang harus exact match
        jurusan_exact = [
            'informatika', 'komputer', 'computer science', 'computer engineering',
            'elektro', 'electrical', 'elektronika',
            'sipil', 'civil',
            'mesin', 'mechanical',
            'industri', 'industrial',
            'manajemen', 'management',
            'akuntansi', 'accounting',
            'ekonomi', 'economics',
            'psikologi', 'psychology',
            'hukum', 'law',
            'kesehatan', 'health',
            'kedokteran', 'medicine',
            'gizi', 'nutrition',
            'keperawatan', 'nursing',
            'farmasi', 'pharmacy',
            'sastra', 'literature',
            'linguistik', 'linguistics',
            'sistem informasi', 'information system',
            'teknik informatika', 'software engineering', 'software',
            'data science', 'data analysis', 'analytics',
            'marketing', 'digital marketing',
            'multimedia', 'design', 'desain',
            'statistika', 'statistics',
            'matematika', 'mathematics',
            'fisika', 'physics',
            'kimia', 'chemistry',
            'biologi', 'biology'
        ]
        teks_lower = teks_cv.lower()
        for jur in jurusan_exact:
            if jur in teks_lower:
                # Validasi: pastikan ini bukan bagian dari kata lain
                idx = teks_lower.find(jur)
                before = teks_lower[max(0, idx-3):idx] if idx > 0 else ''
                after = teks_lower[idx+len(jur):idx+len(jur)+3] if idx + len(jur) < len(teks_lower) else ''
                if not before.strip() and not after.strip():
                    data['jurusan'] = jur.title()
                    break

    # 14. Ekstrak Kebutuhan (lowongan/jabatan yang dilamar)
    pola_lowongan = r'(?:lowongan|jabatan|posisi|position|apply\s+for|melamar)\s*:?\s*([A-Za-z\s\-]+?)(?:,|\n|$)'
    cocok_lowongan = re.search(pola_lowongan, teks_original, re.IGNORECASE)
    if cocok_lowongan:
        data['kebutuhan'] = cocok_lowongan.group(1).strip()

    # 15. Ekstrak Referensi
    pola_referensi = r'(?:referensi|source|info\s+dari|dapat\s+info)\s*:?\s*([A-Za-z\s0-9@\-]+?)(?:\n|$)'
    cocok_referensi = re.search(pola_referensi, teks_original, re.IGNORECASE)
    if cocok_referensi:
        data['referensi'] = cocok_referensi.group(1).strip()

    # Prefer explicit labels and stop at the next labeled field, which may
    # appear on the same extracted PDF line.
    label_fields = {
        'nama': r"full\s*name|nama|name",
        'alamat': r"alamat|address|domisili",
        'tempat_lahir': r"tempat\s+lahir|birth\s*place|born",
        'tanggal_lahir': r"tanggal\s+lahir|tgl\.?\s*lahir|birth\s*date|date\s+of\s+birth|dob",
        'jenis_kelamin': r"jenis\s+kelamin|gender|sex",
        'usia': r"usia|umur|age",
        'nik': r"nik",
        'npwp': r"npwp",
        'pendidikan': r"pendidikan\s+terakhir|pendidikan|education",
        'asal_sekolah': r"asal\s+sekolah(?:\s*/?\s*universitas)?|universitas|university|politeknik|institut|sekolah\s+tinggi|akademi",
        'jurusan': r"jurusan|prodi|program\s+studi|major|field\s+of\s+study",
        'kebutuhan': r"kebutuhan|lowongan|jabatan|posisi|position|apply\s+for|melamar",
        'referensi': r"referensi|source|info\s+dari|dapat\s+info",
    }
    for field, labels in label_fields.items():
        value = _ambil_nilai_label_cv(teks_original, labels)
        if value:
            if field == 'usia':
                match_usia = re.search(r"\d{1,3}", value)
                value = match_usia.group(0) if match_usia else value
            if field == 'tempat_lahir':
                value = re.split(
                    r",\s*(?=\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}\s+[A-Za-z]+\s+\d{4})",
                    value,
                    maxsplit=1
                )[0]
            data[field] = value.title() if field in {'nama', 'tempat_lahir', 'asal_sekolah'} else value

    label_tempat_tanggal = re.search(
        r"(?i)\btempat\s*(?:,|/|dan|&)\s*(?:tanggal|tgl\.?)\s*lahir\s*[:\-]\s*([^\r\n]+)|"
        r"\btempat\s+tanggal\s+lahir\s*[:\-]\s*([^\r\n]+)",
        teks_original
    )
    if label_tempat_tanggal:
        nilai_tempat_tanggal = next(
            (group for group in label_tempat_tanggal.groups() if group is not None),
            ""
        )
        tanggal = re.search(_POLA_TANGGAL_CV, nilai_tempat_tanggal, re.IGNORECASE)
        if tanggal:
            tempat = nilai_tempat_tanggal[:tanggal.start()].strip(" \t,;:-")
            if tempat:
                data['tempat_lahir'] = tempat.title()
            data['tanggal_lahir'] = tanggal.group(0)

    if data['tanggal_lahir']:
        tanggal = re.search(_POLA_TANGGAL_CV, data['tanggal_lahir'], re.IGNORECASE)
        if tanggal:
            tempat = data['tanggal_lahir'][:tanggal.start()].strip(" \t,;:-")
            if tempat and not data['tempat_lahir']:
                data['tempat_lahir'] = tempat.title()
            data['tanggal_lahir'] = tanggal.group(0)

    labeled_phone = _ambil_nilai_label_cv(
        teks_original,
        r"no\.?\s*(?:hp|telepon|telp)|telepon|telp|handphone|mobile|phone|contact"
    )
    if labeled_phone:
        normalized_phone = re.sub(r"\D", "", labeled_phone)
        if normalized_phone.startswith("62"):
            normalized_phone = "0" + normalized_phone[2:]
        if normalized_phone.startswith("0") and 10 <= len(normalized_phone) <= 14:
            data['telepon'] = normalized_phone

    if data['jenis_kelamin']:
        if re.search(r"\b(perempuan|wanita|cewek|female|woman)\b", data['jenis_kelamin'], re.IGNORECASE):
            data['jenis_kelamin'] = 'Perempuan'
        elif re.search(r"\b(laki-laki|laki|laki-2|pria|man|male)\b", data['jenis_kelamin'], re.IGNORECASE):
            data['jenis_kelamin'] = 'Laki-laki'

    return data

def ambil_keyword_dari_db(id_lowongan):
    conn = get_db_connection()
    if not conn: return []
    try:
        cur = conn.cursor()
        cur.execute("SELECT id_keyword, kata_kunci FROM keyword WHERE id_lowongan = %s", (id_lowongan,))
        data = cur.fetchall()
        cur.close()
        conn.close()
        return data
    except: 
        return []

# PARAMETER BARU: 'posisi_lowongan' ditambahkan untuk kebutuhan Machine Learning
def analisis_cv(teks_cv, daftar_keyword, posisi_lowongan=""):
    if not teks_cv: return 0, [], None, "Teks CV kosong", "tidak_tersedia"

    # Convert ke lowercase untuk pencocokan
    teks_lower = teks_cv.lower()

    # --- 1. SKOR RULE-BASED (SISTEM LAMA) ---
    hasil = []
    jumlah_cocok = 0
    total = len(daftar_keyword)
    for id_kw, kata in daftar_keyword:
        if kata.lower() in teks_lower:
            hasil.append({"id_keyword": id_kw, "kata_kunci": kata, "ditemukan": True})
            jumlah_cocok += 1
        else:
            hasil.append({"id_keyword": id_kw, "kata_kunci": kata, "ditemukan": False})

    skor_rule_based = round((jumlah_cocok / total) * 100, 2) if total > 0 else 0

    # --- 2. SKOR MACHINE LEARNING (SISTEM BARU) ---
    skor_ml = None
    tebakan_ai = "Model AI tidak tersedia"
    basis_skor_ai = "tidak_tersedia"
    if posisi_lowongan:
        skor_ml, tebakan_ai, basis_skor_ai = prediksi_kelayakan_cv(teks_cv, posisi_lowongan)
        skor_ai_log = f"{skor_ml}%" if skor_ml is not None else "N/A"
        print(f"[AI INFO] Lowongan: {posisi_lowongan} | Tebakan AI: {tebakan_ai} | Skor ML: {skor_ai_log} | Skor Rule: {skor_rule_based}%")
        
    # Do not let a missing/unmapped AI category turn into a false zero score.
    skor_akhir = (
        (skor_rule_based * 0.5) + (skor_ml * 0.5)
        if skor_ml is not None
        else skor_rule_based
    )

    return round(skor_akhir, 2), hasil, skor_ml, str(tebakan_ai), basis_skor_ai


# ==========================================
# FUNGSI DATABASE (TIDAK ADA PERUBAHAN)
# ==========================================
def simpan_hasil_screening(id_lowongan, nama_pelamar, email, telepon, path_file_cv, teks_ekstrak, match_score, rincian_match, data_cv=None, status_awal=None, skor_ai=None, prediksi_ai=None, basis_skor_ai=None):
    if skor_ai is None or not 0 <= float(skor_ai) <= 100:
        raise ValueError("Skor AI wajib tersedia dan harus berada di antara 0 sampai 100.")

    conn = get_db_connection()
    if not conn: return False
    try:
        cur = conn.cursor()

        # Siapkan data tambahan dengan default '-'
        alamat = data_cv.get('alamat') if data_cv else None
        tempat_lahir = data_cv.get('tempat_lahir') if data_cv else None
        tanggal_lahir = data_cv.get('tanggal_lahir') if data_cv else None
        jenis_kelamin = data_cv.get('jenis_kelamin') if data_cv else None
        usia = data_cv.get('usia') if data_cv else None
        nik = data_cv.get('nik') if data_cv else None
        npwp = data_cv.get('npwp') if data_cv else None
        pendidikan = data_cv.get('pendidikan') if data_cv else None
        asal_sekolah = data_cv.get('asal_sekolah') if data_cv else None
        jurusan = data_cv.get('jurusan') if data_cv else None
        kebutuhan = data_cv.get('kebutuhan') if data_cv else None
        referensi = data_cv.get('referensi') if data_cv else None

        cur.execute("""
            INSERT INTO pelamar (id_lowongan, nama_pelamar, email, no_telepon, path_file_cv, teks_ekstrak, match_score,
                alamat, tempat_lahir, tanggal_lahir, jenis_kelamin, usia, nik, npwp,
                pendidikan, asal_sekolah, jurusan, kebutuhan, referensi, keputusan_hrd)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id_pelamar;
        """, (id_lowongan, nama_pelamar, email, telepon, path_file_cv, teks_ekstrak, match_score,
              alamat, tempat_lahir, tanggal_lahir, jenis_kelamin, usia, nik, npwp,
              pendidikan, asal_sekolah, jurusan, kebutuhan, referensi, status_awal))
        id_pelamar_baru = cur.fetchone()[0]
        
        for detail in rincian_match:
            cur.execute("INSERT INTO keyword_match (id_pelamar, id_keyword, ditemukan) VALUES (%s, %s, %s);", 
                        (id_pelamar_baru, detail['id_keyword'], detail['ditemukan']))
        conn.commit()
        return id_pelamar_baru
    except Exception as e:
        print(f"Gagal menyimpan hasil screening: {e}")
        conn.rollback()
        return False
    finally:
        cur.close()
        conn.close()

def ambil_semua_pelamar(id_lowongan=1):
    conn = get_db_connection()
    if not conn: return []
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT p.id_pelamar, p.nama_pelamar, p.email, p.no_telepon, p.match_score, p.keputusan_hrd,
                   p.alamat, p.tempat_lahir, p.tanggal_lahir, p.jenis_kelamin, p.usia, p.nik, p.npwp,
                   p.pendidikan, p.asal_sekolah, p.jurusan, p.kebutuhan, p.referensi, p.teks_ekstrak, l.posisi,
                   p.path_file_cv,
                   COALESCE((
                       SELECT 100.0 * SUM(CASE WHEN km.ditemukan THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0)
                       FROM keyword_match km
                       WHERE km.id_pelamar = p.id_pelamar
                   ), 0) AS skor_keahlian
            FROM pelamar p
            JOIN lowongan l ON l.id_lowongan = p.id_lowongan
            WHERE p.id_lowongan = %s
            ORDER BY match_score DESC, p.id_pelamar ASC;
        """, (id_lowongan,))

        baris_data = cur.fetchall()
        daftar = []
        for baris in baris_data:
            if baris[5] == "Diskualifikasi Umur":
                skor_ai, prediksi_ai, basis_skor_ai = 0.0, "Tidak dianalisis", "diskualifikasi_umur"
            else:
                skor_ai, prediksi_ai, basis_skor_ai = prediksi_kelayakan_cv(baris[18], baris[19])
            skor_keahlian = round(float(baris[21]), 2) if baris[21] is not None else 0
            match_score = _hitung_match_score(skor_keahlian, skor_ai)
            daftar.append({
                "id": baris[0],
                "nama": baris[1],
                "email": baris[2],
                "telepon": baris[3],
                "skor": match_score,
                "skor_keahlian": skor_keahlian,
                "skor_ai": skor_ai,
                "prediksi_ai": prediksi_ai,
                "basis_skor_ai": basis_skor_ai,
                "posisi": baris[19],
                "status": baris[5] if baris[5] else "Belum Dinilai",
                # Field baru
                "alamat": baris[6],
                "tempat_lahir": baris[7],
                "tanggal_lahir": baris[8],
                "jenis_kelamin": baris[9],
                "usia": baris[10],
                "nik": baris[11],
                "npwp": baris[12],
                "pendidikan": baris[13],
                "asal_sekolah": baris[14],
                "jurusan": baris[15],
                "kebutuhan": baris[16],
                "referensi": baris[17],
                "cv_text": baris[18],
                "cv_path": baris[20]
            })
        daftar.sort(key=lambda pelamar: (-pelamar["skor"], pelamar["id"]))
        cur.close()
        conn.close()
        return daftar
    except Exception as e:
        print(f"Error ambil_semua_pelamar: {e}")
        return []

def ambil_daftar_sesi(id_hrd):
    conn = get_db_connection()
    if not conn: return []
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                l.id_lowongan, 
                l.posisi, 
                COUNT(p.id_pelamar) as total_cv,
                COUNT(CASE WHEN p.keputusan_hrd = 'Lolos' THEN 1 END) as lolos,
                COUNT(CASE WHEN p.keputusan_hrd IN ('Ditolak', 'Diskualifikasi Umur') THEN 1 END) as tolak,
                COUNT(CASE WHEN p.keputusan_hrd IS NULL OR p.keputusan_hrd = '' THEN 1 END) as belum
            FROM lowongan l 
            LEFT JOIN pelamar p ON l.id_lowongan = p.id_lowongan 
            WHERE l.id_hrd = %s 
            GROUP BY l.id_lowongan, l.posisi 
            ORDER BY l.id_lowongan DESC;
        """, (id_hrd,))
        
        baris_data = cur.fetchall()
        daftar = []
        for b in baris_data:
            daftar.append({
                "id": b[0], 
                "posisi": b[1] if b[1] else "Sesi Tanpa Nama", 
                "jumlah_cv": b[2],
                "lolos": b[3],
                "tolak": b[4],
                "belum_dinilai": b[5]
            })
        cur.close()
        conn.close()
        return daftar
    except Exception as e: 
        print(f"Error ambil daftar sesi: {e}")
        return []

def ambil_info_sesi(id_lowongan):
    conn = get_db_connection()
    if not conn: return "Sesi Tidak Diketahui", ""
    try:
        cur = conn.cursor()
        cur.execute("SELECT posisi FROM lowongan WHERE id_lowongan = %s", (id_lowongan,))
        h = cur.fetchone()
        posisi = h[0] if h else "Sesi Tidak Diketahui"
        cur.execute("SELECT kata_kunci FROM keyword WHERE id_lowongan = %s", (id_lowongan,))
        kws = cur.fetchall()
        keywords = ", ".join([k[0] for k in kws])
        cur.close()
        conn.close()
        return posisi, keywords
    except: 
        return "Sesi Tidak Diketahui", ""

def ambil_detail_pelamar(id_pelamar):
    conn = get_db_connection()
    if not conn: return None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT p.id_pelamar, p.nama_pelamar, p.email, p.no_telepon, p.match_score,
                   p.keputusan_hrd, p.path_file_cv, p.id_lowongan, p.teks_ekstrak, l.posisi
            FROM pelamar p
            JOIN lowongan l ON l.id_lowongan = p.id_lowongan
            WHERE p.id_pelamar = %s
        """, (id_pelamar,))
        p = cur.fetchone()
        if not p: return None
        cur.execute("SELECT k.kata_kunci, km.ditemukan FROM keyword_match km JOIN keyword k ON km.id_keyword = k.id_keyword WHERE km.id_pelamar = %s", (id_pelamar,))
        keywords = cur.fetchall()
        nama_file = os.path.basename(p[6]) if p[6] else ""
        jumlah_keyword_cocok = sum(1 for _, ditemukan in keywords if ditemukan)
        skor_keahlian = round(jumlah_keyword_cocok / len(keywords) * 100, 2) if keywords else 0
        if p[5] == "Diskualifikasi Umur":
            skor_ai, prediksi_ai, basis_skor_ai = 0.0, "Tidak dianalisis", "diskualifikasi_umur"
        else:
            skor_ai, prediksi_ai, basis_skor_ai = prediksi_kelayakan_cv(p[8], p[9])
        match_score = _hitung_match_score(skor_keahlian, skor_ai)
        cur.close()
        conn.close()
        return {
            "id": p[0], "nama": p[1], "email": p[2], "telepon": p[3],
            "skor": match_score, "status": p[5] if p[5] else "Belum Dinilai",
            "nama_file": nama_file, "id_lowongan": p[7],
            "skor_keahlian": skor_keahlian,
            "jumlah_keyword_cocok": jumlah_keyword_cocok,
            "skor_ai": skor_ai,
            "prediksi_ai": prediksi_ai,
            "basis_skor_ai": basis_skor_ai,
            "posisi": p[9],
            "rincian_keyword": [
                {"kata": kata, "ditemukan": ditemukan, "persentase": 100 if ditemukan else 0}
                for kata, ditemukan in keywords
            ]
        }
    except: 
        return None

def update_status_pelamar(id_pelamar, status_baru):
    conn = get_db_connection()
    if not conn: return False
    try:
        cur = conn.cursor()
        cur.execute("UPDATE pelamar SET keputusan_hrd = %s WHERE id_pelamar = %s", (status_baru, id_pelamar))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except: 
        return False

def hapus_sesi_lowongan(id_lowongan):
    """Menghapus lowongan beserta seluruh data pelamar & keyword di dalamnya"""
    conn = get_db_connection()
    if not conn: return False
    try:
        cur = conn.cursor()
        cur.execute("""
            DELETE FROM keyword_match
            WHERE id_pelamar IN (SELECT id_pelamar FROM pelamar WHERE id_lowongan = %s)
        """, (id_lowongan,))
        cur.execute("DELETE FROM pelamar WHERE id_lowongan = %s", (id_lowongan,))
        cur.execute("DELETE FROM keyword WHERE id_lowongan = %s", (id_lowongan,))
        cur.execute("DELETE FROM lowongan WHERE id_lowongan = %s", (id_lowongan,))

        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"Gagal menghapus sesi: {e}")
        if conn: conn.rollback()
        return False

def ambil_semua_pelamar_lolos(id_hrd):
    """Ambil semua pelamar yang lolos dari semua sesi milik HRD"""
    conn = get_db_connection()
    if not conn: return []
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT
                p.id_pelamar,
                p.nama_pelamar,
                p.email,
                p.no_telepon,
                p.match_score,
                p.keputusan_hrd,
                p.alamat,
                p.tempat_lahir,
                p.tanggal_lahir,
                p.jenis_kelamin,
                p.usia,
                p.nik,
                p.npwp,
                p.pendidikan,
                p.asal_sekolah,
                p.jurusan,
                p.kebutuhan,
                p.referensi,
                p.teks_ekstrak,
                p.path_file_cv,
                l.posisi as nama_sesi,
                l.id_lowongan
            FROM pelamar p
            JOIN lowongan l ON p.id_lowongan = l.id_lowongan
            WHERE l.id_hrd = %s AND p.keputusan_hrd = 'Lolos'
            ORDER BY p.match_score DESC, p.nama_pelamar ASC;
        """, (id_hrd,))

        baris_data = cur.fetchall()
        daftar = []
        for baris in baris_data:
            daftar.append({
                "id": baris[0],
                "nama": baris[1],
                "email": baris[2],
                "telepon": baris[3],
                "skor": float(baris[4]) if baris[4] else 0.0,
                "status": baris[5],
                "alamat": baris[6],
                "tempat_lahir": baris[7],
                "tanggal_lahir": baris[8],
                "jenis_kelamin": baris[9],
                "usia": baris[10],
                "nik": baris[11],
                "npwp": baris[12],
                "pendidikan": baris[13],
                "asal_sekolah": baris[14],
                "jurusan": baris[15],
                "kebutuhan": baris[16],
                "referensi": baris[17],
                "cv_text": baris[18],
                "cv_path": baris[19],
                "nama_sesi": baris[20],
                "id_lowongan": baris[21]
            })
        cur.close()
        conn.close()
        return daftar
    except Exception as e:
        print(f"Error ambil_semua_pelamar_lolos: {e}")
        return []

def ambil_daftar_sesi_dropdown(id_hrd):
    """Ambil daftar sesi untuk dropdown filter"""
    conn = get_db_connection()
    if not conn: return []
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT id_lowongan, posisi
            FROM lowongan
            WHERE id_hrd = %s
            ORDER BY id_lowongan DESC;
        """, (id_hrd,))

        baris_data = cur.fetchall()
        daftar = [{"id": b[0], "posisi": b[1]} for b in baris_data]
        cur.close()
        conn.close()
        return daftar
    except:
        return []