# Análise da Estrutura das Tabelas — Olist

> **Etapa 2 — Levantamento de entidades, atributos e possíveis chaves**  
> Projeto: Gestão e Análise de E-commerce  
> Disciplina: Sistemas de Banco de Dados — UFPB  
> Equipe: Ana Beatriz, Maria Clara e Ayra  
> Responsável por este levantamento: Ana Beatriz

## 1. Objetivo

Identificar e documentar as entidades representadas nos arquivos do Brazilian E-Commerce Public Dataset by Olist, seus atributos, possíveis chaves primárias e campos que podem conectar as tabelas. Este levantamento é uma etapa preparatória para a definição dos relacionamentos e a construção do modelo relacional.

As chaves apresentadas neste documento são **candidatas**. A definição final depende da validação de unicidade, nulidade e integridade dos dados, além da discussão conjunta da equipe.

## 2. Inventário das entidades

A exploração inicial identificou nove arquivos CSV:

| Entidade proposta | Arquivo de origem | Registros | Colunas | Finalidade |
|---|---|---:|---:|---|
| Customers | `olist_customers_dataset.csv` | 99.441 | 5 | Informações cadastrais e de localização dos clientes. |
| Orders | `olist_orders_dataset.csv` | 99.441 | 8 | Pedidos, situação e datas do processo de compra e entrega. |
| Order Items | `olist_order_items_dataset.csv` | 112.650 | 7 | Itens que compõem os pedidos, produtos, vendedores, preço e frete. |
| Products | `olist_products_dataset.csv` | 32.951 | 9 | Informações descritivas e dimensões dos produtos. |
| Sellers | `olist_sellers_dataset.csv` | 3.095 | 4 | Informações cadastrais e de localização dos vendedores. |
| Payments | `olist_order_payments_dataset.csv` | 103.886 | 5 | Informações sobre pagamentos associados aos pedidos. |
| Reviews | `olist_order_reviews_dataset.csv` | 99.224 | 7 | Notas, comentários e datas das avaliações. |
| Geolocation | `olist_geolocation_dataset.csv` | 1.000.163 | 5 | Prefixos de CEP e informações geográficas. |
| Categories | `product_category_name_translation.csv` | 71 | 2 | Correspondência entre nomes de categorias em português e inglês. |

Os arquivos representam diferentes tipos de registros. Portanto, as quantidades não devem ser somadas para determinar o número de pedidos.

## 3. Análise dos atributos por entidade

### 3.1 Customers — Clientes

Arquivo: `olist_customers_dataset.csv`

| Atributo | Descrição |
|---|---|
| `customer_id` | Identificador do cadastro do cliente associado ao pedido. |
| `customer_unique_id` | Identificador que permite reconhecer a mesma pessoa em diferentes pedidos. |
| `customer_zip_code_prefix` | Prefixo do CEP do cliente. |
| `customer_city` | Cidade do cliente. |
| `customer_state` | Estado do cliente. |

**Chave primária candidata:** `customer_id`.

**Observações:** `customer_unique_id` não deve ser confundido com `customer_id`: uma mesma pessoa pode aparecer associada a diferentes cadastros em pedidos distintos. O prefixo do CEP deve ser tratado como texto para preservar zeros à esquerda.

### 3.2 Orders — Pedidos

Arquivo: `olist_orders_dataset.csv`

| Atributo | Descrição |
|---|---|
| `order_id` | Identificador do pedido. |
| `customer_id` | Identificador do cadastro do cliente associado ao pedido. |
| `order_status` | Situação do pedido. |
| `order_purchase_timestamp` | Data e horário da compra. |
| `order_approved_at` | Data e horário da aprovação do pedido. |
| `order_delivered_carrier_date` | Data de entrega do pedido à transportadora. |
| `order_delivered_customer_date` | Data de entrega ao cliente. |
| `order_estimated_delivery_date` | Data estimada para entrega. |

**Chave primária candidata:** `order_id`.

**Campo de ligação identificado:** `customer_id`, que permite associar o pedido ao cadastro do cliente.

**Observações:** foram identificadas células ausentes nesta tabela na primeira entrega. Campos de data podem não estar preenchidos em todas as situações do pedido.

### 3.3 Order Items — Itens dos pedidos

Arquivo: `olist_order_items_dataset.csv`

| Atributo | Descrição |
|---|---|
| `order_id` | Identificador do pedido ao qual o item pertence. |
| `order_item_id` | Número sequencial do item dentro do pedido. |
| `product_id` | Identificador do produto. |
| `seller_id` | Identificador do vendedor. |
| `shipping_limit_date` | Prazo limite para envio do item. |
| `price` | Preço do produto. |
| `freight_value` | Valor do frete. |

**Chave primária candidata:** combinação de `order_id` + `order_item_id`.

**Campos de ligação identificados:** `order_id`, `product_id` e `seller_id`.

**Observações:** um pedido pode conter vários itens. A combinação `order_id` + `order_item_id` não apresentou duplicações na análise inicial.

### 3.4 Products — Produtos

Arquivo: `olist_products_dataset.csv`

| Atributo | Descrição |
|---|---|
| `product_id` | Identificador do produto. |
| `product_category_name` | Nome da categoria do produto. |
| `product_name_lenght` | Comprimento do nome do produto, conforme o campo original. |
| `product_description_lenght` | Comprimento da descrição do produto, conforme o campo original. |
| `product_photos_qty` | Quantidade de fotos do produto. |
| `product_weight_g` | Peso do produto em gramas. |
| `product_length_cm` | Comprimento em centímetros. |
| `product_height_cm` | Altura em centímetros. |
| `product_width_cm` | Largura em centímetros. |

**Chave primária candidata:** `product_id`.

**Campo de ligação identificado:** `product_category_name`, que pode ser relacionado ao arquivo de tradução de categorias.

**Observações:** a primeira entrega identificou 610 produtos sem categoria informada. Os nomes `lenght` são mantidos neste levantamento conforme aparecem no CSV original.

### 3.5 Sellers — Vendedores

Arquivo: `olist_sellers_dataset.csv`

| Atributo | Descrição |
|---|---|
| `seller_id` | Identificador do vendedor. |
| `seller_zip_code_prefix` | Prefixo do CEP do vendedor. |
| `seller_city` | Cidade do vendedor. |
| `seller_state` | Estado do vendedor. |

**Chave primária candidata:** `seller_id`.

**Campo de ligação identificado:** `seller_id`, presente também em Order Items.

**Observações:** o prefixo do CEP pode ser utilizado na investigação de informações geográficas e deve ser preservado como texto.

### 3.6 Payments — Pagamentos

Arquivo: `olist_order_payments_dataset.csv`

| Atributo | Descrição |
|---|---|
| `order_id` | Identificador do pedido associado ao pagamento. |
| `payment_sequential` | Número sequencial do pagamento dentro do pedido. |
| `payment_type` | Tipo ou modalidade de pagamento. |
| `payment_installments` | Quantidade de parcelas. |
| `payment_value` | Valor do pagamento. |

**Chave primária candidata:** combinação de `order_id` + `payment_sequential`.

**Campo de ligação identificado:** `order_id`.

**Observações:** um pedido pode possuir mais de um registro de pagamento. A combinação `order_id` + `payment_sequential` não apresentou duplicações na análise inicial.

### 3.7 Reviews — Avaliações

Arquivo: `olist_order_reviews_dataset.csv`

| Atributo | Descrição |
|---|---|
| `review_id` | Identificador informado para a avaliação. |
| `order_id` | Identificador do pedido avaliado. |
| `review_score` | Nota atribuída pelo cliente. |
| `review_comment_title` | Título do comentário. |
| `review_comment_message` | Mensagem da avaliação. |
| `review_creation_date` | Data de criação da avaliação. |
| `review_answer_timestamp` | Data e horário da resposta. |

**Chave primária candidata:** pendente de investigação.

**Campo de ligação identificado:** `order_id`.

**Observações:** a primeira entrega identificou 814 ocorrências excedentes de `review_id` repetido. Portanto, não se deve definir esse campo como chave primária antes de investigar os registros. Campos de comentários podem estar vazios sem que isso represente necessariamente um erro.

### 3.8 Geolocation — Geolocalização

Arquivo: `olist_geolocation_dataset.csv`

| Atributo | Descrição |
|---|---|
| `geolocation_zip_code_prefix` | Prefixo do CEP. |
| `geolocation_lat` | Latitude. |
| `geolocation_lng` | Longitude. |
| `geolocation_city` | Cidade. |
| `geolocation_state` | Estado. |

**Chave primária candidata:** pendente de investigação.

**Campos que podem ser utilizados na associação:** prefixos de CEP presentes nas tabelas Customers e Sellers.

**Observações:** um mesmo prefixo de CEP pode aparecer em várias linhas. Assim, `geolocation_zip_code_prefix` isoladamente não deve ser considerado chave primária. A análise de duplicatas exatas ainda não foi concluída na primeira entrega.

### 3.9 Categories — Tradução de categorias

Arquivo: `product_category_name_translation.csv`

| Atributo | Descrição |
|---|---|
| `product_category_name` | Nome da categoria em português. |
| `product_category_name_english` | Nome da categoria em inglês. |

**Chave primária candidata:** `product_category_name`.

**Campo de ligação identificado:** `product_category_name`, também presente na tabela Products.

**Observações:** a primeira entrega identificou 13 produtos com categoria preenchida sem correspondência encontrada na tabela de tradução.

## 4. Resumo das chaves primárias candidatas

| Entidade | Chave primária candidata | Situação |
|---|---|---|
| Customers | `customer_id` | Candidata identificada na exploração. |
| Orders | `order_id` | Candidata identificada na exploração. |
| Order Items | `order_id` + `order_item_id` | Combinação sem duplicações na análise inicial. |
| Products | `product_id` | Candidata identificada na exploração. |
| Sellers | `seller_id` | Candidata identificada na exploração. |
| Payments | `order_id` + `payment_sequential` | Combinação sem duplicações na análise inicial. |
| Reviews | A definir | Requer investigação de repetições em `review_id`. |
| Geolocation | A definir | Prefixo de CEP se repete; unicidade não validada. |
| Categories | `product_category_name` | Candidata a validar. |

As propostas devem ser confirmadas por testes de unicidade e valores ausentes antes da implementação das restrições de chave primária no banco.

## 5. Campos de ligação identificados

| Campo | Entidade de origem | Entidade relacionada |
|---|---|---|
| `customer_id` | Orders | Customers |
| `order_id` | Order Items | Orders |
| `order_id` | Payments | Orders |
| `order_id` | Reviews | Orders |
| `product_id` | Order Items | Products |
| `seller_id` | Order Items | Sellers |
| `product_category_name` | Products | Categories |
| Prefixo do CEP | Customers | Geolocation |
| Prefixo do CEP | Sellers | Geolocation |

A identificação desses campos é preliminar e não significa que todas as relações já tenham sido formalizadas como chaves estrangeiras. As cardinalidades e as regras de integridade referencial serão definidas e validadas na etapa de relacionamentos.

## 6. Pontos que exigem investigação complementar

1. **Reviews:** investigar as repetições de `review_id` e avaliar uma chave adequada para identificar cada registro.
2. **Geolocation:** verificar duplicatas exatas e estudar uma estrutura que considere múltiplas coordenadas associadas a um prefixo de CEP.
3. **Categories:** validar a unicidade de `product_category_name` e tratar categorias sem correspondência na tradução.
4. **Customers:** manter a distinção entre `customer_id` e `customer_unique_id`.
5. **Tipos de dados:** confirmar os tipos definitivos durante a modelagem lógica e física. Prefixos de CEP devem ser preservados como texto; valores monetários devem utilizar tipo decimal apropriado.

## 7. Próximas atividades da equipe

- Compartilhar o levantamento de entidades, atributos e chaves candidatas com as integrantes.
- Definir e validar os relacionamentos e cardinalidades.
- Construir o diagrama entidade-relacionamento.
- Avaliar a normalização e consolidar o modelo lógico.
- Preparar a estrutura para implementação no PostgreSQL.

## 8. Fonte dos dados

OLIST. **Brazilian E-Commerce Public Dataset by Olist**. Kaggle. Disponível em: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce. Acesso e exploração: novembro de 2026.

**Base deste levantamento:** exploração dos nove arquivos CSV e resultados documentados na primeira entrega do projeto.
