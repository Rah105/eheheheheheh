import os

class Config:
    DB_HOST = os.getenv("AUTH_DB_HOST", "localhost")
    DB_PORT = os.getenv("AUTH_DB_PORT", "5432")
    DB_NAME = os.getenv("AUTH_DB_NAME", "auth_db")
    DB_USER = os.getenv("AUTH_DB_USER", "auth_user")
    DB_PASSWORD = os.getenv("AUTH_DB_PASSWORD", "auth_pass")
    DB_URI = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
