# Ordenar por Nome (issue #38 — requisito 007)

Adiciona ordenação alfabética ao catálogo.

- Barra do catálogo: botões **A → Z** e **Z → A**.
- Página: `/ordenar-nome?ordem=asc` (A-Z) ou `/ordenar-nome?ordem=desc` (Z-A).
- API: `/ordenar-nome/api?ordem=asc|desc`.
- A ordenação ignora maiúsculas/minúsculas e acentos. Valor inválido usa A-Z.
