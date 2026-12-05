from flask import Blueprint, jsonify, render_template, request

from app.core.database import session_scope
from app.core.services.market_service import list_products
from app.features.inventory_movements.service import (
    list_movements,
    movement_to_dict,
    movement_type_label,
    parse_product_id,
)

bp = Blueprint(
    "inventory_movements",
    __name__,
    url_prefix="/inventory-movements",
    template_folder="templates",
)


@bp.get("")
def page():
    selected_product_id = parse_product_id(request.args.get("product_id"))
    with session_scope() as db:
        products = list_products(db)
        movements = list_movements(db, product_id=selected_product_id)

    selected_product = next(
        (product for product in products if product.id == selected_product_id),
        None,
    )
    return render_template(
        "inventory-movements.html",
        products=products,
        movements=movements,
        selected_product_id=selected_product_id,
        selected_product=selected_product,
        movement_type_label=movement_type_label,
    )


@bp.get("/api")
def api():
    selected_product_id = parse_product_id(request.args.get("product_id"))
    with session_scope() as db:
        movements = list_movements(db, product_id=selected_product_id)
    return jsonify([movement_to_dict(movement) for movement in movements])
