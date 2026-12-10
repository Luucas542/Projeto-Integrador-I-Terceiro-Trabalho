from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Dashboard SRAG · Projeto Integrador I",
    page_icon="📊",
    layout="wide",
)

RAIZ = Path(__file__).resolve().parent
GOLD_DIR = RAIZ / "data" / "gold"

@st.cache_data
def carregar_gold(nome_arquivo: str) -> pd.DataFrame:
    caminho = GOLD_DIR / f"{nome_arquivo}.parquet"
    if not caminho.exists():
        st.error(f"Arquivo não encontrado: {caminho}. Execute o notebook notebooks/03_gold.ipynb primeiro.")
        st.stop()
    return pd.read_parquet(caminho)

# Carregamento exclusivo da camada Gold
kpis = carregar_gold("gold_kpis_gerais").iloc[0]
df_temporal = carregar_gold("gold_serie_temporal")
df_geo = carregar_gold("gold_geografico")
df_demo = carregar_gold("gold_demografico")
df_desfecho = carregar_gold("gold_gravidade_desfecho")

# Cabeçalho
st.title("📊 Monitoramento de Registros de SRAG (SIVEP-Gripe)")
st.caption(
    f"Fonte: Portal de Dados Abertos do SUS · Camada Gold ({kpis['anos_cobertos']}) · "
    f"Sintomas de {kpis['data_sintomas_min']} a {kpis['data_sintomas_max']}"
)

st.info(
    "**Nota metodológica:** Os valores apresentados representam **contagens absolutas de registros notificados** "
    "na base analisada (após exclusão de possíveis duplicatas idênticas na Gold), e **não** taxas de incidência "
    "ou risco epidemiológico populacional. Categorias como *'Ignorado'* e *'Não informado'* são mantidas de forma explícita."
)

# Barra lateral de filtros
st.sidebar.header("Filtros")
anos_disponiveis = sorted(df_geo["ano_arquivo"].unique().tolist())
anos_selecionados = st.sidebar.multiselect(
    "Ano do arquivo SRAG",
    options=anos_disponiveis,
    default=anos_disponiveis,
)

ufs_disponiveis = sorted(df_geo["uf_residencia"].unique().tolist())
ufs_selecionadas = st.sidebar.multiselect(
    "UF de Residência (vazio = todas)",
    options=ufs_disponiveis,
    default=[],
)

if not anos_selecionados:
    st.warning("Selecione pelo menos um ano na barra lateral.")
    st.stop()

# Aplicação dos filtros nas tabelas Gold
geo_f = df_geo[df_geo["ano_arquivo"].isin(anos_selecionados)]
demo_f = df_demo[df_demo["ano_arquivo"].isin(anos_selecionados)]
desf_f = df_desfecho[df_desfecho["ano_arquivo"].isin(anos_selecionados)]
temp_f = df_temporal[df_temporal["ano_arquivo"].isin(anos_selecionados)]

if ufs_selecionadas:
    geo_f = geo_f[geo_f["uf_residencia"].isin(ufs_selecionadas)]
    demo_f = demo_f[demo_f["uf_residencia"].isin(ufs_selecionadas)]
    desf_f = desf_f[desf_f["uf_residencia"].isin(ufs_selecionadas)]

# KPIs principais
col1, col2, col3, col4, col5 = st.columns(5)
total_reg = int(geo_f["registros"].sum())
total_hosp = int(geo_f["hospitalizados"].sum())
total_uti = int(geo_f["uti"].sum())
total_obito = int(geo_f["obitos_srag"].sum())

col1.metric("Registros Válidos", f"{total_reg:,}".replace(",", "."))
col2.metric("Hospitalizações", f"{total_hosp:,}".replace(",", "."))
col3.metric("Internações em UTI", f"{total_uti:,}".replace(",", "."))
col4.metric("Óbitos por SRAG", f"{total_obito:,}".replace(",", "."))
col5.metric("Duplicatas Filtradas (Base)", f"{int(kpis['duplicatas_removidas']):,}".replace(",", "."))

st.divider()

# Abas temáticas
aba1, aba2, aba3, aba4 = st.tabs([
    "📈 Evolução Temporal",
    "🗺️ Distribuição Geográfica (UF)",
    "👥 Perfil Demográfico",
    "🏥 Gravidade e Desfechos",
])

with aba1:
    st.subheader("Registros por Semana Epidemiológica dos Primeiros Sintomas")
    if ufs_selecionadas:
        st.caption("Nota: A série temporal abaixo reflete o total nacional da tabela Gold temporal.")
    serie_semanal = (
        temp_f[temp_f["semana_epi_sintomas"] > 0]
        .groupby("semana_epi_sintomas", as_index=False)[["registros", "hospitalizados", "uti", "obitos_srag"]]
        .sum()
        .sort_values("semana_epi_sintomas")
        .set_index("semana_epi_sintomas")
    )
    st.line_chart(serie_semanal[["registros", "hospitalizados", "uti", "obitos_srag"]])
    st.dataframe(serie_semanal.reset_index(), use_container_width=True)

with aba2:
    st.subheader("Contagem de Registros por UF de Residência")
    ranking_uf = (
        geo_f.groupby("uf_residencia", as_index=False)[["registros", "hospitalizados", "uti", "obitos_srag"]]
        .sum()
        .sort_values("registros", ascending=False)
    )
    st.bar_chart(ranking_uf.set_index("uf_residencia")["registros"])
    st.dataframe(ranking_uf, use_container_width=True)

with aba3:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Por Faixa Etária")
        ordem_faixas = ["<1", "1-4", "5-11", "12-19", "20-29", "30-39", "40-49", "50-59", "60-69", "70-79", "80+", "Não informado"]
        por_faixa = demo_f.groupby("faixa_etaria", as_index=False)["registros"].sum()
        por_faixa["ordem"] = por_faixa["faixa_etaria"].apply(lambda x: ordem_faixas.index(x) if x in ordem_faixas else 99)
        por_faixa = por_faixa.sort_values("ordem").drop(columns="ordem")
        st.bar_chart(por_faixa.set_index("faixa_etaria")["registros"])

    with c2:
        st.subheader("Por Sexo e Raça/Cor")
        por_sexo = demo_f.groupby("sexo", as_index=False)["registros"].sum().sort_values("registros", ascending=False)
        st.bar_chart(por_sexo.set_index("sexo")["registros"])
        por_raca = demo_f.groupby("raca_cor", as_index=False)["registros"].sum().sort_values("registros", ascending=False)
        st.dataframe(por_raca, use_container_width=True)

with aba4:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Classificação Final do Caso")
        por_classi = (
            desf_f.groupby("classificacao_final", as_index=False)["registros"]
            .sum()
            .sort_values("registros", ascending=False)
        )
        st.bar_chart(por_classi.set_index("classificacao_final")["registros"])

    with c2:
        st.subheader("Evolução Clínica")
        por_evol = (
            desf_f.groupby("evolucao", as_index=False)["registros"]
            .sum()
            .sort_values("registros", ascending=False)
        )
        st.bar_chart(por_evol.set_index("evolucao")["registros"])

    st.subheader("Detalhamento: Hospitalização, UTI e Suporte Ventilatório")
    detalhe_grav = (
        desf_f.groupby(["hospitalizado", "uti", "suporte_ventilatorio"], as_index=False)["registros"]
        .sum()
        .sort_values("registros", ascending=False)
    )
    st.dataframe(detalhe_grav, use_container_width=True)