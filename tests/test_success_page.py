from app.core import create_app
from app.core.database import init_database, session_scope
from app.core.models import Product


def _create_product() -> int:
    with session_scope() as db:
        product = Product(
            name="Produto Teste",
            description="Item usado nos testes",
            category="Teste",
            price=10.0,
            stock=100,
        )
        db.add(product)
        db.flush()
        return product.id


def _checkout():
    init_database()
    app = create_app()
    client = app.test_client()

    product_id = _create_product()
    with client.session_transaction() as sess:
        sess["cart"] = {str(product_id): 2}

    response = client.post("/checkout", data={"customer_name": "Cliente Teste"})
    return client, response


def test_checkout_redirects_to_success_page():
    _, response = _checkout()

    assert response.status_code == 302
    assert "/success/" in response.headers["Location"]


def test_success_page_shows_order_number_and_total():
    client, response = _checkout()

    page = client.get(response.headers["Location"])

    assert page.status_code == 200
    assert b"Pedido realizado com sucesso" in page.data
    assert b"#" in page.data
    assert b"R$" in page.data


def test_success_page_has_action_links():
    client, response = _checkout()

    page = client.get(response.headers["Location"])

    assert b'href="/"' in page.data
    assert b'href="/orders"' in page.data


def test_success_page_unknown_order_returns_404():
    init_database()
    client = create_app().test_client()

    assert client.get("/success/999999").status_code == 404