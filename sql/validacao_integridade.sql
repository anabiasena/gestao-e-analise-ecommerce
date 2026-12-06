-- ===================================================================
-- Etapa 3 — Validação da integridade e qualidade da base Olist
-- Responsável: Maria Clara | PostgreSQL: gestao_ecommerce / olist
-- Executar APÓS a carga. Script somente-leitura.
-- A estrutura é verificada separadamente em verificacao_estrutura.sql.
-- ===================================================================

-- 1) Conferir a conexão ativa antes de executar as demais consultas.
SELECT current_database() AS banco_atual, current_schema() AS schema_atual;

-- 2) Quantidades de registros nas 12 tabelas processadas.
SELECT 'avaliacao_pedido' AS tabela, COUNT(*) AS registros FROM olist.avaliacao_pedido
UNION ALL SELECT 'avaliacoes', COUNT(*) FROM olist.avaliacoes
UNION ALL SELECT 'categorias', COUNT(*) FROM olist.categorias
UNION ALL SELECT 'clientes', COUNT(*) FROM olist.clientes
UNION ALL SELECT 'itens', COUNT(*) FROM olist.itens
UNION ALL SELECT 'pagamentos', COUNT(*) FROM olist.pagamentos
UNION ALL SELECT 'pedidos', COUNT(*) FROM olist.pedidos
UNION ALL SELECT 'pessoas', COUNT(*) FROM olist.pessoas
UNION ALL SELECT 'pontos_geograficos', COUNT(*) FROM olist.pontos_geograficos
UNION ALL SELECT 'prefixos_cep', COUNT(*) FROM olist.prefixos_cep
UNION ALL SELECT 'produtos', COUNT(*) FROM olist.produtos
UNION ALL SELECT 'vendedores', COUNT(*) FROM olist.vendedores
ORDER BY tabela;

-- 3) Comparar quantidades com os CSVs PROCESSADOS da carga.
-- Valores observados na implementação local em 06/12/2026.
WITH esperado(tabela, registros_esperados) AS (
  VALUES
    ('avaliacao_pedido', 99224::bigint), ('avaliacoes', 98410::bigint),
    ('categorias', 73::bigint), ('clientes', 99441::bigint),
    ('itens', 112650::bigint), ('pagamentos', 103886::bigint),
    ('pedidos', 99441::bigint), ('pessoas', 96096::bigint),
    ('pontos_geograficos', 738332::bigint), ('prefixos_cep', 19177::bigint),
    ('produtos', 32951::bigint), ('vendedores', 3095::bigint)
), obtido AS (
  SELECT 'avaliacao_pedido' AS tabela, COUNT(*) AS registros FROM olist.avaliacao_pedido
  UNION ALL SELECT 'avaliacoes', COUNT(*) FROM olist.avaliacoes
  UNION ALL SELECT 'categorias', COUNT(*) FROM olist.categorias
  UNION ALL SELECT 'clientes', COUNT(*) FROM olist.clientes
  UNION ALL SELECT 'itens', COUNT(*) FROM olist.itens
  UNION ALL SELECT 'pagamentos', COUNT(*) FROM olist.pagamentos
  UNION ALL SELECT 'pedidos', COUNT(*) FROM olist.pedidos
  UNION ALL SELECT 'pessoas', COUNT(*) FROM olist.pessoas
  UNION ALL SELECT 'pontos_geograficos', COUNT(*) FROM olist.pontos_geograficos
  UNION ALL SELECT 'prefixos_cep', COUNT(*) FROM olist.prefixos_cep
  UNION ALL SELECT 'produtos', COUNT(*) FROM olist.produtos
  UNION ALL SELECT 'vendedores', COUNT(*) FROM olist.vendedores
)
SELECT e.tabela, e.registros_esperados, o.registros AS registros_obtidos,
       o.registros - e.registros_esperados AS diferenca,
       CASE WHEN o.registros = e.registros_esperados THEN 'OK'
            ELSE 'DIVERGENTE' END AS status
FROM esperado e JOIN obtido o USING (tabela)
ORDER BY e.tabela;

-- 4) Integridade referencial: lista de restrições e validação pelo PostgreSQL.
SELECT con.conname AS restricao, con.conrelid::regclass AS tabela_origem,
       con.confrelid::regclass AS tabela_referenciada,
       CASE WHEN con.convalidated THEN 'VALIDADA'
            ELSE 'NAO VALIDADA' END AS situacao
FROM pg_constraint con
WHERE con.contype = 'f'
  AND con.connamespace = 'olist'::regnamespace
ORDER BY tabela_origem, restricao;

-- 5) Resumo das FKs.
SELECT COUNT(*) AS total_fks,
       COUNT(*) FILTER (WHERE convalidated) AS fks_validadas,
       COUNT(*) FILTER (WHERE NOT convalidated) AS fks_nao_validadas
FROM pg_constraint
WHERE contype = 'f' AND connamespace = 'olist'::regnamespace;

-- 6) Views de qualidade: linhas encontradas NÃO implicam falha da carga.
SELECT 'avaliacoes_sem_pedido' AS verificacao, COUNT(*) AS ocorrencias
FROM olist.vw_dq_avaliacoes_sem_pedido
UNION ALL SELECT 'pedidos_entregues_sem_pagamento', COUNT(*)
FROM olist.vw_dq_pedidos_entregues_sem_pagamento
UNION ALL SELECT 'pedidos_sem_itens_inesperado', COUNT(*)
FROM olist.vw_dq_pedidos_sem_itens_inesperado
UNION ALL SELECT 'pedidos_status_datas', COUNT(*)
FROM olist.vw_dq_pedidos_status_datas
ORDER BY verificacao;

-- 7) Classificação das inconsistências de status e datas.
SELECT problema, COUNT(*) AS ocorrencias
FROM olist.vw_dq_pedidos_status_datas
GROUP BY problema
ORDER BY ocorrencias DESC, problema;

-- 8) Evidências detalhadas das quatro views.
SELECT order_id, order_status, problema
FROM olist.vw_dq_pedidos_status_datas
ORDER BY problema, order_id;

SELECT order_id
FROM olist.vw_dq_pedidos_entregues_sem_pagamento ORDER BY order_id;

SELECT order_id, order_status
FROM olist.vw_dq_pedidos_sem_itens_inesperado
ORDER BY order_id, order_status;

SELECT review_id
FROM olist.vw_dq_avaliacoes_sem_pedido ORDER BY review_id;

-- Obs.: total de ocorrências somadas entre views não representa,
-- necessariamente, quantidade de pedidos distintos.
