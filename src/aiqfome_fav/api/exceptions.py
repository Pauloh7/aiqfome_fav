from fastapi import HTTPException


class ClienteNotFoundError(HTTPException):
    def __init__(self, msg: str = "Cliente não encontrado"):
        super().__init__(status_code=404, detail=msg)


class ClienteIntegrityError(HTTPException):
    def __init__(self, msg: str = "Erro ao salvar dados do cliente no banco de dados"):
        super().__init__(status_code=400, detail=msg)


class ClienteUnexpectedError(HTTPException):
    def __init__(self, msg: str = "Erro inesperado no servidor"):
        super().__init__(status_code=500, detail=msg)


class DatabaseError(HTTPException):
    def __init__(self, msg: str = "O documento inserido não é um CPF ou CNPJ válido"):
        super().__init__(status_code=400, detail=msg)
