from fastapi import FastAPI, Request, HTTPException, Depends, Body
from aiqfome_fav.api import schema
import time
from sqlalchemy.orm import Session
from sqlalchemy.sql import text
from aiqfome_fav.create_connection import get_session_db
import uvicorn
from src.aiqfome_fav.api.router import router
from datetime import timedelta

app = FastAPI()

app.include_router(router)
# Variáveis globais
start_time = time.time()  # Guarda o momento de inicialização do servidor
request_count = 0


@app.middleware("http")
async def count_requests(request: Request, call_next):
    """Middleware para contar requisições"""
    global request_count
    request_count += 1
    response = await call_next(request)
    return response


@app.get("/status")
async def status(
    db_session: Session = Depends(get_session_db),
):
    try:
        # Check DB connection
        db_session.execute(text("SELECT 1"))

        uptime = time.time() - start_time  # Tempo em segundos desde o início
        return {
            "uptime": str(timedelta(seconds=uptime))[:7],
            "status": "healthy",
            "database": "connected",
            "request_count": request_count,
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
