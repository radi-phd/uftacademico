"""TEMA DOS GRÁFICOS PLOTLY · layout padrão e gráfico de barras com destaque."""

import plotly.graph_objects as go

from src.config import COR_EVASAO, COR_EVASAO_CLARA, COR_TEXTO

# Layout padrão aplicado a todas as figuras: fig.update_layout(**LAYOUT_BASE)
LAYOUT_BASE = dict(
    paper_bgcolor="white",
    plot_bgcolor="white",
    font=dict(family="Inter", color=COR_TEXTO),
    margin=dict(t=30, b=20, l=10, r=10)
)


def figura_barras_destaque(
    rotulos, valores, percentuais=None, horizontal=False,
    altura=340, titulo_x="", titulo_y="Evasões", fora_do_destaque=(),
):
    """
    Barras de evasão: a maior em COR_EVASAO e as demais em COR_EVASAO_CLARA,
    para o pico saltar aos olhos. `percentuais` aparece no hover.
    Em `horizontal=True` a primeira categoria fica no topo.
    `fora_do_destaque`: rótulos que nunca são o pico (ex.: "13º ou mais",
    que soma vários períodos).
    """
    rotulos, valores = list(rotulos), [int(v) for v in valores]
    maximo = max(valores) if valores else 0
    disputam = [v for r, v in zip(rotulos, valores) if r not in fora_do_destaque]
    pico = max(disputam) if disputam else maximo
    cores = [
        COR_EVASAO if v == pico and v > 0 and r not in fora_do_destaque else COR_EVASAO_CLARA
        for r, v in zip(rotulos, valores)
    ]
    detalhe = list(percentuais) if percentuais is not None else [0.0] * len(valores)
    x, y = (valores, rotulos) if horizontal else (rotulos, valores)

    fig = go.Figure(go.Bar(
        x=x, y=y, orientation="h" if horizontal else "v",
        marker_color=cores, text=[f"{v:,}" for v in valores],
        textposition="outside", cliponaxis=False, customdata=detalhe,
        hovertemplate=(
            "%{y}<br>" if horizontal else "%{x}<br>"
        ) + ("%{x:,}" if horizontal else "%{y:,}") + " evasões (%{customdata:.1f}%)<extra></extra>",
    ))
    fig.update_layout(**LAYOUT_BASE, height=altura, showlegend=False)
    folga = [0, maximo * 1.18 if maximo else 1]
    if horizontal:
        fig.update_xaxes(range=folga, title=titulo_y)
        fig.update_yaxes(autorange="reversed", title=titulo_x, type="category")
    else:
        fig.update_yaxes(range=folga, title=titulo_y)
        fig.update_xaxes(title=titulo_x, type="category")
    return fig
