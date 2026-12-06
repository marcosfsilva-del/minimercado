"""Lógica de negócio do endpoint de readiness."""

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import engine


def check_database() -> bool:
    """Retorna True se o banco responde a uma consulta simples."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return False
    return True


def check_readiness() -> dict:
    """
    Verifica se a aplicação está pronta para receber tráfego.

    A aplicação só está pronta se o banco de dados estiver acessível.
    """
    if check_database():
        return {"status": "ready", "database": "ok"}
    return {"status": "not ready", "database": "unavailable"}