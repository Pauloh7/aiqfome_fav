from typing import Optional, Callable
from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader, APIKeyQuery
from sqlalchemy.orm import Session
from pydantic import BaseModel

from aiqfome_fav.create_connection import get_session_db
from aiqfome_fav.models.cliente import Cliente
import uuid

# aceitar via header OU query
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
api_key_query  = APIKeyQuery(name="api_key", auto_error=False)

class CurrentUser(BaseModel):
    nome: str; email: str; roles: list[str] = []

async def _resolve_api_key(
    key1: Optional[str] = Depends(api_key_header),
    key2: Optional[str] = Depends(api_key_query),
) -> str:
    key = key1 or key2
    if not key:
        raise HTTPException(status_code=401, detail="API key ausente (X-API-Key ou api_key).")
    return key

async def get_current_user(
    api_key: str = Depends(_resolve_api_key),
    db: Session = Depends(get_session_db),
) -> CurrentUser:
    candidate = api_key
    cliente: Cliente | None = db.query(Cliente).filter(Cliente.api_key == candidate).first()
    if not cliente:
        raise HTTPException(status_code=401, detail="API key inválida.")
    return CurrentUser(nome=cliente.nome, email=cliente.email, roles=cliente.roles or [])

def require_roles(*required: str) -> Callable[[CurrentUser], CurrentUser]:
    def _dep(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        have = set(user.roles or []); need = set(required)
        if not need.issubset(have):
            faltando = ", ".join(sorted(need - have))
            raise HTTPException(status_code=403, detail=f"Permissões faltando: {faltando}")
        return user
    return _dep


ROLE_ADMIN = "admin:cliente"
"""Role que pode ler e alterar qualquer cliente."""


def exigir_proprio_ou_admin(user: CurrentUser, email: str) -> None:
    """Barra o acesso aos dados de outro cliente, exceto para o admin.

    Args:
        user (CurrentUser): Usuário dono da API key da requisição.
        email (str): E-mail do cliente que a requisição quer ler ou alterar.

    Raises:
        HTTPException: 403 se o e-mail não é o do usuário e ele não é admin.
    """

    if email != user.email and ROLE_ADMIN not in (user.roles or []):
        raise HTTPException(status_code=403, detail="Acesso permitido só aos próprios dados.")