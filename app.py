# ============================================================
# INDICADORES ACADÊMICOS · UFT · v11 (versão modular)
# Universidade Federal do Tocantins
#
# Execução:  streamlit run app.py
#
# Este arquivo só ORQUESTRA: chama as funções de src/ na ordem da tela.
# Onde mexer para novas implementações:
#   • regra/valor ajustável ........ src/config.py
#   • novo cálculo ................. src/dados/ (+ campo em resultados.py)
#   • nova seção do painel ......... src/painel/ (+ chamada em painel/aba.py)
#   • novo filtro .................. src/ui/sidebar.py
#   • texto da aba "Entenda..." .... src/metodologia/
# ============================================================

# Correção do event loop no Windows (precisa vir antes de usar o Streamlit)
import asyncio
import sys

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

import streamlit as st

from src.dados.resultados import calcular_painel
from src.metodologia.aba import mostrar_metodologia
from src.painel.aba import render_painel
from src.ui.carga import carregar_dados
from src.ui.estilos import aplicar_estilos
from src.ui.layout import (
    cabecalho, configurar_pagina, header_dinamico, marca_sidebar,
    resumo_filtros, rodape,
)
from src.ui.sidebar import filtros_sidebar


def main() -> None:
    # 1. Página e estilo (configurar_pagina deve ser o 1º comando Streamlit)
    configurar_pagina()
    aplicar_estilos()

    # 2. Base: uma única cópia na memória, compartilhada por todos os usuários
    base, versao_arquivo = carregar_dados()

    # 3. Barra lateral e cabeçalho
    marca_sidebar()
    filtros = filtros_sidebar(base)
    cabecalho()
    header_dinamico()
    resumo_filtros(filtros, base)

    # 4. Números do filtro atual (em cache por combinação de filtros)
    resultados = calcular_painel(versao_arquivo, *filtros.chave())
    if resultados is None:
        st.warning(
            "Nenhum aluno encontrado para esta combinação de campus, curso e ano. "
            "Ajuste os filtros ou clique em **:material/restart_alt: Limpar** na barra lateral."
        )
        st.stop()

    # UFT inteira no mesmo período, para comparar (só quando o filtro é parcial).
    resultados_uft = (
        calcular_painel(versao_arquivo, (), (), filtros.anos, filtros.tolerancia, filtros.grupo_estudantil)
        if filtros.restringe else None
    )

    # 5. Abas
    aba_painel, aba_metodo = st.tabs([":material/analytics: Painel de Indicadores", ":material/menu_book: Entenda os Cálculos"])

    with aba_painel:
        render_painel(
            resultados,
            resultados_uft,
            filtros,
            campi_no_filtro=filtros.campi or base.campi,
            versao_arquivo=versao_arquivo,
        )

    with aba_metodo:
        mostrar_metodologia(
            resultados=resultados,
            funil=base.funil,
            tolerancia=filtros.tolerancia,
            referencia=base.referencia,
        )

    # 6. Rodapé
    rodape(base.referencia)


main()
