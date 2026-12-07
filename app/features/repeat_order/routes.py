from flask import Blueprint, abort, flash, redirect, session, url_for

from app.core.database import session_scope
from app.features.repeat_order.service import repeat_order

bp = Blueprint("repeat_order", __name__, url_prefix="/repeat-order")


def build_messages(result: dict[str, list[str]]) -> list[str]:
    """Monta os avisos exibidos ao usuário depois de repetir um pedido."""
    messages: list[str] = []

    if result["unavailable"]:
        names = ", ".join(result["unavailable"])
        messages.append(f"Sem estoque, não adicionados ao carrinho: {names}.")
    if result["adjusted"]:
        names = ", ".join(result["adjusted"])
        messages.append(f"Quantidade ajustada ao estoque disponível: {names}.")
    if result["added"] and not messages:
        messages.append("Itens do pedido adicionados ao carrinho.")
    elif result["added"]:
        messages.append("Os demais itens foram adicionados ao carrinho.")
    if not result["added"] and not result["adjusted"]:
        messages.append("Nenhum item do pedido está disponível no momento.")

    return messages


@bp.post("/<int:order_id>")
def repeat(order_id: int):
    cart = session.setdefault("cart", {})
    with session_scope() as db:
        try:
            result = repeat_order(db, order_id, cart)
        except ValueError:
            abort(404)
    session.modified = True

    for message in build_messages(result):
        flash(message)
    return redirect(url_for("web.cart"))