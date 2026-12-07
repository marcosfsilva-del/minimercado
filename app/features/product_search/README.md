# Product Search

Feature que adiciona campo de busca por nome e descrição de produtos no catálogo.

## Requisito 001 - Campo De Busca No Catálogo

Critérios atendidos:
- O usuário consegue digitar um termo de busca no catálogo;
- Produtos cujo nome contém o termo continuam visíveis;
- Produtos que não correspondem ao termo ficam ocultos;
- Busca vazia mostra todos os produtos.

## Requisito 002 - Busca Por Descrição

Critérios atendidos:
- A busca encontra produtos pelo nome;
- A busca encontra produtos pela descrição;
- A busca não diferencia maiúsculas e minúsculas.

## Requisito 003 - Testes Da Pesquisa

Critérios atendidos:
- Existe teste para busca por nome;
- Existe teste para busca por descrição;
- Existe teste para busca vazia;
- `python3 tasks.py test` passa.
