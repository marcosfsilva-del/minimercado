from app.core.models import Product
from app.features.filtro_promocoes.service import list_promotional_products


def test_cobre_filtro_de_promocao(dados, client):
    """Filtro de promoção: apenas itens promocionais retornam da API e da página."""
    resposta_api = client.get("/promocoes/api")
    assert resposta_api.status_code == 200
    nomes_api = {item["name"] for item in resposta_api.get_json()}
    assert nomes_api == set(dados.promocionais)

    resposta_pagina = client.get("/promocoes")
    assert resposta_pagina.status_code == 200
    for nome in dados.promocionais:
        assert nome.encode() in resposta_pagina.data
    for nome in dados.comuns:
        assert nome.encode() not in resposta_pagina.data


def test_cobre_produto_com_flag_promocional(session):
    """Produto com flag promocional aparece no resultado do filtro."""
    promo = Product(
        name="Produto Promocional Alvo",
        description="Item com flag True",
        category="Teste",
        price=1.0,
        stock=2,
        promotional=True,
    )
    comum = Product(
        name="Produto Comum Alvo",
        description="Item com flag False",
        category="Teste",
        price=1.0,
        stock=2,
        promotional=False,
    )
    session.add_all([promo, comum])
    session.commit()

    nomes = [produto.name for produto in list_promotional_products(session)]
    assert "Produto Promocional Alvo" in nomes
    assert "Produto Comum Alvo" not in nomes


def test_cobre_produto_sem_flag_promocional(session):
    """Produto sem flag promocional nunca aparece como promocional no filtro."""
    comum = Product(
        name="Produto Sem Flag Promocional",
        description="Item sem promoção",
        category="Teste",
        price=5.0,
        stock=1,
        promotional=False,
    )
    session.add(comum)
    session.commit()

    promocionais = list_promotional_products(session)
    assert "Produto Sem Flag Promocional" not in [produto.name for produto in promocionais]
    assert all(produto.promotional for produto in promocionais)
