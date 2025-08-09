from typing import Optional, Callable
from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader, APIKeyQuery
from sqlalchemy.orm import Session
from pydantic import BaseModel

from aiqfome_fav.create_connection import get_session_db
from aiqfome_fav.models.cliente import Cliente
from aiqfome_fav.api.security.utils import hash_api_key, constant_time_equals

# aceitar via header OU query
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
api_key_query  = APIKeyQuery(name="api_key", auto_error=False)

class CurrentUser(BaseModel):
    id: int; nome: str; email: str; roles: list[str] = []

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
    candidate = hash_api_key(api_key)
    cliente: Cliente | None = db.query(Cliente).filter(Cliente.api_key_hash == candidate).first()
    if not cliente or not constant_time_equals(cliente.api_key_hash, candidate):
        raise HTTPException(status_code=401, detail="API key inválida.")
    return CurrentUser(id=cliente.id, nome=cliente.nome, email=cliente.email, roles=cliente.roles or [])

def require_roles(*required: str) -> Callable[[CurrentUser], CurrentUser]:
    def _dep(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        have = set(user.roles or []); need = set(required)
        if not need.issubset(have):
            faltando = ", ".join(sorted(need - have))
            raise HTTPException(status_code=403, detail=f"Permissões faltando: {faltando}")
        return user
    return _dep