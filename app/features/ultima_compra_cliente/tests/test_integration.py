from datetime import datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core import create_app, database
from app.core.models import Customer, Order, OrderItem, Product


@pytest.fixture
def client(tmp_path, monkeypatch):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'integration.db'}"
    )

    test_session = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    monkeypatch.setattr(database, "engine", engine)
    monkeypatch.setattr(database, "SessionLocal", test_session)

    app = create_app()
    app.config["TESTING"] = True

    try:
        yield app.test_client()
    finally:
        engine.dispose()


def test_page_without_customers(client):
    response = client.get("/ultima-compra-cliente")

    assert response.status_code == 200
    assert "Nenhum cliente disponível" in response.get_data(as_text=True)


def test_customer_purchase_page(client):
    with database.session_scope() as session:
        older_order = Order(
            customer_name="Joao",
            total=50.0,
            created_at=datetime(2026, 9, 1),
        )

        newer_order = Order(
            customer_name="Joao",
            total=150.0,
            created_at=datetime(2026, 9, 20),
        )

        session.add_all([
            Customer(name="Maria"),
            older_order,
            newer_order,
        ])
        session.flush()

        latest_id = newer_order.id

    response = client.get("/ultima-compra-cliente")
    assert response.status_code == 200
    assert "Selecione um cliente para consultar" in response.get_data(as_text=True)

    response = client.get(
        "/ultima-compra-cliente",
        query_string={"customer": "Joao"},
    )

    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Joao" in html
    assert "20/09/2026" in html
    assert "R$ 150,00" in html
    assert f"/ultima-compra-cliente/pedido/{latest_id}" in html
    assert "R$ 50,00" not in html

    response = client.get(
        "/ultima-compra-cliente",
        query_string={"customer": "Maria"},
    )

    assert response.status_code == 200
    assert "não possui compras registradas" in response.get_data(as_text=True)

    response = client.get(
        "/ultima-compra-cliente",
        query_string={"customer": "Inexistente"},
    )

    assert response.status_code == 200
    assert "Cliente selecionado não encontrado" in response.get_data(as_text=True)


def test_order_details_page(client):
    with database.session_scope() as session:
        product = Product(
            name="Arroz",
            description="Arroz de teste",
            category="Mercearia",
            price=30.0,
            stock=10,
        )

        order = Order(
            customer_name="Joao",
            total=50.0,
            items=[
                OrderItem(
                    product=product,
                    quantity=2,
                    unit_price=25.0,
                    subtotal=50.0,
                )
            ],
        )

        session.add(order)
        session.flush()

        order_id = order.id

    response = client.get(
        f"/ultima-compra-cliente/pedido/{order_id}"
    )

    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert f"Detalhes do Pedido #{order_id}" in html
    assert "Arroz" in html
    assert "R$ 25,00" in html
    assert "R$ 50,00" in html
    assert "customer=Joao" in html

    response = client.get(
        f"/ultima-compra-cliente/pedido/{order_id + 1}"
    )

    assert response.status_code == 404
    assert "Pedido não encontrado" in response.get_data(as_text=True)


def test_feature_api(client):
    response = client.get("/ultima-compra-cliente/api")

    assert response.status_code == 200
    assert response.get_json() == {
        "feature": "ultima-compra-cliente",
        "status": "ok",
    }