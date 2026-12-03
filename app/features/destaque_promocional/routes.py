"""A feature contribui apenas com slots; não expõe rotas próprias."""

from flask import Blueprint

bp = Blueprint(
    "destaque_promocional",
    __name__,
    template_folder="templates",
)
