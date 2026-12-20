from fastapi import Depends
from sqlalchemy.orm import Session
from sqlalchemy.sql import text
from aiqfome_fav.create_connection import get_session_db
from typing import List
from aiqfome_fav.api.schema import ClienteInputOutput, ClienteSearch,ClienteUpdate,FavoritoAdd, FavoritoOut,ProdutoOut
from aiqfome_fav.dal import crud_cliente
from fastapi import APIRouter,Depends, HTTPException, status
from aiqfome_fav.api.security.security import CurrentUser, exigir_proprio_ou_admin, require_roles
from aiqfome_fav.dal import crud_favoritos
from aiqfome_fav.api.exceptions  import FavoritosNotUnique,FavoritosNotFound,DeleteError
from aiqfome_fav.api.services.fakestore import fetch_produto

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
        cliente.roles,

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
    email: str,
    db_session: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("admin:cliente")),
) -> dict:
    """
    Rota que deleta um cliente existente no banco
    Args:
        db (Session): A sessão do banco de dados a ser usada para a deleção.
        email (str): O email do cliente a ser deletado.
    Returns:
        dict: Mensagem de cliente deletado
    """

    return crud_cliente.delete_cliente(db_session, email)


@router.patch("/cliente/{email:path}")
async def update_cliente(
    email: str,
    cliente: ClienteUpdate,
    db_session: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("user:cliente")),
) -> ClienteInputOutput:
    """
    Atualiza um cliente existente no banco de dados.
    Args:
        db (Session): A sessão do banco de dados a ser usada para a atualização.
        email (str): O email do cliente a ser atualizado.
        cliente_update (schema.ClienteUpdate): Input com os dados solicitados para atualização.
    Returns:
        ClienteInputOutput: O objeto cliente atualizado.
    Raises:
        HTTPException: 403 se o usuário não é o cliente nem admin.
    """

    exigir_proprio_ou_admin(_user, email)
    return crud_cliente.update_cliente(db_session, email, cliente)


@router.get("/cliente/{email:path}")
async def search_email(
    email: str,
    db_session: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("user:cliente")),
) -> ClienteInputOutput:
    """
    Busca clientes por email.
    Args:
        db (Session): A sessão do banco de dados a ser usada para a busca.
        email (str): email usado para busca.
    Returns:
        ClienteInputOutput: O objeto cliente buscado no formato schema.ClienteInputOutput.
    Raises:
        ClienteNotFoundError: Se nenhum cliente for encontrado.
        DatabaseError: Se o email for invalido.
        HTTPException: 403 se o usuário não é o cliente nem admin.
    """
    exigir_proprio_ou_admin(_user, email)
    return crud_cliente.search_email(db_session, email)

@router.get("/favoritos", response_model=list[FavoritoOut])
async def list_favoritos(
    db: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("user:cliente")),
)->list[FavoritoOut]:
    """
    Lista favoritos pelo cliente
    Args:
        db (Session): A sessão do banco de dados a ser usada para a busca.
        _user: Usuario que fez a requisição
    Returns:
        FavoritoOut: O objeto favorito buscado no formato schema.FavoritoOut.
    """
    return crud_favoritos.list_by_cliente(db, _user.email)


@router.get("/favoritos/produtos", response_model=list[ProdutoOut])
async def list_produtos(
    db: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("user:cliente")),
)->list[ProdutoOut]:
    """
    Lista produtos que podem ser colocados como favoritos
    Args:
        db (Session): A sessão do banco de dados a ser usada para a busca.
        _user: Usuario que fez a requisição
    Returns:
        ProdutoOut: O objeto produto buscado no formato schema.ProdutoOut.
    """ 
    return await crud_favoritos.list_produto()

@router.post("/favoritos", response_model=FavoritoOut, status_code=201,)
async def add_favorito(
    body: FavoritoAdd,
    db: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("user:cliente")),
)->FavoritoOut:
    """
    Adiciona favorito a cliente pelo email
    Args:
        db (Session): A sessão do banco de dados a ser usada para a busca.
        _user: Usuario que fez a requisição
        body: parametros id do produto a ser adicionado e email do cliente
    Returns:
        FavoritoOut: O objeto favorito buscado no formato schema.FavoritoOut.
    Raises:
        HTTPException: 403 se o e-mail não é o do usuário e ele não é admin.
        FavoritosNotFound: Se o produto não existe na FakeStoreAPI.
    """
    exigir_proprio_ou_admin(_user, body.email)
    product = await fetch_produto(body.product_id)
    if not product:
        raise FavoritosNotFound()
    rating = product.get("rating") or {}
    return crud_favoritos.create_from_produto(db, body.email,product,rating)

@router.delete("/favoritos/{product_id}", status_code=204,)
async def remove_favorito(
    product_id: int,
    db: Session = Depends(get_session_db),
    _user: CurrentUser = Depends(require_roles("user:cliente")),
):
    """
    Deleta favorito do cliente que fez a requisição
    Args:
        db (Session): A sessão do banco de dados a ser usada para a busca.
        _user: Usuario que fez a requisição
        product_id: id do produto a ser retirado dos favoritos.
    """ 
    return crud_favoritos.delete_by_cliente_and_produto(db, _user.email, product_id)
        