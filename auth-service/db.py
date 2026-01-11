from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from config import Config

# Create database engine
engine = create_engine(
    Config.SQLALCHEMY_DATABASE_URI,  # ✅ GANTI DARI DB_URI
    pool_pre_ping=True,
    echo=False  # Set True untuk debug SQL queries
)

# Create session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

# Create base class for models
Base = declarative_base()


# Dependency function untuk get database session
def get_db():
    """
    Dependency function untuk mendapatkan database session.
    Digunakan di endpoint Flask/FastAPI.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Initialize database tables
def init_db():
    """
    Initialize database tables.
    Call this function saat aplikasi startup.
    """
    # Import semua models di sini agar Base tahu tentang mereka
    from models import User  # Sesuaikan dengan model yang ada
    
    Base.metadata.create_all(bind=engine)