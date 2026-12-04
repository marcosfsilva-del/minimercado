from collections.abc import Iterable

from app.core.models import Product

OUT_OF_STOCK_LABEL = "Esgotado"
EMPTY_FILTER_MESSAGE = "Nenhum produto esgotado no momento."


def is_out_of_stock(stock: int) -> bool:
    return stock <= 0


def out_of_stock_label(stock: int) -> str | None:
    if is_out_of_stock(stock):
        return OUT_OF_STOCK_LABEL
    return None


def filter_out_of_stock(products: Iterable[Product]) -> list[Product]:
    return [product for product in products if is_out_of_stock(product.stock)]
