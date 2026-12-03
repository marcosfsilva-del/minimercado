from app.features.filtro_promocoes.service import list_promotional_products


def test_existe_acao_ver_promocoes(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b'id="ver-promocoes"' in response.data
    assert b'href="/promocoes"' in response.data


def test_pagina_de_promocoes_responde_200(client):
    assert client.get("/promocoes").status_code == 200


def test_pagina_de_promocoes_nao_repete_atalho_ver_promocoes(client):
    response = client.get("/promocoes")

    assert b'id="ver-promocoes"' not in response.data
    assert b'id="voltar-catalogo"' in response.data


def test_apenas_produtos_promocionais_aparecem(dados, client):
    response = client.get("/promocoes")

    for nome in dados.promocionais:
        assert nome.encode() in response.data
    for nome in dados.comuns:
        assert nome.encode() not in response.data


def test_pagina_nao_omite_promocionais(dados, client):
    response = client.get("/promocoes")

    assert response.text.count("Adicionar ao carrinho") == len(dados.promocionais)


def test_usuario_volta_ao_catalogo_completo(dados, client):
    promocoes = client.get("/promocoes")

    assert b'id="voltar-catalogo"' in promocoes.data
    assert b'href="/"' in promocoes.data

    catalogo = client.get("/")

    assert catalogo.status_code == 200
    for nome in dados.promocionais + dados.comuns:
        assert nome.encode() in catalogo.data


def test_pagina_avisa_quando_nao_ha_promocionais(dados, sem_promocoes, client):
    response = client.get("/promocoes")

    assert b"Nenhum produto promocional no momento." in response.data
    for nome in dados.comuns:
        assert nome.encode() not in response.data


def test_servico_lista_somente_promocionais(dados, session):
    nomes = [produto.name for produto in list_promotional_products(session)]

    assert sorted(nomes) == sorted(dados.promocionais)


def test_servico_ordena_por_nome(dados, session):
    nomes = [produto.name for produto in list_promotional_products(session)]

    assert nomes == sorted(dados.promocionais)


def test_servico_retorna_lista_vazia_sem_promocionais(sem_promocoes, session):
    assert list_promotional_products(session) == []


def test_api_lista_somente_promocionais(dados, client):
    response = client.get("/promocoes/api")

    assert response.status_code == 200
    payload = response.get_json()
    assert sorted(item["name"] for item in payload) == sorted(dados.promocionais)
    assert all(item["promotional"] is True for item in payload)


def test_api_devolve_lista_vazia_sem_promocionais(sem_promocoes, client):
    assert client.get("/promocoes/api").get_json() == []


def test_promocao_criada_depois_aparece_na_pagina(dados, criar_promocao, client):
    criar_promocao("Biscoito Promo")

    response = client.get("/promocoes")

    assert b"Biscoito Promo" in response.data
    assert response.text.count("Adicionar ao carrinho") == len(dados.promocionais) + 1


def test_promocao_criada_depois_aparece_na_api(dados, criar_promocao, client):
    criar_promocao("Biscoito Promo")

    payload = client.get("/promocoes/api").get_json()

    assert len(payload) == len(dados.promocionais) + 1
    assert "Biscoito Promo" in [item["name"] for item in payload]
    assert all(item["promotional"] is True for item in payload)


def test_promocao_criada_depois_entra_na_ordem_alfabetica(
    criar_promocao, session
):
    criar_promocao("Biscoito Promo")

    nomes = [produto.name for produto in list_promotional_products(session)]

    assert nomes == ["Arroz Promo", "Biscoito Promo", "Cafe Promo"]


def test_promocao_desativada_some_da_pagina(dados, desativar_promocao, client):
    desativar_promocao("Arroz Promo")

    response = client.get("/promocoes")

    assert b"Arroz Promo" not in response.data
    assert b"Cafe Promo" in response.data
    assert response.text.count("Adicionar ao carrinho") == len(dados.promocionais) - 1


def test_promocao_desativada_continua_no_catalogo(dados, desativar_promocao, client):
    desativar_promocao("Arroz Promo")

    response = client.get("/")

    assert b"Arroz Promo" in response.data
