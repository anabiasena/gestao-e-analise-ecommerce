# Análise de Relacionamentos, Chaves Estrangeiras e Cardinalidades — Olist

**Projeto:** Gestão e Análise de um E-commerce  
**Disciplina:** Sistemas de Banco de Dados — UFPB  
**Equipe:** Ana Beatriz, Maria Clara e Ayra  
**Etapa 2:** Projeto do banco de dados (modelo relacional)  
**Responsável por esta análise:** Maria Clara  

## 1. Objetivo e escopo

Documentar os relacionamentos entre as entidades da base **Brazilian E-Commerce Public Dataset by Olist**, identificar as chaves estrangeiras (FKs) propostas, verificar a integridade referencial e descrever as cardinalidades observadas na extração. Este levantamento subsidia a construção do diagrama entidade-relacionamento e do modelo lógico pela equipe.

Os resultados foram calculados pelo notebook da Etapa 2 sobre os arquivos em `data/raw/`, com exportação das evidências para `docs/resultados_etapa2/`. **A correspondência observada nos CSVs não significa que as restrições `FOREIGN KEY` já tenham sido criadas no PostgreSQL.**

## 2. Relacionamentos e FKs propostos

| Entidade filha | FK proposta | Entidade pai | Chave referenciada | Interpretação |
|---|---|---|---|---|
| Pedidos | `customer_id` | Clientes | `customer_id` | Cada pedido se associa a um cadastro de cliente. |
| Itens dos pedidos | `order_id` | Pedidos | `order_id` | Cada item pertence a um pedido. |
| Itens dos pedidos | `product_id` | Produtos | `product_id` | Cada item se refere a um produto. |
| Itens dos pedidos | `seller_id` | Vendedores | `seller_id` | Cada item é associado a um vendedor. |
| Pagamentos | `order_id` | Pedidos | `order_id` | Cada registro de pagamento pertence a um pedido. |
| Avaliações | `order_id` | Pedidos | `order_id` | Cada avaliação se refere a um pedido. |
| Produtos | `product_category_name` | Categorias | `product_category_name` | Categoria opcional do produto; há dados sem correspondência. |
| Pontos geográficos | `cep_prefixo` | Prefixos de CEP | `cep_prefixo` | Cada ponto geográfico pertence a um prefixo. |
| Clientes | `customer_zip_code_prefix` | Prefixos de CEP | `cep_prefixo` | Localização por prefixo do CEP do cliente. |
| Vendedores | `seller_zip_code_prefix` | Prefixos de CEP | `cep_prefixo` | Localização por prefixo do CEP do vendedor. |

**Nomes das FKs:** os nomes originais das colunas podem ser preservados; `cep_prefixo` representa o campo normalizado proposto para a tabela adicional **Prefixos de CEP**. Esses três relacionamentos geográficos são propostas de modelagem, não FKs diretamente válidas contra o CSV bruto de geolocalização.

**Possível entidade adicional:** caso a equipe opte por separar **Pessoas consumidoras** e **Clientes/Cadastros**, `Clientes.customer_unique_id` referencia `Pessoas.customer_unique_id`. Na extração, um identificador de pessoa pode aparecer em diversos cadastros de cliente.

## 3. Validação de integridade referencial

A verificação de FKs procura valores da entidade filha sem equivalente na entidade pai.

| Origem → destino | Linhas de origem | FK ausente | Sem correspondência |
|---|---:|---:|---:|
| Pedidos → Clientes | 99.441 | 0 | 0 |
| Itens → Pedidos | 112.650 | 0 | 0 |
| Itens → Produtos | 112.650 | 0 | 0 |
| Itens → Vendedores | 112.650 | 0 | 0 |
| Pagamentos → Pedidos | 103.886 | 0 | 0 |
| Avaliações → Pedidos | 99.224 | 0 | 0 |
| Produtos → Categorias | 32.951 | 610 | 13 |

As seis primeiras relações apresentaram **zero registros órfãos**. Na relação Produtos → Categorias, 610 produtos têm categoria ausente e 13 têm uma categoria preenchida não encontrada no arquivo de tradução. Portanto, é necessário decidir entre complementar a dimensão de categorias, ajustar dados ou documentar uma associação opcional antes de impor a FK.

## 4. Cardinalidades observadas

Os limites abaixo foram calculados contando quantos registros filhos estão associados a cada registro da tabela pai na extração. **O máximo observado não é um limite de negócio** (por exemplo, 21 itens não significa que um pedido só possa conter 21 itens).

| Pai → filho | Pais sem filhos | Pais com 1 filho | Pais com vários filhos | Máximo de filhos por pai | Leitura observada |
|---|---:|---:|---:|---:|---|
| Clientes → Pedidos | 0 | 99.441 | 0 | 1 | Exatamente 1 pedido por `customer_id` nesta extração |
| Pedidos → Itens | 775 | 88.863 | 9.803 | 21 | 0..N itens por pedido na extração |
| Produtos → Itens | 0 | 18.117 | 14.834 | 527 | 1..N itens por produto presente |
| Vendedores → Itens | 0 | 509 | 2.586 | 2.033 | 1..N itens por vendedor presente |
| Pedidos → Pagamentos | 1 | 96.479 | 2.961 | 29 | 0..N pagamentos por pedido |
| Pedidos → Avaliações | 768 | 98.126 | 547 | 3 | 0..N avaliações por pedido |
| Categorias → Produtos | 0 | 1 | 70 | 3.029 | 1..N produtos por categoria traduzida |

**Notação e interpretação:** `1:N` descreve o tipo de relação; `0..N`/`1..N` expressam participação mínima e máxima do lado filho por pai. O lado filho das seis primeiras relações referencia exatamente um registro pai quando a FK está preenchida, conforme os testes de integridade. Produtos podem ficar sem categoria na origem, então a ligação à categoria é opcional para esses 610 registros.

### 4.1. Clientes e pessoas consumidoras

`customer_id` é único e aparece associado a um único pedido nesta extração, configurando uma relação observada 1:1 entre **cadastro** e **pedido**. Isso não significa que cada pessoa comprou apenas uma vez: há 99.441 registros de clientes, mas 96.096 `customer_unique_id` distintos, isto é, um consumidor pode ter diversos cadastros associados a pedidos distintos. Se adotada a entidade **Pessoas**, a relação **Pessoas 1:N Clientes/Cadastros** representa essa recorrência, enquanto a associação **Clientes/Cadastros → Pedidos** permanece 1:1 nos dados atuais. A equipe deve decidir se deseja garantir 1:1 no esquema por restrição `UNIQUE` em `Pedidos.customer_id`.

### 4.2. Pedidos sem itens, pagamentos ou avaliações

Foram observados **775 pedidos sem itens**, **1 pedido sem pagamentos** e **768 pedidos sem avaliações**. Portanto, impor a existência de pelo menos um registro filho para toda compra exigiria filtros/regras adicionais e não corresponderia integralmente a esta extração.

## 5. Chaves primárias necessárias às relações

| Entidade | PK candidata validada na extração |
|---|---|
| Clientes | `customer_id` |
| Pedidos | `order_id` |
| Itens | (`order_id`, `order_item_id`) |
| Produtos | `product_id` |
| Vendedores | `seller_id` |
| Pagamentos | (`order_id`, `payment_sequential`) |
| Avaliações | (`review_id`, `order_id`) |
| Categorias | `product_category_name` |
| Prefixos de CEP (proposta) | `cep_prefixo` |
| Pontos geográficos (proposta) | `ponto_geografico_id` — identificador artificial |

Em avaliações, `review_id` isolado apresentou **814 repetições excedentes**; a composição (`review_id`, `order_id`) não apresentou duplicatas nem nulos na extração. Na tabela de geolocalização bruta, o prefixo do CEP não é chave primária.

## 6. Tratamento de geolocalização

A base geográfica contém **1.000.163 registros**, **261.831 duplicatas exatas** e **19.015 prefixos distintos**. O mesmo prefixo pode conter várias coordenadas, cidades e, em casos específicos, mais de uma UF. Por isso, propõe-se:

- **Prefixos de CEP**: `cep_prefixo` (PK, `VARCHAR(5)`), formado pela união de prefixos presentes em geolocalização, clientes e vendedores; são **19.177 prefixos** nessa união.
- **Pontos geográficos**: `ponto_geografico_id` (PK artificial), `cep_prefixo` (FK), latitude, longitude, cidade e UF. Relação **Prefixos de CEP 1:N Pontos geográficos**, com **0..N pontos** por prefixo.
- **Clientes e Vendedores**: fazem referência a Prefixos de CEP, e **não** diretamente a Pontos geográficos, evitando multiplicação de linhas nas junções.

A união adiciona **162 prefixos** que aparecem em clientes/vendedores mas não possuem ponto geográfico na base. A inspeção identificou **157 prefixos de clientes** e **7 de vendedores** sem correspondência geográfica (podendo haver sobreposição entre os conjuntos). A proposta preserva as FKs sem inventar coordenadas.

Há **8 prefixos com conflito de UF** na geolocalização: `02116`, `04011`, `21550`, `23056`, `72915`, `78557`, `79750` e `80630`. Recomenda-se manter esses pontos para análise e não escolher uma UF arbitrariamente no cadastro único do prefixo. Duplicatas **exatamente iguais** podem ser removidas na preparação dos dados, mas pontos diferentes devem ser preservados.

**Cuidado técnico:** prefixos de CEP precisam ser tratados como texto de cinco caracteres, preservando zeros à esquerda desde a leitura dos CSVs.

## 7. Recomendações para o diagrama ER e modelo lógico

1. Mostrar explicitamente as relações entre Clientes–Pedidos, Pedidos–Itens, Produtos–Itens, Vendedores–Itens, Pedidos–Pagamentos, Pedidos–Avaliações e Categorias–Produtos.
2. Representar as tabelas associativas/de detalhe com suas PKs compostas, quando aplicável: Itens, Pagamentos e Avaliações.
3. Diferenciar a cardinalidade **observada na extração** das restrições que serão adotadas como **regras do modelo**; não impor automaticamente máximos encontrados nos dados.
4. Registrar a opcionalidade: pedidos sem itens/pagamentos/avaliações e produtos sem categoria.
5. Considerar **Prefixos de CEP** e **Pontos geográficos** como entidades distintas, ligadas por 1:N.
6. Decidir em conjunto se será criada a entidade **Pessoas** para distinguir pessoas consumidoras de registros em Clientes.
7. Resolver ou documentar a ausência de correspondência para 13 produtos na tradução de categorias antes de ativar uma FK obrigatória.

## 8. Decisões pendentes de validação da equipe

- O relacionamento Clientes–Pedidos será restringido a 1:1 ou o esquema aceitará múltiplos pedidos por cadastro?
- A entidade Pessoas será incluída no modelo lógico?
- A tabela Categorias será complementada para incluir valores sem tradução, ou a referência de produtos será opcional/tratada no ETL?
- A união de prefixos de CEP será adotada para garantir cobertura de clientes/vendedores?
- A equipe manterá uma linha por ponto distinto após retirar duplicatas exatas da geolocalização?

## 9. Fontes e reprodutibilidade

- **Dataset:** [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).
- **Levantamento de Ana Beatriz:** [`docs/analise_estrutura_tabelas.md`](analise_estrutura_tabelas.md).
- **Notebook:** `notebooks/Etapa_2_Validacao_Relacionamentos_Olist.ipynb`.
- **Evidências exportadas:** `validacao_fks.csv`, `cardinalidades_observadas.csv`, `validacao_chaves.csv`, `resumo_geolocalizacao.csv`, `conflitos_uf_cep.csv`, `prefixos_cep_propostos.csv` e `inventario_etapa2.csv`, em `docs/resultados_etapa2/`.

> Este documento registra uma **proposta fundamentada nos dados**, para revisão e consolidação pela equipe na entrega do modelo relacional. Não é uma declaração de que as tabelas físicas e restrições já foram implementadas no SGBD.
