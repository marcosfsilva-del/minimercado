from typing import Any


def status() -> dict[str, str]:
    return {"feature": "product-search", "status": "ok"}


def _get_field_lower(item: Any, field: str) -> str:
    value = getattr(item, field, None)
    if value is None and isinstance(item, dict):
        value = item.get(field)
    return str(value).lower() if value is not None else ""


def search_products(products: list[Any], term: str | None) -> list[Any]:
    """Filtra produtos pelo nome ou descrição contendo o termo de busca (case-insensitive)."""
    if not term or not term.strip():
        return list(products)

    normalized = term.strip().lower()
    matched = []
    for item in products:
        name = _get_field_lower(item, "name")
        description = _get_field_lower(item, "description")
        if normalized in name or normalized in description:
            matched.append(item)
    return matched
