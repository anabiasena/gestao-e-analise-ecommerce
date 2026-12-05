-- =====================================================================
-- Verificação da estrutura do banco gestao_ecommerce (schema olist)
-- Etapa 3 — roda DEPOIS de executar sql/ddl_modelo_relacional.sql.
-- Resultado: uma linha por verificação, com esperado, obtido e status.
-- Todas as linhas devem estar com status OK.
-- Não depende de dados: pode rodar com as tabelas vazias.
-- =====================================================================

WITH
esperadas AS (
    SELECT unnest(ARRAY['categorias','prefixos_cep','pontos_geograficos','pessoas',
                        'clientes','vendedores','produtos','pedidos','itens',
                        'pagamentos','avaliacoes','avaliacao_pedido']) AS tabela
),
constr AS (
    SELECT c.contype, c.conrelid, c.conkey
    FROM pg_constraint c
    JOIN pg_namespace n ON n.oid = c.connamespace
    WHERE n.nspname = 'olist'
),
verif AS (
    SELECT 1 AS ordem, 'Schema olist existe' AS verificacao, 1::bigint AS esperado,
           (SELECT count(*) FROM pg_namespace WHERE nspname = 'olist') AS obtido
    UNION ALL
    SELECT 2, 'Tabelas no schema olist', 12,
           (SELECT count(*) FROM information_schema.tables
             WHERE table_schema = 'olist' AND table_type = 'BASE TABLE')
    UNION ALL
    SELECT 3, 'Tabelas esperadas que estão faltando', 0,
           (SELECT count(*) FROM esperadas e
             WHERE NOT EXISTS (SELECT 1 FROM information_schema.tables t
                                WHERE t.table_schema = 'olist' AND t.table_name = e.tabela))
    UNION ALL
    SELECT 4, 'Tabelas sem chave primária', 0,
           (SELECT count(*) FROM esperadas e
             WHERE NOT EXISTS (SELECT 1 FROM constr c
                                WHERE c.contype = 'p'
                                  AND c.conrelid = ('olist.' || e.tabela)::regclass))
    UNION ALL
    SELECT 5, 'Chaves estrangeiras', 12,
           (SELECT count(*) FROM constr WHERE contype = 'f')
    UNION ALL
    SELECT 6, 'Restrições CHECK', 10,
           (SELECT count(*) FROM constr WHERE contype = 'c')
    UNION ALL
    SELECT 7, 'Restrições UNIQUE (uq_pontos_geograficos)', 1,
           (SELECT count(*) FROM constr WHERE contype = 'u')
    UNION ALL
    SELECT 8, 'Índices no schema (PKs + UNIQUE + ix_*)', 21,
           (SELECT count(*) FROM pg_indexes WHERE schemaname = 'olist')
    UNION ALL
    SELECT 9, 'FKs sem índice de apoio', 0,
           (SELECT count(*) FROM constr f
             WHERE f.contype = 'f'
               AND NOT EXISTS (SELECT 1 FROM pg_index i
                                WHERE i.indrelid = f.conrelid
                                  AND i.indkey[0] = f.conkey[1]))
    UNION ALL
    SELECT 10, 'Coluna identity (pontos_geograficos.ponto_geografico_id)', 1,
           (SELECT count(*) FROM information_schema.columns
             WHERE table_schema = 'olist' AND is_identity = 'YES')
    UNION ALL
    SELECT 11, 'Views (2 vw_* analíticas + 4 vw_dq_*)', 6,
           (SELECT count(*) FROM information_schema.views WHERE table_schema = 'olist')
    UNION ALL
    SELECT 12, 'Views vw_dq_*', 4,
           (SELECT count(*) FROM information_schema.views
             WHERE table_schema = 'olist' AND table_name LIKE 'vw\_dq\_%')
    UNION ALL
    SELECT 13, 'pedidos.customer_id SEM restrição UNIQUE (decisão do grupo)', 0,
           (SELECT count(*) FROM constr c
             WHERE c.contype IN ('u', 'p')
               AND c.conrelid = 'olist.pedidos'::regclass
               AND c.conkey = ARRAY[(SELECT attnum FROM pg_attribute
                                      WHERE attrelid = 'olist.pedidos'::regclass
                                        AND attname = 'customer_id')]::smallint[])
    UNION ALL
    SELECT 14, 'categorias.product_category_name_english é NOT NULL', 1,
           (SELECT count(*) FROM information_schema.columns
             WHERE table_schema = 'olist' AND table_name = 'categorias'
               AND column_name = 'product_category_name_english' AND is_nullable = 'NO')
    UNION ALL
    SELECT 15, 'produtos.product_category_name é anulável', 1,
           (SELECT count(*) FROM information_schema.columns
             WHERE table_schema = 'olist' AND table_name = 'produtos'
               AND column_name = 'product_category_name' AND is_nullable = 'YES')
)
SELECT ordem, verificacao, esperado, obtido,
       CASE WHEN esperado = obtido THEN 'OK' ELSE 'FALHOU' END AS status
FROM verif
ORDER BY ordem;
