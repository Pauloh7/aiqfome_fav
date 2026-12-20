import os
from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


@lru_cache(maxsize=1)
def _fabrica_de_sessoes() -> sessionmaker:
    """Cria o engine uma vez só, na primeira requisição, com a URL de ``DATABASE_URL``.

    Returns:
        sessionmaker: Fábrica de sessões ligada ao banco.
    """

    engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)
    return sessionmaker(bind=engine, autocommit=False, autoflush=False)


def get_session_db() -> Generator[Session, None, None]:
    """Abre uma sessão do banco por requisição e a fecha no fim.

    Yields:
        Session: Sessão do banco.
    """

    session = _fabrica_de_sessoes()()
    try:
        yield session
    finally:
        session.close()
