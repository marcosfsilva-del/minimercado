from flask import Blueprint, jsonify, render_template, request

from app.core.database import session_scope
from app.core.services.market_service import list_products, product_to_dict
from app.features.ordenar_nome.service import normalizar_ordem, ordenar_por_nome

bp = Blueprint("ordenar_nome", __name__, url_prefix="/ordenar-nome", template_folder="templates")


@bp.get("")
def page():
    ordem = normalizar_ordem(request.args.get("ordem"))
    with session_scope() as db:
        produtos = ordenar_por_nome(list_products(db), ordem)
        return render_template("ordenar-nome.html", products=produtos, ordem=ordem)


@bp.get("/api")
def api():
    ordem = normalizar_ordem(request.args.get("ordem"))
    with session_scope() as db:
        produtos = ordenar_por_nome(list_products(db), ordem)
        return jsonify({"ordem": ordem, "produtos": [product_to_dict(p) for p in produtos]})
