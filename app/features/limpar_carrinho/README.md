# 025/026/027 - Botao Limpar Carrinho com Confirmacao e Testes

Implementa o fluxo completo de limpeza do carrinho (`/cart`):

- **#65 (Req. 025 - Botao Limpar Carrinho)**: exibe o botao "Limpar Carrinho" no slot
  `CART_SUMMARY` quando ha itens no carrinho e exibe a mensagem de carrinho vazio apos
  a remocao.
- **#66 (Req. 026 - Confirmacao Para Limpar Carrinho)**: redireciona para a tela
  `/limpar-carrinho/confirmar` com opcoes de **Confirmar limpeza** (`POST
  /limpar-carrinho/executar`) e **Cancelar** (`POST /limpar-carrinho/cancelar`,
  mantendo os itens).
- **#67 (Req. 027 - Testes De Limpeza Do Carrinho)**: cobre exibicao condicional do
  botao, fluxo de cancelamento e limpeza confirmada.

Nenhum arquivo de `app/core` foi alterado.
