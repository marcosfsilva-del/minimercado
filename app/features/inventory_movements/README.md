# Movimentações de Estoque (`inventory-movements`)

Feature referente à Issue #4 (Requisito 086 - Filtrar Movimentações Por Produto e Requisito 087 - Testes De Movimentações).

## Rotas

- `GET /inventory-movements`: exibe a listagem de movimentações de estoque da mais recente para a mais antiga, com filtro por produto (`?product_id=<id>`).
- `GET /inventory-movements/api`: retorna a listagem de movimentações em JSON, aceitando o mesmo parâmetro opcional `product_id`.

## Testes

```bash
python tasks.py feature-check inventory-movements
python tasks.py test
```
