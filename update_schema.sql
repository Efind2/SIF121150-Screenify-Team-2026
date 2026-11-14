-- ============================================
-- Script untuk menambahkan kolom baru pada tabel pelamar
-- ============================================

-- Tambahkan kolom-kolom baru ke tabel pelamar
ALTER TABLE pelamar
ADD COLUMN IF NOT EXISTS alamat VARCHAR(500),
ADD COLUMN IF NOT EXISTS tempat_lahir VARCHAR(100),
ADD COLUMN IF NOT EXISTS tanggal_lahir VARCHAR(50),
ADD COLUMN IF NOT EXISTS jenis_kelamin VARCHAR(20),
ADD COLUMN IF NOT EXISTS usia VARCHAR(10),
ADD COLUMN IF NOT EXISTS nik VARCHAR(20),
ADD COLUMN IF NOT EXISTS npwp VARCHAR(25),
ADD COLUMN IF NOT EXISTS pendidikan VARCHAR(100),
ADD COLUMN IF NOT EXISTS asal_sekolah VARCHAR(200),
ADD COLUMN IF NOT EXISTS jurusan VARCHAR(200),
ADD COLUMN IF NOT EXISTS kebutuhan VARCHAR(200),
ADD COLUMN IF NOT EXISTS referensi VARCHAR(200);

-- Verifikasi kolom sudah ditambahkan
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_name = 'pelamar'
AND column_name IN ('alamat', 'tempat_lahir', 'tanggal_lahir', 'jenis_kelamin', 'usia', 'nik', 'npwp', 'pendidikan', 'asal_sekolah', 'jurusan', 'kebutuhan', 'referensi')
ORDER BY column_name;
