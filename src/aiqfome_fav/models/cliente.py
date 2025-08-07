from sqlalchemy import Column, Integer, String, Boolean
from src.aiqfome_fav.models.base import Base


class Cliente(Base):
    __tablename__ = "cliente"

    nome = Column(String(50), nullable=False)
    email = Column(String(50), nullable=False, primary_key=True)
    
