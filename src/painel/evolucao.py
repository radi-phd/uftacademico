"""PAINEL · evolução dos índices por ano de ingresso."""

import plotly.graph_objects as go
import streamlit as st

from src.config import (
    ANO_TRANSICAO_UFNT, CAMPI_UFNT, COR_EVASAO, COR_RETENCAO, COR_SUCESSO,
    COR_TEXTO_LEVE, LIMIAR_TURMA_EM_ANDAMENTO,
)
from src.ui.componentes import chart_container, secao
from src.ui.tema import LAYOUT_BASE


def render_evolucao(por_ano, campi_no_filtro, anos) -> None:
    """`por_ano`: contar_por(df, ["ANO_INGRESSO"]). `campi_no_filtro`: campi considerados."""
    secao(":material/trending_up: Evolução Temporal dos Índices por Ano de Ingresso")

    df_evolucao = por_ano.assign(
        MATRICULADOS=lambda d: ((d["ATIVOS"] + d["RETIDOS"]) / d["TOTAL"] * 100).round(1)
    )
    detalhe = df_evolucao[["TOTAL", "MATRICULADOS"]].to_numpy()

    fig_evolucao = go.Figure()

    # Faixa cinza nas turmas em que muitos alunos ainda estão matriculados.
    # Nelas o sucesso e a evasão ainda vão subir: não compare com turmas antigas.
    em_andamento = df_evolucao.loc[
        df_evolucao["MATRICULADOS"] >= LIMIAR_TURMA_EM_ANDAMENTO, "ANO_INGRESSO"
    ]
    for ano in em_andamento:
        fig_evolucao.add_vrect(
            x0=ano - 0.5, x1=ano + 0.5, fillcolor=COR_TEXTO_LEVE,
            opacity=0.12, line_width=0, layer="below",
        )
    if len(em_andamento):
        fig_evolucao.add_annotation(
            x=em_andamento.max(), y=1.0, yref="paper", yanchor="bottom",
            text="Turmas em andamento", showarrow=False, xanchor="right",
            font=dict(size=11, color=COR_TEXTO_LEVE),
        )

    for coluna, nome, cor, traco in [
        ("TAXA_SUCESSO", "Taxa de Sucesso", COR_SUCESSO, None),
        ("IDX_EVASAO", "Índice de Evasão", COR_EVASAO, None),
        ("IDX_RETENCAO", "Índice de Retenção", COR_RETENCAO, "dot"),
    ]:
        fig_evolucao.add_trace(go.Scatter(
            x=df_evolucao["ANO_INGRESSO"], y=df_evolucao[coluna],
            mode="lines+markers", name=nome,
            line=dict(color=cor, width=2.5, dash=traco),
            marker=dict(size=6),
            customdata=detalhe,
            hovertemplate=(
                f"{nome}: %{{y:.1f}}%<br>Turma de %{{x}}: %{{customdata[0]:,}} alunos, "
                "%{customdata[1]}% ainda matriculados<extra></extra>"
            ),
        ))
    fig_evolucao.update_layout(
        **LAYOUT_BASE,
        height=380,
        yaxis_title="(%)",
        xaxis_title="Ano de Ingresso",
        legend=dict(orientation="h", y=1.12),
        hovermode="x unified",
    )
    # Marca a transição para a UFNT quando Araguaína/Tocantinópolis estão no filtro.
    if set(campi_no_filtro) & CAMPI_UFNT and anos[0] <= ANO_TRANSICAO_UFNT <= anos[1]:
        fig_evolucao.add_vline(
            x=ANO_TRANSICAO_UFNT,
            line_dash="dash",
            line_color=COR_TEXTO_LEVE,
            annotation_text=f"Transição UFNT ({ANO_TRANSICAO_UFNT})",
            annotation_position="top left",
            annotation_font=dict(size=11, color=COR_TEXTO_LEVE),
        )
    chart_container(fig_evolucao)
    if len(em_andamento):
        st.caption(
            f"Faixa cinza: turmas com {LIMIAR_TURMA_EM_ANDAMENTO}% ou mais dos alunos ainda matriculados. "
            "Os índices delas ainda vão mudar; compare turmas antigas com antigas."
        )
