from sqlalchemy import create_engine
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from typing import Generator
import os


DATABASE_URL = os.getenv("DATABASE_URL")


def get_session_db() -> Generator[Session, None, None]:
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
    )
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
