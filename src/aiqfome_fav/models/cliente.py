from sqlalchemy import Column, Integer, String, Boolean, JSON, Text
from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from src.aiqfome_fav.models.base import Base


class Cliente(Base):
    __tablename__ = "cliente"

    nome = Column(String(50), nullable=False)
    email = Column(String(50), nullable=False, primary_key=True)
    
    api_key_hash: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)

    roles: Mapped[list[str] | None] = mapped_column(JSON, default=list)