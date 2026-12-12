from pathlib import Path
import sys
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Olist | Análises de Negócio",page_icon="📈",layout="wide")
APP=Path(__file__).resolve().parents[1]
if str(APP) not in sys.path: sys.path.insert(0,str(APP))
from auth import exigir_login
exigir_login(pagina_inicial=False)
from data_loader import carregar_dados
from visual import aplicar_estilo_metricas
logo=APP.parent/"assets"/"olist_logo_branco_2024 1.png"
if logo.exists(): st.logo(str(logo),size="large")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'Inter',sans-serif}
.stApp {background-color:#F3F6FC;color:#101B3F}
.block-container {padding-top:1.5rem;padding-bottom:3rem;max-width:100%}
section[data-testid="stSidebar"] {background-color:#101B3F}
section[data-testid="stSidebar"] * {color:#FFFFFF}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {background-color:#263A70}
.topbar {background:#101B3F;padding:20px 26px;border-radius:12px;margin-bottom:28px;color:#FFFFFF;font-weight:800;font-size:20px;letter-spacing:.5px;box-shadow:0 4px 12px rgba(16,27,63,.14)}
h1,h2,h3 {color:#101B3F;font-weight:700}
div[data-testid="stMetric"] {background:#FFFFFF;border:1px solid #E5EAF3;border-radius:12px;box-shadow:0 2px 8px rgba(16,27,63,.04);padding:16px 18px;min-height:112px;display:flex;flex-direction:column;justify-content:center;gap:6px}
div[data-testid="stMetricLabel"] {font-size:.82rem!important;line-height:1.3!important;margin-bottom:2px}
div[data-testid="stMetricValue"] {color:#0647E8;font-weight:800;line-height:1.25!important;min-height:1.3em;display:flex;align-items:center}
div[data-testid="stMetricDelta"] {line-height:1.2!important}
div[data-testid="stMetricValue"] > div {line-height:1.25!important}
.insight-box {background:#FFFFFF;border:1px solid #DCE5F2;border-left:4px solid #0647E8;border-radius:9px;padding:13px 16px;margin:8px 0 14px;color:#26344F;line-height:1.55}
</style>
""",unsafe_allow_html=True)
aplicar_estilo_metricas()
st.markdown('<div class="topbar">OLIST | SISTEMA DE GESTÃO E ANÁLISE</div>',unsafe_allow_html=True)
st.title("Análises de negócio")
st.caption("Respostas às perguntas do escopo inicial, com critérios, evidências e limitações.")

@st.cache_data(ttl=300,show_spinner="Preparando as análises...")
def carregar(): return carregar_dados()
def fmt(x,c=0):
    if pd.isna(x): return "—"
    return f"{x:,.{c}f}".replace(",","X").replace(".",",").replace("X",".")
def moeda(x): return "R$ "+fmt(x,2)
def sec(t): st.divider(); st.subheader(t)
def insight(t): st.markdown(f'<div class="insight-box"><b>Leitura do resultado</b><br>{t}</div>',unsafe_allow_html=True)
def estilizar_grafico(fig):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, sans-serif",color="#101B3F",size=12),
        title_font=dict(family="Inter, sans-serif",color="#101B3F",size=15),
        margin=dict(l=12,r=18,t=55,b=18))
    fig.update_xaxes(gridcolor="#EEF2F8",zerolinecolor="#DCE5F2",tickfont=dict(color="#64748B"))
    fig.update_yaxes(gridcolor="#EEF2F8",zerolinecolor="#DCE5F2",tickfont=dict(color="#64748B"))
    return fig
try: d=carregar()
except Exception as e: st.error("Não foi possível carregar o PostgreSQL."); st.exception(e); st.stop()
ped=d["pedidos"].copy(); it=d["itens_pedido"].copy(); cli=d["clientes"].copy()
pro=d["produtos"].copy(); ven=d["vendedores"].copy(); pag=d["pagamentos"].copy()
ava=d["avaliacoes"].copy(); trad=d["traducao_categorias"].copy()
for c in ["order_purchase_timestamp","order_delivered_customer_date","order_estimated_delivery_date"]: ped[c]=pd.to_datetime(ped[c],errors="coerce")
it["price"]=pd.to_numeric(it["price"],errors="coerce").fillna(0)
ava["review_score"]=pd.to_numeric(ava["review_score"],errors="coerce")
iv=it.merge(ped[["order_id","order_status"]],on="order_id",how="left",validate="many_to_one")
iv=iv[~iv.order_status.isin(["canceled","unavailable"])].copy()
ic=iv.merge(pro[["product_id","product_category_name"]],on="product_id",how="left",validate="many_to_one")
ic=ic.merge(trad.drop_duplicates("product_category_name"),on="product_category_name",how="left",validate="many_to_one")
ic["categoria"]=ic["product_category_name_english"].fillna(ic["product_category_name"]).fillna("Sem categoria")

sec("Receita por categoria")
p1=ic.groupby("categoria",as_index=False).agg(receita=("price","sum"),itens=("order_item_id","count"),pedidos=("order_id","nunique")).sort_values("receita",ascending=False)
if len(p1):
 r=p1.iloc[0]; a,b,c=st.columns(3)
 a.metric("Categoria líder",r.categoria,help=f"Categoria líder: {r.categoria}")
 b.metric("Receita",moeda(r.receita),help=f"Valor integral: {moeda(r.receita)}")
 c.metric("Itens vendidos",fmt(r.itens),help=f"Quantidade integral: {fmt(r.itens)}")
 f=px.bar(p1.head(10).sort_values("receita"),x="receita",y="categoria",orientation="h",text="receita",title="10 categorias com maior receita",labels={"receita":"Receita (R$)","categoria":"Categoria"},color_discrete_sequence=["#0647E8"])
 f.update_layout(margin=dict(l=10,r=48,t=55,b=15),yaxis_title=None); f.update_traces(texttemplate="R$ %{x:,.0f}",textposition="outside",cliponaxis=False,hovertemplate="%{y}<br>Receita: R$ %{x:,.2f}<extra></extra>")
 st.plotly_chart(estilizar_grafico(f),use_container_width=True,config={"displayModeBar":False})
 insight(f"{r.categoria} lidera a receita com {moeda(r.receita)} em {fmt(r.pedidos)} pedidos. Isso mede valor vendido, não margem: a base não contém custos.")
 with st.expander("Ranking completo"): st.dataframe(p1.rename(columns={"categoria":"Categoria","receita":"Receita (R$)","itens":"Itens vendidos","pedidos":"Pedidos"}),use_container_width=True,hide_index=True)

sec("Desempenho dos vendedores")
p2=iv.groupby("seller_id",as_index=False).agg(receita=("price","sum"),itens=("order_item_id","count"),pedidos=("order_id","nunique")).merge(ven[["seller_id","seller_city","seller_state"]],on="seller_id",how="left",validate="one_to_one").sort_values("receita",ascending=False)
if len(p2):
 r=p2.iloc[0]; a,b,c=st.columns(3)
 a.metric("Vendedor líder",str(r.seller_id)[:12]+"…",help=f"ID completo: {r.seller_id}")
 b.metric("Receita do líder",moeda(r.receita),help=f"Valor integral: {moeda(r.receita)}")
 c.metric("Pedidos",fmt(r.pedidos),help=f"Pedidos distintos: {fmt(r.pedidos)}")
 f=px.bar(p2.head(10).sort_values("receita"),x="receita",y="seller_id",orientation="h",text="receita",title="10 vendedores com maior receita",labels={"receita":"Receita (R$)","seller_id":"Vendedor"},color_discrete_sequence=["#0647E8"])
 f.update_layout(margin=dict(l=10,r=48,t=55,b=15),yaxis_title=None); f.update_traces(texttemplate="R$ %{x:,.0f}",textposition="outside",cliponaxis=False,hovertemplate="%{y}<br>Receita: R$ %{x:,.2f}<extra></extra>")
 st.plotly_chart(estilizar_grafico(f),use_container_width=True,config={"displayModeBar":False})
 sp=int((p2.head(10).seller_state=="SP").sum())
 insight(f"O maior vendedor soma {moeda(r.receita)} e está em {r.seller_city}/{r.seller_state}. {sp} dos dez maiores por receita estão em SP. Volume financeiro não equivale a rentabilidade.")
 with st.expander("Ranking completo"): st.dataframe(p2.rename(columns={"seller_id":"Vendedor","seller_city":"Cidade","seller_state":"UF","receita":"Receita (R$)","itens":"Itens","pedidos":"Pedidos"}),use_container_width=True,hide_index=True)

sec("Distribuição dos pedidos por estado")
pe=ped.merge(cli[["customer_id","customer_state"]],on="customer_id",how="left",validate="many_to_one")
p3=pe.customer_state.fillna("Não informado").value_counts().rename_axis("UF").reset_index(name="pedidos")
p3["participacao"]=100*p3.pedidos/p3.pedidos.sum()
if len(p3):
 r=p3.iloc[0]; a,b,c=st.columns(3)
 a.metric("UF líder",r.UF,help=f"Estado com mais pedidos: {r.UF}")
 b.metric("Pedidos",fmt(r.pedidos),help=f"Pedidos: {fmt(r.pedidos)}")
 c.metric("Participação",fmt(r.participacao,1)+"%",help=f"Percentual integral: {fmt(r.participacao,2)}%")
 f=px.bar(p3.head(10).sort_values("pedidos"),x="pedidos",y="UF",orientation="h",text="pedidos",title="10 estados com mais pedidos",labels={"pedidos":"Pedidos","UF":"Estado"},color_discrete_sequence=["#0647E8"])
 f.update_layout(margin=dict(l=10,r=48,t=55,b=15),yaxis_title=None); f.update_traces(texttemplate="%{x:,.0f}",textposition="outside",cliponaxis=False); st.plotly_chart(estilizar_grafico(f),use_container_width=True,config={"displayModeBar":False})
 insight(f"{r.UF} concentra {fmt(r.participacao,2)}% dos pedidos. A UF corresponde ao cliente, não ao vendedor, e descreve somente a distribuição desta base.")
 with st.expander("Todas as UFs"): st.dataframe(p3.rename(columns={"UF":"Estado","pedidos":"Pedidos","participacao":"Participação (%)"}),use_container_width=True,hide_index=True)

sec("Tempo médio de entrega")
ent=ped[(ped.order_status=="delivered")&ped.order_delivered_customer_date.notna()&ped.order_purchase_timestamp.notna()].copy()
ent["dias"]=(ent.order_delivered_customer_date-ent.order_purchase_timestamp).dt.total_seconds()/86400
ent["prazo"]=(ent.order_estimated_delivery_date-ent.order_purchase_timestamp).dt.total_seconds()/86400
ent=ent[ent.dias>=0]
if len(ent):
 med=ent.dias.mean(); prazo=ent.prazo.mean(); a,b,c=st.columns(3)
 a.metric("Tempo médio real",fmt(med,1)+" dias",help=f"Média: {fmt(med,2)} dias")
 b.metric("Prazo médio estimado",fmt(prazo,1)+" dias",help=f"Média: {fmt(prazo,2)} dias")
 c.metric("Pedidos analisados",fmt(len(ent)),help=f"Entregas com datas válidas: {fmt(len(ent))}")
 eu=ent.merge(cli[["customer_id","customer_state"]],on="customer_id",how="left",validate="many_to_one")
 p4=eu.groupby("customer_state",dropna=False).agg(pedidos=("order_id","nunique"),dias_medios=("dias","mean")).reset_index().sort_values("dias_medios")
 f=px.bar(p4.dropna(subset=["customer_state"]),x="dias_medios",y="customer_state",orientation="h",text="dias_medios",title="Tempo médio de entrega por estado",labels={"dias_medios":"Dias","customer_state":"Estado"},color_discrete_sequence=["#0647E8"])
 f.update_layout(margin=dict(l=10,r=48,t=55,b=15)); f.update_traces(texttemplate="%{x:.1f} dias",textposition="outside",cliponaxis=False); st.plotly_chart(estilizar_grafico(f),use_container_width=True,config={"displayModeBar":False})
 insight(f"O tempo médio observado foi {fmt(med,2)} dias, diante de prazo médio estimado de {fmt(prazo,2)} dias. Variações estaduais podem refletir distância e composição dos pedidos.")
else: st.warning("Sem pedidos entregues com datas válidas.")

sec("Atrasos nas entregas e avaliações")
notas=ava.dropna(subset=["review_score"]).groupby("order_id",as_index=False).agg(nota=("review_score","mean"))
p5=ent.merge(notas,on="order_id",how="inner",validate="one_to_one").dropna(subset=["order_estimated_delivery_date"]).copy()
if len(p5):
 p5["atraso"]=(p5.order_delivered_customer_date-p5.order_estimated_delivery_date).dt.total_seconds()/86400
 p5["situacao"]=p5.atraso.gt(0).map({True:"Atrasado",False:"No prazo"})
 p5["faixa"]=pd.cut(p5.atraso,[-float("inf"),0,3,7,float("inf")],labels=["No prazo","1 a 3 dias","4 a 7 dias","Mais de 7 dias"])
 pg=p5.groupby("situacao",as_index=False).agg(pedidos=("order_id","nunique"),nota_media=("nota","mean"))
 pf=p5.groupby("faixa",observed=True,as_index=False).agg(pedidos=("order_id","nunique"),nota_media=("nota","mean"))
 nv=pg.set_index("situacao").nota_media.to_dict(); a,b,c=st.columns(3)
 a.metric("Nota média geral",fmt(p5.nota.mean(),2),help=f"Média por pedido: {fmt(p5.nota.mean(),3)}")
 b.metric("Nota no prazo",fmt(nv.get("No prazo",float("nan")),2),help="Média das notas dos pedidos no prazo.")
 c.metric("Nota com atraso",fmt(nv.get("Atrasado",float("nan")),2),help="Média das notas dos pedidos atrasados.")
 f=px.bar(pf,x="faixa",y="nota_media",text="nota_media",title="Nota média por faixa de atraso",labels={"faixa":"Faixa de atraso","nota_media":"Nota média"},color_discrete_sequence=["#0647E8"])
 f.update_traces(texttemplate="%{y:.2f}",textposition="outside",cliponaxis=False,hovertemplate="%{x}<br>Nota média: %{y:.2f}<extra></extra>")
 f.update_layout(yaxis=dict(range=[0,5.5],title="Nota (1 a 5)"),xaxis_title=None,margin=dict(l=10,r=15,t=55,b=15))
 st.plotly_chart(estilizar_grafico(f),use_container_width=True,config={"displayModeBar":False})
 if "No prazo" in nv and "Atrasado" in nv:
  delta=nv["Atrasado"]-nv["No prazo"]
  insight(f"Pedidos atrasados tiveram nota média {'menor' if delta<0 else 'maior'} em {fmt(abs(delta),2)} ponto(s) em relação aos pedidos no prazo. É associação observada, não prova de causalidade.")
 with st.expander("Comparação por situação e faixa"):
  st.dataframe(pg.rename(columns={"situacao":"Situação","pedidos":"Pedidos","nota_media":"Nota média"}),use_container_width=True,hide_index=True)
  st.dataframe(pf.rename(columns={"faixa":"Faixa","pedidos":"Pedidos","nota_media":"Nota média"}),use_container_width=True,hide_index=True)
else: st.warning("Sem pedidos entregues com avaliação e data estimada.")

st.divider()
st.subheader("Formas de pagamento")
st.caption("Frequência dos registros por modalidade. Um pedido pode ter mais de um registro de pagamento.")
p6=pag.groupby("payment_type",as_index=False).agg(registros=("payment_sequential","count"),pedidos=("order_id","nunique")).sort_values("registros",ascending=False)
if len(p6):
 r=p6.iloc[0]; a,b,c=st.columns(3)
 a.metric("Modalidade líder",r.payment_type,help=f"Modalidade líder: {r.payment_type}")
 b.metric("Registros",fmt(r.registros),help=f"Registros: {fmt(r.registros)}")
 c.metric("Pedidos associados",fmt(r.pedidos),help=f"Pedidos distintos: {fmt(r.pedidos)}")
 f=px.bar(p6,x="payment_type",y="registros",text="registros",title="Frequência das modalidades de pagamento",labels={"payment_type":"Modalidade","registros":"Registros"},color_discrete_sequence=["#0647E8"])
 f.update_layout(margin=dict(l=10,r=15,t=55,b=42),xaxis_title=None); f.update_traces(texttemplate="%{y:,}",textposition="outside",cliponaxis=False); st.plotly_chart(estilizar_grafico(f),use_container_width=True,config={"displayModeBar":False})
 insight(f"{r.payment_type} é a modalidade com mais registros ({fmt(r.registros)}). Um pedido pode ter mais de um registro de pagamento.")

st.divider()
st.subheader("Validações e limites de interpretação")
st.markdown("""
- Itens, pagamentos e avaliações podem ter várias linhas por pedido; agregações e junções usam a granularidade adequada.
- Receita é preço de produtos sem frete, descontos, custos ou margem.
- Entrega e atraso consideram pedidos entregues com datas disponíveis.
- Notas são consolidadas pela média por pedido antes da comparação.
- Associação entre atraso e avaliação não demonstra causalidade.
- A base Olist é histórica e anonimizada; não representa necessariamente o mercado atual.
""")
