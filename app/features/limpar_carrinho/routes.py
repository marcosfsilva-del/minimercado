from flask import Blueprint, flash, redirect, render_template, session, url_for

from app.features.limpar_carrinho.service import contar_itens_carrinho, executar_limpeza

bp = Blueprint(
    "feature_025",
    __name__,
    url_prefix="/limpar-carrinho",
    template_folder="templates",
)


@bp.get("/confirmar")
def confirmar_limpeza():
    """Exibe a tela de confirmacao antes de esvaziar o carrinho (#66)."""
    if not session.get("cart"):
        return redirect(url_for("web.cart"))
    return render_template("confirmar_limpeza.html", total_itens=contar_itens_carrinho())


@bp.post("/executar")
def limpar_carrinho_action():
    """Remove todos os itens do carrinho apos confirmacao (#65, #66)."""
    if executar_limpeza():
        flash("Carrinho limpo com sucesso.")
    return redirect(url_for("web.cart"))


@bp.post("/cancelar")
def cancelar_limpeza_action():
    """Cancela a limpeza e preserva os itens atuais no carrinho (#66)."""
    flash("Limpeza do carrinho cancelada.")
    return redirect(url_for("web.cart"))


def render_botao_limpar(**_contexto) -> str:
    """Renderiza o botao 'Limpar Carrinho' no slot CART_SUMMARY (#65)."""
    confirmar_url = url_for("feature_025.confirmar_limpeza")
    return (
        '<form method="get" action="' + confirmar_url + '">'
        '<button type="submit" class="secondary full">Limpar Carrinho</button>'
        "</form>"
    )
