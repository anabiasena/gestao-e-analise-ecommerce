from pathlib import Path
import sys

import streamlit as st

st.set_page_config(
    page_title="Olist | Gestão e Análise",
    page_icon="📊",
    layout="wide",
)

BASE_DIR = Path(__file__).resolve().parent.parent
APP_DIR = BASE_DIR / "app"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from database import testar_conexao

LOGO_PATH = BASE_DIR / "assets" / "olist_logo_branco_2024 1.png"
if LOGO_PATH.exists():
    st.logo(str(LOGO_PATH), size="large")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] {font-family:'Inter',sans-serif}
    .stApp {background:#F3F6FC;color:#101B3F}
    .block-container {padding-top:2rem;padding-bottom:3rem;max-width:100%}
    section[data-testid="stSidebar"] {background:#101B3F}
    section[data-testid="stSidebar"] * {color:white}
    h1,h2,h3 {color:#101B3F;font-weight:700}
    .topbar {
        background:linear-gradient(100deg,#0647E8,#1765F5);
        padding:20px 26px;border-radius:12px;margin-bottom:26px;
        color:white;font-weight:800;font-size:20px;letter-spacing:.4px
    }
    .muted {color:#64748B;font-size:14px}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="topbar">OLIST | SISTEMA DE GESTÃO E ANÁLISE</div>',
    unsafe_allow_html=True,
)
st.title("Bem-vindo ao sistema")
st.markdown(
    '<p class="muted">Plataforma acadêmica de gestão e análise de dados '
    'do e-commerce Olist — UFPB.</p>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.caption("Projeto acadêmico | UFPB")

st.subheader("Conexão com o banco de dados")
st.write(
    "O sistema utiliza PostgreSQL como fonte de dados. "
    "A conexão abaixo verifica o banco e o schema necessários."
)

if st.button("Verificar conexão", type="primary"):
    try:
        resultado = testar_conexao()
        st.success("Conexão estabelecida com sucesso!")
        col1, col2, col3 = st.columns(3)
        col1.metric("Banco de dados", resultado["banco"])
        col2.metric("Usuário", resultado["usuario"])
        col3.metric("Schema", resultado["schema"])
    except Exception as erro:
        st.error("Não foi possível conectar ao PostgreSQL.")
        st.code(str(erro))

st.info(
    "Utilize o menu lateral para acessar Dashboard, Pedidos, Produtos, "
    "Clientes, Vendedores e Categorias."
)
