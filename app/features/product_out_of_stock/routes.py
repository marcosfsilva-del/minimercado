from flask import Blueprint, render_template

from app.core.database import session_scope
from app.core.services.market_service import list_products
from app.features.product_out_of_stock.service import EMPTY_FILTER_MESSAGE, filter_out_of_stock

bp = Blueprint(
    "product_out_of_stock",
    __name__,
    url_prefix="/esgotados",
    template_folder="templates",
)


@bp.get("")
def page():
    with session_scope() as db:
        products = filter_out_of_stock(list_products(db))
    return render_template(
        "out-of-stock.html",
        products=products,
        empty_message=EMPTY_FILTER_MESSAGE,
    )
