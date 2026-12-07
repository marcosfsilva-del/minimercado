import pytest

from app.core import create_app
from app.core.database import session_scope
from app.core.services.market_service import create_order, orders_summary
from scripts.seed_database import main as seed_database


@pytest.fixture()
def client():
    app = create_app()
    seed_database()
    return app.test_client()


def test_summary_endpoint_returns_expected_fields(client):
    response = client.get("/api/orders/summary")

    assert response.status_code == 200
    data = response.get_json()
    assert set(data) == {"totalOrders", "totalRevenue", "averageTicket"}


def test_summary_reflects_a_new_order(client):
    with session_scope() as db:
        before = orders_summary(db)
    with session_scope() as db:
        order = create_order(db, [{"product_id": 7, "quantity": 2}], "Teste Resumo")
        order_total = order.total

    data = client.get("/api/orders/summary").get_json()

    assert data["totalOrders"] == before["totalOrders"] + 1
    assert data["totalRevenue"] == pytest.approx(before["totalRevenue"] + order_total, abs=0.01)
    assert data["averageTicket"] == pytest.approx(
        data["totalRevenue"] / data["totalOrders"], abs=0.01
    )


def test_average_ticket_is_zero_without_orders():
    class FakeResult:
        def one(self):
            return (0, 0.0)

    class FakeSession:
        def execute(self, *_args, **_kwargs):
            return FakeResult()

    assert orders_summary(FakeSession()) == {
        "totalOrders": 0,
        "totalRevenue": 0.0,
        "averageTicket": 0.0,
    }
