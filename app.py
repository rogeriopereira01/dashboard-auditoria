import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================
# CONFIGURAÇÃO DA PÁGINA
# =====================================

st.set_page_config(
    page_title="Dashboard Auditoria",
    page_icon="📁",
    layout="wide"
)

# =====================================
# TÍTULO
# =====================================

st.title("📁 Dashboard de Auditoria")

st.markdown("---")

# =====================================
# LEITURA DA PLANILHA
# =====================================

arquivo =r"O:\05. CATERPILLAR\07 - KPIS\KPI - ARQUIVO DIGITAL\Dashboard_Auditoria\Auditoria.xlsx"

df = pd.read_excel(arquivo)

# REMOVE COLUNAS VAZIAS
df = df.loc[:, df.columns.notna()]

# REMOVE ESPAÇOS DOS NOMES
df.columns = df.columns.str.strip()

# =====================================
# SIDEBAR
# =====================================

st.sidebar.title("🔎 Filtros")

# =====================================
# BOTÃO LIMPAR FILTROS
# =====================================

if st.sidebar.button("🔄 Limpar Filtros"):

    # LIMPA PESQUISA
    st.session_state["pesquisa"] = ""

    # RESETA TODOS OS FILTROS
    for coluna in df.columns:

        chave = f"filtro_{coluna}"

        if chave in st.session_state:

            del st.session_state[chave]

    st.rerun()

# PESQUISA GLOBAL
pesquisa = st.sidebar.text_input(
    "Pesquisar qualquer informação",
    key="pesquisa"
)

# CÓPIA DA BASE
df_filtrado = df.copy()

# =====================================
# FILTRO EASYLOG / NIRRON
# =====================================

tipo_processo = st.sidebar.selectbox(
    "Tipo de Processo",
    [
        "TODOS",
        "EASYLOG",
        "NIRRON"
    ]
)

if tipo_processo == "EASYLOG":

    df_filtrado = df_filtrado[
        df_filtrado["OBS"]
        .fillna("")
        .astype(str)
        .str.upper()
        .str.contains("EASYLOG")
    ]

elif tipo_processo == "NIRRON":

    df_filtrado = df_filtrado[
        ~df_filtrado["OBS"]
        .fillna("")
        .astype(str)
        .str.upper()
        .str.contains("EASYLOG")
    ]

# =====================================
# PESQUISA GLOBAL
# =====================================

if pesquisa:

    mascara = df_filtrado.astype(str).apply(
        lambda x: x.str.contains(
            pesquisa,
            case=False,
            na=False
        )
    ).any(axis=1)

    df_filtrado = df_filtrado[mascara]

# =====================================
# FILTROS EM CASCATA
# =====================================

colunas_remover_filtro = [
    "ICMS/GNRE",
    "ICMS/PGTO",
    "DataAudt",
    "Auditor",
    "OBS",
    "REFERENCIA",
    "DATADEREGISTRO",
    "DI",
    "HOUSE",
    "DATAAUDT"
]

for coluna in df.columns:

    # IGNORA COLUNAS
    if coluna in colunas_remover_filtro:
        continue

    # PADRONIZA
    coluna_temp = (
        df_filtrado[coluna]
        .fillna("(VAZIO)")
        .astype(str)
        .str.upper()
    )

    valores = sorted(
        coluna_temp.unique()
    )

    # FILTRO EM EXPANDER
    with st.sidebar.expander(coluna):

        selecao = st.multiselect(
            f"Selecionar {coluna}",
            valores,
            default=valores,
            key=f"filtro_{coluna}"
        )

    # FILTRO CASCATA
    if selecao:

        df_filtrado = df_filtrado[
            coluna_temp.isin(selecao)
        ]

# =====================================
# COLUNAS DE DOCUMENTOS
# =====================================

colunas_docs = [
    "BL/HAWB",
    "INV",
    "PL",
    "CI",
    "GLME/EXO",
    "NF",
    "ICMS/GNRE"
]

# =====================================
# KPI PROCESSOS PENDENTES
# =====================================

# IDENTIFICA PROCESSOS COM PELO MENOS 1 NOK

mascara_pendencia = pd.Series(
    False,
    index=df_filtrado.index
)

for coluna in colunas_docs:

    if coluna in df_filtrado.columns:

        mascara_pendencia = (
            mascara_pendencia |
            df_filtrado[coluna]
            .astype(str)
            .str.upper()
            .eq("NOK")
        )

# TOTAL DE PROCESSOS PENDENTES
pendentes = mascara_pendencia.sum()

# TOTAL PROCESSOS
total_processos = len(df_filtrado)

# PORCENTAGEM CONFORMIDADE
if total_processos > 0:

    percentual = round(
        (
            (total_processos - pendentes)
            / total_processos
        ) * 100,
        1
    )

else:
    percentual = 0

# =====================================
# CARDS KPI
# =====================================

col1, col2, col3 = st.columns(3)

col1.metric(
    "📦 Total de Processos",
    total_processos
)

col2.metric(
    "⚠️ Processos Pendentes",
    pendentes
)

col3.metric(
    "✅ % Conformidade",
    f"{percentual}%"
)

st.markdown("---")

# =====================================
# GRÁFICO
# =====================================

dados_grafico = []

for coluna in colunas_docs:

    if coluna in df_filtrado.columns:

        qtd = (
            df_filtrado[coluna]
            .astype(str)
            .str.upper()
            .eq("NOK")
            .sum()
        )

        dados_grafico.append({
            "Documento": coluna,
            "Pendências": qtd
        })

grafico_df = pd.DataFrame(dados_grafico)

fig = px.bar(
    grafico_df,
    x="Documento",
    y="Pendências",
    text_auto=True,
    title="📊 Pendências por Documento"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# =====================================
# TABELA PRINCIPAL
# =====================================

st.subheader("📋 Dados Filtrados")

st.dataframe(
    df_filtrado,
    use_container_width=True,
    height=500
)

# =====================================
# PROCESSOS COM PENDÊNCIA
# =====================================

st.markdown("---")

st.subheader("⚠️ Processos com Pendência")

filtro_nok = pd.DataFrame()

for coluna in colunas_docs:

    if coluna in df_filtrado.columns:

        filtro = df_filtrado[
            df_filtrado[coluna]
            .astype(str)
            .str.upper()
            .eq("NOK")
        ]

        filtro_nok = pd.concat([
            filtro_nok,
            filtro
        ])

# REMOVE DUPLICADOS
filtro_nok = filtro_nok.drop_duplicates()

st.dataframe(
    filtro_nok,
    use_container_width=True,
    height=400
)

# =====================================
# DOWNLOAD CSV
# =====================================

st.markdown("---")

csv = df_filtrado.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="📥 Baixar Dados Filtrados",
    data=csv,
    file_name="auditoria_filtrada.csv",
    mime="text/csv"
)