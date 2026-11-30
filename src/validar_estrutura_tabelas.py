"""
Valida a estrutura das tabelas do dataset Olist.

Como executar a partir da raiz do repositório:
    python3 src/validar_estrutura_tabelas.py

Por padrão, os CSVs devem estar em data/raw/.
Também é possível informar outro diretório:
    python3 src/validar_estrutura_tabelas.py --data-dir caminho/para/csvs

Dependência:
    pip install pandas

O script apenas analisa e imprime resultados. Não altera os CSVs.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


ARQUIVOS = {
    "clientes": "olist_customers_dataset.csv",
    "pedidos": "olist_orders_dataset.csv",
    "itens": "olist_order_items_dataset.csv",
    "produtos": "olist_products_dataset.csv",
    "vendedores": "olist_sellers_dataset.csv",
    "pagamentos": "olist_order_payments_dataset.csv",
    "avaliacoes": "olist_order_reviews_dataset.csv",
    "geolocalizacao": "olist_geolocation_dataset.csv",
    "categorias": "product_category_name_translation.csv",
}


def carregar_tabelas(pasta: Path) -> dict[str, pd.DataFrame]:
    """Carrega os nove CSVs, preservando prefixos de CEP como texto."""
    tabelas = {}

    for nome, arquivo in ARQUIVOS.items():
        caminho = pasta / arquivo
        if not caminho.exists():
            raise FileNotFoundError(
                f"Arquivo não encontrado: {caminho}. "
                "Confira se os CSVs estão em data/raw/."
            )

        tabelas[nome] = pd.read_csv(
            caminho,
            dtype={
                "customer_zip_code_prefix": "string",
                "seller_zip_code_prefix": "string",
                "geolocation_zip_code_prefix": "string",
            },
        )

    return tabelas


def testar_chave(
    df: pd.DataFrame, tabela: str, campos: list[str]
) -> None:
    """Mostra nulos e duplicações de uma chave simples ou composta."""
    nulos = int(df[campos].isna().any(axis=1).sum())
    duplicados = int(df.duplicated(subset=campos).sum())
    nome = " + ".join(campos)

    print(
        f"{tabela:<22} | {nome:<48} | "
        f"nulos: {nulos:>7} | duplicações excedentes: {duplicados:>7}"
    )


def testar_fk(
    origem: pd.DataFrame,
    campo_origem: str,
    destino: pd.DataFrame,
    campo_destino: str,
    relacao: str,
) -> None:
    """Conta nulos e valores preenchidos sem correspondência."""
    valores_destino = set(destino[campo_destino].dropna())
    preenchidos = origem[campo_origem].dropna()
    orfaos = int((~preenchidos.isin(valores_destino)).sum())
    nulos = int(origem[campo_origem].isna().sum())

    print(
        f"{relacao:<65} | nulos: {nulos:>6} | "
        f"sem correspondência: {orfaos:>6}"
    )


def analisar_cardinalidade(
    origem: pd.DataFrame, campo: str, nome: str
) -> None:
    """Resume quantas linhas relacionadas existem por identificador."""
    contagem = origem.groupby(campo, dropna=True).size()

    if contagem.empty:
        print(f"{nome}: sem valores para análise.")
        return

    print(
        f"{nome}: identificadores distintos={len(contagem):,}; "
        f"mínimo={contagem.min():,}; máximo={contagem.max():,}; "
        f"identificadores com múltiplas linhas={(contagem > 1).sum():,}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Valida chaves e relacionamentos do dataset Olist."
    )
    parser.add_argument(
        "--data-dir",
        default="data/raw",
        help="Pasta que contém os nove arquivos CSV (padrão: data/raw).",
    )
    args = parser.parse_args()

    tabelas = carregar_tabelas(Path(args.data_dir))

    clientes = tabelas["clientes"]
    pedidos = tabelas["pedidos"]
    itens = tabelas["itens"]
    produtos = tabelas["produtos"]
    vendedores = tabelas["vendedores"]
    pagamentos = tabelas["pagamentos"]
    avaliacoes = tabelas["avaliacoes"]
    geo = tabelas["geolocalizacao"]
    categorias = tabelas["categorias"]

    print("\n=== 1. TAMANHO DAS TABELAS ===")
    for nome, df in tabelas.items():
        print(f"{nome:<18}: {len(df):>10,} registros | {len(df.columns):>2} colunas")

    print("\n=== 2. TESTES DE CHAVES PRIMÁRIAS CANDIDATAS ===")
    print("Tabela                 | Campo(s)                                         | Nulos   | Duplicações")
    testes = [
        (clientes, "Clientes", ["customer_id"]),
        (clientes, "Clientes", ["customer_unique_id"]),
        (pedidos, "Pedidos", ["order_id"]),
        (itens, "Itens dos pedidos", ["order_id", "order_item_id"]),
        (produtos, "Produtos", ["product_id"]),
        (vendedores, "Vendedores", ["seller_id"]),
        (pagamentos, "Pagamentos", ["order_id", "payment_sequential"]),
        (avaliacoes, "Avaliações", ["review_id"]),
        (avaliacoes, "Avaliações", ["review_id", "order_id"]),
        (geo, "Geolocalização", ["geolocation_zip_code_prefix"]),
        (categorias, "Categorias", ["product_category_name"]),
    ]
    for df, nome, campos in testes:
        testar_chave(df, nome, campos)

    print("\n=== 3. TESTES DE CHAVES ESTRANGEIRAS ===")
    relacoes = [
        (pedidos, "customer_id", clientes, "customer_id",
         "Pedidos.customer_id -> Clientes.customer_id"),
        (itens, "order_id", pedidos, "order_id",
         "Itens.order_id -> Pedidos.order_id"),
        (itens, "product_id", produtos, "product_id",
         "Itens.product_id -> Produtos.product_id"),
        (itens, "seller_id", vendedores, "seller_id",
         "Itens.seller_id -> Vendedores.seller_id"),
        (pagamentos, "order_id", pedidos, "order_id",
         "Pagamentos.order_id -> Pedidos.order_id"),
        (avaliacoes, "order_id", pedidos, "order_id",
         "Avaliações.order_id -> Pedidos.order_id"),
        (produtos, "product_category_name", categorias,
         "product_category_name",
         "Produtos.product_category_name -> Categorias.product_category_name"),
    ]
    for origem, campo_o, destino, campo_d, nome in relacoes:
        testar_fk(origem, campo_o, destino, campo_d, nome)

    print("\n=== 4. ANÁLISE DA GEOLOCALIZAÇÃO ===")
    prefixo = "geolocation_zip_code_prefix"
    prefixos_distintos = geo[prefixo].nunique(dropna=True)
    duplicatas_exatas = int(geo.duplicated().sum())
    duplicacoes_prefixo = int(geo.duplicated(subset=[prefixo]).sum())
    pontos_distintos = geo.drop_duplicates(
        subset=[prefixo, "geolocation_lat", "geolocation_lng",
                "geolocation_city", "geolocation_state"]
    )

    print(f"Prefixos distintos na Geolocalização: {prefixos_distintos:,}")
    print(f"Duplicações excedentes do prefixo: {duplicacoes_prefixo:,}")
    print(f"Linhas exatamente duplicadas: {duplicatas_exatas:,}")
    print(f"Linhas após remover duplicatas exatas: {len(geo.drop_duplicates()):,}")
    print(f"Combinações distintas de prefixo/localização: {len(pontos_distintos):,}")

    prefixos_clientes = set(clientes["customer_zip_code_prefix"].dropna())
    prefixos_vendedores = set(vendedores["seller_zip_code_prefix"].dropna())
    prefixos_geo = set(geo[prefixo].dropna())

    ausentes_clientes = prefixos_clientes - prefixos_geo
    ausentes_vendedores = prefixos_vendedores - prefixos_geo
    uniao_prefixos = prefixos_clientes | prefixos_vendedores | prefixos_geo

    print(f"Prefixos distintos de clientes sem correspondência: {len(ausentes_clientes):,}")
    print(f"Prefixos distintos de vendedores sem correspondência: {len(ausentes_vendedores):,}")
    print(f"União de prefixos de clientes, vendedores e geolocalização: {len(uniao_prefixos):,}")

    print("\n=== 5. CARDINALIDADES OBSERVADAS ===")
    analisar_cardinalidade(itens, "order_id", "Itens por pedido")
    analisar_cardinalidade(pagamentos, "order_id", "Pagamentos por pedido")
    analisar_cardinalidade(avaliacoes, "order_id", "Avaliações por pedido")
    analisar_cardinalidade(clientes, "customer_unique_id", "Cadastros por pessoa (customer_unique_id)")

    print("\nAnálise concluída. Os resultados são diagnósticos dos arquivos analisados;")
    print("a definição final das PKs, FKs e cardinalidades deve ser validada pela equipe.")


if __name__ == "__main__":
    main()
