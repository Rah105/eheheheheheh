from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

DB_HOST = os.getenv("MR_DB_HOST", "localhost")
DB_PORT = os.getenv("MR_DB_PORT", "5432")
DB_NAME = os.getenv("MR_DB_NAME", "medical_record_db")
DB_USER = os.getenv("MR_DB_USER", "mr_user")
DB_PASSWORD = os.getenv("MR_DB_PASSWORD", "mr_pass")
DB_URI = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DB_URI, pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()
