import os
from contextlib import contextmanager

import psycopg2
import streamlit as st
from psycopg2.extras import RealDictCursor


def _configuracao():
    """Obtém as credenciais sem armazená-las no código-fonte."""
    configuracao = {}

    try:
        secrets = st.secrets.get("postgresql", {})
        configuracao = {
            "host": secrets.get("host"),
            "port": secrets.get("port", 5432),
            "dbname": secrets.get("dbname", "gestao_ecommerce"),
            "user": secrets.get("user"),
            "password": secrets.get("password"),
        }
    except Exception:
        configuracao = {}

    variaveis = {
        "host": "PGHOST",
        "port": "PGPORT",
        "dbname": "PGDATABASE",
        "user": "PGUSER",
        "password": "PGPASSWORD",
    }

    for chave, variavel in variaveis.items():
        valor = os.getenv(variavel)
        if valor:
            configuracao[chave] = valor

    configuracao.setdefault("host", "localhost")
    configuracao.setdefault("port", 5432)
    configuracao.setdefault("dbname", "gestao_ecommerce")
    configuracao.setdefault("user", "postgres")

    faltantes = [
        campo for campo in ("password",)
        if not configuracao.get(campo)
    ]
    if faltantes:
        raise ValueError(
            "Credenciais do PostgreSQL não configuradas. "
            "Defina PGPASSWORD no ambiente ou configure "
            "[postgresql] em .streamlit/secrets.toml."
        )

    return configuracao


def conectar():
    """Abre uma conexão com o banco PostgreSQL do projeto."""
    return psycopg2.connect(
        **_configuracao(),
        connect_timeout=8,
        application_name="olist_streamlit",
    )


@contextmanager
def obter_conexao():
    """Fornece conexão e garante seu fechamento."""
    conexao = conectar()
    try:
        yield conexao
    finally:
        conexao.close()


def testar_conexao():
    """Valida conexão, banco ativo e schema esperado."""
    with obter_conexao() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    current_database(),
                    current_user,
                    EXISTS (
                        SELECT 1
                        FROM information_schema.schemata
                        WHERE schema_name = 'olist'
                    )
                """
            )
            banco, usuario, schema_existe = cursor.fetchone()

    if not schema_existe:
        raise RuntimeError(
            "Conexão estabelecida, mas o schema 'olist' não foi encontrado."
        )

    return {"banco": banco, "usuario": usuario, "schema": "olist"}


def consultar_df(comando, parametros=None):
    """Executa SELECT e devolve os resultados em um DataFrame."""
    import pandas as pd

    with obter_conexao() as conexao:
        return pd.read_sql_query(comando, conexao, params=parametros)


def executar(comando, parametros=None):
    """Executa uma instrução de escrita dentro de uma transação."""
    with obter_conexao() as conexao:
        with conexao:
            with conexao.cursor() as cursor:
                cursor.execute(comando, parametros)
                return cursor.rowcount
