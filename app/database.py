import os
from contextlib import contextmanager

import psycopg2
import streamlit as st


def _configuracao():
    config = {}
    try:
        secrets = st.secrets.get("postgresql", {})
        config = {
            "host": secrets.get("host"),
            "port": secrets.get("port", 5432),
            "dbname": secrets.get("dbname", "gestao_ecommerce"),
            "user": secrets.get("user"),
            "password": secrets.get("password"),
            "sslmode": secrets.get("sslmode"),
        }
    except Exception:
        pass

    env = {
        "host": "PGHOST",
        "port": "PGPORT",
        "dbname": "PGDATABASE",
        "user": "PGUSER",
        "password": "PGPASSWORD",
        "sslmode": "PGSSLMODE",
    }
    for key, name in env.items():
        if os.getenv(name):
            config[key] = os.getenv(name)

    config.setdefault("host", "localhost")
    config.setdefault("port", 5432)
    config.setdefault("dbname", "gestao_ecommerce")
    config.setdefault("user", "postgres")

    # Remove parâmetros opcionais vazios para não sobrescrever padrões
    # do driver com None.
    config = {key: value for key, value in config.items() if value is not None}

    if not config.get("password"):
        raise ValueError(
            "Senha não configurada. Defina PGPASSWORD no ambiente "
            "ou configure [postgresql] em .streamlit/secrets.toml."
        )
    return config


def conectar():
    conexao = psycopg2.connect(
        **_configuracao(),
        connect_timeout=8,
        application_name="olist_streamlit",
    )

    # O Neon Pooler não aceita search_path em startup options.
    # Definimos o schema depois que a conexão é estabelecida.
    try:
        with conexao.cursor() as cursor:
            cursor.execute("SET search_path TO olist, public")
    except Exception:
        conexao.close()
        raise

    return conexao


@contextmanager
def obter_conexao():
    conexao = conectar()
    try:
        yield conexao
    finally:
        conexao.close()


def testar_conexao():
    with obter_conexao() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute("""
                SELECT current_database(), current_user,
                       EXISTS (
                           SELECT 1 FROM information_schema.schemata
                           WHERE schema_name = 'olist'
                       )
            """)
            banco, usuario, schema_existe = cursor.fetchone()

    if not schema_existe:
        raise RuntimeError(
            "Conexão realizada, mas o schema 'olist' não foi encontrado."
        )
    return {"banco": banco, "usuario": usuario, "schema": "olist"}


def consultar_df(comando, parametros=None):
    import pandas as pd
    with obter_conexao() as conexao:
        return pd.read_sql_query(comando, conexao, params=parametros)


def executar(comando, parametros=None):
    # OLIST_AUTH_START: defesa no servidor, além de botões desabilitados.
    from auth import usuario_admin
    if not usuario_admin():
        raise PermissionError("Apenas administradores podem modificar o banco de dados.")
    # OLIST_AUTH_END
    with obter_conexao() as conexao:
        with conexao:
            with conexao.cursor() as cursor:
                cursor.execute(comando, parametros)
                return cursor.rowcount
