"""PAINEL · avisos inteligentes (resumo automático)."""

import streamlit as st

from src.ui.componentes import materializar_icones, secao


def render_avisos(insights) -> None:
    """Cartões com as conclusões automáticas do filtro atual."""
    secao(":material/info: Avisos Inteligentes")
    cartoes = "".join(
        f'<div class="insight"><div class="insight-icone">{i.icone}</div>'
        f'<div>{i.texto}</div></div>'
        for i in insights
    )
    st.markdown(
        materializar_icones(f'<div class="insights-wrapper">{cartoes}</div>'),
        unsafe_allow_html=True,
    )
    st.caption("Gerados automaticamente a partir do filtro atual da barra lateral.")
