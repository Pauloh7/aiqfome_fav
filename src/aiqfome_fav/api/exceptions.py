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
    def __init__(self, msg: str = "O email inserido não é valido"):
        super().__init__(status_code=400, detail=msg)


class FavoritosNotUnique (HTTPException):
    def __init__(self, msg: str = "Produto já está na lista de favoritos"):
        super().__init__(status_code=409, detail=msg)

class FavoritosNotFound (HTTPException):
    def __init__(self, msg: str = "Produto não encontrado"):
        super().__init__(status_code=404, detail=msg)
   
class DeleteError (HTTPException):
    def __init__(self, msg: str = "Não foi possivel deletar favorito"):
        super().__init__(status_code=404, detail=msg)