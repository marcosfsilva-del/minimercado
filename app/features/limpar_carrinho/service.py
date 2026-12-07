from flask import session


class CarrinhoCleanerService:
    """Gerencia a limpeza e a contagem de itens do carrinho na sessao Flask."""

    CART_SESSION_KEY = "cart"

    def contar_itens(self) -> int:
        """Retorna a quantidade total de unidades presentes no carrinho."""
        cart = session.get(self.CART_SESSION_KEY) or {}
        return sum(int(qty) for qty in cart.values())

    def limpar(self) -> bool:
        """Esvazia o carrinho da sessao atual, mantendo a chave da sessao.

        Retorna True quando existia um carrinho na sessao e False quando o
        usuario ainda nao tinha uma sessao de carrinho iniciada.
        """
        cart = session.get(self.CART_SESSION_KEY)
        if cart is None:
            return False

        cart.clear()
        session.modified = True
        return True


def contar_itens_carrinho() -> int:
    """Retorna a quantidade total de itens no carrinho da sessao atual."""
    return CarrinhoCleanerService().contar_itens()


def executar_limpeza() -> bool:
    """Esvazia o carrinho da sessao atual utilizando CarrinhoCleanerService."""
    return CarrinhoCleanerService().limpar()
