from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.database import Base
from app.core.models import Customer, Order
from app.features.ultima_compra_cliente.service import (
    get_last_purchase,
    get_last_purchase_by_name,
    get_order_by_id,
    list_customer_names,
    status,
)


def create_test_session() -> Session:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return Session(engine)


def test_status():
    assert status() == {"feature": "ultima-compra-cliente", "status": "ok"}


def test_list_customer_names_includes_customers_and_orders():
    with create_test_session() as session:
        customer = Customer(name="Maria")
        order = Order(customer_name="João", total=100.0)

        session.add_all([customer, order])
        session.flush()

        result = list_customer_names(session)

        assert result == ["João", "Maria"]


def test_list_customer_names_returns_empty_list():
    with create_test_session() as session:
        result = list_customer_names(session)

        assert result == []


def test_list_customer_names_removes_duplicates_and_sorts():
    with create_test_session() as session:
        session.add_all(
            [
                Customer(name="Maria"),
                Customer(name="João"),
                Order(customer_name="João", total=100.0),
                Order(customer_name="João", total=200.0),
                Order(customer_name="Ana", total=50.0),
            ]
        )
        session.flush()

        result = list_customer_names(session)

        assert result == ["Ana", "João", "Maria"]


def test_list_customer_names_ignores_invalid_names():
    with create_test_session() as session:
        session.add_all(
            [
                Customer(name="Maria"),
                Customer(name=""),
                Customer(name="   "),
                Order(customer_name=None, total=100.0),
                Order(customer_name="", total=50.0),
                Order(customer_name="   ", total=30.0),
            ]
        )
        session.flush()

        result = list_customer_names(session)

        assert result == ["Maria"]


def test_get_last_purchase_by_name_without_customer_record():
    with create_test_session() as session:
        order = Order(customer_name="João", total=100.0)

        session.add(order)
        session.flush()

        result = get_last_purchase_by_name(session, "João")

        assert result is not None
        assert result.id == order.id
        assert result.total == 100.0


def test_get_last_purchase_by_name_returns_none_without_orders():
    with create_test_session() as session:
        customer = Customer(name="Maria")

        session.add(customer)
        session.flush()

        result = get_last_purchase_by_name(session, "Maria")

        assert result is None


def test_get_last_purchase_by_name_returns_most_recent_order():
    with create_test_session() as session:
        older_order = Order(
            customer_name="João",
            total=50.0,
            created_at=datetime(2026, 9, 1, 10, 0),
        )

        newer_order = Order(
            customer_name="João",
            total=150.0,
            created_at=datetime(2026, 9, 20, 10, 0),
        )

        other_customer_order = Order(
            customer_name="Ana",
            total=300.0,
            created_at=datetime(2026, 9, 25, 10, 0),
        )

        session.add_all(
            [older_order, newer_order, other_customer_order]
        )
        session.flush()

        result = get_last_purchase_by_name(session, "João")

        assert result is not None
        assert result.id == newer_order.id
        assert result.created_at == newer_order.created_at
        assert result.total == 150.0


def test_get_last_purchase_by_name_breaks_tie_by_order_id():
    with create_test_session() as session:
        purchase_date = datetime(2026, 9, 20, 10, 0)

        first_order = Order(
            customer_name="João",
            total=50.0,
            created_at=purchase_date,
        )

        second_order = Order(
            customer_name="João",
            total=100.0,
            created_at=purchase_date,
        )

        session.add(first_order)
        session.flush()

        session.add(second_order)
        session.flush()

        result = get_last_purchase_by_name(session, "João")

        assert second_order.id > first_order.id
        assert result is not None
        assert result.id == second_order.id


def test_get_last_purchase_returns_none_when_customer_has_no_orders():
    with create_test_session() as session:
        customer = Customer(name="João")
        session.add(customer)
        session.flush()

        result = get_last_purchase(session, customer)

        assert result is None


def test_get_last_purchase_returns_customer_order():
    with create_test_session() as session:
        customer = Customer(name="João")
        order = Order(
            customer_name="João",
            total=100.0,
            created_at=datetime(2026, 9, 10, 10, 0),
        )

        session.add_all([customer, order])
        session.flush()

        result = get_last_purchase(session, customer)

        assert result is not None
        assert result.id == order.id
        assert result.created_at == order.created_at


def test_get_last_purchase_returns_most_recent_order():
    with create_test_session() as session:
        customer = Customer(name="João")

        older_order = Order(
            customer_name="João",
            total=50.0,
            created_at=datetime(2026, 9, 1, 10, 0),
        )

        newer_order = Order(
            customer_name="João",
            total=150.0,
            created_at=datetime(2026, 9, 20, 10, 0),
        )

        other_customer_order = Order(
            customer_name="Ana",
            total=300.0,
            created_at=datetime(2026, 9, 25, 10, 0),
        )

        session.add_all(
            [
                customer,
                older_order,
                newer_order,
                other_customer_order,
            ]
        )
        session.flush()

        result = get_last_purchase(session, customer)

        assert result is not None
        assert result.id == newer_order.id
        assert result.created_at == newer_order.created_at


def test_get_order_by_id_returns_correct_order():
    with create_test_session() as session:
        first_order = Order(
            customer_name="João",
            total=100.0,
        )

        second_order = Order(
            customer_name="Maria",
            total=200.0,
        )

        session.add_all([first_order, second_order])
        session.flush()

        result = get_order_by_id(session, first_order.id)

        assert result is not None
        assert result.id == first_order.id
        assert result.customer_name == "João"
        assert result.total == 100.0

def test_get_order_by_id_returns_none_when_order_does_not_exist():
    with create_test_session() as session:
        order = Order(
            customer_name="João",
            total=100.0,
        )

        session.add(order)
        session.flush()

        result = get_order_by_id(session, order.id + 1)

        assert result is None
