from flask import Blueprint, jsonify, render_template, request

from app.core.database import session_scope
from app.features.ultima_compra_cliente.service import (
    get_last_purchase_by_name,
    list_customer_names,
    status,
)

bp = Blueprint(
    "ultima_compra_cliente",
    __name__,
    url_prefix="/ultima-compra-cliente",
    template_folder="templates",
    static_folder="static",
)


@bp.get("")
def page():
    selected_customer = request.args.get("customer")

    with session_scope() as session:
        customers = list_customer_names(session)
        last_purchase = None

        if selected_customer in customers:
            last_purchase = get_last_purchase_by_name(
                session, selected_customer
            )

        return render_template(
            "ultima-compra-cliente.html",
            customers=customers,
            selected_customer=selected_customer,
            last_purchase=last_purchase,
        )


@bp.get("/api")
def api():
    return jsonify(status())
