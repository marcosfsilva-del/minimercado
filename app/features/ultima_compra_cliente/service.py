from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.models import Customer, Order


def status() -> dict[str, str]:
    return {"feature": "ultima-compra-cliente", "status": "ok"}


def list_customer_names(session: Session) -> list[str]:
    statement = select(Customer.name).union(
        select(Order.customer_name)
    )

    names = session.scalars(statement)

    return sorted(name for name in names if name and name.strip())


def get_last_purchase_by_name(session: Session, customer_name: str) -> Order | None:
    statement = (
        select(Order)
        .where(Order.customer_name == customer_name)
        .order_by(Order.created_at.desc(), Order.id.desc())
        .limit(1)
    )

    return session.scalar(statement)


def get_last_purchase(session: Session, customer: Customer) -> Order | None:
    return get_last_purchase_by_name(session, customer.name)

def get_order_by_id(session: Session, order_id: int) -> Order | None:
    return session.get(Order, order_id)
