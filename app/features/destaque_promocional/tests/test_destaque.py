import re

from sqlalchemy import select

from app.core.models import Product
from app.features.destaque_promocional.service import (
    CLASSE_DESTAQUE,
    produto_tem_destaque,
    render_destaque,
)


def cards_por_nome(html: str) -> dict[str, str]:
    """Separa os <article class="card"> do catálogo pelo nome do produto."""
    cards = {}
    for bloco in html.split('<article class="card">')[1:]:
        nome = re.search(r"<h3>(.*?)</h3>", bloco)
        if nome:
            cards[nome.group(1)] = bloco
    return cards


def test_produto_promocional_recebe_destaque_no_catalogo(dados, client):
    cards = cards_por_nome(client.get("/").text)

    for nome in dados.promocionais:
        assert CLASSE_DESTAQUE in cards[nome]
        assert 'data-promocional="true"' in cards[nome]


def test_produto_comum_nao_recebe_destaque_no_catalogo(dados, client):
    cards = cards_por_nome(client.get("/").text)

    for nome in dados.comuns:
        assert CLASSE_DESTAQUE not in cards[nome]
        assert "data-promocional" not in cards[nome]


def test_destaque_aparece_uma_vez_por_produto_promocional(dados, client):
    html = client.get("/").text

    assert html.count('data-promocional="true"') == len(dados.promocionais)


def test_estilos_do_destaque_sao_incluidos_uma_vez(client):
    html = client.get("/").text

    assert html.count("card:has(.promo-destaque)") == 1


def test_estilos_do_destaque_tem_regra_para_telas_pequenas(client):
    html = client.get("/").text

    assert "@media (max-width: 760px)" in html
    assert "overflow-wrap: anywhere" in html


def test_servico_nao_gera_destaque_para_produto_comum(dados, session):
    produto = session.scalar(select(Product).where(Product.name == dados.comuns[0]))

    assert produto_tem_destaque(produto) is False
    assert render_destaque(produto) == ""


def test_servico_gera_destaque_para_produto_promocional(dados, session):
    produto = session.scalar(select(Product).where(Product.name == dados.promocionais[0]))

    assert produto_tem_destaque(produto) is True
    html = render_destaque(produto)
    assert CLASSE_DESTAQUE in html
    assert 'data-promocional="true"' in html


def test_promocao_criada_depois_recebe_destaque(criar_promocao, client):
    criar_promocao("Biscoito Promo")

    cards = cards_por_nome(client.get("/").text)

    assert "Biscoito Promo" in cards
    assert CLASSE_DESTAQUE in cards["Biscoito Promo"]


def test_promocao_desativada_perde_o_destaque(desativar_promocao, client):
    desativar_promocao("Arroz Promo")

    cards = cards_por_nome(client.get("/").text)

    assert CLASSE_DESTAQUE not in cards["Arroz Promo"]


def test_destaque_aparece_na_pagina_de_promocoes(dados, client):
    html = client.get("/promocoes").text

    assert html.count('data-promocional="true"') == len(dados.promocionais)
    assert "Oferta especial" in html
    assert html.count("card:has(.promo-destaque)") == 1


def test_destaque_e_posicionado_antes_do_nome_do_produto(client):
    html = client.get("/").text

    assert "order: -1" in html
