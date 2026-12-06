-- =====================================================================
-- Modelo relacional — Gestão e Análise de um E-commerce (Olist)
-- Etapa 2
-- SGBD: PostgreSQL
--
-- DDL baseado no documento "Modelo ER, Modelo Relacional e Normalização —
-- Olist". Decisões confirmadas pelo grupo:
--   * entidade Pessoas separada de Clientes;
--   * Prefixos_CEP e Pontos_Geograficos separados; conflitos de UF mantidos;
--   * Avaliações decompostas em Avaliacoes + Avaliacao_Pedido (2FN);
--   * sem UNIQUE em pedidos.customer_id;
--   * FK de produtos.product_category_name anulável (610 produtos sem categoria);
--   * as 2 categorias sem tradução recebem tradução manual (inglês NOT NULL);
--   * cardinalidades mínimas 0 em itens, pagamentos e avaliações por pedido.
-- Ordem de criação respeita as dependências entre FKs.
-- Ao final: views analíticas (vw_*) e views de qualidade de dados (vw_dq_*).
-- =====================================================================

CREATE SCHEMA IF NOT EXISTS olist;
SET search_path TO olist;

-- ---------------------------------------------------------------------
-- Tabelas de referência
-- ---------------------------------------------------------------------

-- Inclui as 71 categorias traduzidas + 2 sem tradução no arquivo original
-- (pc_gamer e portateis_cozinha_e_preparadores_de_alimentos), totalizando 73.
-- As 2 traduções são complemento manual do grupo (fora do CSV original):
--   pc_gamer                                       -> 'pc_gamer'
--   portateis_cozinha_e_preparadores_de_alimentos  -> 'portable_kitchen_and_food_preparers'
-- Por isso o inglês pode ser NOT NULL.
CREATE TABLE categorias (
    product_category_name         VARCHAR(100) PRIMARY KEY,
    product_category_name_english VARCHAR(100) NOT NULL
);

-- União dos prefixos de geolocalização, clientes e vendedores (19.177).
-- Sempre texto de 5 caracteres, para preservar zeros à esquerda.
CREATE TABLE prefixos_cep (
    cep_prefixo CHAR(5) PRIMARY KEY,
    CONSTRAINT ck_prefixos_cep_formato CHECK (cep_prefixo ~ '^[0-9]{5}$')
);

-- Um prefixo pode ter vários pontos. Duplicatas exatas são removidas na carga;
-- o UNIQUE impede que voltem. Conflitos de UF por prefixo são mantidos (8
-- prefixos). Regra para análises: cidade/UF vêm de clientes e vendedores,
-- nunca de pontos_geograficos; esta tabela serve a mapas (ver vw_prefixo_centroide).
CREATE TABLE pontos_geograficos (
    ponto_geografico_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    cep_prefixo         CHAR(5)          NOT NULL REFERENCES prefixos_cep (cep_prefixo),
    latitude            DOUBLE PRECISION NOT NULL,
    longitude           DOUBLE PRECISION NOT NULL,
    cidade              VARCHAR(100)     NOT NULL,
    estado              CHAR(2)          NOT NULL,
    CONSTRAINT uq_pontos_geograficos UNIQUE (cep_prefixo, latitude, longitude, cidade, estado),
    -- Só a faixa geográfica genérica. Não há CHECK de "dentro do Brasil" sem
    -- antes testar os dados.
    CONSTRAINT ck_pontos_latitude  CHECK (latitude  BETWEEN -90  AND 90),
    CONSTRAINT ck_pontos_longitude CHECK (longitude BETWEEN -180 AND 180)
);

-- ---------------------------------------------------------------------
-- Pessoas, clientes e vendedores
-- ---------------------------------------------------------------------

CREATE TABLE pessoas (
    customer_unique_id CHAR(32) PRIMARY KEY
);

-- Cadastro por pedido. A localização fica aqui (e não em pessoas), pois varia
-- entre cadastros da mesma pessoa.
CREATE TABLE clientes (
    customer_id              CHAR(32)     PRIMARY KEY,
    customer_unique_id       CHAR(32)     NOT NULL REFERENCES pessoas (customer_unique_id),
    customer_zip_code_prefix CHAR(5)      NOT NULL REFERENCES prefixos_cep (cep_prefixo),
    customer_city            VARCHAR(100) NOT NULL,
    customer_state           CHAR(2)      NOT NULL
);

CREATE TABLE vendedores (
    seller_id              CHAR(32)     PRIMARY KEY,
    seller_zip_code_prefix CHAR(5)      NOT NULL REFERENCES prefixos_cep (cep_prefixo),
    seller_city            VARCHAR(100) NOT NULL,
    seller_state           CHAR(2)      NOT NULL
);

-- ---------------------------------------------------------------------
-- Produtos
-- ---------------------------------------------------------------------

-- 610 produtos não têm categoria nem atributos descritivos: FKs/campos anuláveis.
-- Grafia "lenght" mantida como no CSV original.
CREATE TABLE produtos (
    product_id                 CHAR(32)     PRIMARY KEY,
    product_category_name      VARCHAR(100) REFERENCES categorias (product_category_name),
    product_name_lenght        INTEGER,
    product_description_lenght INTEGER,
    product_photos_qty         INTEGER,
    product_weight_g           INTEGER,
    product_length_cm          INTEGER,
    product_height_cm          INTEGER,
    product_width_cm           INTEGER,
    product_ativo               BOOLEAN NOT NULL DEFAULT TRUE
);

-- ---------------------------------------------------------------------
-- Pedidos e entidades dependentes
-- ---------------------------------------------------------------------

-- Sem UNIQUE em customer_id: o 1:1 observado decorre de como o dataset gera
-- customer_id (um por pedido), não de uma regra de negócio. Um UNIQUE barraria
-- um segundo pedido no mesmo cadastro.
-- Consistência entre order_status e datas NÃO é imposta por CHECK: ver
-- vw_dq_pedidos_status_datas (relatório de qualidade).
CREATE TABLE pedidos (
    order_id                      CHAR(32)    PRIMARY KEY,
    customer_id                   CHAR(32)    NOT NULL REFERENCES clientes (customer_id),
    order_status                  VARCHAR(20) NOT NULL,
    order_purchase_timestamp      TIMESTAMP   NOT NULL,
    order_approved_at             TIMESTAMP,
    order_delivered_carrier_date  TIMESTAMP,
    order_delivered_customer_date TIMESTAMP,
    order_estimated_delivery_date TIMESTAMP   NOT NULL,
    CONSTRAINT ck_pedidos_status CHECK (order_status IN
        ('delivered', 'invoiced', 'shipped', 'processing',
         'unavailable', 'canceled', 'created', 'approved'))
);

-- Um pedido pode não ter itens (775 casos, quase todos cancelados/indisponíveis).
CREATE TABLE itens (
    order_id            CHAR(32)      NOT NULL REFERENCES pedidos (order_id),
    order_item_id       INTEGER       NOT NULL,
    product_id          CHAR(32)      NOT NULL REFERENCES produtos (product_id),
    seller_id           CHAR(32)      NOT NULL REFERENCES vendedores (seller_id),
    shipping_limit_date TIMESTAMP     NOT NULL,
    price               NUMERIC(10,2) NOT NULL,
    freight_value       NUMERIC(10,2) NOT NULL,
    PRIMARY KEY (order_id, order_item_id),
    CONSTRAINT ck_itens_price   CHECK (price >= 0),
    CONSTRAINT ck_itens_freight CHECK (freight_value >= 0)
);

CREATE TABLE pagamentos (
    order_id             CHAR(32)      NOT NULL REFERENCES pedidos (order_id),
    payment_sequential   INTEGER       NOT NULL,
    payment_type         VARCHAR(20)   NOT NULL,
    payment_installments INTEGER       NOT NULL,
    payment_value        NUMERIC(10,2) NOT NULL,
    PRIMARY KEY (order_id, payment_sequential),
    CONSTRAINT ck_pagamentos_tipo CHECK (payment_type IN
        ('credit_card', 'boleto', 'voucher', 'debit_card', 'not_defined')),
    CONSTRAINT ck_pagamentos_parcelas CHECK (payment_installments >= 0),
    CONSTRAINT ck_pagamentos_valor    CHECK (payment_value >= 0)
);

-- ---------------------------------------------------------------------
-- Avaliações (decomposição para 2FN: review_id determina os atributos)
-- ---------------------------------------------------------------------

CREATE TABLE avaliacoes (
    review_id               CHAR(32)     PRIMARY KEY,
    review_score            SMALLINT     NOT NULL,
    review_comment_title    VARCHAR(255),
    review_comment_message  TEXT,
    review_creation_date    TIMESTAMP    NOT NULL,
    review_answer_timestamp TIMESTAMP    NOT NULL,
    CONSTRAINT ck_avaliacoes_nota CHECK (review_score BETWEEN 1 AND 5)
);

-- Tabela associativa N:M entre avaliações e pedidos.
-- Mínimo 1 pedido por avaliação (1,N) não é imposto pelo SGBD (um trigger
-- atrapalharia a carga em lote); é verificado por vw_dq_avaliacoes_sem_pedido.
CREATE TABLE avaliacao_pedido (
    review_id CHAR(32) NOT NULL REFERENCES avaliacoes (review_id),
    order_id  CHAR(32) NOT NULL REFERENCES pedidos (order_id),
    PRIMARY KEY (review_id, order_id)
);

-- ---------------------------------------------------------------------
-- Índices nas FKs que não são cobertas por uma PK
-- ---------------------------------------------------------------------

CREATE INDEX ix_clientes_pessoa       ON clientes (customer_unique_id);
CREATE INDEX ix_clientes_cep          ON clientes (customer_zip_code_prefix);
CREATE INDEX ix_vendedores_cep        ON vendedores (seller_zip_code_prefix);
-- (sem índice em pontos_geograficos.cep_prefixo: o UNIQUE composto, que tem
--  cep_prefixo como primeira coluna, já atende às buscas por prefixo.)
CREATE INDEX ix_produtos_categoria    ON produtos (product_category_name);
CREATE INDEX ix_pedidos_cliente       ON pedidos (customer_id);
CREATE INDEX ix_itens_produto         ON itens (product_id);
CREATE INDEX ix_itens_vendedor        ON itens (seller_id);
CREATE INDEX ix_avaliacao_pedido_ped  ON avaliacao_pedido (order_id);

-- ---------------------------------------------------------------------
-- Views analíticas
-- ---------------------------------------------------------------------

-- Produtos com categoria já tratada. Produtos sem categoria (NULL na tabela)
-- aparecem como 'sem_categoria', mesma regra do notebook de possibilidades (P1).
CREATE VIEW vw_categorias_produtos AS
SELECT p.product_id,
       COALESCE(p.product_category_name, 'sem_categoria')    AS categoria,
       COALESCE(c.product_category_name_english, 'sem_categoria') AS categoria_en
FROM produtos p
LEFT JOIN categorias c ON c.product_category_name = p.product_category_name;

-- Centroide por prefixo E UF (média de lat/lng dos pontos).
-- Prefixos com conflito de UF aparecem em mais de uma linha, com
-- prefixo_conflito_uf = TRUE: nesses casos, junte também pela UF declarada no
-- cadastro (ex.: ... JOIN vw_prefixo_centroide v
--                      ON v.cep_prefixo = c.customer_zip_code_prefix
--                     AND (NOT v.prefixo_conflito_uf OR v.estado = c.customer_state)).
-- Nunca junte clientes/vendedores direto a pontos_geograficos (multiplica linhas).
CREATE VIEW vw_prefixo_centroide AS
SELECT cep_prefixo,
       estado,
       AVG(latitude)  AS latitude_media,
       AVG(longitude) AS longitude_media,
       COUNT(*)       AS qtd_pontos,
       (COUNT(*) OVER (PARTITION BY cep_prefixo) > 1) AS prefixo_conflito_uf
FROM pontos_geograficos
GROUP BY cep_prefixo, estado;

-- ---------------------------------------------------------------------
-- Views de qualidade de dados (regras de negócio não impostas por constraint)
-- Todas devem ser revisadas após a carga; linhas retornadas = anomalias.
-- ---------------------------------------------------------------------

-- Cardinalidade (1,N) de avaliação para pedido.
CREATE VIEW vw_dq_avaliacoes_sem_pedido AS
SELECT a.review_id
FROM avaliacoes a
LEFT JOIN avaliacao_pedido ap ON ap.review_id = a.review_id
WHERE ap.review_id IS NULL;

-- Pedido entregue sem nenhum pagamento (1 caso observado).
CREATE VIEW vw_dq_pedidos_entregues_sem_pagamento AS
SELECT o.order_id
FROM pedidos o
WHERE o.order_status = 'delivered'
  AND NOT EXISTS (SELECT 1 FROM pagamentos pg WHERE pg.order_id = o.order_id);

-- Pedidos sem itens que não estão cancelados/indisponíveis (8 casos observados).
CREATE VIEW vw_dq_pedidos_sem_itens_inesperado AS
SELECT o.order_id, o.order_status
FROM pedidos o
WHERE o.order_status NOT IN ('canceled', 'unavailable')
  AND NOT EXISTS (SELECT 1 FROM itens i WHERE i.order_id = o.order_id);

-- Inconsistências entre status e datas.
CREATE VIEW vw_dq_pedidos_status_datas AS
SELECT order_id, order_status, 'entregue sem data de entrega ao cliente' AS problema
FROM pedidos
WHERE order_status = 'delivered' AND order_delivered_customer_date IS NULL
UNION ALL
SELECT order_id, order_status, 'data de entrega ao cliente com status diferente de delivered'
FROM pedidos
WHERE order_status <> 'delivered' AND order_delivered_customer_date IS NOT NULL
UNION ALL
SELECT order_id, order_status, 'aprovação anterior à compra'
FROM pedidos
WHERE order_approved_at < order_purchase_timestamp
UNION ALL
SELECT order_id, order_status, 'entrega ao cliente anterior à compra'
FROM pedidos
WHERE order_delivered_customer_date < order_purchase_timestamp;

-- ---------------------------------------------------------------------
-- Ordem sugerida de carga
--   1. categorias (73, com as 2 traduções manuais), prefixos_cep
--   2. pontos_geograficos, pessoas, vendedores, produtos
--   3. clientes, pedidos
--   4. itens, pagamentos, avaliacoes, avaliacao_pedido
-- ---------------------------------------------------------------------