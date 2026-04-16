"""
app/database.py
───────────────
SQLAlchemy engine + session factory.
All database dependencies (get_db) are imported from here.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

# Connection pool tuned for FastAPI async workloads
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,       # Test connections before use
    pool_size=10,
    max_overflow=20,
    echo=False,               # Set True to log all SQL statements
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Shared declarative base for all ORM models."""
    pass


def get_db():
    """FastAPI dependency: yields a DB session and ensures cleanup."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
