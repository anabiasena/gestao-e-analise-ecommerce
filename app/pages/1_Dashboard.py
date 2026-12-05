
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

# Permite importar data_loader.py, que fica na pasta app/
APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from data_loader import carregar_dados




# =========================================================
# IDENTIDADE VISUAL OLIST
# =========================================================

st.set_page_config(
    page_title="Olist | Dashboard",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parents[1]
LOGO_PATH = BASE_DIR.parent / "assets" / "olist_logo_branco_2024 1.png"

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background-color: #F3F6FC;
        color: #101B3F;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        max-width: 100%;
    }

    /* Valores dos cards: fonte menor para evitar cortes */
    div[data-testid="stMetric"] {
        min-width: 0;
        padding: 16px 18px;
    }

    div[data-testid="stMetricValue"] {
        color: #0647E8;
        font-size: 1.55rem !important;
        font-weight: 800;
        white-space: normal !important;
        overflow-wrap: anywhere;
        line-height: 1.2;
    }

    div[data-testid="stMetricValue"] > div {
        font-size: 1.55rem !important;
        white-space: normal !important;
        overflow-wrap: anywhere;
    }

    section[data-testid="stSidebar"] {
        background-color: #101B3F;
    }

    section[data-testid="stSidebar"] * {
        color: #FFFFFF;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label {
        border-radius: 8px;
        padding: 7px 10px;
        transition: background-color 0.2s ease;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background-color: #263A70;
    }

    .topbar {
        background: linear-gradient(100deg, #0647E8, #1765F5);
        padding: 18px 25px;
        border-radius: 12px;
        margin-bottom: 28px;
        color: #FFFFFF;
        font-weight: 800;
        font-size: 20px;
        letter-spacing: 0.5px;
        box-shadow: 0 4px 12px rgba(6, 71, 232, 0.12);
    }

    h1, h2, h3 {
        color: #101B3F;
        font-weight: 700;
    }

    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border-radius: 12px;
        border: 1px solid #E5EAF3;
        box-shadow: 0 2px 8px rgba(16, 27, 63, 0.04);
        min-width: 0;
    }

    div[data-testid="stMetricLabel"] {
        color: #64748B;
        font-size: 13px;
        font-weight: 500;
    }

    .dashboard-subtitle, .muted-text {
        color: #64748B;
        font-size: 13px;
    }

    .stButton > button,
    .stDownloadButton > button {
        border-radius: 8px;
        font-weight: 600;
    }

    .stButton > button[kind="primary"] {
        background-color: #0647E8;
        color: #FFFFFF;
        border: 1px solid #0647E8;
    }

    .stButton > button[kind="primary"]:hover {
        background-color: #0038C7;
        border-color: #0038C7;
    }

    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div {
        border-radius: 8px;
    }

    hr {
        border-color: #E5EAF3;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# MENU LATERAL PADRONIZADO
# =========================================================

with st.sidebar:
    st.markdown("<br>", unsafe_allow_html=True)

    if LOGO_PATH.exists():
        st.image(str(LOGO_PATH), width=150)
    else:
        st.markdown(
            "<h2 style='color:white;'>olist</h2>",
            unsafe_allow_html=True
        )

    st.caption("SISTEMA DE GESTÃO")
    st.divider()

    st.divider()
    st.caption("Projeto acadêmico | UFPB")


# =========================================================
# CABEÇALHO PRINCIPAL
# =========================================================

st.markdown(
    '<div class="topbar">ADMIN PANEL | GESTÃO E ANÁLISE</div>',
    unsafe_allow_html=True
)


# =========================================================
# CARREGAMENTO DOS DADOS
# =========================================================

@st.cache_data(show_spinner="Carregando os dados do e-commerce...")
def obter_dados():
    return carregar_dados()


st.title("Dashboard")
st.markdown(
    '<p class="dashboard-subtitle">'
    'Visão geral dos indicadores e do desempenho do e-commerce Olist.'
    '</p>',
    unsafe_allow_html=True,
)

try:
    dados = obter_dados()
except FileNotFoundError as erro:
    st.error(
        "Não foi possível localizar os arquivos CSV necessários para o "
        "Dashboard. Verifique se os arquivos originais estão na pasta "
        "`data/raw/` do projeto."
    )
    st.code(str(erro))
    st.stop()
except Exception as erro:
    st.error("Ocorreu um erro ao carregar os dados.")
    st.exception(erro)
    st.stop()


pedidos = dados["pedidos"].copy()
itens = dados["itens_pedido"].copy()
clientes = dados["clientes"].copy()
produtos = dados["produtos"].copy()
vendedores = dados["vendedores"].copy()
pagamentos = dados["pagamentos"].copy()
avaliacoes = dados["avaliacoes"].copy()
traducao = dados["traducao_categorias"].copy()


# =========================================================
# PREPARAÇÃO DOS DADOS
# =========================================================

pedidos["order_purchase_timestamp"] = pd.to_datetime(
    pedidos["order_purchase_timestamp"], errors="coerce"
)
itens["price"] = pd.to_numeric(itens["price"], errors="coerce").fillna(0)
itens["freight_value"] = pd.to_numeric(
    itens["freight_value"], errors="coerce"
).fillna(0)

# Valor dos produtos (sem frete), seguindo a coluna price do dataset.
receita_por_pedido = (
    itens.groupby("order_id", as_index=False)
    .agg(
        receita=("price", "sum"),
        frete=("freight_value", "sum"),
        quantidade_itens=("order_item_id", "count"),
    )
)

pedidos_analise = pedidos.merge(
    receita_por_pedido, on="order_id", how="left"
)
pedidos_analise[["receita", "frete", "quantidade_itens"]] = (
    pedidos_analise[["receita", "frete", "quantidade_itens"]].fillna(0)
)

# Estado do cliente vem do cadastro de clientes, não da geolocalização.
pedidos_analise = pedidos_analise.merge(
    clientes[["customer_id", "customer_state", "customer_unique_id"]],
    on="customer_id",
    how="left",
)

# Nome em inglês para exibição, mantendo a categoria original como chave.
produtos_categoria = produtos.merge(
    traducao,
    on="product_category_name",
    how="left",
)
produtos_categoria["categoria_exibicao"] = (
    produtos_categoria["product_category_name_english"]
    .fillna(produtos_categoria["product_category_name"])
    .fillna("Sem categoria")
)

itens_analise = itens.merge(
    produtos_categoria[["product_id", "categoria_exibicao"]],
    on="product_id",
    how="left",
)
itens_analise["categoria_exibicao"] = (
    itens_analise["categoria_exibicao"].fillna("Sem categoria")
)

avaliacoes["review_score"] = pd.to_numeric(
    avaliacoes["review_score"], errors="coerce"
)


# =========================================================
# FILTROS
# =========================================================

st.subheader("Filtros")
st.caption("Use os filtros abaixo para atualizar os indicadores e gráficos.")

data_min = pedidos_analise["order_purchase_timestamp"].min()
data_max = pedidos_analise["order_purchase_timestamp"].max()

filtro1, filtro2, filtro3 = st.columns([1.5, 1, 1])
with filtro1:
    if pd.notna(data_min) and pd.notna(data_max):
        periodo = st.date_input(
            "Período de compra",
            value=(data_min.date(), data_max.date()),
            min_value=data_min.date(),
            max_value=data_max.date(),
            key="dashboard_periodo",
        )
    else:
        periodo = ()

status_disponiveis = sorted(
    pedidos_analise["order_status"].dropna().unique().tolist()
)
with filtro2:
    status_selecionados = st.multiselect(
        "Status dos pedidos",
        options=status_disponiveis,
        default=status_disponiveis,
        key="dashboard_status",
    )

estados_disponiveis = sorted(
    pedidos_analise["customer_state"].dropna().unique().tolist()
)
with filtro3:
    estados_selecionados = st.multiselect(
        "Estado do cliente",
        options=estados_disponiveis,
        default=estados_disponiveis,
        key="dashboard_estado",
    )

categorias_disponiveis = sorted(
    itens_analise["categoria_exibicao"].dropna().unique().tolist()
)
categorias_selecionadas = st.multiselect(
    "Categorias de produtos",
    options=categorias_disponiveis,
    default=categorias_disponiveis,
    key="dashboard_categoria",
)

filtrado = pedidos_analise.copy()

if len(periodo) == 2:
    inicio = pd.Timestamp(periodo[0])
    fim = (
        pd.Timestamp(periodo[1])
        + pd.Timedelta(days=1)
        - pd.Timedelta(microseconds=1)
    )
    filtrado = filtrado[
        filtrado["order_purchase_timestamp"].between(inicio, fim)
    ]

if status_selecionados:
    filtrado = filtrado[
        filtrado["order_status"].isin(status_selecionados)
    ]
else:
    filtrado = filtrado.iloc[0:0]

if estados_selecionados:
    filtrado = filtrado[
        filtrado["customer_state"].isin(estados_selecionados)
    ]
else:
    filtrado = filtrado.iloc[0:0]

# A categoria selecionada também restringe os pedidos considerados nos KPIs.
if categorias_selecionadas:
    ids_por_categoria = itens_analise.loc[
        itens_analise["categoria_exibicao"].isin(categorias_selecionadas),
        "order_id"
    ].unique()
    filtrado = filtrado[filtrado["order_id"].isin(ids_por_categoria)]
else:
    filtrado = filtrado.iloc[0:0]

ids_pedidos_filtrados = filtrado["order_id"]
itens_filtrados = itens_analise[
    itens_analise["order_id"].isin(ids_pedidos_filtrados)
]


# =========================================================
# INDICADORES PRINCIPAIS
# =========================================================

total_pedidos = filtrado["order_id"].nunique()
faturamento = filtrado["receita"].sum()
ticket_medio = faturamento / total_pedidos if total_pedidos else 0
total_clientes = filtrado["customer_unique_id"].nunique()
total_itens = int(filtrado["quantidade_itens"].sum())

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Faturamento de produtos",
    f"R$ {faturamento:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
)
col2.metric(
    "Pedidos",
    f"{total_pedidos:,}".replace(",", ".")
)
col3.metric(
    "Ticket médio",
    f"R$ {ticket_medio:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
)
col4.metric(
    "Clientes",
    f"{total_clientes:,}".replace(",", ".")
)

col5, col6 = st.columns(2)

col5.metric(
    "Itens vendidos",
    f"{total_itens:,}".replace(",", ".")
)
col6.metric(
    "Vendedores ativos",
    f"{itens_filtrados['seller_id'].nunique():,}".replace(",", ".")
)


# =========================================================
# EVOLUÇÃO DAS VENDAS
# =========================================================

st.divider()
st.subheader("Evolução das vendas")

if not filtrado.empty:
    evolucao = (
        filtrado.dropna(subset=["order_purchase_timestamp"])
        .assign(
            mes=lambda df: (
                df["order_purchase_timestamp"]
                .dt.to_period("M")
                .dt.to_timestamp()
            )
        )
        .groupby("mes", as_index=False)
        .agg(
            faturamento=("receita", "sum"),
            pedidos=("order_id", "nunique")
        )
        .sort_values("mes")
    )

    graf1, graf2 = st.columns(2)

    with graf1:
        st.caption("Faturamento mensal (produtos, sem frete)")
        st.line_chart(evolucao.set_index("mes")["faturamento"])

    with graf2:
        st.caption("Quantidade de pedidos por mês")
        st.bar_chart(evolucao.set_index("mes")["pedidos"])
else:
    st.info("Não há pedidos para os filtros selecionados.")


# =========================================================
# ANÁLISES COMPLEMENTARES
# =========================================================

st.divider()
esq, dir = st.columns(2)

with esq:
    st.subheader("Pedidos por status")

    if not filtrado.empty:
        por_status = (
            filtrado.groupby("order_status")["order_id"]
            .nunique()
            .sort_values(ascending=False)
        )
        st.bar_chart(por_status)
    else:
        st.info("Sem dados para exibir.")

with dir:
    st.subheader("Faturamento por estado")

    if not filtrado.empty:
        por_estado = (
            filtrado.groupby("customer_state")["receita"]
            .sum()
            .sort_values(ascending=False)
        )
        st.bar_chart(por_estado)
    else:
        st.info("Sem dados para exibir.")


# =========================================================
# CATEGORIAS MAIS VENDIDAS
# =========================================================

st.divider()
st.subheader("Categorias com maior faturamento")

if not itens_filtrados.empty:
    top_categorias = (
        itens_filtrados.groupby("categoria_exibicao", as_index=False)
        .agg(
            faturamento=("price", "sum"),
            itens=("order_item_id", "count")
        )
        .sort_values("faturamento", ascending=False)
        .head(10)
        .set_index("categoria_exibicao")
    )

    st.bar_chart(top_categorias["faturamento"])

    st.dataframe(
        top_categorias.rename(
            columns={
                "faturamento": "Faturamento (R$)",
                "itens": "Quantidade de itens",
            }
        ),
        use_container_width=True,
    )
else:
    st.info("Não há itens associados aos pedidos selecionados.")


# =========================================================
# NOTAS METODOLÓGICAS
# =========================================================

with st.expander("Sobre os indicadores"):
    st.markdown(
        """
        - **Faturamento de produtos:** soma da coluna `price` dos itens dos pedidos filtrados; não inclui frete.
        - **Pedidos:** quantidade de identificadores únicos de pedidos no período e filtros selecionados.
        - **Ticket médio:** faturamento de produtos dividido pela quantidade de pedidos filtrados.
        - **Clientes:** quantidade de pessoas distintas (`customer_unique_id`) associadas aos pedidos filtrados.
        - **Itens vendidos:** quantidade de linhas de itens associadas aos pedidos filtrados.
        - **Vendedores ativos:** quantidade de vendedores distintos com itens nos pedidos filtrados.

        Os indicadores são calculados a partir dos CSVs originais da Olist.
        Nesta fase, os dados são carregados localmente; ainda não há conexão
        com PostgreSQL.
        """
    )