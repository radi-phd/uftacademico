"""LAYOUT GERAL · página, marca, cabeçalho, resumo dos filtros e rodapé."""

from html import escape

import streamlit as st

from src.config import (
    CAMINHO_LOGO, COR_ACENTO, COR_PRIMARIA, COR_SECUNDARIA, TITULO_PAGINA,
)
from src.ui.componentes import materializar_icones
from src.ui.logo import LOGO_B64, selo_logo


def configurar_pagina() -> None:
    """Deve ser o PRIMEIRO comando Streamlit executado pelo app."""
    st.set_page_config(
        page_title=TITULO_PAGINA,
        page_icon=CAMINHO_LOGO if LOGO_B64 else ":material/analytics:",
        layout="wide",
        initial_sidebar_state="expanded"
    )


def marca_sidebar() -> None:
    """Logo e título no topo da barra lateral."""
    st.sidebar.markdown(
        '<div style="padding:0.8rem 0 0.6rem;display:flex;align-items:center;gap:12px;">'
        + selo_logo(46)
        + '<div><div style="font-family:\'Plus Jakarta Sans\',sans-serif;font-size:1.05rem;font-weight:800;letter-spacing:.02em;">UFT · Indicadores</div>'
        '<div style="font-size:0.75rem;opacity:0.7;margin-top:0.2rem;">Evasão · Retenção · Sucesso</div></div>'
        '</div>',
        unsafe_allow_html=True
    )


def cabecalho() -> None:
    """Faixa azul com o título do painel."""
    st.markdown(
        f"""
<div style="
    background: linear-gradient(135deg, {COR_PRIMARIA} 0%, {COR_SECUNDARIA} 60%, {COR_ACENTO} 100%);
    border-radius: 12px;
    padding: 26px 32px;
    margin-bottom: 22px;
    display: flex;
    align-items: center;
    gap: 20px;
    box-shadow: 0 4px 16px rgba(15,23,42,.12);
">
{selo_logo(78)}
<div style="flex: 1;">
    <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:1.5rem;font-weight:800;letter-spacing:-.02em;color:white;">
        Indicadores Acadêmicos - PROGRAD
    </div>
    <div style="font-size:0.88rem;color:rgba(255,255,255,0.72);margin-top:4px;">
        Universidade Federal do Tocantins · Evasão · Retenção · Sucesso
    </div>
</div>
</div>
""",
        unsafe_allow_html=True
    )


def resumo_filtros(filtros, base) -> None:
    """Chips com os filtros ativos: o usuário vê o que está olhando sem abrir a barra."""
    if not filtros.campi:
        txt_campus = "Todos os campi"
    elif len(filtros.campi) <= 3:
        txt_campus = ", ".join(filtros.campi)
    else:
        txt_campus = f"{len(filtros.campi)} campi"
    if not filtros.cursos:
        txt_curso = "Todos os cursos"
    elif len(filtros.cursos) == 1:
        txt_curso = base.nome_curso(filtros.cursos[0])
    else:
        txt_curso = f"{len(filtros.cursos)} cursos"
    resumo = (
        '<div class="resumo-filtros">Mostrando:'
        f'<span class="chip">:material/location_on: {escape(txt_campus)}</span>'
        f'<span class="chip">:material/list_alt: {escape(txt_curso)}</span>'
        f'<span class="chip">:material/calendar_month: {filtros.anos[0]}–{filtros.anos[1]}</span>'
        f'<span class="chip">:material/schedule: tolerância {filtros.tolerancia} ano(s)</span></div>'
    )
    st.markdown(materializar_icones(resumo), unsafe_allow_html=True)


def rodape(referencia: tuple) -> None:
    """Autoria institucional e fonte dos dados (definições: aba :material/menu_book:)."""
    ano_ref, sem_ref = referencia
    st.markdown(
        '<div class="rodape">'
        '<div class="rodape-autoria">'
        'Elaborado pela <b>Coordenação de Avaliação e Educação (CAE)</b><br>'
        'Pró-Reitoria de Graduação (PROGRAD) · Universidade Federal do Tocantins</div>'
        f'<div class="rodape-fonte">Fonte: relatório 16.11.03a, com dados até {ano_ref}.{sem_ref} · '
        'Dados protegidos pela LGPD</div>'
        '</div>',
        unsafe_allow_html=True
    )
