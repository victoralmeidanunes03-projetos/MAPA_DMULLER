import streamlit as st
import pandas as pd
import plotly.express as px
import json
# ==========================================
# CONFIGURAÇÕES
# ==========================================

ARQUIVO_EXCEL = r"CIDADES & REGIÕES ATENDIDAS.xlsx"

st.set_page_config(
    page_title="Mapa SC",
    page_icon="📍",
    layout="wide"
)

# ==========================================

# LEITURA
# ==========================================

@st.cache_data
def carregar_dados():

    df = pd.read_excel(
        ARQUIVO_EXCEL,
        sheet_name="ATENDIDAS"
    )

    df.columns = (
        df.columns
        .str.strip()
        .str.upper()
    )

    return df

df = carregar_dados()

# ==========================================
# SIDEBAR
# ==========================================


st.sidebar.image(
    r'dmuller.png',
    width=300
)

st.sidebar.title("Filtros")


if st.sidebar.button("🔄 Limpar Filtros"):
    st.rerun()



cidade = st.sidebar.text_input(
    "Pesquisar Cidade"
)


regiao = st.sidebar.multiselect(
    "REGIÃO",
    sorted(df["REGIÃO"].dropna().unique())
)

carteira = st.sidebar.multiselect(
    "CARTEIRA",
    sorted(df["CARTEIRA"].dropna().unique())
)

# ==========================================
# FILTROS
# ==========================================

df_filtro = df.copy()

if cidade:
    df_filtro = df_filtro[
        df_filtro["CIDADE"]
        .str.contains(cidade, case=False, na=False)
    ]



if regiao:
    df_filtro = df_filtro[
        df_filtro["REGIÃO"].isin(regiao)
    ]

if carteira:
    df_filtro = df_filtro[
        df_filtro["CARTEIRA"].isin(carteira)
    ]

# ==========================================
# SEM RESULTADO
# ==========================================

if len(df_filtro) == 0:

    st.warning(
        "🔍 Nenhuma cidade encontrada para os filtros selecionados."
    )

    st.stop()

# ==========================================
# TÍTULO
# ==========================================

st.title("📍 Mapa de Cidades Atendidas - Distribuidora Müller")


st.divider()

# ==========================================
# KPIS
# ==========================================

c1, c2 = st.columns(2)

c1.metric("Cidades", len(df_filtro))
c2.metric("Regiões", df_filtro["REGIÃO"].nunique())


# =====================================================
# MAPA DINÂMICO
# =====================================================

st.subheader("🗺️ Mapa Dinâmico de Atendimento")



st.info(f"Cidades exibidas no mapa: {len(df_filtro)}")

# =====================================================
# MODO DE VISUALIZAÇÃO
# =====================================================

modo_mapa = st.radio(
    "Visualização do mapa",
    ["NOME", "PONTO"],
    horizontal=True)


# =====================================================
# MAPA DINÂMICO
# =====================================================

# ==========================
# MODO PONTO
# ==========================

if modo_mapa == "PONTO":

    fig = px.scatter_map(
        df_filtro,
        lat="LATITUDE",
        lon="LONGITUDE",
        color="CARTEIRA",
        color_discrete_map={
            "CARTEIRA ATIVA": "#1565C0",
            "FORA CARTEIRA ATIVA": "#F3D581"
        },
        hover_name="CIDADE",
        hover_data={
            "REGIÃO": True,
            "CARTEIRA": True,
            "LATITUDE": False,
            "LONGITUDE": False
        },
        zoom=6.5,
        height=700
    )

    fig.update_traces(
        marker=dict(
            size=16,
            opacity=0.85
        )
    )




# ==========================
# MODO NOME
# ==========================

else:

    fig = px.scatter_map(
        df_filtro,
        lat="LATITUDE",
        lon="LONGITUDE",
        color="CARTEIRA",
        color_discrete_map={
            "CARTEIRA ATIVA": "#B9D8FC",
            "FORA CARTEIRA ATIVA": "#FCE4A4"
        },
        hover_name="CIDADE",
        hover_data={
            "REGIÃO": True,
            "CARTEIRA": True,
            "LATITUDE": False,
            "LONGITUDE": False
        },
        zoom=6.5,
        height=700
    )

    fig.update_traces(
    marker=dict(
        size=0.1,
        opacity=0
    ),
    text=df_filtro["CIDADE"],
    mode="text+markers",
    textposition="top center",
    textfont=dict(
        size=14,
        color="black"
    )
)


fig.update_layout(mapbox_style="carto-positron")




# ==========================================
# CONTROLE BR-116
# ==========================================

mostrar_br116 = st.radio(
    "🛣️ BR-116",
    ["OCULTAR", "EXIBIR"],
    horizontal=True
)
# ==========================================
# GEOJSON
# ==========================================



@st.cache_data
def carregar_br116():
    with open("br116_sc.geojson", "r", encoding="utf-8") as f:
        return json.load(f)

# ==========================================
# SIMPLIFICAÇÃO (PERFORMANCE)
# ==========================================

def simplificar_coords(coords, passo=3):
    return coords[::passo]

# ==========================================
# DESENHAR BR-116
# ==========================================

if mostrar_br116 == "EXIBIR":

    geojson_br116 = carregar_br116()

    lons_all = []
    lats_all = []

    for feature in geojson_br116["features"]:

        geometry = feature["geometry"]

        if geometry["type"] == "LineString":

            coords = simplificar_coords(
                geometry["coordinates"],
                passo=3
            )

            lons_all.extend([pt[0] for pt in coords])
            lons_all.append(None)

            lats_all.extend([pt[1] for pt in coords])
            lats_all.append(None)

        elif geometry["type"] == "MultiLineString":

            for linha in geometry["coordinates"]:

                linha = simplificar_coords(
                    linha,
                    passo=3
                )

                lons_all.extend([pt[0] for pt in linha])
                lons_all.append(None)

                lats_all.extend([pt[1] for pt in linha])
                lats_all.append(None)

    fig.add_scattermap(
        lon=lons_all,
        lat=lats_all,
        mode="lines",
        line=dict(
            width=4,
            color="#FFA000"
        ),
        name="BR-116",
        hoverinfo="skip",
        showlegend=True
    )







# ==========================================
# CONTROLE BR-101
# ==========================================

mostrar_br101 = st.radio(
    "🛣️ BR-101",
    ["OCULTAR", "EXIBIR"],
    horizontal=True
)
# ==========================================
# GEOJSON
# ==========================================



@st.cache_data
def carregar_br101():
    with open("br101_sc.geojson", "r", encoding="utf-8") as f:
        return json.load(f)

# ==========================================
# SIMPLIFICAÇÃO (PERFORMANCE)
# ==========================================

def simplificar_coords(coords, passo=3):
    return coords[::passo]

# ==========================================
# DESENHAR BR-101
# ==========================================

if mostrar_br101 == "EXIBIR":

    geojson_br101 = carregar_br101()

    lons_all = []
    lats_all = []

    for feature in geojson_br101["features"]:

        geometry = feature["geometry"]

        if geometry["type"] == "LineString":

            coords = simplificar_coords(
                geometry["coordinates"],
                passo=3
            )

            lons_all.extend([pt[0] for pt in coords])
            lons_all.append(None)

            lats_all.extend([pt[1] for pt in coords])
            lats_all.append(None)

        elif geometry["type"] == "MultiLineString":

            for linha in geometry["coordinates"]:

                linha = simplificar_coords(
                    linha,
                    passo=3
                )

                lons_all.extend([pt[0] for pt in linha])
                lons_all.append(None)

                lats_all.extend([pt[1] for pt in linha])
                lats_all.append(None)

    fig.add_scattermap(
        lon=lons_all,
        lat=lats_all,
        mode="lines",
        line=dict(
            width=4,
            color="#0084FF"
        ),
        name="BR-101",
        hoverinfo="skip",
        showlegend=True
    )




# ==========================================
# ZOOM AUTOMÁTICO
# ==========================================

if len(df_filtro) == 1:

    fig.update_layout(
        map=dict(
            center=dict(
                lat=float(df_filtro.iloc[0]["LATITUDE"]),
                lon=float(df_filtro.iloc[0]["LONGITUDE"])
            ),
            zoom=11
        )
    )

elif len(df_filtro) <= 10:

    fig.update_layout(
        map=dict(
            center=dict(
                lat=float(df_filtro["LATITUDE"].mean()),
                lon=float(df_filtro["LONGITUDE"].mean())
            ),
            zoom=8
        )
    )

else:

    fig.update_layout(
        map=dict(
            center=dict(
                lat=float(df_filtro["LATITUDE"].mean()),
                lon=float(df_filtro["LONGITUDE"].mean())
            ),
            zoom=6
        )
    )




# ==========================================
# DESTAQUE DA CIDADE PESQUISADA
# ==========================================

if cidade and len(df_filtro) > 0 and modo_mapa == "PONTO":

    fig.add_scattermapbox(
        lat=df_filtro["LATITUDE"],
        lon=df_filtro["LONGITUDE"],
        mode="markers",
        marker=dict(
            size=28,
            color="#33FF00",
            opacity=1
        ),
        name="Cidade Selecionada"
    ) 


# ==========================================
# TAMANHO DOS MARCADORES
# ==========================================

fig.update_traces(
    marker=dict(
        size=16,
        opacity=0.85
    )
)

st.plotly_chart(
    fig,
    width="stretch"
)



# ==========================================
# TABELA
# ==========================================

st.subheader("Dados")

st.dataframe(
    df_filtro,
    use_container_width=True,
    hide_index=True
)