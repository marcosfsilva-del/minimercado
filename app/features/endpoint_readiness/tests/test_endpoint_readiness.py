
import pytest

from sqlalchemy.exc import SQLAlchemyError

from app.core.app_factory import create_app
from app.features.endpoint_readiness import service


def criar_client():
    """Cria um cliente de teste da aplicação."""
    app = create_app()
    return app.test_client()


def test_check_database_retorna_true_quando_banco_responde():
    """
    Verifica se o banco consegue executar uma consulta simples.
    """
    assert service.check_database() is True


def test_check_database_retorna_false_quando_banco_falha(
    monkeypatch
):
    """
    Simula uma falha na conexão com o banco.
    """

    def simular_falha():
        raise SQLAlchemyError("Falha simulada na conexão")

    monkeypatch.setattr(
        service.engine,
        "connect",
        simular_falha
    )

    assert service.check_database() is False


@pytest.mark.parametrize(
    "path",
    [
        "/readiness",
        "/api/ready",
    ]
)
def test_readiness_endpoint_retorna_ready_em_json(
    path,
    monkeypatch
):
    """
    Verifica readiness quando o banco está disponível.

    Esperado:
    - HTTP 200
    - Resposta JSON
    - status ready
    - database ok
    """

    monkeypatch.setattr(
        service,
        "check_database",
        lambda: True
    )

    client = criar_client()
    response = client.get(path)

    assert response.status_code == 200
    assert response.content_type == "application/json"

    assert response.get_json() == {
        "status": "ready",
        "database": "ok"
    }


@pytest.mark.parametrize(
    "path",
    [
        "/readiness",
        "/api/ready",
    ]
)
def test_readiness_endpoint_retorna_not_ready_quando_banco_falha(
    path,
    monkeypatch
):
    """
    Verifica readiness quando o banco está indisponível.

    Esperado:
    - HTTP 503
    - Resposta JSON
    - status not ready
    - database unavailable
    """

    monkeypatch.setattr(
        service,
        "check_database",
        lambda: False
    )

    client = criar_client()
    response = client.get(path)

    assert response.status_code == 503
    assert response.content_type == "application/json"

    assert response.get_json() == {
        "status": "not ready",
        "database": "unavailable"
    }
