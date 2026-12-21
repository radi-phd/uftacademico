"""
BARRA LATERAL · filtros de campus, curso, ano e retenção

Campus em botões clicáveis, cursos numa busca única ("vazio = todos"),
período, ajuste de retenção recolhido e botão "Limpar filtros".
Para um filtro novo: acrescente um campo em Filtros, um item em `padrao`
e o controle em filtros_sidebar().
"""

from dataclasses import dataclass

import streamlit as st

from src.config import TOLERANCIA_MAXIMA, TOLERANCIA_PADRAO
from src.dados.base import BaseIndicadores


@dataclass(frozen=True)
class Filtros:
    campi: tuple          # vazio = todos
    cursos: tuple         # vazio = todos (códigos)
    anos: tuple           # (início, fim)
    tolerancia: int
    grupo_estudantil: tuple

    def chave(self) -> tuple:
        """Argumentos de calcular_painel / filtrar_base, nesta ordem."""
        return self.campi, self.cursos, self.anos, self.tolerancia, self.grupo_estudantil

    @property
    def restringe(self) -> bool:
        """True quando o filtro olha só parte da UFT (campus ou curso)."""
        return bool(self.campi or self.cursos or (self.grupo_estudantil and "Geral" not in self.grupo_estudantil))


def _passo(numero, titulo):
    """Título numerado de cada filtro."""
    st.sidebar.markdown(
        f'<div class="filtro-passo"><span>{numero}</span>{titulo}</div>',
        unsafe_allow_html=True,
    )


def filtros_sidebar(base: BaseIndicadores) -> Filtros:
    """Desenha os filtros na barra lateral e devolve a seleção atual."""
    padrao = {
        "f_campi": [],
        "f_cursos": [],
        "f_anos": (base.ano_min, base.ano_max),
        "f_tolerancia": TOLERANCIA_PADRAO,
        "f_grupo_estudantil": ["Geral"],
        "f_grupo_estudantil_anterior": ["Geral"],
    }
    # O valor inicial de cada filtro vem só daqui (os controles não recebem
    # "value="), para o botão Limpar poder reescrevê-los sem conflito.
    for chave, valor in padrao.items():
        st.session_state.setdefault(chave, valor)

    # Migra a seleção simples da versão anterior e mantém Geral exclusivo.
    atual = st.session_state["f_grupo_estudantil"]
    if isinstance(atual, str):
        atual = [atual]
    if "Geral" in atual and len(atual) > 1:
        atual = ["Geral"]
    st.session_state["f_grupo_estudantil"] = atual
    st.session_state["f_grupo_estudantil_anterior"] = list(atual)

    def ajustar_grupo_estudantil():
        selecionados = st.session_state["f_grupo_estudantil"]
        anteriores = st.session_state["f_grupo_estudantil_anterior"]
        adicionados = set(selecionados) - set(anteriores)
        if "Geral" in adicionados:
            selecionados = ["Geral"]
        elif "Geral" in selecionados and len(selecionados) > 1:
            selecionados = [item for item in selecionados if item != "Geral"]
        elif not selecionados:
            selecionados = ["Geral"]
        st.session_state["f_grupo_estudantil"] = selecionados
        st.session_state["f_grupo_estudantil_anterior"] = list(selecionados)

    def limpar_filtros():
        # Grava o padrão em cada controle (em vez de apagar a chave): assim a
        # tela também é atualizada, e não só os números.
        for chave, valor in padrao.items():
            st.session_state[chave] = list(valor) if isinstance(valor, list) else valor
        st.session_state["f_grupo_estudantil_anterior"] = ["Geral"]

    col_titulo, col_limpar = st.sidebar.columns([3, 2], vertical_alignment="center")
    col_titulo.markdown("#### :material/search: Filtros")
    col_limpar.button("Limpar", icon=":material/restart_alt:", on_click=limpar_filtros, width="stretch",
                      help="Volta a mostrar todos os campi, cursos e anos.")

    # ---- 1. Campus --------------------------------------------------------
    _passo(1, "Campus")
    campi_sel = st.sidebar.pills(
        "Campus", base.campi, selection_mode="multi",
        key="f_campi", label_visibility="collapsed",
    )
    campi_sel = tuple(sorted(campi_sel or ()))
    st.sidebar.caption(
        f":material/check: {len(campi_sel)} de {len(base.campi)} selecionado(s). Clique de novo para desmarcar."
        if campi_sel else "Todos os campi. Clique para escolher um ou mais."
    )

    # ---- 2. Curso ---------------------------------------------------------
    _passo(2, "Curso")
    cursos_disp = base.cursos
    if campi_sel:
        cursos_disp = cursos_disp[
            cursos_disp["CAMPI"].map(lambda campi: bool(set(campi) & set(campi_sel)))
        ]
    rotulos_curso = dict(zip(cursos_disp["COD_CURSO"], cursos_disp["ROTULO"]))

    # Ao trocar de campus, remove cursos que deixaram de estar disponíveis.
    cursos_validos = [c for c in st.session_state["f_cursos"] if c in rotulos_curso]
    if cursos_validos != st.session_state["f_cursos"]:
        st.session_state["f_cursos"] = cursos_validos

    cursos_sel = st.sidebar.multiselect(
        "Curso", list(rotulos_curso), key="f_cursos",
        format_func=rotulos_curso.get,
        placeholder=f"Todos os {len(rotulos_curso)} cursos · digite para buscar",
        label_visibility="collapsed",
    )
    cursos_sel = tuple(sorted(cursos_sel))
    st.sidebar.caption(
        f":material/check: {len(cursos_sel)} curso(s) selecionado(s)." if cursos_sel
        else "Deixe vazio para ver todos. Busque por nome ou código."
    )

    # ---- 3. Grupo estudantil --------------------------------------------
    _passo(3, "Grupo estudantil")
    opcoes_grupo = ["Geral", "Indígenas", "Pretos", "Pardos", "Quilombolas"]
    grupo_sel = st.sidebar.pills(
        "Grupo estudantil",
        opcoes_grupo,
        selection_mode="multi", key="f_grupo_estudantil",
        on_change=ajustar_grupo_estudantil, label_visibility="collapsed",
    )
    selecionados_grupo = set(grupo_sel or ("Geral",))
    grupo_sel = tuple(opcao for opcao in opcoes_grupo if opcao in selecionados_grupo)
    st.sidebar.caption(
        "Todos os estudantes." if "Geral" in grupo_sel
        else f"{len(grupo_sel)} grupo(s) selecionado(s)."
    )

    # ---- 3. Período -------------------------------------------------------
    _passo(4, "Ano de ingresso")
    anos_sel = st.sidebar.slider(
        "Ano de ingresso", base.ano_min, base.ano_max,
        key="f_anos", label_visibility="collapsed",
    )

    # ---- 4. Retenção (ajuste avançado) ------------------------------------
    st.sidebar.markdown("")
    with st.sidebar.expander("Ajuste da retenção", icon=":material/settings:"):
        tolerancia = st.slider(
            "Tolerância (anos além do prazo do curso)",
            min_value=0, max_value=TOLERANCIA_MAXIMA, key="f_tolerancia",
            help=(
                "Alunos ATIVOS com tempo cursado > prazo do curso + "
                "este valor são classificados como RETIDOS."
            ),
        )

    return Filtros(campi_sel, cursos_sel, tuple(anos_sel), int(tolerancia), grupo_sel)
