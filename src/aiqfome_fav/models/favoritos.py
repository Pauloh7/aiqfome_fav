from sqlalchemy import Column, Integer, String, Boolean
from src.aiqfome_fav.models.base import Base


class Favoritos(Base):
    __tablename__ = "favoritos"

    id = Column(Integer, primary_key=True, autoincrement=True)