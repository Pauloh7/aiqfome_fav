from sqlalchemy.orm import Session
from sqlalchemy import select, delete
from aiqfome_fav.models.favoritos import Favoritos

def get_by_client_and_product(db: Session, cliente_id: int, product_id: int) -> Favoritos | None:
    return db.execute(
        select(Favoritos).where(Favoritos.cliente_id == cliente_id, Favoritos.product_id == product_id)
    ).scalar_one_or_none()

def list_by_client(db: Session, cliente_id: int) -> list[Favoritos]:
    return db.execute(
        select(Favoritos).where(Favoritos.cliente_id == cliente_id).order_by(Favoritos.id.desc())
    ).scalars().all()

def create_from_product(db: Session, cliente_id: int, product: dict) -> Favoritos:
    rating = product.get("rating") or {}
    fav = Favoritos(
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
        delete(Favoritos).where(Favoritos.cliente_id == cliente_id, Favoritos.product_id == product_id)
    )
    db.commit()
    return res.rowcount > 0