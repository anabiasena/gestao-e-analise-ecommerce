-- =====================================================================
-- Reinicia o schema olist (apaga TODAS as tabelas, views e dados dele).
-- Use quando precisar refazer a instalação do zero, antes de rodar de novo
-- sql/ddl_modelo_relacional.sql. Só afeta o banco em que for executado.
-- =====================================================================
DROP SCHEMA IF EXISTS olist CASCADE;
