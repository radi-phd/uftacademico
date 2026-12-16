"""Aba comparativa de vagas ofertadas e inscritos por processo seletivo."""

from pathlib import Path
import re
import unicodedata

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.config import (
    COR_ACENTO, COR_PRIMARIA, COR_SECUNDARIA, RAIZ_PROJETO,
)

CAMINHO_QUADRO = Path(RAIZ_PROJETO) / "data" / "Quadro_de_Vagas_UFT.xlsx"
PROCESSOS = {
    "VESTIBULAR": ("Vestibular Tradicional", "Vestibular"),
    "SISU": ("SISU", "SISU"),
    "PSEXATO": ("PS Exato", "PS Exato"),
}


@st.cache_data(show_spinner="Carregando o quadro de vagas…")
def _carregar_dados(caminho: str, mtime: float) -> pd.DataFrame:
    """Lê as duas fontes sem combinar totais de vestibular com cotas."""
    vestibular = pd.read_excel(caminho, sheet_name="Quadro de Vagas VESTIBULAR")
    vestibular = vestibular.rename(columns={
        "INSCRITOS TOTAL": "INSCRITOS",
        "VAGA OFERTADAS": "VAGAS",
    })
    vestibular["PROCESSO SELETIVO"] = "VESTIBULAR"

    demais = pd.read_excel(caminho, sheet_name="Quadro de Vagas")
    demais = demais.rename(columns={
        "VAGA OFERTADAS": "VAGAS",
    })
    dados = pd.concat([
        vestibular[["ANO", "SEMESTRE", "PROCESSO SELETIVO", "CAMPUS", "CURSO", "VAGAS", "INSCRITOS"]],
        demais[["ANO", "SEMESTRE", "PROCESSO SELETIVO", "CAMPUS", "CURSO", "VAGAS", "INSCRITOS"]],
    ], ignore_index=True)

    for coluna in ("ANO", "SEMESTRE", "VAGAS", "INSCRITOS"):
        dados[coluna] = pd.to_numeric(dados[coluna], errors="coerce")
    dados = dados.dropna(subset=["ANO", "SEMESTRE", "VAGAS", "INSCRITOS"])
    dados["ANO"] = dados["ANO"].astype(int)
    dados["SEMESTRE"] = dados["SEMESTRE"].astype(int)
    dados["PROCESSO SELETIVO"] = dados["PROCESSO SELETIVO"].astype(str).str.strip().str.upper()
    return dados


def _serie_semestres(dados: pd.DataFrame, processo: str) -> pd.DataFrame:
    recorte = dados.loc[dados["PROCESSO SELETIVO"] == processo].copy()
    # Os inscritos históricos dessas modalidades não são completos antes destes marcos.
    if processo == "SISU":
        recorte = recorte.loc[(recorte["ANO"] > 2025) | ((recorte["ANO"] == 2025) & (recorte["SEMESTRE"] >= 1))]
    elif processo == "PSEXATO":
        recorte = recorte.loc[(recorte["ANO"] > 2025) | ((recorte["ANO"] == 2025) & (recorte["SEMESTRE"] >= 2))]

    if recorte.empty:
        return pd.DataFrame(columns=["SEMESTRE_LABEL", "VAGAS", "INSCRITOS"])
    resumo = (recorte.groupby(["ANO", "SEMESTRE"], as_index=False, sort=True)
              [["VAGAS", "INSCRITOS"]].sum())
    resumo["SEMESTRE_LABEL"] = resumo.apply(
        lambda linha: f"{int(linha.ANO)}.{int(linha.SEMESTRE)}", axis=1
    )
    return resumo


def _grafico(resumo: pd.DataFrame, titulo: str) -> go.Figure:
    figura = go.Figure()
    figura.add_trace(go.Scatter(
        x=resumo["SEMESTRE_LABEL"], y=resumo["VAGAS"], name="Vagas ofertadas",
        mode="lines+markers", line={"color": COR_SECUNDARIA, "width": 3},
        marker={"size": 8}, hovertemplate="%{x}<br>Vagas: %{y:,.0f}<extra></extra>",
    ))
    figura.add_trace(go.Scatter(
        x=resumo["SEMESTRE_LABEL"], y=resumo["INSCRITOS"], name="Inscritos",
        mode="lines+markers", line={"color": COR_ACENTO, "width": 3},
        marker={"size": 8}, hovertemplate="%{x}<br>Inscritos: %{y:,.0f}<extra></extra>",
    ))
    figura.update_layout(
        title={"text": titulo, "x": 0.02, "xanchor": "left"},
        xaxis_title="Semestre", yaxis_title="Quantidade",
        hovermode="x unified", template="plotly_white", height=390,
        margin={"l": 20, "r": 20, "t": 60, "b": 25},
        legend={"orientation": "h", "y": 1.12, "x": 0},
        font={"family": "Inter, sans-serif", "color": COR_PRIMARIA},
    )
    figura.update_xaxes(type="category", showgrid=False)
    figura.update_yaxes(rangemode="tozero", gridcolor="#E2E8F0", separatethousands=True)
    return figura


def _normalizar_rotulo(valor: str) -> str:
    texto = unicodedata.normalize("NFKD", str(valor)).encode("ascii", "ignore").decode("ascii")
    texto = texto.casefold().strip()
    texto = re.sub(r"^(curso de|abi)\s+", "", texto)
    return re.sub(r"[^a-z0-9]+", " ", texto).strip()


def _aplicar_filtros(dados: pd.DataFrame, filtros, base) -> pd.DataFrame:
    """Aplica campus e curso simultaneamente ao quadro, sem afetar os cálculos do painel."""
    recorte = dados
    if filtros.campi:
        campi_sel = {_normalizar_rotulo(campi) for campi in filtros.campi}
        recorte = recorte.loc[
            recorte["CAMPUS"].map(_normalizar_rotulo).isin(campi_sel)
        ]

    if filtros.cursos:
        catalogo = base.cursos.set_index("COD_CURSO")["CURSO"]
        nomes = [catalogo.get(codigo, codigo) for codigo in filtros.cursos]
        chaves = [_normalizar_rotulo(nome) for nome in nomes]
        chaves = [chave for chave in chaves if chave]

        def corresponde(nome_planilha: str) -> bool:
            nome = _normalizar_rotulo(nome_planilha)
            return any(
                nome == chave or nome.startswith(chave + " ") or chave.startswith(nome + " ")
                for chave in chaves
            )

        recorte = recorte.loc[recorte["CURSO"].map(corresponde)]
    return recorte


def render_quadro_vagas(filtros, base) -> None:
    """Desenha as séries independentes de cada processo seletivo."""
    st.markdown("### Vagas ofertadas e inscritos por semestre")
    st.info("Dados coletados entre 2016 e 2026.", icon=":material/info:")
    st.caption(
        "Valores agregados por modalidade conforme os filtros selecionados. "
        "Semestres sem registro na fonte não são exibidos."
    )
    if not CAMINHO_QUADRO.is_file():
        st.error(f"Planilha do quadro de vagas não encontrada: {CAMINHO_QUADRO}")
        return

    try:
        dados = _carregar_dados(str(CAMINHO_QUADRO), CAMINHO_QUADRO.stat().st_mtime)
    except Exception as erro:
        st.error(f"Não foi possível ler a planilha do quadro de vagas: {erro}")
        return

    dados = _aplicar_filtros(dados, filtros, base)
    if filtros.campi or filtros.cursos:
        partes = []
        if filtros.campi:
            partes.append("campus: " + ", ".join(filtros.campi))
        if filtros.cursos:
            partes.append(f"curso(s): {len(filtros.cursos)} selecionado(s)")
        st.caption("Filtro aplicado — " + "; ".join(partes) + ".")

    for codigo, (titulo, _) in PROCESSOS.items():
        resumo = _serie_semestres(dados, codigo)
        if resumo.empty:
            st.info(f"Ainda não há dados de {titulo} disponíveis na planilha.")
            continue
        with st.container(border=True):
            st.plotly_chart(_grafico(resumo, titulo), use_container_width=True)

    st.caption(
        "Fonte: Quadro_de_Vagas_UFT.xlsx. Vestibular usa a coluna “INSCRITOS TOTAL”; "
        "SISU e PS Exato usam “INSCRITOS” da aba geral. SISU exibido desde 2025.1 "
        "e PS Exato desde 2025.2."
    )
