from sqlalchemy.orm import Session
from sqlalchemy import select, delete
from aiqfome_fav.models.favoritos import Favoritos
from aiqfome_fav.api.exceptions  import FavoritosNotUnique,FavoritosNotFound,DeleteError
from aiqfome_fav.api.services.fakestore import fetch_produto,list_produtos
from typing import Any

def get_by_cliente_and_produto(db: Session, cliente_email: int, product_id: int) -> Favoritos | None:
    """
    Consulta favoritos a partir do email do cliente e id do produto
    Args:
        db (Session): A sessão do banco de dados a ser usada para a deleção.
        cliente_email (str): O email do cliente a ser consultado.
    Returns:
        Favoritos: O objeto favoritos encontrado.
    """
    return db.execute(
        select(Favoritos).where(Favoritos.cliente_email == cliente_email, Favoritos.product_id == product_id)
    ).scalar_one_or_none()

def list_by_cliente(db: Session, cliente_email: int) -> list[Favoritos]:
    """
    Lista favoritos pelo cliente.
    Args:
        db (Session): A sessão do banco de dados a ser usada para a deleção.
        cliente_email (str): O email do cliente a ser consultado.
    Returns:
        list[Favoritos]: A lista de objetos favoritos encontrados.
    """
    return db.execute(
        select(Favoritos).where(Favoritos.cliente_email == cliente_email)
    ).scalars().all()

async def list_produto() -> list[dict[str, Any]]:
    """
    Lista produtos que podem ser colocados como favoritos
    Args:
    Returns:
        list[dict]: A lista de produtos encontrados na apifakestore.
    """
    return await list_produtos()

def create_from_produto(db: Session, cliente_email: int, product: dict,rating:dict) -> Favoritos:
    """
    Cria favorito a partir de produto
    Args:
        db (Session): A sessão do banco de dados a ser usada para a deleção.
        cliente_email (str): O email do cliente a ser consultado.
        product: produto a ser adicionado a favorito
        rating: reviews do produto
    Returns:
        Favoritos: objetos favoritos criados.
    """
    if get_by_cliente_and_produto(db, cliente_email, product["id"]):
        raise FavoritosNotUnique()

    fav = Favoritos(
        cliente_email=cliente_email,
        product_id=product["id"],
        title=product["title"],
        image=product.get("image"),
        price=float(product["price"]),
        review_rate=float(rating.get("rate")) if rating.get("rate") is not None else None,
        review_count=int(rating.get("count")) if rating.get("count") is not None else None,
    )
    db.add(fav)
    db.commit()
    db.refresh(fav)
    return fav

def delete_by_cliente_and_produto(db: Session, cliente_email: int, product_id: int) -> bool:
    """
    Deleta favorito a partir de cliente e produto
    Args:
        db (Session): A sessão do banco de dados a ser usada para a deleção.
        cliente_email (str): O email do cliente a ser consultado.
        product_id:id do produto a ser deletado dos favorito
    Raises:
        FavoritosNotFound: Se o produto não está nos favoritos do cliente.
        DeleteError: Se o banco não conseguiu apagar.
    """
    try:
        res = db.execute(
            delete(Favoritos).where(Favoritos.cliente_email == cliente_email, Favoritos.product_id == product_id)
        )
        db.commit()
    except Exception as e:
        db.rollback()
        raise DeleteError() from e
    if res.rowcount == 0:
        raise FavoritosNotFound("Produto não está nos favoritos")
    