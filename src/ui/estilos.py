"""
ESTILOS · CSS do painel.

As cores da paleta (src/config.py) ficam disponíveis no CSS como variáveis:
var(--cor-primaria), var(--cor-fundo), var(--cor-borda) ...
"""

import streamlit as st

from src.config import (
    COR_ACENTO, COR_ALERTA, COR_BORDA, COR_CARD, COR_DESTAQUE, COR_EVASAO,
    COR_FUNDO, COR_PRIMARIA, COR_RETENCAO, COR_SECUNDARIA, COR_SUCESSO,
    COR_TEXTO, COR_TEXTO_LEVE,
)

_VARIAVEIS_CSS = {
    "--cor-primaria": COR_PRIMARIA,
    "--cor-secundaria": COR_SECUNDARIA,
    "--cor-acento": COR_ACENTO,
    "--cor-destaque": COR_DESTAQUE,
    "--cor-fundo": COR_FUNDO,
    "--cor-card": COR_CARD,
    "--cor-borda": COR_BORDA,
    "--cor-texto": COR_TEXTO,
    "--cor-texto-leve": COR_TEXTO_LEVE,
    "--cor-alerta": COR_ALERTA,
    "--cor-sucesso": COR_SUCESSO,
    "--cor-evasao": COR_EVASAO,
    "--cor-retencao": COR_RETENCAO,
}

CSS_FONTES = '''
/* Fontes do painel. O @import precisa vir antes de qualquer outra regra. */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:FILL,opsz,wght@0,20..48,400&icon_names=account_balance,analytics,arrow_downward,arrow_upward,block,calculate,calendar_month,check,check_circle,close,description,download,error,filter_alt,grid_view,groups,info,label,list_alt,location_on,menu_book,remove,restart_alt,scatter_plot,schedule,school,search,settings,sync,sync_alt,trending_down,trending_up,tune,warning&display=block');
'''

CSS_BASE = '''
/* Estilo geral da página. */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: var(--cor-texto);
}
.stApp, .main { background-color: var(--cor-fundo); padding-top: 0.5rem; }
hr { border: none; border-top: 1px solid var(--cor-borda); margin: 20px 0; }

.material-symbols-outlined,
[data-testid="stIconMaterial"] {
    color: #000000 !important;
}

.uft-material-icon {
    font-family: 'Material Symbols Outlined' !important;
    font-size: 1.15em;
    font-style: normal;
    font-weight: 400;
    line-height: 1;
    letter-spacing: normal;
    text-transform: none;
    white-space: nowrap;
    direction: ltr;
    font-feature-settings: 'liga';
    font-variation-settings: 'FILL' 0, 'wght' 400, 'opsz' 22;
    vertical-align: -0.15em;
}

[data-testid="stIconMaterial"] {
    color: #000000 !important;
}

[data-testid="stSidebar"] .material-symbols-outlined,
[data-testid="stSidebar"] [data-testid="stIconMaterial"] {
    background: #FFFFFF !important;
    border-radius: 50%;
    color: #000000 !important;
    padding: 2px;
}
'''

CSS_SIDEBAR = '''
/* Barra lateral (campus em botões, busca de cursos, passos numerados) */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, var(--cor-primaria) 0%, var(--cor-secundaria) 100%);
    border-right: 1px solid rgba(255,255,255,.08);
}
/* Mantém os controles nativos de abrir/fechar, substituindo só o desenho do ícone. */
[data-testid="stSidebarCollapseButton"] button,
button[data-testid="stExpandSidebarButton"],
[data-testid="stExpandSidebarButton"] button {
    position: relative;
}
[data-testid="stSidebarCollapseButton"] button :is(svg, .material-symbols-outlined, [data-testid="stIconMaterial"]),
button[data-testid="stExpandSidebarButton"] :is(svg, .material-symbols-outlined, [data-testid="stIconMaterial"]),
[data-testid="stExpandSidebarButton"] button :is(svg, .material-symbols-outlined, [data-testid="stIconMaterial"]) {
    visibility: hidden !important;
}
[data-testid="stSidebarCollapseButton"] button::after,
button[data-testid="stExpandSidebarButton"]::after,
[data-testid="stExpandSidebarButton"] button::after {
    content: "☰";
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: Arial, sans-serif;
    font-size: 20px;
    line-height: 1;
    color: currentColor;
}
[data-testid="stSidebar"] * { color: white !important; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #CBD5E1 !important; }
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: #CBD5E1 !important;
    font-size: 0.78rem;
    font-weight: 600;
}
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #001A30 !important;
    border-color: rgba(148,163,184,.35) !important;
    border-radius: 8px !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] *,
[data-testid="stSidebar"] [data-baseweb="select"] svg {
    color: var(--cor-texto) !important;
    fill: var(--cor-texto) !important;
}
/* Etiquetas dos cursos escolhidos: cor escura para o texto branco ter contraste */
[data-testid="stSidebar"] [data-baseweb="tag"] {
    background-color: #008566 !important;
}
[data-testid="stSidebar"] [data-baseweb="tag"] *,
[data-testid="stSidebar"] [data-baseweb="tag"] svg {
    color: white !important;
    fill: white !important;
}
/* Caixa de busca de cursos (st.multiselect nas versões novas do Streamlit) */
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [role="group"] {
    background-color: #001A30 !important;
    border-color: rgba(148,163,184,.35) !important;
    border-radius: 8px !important;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [role="group"] *:not([data-tag]):not([data-tag] *) {
    color: var(--cor-texto) !important;   /* ícones usam currentColor */
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] input::placeholder {
    color: #94A3B8 !important;
    opacity: 1;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-tag] {
    background-color: #008566 !important;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-tag] * {
    color: white !important;
}
/* Botões de campus (st.pills: "stButtonGroup" nas versões novas, "stPills" nas antigas) */
[data-testid="stSidebar"] [data-testid="stButtonGroup"] button,
[data-testid="stSidebar"] [data-testid="stPills"] button {
    background-color: #152E45 !important;
    border: 1px solid #3B5065 !important;
    border-radius: 8px !important;
}
[data-testid="stSidebar"] [data-testid="stButtonGroup"] button:hover,
[data-testid="stSidebar"] [data-testid="stPills"] button:hover {
    background-color: rgba(255,255,255,0.22) !important;
}
[data-testid="stSidebar"] [data-testid="stButtonGroup"] button *,
[data-testid="stSidebar"] [data-testid="stPills"] button * {
    color: white !important;
}
[data-testid="stSidebar"] [data-testid="stButtonGroup"] button[aria-pressed="true"],
[data-testid="stSidebar"] [data-testid="stPills"] button[aria-pressed="true"],
[data-testid="stSidebar"] [data-testid="stPills"] button[kind="pillsActive"] {
    background-color: #008566 !important;
    border-color: #34D399 !important;
}
[data-testid="stSidebar"] [data-testid="stButtonGroup"] button[aria-pressed="true"] *,
[data-testid="stSidebar"] [data-testid="stPills"] button[aria-pressed="true"] *,
[data-testid="stSidebar"] [data-testid="stPills"] button[kind="pillsActive"] * {
    color: white !important;
    font-weight: 700;
}
[data-testid="stSidebar"] .stButton button {
    background-color: #152E45 !important;
    border: 1px solid #3B5065 !important;
    border-radius: 8px !important;
}
[data-testid="stSidebar"] .stButton button:hover {
    background-color: rgba(255,255,255,0.24) !important;
}
[data-testid="stSidebar"] [data-testid="stExpander"] details {
    background: #001730;
    border: 1px solid #263C53 !important;
    border-radius: 8px;
}
.filtro-passo {
    display: flex; align-items: center; gap: 8px;
    margin: 18px 0 2px; font-size: 0.72rem; font-weight: 700;
    letter-spacing: 0.08em; text-transform: uppercase; opacity: 0.75;
}
.filtro-passo span {
    display: inline-flex; align-items: center; justify-content: center;
    width: 20px; height: 20px; border-radius: 50%;
    background: var(--cor-destaque); color: var(--cor-texto) !important;
    font-size: 0.7rem;
}
'''

CSS_COMPONENTES = '''
/* Cartões, KPIs e caixas de texto reutilizáveis */
/* Cartão dos gráficos: st.container(border=True) em chart_container() */
[data-testid="stVerticalBlockBorderWrapper"]:has(.stPlotlyChart) {
    background: var(--cor-card);
    border-color: var(--cor-borda) !important;
    border-radius: 14px;
    box-shadow: 0 2px 10px rgba(13,43,78,0.05);
}
.kpi-wrapper {
    display: flex;
    gap: 10px;
    margin-bottom: 20px;
    flex-wrap: wrap;
}
.explica {
    background: var(--cor-card); border: 1px solid var(--cor-borda); border-radius: 14px;
    padding: 16px 20px; margin-bottom: 14px; line-height: 1.6; font-size: 0.93rem;
}
.explica b { color: var(--cor-primaria); }

/* Avisos inteligentes (insights automáticos) */
.insights-wrapper {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(270px, 1fr));
    gap: 10px;
    margin-bottom: 8px;
}
.insight {
    display: flex; gap: 12px; align-items: flex-start;
    background: var(--cor-card);
    background: linear-gradient(135deg, rgba(255,255,255,.98) 0%, rgba(240,247,250,.96) 100%);
    border: 1px solid rgba(148,163,184,.28);
    border-radius: 12px;
    padding: 14px 16px; line-height: 1.5; font-size: 0.92rem;
}
.insight-icone { font-size: 1.5rem; line-height: 1; }
.insight b { color: var(--cor-primaria); }

/* Resumo dos filtros ativos, logo abaixo do cabeçalho */
.resumo-filtros {
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
    margin: -8px 0 18px; font-size: 0.82rem; color: var(--cor-texto-leve);
}
.resumo-filtros .chip {
    background: white; border: 1px solid var(--cor-borda); border-radius: 999px;
    padding: 3px 12px; color: var(--cor-primaria); font-weight: 600;
}

/* Cabeçalho fixo compacto, com ajustes próprios para telas estreitas. */
#uft-header-sticky { gap: 14px !important; padding: 10px 24px !important; }
#uft-header-sticky > div:first-child {
    width: 42px !important; height: 42px !important; padding: 4px !important;
    box-sizing: border-box !important; border-radius: 8px !important;
}
#uft-header-sticky > div:first-child img { width: auto !important; height: 34px !important; }
#uft-header-sticky > div:last-child { min-width: 0; }
#uft-header-sticky > div:last-child > div:first-child {
    font-size: 1.05rem !important; line-height: 1.2; white-space: nowrap;
    overflow: hidden; text-overflow: ellipsis;
}

@media (max-width: 600px) {
    /* O drawer nativo continua disponível; dá mais área útil ao conteúdo. */
    [data-testid="stAppViewContainer"] .main .block-container {
        padding: 1rem 0.85rem 2rem !important;
        max-width: 100% !important;
    }
    [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
        gap: 0.65rem !important;
    }
    [data-testid="stHorizontalBlock"] > [data-testid="column"] {
        flex: 1 1 100% !important;
        min-width: 100% !important;
        width: 100% !important;
    }
    /* KPIs usam HTML próprio: duas colunas em celulares comuns, uma em telas estreitas. */
    .kpi-wrapper {
        display: grid !important;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 8px;
        margin-bottom: 14px;
    }
    .kpi-wrapper > div {
        min-width: 0 !important;
        padding: 13px 10px !important;
        overflow-wrap: anywhere;
    }
    .kpi-wrapper > div > div:nth-child(3) { font-size: 1.45rem !important; }
    .kpi-wrapper > div > div:nth-child(4) { font-size: 0.61rem !important; letter-spacing: .04em !important; }
    .insights-wrapper { grid-template-columns: minmax(0, 1fr); gap: 8px; }
    .insight { padding: 12px; gap: 10px; font-size: 0.86rem; overflow-wrap: anywhere; }
    .resumo-filtros { gap: 6px; font-size: 0.76rem; margin: 0 0 14px; }
    .resumo-filtros .chip { padding: 4px 9px; max-width: 100%; overflow-wrap: anywhere; }
    [data-testid="stTabs"] [role="tablist"] {
        gap: 6px; overflow-x: auto; flex-wrap: nowrap;
        scrollbar-width: thin; padding-bottom: 2px;
    }
    [data-testid="stTab"] { flex: 0 0 auto; padding: 10px 12px !important; }
    [data-testid="stTab"] p { font-size: 0.83rem !important; white-space: nowrap; }
    /* O cabeçalho duplicado não cobre o conteúdo durante a rolagem do celular. */
    #uft-header-sticky { display: none !important; }
    #uft-header-original {
        padding: 16px 14px !important; gap: 11px !important;
        margin-bottom: 16px !important; border-radius: 10px !important;
    }
    #uft-header-original > div:first-child {
        width: 46px !important; height: 46px !important; padding: 4px !important;
        box-sizing: border-box !important; border-radius: 8px !important;
    }
    #uft-header-original > div:first-child img { width: auto !important; height: 38px !important; }
    #uft-header-original > div:last-child { min-width: 0; }
    #uft-header-original > div:last-child > div:first-child {
        font-size: clamp(0.9rem, 4.2vw, 1.05rem) !important;
        line-height: 1.2; overflow-wrap: anywhere;
    }
    #uft-header-original > div:last-child > div:last-child {
        font-size: 0.69rem !important; line-height: 1.35;
    }
    [data-testid="stSidebar"] [data-testid="stButtonGroup"] > div,
    [data-testid="stSidebar"] [data-testid="stPills"] > div { flex-wrap: wrap !important; }
    [data-testid="stSidebar"] [data-testid="stButtonGroup"] button,
    [data-testid="stSidebar"] [data-testid="stPills"] button,
    [data-testid="stSidebar"] .stButton button { min-height: 42px !important; }
    [data-baseweb="select"] > div { min-height: 44px !important; }
    [data-testid="stSlider"] [role="slider"] { width: 24px !important; height: 24px !important; }
    .explica { padding: 13px 14px; font-size: 0.88rem; }
    .rodape { margin-top: 24px; padding: 16px 4px 18px; }
    .glossario { font-size: 0.78rem; }
    .glossario td:first-child { white-space: normal; }
    [data-testid="stPlotlyChart"] { min-width: 0 !important; }
    [data-testid="stDataFrame"] { max-width: 100%; }
}

@media (max-width: 360px) {
    .kpi-wrapper { grid-template-columns: minmax(0, 1fr); }
    .kpi-wrapper > div { padding: 12px 14px !important; }
}

@media (min-width: 601px) and (max-width: 900px) {
    [data-testid="stAppViewContainer"] .main .block-container {
        padding-left: 1.5rem !important; padding-right: 1.5rem !important;
    }
    .kpi-wrapper { display: grid !important; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 9px; }
    .kpi-wrapper > div { min-width: 0 !important; }
    .insights-wrapper { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

/* Comparação com a UFT nos cartões do topo */
.kpi-comparacao { font-size: 0.68rem; color: var(--cor-texto-leve); margin-top: 3px; }
.kpi-comparacao .melhor { color: var(--cor-sucesso); font-weight: 700; }
.kpi-comparacao .pior { color: var(--cor-evasao); font-weight: 700; }

/* Glossário em tabela HTML: textos longos quebram a linha */
.glossario { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
.glossario th {
    text-align: left; color: var(--cor-primaria);
    border-bottom: 2px solid var(--cor-destaque); padding: 7px 10px;
}
.glossario td { padding: 7px 10px; border-bottom: 1px solid var(--cor-borda); vertical-align: top; }
.glossario td:first-child { white-space: nowrap; }

/* Rodapé institucional */
.rodape {
    margin-top: 36px; padding: 18px 0 22px; border-top: 2px solid var(--cor-destaque);
    text-align: center; line-height: 1.7;
}
.rodape-autoria { font-size: 0.85rem; color: var(--cor-primaria); }
.rodape-fonte { font-size: 0.72rem; color: var(--cor-texto-leve); margin-top: 6px; }
'''

CSS_ABAS = '''
/* Abas "Painel" e "Entenda os Cálculos" na paleta institucional */
[data-testid="stTabs"] [role="tablist"] {
    gap: 10px; border-bottom: 3px solid var(--cor-destaque); margin-bottom: 20px;
}
[data-testid="stTab"] {
    padding: 12px 26px !important; border-radius: 12px 12px 0 0;
    background: white; border: 1px solid var(--cor-borda); border-bottom: none;
}
[data-testid="stTab"] p { font-size: 1rem !important; font-weight: 700; color: var(--cor-secundaria) !important; }
[data-testid="stTab"]:hover { background: var(--cor-fundo); }
[data-testid="stTab"][aria-selected="true"] {
    background: linear-gradient(135deg, var(--cor-primaria) 0%, var(--cor-secundaria) 100%);
    border-color: var(--cor-primaria);
}
[data-testid="stTab"][aria-selected="true"] p { color: white !important; }
[data-testid="stTab"] .react-aria-SelectionIndicator { display: none; }
'''


def montar_css() -> str:
    """Junta o CSS e as variáveis de cor. O @import das fontes vem primeiro."""
    variaveis = ":root {\n" + "".join(f"    {k}: {v};\n" for k, v in _VARIAVEIS_CSS.items()) + "}\n"
    return (CSS_FONTES + variaveis + CSS_BASE + CSS_SIDEBAR
            + CSS_COMPONENTES + CSS_ABAS)


def aplicar_estilos() -> None:
    """Injeta o CSS global do painel."""
    st.markdown(f"\n<style>\n{montar_css()}</style>\n", unsafe_allow_html=True)
