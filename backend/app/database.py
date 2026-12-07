"""A process-wide SQLAlchemy engine and database session factory."""
from threading import Lock

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import settings


class Database:
    """Thread-safe Singleton holding the application's engine and session factory."""

    _instance = None
    _lock = Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        # __init__ runs on every Database() call, so guard initialization as well.
        with self._lock:
            if getattr(self, "_initialized", False):
                return
            self.engine = create_engine(settings.database_url, pool_pre_ping=True)
            self.SessionLocal = sessionmaker(bind=self.engine, expire_on_commit=False)
            self._initialized = True


database = Database()
# Keep these module-level names for existing imports; they refer to the Singleton's objects.
engine = database.engine
SessionLocal = database.SessionLocal


class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI dependency: open a session, hand it to the endpoint, always close it (uncommitted work is rolled back)."""
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()
