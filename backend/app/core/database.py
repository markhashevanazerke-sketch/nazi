from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """SQLAlchemy 2 негізгі базалық класы."""


def get_db() -> Generator[Session, None, None]:
    """Сұраныс аясында дерекқор сессиясын береді және соңында жабады."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
