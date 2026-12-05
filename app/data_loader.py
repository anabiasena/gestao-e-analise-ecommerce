
from pathlib import Path
import pandas as pd


# Caminho da pasta principal do projeto
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"


# Arquivos que serão utilizados na aplicação
ARQUIVOS = {
    "clientes": "olist_customers_dataset.csv",
    "geolocalizacao": "olist_geolocation_dataset.csv",
    "itens_pedido": "olist_order_items_dataset.csv",
    "pagamentos": "olist_order_payments_dataset.csv",
    "avaliacoes": "olist_order_reviews_dataset.csv",
    "pedidos": "olist_orders_dataset.csv",
    "produtos": "olist_products_dataset.csv",
    "vendedores": "olist_sellers_dataset.csv",
    "traducao_categorias": "product_category_name_translation.csv"
}


def carregar_csv(caminho):
    """
    Lê um arquivo CSV e trata possíveis diferenças de codificação.
    """

    try:
        return pd.read_csv(caminho, encoding="utf-8", low_memory=False)

    except UnicodeDecodeError:
        return pd.read_csv(caminho, encoding="latin1", low_memory=False)


def carregar_dados():
    """
    Carrega todos os arquivos CSV da Olist.

    Retorna um dicionário contendo os DataFrames.
    """

    dados = {}

    for nome, arquivo in ARQUIVOS.items():

        caminho = DATA_DIR / arquivo

        if not caminho.exists():
            raise FileNotFoundError(
                f"Arquivo não encontrado: {caminho}"
            )

        dados[nome] = carregar_csv(caminho)

    # Conversão das colunas de data dos pedidos
    colunas_data_pedidos = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    for coluna in colunas_data_pedidos:
        if coluna in dados["pedidos"].columns:
            dados["pedidos"][coluna] = pd.to_datetime(
                dados["pedidos"][coluna],
                errors="coerce"
            )

    # Conversão da data das avaliações
    if "review_creation_date" in dados["avaliacoes"].columns:
        dados["avaliacoes"]["review_creation_date"] = pd.to_datetime(
            dados["avaliacoes"]["review_creation_date"],
            errors="coerce"
        )

    if "review_answer_timestamp" in dados["avaliacoes"].columns:
        dados["avaliacoes"]["review_answer_timestamp"] = pd.to_datetime(
            dados["avaliacoes"]["review_answer_timestamp"],
            errors="coerce"
        )

    return dados


def gerar_resumo(dados):
    """
    Retorna a quantidade de registros e colunas de cada arquivo.
    """

    resumo = []

    for nome, df in dados.items():
        resumo.append({
            "Tabela": nome,
            "Registros": len(df),
            "Colunas": len(df.columns)
        })

    return pd.DataFrame(resumo)
