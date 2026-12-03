from flask import render_template

from app.core.types.features import FeatureManifest, SlotContribution
from app.features.destaque_promocional.routes import bp
from app.features.destaque_promocional.service import render_destaque


def estilos_do_destaque(**_context) -> str:
    """Injeta a folha de estilo uma única vez na página do catálogo."""
    return render_template("destaque-promocional.html")


manifest = FeatureManifest(
    id="destaque-promocional",
    name="Destaque Visual de Promoção",
    blueprint=bp,
    slots=[
        SlotContribution(slot="PRODUCT_LIST_TOOLBAR", renderer=estilos_do_destaque),
        SlotContribution(slot="PRODUCT_CARD", renderer=render_destaque),
    ],
)
