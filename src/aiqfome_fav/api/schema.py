from pydantic import BaseModel,Field
from typing import Optional
from pydantic import ConfigDict


class ClienteInputOutput(BaseModel):
    """Schema do Json de input e output de cliente"""

    nome: str
    email: str
    roles: list[str]

    model_config = ConfigDict(from_attributes=True)


class ClienteSearch(BaseModel):
    """Schema do Json de input e output de cliente"""

    nome: Optional[str] = None


class ClienteUpdate(BaseModel):
    nome: Optional[str] = None
    blocklist: Optional[bool] = None


class FavoritoAdd(BaseModel):
    product_id: int = Field(gt=0)
    email:str

class FavoritoOut(BaseModel):
    product_id: int
    title: str
    image: str | None = None
    price: float
    review_rate: float | None = None
    review_count: int | None = None


class Rating(BaseModel):
    rate: float | None = None
    count: int | None = None

class ProdutoOut(BaseModel):
    id: int
    title: str
    price: float
    description: str
    category: str
    image: str | None = None
    rating: Rating | None = None