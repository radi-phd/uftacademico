"""PAINEL · dispersão evasão × sucesso por curso."""

import plotly.express as px
import streamlit as st

from src.config import COR_DESTAQUE, COR_EVASAO, COR_SUCESSO, MIN_ALUNOS_RANKING
from src.ui.componentes import chart_container, secao
from src.ui.tema import LAYOUT_BASE


def render_dispersao(tab_ranking) -> None:
    secao(":material/scatter_plot: Dispersão: Evasão × Sucesso (por Curso)")

    if tab_ranking.empty:
        st.info(f"Nenhum curso do filtro tem pelo menos {MIN_ALUNOS_RANKING} alunos.")
        return

    fig_scatter = px.scatter(
        tab_ranking,                     # mínimo MIN_ALUNOS_RANKING alunos
        x="IDX_EVASAO",
        y="TAXA_SUCESSO",
        size="TOTAL",
        color="IDX_RETENCAO",
        hover_name="CURSO",
        hover_data={"COD_CURSO": True, "TOTAL": True, "IDX_RETENCAO": True},
        color_continuous_scale=[
            [0,   COR_SUCESSO],
            [0.5, COR_DESTAQUE],
            [1,   COR_EVASAO]
        ],
        labels={
            "IDX_EVASAO": "Índice de Evasão (%)",
            "TAXA_SUCESSO": "Taxa de Sucesso (%)",
            "IDX_RETENCAO": "Retenção (%)",
            "TOTAL": "Nº alunos",
            "COD_CURSO": "Código do Curso",
        },
        height=480,
    )
    fig_scatter.update_layout(**LAYOUT_BASE)
    chart_container(fig_scatter)
