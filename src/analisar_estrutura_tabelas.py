"""
Analisa a estrutura das tabelas do dataset Olist.

Uso:
    python3 src/analisar_estrutura_tabelas.py

Por padrão, procura os CSVs em data/raw/. Também é possível informar outra pasta:
    python3 src/analisar_estrutura_tabelas.py caminho/para/csvs

Dependência:
    pip install pandas
"""

from pathlib import Path
import sys
import pandas as pd


PASTA_PROJETO = Path(__file__).resolve().parents[1]
PASTA_DADOS_PADRAO = PASTA_PROJETO / "data" / "raw"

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

TIPOS_TEXTO = {
    "olist_customers_dataset.csv": {
        "customer_id": "string",
        "customer_unique_id": "string",
        "customer_zip_code_prefix": "string",
    },
    "olist_orders_dataset.csv": {
        "order_id": "string",
        "customer_id": "string",
    },
    "olist_order_items_dataset.csv": {
        "order_id": "string",
        "product_id": "string",
        "seller_id": "string",
    },
    "olist_products_dataset.csv": {
        "product_id": "string",
        "product_category_name": "string",
    },
    "olist_sellers_dataset.csv": {
        "seller_id": "string",
        "seller_zip_code_prefix": "string",
    },
    "olist_order_payments_dataset.csv": {"order_id": "string"},
    "olist_order_reviews_dataset.csv": {
        "review_id": "string",
        "order_id": "string",
    },
    "olist_geolocation_dataset.csv": {
        "geolocation_zip_code_prefix": "string",
        "geolocation_city": "string",
        "geolocation_state": "string",
    },
    "product_category_name_translation.csv": {
        "product_category_name": "string",
    },
}


def carregar_tabelas(pasta: Path) -> dict[str, pd.DataFrame]:
    """Carrega os nove CSVs, preservando IDs e CEPs como texto."""
    tabelas = {}
    for nome, arquivo in ARQUIVOS.items():
        caminho = pasta / arquivo
        if not caminho.exists():
            raise FileNotFoundError(
                f"Arquivo não encontrado: {caminho}\n"
                "Confira se os nove CSVs estão na pasta informada."
            )
        tabelas[nome] = pd.read_csv(
            caminho,
            dtype=TIPOS_TEXTO.get(arquivo),
            encoding="utf-8",
            low_memory=False,
        )
    return tabelas


def resumo_chave(df: pd.DataFrame, campos: list[str]) -> tuple[int, int]:
    """Retorna quantidade de linhas com nulo e duplicações excedentes."""
    nulos = int(df[campos].isna().any(axis=1).sum())
    duplicados = int(df.duplicated(subset=campos).sum())
    return nulos, duplicados


def testar_pk(
    nome: str, df: pd.DataFrame, campos: list[str], descricao: str | None = None
) -> None:
    nulos, duplicados = resumo_chave(df, campos)
    status = "APROVADA NO TESTE" if nulos == 0 and duplicados == 0 else "REVISAR"
    print(
        f"{nome}: {', '.join(campos)} | "
        f"nulos={nulos:,} | duplicações excedentes={duplicados:,} | {status}"
    )


def testar_fk(
    nome: str,
    origem: pd.DataFrame,
    campo_origem: str,
    destino: pd.DataFrame,
    campo_destino: str,
) -> None:
    valores_destino = set(destino[campo_destino].dropna())
    valores_origem = origem[campo_origem]
    sem_correspondencia = valores_origem.notna() & ~valores_origem.isin(valores_destino)
    print(
        f"{nome}: linhas={len(origem):,} | "
        f"nulos={int(valores_origem.isna().sum()):,} | "
        f"sem correspondência={int(sem_correspondencia.sum()):,}"
    )


def analisar(t: dict[str, pd.DataFrame]) -> None:
    clientes = t["clientes"]
    pedidos = t["pedidos"]
    itens = t["itens"]
    produtos = t["produtos"]
    vendedores = t["vendedores"]
    pagamentos = t["pagamentos"]
    avaliacoes = t["avaliacoes"]
    geo = t["geolocalizacao"]
    categorias = t["categorias"]

    print("\n" + "=" * 72)
    print("1. DIMENSÕES DOS ARQUIVOS")
    print("=" * 72)
    for nome, df in t.items():
        print(f"{nome.title():20} {len(df):>12,} registros | {len(df.columns):>2} colunas")

    print("\n" + "=" * 72)
    print("2. TESTES DE CHAVES PRIMÁRIAS CANDIDATAS")
    print("=" * 72)
    testar_pk("Clientes", clientes, ["customer_id"])
    testar_pk("Clientes (identificador de pessoa)", clientes, ["customer_unique_id"])
    testar_pk("Pedidos", pedidos, ["order_id"])
    testar_pk("Itens dos pedidos", itens, ["order_id", "order_item_id"])
    testar_pk("Produtos", produtos, ["product_id"])
    testar_pk("Vendedores", vendedores, ["seller_id"])
    testar_pk("Pagamentos", pagamentos, ["order_id", "payment_sequential"])
    testar_pk("Avaliações (review_id isolado)", avaliacoes, ["review_id"])
    testar_pk("Avaliações (chave composta)", avaliacoes, ["review_id", "order_id"])
    testar_pk("Geolocalização (CEP isolado)", geo, ["geolocation_zip_code_prefix"])
    testar_pk("Categorias", categorias, ["product_category_name"])

    print("\n" + "=" * 72)
    print("3. TESTES DE CHAVES ESTRANGEIRAS / CORRESPONDÊNCIA")
    print("=" * 72)
    testar_fk("Pedidos.customer_id -> Clientes.customer_id",
              pedidos, "customer_id", clientes, "customer_id")
    testar_fk("Itens.order_id -> Pedidos.order_id",
              itens, "order_id", pedidos, "order_id")
    testar_fk("Itens.product_id -> Produtos.product_id",
              itens, "product_id", produtos, "product_id")
    testar_fk("Itens.seller_id -> Vendedores.seller_id",
              itens, "seller_id", vendedores, "seller_id")
    testar_fk("Pagamentos.order_id -> Pedidos.order_id",
              pagamentos, "order_id", pedidos, "order_id")
    testar_fk("Avaliações.order_id -> Pedidos.order_id",
              avaliacoes, "order_id", pedidos, "order_id")
    testar_fk("Produtos.product_category_name -> Categorias.product_category_name",
              produtos, "product_category_name", categorias, "product_category_name")

    print("\n" + "=" * 72)
    print("4. INVESTIGAÇÃO DE CLIENTES")
    print("=" * 72)
    ids_pessoa = clientes["customer_unique_id"].dropna()
    repetidos = ids_pessoa[ids_pessoa.duplicated(keep=False)]
    print(f"Cadastros (customer_id): {clientes['customer_id'].nunique():,}")
    print(f"Pessoas distintas (customer_unique_id): {ids_pessoa.nunique():,}")
    print(f"Ocorrências excedentes de customer_unique_id: {int(ids_pessoa.duplicated().sum()):,}")
    print(f"Identificadores de pessoa que se repetem: {repetidos.nunique():,}")
    ids_clientes_sem_pedido = set(clientes["customer_id"].dropna()) - set(pedidos["customer_id"].dropna())
    print(f"Cadastros sem pedido correspondente: {len(ids_clientes_sem_pedido):,}")

    print("\n" + "=" * 72)
    print("5. INVESTIGAÇÃO DE GEOLOCALIZAÇÃO")
    print("=" * 72)
    campo_cep_geo = "geolocation_zip_code_prefix"
    prefixos_geo = set(geo[campo_cep_geo].dropna())
    prefixos_clientes = set(clientes["customer_zip_code_prefix"].dropna())
    prefixos_vendedores = set(vendedores["seller_zip_code_prefix"].dropna())
    prefixos_uniao = prefixos_geo | prefixos_clientes | prefixos_vendedores

    coords_por_cep = geo.groupby(campo_cep_geo)[
        ["geolocation_lat", "geolocation_lng"]
    ].apply(lambda grupo: len(grupo.drop_duplicates()))
    cidades_ufs_por_cep = geo.groupby(campo_cep_geo)[
        ["geolocation_city", "geolocation_state"]
    ].apply(lambda grupo: len(grupo.drop_duplicates()))
    estados_por_cep = geo.groupby(campo_cep_geo)["geolocation_state"].nunique()

    print(f"Registros originais: {len(geo):,}")
    print(f"Duplicatas exatas excedentes: {int(geo.duplicated().sum()):,}")
    print(f"Registros após remover duplicatas exatas: {len(geo.drop_duplicates()):,}")
    print(f"Prefixos distintos na Geolocalização: {len(prefixos_geo):,}")
    print(f"Prefixos com mais de um par de coordenadas: {int((coords_por_cep > 1).sum()):,}")
    print(f"Prefixos com mais de uma combinação cidade/UF: {int((cidades_ufs_por_cep > 1).sum()):,}")
    print(f"Prefixos associados a mais de um estado: {int((estados_por_cep > 1).sum()):,}")
    print(f"Prefixos distintos na união das três fontes: {len(prefixos_uniao):,}")
    print(
        "Prefixos de clientes sem correspondência geográfica: "
        f"{len(prefixos_clientes - prefixos_geo):,}"
    )
    print(
        "Prefixos de vendedores sem correspondência geográfica: "
        f"{len(prefixos_vendedores - prefixos_geo):,}"
    )

    print("\n" + "=" * 72)
    print("6. CATEGORIAS E CARDINALIDADES OBSERVADAS")
    print("=" * 72)
    sem_categoria = int(produtos["product_category_name"].isna().sum())
    categorias_sem_traducao = (
        produtos["product_category_name"].notna()
        & ~produtos["product_category_name"].isin(
            set(categorias["product_category_name"].dropna())
        )
    )
    print(f"Produtos sem categoria: {sem_categoria:,}")
    print(f"Produtos com categoria sem tradução correspondente: {int(categorias_sem_traducao.sum()):,}")

    for nome, df, campo in [
        ("Itens por pedido", itens, "order_id"),
        ("Pagamentos por pedido", pagamentos, "order_id"),
        ("Avaliações por pedido", avaliacoes, "order_id"),
    ]:
        contagem = df.groupby(campo).size()
        print(f"Máximo de {nome.lower()}: {int(contagem.max()):,}")


def main() -> None:
    pasta = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else PASTA_DADOS_PADRAO
    print(f"Diretório dos CSVs: {pasta.resolve()}")
    tabelas = carregar_tabelas(pasta)
    analisar(tabelas)


if __name__ == "__main__":
    main()
