from app.core import create_app
from app.features.ordenar_nome.service import normalizar_ordem, ordenar_por_nome

PRODUTOS = [
    {"name": "banana"},
    {"name": "Água Mineral"},
    {"name": "Café"},
    {"name": "arroz"},
]


def _nomes(produtos):
    return [p["name"] for p in produtos]


def test_ordena_de_a_a_z():
    resultado = ordenar_por_nome(PRODUTOS, "asc")
    assert _nomes(resultado) == ["Água Mineral", "arroz", "banana", "Café"]


def test_ordena_de_z_a_a():
    resultado = ordenar_por_nome(PRODUTOS, "desc")
    assert _nomes(resultado) == ["Café", "banana", "arroz", "Água Mineral"]


def test_ordem_invalida_usa_a_a_z():
    assert normalizar_ordem("qualquer") == "asc"
    assert normalizar_ordem(None) == "asc"
    assert normalizar_ordem("DESC") == "desc"


def test_nao_altera_lista_original():
    copia = list(PRODUTOS)
    ordenar_por_nome(PRODUTOS, "desc")
    assert PRODUTOS == copia


def test_pagina_ordenada_responde():
    client = create_app().test_client()

    for ordem in ("asc", "desc"):
        response = client.get(f"/ordenar-nome?ordem={ordem}")
        assert response.status_code == 200
        assert "Catálogo ordenado por nome".encode() in response.data


def test_catalogo_tem_controle_de_ordenacao():
    client = create_app().test_client()

    response = client.get("/")

    assert b"Ordenar por nome" in response.data


def test_api_retorna_ordem():
    client = create_app().test_client()

    response = client.get("/ordenar-nome/api?ordem=desc")

    assert response.status_code == 200
    assert response.get_json()["ordem"] == "desc"
