from pydantic import BaseModel,Field
from typing import Optional
from pydantic import ConfigDict


class ClienteInputOutput(BaseModel):
    """Schema do Json de input e output de cliente"""

    nome: str
    email: str
    api_key: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ClienteSearch(BaseModel):
    """Schema do Json de input e output de cliente"""

    nome: Optional[str] = None


class ClienteUpdate(BaseModel):
    nome: Optional[str] = None
    blocklist: Optional[bool] = None


class FavoritoAdd(BaseModel):
    product_id: int = Field(gt=0)

class FavoritoOut(BaseModel):
    product_id: int
    title: str
    image: str | None = None
    price: float
    review_rate: float | None = None
    review_count: int | None = None