"""
FastAPI dependencies.

Dependency injection for database sessions, authentication, etc.
"""

from typing import Generator
from sqlalchemy.orm import Session
from .database import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """
    Dependency that provides a database session.

    Yields a session and ensures it's closed after use.
    This is the standard FastAPI + SQLAlchemy pattern.

    Usage in routes:
        @router.get("/users")
        def get_users(db: Session = Depends(get_db)):
            return db.query(User).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
