# Análise da Estrutura das Tabelas — Olist

## 1. Objetivo

Identificar e documentar as entidades representadas nos arquivos do Brazilian E-Commerce Public Dataset by Olist, seus atributos, possíveis chaves primárias e campos que podem conectar as tabelas. Este levantamento é uma etapa preparatória para a definição dos relacionamentos e a construção do modelo relacional.

As chaves apresentadas neste documento são **candidatas**. A definição final depende da validação de unicidade, nulidade e integridade dos dados, além da discussão conjunta da equipe.

## 2. Inventário das entidades

A exploração inicial identificou nove arquivos CSV:

| Entidade proposta | Arquivo de origem | Registros | Colunas | Finalidade |
|---|---|---:|---:|---|
| Clientes | `olist_customers_dataset.csv` | 99.441 | 5 | Informações cadastrais e de localização dos clientes. |
| Pedidos | `olist_orders_dataset.csv` | 99.441 | 8 | Pedidos, situação e datas do processo de compra e entrega. |
| Itens dos pedidos | `olist_order_items_dataset.csv` | 112.650 | 7 | Itens que compõem os pedidos, produtos, vendedores, preço e frete. |
| Produtos | `olist_products_dataset.csv` | 32.951 | 9 | Informações descritivas e dimensões dos produtos. |
| Vendedores | `olist_sellers_dataset.csv` | 3.095 | 4 | Informações cadastrais e de localização dos vendedores. |
| Pagamentos | `olist_order_payments_dataset.csv` | 103.886 | 5 | Informações sobre pagamentos associados aos pedidos. |
| Avaliações | `olist_order_reviews_dataset.csv` | 99.224 | 7 | Notas, comentários e datas das avaliações. |
| Geolocalização | `olist_geolocation_dataset.csv` | 1.000.163 | 5 | Prefixos de CEP e informações geográficas. |
| Categorias | `product_category_name_translation.csv` | 71 | 2 | Correspondência entre nomes de categorias em português e inglês. |

Os arquivos representam diferentes tipos de registros. Portanto, as quantidades não devem ser somadas para determinar o número de pedidos.

## 3. Análise dos atributos por entidade

### 3.1 Clientes — Clientes

Arquivo: `olist_customers_dataset.csv`

| Atributo | Descrição |
|---|---|
| `customer_id` | Identificador do cadastro do cliente associado ao pedido. |
| `customer_unique_id` | Identificador que permite reconhecer a mesma pessoa em diferentes pedidos. |
| `customer_zip_code_prefix` | Prefixo do CEP do cliente. |
| `customer_city` | Cidade do cliente. |
| `customer_state` | Estado do cliente. |

**Chave primária candidata:** `customer_id`.

**Observações:** `customer_unique_id` não deve ser confundido com `customer_id`: uma mesma pessoa pode aparecer associada a diferentes cadastros em pedidos distintos. A validação dos arquivos confirmou que `customer_unique_id` se repete, portanto não pode ser chave primária desta tabela na granularidade original. O prefixo do CEP deve ser tratado como texto para preservar zeros à esquerda.

### 3.2 Pedidos — Pedidos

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

### 3.3 Itens dos pedidos — Itens dos pedidos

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

### 3.4 Produtos — Produtos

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

### 3.5 Vendedores — Vendedores

Arquivo: `olist_sellers_dataset.csv`

| Atributo | Descrição |
|---|---|
| `seller_id` | Identificador do vendedor. |
| `seller_zip_code_prefix` | Prefixo do CEP do vendedor. |
| `seller_city` | Cidade do vendedor. |
| `seller_state` | Estado do vendedor. |

**Chave primária candidata:** `seller_id`.

**Campo de ligação identificado:** `seller_id`, presente também em Itens dos pedidos.

**Observações:** o prefixo do CEP pode ser utilizado na investigação de informações geográficas e deve ser preservado como texto.

### 3.6 Pagamentos — Pagamentos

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

### 3.7 Avaliações — Avaliações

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

**Chave primária candidata:** combinação de `review_id` + `order_id`, validada como única nesta base.

**Campo de ligação identificado:** `order_id`.

**Observações:** `review_id` isoladamente apresenta 814 ocorrências excedentes por repetição. Entretanto, a combinação `review_id` + `order_id` não apresenta duplicações nem valores nulos na base analisada. Campos de comentários podem estar vazios sem que isso represente necessariamente um erro.

### 3.8 Geolocalização — Geolocalização

Arquivo: `olist_geolocation_dataset.csv`

| Atributo | Descrição |
|---|---|
| `geolocation_zip_code_prefix` | Prefixo do CEP. |
| `geolocation_lat` | Latitude. |
| `geolocation_lng` | Longitude. |
| `geolocation_city` | Cidade. |
| `geolocation_state` | Estado. |

**Chave primária candidata:** pendente de investigação.

**Campos que podem ser utilizados na associação:** prefixos de CEP presentes nas tabelas Clientes e Vendedores.

**Observações:** um mesmo prefixo de CEP pode aparecer em várias linhas. Assim, `geolocation_zip_code_prefix` isoladamente não deve ser considerado chave primária. A análise de duplicatas exatas ainda não foi concluída na primeira entrega.

### 3.9 Categorias — Tradução de categorias

Arquivo: `product_category_name_translation.csv`

| Atributo | Descrição |
|---|---|
| `product_category_name` | Nome da categoria em português. |
| `product_category_name_english` | Nome da categoria em inglês. |

**Chave primária candidata:** `product_category_name`.

**Campo de ligação identificado:** `product_category_name`, também presente na tabela Produtos.

**Observações:** a primeira entrega identificou 13 produtos com categoria preenchida sem correspondência encontrada na tabela de tradução.

## 4. Resumo das chaves primárias candidatas

| Entidade | Chave primária candidata | Situação |
|---|---|---|
| Clientes | `customer_id` | Confirmada nos testes: sem nulos e sem duplicações. |
| Pedidos | `order_id` | Candidata identificada na exploração. |
| Itens dos pedidos | `order_id` + `order_item_id` | Combinação sem duplicações na análise inicial. |
| Produtos | `product_id` | Candidata identificada na exploração. |
| Vendedores | `seller_id` | Candidata identificada na exploração. |
| Pagamentos | `order_id` + `payment_sequential` | Combinação sem duplicações na análise inicial. |
| Avaliações | A definir | Requer investigação de repetições em `review_id`. |
| Geolocalização | A definir | Prefixo de CEP se repete; unicidade não validada. |
| Categorias | `product_category_name` | Candidata a validar. |

As propostas devem ser confirmadas por testes de unicidade e valores ausentes antes da implementação das restrições de chave primária no banco.

## 5. Campos de ligação identificados

| Campo | Entidade de origem | Entidade relacionada |
|---|---|---|
| `customer_id` | Pedidos | Clientes |
| `order_id` | Itens dos pedidos | Pedidos |
| `order_id` | Pagamentos | Pedidos |
| `order_id` | Avaliações | Pedidos |
| `product_id` | Itens dos pedidos | Produtos |
| `seller_id` | Itens dos pedidos | Vendedores |
| `product_category_name` | Produtos | Categorias |
| Prefixo do CEP | Clientes | Geolocalização |
| Prefixo do CEP | Vendedores | Geolocalização |

A identificação desses campos é preliminar e não significa que todas as relações já tenham sido formalizadas como chaves estrangeiras. As cardinalidades e as regras de integridade referencial serão definidas e validadas na etapa de relacionamentos.

## 6. Pontos que exigem investigação complementar

1. **Avaliações:** investigar as repetições de `review_id` e avaliar uma chave adequada para identificar cada registro.
2. **Geolocalização:** verificar duplicatas exatas e estudar uma estrutura que considere múltiplas coordenadas associadas a um prefixo de CEP.
3. **Categorias:** validar a unicidade de `product_category_name` e tratar categorias sem correspondência na tradução.
4. **Clientes:** manter a distinção entre `customer_id` e `customer_unique_id`.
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


## 9. Validação de chaves primárias e estrangeiras

A validação foi executada diretamente nos nove arquivos CSV enviados para análise, considerando valores nulos, duplicações e correspondência entre os campos de ligação. Os resultados abaixo descrevem a extração analisada e devem ser reexecutados caso os arquivos sejam substituídos por outra versão.

### 9.1 Resultado das chaves primárias candidatas

| Tabela | Campo(s) testado(s) | Nulos | Duplicações excedentes | Resultado |
|---|---|---:|---:|---|
| Clientes | `customer_id` | 0 | 0 | Aprovada como PK |
| Clientes | `customer_unique_id` | 0 | 3.345 | Não é PK na tabela original |
| Pedidos | `order_id` | 0 | 0 | Aprovada como PK |
| Itens dos pedidos | `order_id` + `order_item_id` | 0 | 0 | Aprovada como PK composta |
| Produtos | `product_id` | 0 | 0 | Aprovada como PK |
| Vendedores | `seller_id` | 0 | 0 | Aprovada como PK |
| Pagamentos | `order_id` + `payment_sequential` | 0 | 0 | Aprovada como PK composta |
| Avaliações | `review_id` | 0 | 814 | Não é PK isoladamente |
| Avaliações | `review_id` + `order_id` | 0 | 0 | Aprovada como PK composta candidata |
| Geolocalização | `geolocation_zip_code_prefix` | 0 | 981.148 | Não é PK |
| Categorias | `product_category_name` | 0 | 0 | Aprovada como PK candidata |

**Interpretação de `customer_unique_id`:** a tabela original de Clientes possui 99.441 linhas e 96.096 valores distintos de `customer_unique_id`. Foram identificadas 3.345 ocorrências excedentes por repetição, distribuídas entre 2.997 identificadores de pessoa repetidos. Portanto, esse campo não pode ser a PK da tabela original. Se a equipe desejar representar pessoas consumidoras de forma independente dos cadastros associados aos pedidos, recomenda-se criar uma entidade separada **Pessoas**, com `customer_unique_id` como PK, e manter `customer_id` como PK da entidade **Clientes/Cadastros**, relacionando-a a Pessoas por FK. Essa separação é uma decisão de modelagem a ser validada pela equipe.

**Interpretação de Avaliações:** embora `review_id` apareça repetido, a combinação `review_id` + `order_id` identifica as 99.224 linhas sem duplicações ou nulos nesta extração. Ela é uma candidata adequada a chave composta.

### 9.2 Resultado das chaves estrangeiras

| Relação testada | Linhas de origem | Nulos no campo | Linhas sem correspondência |
|---|---:|---:|---:|
| Pedidos.`customer_id` → Clientes.`customer_id` | 99.441 | 0 | 0 |
| Itens dos pedidos.`order_id` → Pedidos.`order_id` | 112.650 | 0 | 0 |
| Itens dos pedidos.`product_id` → Produtos.`product_id` | 112.650 | 0 | 0 |
| Itens dos pedidos.`seller_id` → Vendedores.`seller_id` | 112.650 | 0 | 0 |
| Pagamentos.`order_id` → Pedidos.`order_id` | 103.886 | 0 | 0 |
| Avaliações.`order_id` → Pedidos.`order_id` | 99.224 | 0 | 0 |
| Produtos.`product_category_name` → Categorias.`product_category_name` | 32.951 | 610 | 13 linhas sem correspondência |

As seis primeiras relações não apresentaram valores órfãos. Isso indica que todos os identificadores preenchidos nas tabelas de origem encontram correspondência nas respectivas tabelas referenciadas. Na relação Produtos–Categorias, há 610 produtos sem categoria preenchida e 13 linhas com categoria sem correspondência no arquivo de tradução. Os 13 registros correspondem a duas categorias: `pc_gamer` e `portateis_cozinha_e_preparadores_de_alimentos`.

### 9.3 Geolocalização e prefixos de CEP

O campo `geolocation_zip_code_prefix` não pode ser usado como PK da tabela original: o arquivo possui 1.000.163 linhas, mas apenas 19.015 prefixos distintos. Além disso, foram identificadas 261.831 linhas exatamente duplicadas.

Ao testar o prefixo de CEP como campo de associação:
- Clientes: 278 linhas, correspondentes a 157 prefixos distintos, não encontraram correspondência na tabela de Geolocalização.
- Vendedores: 7 linhas, correspondentes a 7 prefixos, não encontraram correspondência.

Assim, a associação por CEP pode ser útil para análise geográfica, mas a tabela original precisa de tratamento antes de ser usada como dimensão com integridade referencial obrigatória. A equipe deve decidir se irá deduplicar/agrupá-la ou criar uma tabela de CEPs tratados, documentando a regra adotada.

### 9.4 Observações de cardinalidade observadas nos dados

- Cada `customer_id` da tabela Clientes aparece uma única vez na tabela Pedidos desta extração; a relação observada entre essas duas tabelas é 1:1.
- Um pedido pode possuir vários itens: foram encontrados pedidos com até 21 itens.
- Um pedido pode possuir vários pagamentos: foram encontrados pedidos com até 29 registros de pagamento.
- Um pedido pode possuir mais de uma avaliação: foram encontrados pedidos com até 3 registros de avaliação.

As cardinalidades observadas devem ser consideradas junto ao significado do negócio e às regras do dataset antes da definição final do modelo.

### 9.5 Conclusão da validação

Para a estrutura original, os testes sustentam as chaves primárias `customer_id`, `order_id`, `product_id`, `seller_id`, as chaves compostas `order_id` + `order_item_id` e `order_id` + `payment_sequential`, além da chave composta candidata `review_id` + `order_id`. `customer_unique_id` não é único na tabela original e deve ser tratado como identificador de pessoa, podendo fundamentar uma entidade Pessoas separada. A tabela de Geolocalização exige tratamento antes da definição de PK e de uma FK baseada em CEP.
