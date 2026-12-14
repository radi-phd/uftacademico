"""PAINEL · perfil dos alunos evadidos (turno)."""

import streamlit as st

from src.ui.componentes import chart_container, secao
from src.ui.tema import figura_barras_destaque


def render_perfil_evadidos(dados, origem) -> None:
    """`dados`, `origem`: resultado de src.dados.analises.evasao_por_turno."""
    secao(":material/groups: Perfil dos Evadidos · por turno")

    if dados["EVASOES"].sum() == 0:
        st.info("Não há evasões no filtro atual.")
        return

    chart_container(figura_barras_destaque(
        dados["TURNO"], dados["EVASOES"], dados["PERCENTUAL"], titulo_x="Turno",
        altura=max(300, 80 + 48 * len(dados)),
    ))
    if origem == "código do curso":
        st.caption(
            "Turno deduzido da letra do código do curso (M, V, N, I), pois a base não tem "
            "coluna de turno. “Não identificado” = código fora desse padrão."
        )
    else:
        st.caption(
            f"Turno lido da {origem} do relatório. "
            "“Não identificado” = turno em branco no relatório."
        )
