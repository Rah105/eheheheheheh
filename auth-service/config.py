import os

class Config:
    # Database Configuration
    DB_HOST = os.getenv("AUTH_DB_HOST", "localhost")
    DB_PORT = os.getenv("AUTH_DB_PORT", "5432")
    DB_NAME = os.getenv("AUTH_DB_NAME", "auth_db")
    DB_USER = os.getenv("AUTH_DB_USER", "auth")
    DB_PASSWORD = os.getenv("AUTH_DB_PASSWORD", "auth")
    
    # SQLAlchemy Database URI
    SQLALCHEMY_DATABASE_URI = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Secret Key for JWT
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    
    # JWT Configuration
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRATION_DELTA = 3600  # 1 hour in seconds