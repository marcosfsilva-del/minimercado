# Destaque Visual de Promoção

Feature da issue #18 (requisito 014): destaque visual para produtos promocionais
no catálogo, sem alterar `app/core/*`.

## Como funciona

- `service.render_destaque(product)` devolve o selo "Oferta especial" apenas quando
  `product.promotional` é verdadeiro; para os demais produtos devolve string vazia.
- O `manifest.py` usa dois slots do core:
  - `PRODUCT_CARD`: injeta o selo dentro do card de cada produto promocional;
  - `PRODUCT_LIST_TOOLBAR`: injeta uma única folha de estilo por página.
- O CSS usa `:has(.promo-destaque)` para reforçar a borda e a sombra do card,
  `order: -1` para posicionar o selo **acima do nome do produto** (sem empurrar o
  botão "Adicionar ao carrinho") e `@media (max-width: 760px)` com `flex-wrap` para
  não quebrar o layout no mobile.
- O catálogo (`catalog.html`) e a página de promoções (`filtro-promocoes.html`)
  renderizam os dois slots, então o destaque aparece nas duas telas. A página de
  promoções foi ajustada para chamar `slot_renderers("PRODUCT_LIST_TOOLBAR")` e
  `slot_renderers("PRODUCT_CARD")`.

> O slot `PRODUCT_LIST_TOOLBAR` fica no `<body>`, então o estilo é injetado como
> bloco `<style>` (funciona em todos os navegadores modernos) em vez de um `<link>`
> no `<head>`.

## Critérios de aceitação

- [x] produto promocional possui destaque claro
  (`test_produto_promocional_recebe_destaque_no_catalogo`)
- [x] produto não promocional não recebe destaque
  (`test_produto_comum_nao_recebe_destaque_no_catalogo`)
- [x] o destaque não quebra o layout mobile
  (`test_estilos_do_destaque_tem_regra_para_telas_pequenas`)

## Testes

```bash
python tasks.py test
```

Os testes usam um SQLite temporário por teste (`tests/conftest.py`), então não
tocam no banco de desenvolvimento em `data/`.
