"""PAINEL · comparativo entre campi."""

import plotly.express as px
import streamlit as st

from src.config import COR_EVASAO, COR_RETENCAO, COR_SUCESSO
from src.rotulos import rotulo_campus
from src.ui.componentes import chart_container, secao
from src.ui.tema import LAYOUT_BASE


def bar_campus(df_campus, col_y, titulo, cor):
    df_ord = df_campus.sort_values(col_y, ascending=True)
    fig = px.bar(
        df_ord, x=col_y, y="CAMPUS",
        orientation="h", text=col_y,
        height=300, color_discrete_sequence=[cor],
        hover_data={"TOTAL": ":,"}, labels={"TOTAL": "Alunos"},
    )
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
    fig.update_xaxes(range=[0, max(df_ord[col_y].max() * 1.25, 1)])   # espaço para o rótulo
    fig.update_layout(**LAYOUT_BASE, xaxis_title="%", yaxis_title="")
    fig.update_layout(title=dict(text=titulo, font=dict(size=13)))
    return fig


def render_comparativo_campus(por_campus) -> None:
    """`por_campus`: contar_por(df, ["CAMPUS"])."""
    secao(":material/location_on: Comparativo por Campus")

    df_campus = por_campus.assign(
        CAMPUS=lambda d: d["CAMPUS"].map(rotulo_campus)   # "Araguaína (UFNT 2023)"
    )

    c_camp1, c_camp2, c_camp3 = st.columns(3)

    with c_camp1:
        chart_container(bar_campus(df_campus, "TAXA_SUCESSO", "Taxa de Sucesso (%)", COR_SUCESSO))
    with c_camp2:
        chart_container(bar_campus(df_campus, "IDX_EVASAO", "Índice de Evasão (%)", COR_EVASAO))
    with c_camp3:
        chart_container(bar_campus(df_campus, "IDX_RETENCAO", "Índice de Retenção (%)", COR_RETENCAO))
