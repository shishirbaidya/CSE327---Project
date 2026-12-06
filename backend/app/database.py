"""One SQLAlchemy engine for PostgreSQL, and a database session per HTTP request."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI dependency: open a session, hand it to the endpoint, always close it (uncommitted work is rolled back)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
