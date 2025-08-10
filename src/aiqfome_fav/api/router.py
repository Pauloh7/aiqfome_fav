from fastapi import Depends
from sqlalchemy.orm import Session
from sqlalchemy.sql import text
from aiqfome_fav.create_connection import get_session_db
from typing import List
from aiqfome_fav.api.schema import ClienteInputOutput, ClienteSearch,ClienteUpdate
from src.aiqfome_fav.dal import crud_cliente
from fastapi import APIRouter,Depends, HTTPException, status
from src.aiqfome_fav.api.security.security import (get_current_user,require_roles,CurrentUser) 
from aiqfome_fav.api.schema import FavoritoAdd, FavoritoOut
from aiqfome_fav.api.services.fakestore import fetch_product
from aiqfome_fav.dal import crud_favoritos as fav_dal

router = APIRouter()


@router.post("/cliente")
async def create_cliente(
    cliente: ClienteInputOutput,
    db_session: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("admin:cliente")),
) -> ClienteInputOutput:
    """
    Rota de criação de cliente
    Args:
        db (Session): A sessão do banco de dados a ser usada para a criação.
        Cliente: Schema do cliente a ser criado.
    Returns:
        ClienteInputOutput: O objeto do schema.cliente criado.
    """

    return crud_cliente.create_cliente(
        db_session,
        cliente.nome,
        cliente.email,
        cliente.api_key,

    )


@router.post("/cliente_list", response_model=List[ClienteInputOutput])
async def list_clientes(
    cliente: ClienteSearch, db_session: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("user:cliente")),
) -> List[ClienteInputOutput]:
    """
    Rota que lista Clientes do banco de dados tendo como opção buscar pelo nome
    Args:
        db (Session): A sessão do banco de dados a ser usada para a busca.
        nome (str): Nome do cliente a ser buscado.
    Returns:
        list[ClienteInputOutput]: Uma lista de clientes no formato schema.cliente procurados no banco.
    """

    return crud_cliente.list_clientes(db_session, cliente.nome)


@router.delete("/cliente/{email:path}")
async def delete_cliente(
    documento: str,
    db_session: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("admin:cliente")),
) -> dict:
    """
    Rota que deleta um cliente existente no banco
    Args:
        db (Session): A sessão do banco de dados a ser usada para a deleção.
        documento (str): O documento do cliente a ser deletado.
    Returns:
        ClienteInputOutput: O objeto cliente deletado no formato schema.ClienteInputOutput.
    """

    return crud_cliente.delete_cliente(db_session, documento)


@router.patch("/cliente/{email:path}")
async def update_cliente(
    documento: str,
    cliente: ClienteUpdate,
    db_session: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("user:cliente")),
) -> ClienteInputOutput:
    """
    Atualiza um cliente existente no banco de dados.
    Args:
        db (Session): A sessão do banco de dados a ser usada para a atualização.
        documento (str): O documento do cliente a ser atualizado.
        cliente_update (schema.ClienteUpdate): Input com os dados solicitados para atualização.
    Returns:
        ClienteInputOutput: O objeto cliente atualizado.
    """

    return crud_cliente.update_cliente(db_session, documento, cliente)


@router.get("/cliente/{email:path}")
async def search_email(
    documento: str,
    db_session: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("user:cliente")),
) -> ClienteInputOutput:
    """
    Busca clientes pelo CPF ou CNPJ.
    Args:
        db (Session): A sessão do banco de dados a ser usada para a busca.
        documento (str): documento usado para busca.
    Returns:
        ClienteInputOutput: O objeto cliente buscado no formato schema.ClienteInputOutput.
    Raises:
        ClienteNotFoundError: Se nenhum cliente for encontrado.
        DocumentoInvalidError: Se o documento for invalido.
    """
    return crud_cliente.search_email(db_session, documento)

@router.get("/favoritos", response_model=list[FavoritoOut])
async def list_favoritos(
    db: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("user:cliente")),
):
    return fav_dal.list_by_client(db, _user.id)

@router.post("/favoritos", response_model=FavoritoOut, status_code=201,)
async def add_favorito(
    body: FavoritoAdd,
    db: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("user:cliente")),
):
    # evitar duplicado
    if fav_dal.get_by_client_and_product(db, _user.id, body.product_id):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Produto já está na lista de favoritos")

    # valida na API externa
    product = await fetch_product(body.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado na fonte externa")

    return fav_dal.create_from_product(db, _user.id, product)

@router.delete("favoritos/{product_id}", status_code=204,)
async def remove_favorito(
    product_id: int,
    db: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("user:cliente")),
):
    ok = fav_dal.delete_by_client_and_product(db, _user.id, product_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Favorito não encontrado")