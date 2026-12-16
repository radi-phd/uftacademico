"""LAYOUT GERAL · página, marca, cabeçalho, resumo dos filtros e rodapé."""

from html import escape

import streamlit as st
import streamlit.components.v1 as components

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
<div id="uft-header-original" style="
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


def header_dinamico() -> None:
    """Mostra uma cópia compacta do cabeçalho enquanto a página está rolada."""
    components.html(
        """
<script>
(() => {
  const parent = window.parent;
  const doc = parent.document;
  const mount = () => {
    const original = doc.getElementById('uft-header-original');
    if (!original) return false;

    if (parent.__uftHeaderCleanup) parent.__uftHeaderCleanup();
    const sticky = original.cloneNode(true);
    sticky.id = 'uft-header-sticky';
    sticky.classList.add('uft-header-sticky');
    Object.assign(sticky.style, {
      position: 'fixed', top: '0', left: '0', width: '100%',
      zIndex: '999999', boxSizing: 'border-box', borderRadius: '0 0 12px 12px',
      padding: '10px 24px', margin: '0', opacity: '0',
      transform: 'translateY(-12px)', pointerEvents: 'none',
      transition: 'opacity 180ms ease, transform 180ms ease'
    });
    const subtitle = sticky.querySelector('div[style*="flex: 1"] > div:last-child');
    if (subtitle) subtitle.style.display = 'none';
    doc.body.appendChild(sticky);

    let frame = 0;
    const scrollAreas = [parent, ...doc.querySelectorAll(
      '[data-testid="stAppViewContainer"], [data-testid="stMain"], section.main'
    )].filter((el) => {
      if (el === parent) return true;
      const style = parent.getComputedStyle(el);
      return /(auto|scroll)/.test(style.overflowY) && el.scrollHeight > el.clientHeight;
    });
    const update = () => {
      frame = 0;
      const scrolled = scrollAreas.some((el) =>
        (el === parent ? parent.scrollY : el.scrollTop) > 0
      );
      sticky.style.opacity = scrolled ? '1' : '0';
      sticky.style.transform = scrolled ? 'translateY(0)' : 'translateY(-12px)';
      sticky.style.pointerEvents = scrolled ? 'auto' : 'none';
    };
    const onScroll = () => { if (!frame) frame = parent.requestAnimationFrame(update); };
    scrollAreas.forEach((el) => el.addEventListener('scroll', onScroll, { passive: true }));
    parent.__uftHeaderCleanup = () => {
      scrollAreas.forEach((el) => el.removeEventListener('scroll', onScroll));
      sticky.remove();
    };
    update();
    return true;
  };
  if (!mount()) {
    const observer = new parent.MutationObserver(() => {
      if (mount()) observer.disconnect();
    });
    observer.observe(doc.body, { childList: true, subtree: true });
  }
})();
</script>
        """,
        height=0,
        scrolling=False,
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
        f'<span class="chip">:material/groups: Grupo estudantil: {escape(", ".join(filtros.grupo_estudantil) if filtros.grupo_estudantil else "Geral")}</span>'
        f'<span class="chip">:material/calendar_month: {filtros.anos[0]}–{filtros.anos[1]}</span>'
        f'<span class="chip">:material/schedule: Tolerância {filtros.tolerancia} ano(s)</span></div>'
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
