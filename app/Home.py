
import streamlit as st
import pandas as pd
import math
from pathlib import Path

# =========================================================
# CONFIGURAÇÃO
# =========================================================

st.set_page_config(
    page_title="Olist | Gestão de Produtos",
    page_icon="📦",
    layout="wide"
)

# Caminho da logo
BASE_DIR = Path(__file__).resolve().parent.parent
LOGO_PATH = BASE_DIR / "assets" / "olist_logo_branco_2024 1.png"

# =========================================================
# IDENTIDADE VISUAL OLIST
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* GERAL */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background-color: #F3F6FC;
    color: #101B3F;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* MENU LATERAL */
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

/* CABEÇALHO */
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

/* TÍTULOS */
h1, h2, h3 {
    color: #101B3F;
    font-weight: 700;
}

/* CARTÕES DE INDICADORES */
.metric-card {
    background-color: #FFFFFF;
    padding: 22px;
    border-radius: 12px;
    border: 1px solid #E5EAF3;
    box-shadow: 0 2px 8px rgba(16, 27, 63, 0.04);
}

.metric-title {
    color: #64748B;
    font-size: 13px;
    font-weight: 500;
}

.metric-value {
    color: #0647E8;
    font-size: 28px;
    font-weight: 800;
    margin-top: 5px;
}

/* BOTÕES */
.stButton > button,
.stDownloadButton > button {
    border-radius: 8px;
    font-weight: 600;
    transition: all 0.2s ease;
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

/* BOTÕES SECUNDÁRIOS */
.stButton > button[kind="secondary"],
.stDownloadButton > button {
    border: 1px solid #DCE4F0;
    color: #101B3F;
    background-color: #FFFFFF;
}

.stButton > button[kind="secondary"]:hover,
.stDownloadButton > button:hover {
    border-color: #0647E8;
    color: #0647E8;
}

/* CAMPOS */
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div {
    border-radius: 8px;
}

/* FORMULÁRIOS */
div[data-testid="stForm"] {
    background-color: #FFFFFF;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #E5EAF3;
}

/* LINHAS DA TABELA */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border-color: #E5EAF3;
    border-radius: 10px;
}

/* CABEÇALHO DA TABELA */
.table-header {
    background-color: #101B3F;
    padding: 13px 12px;
    border-radius: 9px;
    color: #FFFFFF;
    font-size: 12px;
    font-weight: 700;
    margin-bottom: 10px;
}

/* TEXTO AUXILIAR */
.muted-text {
    color: #64748B;
    font-size: 13px;
}

/* MODAIS */
div[data-testid="stDialog"] {
    border-radius: 14px;
}

/* DIVISORES */
hr {
    border-color: #E5EAF3;
}

/* SIDEBAR COMPACTA E PADRONIZADA */
section[data-testid="stSidebar"] {
    background: #101B3F !important;
    min-width: 218px !important;
    max-width: 218px !important;
}
section[data-testid="stSidebar"] > div:first-child {
    padding: 1.15rem 0.85rem 1.25rem 0.85rem !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] {
    padding-top: 0.25rem !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] ul {
    gap: 0.2rem !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {
    border-radius: 8px !important;
    padding: 0.48rem 0.65rem !important;
    min-height: 2.25rem !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] p {
    font-size: 0.86rem !important;
    font-weight: 500 !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {
    background: #263A70 !important;
    border-left: 3px solid #5B8CFF !important;
}
section[data-testid="stSidebar"] [data-testid="stImage"] {
    margin-top: 0.15rem !important;
    margin-bottom: 0.15rem !important;
}
section[data-testid="stSidebar"] [data-testid="stImage"] img {
    max-width: 112px !important;
}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    font-size: 0.72rem !important;
    color: #AAB8D6 !important;
}
section[data-testid="stSidebar"] hr {
    margin: 0.7rem 0 !important;
    border-color: rgba(255,255,255,0.18) !important;
}
@media (max-width: 800px) {
    section[data-testid="stSidebar"] {
        min-width: 200px !important;
        max-width: 200px !important;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# CATEGORIAS
# =========================================================

CATEGORIAS_DISPONIVEIS = [
    "automotivo",
    "beleza_saude",
    "brinquedos",
    "cama_mesa_banho",
    "esporte_lazer",
    "informatica_acessorios",
    "moveis_decoracao",
    "papelaria",
    "pet_shop",
    "relogios_presentes",
    "telefonia",
    "utilidades_domesticas"
]


# =========================================================
# DADOS DE DEMONSTRAÇÃO
# =========================================================

PRODUTOS_INICIAIS = [
    {
        "id": "PRD-001",
        "categoria": "beleza_saude",
        "peso": 500.0,
        "comprimento": 20.0,
        "altura": 10.0,
        "largura": 15.0
    },
    {
        "id": "PRD-002",
        "categoria": "informatica_acessorios",
        "peso": 800.0,
        "comprimento": 30.0,
        "altura": 12.0,
        "largura": 25.0
    },
    {
        "id": "PRD-003",
        "categoria": "brinquedos",
        "peso": 350.0,
        "comprimento": 18.0,
        "altura": 15.0,
        "largura": 12.0
    },
    {
        "id": "PRD-004",
        "categoria": "cama_mesa_banho",
        "peso": 1200.0,
        "comprimento": 40.0,
        "altura": 20.0,
        "largura": 30.0
    },
    {
        "id": "PRD-005",
        "categoria": "esporte_lazer",
        "peso": 650.0,
        "comprimento": 25.0,
        "altura": 15.0,
        "largura": 20.0
    }
]


# =========================================================
# SESSION STATE
# =========================================================

if "produtos" not in st.session_state:
    st.session_state.produtos = [
        produto.copy() for produto in PRODUTOS_INICIAIS
    ]

if "pagina_atual" not in st.session_state:
    st.session_state.pagina_atual = 1


# =========================================================
# FUNÇÕES AUXILIARES
# =========================================================

def gerar_id():

    numeros = []

    for produto in st.session_state.produtos:
        try:
            numero = int(produto["id"].split("-")[1])
            numeros.append(numero)
        except (ValueError, IndexError):
            continue

    proximo = max(numeros, default=0) + 1

    return f"PRD-{proximo:03d}"


def obter_produto(produto_id):

    for produto in st.session_state.produtos:
        if produto["id"] == produto_id:
            return produto

    return None


# =========================================================
# POPUP: CADASTRAR PRODUTO
# =========================================================

@st.dialog("Cadastrar novo produto")
def popup_cadastrar():

    st.write("Preencha as informações do novo produto.")

    with st.form("form_novo_produto"):

        categoria = st.selectbox(
            "Categoria",
            CATEGORIAS_DISPONIVEIS,
            index=None,
            placeholder="Selecione uma categoria"
        )

        col1, col2 = st.columns(2)

        with col1:

            peso = st.number_input(
                "Peso (g)",
                min_value=0.0,
                value=0.0,
                step=10.0
            )

            comprimento = st.number_input(
                "Comprimento (cm)",
                min_value=0.0,
                value=0.0,
                step=1.0
            )

        with col2:

            altura = st.number_input(
                "Altura (cm)",
                min_value=0.0,
                value=0.0,
                step=1.0
            )

            largura = st.number_input(
                "Largura (cm)",
                min_value=0.0,
                value=0.0,
                step=1.0
            )

        cadastrar = st.form_submit_button(
            "Cadastrar produto",
            type="primary",
            use_container_width=True
        )

        if cadastrar:

            if categoria is None:

                st.error("Selecione uma categoria.")

            else:

                novo_produto = {
                    "id": gerar_id(),
                    "categoria": categoria,
                    "peso": peso,
                    "comprimento": comprimento,
                    "altura": altura,
                    "largura": largura
                }

                st.session_state.produtos.append(novo_produto)

                st.toast("Produto cadastrado com sucesso!")
                st.rerun()


# =========================================================
# POPUP: VISUALIZAR PRODUTO
# =========================================================

@st.dialog("Detalhes do produto")
def popup_visualizar(produto_id):

    produto = obter_produto(produto_id)

    if produto is None:
        st.error("Produto não encontrado.")
        return

    st.markdown(f"### {produto['id']}")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.caption("CATEGORIA")
        st.write(f"**{produto['categoria']}**")

        st.caption("PESO")
        st.write(f"**{produto['peso']:.2f} g**")

        st.caption("COMPRIMENTO")
        st.write(f"**{produto['comprimento']:.2f} cm**")

    with col2:

        st.caption("ALTURA")
        st.write(f"**{produto['altura']:.2f} cm**")

        st.caption("LARGURA")
        st.write(f"**{produto['largura']:.2f} cm**")

    st.divider()

    if st.button("Fechar", use_container_width=True):
        st.rerun()


# =========================================================
# POPUP: EDITAR PRODUTO
# =========================================================

@st.dialog("Editar produto")
def popup_editar(produto_id):

    produto = obter_produto(produto_id)

    if produto is None:
        st.error("Produto não encontrado.")
        return

    st.write(f"Editando o produto **{produto_id}**")

    categorias = sorted(
        set(CATEGORIAS_DISPONIVEIS + [produto["categoria"]])
    )

    with st.form(key=f"form_editar_{produto_id}"):

        categoria = st.selectbox(
            "Categoria",
            categorias,
            index=categorias.index(produto["categoria"])
        )

        col1, col2 = st.columns(2)

        with col1:

            peso = st.number_input(
                "Peso (g)",
                min_value=0.0,
                value=float(produto["peso"]),
                step=10.0
            )

            comprimento = st.number_input(
                "Comprimento (cm)",
                min_value=0.0,
                value=float(produto["comprimento"]),
                step=1.0
            )

        with col2:

            altura = st.number_input(
                "Altura (cm)",
                min_value=0.0,
                value=float(produto["altura"]),
                step=1.0
            )

            largura = st.number_input(
                "Largura (cm)",
                min_value=0.0,
                value=float(produto["largura"]),
                step=1.0
            )

        salvar = st.form_submit_button(
            "Salvar alterações",
            type="primary",
            use_container_width=True
        )

        if salvar:

            produto["categoria"] = categoria
            produto["peso"] = peso
            produto["comprimento"] = comprimento
            produto["altura"] = altura
            produto["largura"] = largura

            st.toast("Produto atualizado com sucesso!")
            st.rerun()


# =========================================================
# POPUP: EXCLUIR PRODUTO
# =========================================================

@st.dialog("Confirmar exclusão")
def popup_excluir(produto_id):

    produto = obter_produto(produto_id)

    if produto is None:
        st.error("Produto não encontrado.")
        return

    st.warning("Essa ação não poderá ser desfeita.")

    st.write(
        f"Você realmente deseja excluir o produto "
        f"**{produto['id']}**?"
    )

    confirmar = st.checkbox(
        "Estou ciente e desejo excluir este produto.",
        key=f"confirmar_exclusao_{produto_id}"
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "Cancelar",
            use_container_width=True
        ):
            st.rerun()

    with col2:

        if st.button(
            "Confirmar exclusão",
            type="primary",
            use_container_width=True,
            disabled=not confirmar
        ):

            st.session_state.produtos = [
                p for p in st.session_state.produtos
                if p["id"] != produto_id
            ]

            st.toast("Produto excluído com sucesso!")
            st.rerun()


# =========================================================
# MENU LATERAL COM ÍCONES PADRONIZADOS
# =========================================================

with st.sidebar:

    st.markdown("")

    if LOGO_PATH.exists():

        st.image(
            str(LOGO_PATH),
            width=150
        )

    else:

        st.markdown(
            "<h2 style='color:white;'>olist</h2>",
            unsafe_allow_html=True
        )

        st.warning(
            "Logo não encontrada. Confira o caminho do arquivo."
        )

    st.caption("SISTEMA DE GESTÃO")

    st.divider()

    # A navegação entre módulos é feita pelo menu nativo do Streamlit.
    # Mantemos apenas a identidade visual e a identificação do projeto.
    st.divider()
    st.caption("Projeto acadêmico | UFPB")

# Esta página inicial corresponde ao módulo de Produtos.
pagina = "Produtos"


# =========================================================
# CABEÇALHO PRINCIPAL
# =========================================================

st.markdown(
    '<div class="topbar">ADMIN PANEL | GESTÃO E ANÁLISE</div>',
    unsafe_allow_html=True
)


# =========================================================
# PÁGINA: PRODUTOS
# =========================================================

if pagina == "Produtos":

    st.title("Gestão de Produtos")

    st.markdown(
        '<p class="muted-text">'
        'Cadastre, visualize, edite e gerencie os produtos.'
        '</p>',
        unsafe_allow_html=True
    )

    # -----------------------------------------------------
    # INDICADORES
    # -----------------------------------------------------

    total_produtos = len(st.session_state.produtos)

    categorias_cadastradas = len(
        set(p["categoria"] for p in st.session_state.produtos)
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-title">TOTAL DE PRODUTOS</div>
                <div class="metric-value">{total_produtos}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-title">CATEGORIAS CADASTRADAS</div>
                <div class="metric-value">{categorias_cadastradas}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")

    # -----------------------------------------------------
    # AÇÕES PRINCIPAIS
    # -----------------------------------------------------

    col1, col2 = st.columns([2, 2])

    with col1:

        if st.button(
            "＋ Novo produto",
            type="primary",
            use_container_width=True
        ):
            popup_cadastrar()

    with col2:

        if st.session_state.produtos:

            df_exportar = pd.DataFrame(
                st.session_state.produtos
            )

            csv = df_exportar.to_csv(
                index=False,
                encoding="utf-8-sig"
            )

            st.download_button(
                "↓ Exportar CSV",
                data=csv,
                file_name="produtos_olist.csv",
                mime="text/csv",
                use_container_width=True
            )

    st.divider()

    # -----------------------------------------------------
    # PESQUISA E FILTROS
    # -----------------------------------------------------

    st.subheader("Produtos cadastrados")

    col1, col2, col3 = st.columns([3, 2, 1])

    with col1:

        pesquisa = st.text_input(
            "Pesquisar produto",
            placeholder="Digite o ID ou a categoria..."
        ).lower()

    with col2:

        categorias_filtro = sorted(
            set(p["categoria"] for p in st.session_state.produtos)
        )

        filtro_categoria = st.selectbox(
            "Categoria",
            ["Todas"] + categorias_filtro
        )

    with col3:

        itens_por_pagina = st.selectbox(
            "Por página",
            [5, 10, 20],
            index=0
        )

    # -----------------------------------------------------
    # FILTROS
    # -----------------------------------------------------

    produtos_filtrados = []

    for produto in st.session_state.produtos:

        corresponde_pesquisa = (
            pesquisa in produto["id"].lower()
            or pesquisa in produto["categoria"].lower()
        )

        corresponde_categoria = (
            filtro_categoria == "Todas"
            or produto["categoria"] == filtro_categoria
        )

        if corresponde_pesquisa and corresponde_categoria:
            produtos_filtrados.append(produto)

    # -----------------------------------------------------
    # TABELA
    # -----------------------------------------------------

    if produtos_filtrados:

        total_filtrados = len(produtos_filtrados)

        total_paginas = max(
            1,
            math.ceil(total_filtrados / itens_por_pagina)
        )

        if st.session_state.pagina_atual > total_paginas:
            st.session_state.pagina_atual = total_paginas

        inicio = (
            st.session_state.pagina_atual - 1
        ) * itens_por_pagina

        fim = inicio + itens_por_pagina

        produtos_pagina = produtos_filtrados[inicio:fim]

        # Cabeçalho azul-marinho

        st.markdown(
            """
            <div class="table-header">
                <div style="
                    display:grid;
                    grid-template-columns: 1.1fr 2.2fr 1.1fr 1fr 1fr 1.5fr;
                    gap: 10px;
                    align-items:center;
                ">
                    <div>ID</div>
                    <div>CATEGORIA</div>
                    <div>PESO (g)</div>
                    <div>ALTURA</div>
                    <div>LARGURA</div>
                    <div>AÇÕES</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Linhas da tabela

        for produto in produtos_pagina:

            with st.container(border=True):

                colunas = st.columns(
                    [1.1, 2.2, 1.1, 1, 1, 1.5],
                    vertical_alignment="center"
                )

                colunas[0].markdown(
                    f"**{produto['id']}**"
                )

                colunas[1].caption(
                    produto["categoria"]
                )

                colunas[2].write(
                    f"{produto['peso']:.0f}"
                )

                colunas[3].write(
                    f"{produto['altura']:.0f} cm"
                )

                colunas[4].write(
                    f"{produto['largura']:.0f} cm"
                )

                with colunas[5]:

                    acao1, acao2, acao3 = st.columns(3)

                    with acao1:

                        if st.button(
                            "👁",
                            key=f"ver_{produto['id']}",
                            help="Visualizar produto"
                        ):
                            popup_visualizar(produto["id"])

                    with acao2:

                        if st.button(
                            "✎",
                            key=f"editar_{produto['id']}",
                            help="Editar produto"
                        ):
                            popup_editar(produto["id"])

                    with acao3:

                        if st.button(
                            "🗑",
                            key=f"excluir_{produto['id']}",
                            help="Excluir produto"
                        ):

                            chave = (
                                f"confirmar_exclusao_{produto['id']}"
                            )

                            st.session_state[chave] = False

                            popup_excluir(produto["id"])

        # -------------------------------------------------
        # PAGINAÇÃO
        # -------------------------------------------------

        st.write("")

        col1, col2, col3 = st.columns([2, 2, 2])

        with col1:

            st.caption(
                f"Exibindo {inicio + 1} a "
                f"{min(fim, total_filtrados)} de "
                f"{total_filtrados} produtos"
            )

        with col2:

            st.caption(
                f"Página {st.session_state.pagina_atual} "
                f"de {total_paginas}"
            )

        with col3:

            anterior, proxima = st.columns(2)

            with anterior:

                if st.button(
                    "← Anterior",
                    disabled=st.session_state.pagina_atual <= 1,
                    use_container_width=True
                ):

                    st.session_state.pagina_atual -= 1
                    st.rerun()

            with proxima:

                if st.button(
                    "Próxima →",
                    disabled=st.session_state.pagina_atual >= total_paginas,
                    use_container_width=True
                ):

                    st.session_state.pagina_atual += 1
                    st.rerun()

    else:

        st.info("Nenhum produto encontrado com os filtros selecionados.")


# =========================================================
# OUTRAS PÁGINAS
# =========================================================

elif pagina == "Dashboard":

    st.title("📊 Dashboard")
    st.info("A página de indicadores gerais será desenvolvida.")


elif pagina == "Pedidos":

    st.title("🛒 Gestão de Pedidos")
    st.info("O módulo de pedidos será desenvolvido.")


elif pagina == "Clientes":

    st.title("👥 Gestão de Clientes")
    st.info("O módulo de clientes será desenvolvido.")


elif pagina == "Vendedores":

    st.title("🏪 Gestão de Vendedores")
    st.info("O módulo de vendedores será desenvolvido.")


elif pagina == "Categorias":

    st.title("🗂️ Gestão de Categorias")
    st.info("O módulo de categorias será desenvolvido.")
