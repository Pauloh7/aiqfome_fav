from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from aiqfome_fav.api import router as modulo_router
from aiqfome_fav.api.app import app
from aiqfome_fav.create_connection import get_session_db
from aiqfome_fav.dal import crud_favoritos
from aiqfome_fav.models.base import Base
from aiqfome_fav.models.cliente import Cliente

ADMIN = {"X-API-Key": "chave-admin"}
ANA = {"X-API-Key": "chave-ana"}
BRUNO = {"X-API-Key": "chave-bruno"}

PRODUTOS = {
    3: {
        "id": 3,
        "title": "Mens Cotton Jacket",
        "price": 55.99,
        "description": "jaqueta",
        "category": "men's clothing",
        "image": "https://fakestoreapi.com/img/3.png",
        "rating": {"rate": 4.7, "count": 500},
    },
}
"""Produtos da FakeStoreAPI falsa usada nos testes."""


@pytest.fixture
def sessao() -> Iterator[Session]:
    """Banco SQLite em memória com o admin e dois clientes.

    Yields:
        Session: Sessão aberta no banco de teste.
    """

    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    fabrica = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    with fabrica() as s:
        s.add_all(
            [
                Cliente(nome="Admin", email="admin@local.com", api_key="chave-admin",
                        roles=["admin:cliente", "user:cliente"]),
                Cliente(nome="Ana", email="ana@exemplo.com", api_key="chave-ana", roles=["user:cliente"]),
                Cliente(nome="Bruno", email="bruno@exemplo.com", api_key="chave-bruno", roles=["user:cliente"]),
            ]
        )
        s.commit()

    def _sessao() -> Iterator[Session]:
        with fabrica() as s:
            yield s

    app.dependency_overrides[get_session_db] = _sessao
    with fabrica() as s:
        yield s
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def cliente(sessao: Session, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """Cliente da API com o banco de teste e a FakeStoreAPI falsa, sem rede.

    Args:
        sessao (Session): Banco de teste já criado.
        monkeypatch (pytest.MonkeyPatch): Troca as chamadas à FakeStoreAPI.

    Returns:
        TestClient: Cliente da API.
    """

    async def _produto(product_id: int) -> dict | None:
        return PRODUTOS.get(product_id)

    async def _produtos() -> list[dict]:
        return list(PRODUTOS.values())

    monkeypatch.setattr(modulo_router, "fetch_produto", _produto)
    monkeypatch.setattr(crud_favoritos, "list_produtos", _produtos)
    return TestClient(app)
