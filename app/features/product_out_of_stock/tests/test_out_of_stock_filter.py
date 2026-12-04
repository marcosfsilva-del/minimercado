import pytest

from app.core import create_app
from app.core.models import Product
from app.features.product_out_of_stock.manifest import product_card_badge
from app.features.product_out_of_stock.service import (
    EMPTY_FILTER_MESSAGE,
    filter_out_of_stock,
    is_out_of_stock,
)

ROUTES_LIST_PRODUCTS = "app.features.product_out_of_stock.routes.list_products"


def _product(product_id: int, name: str, stock: int) -> Product:
    return Product(
        id=product_id,
        name=name,
        description=f"Descrição de {name}",
        category="Teste",
        price=10.0,
        stock=stock,
        promotional=False,
    )


@pytest.fixture
def client():
    return create_app().test_client()


@pytest.mark.parametrize(("stock", "expected"), [(-1, True), (0, True), (1, False)])
def test_is_out_of_stock(stock, expected):
    assert is_out_of_stock(stock) is expected


def test_filter_out_of_stock_keeps_only_zero_or_negative_stock():
    products = [_product(1, "Arroz", 0), _product(2, "Feijão", 5), _product(3, "Café", -2)]

    result = filter_out_of_stock(products)

    assert [product.name for product in result] == ["Arroz", "Café"]


def test_filter_out_of_stock_returns_empty_list_when_all_in_stock():
    assert filter_out_of_stock([_product(1, "Arroz", 3)]) == []


def test_catalog_shows_filter_link(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b'id="ver-esgotados" href="/esgotados"' in response.data


def test_filter_page_lists_only_out_of_stock_products(client, monkeypatch):
    products = [_product(1, "Produto sem estoque", 0), _product(2, "Produto com estoque", 7)]
    monkeypatch.setattr(ROUTES_LIST_PRODUCTS, lambda _db: products)

    response = client.get("/esgotados")

    assert response.status_code == 200
    assert b"Produto sem estoque" in response.data
    assert b"Produto com estoque" not in response.data
    assert b'<button type="submit" disabled>' in response.data
    assert EMPTY_FILTER_MESSAGE.encode() not in response.data


def test_filter_page_links_back_to_full_catalog(client, monkeypatch):
    monkeypatch.setattr(ROUTES_LIST_PRODUCTS, lambda _db: [])

    response = client.get("/esgotados")

    assert b'id="voltar-catalogo" href="/"' in response.data


def test_filter_page_shows_message_when_nothing_is_out_of_stock(client, monkeypatch):
    monkeypatch.setattr(ROUTES_LIST_PRODUCTS, lambda _db: [_product(1, "Arroz", 4)])

    response = client.get("/esgotados")

    assert response.status_code == 200
    assert EMPTY_FILTER_MESSAGE.encode() in response.data
    assert b"Arroz" not in response.data


def test_product_card_badge_only_for_out_of_stock_products():
    assert product_card_badge(product=_product(1, "Arroz", 3)) == ""
    assert "Esgotado" in product_card_badge(product=_product(2, "Café", 0))
