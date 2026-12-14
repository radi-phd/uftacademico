"""PAINEL · formas de evasão (desistência, cancelamento, transferência…)."""

import streamlit as st

from src.ui.componentes import chart_container, secao
from src.ui.tema import figura_barras_destaque


def render_formas_evasao(dados, agrupadas) -> None:
    """`dados`, `agrupadas`: resultado de src.dados.analises.evasao_por_forma."""
    secao(":material/trending_down: Formas de Evasão · qual é a principal?")

    if dados.empty:
        st.info("Não há evasões no filtro atual.")
        return

    chart_container(figura_barras_destaque(
        dados["FORMA"], dados["EVASOES"], dados["PERCENTUAL"],
        horizontal=True, altura=max(300, 48 * len(dados) + 80), titulo_y="Evasões",
    ))
    if agrupadas:
        st.caption("Em “Outros”: " + ", ".join(agrupadas) + ".")
