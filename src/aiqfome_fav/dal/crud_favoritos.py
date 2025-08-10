from sqlalchemy.orm import Session
from sqlalchemy import select, delete
from aiqfome_fav.models.favorito import Favorito

def get_by_client_and_product(db: Session, cliente_id: int, product_id: int) -> Favorito | None:
    return db.execute(
        select(Favorito).where(Favorito.cliente_id == cliente_id, Favorito.product_id == product_id)
    ).scalar_one_or_none()

def list_by_client(db: Session, cliente_id: int) -> list[Favorito]:
    return db.execute(
        select(Favorito).where(Favorito.cliente_id == cliente_id).order_by(Favorito.id.desc())
    ).scalars().all()

def create_from_product(db: Session, cliente_id: int, product: dict) -> Favorito:
    rating = product.get("rating") or {}
    fav = Favorito(
        cliente_id=cliente_id,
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

def delete_by_client_and_product(db: Session, cliente_id: int, product_id: int) -> bool:
    res = db.execute(
        delete(Favorito).where(Favorito.cliente_id == cliente_id, Favorito.product_id == product_id)
    )
    db.commit()
    return res.rowcount > 0