from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Olist | Gestão e Análise", page_icon="📊", layout="wide")

BASE_DIR = Path(__file__).resolve().parent.parent
APP_DIR = BASE_DIR / "app"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from data_loader import carregar_dados
from database import testar_conexao

LOGO_PATH = BASE_DIR / "assets" / "olist_logo_branco_2024 1.png"
if LOGO_PATH.exists():
    st.logo(str(LOGO_PATH), size="large")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'Inter',sans-serif}
.stApp {background:#F3F6FC;color:#101B3F}
.block-container {padding-top:1.5rem;padding-bottom:3rem;max-width:100%}
section[data-testid="stSidebar"] {background:#101B3F}
section[data-testid="stSidebar"] * {color:white}
h1,h2,h3 {color:#101B3F;font-weight:700}
.topbar {background:linear-gradient(100deg,#0647E8,#1765F5);padding:19px 25px;border-radius:12px;margin-bottom:26px;color:white;font-weight:800;font-size:20px;box-shadow:0 4px 12px rgba(6,71,232,.12)}
.muted {color:#64748B;font-size:14px}
div[data-testid="stMetric"] {background:white;border:1px solid #E5EAF3;border-radius:12px;padding:16px 18px;box-shadow:0 2px 8px rgba(16,27,63,.04)}
div[data-testid="stMetricValue"] {color:#0647E8;font-weight:800}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.caption("Projeto acadêmico | UFPB")

st.markdown('<div class="topbar">OLIST | SISTEMA DE GESTÃO E ANÁLISE</div>', unsafe_allow_html=True)
st.title("Visão geral")
st.markdown('<p class="muted">Acompanhe os principais indicadores do e-commerce e acesse os módulos de gestão.</p>', unsafe_allow_html=True)

try:
    info = testar_conexao()
    dados = carregar_dados()
except Exception as erro:
    st.error("Não foi possível carregar os dados do PostgreSQL. Verifique a conexão e as credenciais.")
    st.code(str(erro))
    st.stop()

pedidos = dados["pedidos"].copy()
itens = dados["itens_pedido"].copy()
clientes = dados["clientes"].copy()
produtos = dados["produtos"].copy()
vendedores = dados["vendedores"].copy()

for coluna in ["price", "freight_value"]:
    itens[coluna] = pd.to_numeric(itens[coluna], errors="coerce").fillna(0)
pedidos["order_purchase_timestamp"] = pd.to_datetime(pedidos["order_purchase_timestamp"], errors="coerce")

receita = itens.groupby("order_id", as_index=False).agg(valor=("price", "sum"), frete=("freight_value", "sum"))
pedidos_resumo = pedidos.merge(receita, on="order_id", how="left")
pedidos_resumo[["valor", "frete"]] = pedidos_resumo[["valor", "frete"]].fillna(0)

c1,c2,c3,c4 = st.columns(4)
c1.metric("Total de pedidos", f"{pedidos['order_id'].nunique():,}".replace(",", "."))
c2.metric("Faturamento de produtos", f"R$ {itens['price'].sum():,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
c3.metric("Clientes", f"{clientes['customer_unique_id'].nunique():,}".replace(",", "."))
c4.metric("Produtos", f"{produtos['product_id'].nunique():,}".replace(",", "."))

c5,c6,c7 = st.columns(3)
c5.metric("Vendedores", f"{vendedores['seller_id'].nunique():,}".replace(",", "."))
c6.metric("Itens vendidos", f"{int(itens['order_item_id'].count()):,}".replace(",", "."))
c7.metric("Ticket médio", f"R$ {(itens['price'].sum()/pedidos['order_id'].nunique() if pedidos['order_id'].nunique() else 0):,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

st.divider()
st.subheader("Evolução dos pedidos")
evolucao = (pedidos_resumo.dropna(subset=["order_purchase_timestamp"])
    .assign(mes=lambda df: df["order_purchase_timestamp"].dt.to_period("M").dt.to_timestamp())
    .groupby("mes", as_index=False).agg(pedidos=("order_id","nunique"), faturamento=("valor","sum"))
    .sort_values("mes"))
if not evolucao.empty:
    fig = px.line(evolucao, x="mes", y="pedidos", markers=True,
                  labels={"mes":"Mês","pedidos":"Pedidos"},
                  title="Quantidade de pedidos por mês",
                  color_discrete_sequence=["#0647E8"])
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="white",
                      font=dict(family="Inter",color="#101B3F"),
                      margin=dict(l=15,r=15,t=55,b=15),showlegend=False)
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#EEF2F8",rangemode="tozero")
    st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
else:
    st.info("Não há datas de pedidos disponíveis para montar o gráfico.")

st.divider()
st.subheader("Módulos do sistema")
m1,m2,m3 = st.columns(3)
m1.markdown("**🛒 Pedidos**\n\nConsulte pedidos, status, pagamentos e entregas.")
m2.markdown("**📦 Produtos**\n\nConsulte e gerencie o catálogo de produtos.")
m3.markdown("**👥 Clientes**\n\nExplore a base e o perfil dos clientes.")
m4,m5,m6 = st.columns(3)
m4.markdown("**🏪 Vendedores**\n\nAcompanhe vendedores e resultados associados.")
m5.markdown("**🏷️ Categorias**\n\nAnalise categorias e participação nas vendas.")
m6.markdown("**📊 Dashboard**\n\nAcesse análises e filtros detalhados.")

st.caption(f"Conexão ativa · Banco: {info['banco']} · Schema: {info['schema']} · Projeto acadêmico UFPB")
