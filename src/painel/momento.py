"""PAINEL · momento da evasão (em qual período os alunos saem)."""

import plotly.graph_objects as go
import streamlit as st

from src.config import COR_PRIMARIA
from src.ui.componentes import chart_container, secao
from src.ui.tema import figura_barras_destaque


def render_momento_evasao(dados, info) -> None:
    """`dados`, `info`: resultado de src.dados.analises.evasao_por_periodo."""
    secao(":material/schedule: Momento da Evasão · em qual período os alunos mais saem?")

    if dados.empty:
        st.info("Não há evasões com data de saída no filtro atual.")
        return

    fig = figura_barras_destaque(
        dados["ROTULO"], dados["EVASOES"], dados["PERCENTUAL"],
        titulo_x="Período do curso (semestres desde o ingresso)",
        fora_do_destaque=[r for r in dados["ROTULO"] if str(r).endswith("ou mais")],
    )
    # Curva do acumulado (eixo da direita) — "até o Nº período, X% das
    # evasões já aconteceram".
    fig.add_trace(go.Scatter(
        x=list(dados["ROTULO"]), y=list(dados["ACUMULADO"]), yaxis="y2",
        mode="lines+markers", name="% acumulado",
        line=dict(color=COR_PRIMARIA, width=2), marker=dict(size=5),
        hovertemplate="Até o %{x}: %{y:.1f}% das evasões<extra></extra>",
    ))
    fig.update_layout(yaxis2=dict(
        overlaying="y", side="right", range=[0, 105], ticksuffix="%",
        showgrid=False, title="Acumulado",
    ))
    chart_container(fig)

    nota = (
        "Barras: evasões em cada período (o período com mais evasões em destaque; a última barra "
        "soma vários semestres e não entra nessa comparação). Linha: percentual acumulado. "
        "Período = semestres entre o ingresso e a saída, contando o semestre de entrada "
        "(quem sai no semestre em que entrou está no 1º período)."
    )
    if info.get("metade_ate"):
        nota += f" Metade das evasões ocorre até o {info['metade_ate']} período."
    excluidas = []
    if info["sem_data"]:
        excluidas.append(f"{info['sem_data']:,} sem ano de saída")
    if info["inconsistentes"]:
        excluidas.append(f"{info['inconsistentes']:,} com saída anterior ao ingresso")
    if excluidas:
        nota += " Ficaram de fora: " + " e ".join(excluidas) + "."
    st.caption(nota)
