import httpx
from typing import Any

async def fetch_produto(product_id: int) -> dict:
    """
    Consulta o produto na fakestore
    Args:
        product_id:id do produto a ser consultado
    Returns:
        dict: informações do produto consultado.
    """
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(f"https://fakestoreapi.com/products/{product_id}")
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response.json()
    
async def list_produtos() -> list[dict[str, Any]]:
    """
    Consulta a lista de produtos existentes na fakestore
    Args:
    Returns:
       list[dict]: lista de produtos consultados.
    """
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get("https://fakestoreapi.com/products")
        if response.status_code == 404:
            return []
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, list):
            raise ValueError("Resposta inesperada da FakeStoreAPI")
        return data