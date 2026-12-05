from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.models import InventoryMovement

MOVEMENT_TYPE_LABELS = {
    "SALE": "Venda",
    "RESTOCK": "Reposição",
}


def parse_product_id(raw_value: str | None) -> int | None:
    if not raw_value:
        return None
    stripped = raw_value.strip()
    if not stripped:
        return None
    try:
        parsed = int(stripped)
    except ValueError:
        return None
    return parsed if parsed > 0 else None


def list_movements(
    session: Session,
    product_id: int | None = None,
) -> list[InventoryMovement]:
    stmt = (
        select(InventoryMovement)
        .options(joinedload(InventoryMovement.product))
        .order_by(InventoryMovement.created_at.desc(), InventoryMovement.id.desc())
    )
    if product_id is not None:
        stmt = stmt.where(InventoryMovement.product_id == product_id)
    return list(session.scalars(stmt))


def movement_type_label(movement_type: str) -> str:
    return MOVEMENT_TYPE_LABELS.get(movement_type.upper(), movement_type)


def movement_to_dict(movement: InventoryMovement) -> dict[str, object]:
    return {
        "id": movement.id,
        "productId": movement.product_id,
        "productName": movement.product.name if movement.product else None,
        "type": movement.type,
        "quantity": movement.quantity,
        "createdAt": movement.created_at.isoformat() if movement.created_at else None,
    }
