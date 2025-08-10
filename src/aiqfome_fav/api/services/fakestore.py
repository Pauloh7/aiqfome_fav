import httpx


async def fetch_product(product_id: int) -> dict:
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(f"https://fakestoreapi.com/products/{product_id}")
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response.json()