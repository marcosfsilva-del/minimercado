import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.database import Base
from app.core.models import Product
from app.core.services.market_service import create_order

ITEMS = [{"product_id": 1, "quantity": 1}]


@pytest.fixture()
def db():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(
            Product(
                name="Arroz",
                description="Pacote 5kg",
                category="Mercearia",
                price=20.0,
                stock=10,
            )
        )
        session.commit()
        yield session


def test_entrega_registra_forma_e_endereco(db):
    order = create_order(
        db, ITEMS, "Ana", delivery_method="entrega", delivery_address="Rua A, 10"
    )

    assert order.delivery_method == "entrega"
    assert order.delivery_address == "Rua A, 10"


def test_retirada_nao_exige_endereco(db):
    order = create_order(db, ITEMS, "Ana", delivery_method="retirada")

    assert order.delivery_method == "retirada"
    assert order.delivery_address is None


def test_entrega_sem_endereco_e_rejeitada(db):
    with pytest.raises(ValueError, match="Endereço"):
        create_order(
            db, ITEMS, "Ana", delivery_method="entrega", delivery_address="   "
        )


def test_forma_de_entrega_invalida_e_rejeitada(db):
    with pytest.raises(ValueError, match="inválida"):
        create_order(db, ITEMS, "Ana", delivery_method="drone")