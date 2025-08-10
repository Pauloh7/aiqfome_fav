from sqlalchemy import Column, Integer, String, Boolean, JSON, Text
from sqlalchemy.orm import declarative_base, Mapped, mapped_column,relationship
from src.aiqfome_fav.models.base import Base


class Cliente(Base):
    __tablename__ = "cliente"

    nome: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(50), nullable=False, primary_key=True)
    
    api_key: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)

    roles: Mapped[list[str] | None] = mapped_column(JSON, default=list)
    favoritos = relationship("Favoritos", back_populates="cliente",
                         cascade="all, delete-orphan", passive_deletes=True)