import unicodedata
from collections.abc import Iterable
from typing import Any

ORDENS_VALIDAS = ("asc", "desc")


def _chave_nome(produto: Any) -> str:
    """Normaliza o nome para ordenar sem diferenciar maiúsculas e acentos."""
    nome = produto["name"] if isinstance(produto, dict) else produto.name
    sem_acento = unicodedata.normalize("NFKD", nome)
    sem_acento = "".join(c for c in sem_acento if not unicodedata.combining(c))
    return sem_acento.casefold()


def normalizar_ordem(ordem: str | None) -> str:
    """Retorna 'asc' ou 'desc'. Valores inválidos viram 'asc' (A-Z)."""
    ordem = (ordem or "asc").lower()
    return ordem if ordem in ORDENS_VALIDAS else "asc"


def ordenar_por_nome(produtos: Iterable[Any], ordem: str | None = "asc") -> list[Any]:
    """Ordena produtos pelo nome: 'asc' = A-Z, 'desc' = Z-A."""
    return sorted(produtos, key=_chave_nome, reverse=normalizar_ordem(ordem) == "desc")
