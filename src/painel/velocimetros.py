"""PAINEL · velocímetros (gauge) dos três índices."""

import plotly.graph_objects as go
import streamlit as st

from src.config import COR_EVASAO, COR_RETENCAO, COR_SUCESSO
from src.ui.componentes import chart_container, secao
from src.ui.tema import LAYOUT_BASE


def gauge(valor, titulo, cor_bar, cor_steps):
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=valor,
            number={"suffix": "%"},
            title={"text": titulo, "font": {"size": 13}},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": cor_bar},
                "steps": [
                    {"range": [0, 33],  "color": cor_steps[0]},
                    {"range": [33, 66], "color": cor_steps[1]},
                    {"range": [66, 100], "color": cor_steps[2]},
                ],
            }
        )
    )
    fig.update_layout(**LAYOUT_BASE, height=230)
    return fig


def render_velocimetros(taxa_sucesso_geral, idx_evasao_geral, idx_retencao_geral) -> None:
    secao(":material/analytics: Visão Geral dos Índices")

    c_g1, c_g2, c_g3 = st.columns(3)

    with c_g1:
        chart_container(gauge(
            taxa_sucesso_geral, "Taxa de Sucesso", COR_SUCESSO,
            ["#EEF2F8", "#B8DFC8", "#1B7A4A"]
        ))

    with c_g2:
        chart_container(gauge(
            idx_evasao_geral, "Índice de Evasão", COR_EVASAO,
            ["#EEF2F8", "#F7C5BE", "#C0392B"]
        ))

    with c_g3:
        chart_container(gauge(
            idx_retencao_geral, "Índice de Retenção", COR_RETENCAO,
            ["#EEF2F8", "#FAE4C0", "#E07B00"]
        ))
