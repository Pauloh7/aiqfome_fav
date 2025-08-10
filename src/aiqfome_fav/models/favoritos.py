from sqlalchemy import Column, Integer, String, Boolean
from src.aiqfome_fav.models.base import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Numeric, ForeignKey, UniqueConstraint

class Favoritos(Base):
    __tablename__ = "favorito"
    __table_args__ = (
        UniqueConstraint("cliente_email", "product_id", name="uq_favorito_cliente_produto"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    cliente_email: Mapped[str] = mapped_column(
        ForeignKey("cliente.email", ondelete="CASCADE"),
        nullable=False
    )

    product_id: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    image: Mapped[str] = mapped_column(String(512), nullable=True)
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    review_rate: Mapped[float | None] = mapped_column(Numeric(3, 1), nullable=True)
    review_count: Mapped[int | None] = mapped_column(Integer, nullable=True)

    cliente = relationship("Cliente", back_populates="favoritos")
