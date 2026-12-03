from app.core.models import Product

CLASSE_DESTAQUE = "promo-destaque"
TEXTO_SELO = "Oferta especial"
TEXTO_DESTAQUE = "Produto em promoção"


def produto_tem_destaque(product: Product) -> bool:
    """Somente produtos com a flag promocional recebem o destaque visual."""
    return bool(product.promotional)


def render_destaque(product: Product) -> str:
    """HTML injetado no slot PRODUCT_CARD do catálogo."""
    if not produto_tem_destaque(product):
        return ""
    return (
        f'<div class="{CLASSE_DESTAQUE}" data-promocional="true" role="note">'
        f'<span class="{CLASSE_DESTAQUE}__selo">{TEXTO_SELO}</span>'
        f'<span class="{CLASSE_DESTAQUE}__texto">{TEXTO_DESTAQUE}</span>'
        "</div>"
    )
