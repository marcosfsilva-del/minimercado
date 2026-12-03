from flask import request, url_for

from app.core.types.features import FeatureManifest, MenuItem, SlotContribution
from app.features.filtro_promocoes.routes import bp

LABEL = "Ver promoções"
ENDPOINT = "filtro_promocoes.page"


def promotions_link(**_context) -> str:
    # Na própria página de promoções o atalho é redundante: só "Voltar ao catálogo".
    if request.endpoint == ENDPOINT:
        return ""
    return (
        f'<a class="button-link" id="ver-promocoes" href="{url_for(ENDPOINT)}">'
        f"{LABEL}</a>"
    )


manifest = FeatureManifest(
    id="filtro-promocoes",
    name="Filtro de Promoções",
    blueprint=bp,
    menu=MenuItem(label=LABEL, endpoint=ENDPOINT, order=20),
    slots=[SlotContribution(slot="PRODUCT_LIST_TOOLBAR", renderer=promotions_link)],
)
