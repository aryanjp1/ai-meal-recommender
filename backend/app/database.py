"""
Database connection and session management.

This module handles:
- SQLAlchemy engine creation
- Session factory
- Base declarative class for models
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings

# Create database engine
# pool_pre_ping: verify connections are alive before using (real production concern)
# echo: log SQL queries in debug mode (helpful for development)
# connect_args for SQLite: check_same_thread=False allows FastAPI to work properly
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},
    echo=settings.DEBUG
)

# Session factory
# autocommit=False: explicit transaction control (safer)
# autoflush=False: manual flush for better control
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all models
Base = declarative_base()


def get_db():
    """
    Dependency function for FastAPI routes.

    Yields a database session and ensures it's closed after use.
    This is the standard pattern for FastAPI + SQLAlchemy.

    Usage in routes:
        @app.get("/users")
        def get_users(db: Session = Depends(get_db)):
            return db.query(User).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
