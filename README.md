# Introdução Challenge aiqfome

Projeto desenvolvido a partir de desafio feito pela aiqfome.

# Descrição

Este projeto tem como objetivo montar uma aplicação REST para cadastrar e listar clientes e sua lista de produtos favoritos. A aplicação e o banco estarão rodando dentro de um docker que receberá as requisições, irá processá-las e entregar os resultados correspondentes. Todo o processo de criação do docker, do ambiente dentro do mesmo e das dependencias é orquestrado pelo Poetry, enquanto a configuração do banco principal.

## 📖 Sumário

1. [Introdução](#introdução-challenge-aiqfome)  
2. [Descrição](#descrição)  
3. [Iniciando](#iniciando)  
   - [Dependências](#dependências)  
   - [Instalação](#instalação)  
   - [Executando o Projeto](#executando-projeto)  
4. [Funcionalidades da API](#funcionalidades-da-api)  
   - [Criando um Cliente](#criando-um-cliente-no-banco)  
   - [Listando Clientes](#listando-clientes-do-banco)  
   - [Busca por Nome](#busca-pelo-nome)  
   - [Busca por CPF ou CNPJ](#buscando-cliente-por-cpf-ou-cnpj)  
   - [Deletando um Cliente](#deletando-um-cliente-no-banco)  
   - [Atualizando um Cliente](#atualizando-um-cliente-no-banco)  
   - [Verificando o Status do Serviço](#verificando-o-status-do-serviço)  
5. [Executando os Testes](#executando-os-testes)  
6. [Autor](#autor)  

# Iniciando

## Dependências
* Python 3.11
* Docker
##### Windows
https://docs.docker.com/desktop/setup/install/windows-install/
##### Linux
```
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```
## Instalação

### Clonar projeto do git.
* Abrir terminal
* Navegar até a pasta para onde desejar importar o projeto
* Executar o comando
```
git clone git@github.com:Pauloh7/aiqfome_fav.git
```
## Executando Projeto
##### Configurar o banco
O `docker-compose` lê o usuário, a senha e a URL do banco de um arquivo `.env`, que não fica no repositório. Copie o modelo e troque a senha:
```
cp .env.example .env
```
##### Buildar docker e subir aplicação com banco e api.
* Abrir terminal ou powershell
* Navegar até a pasta do projeto
* Executar o comando
```
docker-compose up --build
```
* O docker compose irá rodar o alembic na primeira execução, caso não seja criada a tabela Cliente no banco de dados ou tenha algum problema utilize o comando abaixo para criação da tabela
```
docker exec -it api_aiqfome_fav poetry run alembic upgrade head
```
## Autenticação e permissões

Toda rota, menos `/status`, pede a API key do cliente no cabeçalho `X-API-Key` (ou no parâmetro `api_key`). Na primeira subida, a migração cria o admin (`admin@local.com`, ou `SEED_ADMIN_EMAIL`) e escreve a API key dele no log do container. Cada cliente criado pelo admin recebe a sua.

| Ação | Quem pode |
|---|---|
| Criar e apagar cliente | Admin (`admin:cliente`) |
| Listar clientes | Qualquer cliente (`user:cliente`) |
| Ler e alterar um cadastro | O próprio cliente ou o admin |
| Adicionar favorito | Na própria lista; o admin pode em qualquer uma |
| Listar e remover favoritos | Os da própria lista |

Os exemplos abaixo omitem o cabeçalho: acrescente `-H "X-API-Key: <sua chave>"` em cada chamada.

## Funcionalidades da API
### Criando um Cliente no Banco

#### Exemplo de Chamada

```
curl -X POST \
    "http://0.0.0.0:8000/cliente" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
    -d '{
         "nome": "Bruno",
         "email": "bruno@gmail.com"
         "roles": ["user:cliente"]
        }'
```

#### Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|
| nome       | string | Nome do cliente a ser criado no banco |
| email      | string | Email do cliente a ser criado no banco |
| roles      | json   | Roles das quais o cliente pertence |

#### Exemplo de Resposta

```
HTTP/1.1 200 OK
Content-Type: application/json

{
    "nome": "Bruno",
    "email": "bruno@gmail.com",
    "roles": "user:cliente"
}
```

### Listando Clientes do Banco
#### Exemplo de Chamada

```
curl -X POST \
    "http://0.0.0.0:8000/cliente_list" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
   -d '{
         "nome":""
      }'
```

#### Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|
| nome       | string (opcional)| Nome do cliente a ser buscado no banco |

#### Exemplo de Resposta

```
HTTP/1.1 200 OK
Content-Type: application/json

[
    {
        "nome": "Admin",
        "email": "admin@local.com",
        "roles": [
            "admin:cliente",
            "user:cliente"
        ]
    },
    {
        "nome": "bruno",
        "email": "bruno@gmail.com",
        "roles": [
            "user:cliente"
        ]
    }
]
```
### Busca pelo nome
#### Exemplo de Chamada

```
curl -X POST \
    "http://0.0.0.0:8000/cliente_list" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
    -d '{
         "nome": "Bruno"
        }'
```

#### Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|
| nome       | string (opcional)| Nome do cliente a ser buscado no banco |

#### Exemplo de Resposta
```
HTTP/1.1 200 OK
Content-Type: application/json

[
    {
        "nome": "bruno",
        "email": "bruno@gmail.com",
        "roles": [
            "user:cliente"
        ]
    }
]
```
### Buscando Cliente por email

#### Exemplo de Chamada

```
curl -X GET \
    "http://0.0.0.0:8000/cliente/bruno@gmail.com" \
    -H "Accept: application/json"
```

#### Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|
| email      | string | email do cliente |

#### Exemplo de Resposta

```
HTTP/1.1 200 OK
Content-Type: application/json

[
    {
        "nome": "bruno",
        "email": "bruno@gmail.com",
        "roles": [
            "user:cliente"
        ]
    }
]
```

### Deletando um Cliente no Banco

#### Exemplo de Chamada

```
curl -X DELETE \
    "http://0.0.0.0:8000/cliente/bruno@gmail.com" \
    -H "Accept: application/json"
```

#### Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|
| email      | string | email do cliente |

#### Exemplo de Resposta

```
HTTP/1.1 200 OK
Content-Type: application/json

{
    "message": "Cliente deletado com sucesso",
}
```
### Atualizando um Cliente no Banco

#### Exemplo de Chamada

```
curl -X PATCH \
    "http://0.0.0.0:8000/cliente/bruno@gmail.com" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
    -d '{
         "nome": "Bruno Silva",
         "roles": [
            "admin:cliente"
        ]
        }'
```

#### Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|
| nome       | string (opcional) | Novo nome do cliente |
| roles      | json(opcional)    | Role ao qual o cliente pertence |

#### Exemplo de Resposta

```
HTTP/1.1 200 OK
Content-Type: application/json

[
    {
        "nome": "bruno",
        "email": "bruno@gmail.com",
        "roles": [
            "user:cliente"
        ]
    }
]
```
### Verificando o Status do Serviço

#### Exemplo de Chamada

```
curl -X GET "http://0.0.0.0:8000/status" -H "Accept: application/json"
```

#### Exemplo de Resposta

```
HTTP/1.1 200 OK
Content-Type: application/json

{
    "uptime": "00:05:23",
    "status": "healthy",
    "database": "connected",
    "request_count": 42
}
```

### Listando favoritos

#### Exemplo de Chamada

```
curl -X GET \
    "http://0.0.0.0:8000/favoritos" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
    -d '{
         
        }'
```

#### Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|
| api_key    | string            | chave de identificação do usuario |

#### Exemplo de Resposta

```
HTTP/1.1 200 OK
Content-Type: application/json

[
    {
        "product_id": 3,
        "title": "Mens Cotton Jacket",
        "image": "https://fakestoreapi.com/img/71li-ujtlUL._AC_UX679_t.png",
        "price": 55.99,
        "review_rate": 4.7,
        "review_count": 500
    }
]

### Listando produtos da fakestore

#### Exemplo de Chamada

```
curl -X GET \
    "http://0.0.0.0:8000/favoritos/produtos" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
    -d '{
         
        }'
```

#### Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|


#### Exemplo de Resposta

```
HTTP/1.1 200 OK
Content-Type: application/json

{
        "id": 1,
        "title": "Fjallraven - Foldsack No. 1 Backpack, Fits 15 Laptops",
        "price": 109.95,
        "description": "Your perfect pack for everyday use and walks in the forest. Stash your laptop (up to 15 inches) in the padded sleeve, your everyday",
        "category": "men's clothing",
        "image": "https://fakestoreapi.com/img/81fPKd-2AYL._AC_SL1500_t.png",
        "rating": {
            "rate": 3.9,
            "count": 120
        }
    },
    {
        "id": 2,
        "title": "Mens Casual Premium Slim Fit T-Shirts ",
        "price": 22.3,
        "description": "Slim-fitting style, contrast raglan long sleeve, three-button henley placket, light weight & soft fabric for breathable and comfortable wearing. And Solid stitched shirts with round neck made for durability and a great fit for casual fashion wear and diehard baseball fans. The Henley style round neckline includes a three-button placket.",
        "category": "men's clothing",
        "image": "https://fakestoreapi.com/img/71-3HjGNDUL._AC_SY879._SX._UX._SY._UY_t.png",
        "rating": {
            "rate": 4.1,
            "count": 259
        }
    },
    {
        "id": 3,
        "title": "Mens Cotton Jacket",
        "price": 55.99,
        "description": "great outerwear jackets for Spring/Autumn/Winter, suitable for many occasions, such as working, hiking, camping, mountain/rock climbing, cycling, traveling or other outdoors. Good gift choice for you or your family member. A warm hearted love to Father, husband or son in this thanksgiving or Christmas Day.",
        "category": "men's clothing",
        "image": "https://fakestoreapi.com/img/71li-ujtlUL._AC_UX679_t.png",
        "rating": {
            "rate": 4.7,
            "count": 500
        }
    }, ...


### Criar favorito

#### Exemplo de Chamada

```
curl -X POST \
    "http://0.0.0.0:8000/favoritos" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
    -d '{
        "email":"bruno@gmail.com"
        "product_id": "3"
        }'
```

#### Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|
| email      | string            | email do cliente com favorito adicionado |
| product_id | int               | id do produto a ser adicionado nos favoritos |

#### Exemplo de Resposta

```
HTTP/1.1 200 OK
Content-Type: application/json

[
    {
        "product_id": 3,
        "title": "Mens Cotton Jacket",
        "image": "https://fakestoreapi.com/img/71li-ujtlUL._AC_UX679_t.png",
        "price": 55.99,
        "review_rate": 4.7,
        "review_count": 500
    }
]

### Deletar favorito

#### Exemplo de Chamada

```
curl -X DELETE \
    "http://0.0.0.0:8000/favoritos/{product_id}" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
    -d '{
        }'
```

#### Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|
| product_id | int               | id do produto a ser deletado|

#### Exemplo de Resposta

```
HTTP/1.1 200 OK
Content-Type: application/json

[
]

## Executando os Testes

Os testes usam um SQLite em memória e uma FakeStoreAPI falsa, então rodam sem Docker e sem rede:
```
poetry install
poetry run pytest
```
Com os containers no ar, `make test` roda os mesmos testes dentro do container da API. O CI roda os testes e aplica as migrações do Alembic num PostgreSQL.

## Licença

O código está sob a [licença MIT](LICENSE).

## Autor

[Paulo Henrique De Souza Gomes](https://www.linkedin.com/in/paulo-henrique-4a849139/)

