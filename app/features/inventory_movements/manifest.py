from app.core.types.features import FeatureManifest, MenuItem
from app.features.inventory_movements.routes import bp

manifest = FeatureManifest(
    id="inventory-movements",
    name="Movimentações de Estoque",
    blueprint=bp,
    menu=MenuItem(label="Movimentações", endpoint="inventory_movements.page", order=40),
    slots=[],
)
