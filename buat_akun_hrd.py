import getpass

import psycopg2
from werkzeug.security import generate_password_hash

from database import get_db_connection


def main():
    username = input("Username HRD: ").strip()
    nama_lengkap = input("Nama lengkap: ").strip()
    password = getpass.getpass("Password (minimal 12 karakter): ")
    konfirmasi = getpass.getpass("Ulangi password: ")

    if not username or not nama_lengkap:
        raise SystemExit("Username dan nama lengkap wajib diisi.")
    if len(password) < 12:
        raise SystemExit("Password harus memiliki minimal 12 karakter.")
    if password != konfirmasi:
        raise SystemExit("Konfirmasi password tidak cocok.")

    conn = get_db_connection()
    if conn is None:
        raise SystemExit(
            "Tidak dapat terhubung ke database. Periksa DB_HOST, DB_NAME, "
            "DB_USER, DB_PASSWORD, dan DB_PORT."
        )

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO hrd_staff (username, password_hash, nama_lengkap)
                VALUES (%s, %s, %s)
                """,
                (username, generate_password_hash(password), nama_lengkap),
            )
        conn.commit()
        print(f"Akun HRD '{username}' berhasil dibuat.")
    except psycopg2.errors.UniqueViolation:
        conn.rollback()
        raise SystemExit(f"Username '{username}' sudah digunakan.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
