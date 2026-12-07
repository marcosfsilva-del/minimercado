from flask import url_for

from app.core.types.features import FeatureManifest, MenuItem, SlotContribution
from app.features.ordenar_nome.routes import bp


def controle_ordenacao(**_context) -> str:
    """Controle exibido na barra do catálogo para ordenar por nome."""
    az = url_for("ordenar_nome.page", ordem="asc")
    za = url_for("ordenar_nome.page", ordem="desc")
    return (
        '<span class="muted">Ordenar por nome:</span> '
        f'<a class="button-link" href="{az}">A → Z</a> '
        f'<a class="button-link" href="{za}">Z → A</a>'
    )


manifest = FeatureManifest(
    id="ordenar-nome",
    name="Ordenar por Nome",
    blueprint=bp,
    menu=MenuItem(label="Ordenar por Nome", endpoint="ordenar_nome.page", order=50),
    slots=[SlotContribution(slot="PRODUCT_LIST_TOOLBAR", renderer=controle_ordenacao)],
)
