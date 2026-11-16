-- Initial PostgreSQL schema for Screenify.
-- Run this once against a new, empty database.

CREATE TABLE hrd_staff (
    id_hrd SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    nama_lengkap VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE lowongan (
    id_lowongan SERIAL PRIMARY KEY,
    id_hrd INTEGER REFERENCES hrd_staff(id_hrd),
    posisi VARCHAR(100) NOT NULL,
    kriteria_prodi VARCHAR(255) NOT NULL,
    status VARCHAR(20) DEFAULT 'aktif',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE keyword (
    id_keyword SERIAL PRIMARY KEY,
    id_lowongan INTEGER REFERENCES lowongan(id_lowongan),
    kata_kunci VARCHAR(100) NOT NULL
);

CREATE TABLE pelamar (
    id_pelamar SERIAL PRIMARY KEY,
    id_lowongan INTEGER REFERENCES lowongan(id_lowongan),
    nama_pelamar VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    no_telepon VARCHAR(20),
    prodi VARCHAR(100),
    path_file_cv VARCHAR(255) NOT NULL,
    teks_ekstrak TEXT,
    match_score NUMERIC(5,2),
    rekomendasi_ai VARCHAR(20),
    keputusan_hrd VARCHAR(20),
    alamat VARCHAR(500),
    tempat_lahir VARCHAR(100),
    tanggal_lahir VARCHAR(50),
    jenis_kelamin VARCHAR(20),
    usia VARCHAR(10),
    nik VARCHAR(20),
    npwp VARCHAR(25),
    pendidikan VARCHAR(100),
    asal_sekolah VARCHAR(200),
    jurusan VARCHAR(200),
    kebutuhan VARCHAR(200),
    referensi VARCHAR(200),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE keyword_match (
    id_match SERIAL PRIMARY KEY,
    id_pelamar INTEGER REFERENCES pelamar(id_pelamar),
    id_keyword INTEGER REFERENCES keyword(id_keyword),
    ditemukan BOOLEAN NOT NULL
);
