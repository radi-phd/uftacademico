"""
ABA "PAINEL DE INDICADORES"

Cada seção da aba é um arquivo desta pasta com uma função render_*.
Todas recebem números já calculados (src.dados.resultados), nunca a base.
Para criar uma seção nova: calcule o que ela precisa em calcular_painel,
crie o arquivo aqui, importe-o abaixo e chame-o em render_painel().
"""

import streamlit as st

from src.dados.indicadores import filtrar_ranking
from src.painel.avisos import render_avisos
from src.painel.campus import render_comparativo_campus
from src.painel.dispersao import render_dispersao
from src.painel.evolucao import render_evolucao
from src.painel.formas import render_formas_evasao
from src.painel.heatmap import render_heatmap
from src.painel.kpis import render_kpis
from src.painel.momento import render_momento_evasao
from src.painel.perfil import render_perfil_evadidos
from src.painel.ranking import render_ranking
from src.painel.tabela import render_tabela
from src.painel.velocimetros import render_velocimetros


def render_painel(res, res_uft, filtros, campi_no_filtro, versao_arquivo) -> None:
    """
    Desenha todas as seções da aba Painel, de cima para baixo.
    `res`: ResultadosPainel do filtro. `res_uft`: UFT inteira no mesmo
    período (None quando o filtro já é a UFT inteira).
    """
    resumo = res.resumo
    render_kpis(resumo, filtros.tolerancia, res_uft.resumo if res_uft else None)
    render_avisos(res.insights)
    render_velocimetros(
        resumo.taxa_sucesso_geral,
        resumo.idx_evasao_geral,
        resumo.idx_retencao_geral,
    )
    render_evolucao(res.por_ano, campi_no_filtro, filtros.anos)
    render_comparativo_campus(res.por_campus)
    render_heatmap(res.indicadores)

    render_momento_evasao(res.periodo, res.periodo_info)
    col_forma, col_turno = st.columns(2)
    with col_forma:
        render_formas_evasao(res.formas, res.formas_agrupadas)
    with col_turno:
        render_perfil_evadidos(res.turno, res.turno_origem)

    tab_ranking = filtrar_ranking(res.por_curso)
    render_ranking(tab_ranking)
    render_dispersao(tab_ranking)

    render_tabela(res.indicadores, filtros, versao_arquivo)
