import os
from dotenv import load_dotenv
load_dotenv()
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL")

# Improved database selection logic
if not DATABASE_URL or "[YOUR-PASSWORD]" in DATABASE_URL:
    DATABASE_URL = "sqlite:///./zuno_v2.db"
    print("WARNING: Using local SQLite database (zuno_v2.db) because DATABASE_URL is not set or still contains placeholder.")
else:
    # Ensure the URL is compatible with SQLAlchemy (Supabase uses postgresql://, but sometimes asyncpg is needed or just postgres://)
    if DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
    print(f"Connected to database: {DATABASE_URL.split('@')[-1]}") # Log host part only for security

engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
