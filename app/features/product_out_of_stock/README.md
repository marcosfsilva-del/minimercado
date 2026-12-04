# Produtos Esgotados (Módulo 07)

## Requisito 019 - Sinalizar produto esgotado

Produtos com estoque igual a zero continuam visíveis no catálogo e recebem o
estado "Esgotado" no cartão. O botão de adicionar ao carrinho permanece
desabilitado pelo template do catálogo.

A regra considera esgotado qualquer estoque menor ou igual a zero. Produtos com
estoque positivo não recebem o estado.

## Requisito 020 - Filtro de esgotados

- O catálogo ganha o botão **Ver esgotados** (slot `PRODUCT_LIST_TOOLBAR`).
- `GET /esgotados` lista apenas os produtos com estoque menor ou igual a zero.
- A página tem o link **Voltar ao catálogo completo**, que leva para `/`.
- Sem produtos esgotados, a página mostra "Nenhum produto esgotado no momento.".

Critérios de aceite e testes correspondentes
(`tests/test_out_of_stock_filter.py`):

- [x] usuário consegue listar apenas esgotados
  (`test_filter_page_lists_only_out_of_stock_products`);
- [x] usuário consegue voltar ao catálogo completo
  (`test_filter_page_links_back_to_full_catalog`, `test_catalog_shows_filter_link`);
- [x] mensagem aparece quando não há esgotados
  (`test_filter_page_shows_message_when_nothing_is_out_of_stock`).
