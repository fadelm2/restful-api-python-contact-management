from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import app.config.settings as settings

# MySQL connection string
MYSQL_URL = f"mysql+pymysql://{settings.DB_USER}:{settings.DB_PASS}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
SQLITE_URL = "sqlite:///./contacts.db"

engine = None
try:
    # Try MySQL first
    engine = create_engine(MYSQL_URL, pool_recycle=3600)
    # Test connection
    with engine.connect() as conn:
        pass
    print(f"Database: Successfully connected to MySQL at {settings.DB_HOST}:{settings.DB_PORT}")
except Exception as e:
    print(f"Database: Failed to connect to MySQL ({e}). Falling back to local SQLite.")
    engine = create_engine(SQLITE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
