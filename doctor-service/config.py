import os

class Config:
    DB_HOST = os.getenv("DOCTOR_DB_HOST", "localhost")
    DB_PORT = os.getenv("DOCTOR_DB_PORT", "5432")
    DB_NAME = os.getenv("DOCTOR_DB_NAME", "doctor_db")
    DB_USER = os.getenv("DOCTOR_DB_USER", "doctor_user")
    DB_PASSWORD = os.getenv("DOCTOR_DB_PASSWORD", "doctor_pass")
    DB_URI = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
