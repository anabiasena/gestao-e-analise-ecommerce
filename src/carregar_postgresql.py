
import csv
import os
from pathlib import Path
from getpass import getpass

import psycopg2
from psycopg2 import sql


# Caminho da raiz do projeto
RAIZ = Path(__file__).resolve().parents[1]
PASTA_CSV = RAIZ / "data" / "processed"

# Ordem de carga e colunas correspondentes ao DDL
TABELAS = {
    "categorias": [
        "product_category_name",
        "product_category_name_english",
    ],
    "prefixos_cep": [
        "cep_prefixo",
    ],
    "pontos_geograficos": [
        "cep_prefixo",
        "latitude",
        "longitude",
        "cidade",
        "estado",
    ],
    "pessoas": [
        "customer_unique_id",
    ],
    "vendedores": [
        "seller_id",
        "seller_zip_code_prefix",
        "seller_city",
        "seller_state",
    ],
    "produtos": [
        "product_id",
        "product_category_name",
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ],
    "clientes": [
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state",
    ],
    "pedidos": [
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "itens": [
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
        "shipping_limit_date",
        "price",
        "freight_value",
    ],
    "pagamentos": [
        "order_id",
        "payment_sequential",
        "payment_type",
        "payment_installments",
        "payment_value",
    ],
    "avaliacoes": [
        "review_id",
        "review_score",
        "review_comment_title",
        "review_comment_message",
        "review_creation_date",
        "review_answer_timestamp",
    ],
    "avaliacao_pedido": [
        "review_id",
        "order_id",
    ],
}


def validar_arquivos():
    """Confere a existência, os cabeçalhos e a quantidade de registros."""

    arquivos = {}

    for tabela, colunas in TABELAS.items():
        caminho = PASTA_CSV / f"{tabela}.csv"

        if not caminho.exists():
            raise FileNotFoundError(
                f"Arquivo não encontrado: {caminho}"
            )

        with open(caminho, "r", encoding="utf-8", newline="") as arquivo:
            leitor = csv.reader(arquivo)
            cabecalho = next(leitor, None)

            if cabecalho != colunas:
                raise ValueError(
                    f"Cabeçalho incorreto em {tabela}.csv\n"
                    f"Esperado: {colunas}\n"
                    f"Encontrado: {cabecalho}"
                )

            quantidade = sum(1 for _ in leitor)

        arquivos[tabela] = {
            "caminho": caminho,
            "quantidade": quantidade,
        }

    return arquivos


def carregar_dados():
    arquivos = validar_arquivos()

    print("\nArquivos validados com sucesso!")
    print("Iniciando conexão com PostgreSQL...\n")

    conexao = psycopg2.connect(
        host=os.getenv("PGHOST", "localhost"),
        port=os.getenv("PGPORT", "5432"),
        dbname=os.getenv("PGDATABASE", "gestao_ecommerce"),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD") or getpass(
            "Digite a senha do PostgreSQL: "
        ),
    )

    try:
        with conexao:
            with conexao.cursor() as cursor:

                # Impede uma segunda carga acidental
                for tabela in TABELAS:
                    cursor.execute(
                        sql.SQL("SELECT COUNT(*) FROM {}.{}").format(
                            sql.Identifier("olist"),
                            sql.Identifier(tabela),
                        )
                    )

                    quantidade_atual = cursor.fetchone()[0]

                    if quantidade_atual > 0:
                        raise RuntimeError(
                            f"A tabela {tabela} já possui "
                            f"{quantidade_atual} registros. "
                            "Carga cancelada para evitar duplicações."
                        )

                # Importação dos CSVs
                for tabela, colunas in TABELAS.items():
                    caminho = arquivos[tabela]["caminho"]

                    comando = sql.SQL(
                        """
                        COPY {}.{} ({})
                        FROM STDIN
                        WITH (
                            FORMAT CSV,
                            HEADER TRUE,
                            NULL '\\N',
                            ENCODING 'UTF8'
                        )
                        """
                    ).format(
                        sql.Identifier("olist"),
                        sql.Identifier(tabela),
                        sql.SQL(", ").join(
                            sql.Identifier(coluna)
                            for coluna in colunas
                        ),
                    )

                    with open(
                        caminho, "r", encoding="utf-8", newline=""
                    ) as arquivo:
                        cursor.copy_expert(comando.as_string(conexao), arquivo)

                    cursor.execute(
                        sql.SQL("SELECT COUNT(*) FROM {}.{}").format(
                            sql.Identifier("olist"),
                            sql.Identifier(tabela),
                        )
                    )

                    carregados = cursor.fetchone()[0]
                    esperados = arquivos[tabela]["quantidade"]

                    if carregados != esperados:
                        raise RuntimeError(
                            f"Quantidade divergente em {tabela}: "
                            f"{carregados} carregados; "
                            f"{esperados} esperados."
                        )

                    print(
                        f"{tabela}: {carregados:,} registros carregados."
                    )

        print("\nCarga concluída com sucesso!")

    finally:
        conexao.close()


if __name__ == "__main__":
    try:
        carregar_dados()
    except Exception as erro:
        print(f"\nERRO: {erro}")
        print("A transação foi cancelada. Confira a mensagem acima.")
