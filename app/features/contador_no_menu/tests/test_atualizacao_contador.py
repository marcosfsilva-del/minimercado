"""Requisito 032 - Atualização Do Contador.

Critérios de aceitação:
- adicionar item aumenta contador;
- remover item reduz contador;
- alterar quantidade atualiza contador.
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


def test_req032_adicionar_item_aumenta_contador(client):
    client.post("/cart/add/1")
    assert contador(client) == 1

    client.post("/cart/add/1")
    client.post("/cart/add/2")
    assert contador(client) == 3


def test_req032_remover_item_reduz_contador(client):
    client.post("/cart/add/1")
    client.post("/cart/add/1")
    client.post("/cart/add/2")
    assert contador(client) == 3

    client.post("/cart/remove/1")
    assert contador(client) == 1


def test_req032_alterar_quantidade_atualiza_contador(client):
    client.post("/cart/add/1")

    client.post("/cart/update/1", data={"quantity": "5"})
    assert contador(client) == 5

    client.post("/cart/update/1", data={"quantity": "2"})
    assert contador(client) == 2
