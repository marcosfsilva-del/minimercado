
# Última Compra do Cliente

Feature responsável por identificar e exibir a compra mais recente de cada
cliente, conforme os requisitos 097 e 098 (Issues #62 e #63).

## Funcionalidades

- Listagem dos clientes disponíveis para consulta.
- Identificação da compra mais recente do cliente selecionado.
- Exibição do nome, da data e do valor total da última compra.
- Acesso aos detalhes do pedido, incluindo produtos, quantidades e valores.
- Tratamento de clientes sem compras e registros inexistentes.
- Retorno à consulta preservando o cliente selecionado.

## Regra de negócio

A listagem considera os nomes presentes nas tabelas de clientes e pedidos,
eliminando duplicidades e nomes vazios.

A consulta filtra os pedidos pelo nome do cliente e ordena os resultados
pela data de criação e pelo ID, em ordem decrescente.

Caso o cliente não possua pedidos, o resultado é `None`.

## Rotas

| Método | Rota | Finalidade |
| --- | --- | --- |
| GET | `/ultima-compra-cliente` | Consulta da última compra |
| GET | `/ultima-compra-cliente?customer=nome` | Consulta individualizada |
| GET | `/ultima-compra-cliente/pedido/<id>` | Detalhes do pedido |
| GET | `/ultima-compra-cliente/api` | Status da feature |

Pedidos inexistentes retornam HTTP 404 com mensagem personalizada.

## Testes

Os testes unitários contemplam:

- Listagem, ordenação e eliminação de nomes duplicados e inválidos.
- Clientes com e sem pedidos.
- Identificação do pedido mais recente.
- Desempate entre pedidos com a mesma data de criação.
- Consulta de pedidos existentes e inexistentes pelo ID.

## Arquitetura e limitações

A implementação está isolada em `app/features/ultima_compra_cliente`,
sem alterações no `app/core`.

A consulta utiliza o nome do cliente, conforme o modelo de dados original.
A seleção de clientes não constitui um mecanismo de autenticação ou
controle de acesso. A aplicação destina-se ao contexto acadêmico,
com utilização de dados fictícios.
