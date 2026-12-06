# Validação do Banco de Dados — Etapa 3

**Projeto:** Sistema de Gestão e Análise de um E-commerce (Olist)  
**Disciplina:** Sistemas de Banco de Dados — UFPB  
**Equipe:** Ana Beatriz, Maria Clara e Ayra  
**Responsável pela validação:** Maria Clara  
**Ambiente:** PostgreSQL, banco `gestao_ecommerce`, schema `olist`  
**Data da verificação local:** 06/12/2026

## 1. Objetivo

Verificar se a implementação local do modelo relacional está coerente com o DDL da equipe, se as 12 tabelas contêm os registros previstos após a carga dos CSVs processados, se as chaves estrangeiras estão validadas e quais anomalias são apontadas pelas views de qualidade.

As consultas reproduzíveis estão em [`sql/validacao_integridade.sql`](../sql/validacao_integridade.sql). A estrutura foi conferida com [`sql/verificacao_estrutura.sql`](../sql/verificacao_estrutura.sql).

## 2. Verificação estrutural

A execução do script `verificacao_estrutura.sql` no computador de Maria Clara retornou **15 verificações OK de 15**, incluindo:

- Schema `olist` existente;
- 12 tabelas esperadas e nenhuma tabela ausente;
- Nenhuma tabela sem chave primária;
- 12 chaves estrangeiras, 10 restrições CHECK e uma restrição UNIQUE;
- 21 índices e nenhuma FK sem índice de apoio;
- Coluna `IDENTITY` em `pontos_geograficos.ponto_geografico_id`;
- Seis views, sendo duas analíticas e quatro `vw_dq_*`;
- `pedidos.customer_id` sem UNIQUE, conforme decisão de modelagem;
- Categoria inglesa obrigatória e categoria de produto anulável.

Isso comprova conformidade com os testes estruturais estabelecidos, mas não elimina a necessidade de validar os dados.

## 3. Quantidades após a carga

Comparação de `SELECT COUNT(*)` no PostgreSQL com as quantidades relatadas pelo script de carga dos **12 CSVs processados**:

| Tabela | Registros | Resultado |
|---|---:|---|
| `avaliacao_pedido` | 99.224 | OK |
| `avaliacoes` | 98.410 | OK |
| `categorias` | 73 | OK |
| `clientes` | 99.441 | OK |
| `itens` | 112.650 | OK |
| `pagamentos` | 103.886 | OK |
| `pedidos` | 99.441 | OK |
| `pessoas` | 96.096 | OK |
| `pontos_geograficos` | 738.332 | OK |
| `prefixos_cep` | 19.177 | OK |
| `produtos` | 32.951 | OK |
| `vendedores` | 3.095 | OK |

**Resultado: 12/12 contagens correspondentes à carga.**

Essas contagens não devem ser comparadas diretamente com os nove CSVs brutos, pois o processo de preparação cria entidades novas, separa avaliações de suas associações, acrescenta categorias e remove duplicatas geográficas exatas.

## 4. Integridade referencial

A consulta ao catálogo `pg_constraint` identificou **12 chaves estrangeiras com situação VALIDADA** e **nenhuma não validada**.

| Origem | Referência |
|---|---|
| `pontos_geograficos.cep_prefixo` | `prefixos_cep.cep_prefixo` |
| `clientes.customer_unique_id` | `pessoas.customer_unique_id` |
| `clientes.customer_zip_code_prefix` | `prefixos_cep.cep_prefixo` |
| `vendedores.seller_zip_code_prefix` | `prefixos_cep.cep_prefixo` |
| `produtos.product_category_name` | `categorias.product_category_name` |
| `pedidos.customer_id` | `clientes.customer_id` |
| `itens.order_id` | `pedidos.order_id` |
| `itens.product_id` | `produtos.product_id` |
| `itens.seller_id` | `vendedores.seller_id` |
| `pagamentos.order_id` | `pedidos.order_id` |
| `avaliacao_pedido.order_id` | `pedidos.order_id` |
| `avaliacao_pedido.review_id` | `avaliacoes.review_id` |

**Interpretação:** a integridade referencial imposta por essas FKs está validada pelo PostgreSQL. Isso não implica que todas as regras de negócio sejam satisfeitas.

## 5. Views de qualidade de dados

| View | Ocorrências | Interpretação |
|---|---:|---|
| `vw_dq_avaliacoes_sem_pedido` | 0 | Nenhuma avaliação sem associação a pedido |
| `vw_dq_pedidos_entregues_sem_pagamento` | 1 | Pedido marcado como entregue sem pagamento registrado |
| `vw_dq_pedidos_sem_itens_inesperado` | 8 | Pedidos sem itens, exceto cancelados/indisponíveis |
| `vw_dq_pedidos_status_datas` | 14 | Inconsistências pelas regras de status e datas |

As views somam **23 ocorrências**, não necessariamente 23 pedidos distintos, pois pode haver sobreposição entre verificações.

### 5.1. Status e datas

A inspeção das 14 linhas em `vw_dq_pedidos_status_datas` mostrou dois tipos de divergência:

- **8 pedidos `delivered` sem `order_delivered_customer_date`:** não é possível calcular o tempo efetivo de entrega desses pedidos.
- **6 pedidos `canceled` com `order_delivered_customer_date` preenchida:** há divergência entre status e data. Pode haver histórico de atualização, mas a causa não está demonstrada pelos campos disponíveis.

### 5.2. Outros casos

- **1 entregue sem pagamento:** possível anomalia de negócio; a presença da FK não exige que todo pedido tenha pagamento.
- **8 pedidos sem itens inesperados:** devem ser analisados antes de utilizá-los em indicadores comerciais.
- **0 avaliações sem pedido:** a cardinalidade mínima de associação da avaliação foi satisfeita nesta carga, embora a regra seja monitorada pela view, não imposta por trigger.

## 6. Recomendações

1. Preservar os registros e documentar as anomalias; não corrigir automaticamente status ou datas sem evidência.
2. Excluir de métricas de duração de entrega os registros sem data efetiva, explicitando o critério.
3. Manter a distinção entre integridade referencial e consistência de negócio.
4. Reexecutar as consultas após novas cargas e registrar divergências.
5. Utilizar os resultados das views e as evidências no relatório final e nos testes da aplicação.

## 7. Conclusão

A implementação local passou nas **15 verificações estruturais**, apresentou **12/12 contagens compatíveis com o carregamento** e **12/12 chaves estrangeiras validadas**. As quatro views de qualidade permitiram identificar 1 pedido entregue sem pagamento, 8 pedidos sem itens em situações inesperadas e 14 inconsistências de status/datas, sem avaliações órfãs.

Portanto, **os critérios de estrutura, quantidade e integridade referencial executados foram atendidos**, permanecendo as anomalias de negócio documentadas para análise e apresentação.

## 8. Referências internas

- `sql/ddl_modelo_relacional.sql` — tabelas, restrições e views.
- `sql/verificacao_estrutura.sql` — verificações estruturais.
- `sql/validacao_integridade.sql` — consultas de dados e qualidade.
- `notebooks/02_preparacao_dados.ipynb` — preparação dos CSVs.
- `src/carregar_postgresql.py` — carga para o PostgreSQL.
