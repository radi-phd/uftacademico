"""PAINEL · mapa de calor de evasão por campus × curso."""

import numpy as np
import pandas as pd
import plotly.express as px

from src.rotulos import rotulo_campus
from src.ui.componentes import chart_container, secao
from src.ui.tema import LAYOUT_BASE


def render_heatmap(indicadores) -> None:
    secao(":material/grid_view: Mapa de Calor · Evasão por Campus e Curso")

    # Taxa correta: soma dos evadidos ÷ soma dos alunos do curso no campus
    # (e não a média das taxas anuais). Onde o curso não existe no campus,
    # a célula fica cinza-claro com "–" (e não 0, como se houvesse curso
    # sem evasão).
    heat = (
        indicadores
        .assign(CAMPUS=indicadores["CAMPUS"].map(rotulo_campus))
        .groupby(["CAMPUS", "CURSO"])[["EVADIDOS", "TOTAL", "MIGRADOS"]]
        .sum()
        .reset_index()
    )
    heat["IDX_EVASAO"] = (heat["EVADIDOS"] / heat["TOTAL"] * 100).round(1)
    pivot_evasao = heat.pivot(index="CURSO", columns="CAMPUS", values="IDX_EVASAO")
    # Informações extras para o hover: total de alunos e migrados para a UFNT.
    extras_heat = [
        heat.pivot(index="CURSO", columns="CAMPUS", values=col)
        .reindex_like(pivot_evasao)
        .map(lambda v: "–" if pd.isna(v) else f"{int(v):,}")
        .to_numpy()
        for col in ["TOTAL", "MIGRADOS"]
    ]

    texto_heat = pivot_evasao.map(lambda v: "–" if pd.isna(v) else f"{v:g}")

    fig_heat = px.imshow(
        pivot_evasao.fillna(0),          # célula sem curso pinta com a cor de fundo
        aspect="auto",
        color_continuous_scale=[
            [0,   "#EEF2F8"],
            [0.3, "#F7C5BE"],
            [0.7, "#E07070"],
            [1,   "#C0392B"]
        ],
        height=max(400, len(pivot_evasao) * 22),
        labels=dict(x="Campus", y="CURSO", color="Evasão (%)")
    )
    fig_heat.update_traces(
        text=texto_heat.to_numpy(),
        texttemplate="%{text}",
        customdata=np.dstack(extras_heat),
        hovertemplate=(
            "Campus: %{x}<br>Curso: %{y}<br>Evasão (%): %{text}"
            "<br>Alunos: %{customdata[0]} · Migrados UFNT: %{customdata[1]}<extra></extra>"
        ),
    )
    fig_heat.update_layout(**LAYOUT_BASE)
    fig_heat.update_xaxes(showgrid=False)
    fig_heat.update_yaxes(showgrid=False, automargin=True)   # nomes inteiros
    chart_container(fig_heat)
