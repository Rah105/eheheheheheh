import mysql.connector
from mysql.connector import Error
import os

# Mengambil konfigurasi DB dari Environment Variables
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', '')
DB_NAME = os.getenv('DB_NAME', 'digital_wallet_main')

def get_connection():
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        return conn
    except Error as e:
        # Peringatan: Pastikan Anda menjalankan service DB (misalnya dengan Docker atau XAMPP)
        print(f"Database connection error to {DB_HOST}/{DB_NAME}: {e}")
        return None