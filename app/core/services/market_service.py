from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.models import InventoryMovement, Order, OrderItem, Product


def list_products(session: Session) -> list[Product]:
    return list(session.scalars(select(Product).order_by(Product.name)))


def filter_products_by_price(
    session: Session,
    min_price: float | None = None,
    max_price: float | None = None,
) -> list[Product]:
    query = select(Product).order_by(Product.name)
    if min_price is not None:
        query = query.where(Product.price >= min_price)
    if max_price is not None:
        query = query.where(Product.price <= max_price)
    return list(session.scalars(query))


def list_orders(session: Session) -> list[Order]:
    return list(session.scalars(select(Order).order_by(Order.created_at.desc())))


def orders_summary(session: Session) -> dict[str, float | int]:
    total_orders, total_revenue = session.execute(
        select(func.count(Order.id), func.coalesce(func.sum(Order.total), 0.0))
    ).one()
    average_ticket = round(total_revenue / total_orders, 2) if total_orders else 0.0
    return {
        "totalOrders": total_orders,
        "totalRevenue": round(total_revenue, 2),
        "averageTicket": average_ticket,
    }


def create_order(
    session: Session,
    items: list[dict[str, int]],
    customer_name: tuple[str, None] = None,
) -> Order:
    if not items:
        raise ValueError("Pedido precisa ter pelo menos um item.")

    product_ids = [item["product_id"] for item in items]
    products = session.scalars(select(Product).where(Product.id.in_(product_ids))).all()
    product_by_id = {product.id: product for product in products}

    order_items: list[OrderItem] = []
    total = 0.0

    for item in items:
        product = product_by_id.get(item["product_id"])
        quantity = item["quantity"]

        if product is None:
            raise ValueError(f"Produto não encontrado: {item['product_id']}")
        if quantity < 1:
            raise ValueError("Quantidade deve ser maior que zero.")
        if quantity > product.stock:
            raise ValueError(f"Estoque insuficiente para {product.name}.")

        subtotal = product.price * quantity
        total += subtotal
        order_items.append(
            OrderItem(
                product_id=product.id,
                quantity=quantity,
                unit_price=product.price,
                subtotal=subtotal,
            )
        )

    order = Order(customer_name=customer_name or None, total=total, items=order_items)
    session.add(order)

    for item in items:
        product = product_by_id[item["product_id"]]
        product.stock -= item["quantity"]
        session.add(
            InventoryMovement(product_id=product.id, type="SALE", quantity=item["quantity"])
        )

    session.flush()
    return order


def product_to_dict(product: Product) -> dict[str, object]:
    return {
        "id": product.id,
        "name": product.name,
        "description": product.description,
        "category": product.category,
        "price": product.price,
        "stock": product.stock,
        "promotional": product.promotional,
    }


def order_to_dict(order: Order) -> dict[str, object]:
    return {
        "id": order.id,
        "customerName": order.customer_name,
        "total": order.total,
        "createdAt": order.created_at.isoformat(),
        "items": [
            {
                "id": item.id,
                "productId": item.product_id,
                "quantity": item.quantity,
                "unitPrice": item.unit_price,
                "subtotal": item.subtotal,
                "product": product_to_dict(item.product),
            }
            for item in order.items
        ],
    }
