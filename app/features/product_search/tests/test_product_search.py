from types import SimpleNamespace

from app.core import create_app
from app.features.product_search.service import search_products, status


def test_status():
    assert status() == {"feature": "product-search", "status": "ok"}


def test_search_products_by_name():
    products = [
        SimpleNamespace(name="Arroz Branco", description="Pacote 5kg"),
        SimpleNamespace(name="Feijão Preto", description="Pacote 1kg"),
        SimpleNamespace(name="Macarrão Espaguete", description="Pacote 500g"),
    ]

    results = search_products(products, "arroz")
    assert len(results) == 1
    assert results[0].name == "Arroz Branco"

    results_upper = search_products(products, "FEIJÃO")
    assert len(results_upper) == 1
    assert results_upper[0].name == "Feijão Preto"


def test_search_products_by_description():
    products = [
        SimpleNamespace(name="Arroz Branco", description="Grãos selecionados tipo 1 pacote 5kg"),
        SimpleNamespace(name="Feijão Preto", description="Ideal para feijoada 1kg"),
        SimpleNamespace(name="Café", description="Torrado e moído tradicional 500g"),
    ]

    results = search_products(products, "feijoada")
    assert len(results) == 1
    assert results[0].name == "Feijão Preto"


def test_search_products_case_insensitive_name_and_description():
    products = [
        SimpleNamespace(name="Leite Integral", description="Caixa UHT 1 Litro"),
        SimpleNamespace(name="Sabonete", description="Fragrância Lavanda Suave"),
    ]

    assert [p.name for p in search_products(products, "LEITE")] == ["Leite Integral"]
    assert [p.name for p in search_products(products, "leite")] == ["Leite Integral"]
    assert [p.name for p in search_products(products, "LAVANDA")] == ["Sabonete"]
    assert [p.name for p in search_products(products, "uHt")] == ["Leite Integral"]


def test_search_products_matches_name_or_description_without_duplicates():
    products = [
        SimpleNamespace(name="Café Especial", description="Café torrado e moído 500g"),
        SimpleNamespace(name="Filtro", description="Filtro de papel para café"),
        SimpleNamespace(name="Açúcar", description="Açúcar refinado 1kg"),
    ]

    results = search_products(products, "café")
    assert [p.name for p in results] == ["Café Especial", "Filtro"]


def test_search_products_supports_dicts_and_missing_fields():
    products = [
        {"name": "Biscoito", "description": "Recheado de chocolate"},
        {"name": "Água Mineral", "description": None},
        SimpleNamespace(name="Sal Refinado"),
    ]

    assert search_products(products, "CHOCOLATE") == [products[0]]
    assert search_products(products, "mineral") == [products[1]]
    assert search_products(products, "refinado") == [products[2]]


def test_search_products_hides_unmatched():
    products = [
        SimpleNamespace(name="Arroz Branco", description="Pacote 5kg"),
        SimpleNamespace(name="Feijão Preto", description="Pacote 1kg"),
    ]

    results = search_products(products, "chocolate")
    assert len(results) == 0


def test_search_products_empty_returns_all():
    products = [
        SimpleNamespace(name="Arroz Branco", description="Pacote 5kg"),
        SimpleNamespace(name="Feijão Preto", description="Pacote 1kg"),
    ]

    assert search_products(products, "") == products
    assert search_products(products, "   ") == products
    assert search_products(products, None) == products


def test_catalog_renders_search_toolbar():
    app = create_app()
    client = app.test_client()

    response = client.get("/")
    assert response.status_code == 200
    html = response.data.decode("utf-8")
    assert 'id="product-search-input"' in html
    assert "Buscar produto por nome ou descrição..." in html
    assert ".card-head h3" in html
    assert ".card-head p" in html
    assert "product-grid" in html


def _sample_products():
    return [
        SimpleNamespace(
            id=1,
            name="Arroz Branco",
            description="Grãos nobres pacote 5kg",
            category="Mercearia",
            price=24.90,
            stock=10,
            promotional=False,
        ),
        SimpleNamespace(
            id=2,
            name="Achocolatado",
            description="Bebida láctea sabor cacau",
            category="Bebidas",
            price=9.50,
            stock=5,
            promotional=True,
        ),
    ]


def test_product_search_routes_filter_by_name_and_description(monkeypatch):
    sample_products = _sample_products()
    monkeypatch.setattr(
        "app.features.product_search.routes.list_products", lambda _db: sample_products
    )

    app = create_app()
    client = app.test_client()

    api_by_name = client.get("/product-search/api?q=ARROZ")
    assert api_by_name.status_code == 200
    assert [item["name"] for item in api_by_name.get_json()] == ["Arroz Branco"]

    api_by_desc = client.get("/product-search/api?q=CACAU")
    assert api_by_desc.status_code == 200
    assert [item["name"] for item in api_by_desc.get_json()] == ["Achocolatado"]

    page_by_desc = client.get("/product-search?q=nobres")
    assert page_by_desc.status_code == 200
    page_html = page_by_desc.data.decode("utf-8")
    assert "Arroz Branco" in page_html
    assert "Achocolatado" not in page_html


def test_product_search_routes_empty_query_returns_all(monkeypatch):
    sample_products = _sample_products()
    monkeypatch.setattr(
        "app.features.product_search.routes.list_products", lambda _db: sample_products
    )

    app = create_app()
    client = app.test_client()

    api_status = client.get("/product-search/api")
    assert api_status.status_code == 200
    assert api_status.get_json() == {"feature": "product-search", "status": "ok"}

    api_empty = client.get("/product-search/api?q=")
    assert api_empty.status_code == 200
    assert [item["name"] for item in api_empty.get_json()] == ["Arroz Branco", "Achocolatado"]

    page_empty = client.get("/product-search?q=   ")
    assert page_empty.status_code == 200
    page_html = page_empty.data.decode("utf-8")
    assert "Arroz Branco" in page_html
    assert "Achocolatado" in page_html


def test_product_search_routes_no_matches(monkeypatch):
    sample_products = _sample_products()
    monkeypatch.setattr(
        "app.features.product_search.routes.list_products", lambda _db: sample_products
    )

    app = create_app()
    client = app.test_client()

    api_unmatched = client.get("/product-search/api?q=inexistente")
    assert api_unmatched.status_code == 200
    assert api_unmatched.get_json() == []

    page_unmatched = client.get("/product-search?q=inexistente")
    assert page_unmatched.status_code == 200
    assert "Nenhum produto encontrado." in page_unmatched.data.decode("utf-8")
