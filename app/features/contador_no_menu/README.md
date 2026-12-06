# Feature: contador no menu

Mostra no menu a quantidade total de itens do carrinho (soma das quantidades, não de
produtos diferentes). Nesta feature a rastreabilidade é feita pelo **número do requisito**
(031, 032 e 033); o número da Issue no GitHub aparece só como link.

## Mapa de rastreabilidade

| Requisito | Título | Issue | Código | Testes |
|---|---|---|---|---|
| 031 | Contador No Menu | #56 | `service.py` (`total_items`) e `manifest.py` (slot `MAIN_MENU`) | `tests/test_contador_no_menu.py` (`test_req031_*`) |
| 032 | Atualização Do Contador | #57 | rotas `/cart/add`, `/cart/update` e `/cart/remove` em `app/core/routes/web.py` | `tests/test_atualizacao_contador.py` (`test_req032_*`) |
| 033 | Testes Do Contador | #58 | requisito de testes, sem código novo | `tests/test_contador_carrinho.py` (`test_req033_*`) |

## Critérios de aceitação e o teste que cobre cada um

### Requisito 031 - Contador No Menu

- **Contador aparece no menu:** renderizado pelo slot `MAIN_MENU`, que insere o HTML ao final
  da lista de links do menu. Coberto por `test_req033_adicionar_item_mostra_contador`.
- **Soma quantidades, não só produtos diferentes:**
  `test_req031_soma_quantidades_de_varios_produtos` e
  `test_req031_conta_quantidade_nao_produtos_distintos`.
- **Some ou zera com o carrinho vazio:** `test_req031_carrinho_vazio_retorna_zero` (total 0) e
  `test_req033_carrinho_vazio_nao_mostra_contador` (o contador não aparece no menu).

### Requisito 032 - Atualização Do Contador

O contador não guarda estado: ele é recalculado a partir de `session["cart"]` a cada página
renderizada, por isso acompanha qualquer mudança no carrinho.

- **Adicionar item aumenta o contador:** `test_req032_adicionar_item_aumenta_contador`.
- **Remover item reduz o contador:** `test_req032_remover_item_reduz_contador`
  (`/cart/remove` tira o produto inteiro, com todas as unidades dele).
- **Alterar quantidade atualiza o contador:** `test_req032_alterar_quantidade_atualiza_contador`.

### Requisito 033 - Testes Do Contador

- **Carrinho vazio:** `test_req033_carrinho_vazio_nao_mostra_contador`.
- **Adicionar item:** `test_req033_adicionar_item_mostra_contador`.
- **Remover item:** `test_req033_remover_item_esconde_contador`.

## Como rodar os testes de cada requisito

```
python -m pytest -k req031 -v
python -m pytest -k req032 -v
python -m pytest -k req033 -v
```

## Como demonstrar na aplicação

```
python tasks.py db-seed
python tasks.py dev
```

Abra `http://localhost:3000`, adicione produtos ao carrinho e veja o contador no menu. Na
página do carrinho, altere a quantidade ou remova itens: o contador acompanha, e some quando
o carrinho fica vazio.

## Como ver os commits

```
git log --oneline -- app/features/contador_no_menu
git log --oneline --grep="requisito 03"
```
