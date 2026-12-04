from flask import url_for

from app.core.models import Product
from app.core.types.features import FeatureManifest, SlotContribution
from app.features.product_out_of_stock.routes import bp
from app.features.product_out_of_stock.service import out_of_stock_label

FILTER_LABEL = "Ver esgotados"


def product_card_badge(*, product: Product) -> str:
    label = out_of_stock_label(product.stock)
    if label is None:
        return ""
    return f'<span class="badge" role="status">{label}</span>'


def out_of_stock_filter_link(**_context) -> str:
    href = url_for("product_out_of_stock.page")
    return f'<a class="button-link" id="ver-esgotados" href="{href}">{FILTER_LABEL}</a>'


manifest = FeatureManifest(
    id="product-out-of-stock",
    name="Produtos Esgotados",
    blueprint=bp,
    slots=[
        SlotContribution(slot="PRODUCT_CARD", renderer=product_card_badge),
        SlotContribution(slot="PRODUCT_LIST_TOOLBAR", renderer=out_of_stock_filter_link),
    ],
)
