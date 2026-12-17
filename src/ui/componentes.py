"""COMPONENTES VISUAIS REUTILIZÁVEIS (cartões, seções, caixas de texto)."""

from html import escape
import re

import streamlit as st

from src.config import COR_BORDA, COR_DESTAQUE, COR_PRIMARIA, COR_TEXTO_LEVE

PLOTLY_CONFIG = {"displaylogo": False}


def materializar_icones(conteudo: str) -> str:
    """Converte :material/nome: em ícones vetoriais pretos do Google Fonts."""
    return re.sub(
        r":material/([a-z_]+):",
        r'<span class="material-symbols-outlined uft-material-icon" aria-hidden="true">\1</span>',
        conteudo,
    )


def chart_container(fig):
    """
    Gráfico dentro de um cartão com borda (container nativo do Streamlit,
    para não sobrar um cartão branco vazio acima de cada gráfico).
    """
    with st.container(border=True):
        st.plotly_chart(fig, width="stretch", config=PLOTLY_CONFIG)


def secao(titulo):
    st.markdown(
        f"""
<div style="
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: {COR_PRIMARIA};
    padding-bottom: 6px;
    border-bottom: 2px solid {COR_DESTAQUE};
    margin-bottom: 14px;
">
{materializar_icones(titulo)}
</div>
""",
        unsafe_allow_html=True
    )


def comparacao_uft(valor, referencia, maior_e_melhor) -> str:
    """
    Linha "▲ 2.3 p.p. vs UFT (35.0%)" para os cartões do topo.
    Verde quando o filtro está melhor que a UFT no mesmo período, vermelho
    quando está pior (para evasão e retenção, menor é melhor).
    """
    diferenca = round(valor - referencia, 1)
    if diferenca == 0:
        return f'<div class="kpi-comparacao">= UFT ({referencia}%)</div>'
    melhor = (diferenca > 0) == maior_e_melhor
    seta = ":material/arrow_upward:" if diferenca > 0 else ":material/arrow_downward:"
    return (
        f'<div class="kpi-comparacao"><span class="{"melhor" if melhor else "pior"}">'
        f'{seta} {abs(diferenca)} p.p.</span> vs UFT ({referencia}%)</div>'
    )


def kpi_card(icone, valor, label, cor, subtitulo="", ajuda="", comparacao=""):
    """
    Cartão de indicador.
    `ajuda`: texto explicativo exibido ao passar o mouse (marcado com :material/info:).
    Linhas do texto de ajuda podem ser separadas por "\\n".
    `comparacao`: HTML de comparacao_uft(), exibido abaixo do subtítulo.
    """
    sub = (
        f'<div style="font-size:0.65rem;color:{COR_TEXTO_LEVE};margin-top:2px;">{subtitulo}</div>'
        if subtitulo else ""
    ) + comparacao
    dica = ""
    marca = ""
    if ajuda:
        ajuda_sem_atalhos = re.sub(r":material/[a-z_]+:", "", ajuda)
        dica = ' title="' + "&#10;".join(escape(l, quote=True) for l in ajuda_sem_atalhos.split("\n")) + '"'
        marca = ' <span style="opacity:0.55;">:material/info:</span>'
    return materializar_icones(
        f'<div{dica} style="background:linear-gradient(145deg,#FFFFFF 0%,#F5F8FB 100%);'
        f'border:1px solid {COR_BORDA};border-radius:14px;'
        f'padding:16px 14px;flex:1;min-width:125px;position:relative;{"cursor:help;" if ajuda else ""}">'
        f'<div style="position:absolute;top:0;left:0;right:0;height:4px;background:{cor};'
        f'border-radius:14px 14px 0 0;"></div>'
        f'<div style="font-size:1.4rem;">{icone}</div>'
        f'<div style="font-family:\'Plus Jakarta Sans\',sans-serif;font-size:1.9rem;font-weight:800;color:{COR_PRIMARIA};">{valor}</div>'
        f'<div style="font-size:0.68rem;font-weight:700;letter-spacing:0.07em;text-transform:uppercase;'
        f'color:{COR_TEXTO_LEVE};">{label}{marca}</div>'
        f'{sub}</div>'
    )


def caixa_explicativa(html: str) -> None:
    """Caixa branca de texto explicativo (HTML em uma linha, sem indentação)."""
    st.markdown(
        f'<div class="explica">{materializar_icones(html)}</div>',
        unsafe_allow_html=True,
    )
