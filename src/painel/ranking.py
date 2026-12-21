"""PAINEL · rankings de cursos (evasão e sucesso)."""

import streamlit as st

from src.config import MIN_ALUNOS_RANKING
from src.ui.componentes import secao


def _top10(tab_ranking, coluna_pct, coluna_qtd, rotulo_qtd, rotulo_pct):
    """Os 10 maiores por `coluna_pct`. O código vai junto do nome ("Curso (código)")."""
    top = tab_ranking.nlargest(10, coluna_pct)
    return top.assign(
        Curso=top["CURSO"] + " (" + top["COD_CURSO"] + ")"
    )[["Curso", "TOTAL", coluna_qtd, coluna_pct]].rename(columns={
        "TOTAL": "Total", coluna_qtd: rotulo_qtd, coluna_pct: rotulo_pct,
    })


def _colunas(rotulo_pct):
    """Percentual com barra de 0 a 100% dentro da célula."""
    return {
        "Curso": st.column_config.TextColumn(width="medium"),
        rotulo_pct: st.column_config.ProgressColumn(
            rotulo_pct, min_value=0, max_value=100, format="%.1f%%"),
    }


def render_ranking(tab_ranking) -> None:
    secao(":material/list_alt: Top Cursos — Evasão vs. Sucesso")
    st.caption(f"Só entram cursos com pelo menos {MIN_ALUNOS_RANKING} alunos no filtro.")

    c_top1, c_top2 = st.columns(2)

    with c_top1:
        secao(":material/arrow_upward: Maiores Índices de Evasão")
        st.dataframe(
            _top10(tab_ranking, "IDX_EVASAO", "EVADIDOS", "Evadidos", "Evasão (%)"),
            width="stretch", hide_index=True, column_config=_colunas("Evasão (%)"),
        )

    with c_top2:
        secao(":material/arrow_upward: Maiores Taxas de Sucesso")
        st.dataframe(
            _top10(tab_ranking, "TAXA_SUCESSO", "FORMADOS", "Formados", "Sucesso (%)"),
            width="stretch", hide_index=True, column_config=_colunas("Sucesso (%)"),
        )
