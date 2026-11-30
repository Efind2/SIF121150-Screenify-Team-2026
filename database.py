import os
import psycopg2
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))


def get_db_connection():
    try:
        db_host = os.getenv('DB_HOST', 'localhost')
        db_name = os.getenv('DB_NAME', 'screenify')
        db_user = os.getenv('DB_USER', 'postgres')
        db_password = os.getenv('DB_PASSWORD', '')
        db_port = os.getenv('DB_PORT', '5432')

        default_sslmode = 'require' if db_host not in ('localhost', '127.0.0.1', '::1') else 'disable'
        sslmode = os.getenv('DB_SSLMODE', default_sslmode)
        conn = psycopg2.connect(
            host=db_host,
            database=db_name,
            user=db_user,
            password=db_password,
            port=db_port,
            sslmode=sslmode,
        )
        return conn
    except Exception as e:
        print(f"Koneksi gagal: {e}")
        return None
