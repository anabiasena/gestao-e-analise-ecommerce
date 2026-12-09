from pathlib import Path
import sys
import uuid

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Olist | Gestão e Análise", page_icon="📊", layout="wide")

aplicar_estilo_metricas()

BASE_DIR = Path(__file__).resolve().parent.parent
APP_DIR = BASE_DIR / "app"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from data_loader import carregar_dados
from visual import aplicar_estilo_metricas
from database import testar_conexao, executar, consultar_df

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
st.markdown('<p class="muted">Acompanhe os indicadores do e-commerce e gerencie rapidamente o catálogo de produtos.</p>', unsafe_allow_html=True)

def formatar_moeda(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def carregar_tela():
    info_local = testar_conexao()
    dados_local = carregar_dados()
    return info_local, dados_local

try:
    info, dados = carregar_tela()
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
c2.metric("Faturamento de produtos", formatar_moeda(itens["price"].sum()))
c3.metric("Clientes", f"{clientes['customer_unique_id'].nunique():,}".replace(",", "."))
c4.metric("Produtos", f"{produtos['product_id'].nunique():,}".replace(",", "."))

c5,c6,c7 = st.columns(3)
c5.metric("Vendedores", f"{vendedores['seller_id'].nunique():,}".replace(",", "."))
c6.metric("Itens vendidos", f"{int(itens['order_item_id'].count()):,}".replace(",", "."))
c7.metric("Ticket médio", formatar_moeda(itens["price"].sum()/pedidos["order_id"].nunique() if pedidos["order_id"].nunique() else 0))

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

# =========================================================
# GERENCIAMENTO RÁPIDO DE PRODUTOS
# =========================================================
st.divider()
titulo, acao = st.columns([5, 1])
with titulo:
    st.subheader("Produtos")
    st.caption("Visualize e gerencie os produtos diretamente pela página inicial.")
with acao:
    if st.button("＋ Novo produto", type="primary", use_container_width=True):
        st.session_state["home_acao_produto"] = "novo"

busca, categoria_col, limite_col = st.columns([2, 2, 1])
with busca:
    termo = st.text_input("Buscar por ID do produto", placeholder="Digite parte do ID")
with categoria_col:
    cats = sorted(produtos["product_category_name"].fillna("Sem categoria").astype(str).unique().tolist())
    categoria_escolhida = st.selectbox("Categoria", ["Todas"] + cats, key="home_categoria")
with limite_col:
    por_pagina = st.selectbox("Por página", [10, 20, 30, 50], index=1, key="home_limite")

lista = produtos[produtos["product_ativo"] == True].copy()
if termo.strip():
    lista = lista[lista["product_id"].astype(str).str.contains(termo.strip(), case=False, regex=False)]
if categoria_escolhida != "Todas":
    lista = lista[lista["product_category_name"].fillna("Sem categoria").astype(str) == categoria_escolhida]

total = len(lista)
paginas = max(1, (total + por_pagina - 1) // por_pagina)
if "home_pagina_produtos" not in st.session_state:
    st.session_state.home_pagina_produtos = 1
st.session_state.home_pagina_produtos = min(st.session_state.home_pagina_produtos, paginas)
inicio = (st.session_state.home_pagina_produtos - 1) * por_pagina
visiveis = lista.iloc[inicio:inicio + por_pagina].copy()

st.caption(f"{total:,} produtos encontrados · Página {st.session_state.home_pagina_produtos} de {paginas}".replace(",", "."))
cab = st.columns([3.3, 2, 1, 1, 1.5])
for col, nome in zip(cab, ["ID do produto", "Categoria", "Peso (g)", "Fotos", "Ações"]):
    col.markdown(f"**{nome}**")
st.divider()

for _, produto in visiveis.iterrows():
    pid = str(produto["product_id"])
    categoria = str(produto.get("product_category_name") or "Sem categoria").replace("_", " ").capitalize()
    peso = produto.get("product_weight_g")
    fotos = produto.get("product_photos_qty")
    row = st.columns([3.3, 2, 1, 1, 1.5])
    row[0].write(pid)
    row[1].write(categoria)
    row[2].write("—" if pd.isna(peso) else f"{peso:.0f}")
    row[3].write("—" if pd.isna(fotos) else f"{fotos:.0f}")
    b1,b2,b3 = row[4].columns(3)
    if b1.button("👁️", key=f"home_ver_{pid}", help="Visualizar produto"):
        st.session_state["home_acao_produto"] = "ver"
        st.session_state["home_produto_id"] = pid
    if b2.button("✏️", key=f"home_editar_{pid}", help="Editar produto"):
        st.session_state["home_acao_produto"] = "editar"
        st.session_state["home_produto_id"] = pid
    if b3.button("🗑️", key=f"home_excluir_{pid}", help="Excluir produto"):
        st.session_state["home_acao_produto"] = "excluir"
        st.session_state["home_produto_id"] = pid

if total == 0:
    st.info("Nenhum produto encontrado com os filtros selecionados.")

nav1, nav2, nav3 = st.columns([2, 1, 2])
with nav1:
    if st.button("← Anterior", disabled=st.session_state.home_pagina_produtos <= 1, key="home_prod_ant"):
        st.session_state.home_pagina_produtos -= 1
        st.rerun()
with nav2:
    st.markdown(f"<div style='text-align:center;padding-top:8px'>Página {st.session_state.home_pagina_produtos}/{paginas}</div>", unsafe_allow_html=True)
with nav3:
    if st.button("Próxima →", disabled=st.session_state.home_pagina_produtos >= paginas, key="home_prod_prox"):
        st.session_state.home_pagina_produtos += 1
        st.rerun()

# Diálogos: as operações de escrita são persistidas no PostgreSQL.
def obter_produto_atual(pid):
    achado = produtos[produtos["product_id"].astype(str) == str(pid)]
    return None if achado.empty else achado.iloc[0]

@st.dialog("Novo produto")
def dialog_novo():
    categorias = sorted(produtos["product_category_name"].dropna().astype(str).unique().tolist())
    with st.form("home_form_novo_produto"):
        categoria = st.selectbox("Categoria", categorias)
        a,b,c = st.columns(3)
        peso = a.number_input("Peso (g)", min_value=0, value=0, step=10)
        comprimento = b.number_input("Comprimento (cm)", min_value=0, value=0)
        altura = c.number_input("Altura (cm)", min_value=0, value=0)
        d,e = st.columns(2)
        largura = d.number_input("Largura (cm)", min_value=0, value=0)
        fotos = e.number_input("Quantidade de fotos", min_value=0, value=0)
        enviar = st.form_submit_button("＋ Cadastrar produto", type="primary", use_container_width=True)
    if enviar:
        novo_id = uuid.uuid4().hex
        try:
            executar("""INSERT INTO olist.produtos (product_id, product_category_name, product_name_lenght, product_description_lenght, product_photos_qty, product_weight_g, product_length_cm, product_height_cm, product_width_cm) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                (novo_id, categoria, None, None, int(fotos), int(peso), int(comprimento), int(altura), int(largura)))
            st.cache_data.clear()
            st.success(f"Produto cadastrado! ID: {novo_id}")
            st.rerun()
        except Exception as erro:
            st.error("Não foi possível cadastrar o produto.")
            st.code(str(erro))

@st.dialog("Detalhes do produto")
def dialog_ver(pid):
    p = obter_produto_atual(pid)
    if p is None:
        st.warning("Produto não encontrado.")
        return
    st.write(f"**ID:** {pid}")
    st.write(f"**Categoria:** {p.get('product_category_name') or 'Sem categoria'}")
    for campo, rotulo in [("product_weight_g","Peso (g)"),("product_length_cm","Comprimento (cm)"),("product_height_cm","Altura (cm)"),("product_width_cm","Largura (cm)"),("product_photos_qty","Quantidade de fotos")]:
        valor = p.get(campo)
        st.write(f"**{rotulo}:** {'—' if pd.isna(valor) else valor}")

@st.dialog("Editar produto")
def dialog_editar(pid):
    p = obter_produto_atual(pid)
    if p is None:
        st.warning("Produto não encontrado.")
        return
    categorias = sorted(produtos["product_category_name"].dropna().astype(str).unique().tolist())
    atual = str(p["product_category_name"])
    if atual not in categorias:
        categorias.append(atual)
    with st.form(f"home_form_editar_{pid}"):
        categoria = st.selectbox("Categoria", categorias, index=categorias.index(atual))
        a,b,c = st.columns(3)
        peso = a.number_input("Peso (g)", min_value=0, value=int(p["product_weight_g"]) if pd.notna(p["product_weight_g"]) else 0)
        comprimento = b.number_input("Comprimento (cm)", min_value=0, value=int(p["product_length_cm"]) if pd.notna(p["product_length_cm"]) else 0)
        altura = c.number_input("Altura (cm)", min_value=0, value=int(p["product_height_cm"]) if pd.notna(p["product_height_cm"]) else 0)
        largura = st.number_input("Largura (cm)", min_value=0, value=int(p["product_width_cm"]) if pd.notna(p["product_width_cm"]) else 0)
        fotos = st.number_input("Quantidade de fotos", min_value=0, value=int(p["product_photos_qty"]) if pd.notna(p["product_photos_qty"]) else 0)
        salvar = st.form_submit_button("Salvar alterações", type="primary", use_container_width=True)
    if salvar:
        try:
            executar("""UPDATE olist.produtos SET product_category_name=%s, product_weight_g=%s, product_length_cm=%s, product_height_cm=%s, product_width_cm=%s, product_photos_qty=%s WHERE product_id=%s""",
                (categoria, int(peso), int(comprimento), int(altura), int(largura), int(fotos), pid))
            st.cache_data.clear()
            st.success("Produto atualizado no PostgreSQL.")
            st.rerun()
        except Exception as erro:
            st.error("Não foi possível atualizar o produto.")
            st.code(str(erro))

@st.dialog("Confirmar exclusão")
def dialog_excluir(pid):
    st.warning(f"Você está prestes a remover o produto {pid} do catálogo ativo.")
    st.caption("Se houver itens de pedidos vinculados, o produto será inativado para preservar o histórico. Caso contrário, será excluído definitivamente.")
    confirmar = st.checkbox("Confirmo que desejo excluir este produto.", key=f"home_confirmar_{pid}")
    if st.button("Confirmar exclusão", type="primary", disabled=not confirmar, use_container_width=True):
        try:
            vinculos = consultar_df(
                "SELECT EXISTS (SELECT 1 FROM olist.itens WHERE product_id = %s) AS possui_pedidos",
                (pid,)
            )
            if bool(vinculos.iloc[0]["possui_pedidos"]):
                executar(
                    "UPDATE olist.produtos SET product_ativo = FALSE WHERE product_id = %s",
                    (pid,)
                )
                st.success("Produto inativado. O histórico dos pedidos foi preservado.")
            else:
                executar("DELETE FROM olist.produtos WHERE product_id=%s", (pid,))
                st.success("Produto excluído definitivamente.")
            st.cache_data.clear()
            st.rerun()
        except Exception as erro:
            st.error("Não foi possível excluir o produto. Verifique se existem itens de pedidos vinculados.")
            st.code(str(erro))

acao_atual = st.session_state.get("home_acao_produto")
pid_atual = st.session_state.get("home_produto_id")
if acao_atual == "novo":
    dialog_novo()
elif acao_atual == "ver" and pid_atual:
    dialog_ver(pid_atual)
elif acao_atual == "editar" and pid_atual:
    dialog_editar(pid_atual)
elif acao_atual == "excluir" and pid_atual:
    dialog_excluir(pid_atual)

if acao_atual:
    st.session_state["home_acao_produto"] = None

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
