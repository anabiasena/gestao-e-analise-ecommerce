# Modelo ER, Modelo Relacional e Normalização — Olist

**Projeto:** Gestão e Análise de um E-commerce · **Etapa 2** · **Responsável por esta parte:** Ayra

Este documento consolida o diagrama entidade-relacionamento (ER), o modelo relacional e a análise de normalização, a partir do levantamento de estrutura (Ana Beatriz) e da análise de relacionamentos e cardinalidades (Maria Clara). Os números citados foram conferidos diretamente nos nove CSVs do dataset *Brazilian E-Commerce Public Dataset by Olist*.

## 1. Decisões de modelagem

As decisões abaixo estão **fechadas e confirmadas pelo grupo**. Cada uma traz o motivo de negócio e o efeito nas análises (P1 a P5 da Etapa 1).

### 1.1 Pessoas separada de Clientes: criar

- A base tem 99.441 cadastros (`customer_id`) e 96.096 `customer_unique_id` distintos; 2.997 pessoas aparecem em mais de um cadastro (3.345 ocorrências excedentes). Logo, `customer_unique_id` não pode ser PK de Clientes.
- **Clientes** passa a representar o **cadastro por pedido** (`customer_id`), e **Pessoas** representa o consumidor real (`customer_unique_id`).
- A localização fica em Clientes, não em Pessoas: entre as pessoas com mais de um cadastro, 250 têm CEP diferente entre cadastros, 122 têm cidade diferente e 39 têm UF diferente. Mover a localização para Pessoas perderia informação.
- **Efeito na análise:** contar clientes por `customer_id` infla a base e esconde recompra; indicadores de recorrência usam `customer_unique_id` (Pessoas).
- **Limitação:** Pessoas só tem a própria PK como atributo nos dados atuais. A entidade se justifica pela semântica (recorrência de consumidor) e pela FK, mas o grupo deve saber que é uma entidade "magra". A alternativa é manter `customer_unique_id` como atributo comum em Clientes.

### 1.2 Geolocalização: Prefixos de CEP e Pontos Geográficos (confirmado)

- **Prefixos_CEP**: `cep_prefixo` CHAR(5), PK, com a união dos prefixos de Geolocalização, Clientes e Vendedores (19.177; 19.015 vêm da geolocalização e 162 são adicionais).
- **Pontos_Geograficos**: PK artificial, FK para o prefixo, latitude, longitude, cidade e UF. Só as duplicatas exatas são removidas (261.831 linhas); pontos distintos do mesmo prefixo são preservados.
- Clientes e Vendedores referenciam **Prefixos_CEP**, nunca os pontos, para não multiplicar linhas nas junções.
- Os 8 prefixos com conflito de UF (`02116`, `04011`, `21550`, `23056`, `72915`, `78557`, `79750`, `80630`) são mantidos como estão, sem escolher uma UF arbitrária.
- Prefixos sempre como texto de 5 caracteres, preservando zeros à esquerda desde a leitura dos CSVs.
- **Regra para análises:** estado e cidade vêm sempre de Clientes e Vendedores (`customer_state`, `seller_state`), nunca de Pontos_Geograficos. P3 e P4 já usam `customer_state`, então os 8 conflitos não as afetam.
- **Mapas:** a view `vw_prefixo_centroide` calcula o centroide por prefixo e UF. Nos 8 prefixos conflitantes há uma linha por UF, marcada com `prefixo_conflito_uf`, e a junção usa a UF declarada no cadastro.
- **Restrições em lat/lng:** só a faixa genérica (-90..90 e -180..180). Não há `CHECK` de "dentro do Brasil" sem antes testar nos dados.

### 1.3 Categorias

- **610 produtos sem categoria**: a FK `product_category_name` é **anulável** (`NULL`). Não se grava um texto como "sem categoria" na tabela. Nas análises, a view `vw_categorias_produtos` usa `COALESCE(..., 'sem_categoria')`, a mesma regra do notebook de possibilidades (P1).
- **13 produtos com categoria sem tradução**: 10 de `portateis_cozinha_e_preparadores_de_alimentos` e 3 de `pc_gamer`. **Decisão:** inserir essas 2 categorias em Categorias com **tradução manual**: `pc_gamer` → `pc_gamer` e `portateis_cozinha_e_preparadores_de_alimentos` → `portable_kitchen_and_food_preparers`. É um complemento do grupo, **fora do CSV original**, e deve ser citado como tal; a tradução precisa de conferência pelo grupo. Categorias passa de 71 para 73 linhas, a FK é imposta sem perder produtos e o ranking de receita por categoria (P1) não mostra `NULL` em inglês.

### 1.4 Pedidos sem itens, pagamentos ou avaliações

- **775 pedidos sem itens**: 603 estão `unavailable`, 164 `canceled`, e 8 em estágios iniciais (5 `created`, 2 `invoiced`, 1 `shipped`). Ou seja, 767 dos 775 têm explicação de negócio plausível. Por isso o mínimo de itens por pedido fica **0** no modelo, em vez de 1.
- **1 pedido sem pagamento** (status `delivered`) e **768 sem avaliação**: mínimo 0 nos dois casos. O pedido entregue sem pagamento é tratado como anomalia de dados (`vw_dq_pedidos_entregues_sem_pagamento`), sem alterar a regra.
- **Consequências para as consultas:** receita usa `INNER JOIN` com Itens e exclui `canceled` e `unavailable`; pagamentos são agregados por pedido **antes** de qualquer junção, para não duplicar valores.

## 2. Diagrama entidade-relacionamento

Notação Crow's Foot: `||` exatamente um · `|o` zero ou um · `}|` um ou mais · `}o` zero ou mais.

```mermaid
erDiagram
  PESSOAS ||--|{ CLIENTES : "possui cadastros"
  CLIENTES ||--o{ PEDIDOS : "realiza"
  PEDIDOS ||--o{ ITENS : "contem"
  PRODUTOS ||--o{ ITENS : "aparece em"
  VENDEDORES ||--o{ ITENS : "vende"
  PEDIDOS ||--o{ PAGAMENTOS : "e pago por"
  PEDIDOS ||--o{ AVALIACAO_PEDIDO : "recebe"
  AVALIACOES ||--|{ AVALIACAO_PEDIDO : "refere-se a"
  CATEGORIAS |o--o{ PRODUTOS : "classifica"
  PREFIXOS_CEP ||--o{ PONTOS_GEOGRAFICOS : "possui"
  PREFIXOS_CEP ||--o{ CLIENTES : "localiza"
  PREFIXOS_CEP ||--o{ VENDEDORES : "localiza"

  PESSOAS {
    char customer_unique_id PK
  }
  CLIENTES {
    char customer_id PK
    char customer_unique_id FK
    char customer_zip_code_prefix FK
    varchar customer_city
    char customer_state
  }
  PEDIDOS {
    char order_id PK
    char customer_id FK
    varchar order_status
    timestamp order_purchase_timestamp
  }
  ITENS {
    char order_id PK
    int order_item_id PK
    char product_id FK
    char seller_id FK
    numeric price
    numeric freight_value
  }
  PRODUTOS {
    char product_id PK
    varchar product_category_name FK
  }
  VENDEDORES {
    char seller_id PK
    char seller_zip_code_prefix FK
    varchar seller_city
    char seller_state
  }
  PAGAMENTOS {
    char order_id PK
    int payment_sequential PK
    varchar payment_type
    numeric payment_value
  }
  AVALIACOES {
    char review_id PK
    int review_score
  }
  AVALIACAO_PEDIDO {
    char review_id PK
    char order_id PK
  }
  CATEGORIAS {
    varchar product_category_name PK
    varchar product_category_name_english
  }
  PREFIXOS_CEP {
    char cep_prefixo PK
  }
  PONTOS_GEOGRAFICOS {
    int ponto_geografico_id PK
    char cep_prefixo FK
    double latitude
    double longitude
  }
```

Leitura: Itens, Pagamentos e Avaliacao_Pedido são **entidades dependentes de Pedido** (identificadas pela chave do pedido mais um complemento). Avaliacao_Pedido é a **tabela associativa** do relacionamento N:M entre Pedidos e Avaliações (ver seção 5.2). Para atributos completos, consulte a seção 4.

## 3. Cardinalidades: observado × proposto

O máximo observado **não é regra de negócio** (por exemplo, 21 itens em um pedido não é um limite). Notação (mín,máx) lida do lado indicado.

| Relacionamento | Observado nos dados | Proposto no modelo | Como é garantida | Justificativa |
| --- | --- | --- | --- | --- |
| Pessoas → Clientes | 1..N cadastros por pessoa | (1,N); cliente → pessoa (1,1) | FK NOT NULL (lado 1,1). O mínimo 1 de Pessoas não é imposto; Pessoas é carregada a partir dos cadastros | Todo cadastro tem pessoa; toda pessoa existe por ter cadastro. |
| Clientes → Pedidos | exatamente 1 | (0,N); pedido → cliente (1,1) | FK NOT NULL, **sem** `UNIQUE` | O 1:1 decorre de `customer_id` ser gerado por pedido; um `UNIQUE` barraria um novo pedido no mesmo cadastro. |
| Pedidos → Itens | 0..21 | (0,N); item → pedido (1,1) | FK NOT NULL; mínimo 0 só documentado | 775 pedidos sem itens, quase todos cancelados/indisponíveis; os 8 restantes em `vw_dq_pedidos_sem_itens_inesperado`. |
| Produtos → Itens | 1..527 | (0,N); item → produto (1,1) | FK NOT NULL | Um produto pode existir sem venda. |
| Vendedores → Itens | 1..2.033 | (0,N); item → vendedor (1,1) | FK NOT NULL | Idem. |
| Pedidos → Pagamentos | 0..29 | (0,N); pagamento → pedido (1,1) | FK NOT NULL; anomalia em `vw_dq_pedidos_entregues_sem_pagamento` | 1 pedido entregue sem pagamento. |
| Pedidos ↔ Avaliações | pedido 0..3; avaliação 1..3 pedidos | N:M via Avaliacao_Pedido: pedido (0,N), avaliação (1,N) | PK composta e FKs. O mínimo 1 da avaliação **não** é imposto (trigger atrapalharia a carga); checado em `vw_dq_avaliacoes_sem_pedido` | Ver seção 5.2. |
| Categorias → Produtos | 1..3.029 | (0,N); produto → categoria (0,1) | FK anulável | 610 produtos sem categoria. |
| Prefixos_CEP → Pontos_Geograficos | 0..N | (0,N); ponto → prefixo (1,1) | FK NOT NULL | 162 prefixos sem ponto. |
| Prefixos_CEP → Clientes / Vendedores | n/d | (0,N); cliente e vendedor → prefixo (1,1) | FK NOT NULL | A união de prefixos cobre todos. |

**Status × datas em Pedidos:** a consistência entre `order_status` e as datas (por exemplo, `delivered` sem data de entrega) **não** é imposta por `CHECK`. Fica em `vw_dq_pedidos_status_datas`, para que anomalias dos dados originais não impeçam a carga.

## 4. Modelo relacional

Tipos pensados para PostgreSQL. Identificadores do dataset são hashes de 32 caracteres, por isso `CHAR(32)`.

### Pessoas

| Atributo | Tipo | Restrição |
| --- | --- | --- |
| `customer_unique_id` | CHAR(32) | **PK** |

### Clientes

| Atributo | Tipo | Restrição |
| --- | --- | --- |
| `customer_id` | CHAR(32) | **PK** |
| `customer_unique_id` | CHAR(32) | **FK** → Pessoas, NOT NULL |
| `customer_zip_code_prefix` | CHAR(5) | **FK** → Prefixos_CEP, NOT NULL |
| `customer_city` | VARCHAR(100) | NOT NULL |
| `customer_state` | CHAR(2) | NOT NULL |

### Pedidos

| Atributo | Tipo | Restrição |
| --- | --- | --- |
| `order_id` | CHAR(32) | **PK** |
| `customer_id` | CHAR(32) | **FK** → Clientes, NOT NULL |
| `order_status` | VARCHAR(20) | NOT NULL; CHECK em (`delivered`, `invoiced`, `shipped`, `processing`, `unavailable`, `canceled`, `created`, `approved`) |
| `order_purchase_timestamp` | TIMESTAMP | NOT NULL |
| `order_approved_at` | TIMESTAMP | anulável |
| `order_delivered_carrier_date` | TIMESTAMP | anulável |
| `order_delivered_customer_date` | TIMESTAMP | anulável |
| `order_estimated_delivery_date` | TIMESTAMP | NOT NULL |

### Itens

| Atributo | Tipo | Restrição |
| --- | --- | --- |
| `order_id` | CHAR(32) | **PK (1/2)**, **FK** → Pedidos |
| `order_item_id` | INTEGER | **PK (2/2)** |
| `product_id` | CHAR(32) | **FK** → Produtos, NOT NULL |
| `seller_id` | CHAR(32) | **FK** → Vendedores, NOT NULL |
| `shipping_limit_date` | TIMESTAMP | NOT NULL |
| `price` | NUMERIC(10,2) | NOT NULL; CHECK ≥ 0 |
| `freight_value` | NUMERIC(10,2) | NOT NULL; CHECK ≥ 0 |

### Produtos

| Atributo | Tipo | Restrição |
| --- | --- | --- |
| `product_id` | CHAR(32) | **PK** |
| `product_category_name` | VARCHAR(100) | **FK** → Categorias, **anulável** |
| `product_name_lenght` | INTEGER | anulável (grafia original do CSV) |
| `product_description_lenght` | INTEGER | anulável (grafia original do CSV) |
| `product_photos_qty` | INTEGER | anulável |
| `product_weight_g` | INTEGER | anulável |
| `product_length_cm`, `product_height_cm`, `product_width_cm` | INTEGER | anuláveis |

### Vendedores

| Atributo | Tipo | Restrição |
| --- | --- | --- |
| `seller_id` | CHAR(32) | **PK** |
| `seller_zip_code_prefix` | CHAR(5) | **FK** → Prefixos_CEP, NOT NULL |
| `seller_city` | VARCHAR(100) | NOT NULL |
| `seller_state` | CHAR(2) | NOT NULL |

### Pagamentos

| Atributo | Tipo | Restrição |
| --- | --- | --- |
| `order_id` | CHAR(32) | **PK (1/2)**, **FK** → Pedidos |
| `payment_sequential` | INTEGER | **PK (2/2)** |
| `payment_type` | VARCHAR(20) | NOT NULL; CHECK em (`credit_card`, `boleto`, `voucher`, `debit_card`, `not_defined`) |
| `payment_installments` | INTEGER | NOT NULL |
| `payment_value` | NUMERIC(10,2) | NOT NULL; CHECK ≥ 0 |

### Avaliacoes

| Atributo | Tipo | Restrição |
| --- | --- | --- |
| `review_id` | CHAR(32) | **PK** |
| `review_score` | SMALLINT | NOT NULL; CHECK entre 1 e 5 |
| `review_comment_title` | VARCHAR(255) | anulável |
| `review_comment_message` | TEXT | anulável |
| `review_creation_date` | TIMESTAMP | NOT NULL |
| `review_answer_timestamp` | TIMESTAMP | NOT NULL |

### Avaliacao_Pedido (associativa)

| Atributo | Tipo | Restrição |
| --- | --- | --- |
| `review_id` | CHAR(32) | **PK (1/2)**, **FK** → Avaliacoes |
| `order_id` | CHAR(32) | **PK (2/2)**, **FK** → Pedidos |

### Categorias

| Atributo | Tipo | Restrição |
| --- | --- | --- |
| `product_category_name` | VARCHAR(100) | **PK** |
| `product_category_name_english` | VARCHAR(100) | NOT NULL (as 2 categorias sem tradução no CSV recebem tradução manual, ver 1.3) |

### Prefixos_CEP

| Atributo | Tipo | Restrição |
| --- | --- | --- |
| `cep_prefixo` | CHAR(5) | **PK** |

### Pontos_Geograficos

| Atributo | Tipo | Restrição |
| --- | --- | --- |
| `ponto_geografico_id` | SERIAL / IDENTITY | **PK** (artificial) |
| `cep_prefixo` | CHAR(5) | **FK** → Prefixos_CEP, NOT NULL |
| `latitude`, `longitude` | DOUBLE PRECISION | NOT NULL; CHECK de faixa (-90..90 e -180..180) |
| `cidade` | VARCHAR(100) | NOT NULL |
| `estado` | CHAR(2) | NOT NULL |

Sugestão: `UNIQUE (cep_prefixo, latitude, longitude, cidade, estado)` para impedir que as duplicatas exatas voltem.

## 5. Análise de normalização

### 5.1 Resumo

| Tabela | 1FN | 2FN | 3FN / BCNF | Observação |
| --- | --- | --- | --- | --- |
| Pessoas | ok | ok | ok | Só a PK. |
| Clientes | ok | ok (PK simples) | ok | Ver 5.3. |
| Pedidos | ok | ok (PK simples) | ok | Datas são atributos do pedido; nada derivado armazenado. |
| Itens | ok | ok | ok | Todos os atributos dependem de (`order_id`, `order_item_id`). |
| Produtos | ok | ok (PK simples) | ok | A tradução já está em Categorias. |
| Vendedores | ok | ok (PK simples) | ok | Ver 5.3. |
| Pagamentos | ok | ok | ok | Atributos dependem da chave composta inteira. |
| Avaliações (CSV original) | ok | **viola** | **viola** | Ver 5.2. |
| Categorias | ok | ok | ok |  |
| Prefixos_CEP / Pontos_Geograficos | ok | ok | ok | Ver 5.3. |

### 5.2 Avaliações: dependência parcial confirmada

No CSV original, a PK candidata é (`review_id`, `order_id`). A conferência nos dados mostrou:

- `review_id` aparece repetido em 1.603 linhas, formando 789 identificadores. Destes, 764 aparecem em 2 pedidos e 25 em 3 pedidos (814 repetições excedentes).
- Dentro de cada `review_id` repetido, **nota, título, mensagem, data de criação e data de resposta são idênticos** em todas as linhas (0 divergências nos 789 casos).

Logo, `review_id → review_score, review_comment_title, review_comment_message, review_creation_date, review_answer_timestamp`. Isso é uma **dependência parcial** da chave composta, ou seja, uma violação da 2FN: os atributos descritivos se repetem sem necessidade e ficam sujeitos a anomalias de atualização.

**Correção:** decompor em

- **Avaliacoes**(`review_id`, nota, título, mensagem, datas): 98.410 avaliações únicas (99.224 − 814 repetições);
- **Avaliacao_Pedido**(`review_id`, `order_id`): 99.224 linhas, uma por par avaliação–pedido.

Com isso, Pedidos e Avaliações passam a ser N:M, resolvido pela tabela associativa. É a única decomposição exigida pela normalização.

**Efeito nas consultas:** como uma avaliação pode estar ligada a 2 ou 3 pedidos, contagens e proporções de avaliações usam `COUNT(DISTINCT review_id)`. Para P5 (atraso × nota), a nota é a média por pedido, via Avaliacao_Pedido.

### 5.3 Dependências que parecem violar a 3FN, mas não violam

- **Cidade e UF em Clientes e Vendedores**: seria uma dependência transitiva se vale CEP → cidade/UF. Na geolocalização, isso não vale: 8.559 prefixos têm mais de uma combinação cidade/UF, e 8 têm mais de uma UF. Como o prefixo não determina cidade/UF, os atributos ficam nas tabelas de origem, sem violação.
- **Cidade e UF em Pontos_Geograficos**: dependem do ponto (`ponto_geografico_id`), não só do prefixo.
- **Localização em Pessoas**: não foi movida para lá justamente porque varia entre os cadastros da mesma pessoa (seção 1.1).
- **Prefixos_CEP só com a PK**: é uma tabela de referência que garante integridade para Clientes, Vendedores e Pontos; os 162 prefixos extras existem sem pontos associados.
- **`order_status` e `payment_type`**: poderiam ser tabelas de domínio. Escolhemos `CHECK`, pelo conjunto pequeno e fixo de valores. Se a equipe preferir, a conversão não afeta a normalização.

## 6. Decisões confirmadas pelo grupo

| # | Questão | Decisão confirmada |
| --- | --- | --- |
| 1 | Entidade Pessoas | Manter (seção 1.1). |
| 2 | Prefixos_CEP e Pontos_Geograficos | Manter a divisão; 8 prefixos com conflito de UF mantidos, sem consolidar (seção 1.2). |
| 3a | 610 produtos sem categoria | `NULL` na tabela; `'sem_categoria'` via `COALESCE` nas análises. |
| 3b | 2 categorias sem tradução | Tradução manual, citada como complemento do grupo; inglês NOT NULL. |
| 4 | Cardinalidades mínimas e máximas | Tabela da seção 3; sem `UNIQUE` em `Pedidos.customer_id`; mínimos que o SGBD não impõe ficam em views de qualidade. |
| 5 | Decomposição de Avaliações | Adotar (seção 5.2); contar por `review_id` distinto. |

## 7. Ordem sugerida de carga

1. Categorias (71 + 2 com tradução manual) e Prefixos_CEP (19.177).
2. Pontos_Geograficos (sem duplicatas exatas), Pessoas, Vendedores e Produtos.
3. Clientes e Pedidos.
4. Itens, Pagamentos, Avaliacoes e, por último, Avaliacao_Pedido.

A ordem respeita as FKs: nenhuma tabela é carregada antes das que ela referencia.

## 8. Views do DDL

- **Analíticas:** `vw_categorias_produtos` (categoria tratada, com `sem_categoria`) e `vw_prefixo_centroide` (centroide por prefixo e UF, com marca de conflito).
- **Qualidade de dados** (linhas retornadas = anomalias): `vw_dq_avaliacoes_sem_pedido`, `vw_dq_pedidos_entregues_sem_pagamento`, `vw_dq_pedidos_sem_itens_inesperado` e `vw_dq_pedidos_status_datas`. Devem ser consultadas após a carga e seus resultados registrados.

## 9. Fontes

- `docs/analise_estrutura_tabelas.md` (Ana Beatriz) e `docs/analise_relacionamentos.md` (Maria Clara), com evidências em `docs/resultados_etapa2/`.
- Verificações adicionais feitas diretamente nos CSVs: dependência funcional em `review_id`, status dos pedidos sem itens, variação de localização por `customer_unique_id`, categorias sem tradução.
- Dataset: Olist, *Brazilian E-Commerce Public Dataset by Olist*, Kaggle.
