from fastapi.testclient import TestClient

from tests.conftest import ADMIN, ANA, BRUNO


class TestAutenticacao:
    def test_sem_chave(self, cliente: TestClient) -> None:
        assert cliente.get("/favoritos").status_code == 401

    def test_chave_invalida(self, cliente: TestClient) -> None:
        assert cliente.get("/favoritos", headers={"X-API-Key": "nao-existe"}).status_code == 401

    def test_chave_pela_query(self, cliente: TestClient) -> None:
        assert cliente.get("/favoritos", params={"api_key": "chave-ana"}).status_code == 200


class TestClientes:
    def test_admin_cria_cliente(self, cliente: TestClient) -> None:
        corpo = {"nome": "Carla", "email": "carla@exemplo.com", "roles": ["user:cliente"]}
        resposta = cliente.post("/cliente", json=corpo, headers=ADMIN)
        assert resposta.status_code == 200
        assert resposta.json() == corpo

    def test_usuario_comum_nao_cria_cliente(self, cliente: TestClient) -> None:
        corpo = {"nome": "Carla", "email": "carla@exemplo.com", "roles": ["admin:cliente"]}
        assert cliente.post("/cliente", json=corpo, headers=ANA).status_code == 403

    def test_email_invalido(self, cliente: TestClient) -> None:
        corpo = {"nome": "Carla", "email": "carla", "roles": []}
        assert cliente.post("/cliente", json=corpo, headers=ADMIN).status_code == 400

    def test_email_repetido(self, cliente: TestClient) -> None:
        corpo = {"nome": "Outra Ana", "email": "ana@exemplo.com", "roles": []}
        assert cliente.post("/cliente", json=corpo, headers=ADMIN).status_code == 400

    def test_lista_por_nome(self, cliente: TestClient) -> None:
        resposta = cliente.post("/cliente_list", json={"nome": "Bru"}, headers=ANA)
        assert [c["email"] for c in resposta.json()] == ["bruno@exemplo.com"]

    def test_le_o_proprio_cadastro(self, cliente: TestClient) -> None:
        resposta = cliente.get("/cliente/ana@exemplo.com", headers=ANA)
        assert resposta.status_code == 200
        assert resposta.json()["nome"] == "Ana"

    def test_nao_le_nem_altera_cadastro_de_outro(self, cliente: TestClient) -> None:
        assert cliente.get("/cliente/bruno@exemplo.com", headers=ANA).status_code == 403
        assert cliente.patch("/cliente/bruno@exemplo.com", json={"nome": "X"}, headers=ANA).status_code == 403
        assert cliente.get("/cliente/bruno@exemplo.com", headers=BRUNO).json()["nome"] == "Bruno"

    def test_admin_altera_qualquer_cadastro(self, cliente: TestClient) -> None:
        resposta = cliente.patch("/cliente/bruno@exemplo.com", json={"nome": "Bruno Silva"}, headers=ADMIN)
        assert resposta.status_code == 200
        assert resposta.json()["nome"] == "Bruno Silva"

    def test_admin_apaga_cliente(self, cliente: TestClient) -> None:
        assert cliente.delete("/cliente/bruno@exemplo.com", headers=ADMIN).status_code == 200
        assert cliente.get("/cliente/bruno@exemplo.com", headers=ADMIN).status_code == 404


class TestFavoritos:
    def test_adiciona_lista_e_remove(self, cliente: TestClient) -> None:
        resposta = cliente.post("/favoritos", json={"email": "ana@exemplo.com", "product_id": 3}, headers=ANA)
        assert resposta.status_code == 201
        assert resposta.json() == {
            "product_id": 3,
            "title": "Mens Cotton Jacket",
            "image": "https://fakestoreapi.com/img/3.png",
            "price": 55.99,
            "review_rate": 4.7,
            "review_count": 500,
        }
        assert [f["product_id"] for f in cliente.get("/favoritos", headers=ANA).json()] == [3]
        assert cliente.get("/favoritos", headers=BRUNO).json() == []

        assert cliente.delete("/favoritos/3", headers=ANA).status_code == 204
        assert cliente.get("/favoritos", headers=ANA).json() == []

    def test_favorito_repetido(self, cliente: TestClient) -> None:
        corpo = {"email": "ana@exemplo.com", "product_id": 3}
        cliente.post("/favoritos", json=corpo, headers=ANA)
        assert cliente.post("/favoritos", json=corpo, headers=ANA).status_code == 409

    def test_produto_inexistente_e_404(self, cliente: TestClient) -> None:
        resposta = cliente.post("/favoritos", json={"email": "ana@exemplo.com", "product_id": 999}, headers=ANA)
        assert resposta.status_code == 404

    def test_nao_adiciona_na_lista_de_outro(self, cliente: TestClient) -> None:
        resposta = cliente.post("/favoritos", json={"email": "bruno@exemplo.com", "product_id": 3}, headers=ANA)
        assert resposta.status_code == 403
        assert cliente.get("/favoritos", headers=BRUNO).json() == []

    def test_remover_o_que_nao_esta_nos_favoritos_e_404(self, cliente: TestClient) -> None:
        assert cliente.delete("/favoritos/3", headers=ANA).status_code == 404

    def test_lista_produtos(self, cliente: TestClient) -> None:
        resposta = cliente.get("/favoritos/produtos", headers=ANA)
        assert [p["id"] for p in resposta.json()] == [3]
