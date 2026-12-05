
from unittest.mock import MagicMock

import pytest

from app.core.models import Product
from app.core.services.market_service import create_order


def test_create_order_rejects_empty_items():
    with pytest.raises(ValueError, match="pelo menos um item"):
        create_order(session=None, items=[])  # type: ignore[arg-type]


def create_test_session(price):
    session = MagicMock()

    product = Product(
        id=1,
        name="Produto teste",
        price=price,
        stock=10,
    )

    session.scalars.return_value.all.return_value = [product]

    return session, product


def test_order_below_minimum():
    session, product = create_test_session(19.99)

    with pytest.raises(ValueError, match="valor mínimo"):
        create_order(
            session=session,
            items=[{"product_id": 1, "quantity": 1}],
        )

    assert product.stock == 10
    session.add.assert_not_called()
    session.flush.assert_not_called()


def test_order_equal_minimum():
    session, product = create_test_session(20.00)

    order = create_order(
        session=session,
        items=[{"product_id": 1, "quantity": 1}],
    )

    assert order.total == 20.00
    assert product.stock == 9
    session.flush.assert_called_once()


def test_order_above_minimum():
    session, product = create_test_session(25.00)

    order = create_order(
        session=session,
        items=[{"product_id": 1, "quantity": 1}],
    )

    assert order.total == 25.00
    assert product.stock == 9
    session.flush.assert_called_once()
