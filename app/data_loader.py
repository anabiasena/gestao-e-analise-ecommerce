from pathlib import Path
import pandas as pd

from database import consultar_df


# Caminho da pasta principal do projeto
BASE_DIR = Path(__file__).resolve().parent.parent


def carregar_dados(tabelas=None):
    """
    Carrega os dados diretamente do PostgreSQL (schema olist).

    Mantém os mesmos nomes de DataFrames utilizados pelas páginas do sistema,
    para preservar os filtros, indicadores e gráficos já implementados.
    """
    consultas = {
        "clientes": """
            SELECT
                customer_id,
                customer_unique_id,
                customer_zip_code_prefix,
                customer_city,
                customer_state
            FROM olist.clientes
        """,
        "itens_pedido": """
            SELECT
                order_id,
                order_item_id,
                product_id,
                seller_id,
                shipping_limit_date,
                price,
                freight_value
            FROM olist.itens
        """,
        "pagamentos": """
            SELECT
                order_id,
                payment_sequential,
                payment_type,
                payment_installments,
                payment_value
            FROM olist.pagamentos
        """,
        "avaliacoes": """
            SELECT
                a.review_id,
                ap.order_id,
                a.review_score,
                a.review_comment_title,
                a.review_comment_message,
                a.review_creation_date,
                a.review_answer_timestamp
            FROM olist.avaliacoes AS a
            INNER JOIN olist.avaliacao_pedido AS ap
                ON ap.review_id = a.review_id
        """,
        "pedidos": """
            SELECT
                order_id,
                customer_id,
                order_status,
                order_purchase_timestamp,
                order_approved_at,
                order_delivered_carrier_date,
                order_delivered_customer_date,
                order_estimated_delivery_date
            FROM olist.pedidos
        """,
        "produtos": """
            SELECT
                product_id,
                product_category_name,
                product_name_lenght,
                product_description_lenght,
                product_photos_qty,
                product_weight_g,
                product_length_cm,
                product_height_cm,
                product_width_cm,
                product_ativo
            FROM olist.produtos
        """,
        "vendedores": """
            SELECT
                seller_id,
                seller_zip_code_prefix,
                seller_city,
                seller_state
            FROM olist.vendedores
        """,
        "traducao_categorias": """
            SELECT
                product_category_name,
                product_category_name_english
            FROM olist.categorias
        """
    }

    dados = {}

    for nome, comando in consultas.items():
        if tabelas is None or nome in tabelas:
            dados[nome] = consultar_df(comando)

    # Garante tipos datetime para as colunas utilizadas nos filtros e cálculos.
    colunas_data_pedidos = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    if "pedidos" in dados:
        for coluna in colunas_data_pedidos:
            dados["pedidos"][coluna] = pd.to_datetime(
                dados["pedidos"][coluna], errors="coerce"
            )

    if "itens_pedido" in dados:
        dados["itens_pedido"]["shipping_limit_date"] = pd.to_datetime(
            dados["itens_pedido"]["shipping_limit_date"], errors="coerce"
        )

    if "avaliacoes" in dados:
        for coluna in ["review_creation_date", "review_answer_timestamp"]:
            dados["avaliacoes"][coluna] = pd.to_datetime(
                dados["avaliacoes"][coluna], errors="coerce"
            )

    return dados


def carregar_dados_produtos():
    """
    Carrega somente produtos e categorias, sem consultar as demais tabelas.
    Essa função é usada nas telas de gestão de produtos.
    """
    return {
        "produtos": consultar_df("""
            SELECT
                product_id,
                product_category_name,
                product_name_lenght,
                product_description_lenght,
                product_photos_qty,
                product_weight_g,
                product_length_cm,
                product_height_cm,
                product_width_cm,
                product_ativo
            FROM olist.produtos
        """),
        "traducao_categorias": consultar_df("""
            SELECT product_category_name, product_category_name_english
            FROM olist.categorias
        """),
    }


def gerar_resumo(dados):
    """
    Retorna a quantidade de registros e colunas de cada DataFrame carregado.
    """

    resumo = []

    for nome, df in dados.items():
        resumo.append({
            "Tabela": nome,
            "Registros": len(df),
            "Colunas": len(df.columns)
        })

    return pd.DataFrame(resumo)
