import os
import re
from fpdf import FPDF

os.makedirs('dummy_cv_pdfs', exist_ok=True)

profesi_pilihan = 'Java Developer'
jumlah_cv_target = 10

with open('UpdatedResumeDataSet.csv', 'r', encoding='utf-8', errors='ignore') as f:
    teks_mentah = f.read()

potongan_cv = re.split(re.compile(profesi_pilihan, re.IGNORECASE), teks_mentah)

print(f"Memulai pembuatan PDF untuk {profesi_pilihan}...\n")

cv_dibuat = 0
for i in range(1, len(potongan_cv)):
    if cv_dibuat >= jumlah_cv_target:
        break
        
    teks_kotor = potongan_cv[i][:3500]
    
    teks_bersih = re.sub(r'[^\x00-\x7F]+', ' ', teks_kotor)
    teks_bersih = teks_bersih.replace(';;;', ' ')
    teks_bersih = teks_bersih.replace('"', ' ')
    teks_bersih = re.sub(r'\s+', ' ', teks_bersih).strip()
    
    if len(teks_bersih) < 500:
        continue

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=11)
    
    header = f"Nama: Pelamar {profesi_pilihan} {cv_dibuat + 1}\n"
    header += f"Email: pelamar{cv_dibuat + 1}@gmail.com\n"
    header += f"Telepon: 0812345678{cv_dibuat + 1}\n"
    header += "-" * 50 + "\n\n"
    
    teks_final = header + teks_bersih
    pdf.multi_cell(0, 5, txt=teks_final)
    
    nama_file = f"dummy_cv_pdfs/CV_{profesi_pilihan.replace(' ', '_')}_{cv_dibuat + 1}.pdf"
    pdf.output(nama_file)
    print(f"✅ Berhasil membuat: {nama_file}")
    
    cv_dibuat += 1

print("\n🎉 Selesai! Silakan cek folder 'dummy_cv_pdfs'.")