from contextlib import contextmanager
from datetime import datetime, timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core import create_app
from app.core.database import Base
from app.core.models import InventoryMovement, Product
from app.features.inventory_movements import routes as movement_routes
from app.features.inventory_movements.service import list_movements, parse_product_id


@pytest.fixture()
def memory_session_factory():
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    yield factory
    engine.dispose()


@pytest.fixture()
def seeded_db(memory_session_factory):
    now = datetime(2026, 12, 5, 12, 0, 0)
    with memory_session_factory() as session:
        arroz = Product(
            name="Arroz",
            description="Pacote 5kg",
            category="Mercearia",
            price=24.90,
            stock=30,
            promotional=True,
        )
        feijao = Product(
            name="Feijão",
            description="Pacote 1kg",
            category="Mercearia",
            price=8.49,
            stock=40,
            promotional=False,
        )
        cafe = Product(
            name="Café",
            description="Pacote 500g",
            category="Bebidas",
            price=15.90,
            stock=25,
            promotional=True,
        )
        session.add_all([arroz, feijao, cafe])
        session.flush()

        session.add_all(
            [
                InventoryMovement(
                    product_id=arroz.id,
                    type="SALE",
                    quantity=2,
                    created_at=now - timedelta(minutes=10),
                ),
                InventoryMovement(
                    product_id=feijao.id,
                    type="RESTOCK",
                    quantity=15,
                    created_at=now - timedelta(minutes=5),
                ),
                InventoryMovement(
                    product_id=arroz.id,
                    type="SALE",
                    quantity=4,
                    created_at=now,
                ),
            ]
        )
        session.commit()
        ids = {"arroz": arroz.id, "feijao": feijao.id, "cafe": cafe.id}

    return memory_session_factory, ids


def _patch_session_scope(monkeypatch, factory):
    @contextmanager
    def _scope():
        session = factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    monkeypatch.setattr(movement_routes, "session_scope", _scope)


def test_parse_product_id():
    assert parse_product_id(None) is None
    assert parse_product_id("") is None
    assert parse_product_id("   ") is None
    assert parse_product_id("abc") is None
    assert parse_product_id("0") is None
    assert parse_product_id("-3") is None
    assert parse_product_id("7") == 7


def test_list_movements_returns_most_recent_first(seeded_db):
    factory, ids = seeded_db
    with factory() as session:
        movements = list_movements(session)

    assert len(movements) == 3
    assert [m.product_id for m in movements] == [ids["arroz"], ids["feijao"], ids["arroz"]]
    assert [m.quantity for m in movements] == [4, 15, 2]


def test_list_movements_filters_by_product(seeded_db):
    factory, ids = seeded_db
    with factory() as session:
        arroz_movements = list_movements(session, product_id=ids["arroz"])
        feijao_movements = list_movements(session, product_id=ids["feijao"])
        cafe_movements = list_movements(session, product_id=ids["cafe"])

    assert len(arroz_movements) == 2
    assert all(m.product_id == ids["arroz"] for m in arroz_movements)
    assert len(feijao_movements) == 1
    assert feijao_movements[0].type == "RESTOCK"
    assert cafe_movements == []


def test_movements_page_lists_all_and_handles_empty_filter(monkeypatch, seeded_db):
    factory, _ = seeded_db
    _patch_session_scope(monkeypatch, factory)

    app = create_app()
    client = app.test_client()

    response_all = client.get("/inventory-movements")
    assert response_all.status_code == 200
    html_all = response_all.get_data(as_text=True)
    assert "Movimentações de Estoque" in html_all
    assert "Todos os produtos" in html_all
    assert "Arroz" in html_all
    assert "Feijão" in html_all

    response_empty_filter = client.get("/inventory-movements?product_id=")
    assert response_empty_filter.status_code == 200
    html_empty_filter = response_empty_filter.get_data(as_text=True)
    assert "Arroz" in html_empty_filter
    assert "Feijão" in html_empty_filter
    assert "RESTOCK" in html_empty_filter


def test_movements_page_filters_by_selected_product(monkeypatch, seeded_db):
    factory, ids = seeded_db
    _patch_session_scope(monkeypatch, factory)

    app = create_app()
    client = app.test_client()

    response = client.get(f"/inventory-movements?product_id={ids['feijao']}")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "RESTOCK" in html
    assert "SALE" not in html
    assert "Limpar filtro" in html

    api_response = client.get(f"/inventory-movements/api?product_id={ids['arroz']}")
    assert api_response.status_code == 200
    payload = api_response.get_json()
    assert len(payload) == 2
    assert all(item["productId"] == ids["arroz"] for item in payload)


def test_movements_page_handles_empty_database(monkeypatch, memory_session_factory):
    _patch_session_scope(monkeypatch, memory_session_factory)
    app = create_app()
    client = app.test_client()

    response = client.get("/inventory-movements")
    assert response.status_code == 200
    assert "Nenhuma movimentação de estoque registrada ainda." in response.get_data(as_text=True)


def test_movements_page_handles_product_without_movements(monkeypatch, seeded_db):
    factory, ids = seeded_db
    _patch_session_scope(monkeypatch, factory)
    app = create_app()
    client = app.test_client()

    response = client.get(f"/inventory-movements?product_id={ids['cafe']}")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Nenhuma movimentação encontrada para o produto" in html
    assert "Café" in html
