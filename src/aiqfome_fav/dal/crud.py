from sqlalchemy.orm import Session
from aiqfome_fav.models.cliente import Cliente
from sqlalchemy.exc import IntegrityError
from aiqfome_fav.api.exceptions import (
    ClienteNotFoundError,
    ClienteIntegrityError,
    DatabaseError,
)
from aiqfome_fav.api import schema
import re
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from src.aiqfome_fav.security.utils import generate_api_key, hash_api_key


def email_validate(email: str) -> str:
    """
    Identifica se o documento é CPF ou CNJP e valida o mesmo
    Args:
        documento (str): O documento do cliente a ser atualizado.
    Returns:
        str: CPF ou CNPJ dependendo de qual for o documento e se validado
        None: Se documento invalido
    """
    if re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return True
    else:
        return False


def create_cliente(
    db: Session,
    nome: str,
    email:str,
    roles: list[str] | None = None
) -> Cliente:
    """
    Cria um cliente no banco de dados
    Args:
        db (Session): A sessão do banco de dados a ser usada para a criação.
        nome (str): Nome do cliente a ser criado.
    Returns:
        Cliente: O objeto cliente criado.
    Raises:
        DocumentoInvalidError: Se documento enviado for invalido.
        ClienteIntegrityError: Se houver um erro de integridade durante a criação.
    """
    valid_email = email_validate(email)
    
    if not valid_email:
        raise ClienteIntegrityError (msg ="O e-mail inserido não é um e-mail válido!")

    api_key = generate_api_key()
    
    cliente = Cliente(
        nome=nome,
        email=email,
        api_key_hash=hash_api_key(api_key),
        roles=roles or [],
    )

    try:
        db.add(new_cliente)
        db.commit()
        db.refresh(new_cliente)
        return new_cliente
    except IntegrityError as e:
        db.rollback()
        raise ClienteIntegrityError()


def list_clientes(db: Session, nome: str = None) -> list[Cliente]:
    """
    Lista Clientes do banco de dados tendo como opção buscar pelo nome
    Args:
        db (Session): A sessão do banco de dados a ser usada para a busca.
        nome (str): Nome do cliente a ser buscado.
    Returns:
        list[Cliente]: Uma lista de clientes procurados no banco.
    Raises:
        ClienteNotFoundError: Se nenhum cliente for encontrado.
    """
    query = db.query(Cliente).order_by(Cliente.nome.asc())
    if nome:
        query = query.filter(Cliente.nome.like(f"%{nome}%"))
    list_clientes = query.all()
    if not list_clientes:
        raise ClienteNotFoundError("Cliente não encontrado")
    return list_clientes


def search_email(db: Session, email: str) -> Cliente:
    """
    Busca clientes pelo CPF ou CNPJ.
    Args:
        db (Session): A sessão do banco de dados a ser usada para a busca.
        documento (str): documento usado para busca.
    Returns:
        cliente: O cliente buscado.
    Raises:
        ClienteNotFoundError: Se nenhum cliente for encontrado.
    """
    valid_email = email_validate(email)
    if not valid_email:
        raise DocumentoInvalidError("O e-mail inserido não é um e-mail válido!")
    cliente = db.query(Cliente).filter(Cliente.email == email).first()
    if not cliente:
        raise ClienteNotFoundError("Cliente não encontrado")
    return cliente


def update_cliente(
    db: Session, email: str, cliente_update: schema.ClienteUpdate
) -> Cliente:
    """
    Atualiza um cliente existente no banco de dados.
    Args:
        db (Session): A sessão do banco de dados a ser usada para a atualização.
        documento (str): O documento do cliente a ser atualizado.
        cliente_update (schema.ClienteUpdate): Input com os dados solicitados para atualização.
    Returns:
        Cliente: O objeto cliente atualizado.
    Raises:
        ClienteNotFoundError: Se nenhum cliente com o documento fornecido for encontrado.
        DatabaseError: Se houver um erro de banco de dados durante a atualização.
    """
    cliente = db.query(Cliente).filter(Cliente.email == email).first()

    if not cliente:
        raise ClienteNotFoundError()

    for key, value in cliente_update.model_dump(exclude_unset=True).items():
        setattr(cliente, key, value)

    try:
        db.commit()
        return cliente

    except Exception as e:
        db.rollback()
        raise DatabaseError(str(e))


def delete_cliente(db: Session, email: str) -> dict:
    """
    Deleta um cliente existente no banco
    Args:
        db (Session): A sessão do banco de dados a ser usada para a deleção.
        documento (str): O documento do cliente a ser deletado.
    Returns:
        Cliente: O objeto cliente deletado.
    Raises:
        ClienteIntegrityError: Se ocorrer algum erro de integridade durante a deleção.
    """
    cliente = db.query(Cliente).filter(Cliente.email == email).first()
    if cliente:
        try:
            db.delete(cliente)
            db.commit()
        except IntegrityError as e:
            db.rollback()
            raise ClienteIntegrityError(str(e))
    return {"msg": "Cliente Deletado!"}
