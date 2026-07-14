import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# e.g. sqlite:///./monopoly.db (relative to wherever you run uvicorn from)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./monopoly.db")

# check_same_thread=False is needed for SQLite since FastAPI can use the
# same session across threads within a request; SQLAlchemy's session
# handling still keeps access safe for typical request-scoped usage.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI dependency that yields a DB session and closes it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
