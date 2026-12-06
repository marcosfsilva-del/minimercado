"""Requisito 033 - Testes Do Contador.

Critérios de aceitação:
- teste cobre carrinho vazio;
- teste cobre adicionar item;
- teste cobre remover item.
"""

import re

import pytest

from app.core import create_app


@pytest.fixture
def client():
    return create_app().test_client()


def contador(client) -> int | None:
    """Lê o número do contador no menu; None se ele não aparece."""
    html = client.get("/").get_data(as_text=True)
    match = re.search(r'class="cart-counter">(\d+)<', html)
    return int(match.group(1)) if match else None


def test_req033_carrinho_vazio_nao_mostra_contador(client):
    assert contador(client) is None


def test_req033_adicionar_item_mostra_contador(client):
    client.post("/cart/add/1")

    assert contador(client) == 1


def test_req033_remover_item_esconde_contador(client):
    client.post("/cart/add/1")
    assert contador(client) == 1

    client.post("/cart/remove/1")
    assert contador(client) is None
