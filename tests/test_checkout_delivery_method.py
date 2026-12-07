from app.core import create_app
from app.core.database import session_scope
from app.core.models import Product


def _ensure_product():
    # init_database() só cria as tabelas; o seed de produtos é feito
    # à parte (scripts/seed_database.py). Garante o produto 1 aqui
    # para o teste não depender do banco local.
    with session_scope() as db:
        product = db.get(Product, 1)
        if product is None:
            product = Product(id=1)
            db.add(product)
        product.name = "Arroz"
        product.description = "Pacote 5kg"
        product.category = "Mercearia"
        product.price = 24.90
        product.stock = 30


def _client_with_product_in_cart():
    app = create_app()  # create_app() chama init_database() e cria as tabelas
    _ensure_product()
    client = app.test_client()
    client.post("/cart/add/1")
    return client


def test_checkout_entrega_cria_pedido_e_mostra_na_tela_pedidos():
    client = _client_with_product_in_cart()

    response = client.post(
        "/checkout",
        data={
            "customer_name": "Ana",
            "delivery_method": "entrega",
            "delivery_address": "Rua A, 10",
        },
    )

    assert response.status_code == 302
    assert response.location.endswith("/orders")

    orders = client.get("/orders")
    assert orders.status_code == 200
    assert b"Entrega" in orders.data
    assert b"Rua A, 10" in orders.data


def test_checkout_retirada_nao_exige_endereco():
    client = _client_with_product_in_cart()

    response = client.post(
        "/checkout",
        data={"customer_name": "Ana", "delivery_method": "retirada"},
    )

    assert response.status_code == 302
    assert response.location.endswith("/orders")

    orders = client.get("/orders")
    assert b"Retirada" in orders.data


def test_checkout_entrega_sem_endereco_volta_para_o_checkout():
    client = _client_with_product_in_cart()

    response = client.post(
        "/checkout",
        data={"customer_name": "Ana", "delivery_method": "entrega"},
    )

    assert response.status_code == 302
    assert response.location.endswith("/checkout")
