import pytest
from flask import Flask, session

from app.core import create_app
from app.core.database import session_scope
from app.core.models import Product
from app.features.limpar_carrinho.service import (
    CarrinhoCleanerService,
    contar_itens_carrinho,
    executar_limpeza,
)


@pytest.fixture
def unit_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "test-secret-key"
    return app


@pytest.fixture
def web_client():
    app = create_app()
    app.config["TESTING"] = True
    with session_scope() as db:
        product = db.query(Product).first()
        if product is None:
            product = Product(
                name="Arroz Teste",
                description="Produto para teste de limpeza do carrinho",
                category="Mercearia",
                price=10.0,
                stock=10,
                promotional=False,
            )
            db.add(product)
            db.flush()
        product_id = product.id

    with app.test_client() as client:
        yield client, product_id


def test_limpar_remove_todos_os_itens_do_carrinho(unit_app: Flask):
    with unit_app.test_request_context():
        session["cart"] = {"1": 2, "3": 5}

        assert contar_itens_carrinho() == 7
        resultado = CarrinhoCleanerService().limpar()

        assert resultado is True
        assert session["cart"] == {}


def test_limpar_com_carrinho_ja_vazio_retorna_true_e_mantem_vazio(unit_app: Flask):
    with unit_app.test_request_context():
        session["cart"] = {}

        resultado = executar_limpeza()

        assert resultado is True
        assert session["cart"] == {}


def test_limpar_sem_carrinho_iniciado_na_sessao_retorna_false(unit_app: Flask):
    with unit_app.test_request_context():
        resultado = executar_limpeza()

        assert resultado is False
        assert contar_itens_carrinho() == 0
        assert "cart" not in session


def test_exibicao_do_botao_limpar_conforme_itens_no_carrinho(web_client):
    client, product_id = web_client

    vazio = client.get("/cart")
    assert vazio.status_code == 200
    assert "Seu carrinho está vazio.".encode() in vazio.data
    assert b"Limpar Carrinho" not in vazio.data

    client.post(f"/cart/add/{product_id}")
    com_itens = client.get("/cart")
    assert com_itens.status_code == 200
    assert b"Limpar Carrinho" in com_itens.data
    assert b"/limpar-carrinho/confirmar" in com_itens.data


def test_confirmar_com_carrinho_vazio_redireciona_para_carrinho(web_client):
    client, _ = web_client

    resposta = client.get("/limpar-carrinho/confirmar", follow_redirects=False)
    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/cart")


def test_cancelar_limpeza_mantem_itens_no_carrinho(web_client):
    client, product_id = web_client
    client.post(f"/cart/add/{product_id}")

    confirmacao = client.get("/limpar-carrinho/confirmar")
    assert confirmacao.status_code == 200
    assert b"Confirmar limpeza" in confirmacao.data
    assert b"Cancelar" in confirmacao.data

    cancelamento = client.post("/limpar-carrinho/cancelar", follow_redirects=True)
    assert cancelamento.status_code == 200
    assert b"Limpeza do carrinho cancelada." in cancelamento.data
    assert b"Limpar Carrinho" in cancelamento.data

    with client.session_transaction() as sess:
        assert sess["cart"] == {str(product_id): 1}


def test_limpeza_confirmada_remove_todos_os_itens(web_client):
    client, product_id = web_client
    client.post(f"/cart/add/{product_id}")
    client.post(f"/cart/add/{product_id}")

    confirmada = client.post("/limpar-carrinho/executar", follow_redirects=True)
    assert confirmada.status_code == 200
    assert b"Carrinho limpo com sucesso." in confirmada.data
    assert "Seu carrinho está vazio.".encode() in confirmada.data
    assert b"Limpar Carrinho" not in confirmada.data

    with client.session_transaction() as sess:
        assert sess["cart"] == {}
