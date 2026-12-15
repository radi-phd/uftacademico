"""PAINEL · tabela completa de indicadores + downloads."""

import streamlit as st

from src.dados.exportacao import gerar_excel_completo, gerar_excel_indicadores
from src.ui.componentes import secao

MIME_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def render_tabela(indicadores, filtros, versao_arquivo) -> None:
    secao(":material/description: Tabela Completa de Indicadores (Campus × Curso × Ano)")

    colunas_exib = {
        "CAMPUS": "Campus",
        "COD_CURSO": "Código do Curso",
        "CURSO": "Curso",
        "ANO": "Ano Ingresso",
        "TOTAL": "Total",
        "FORMADOS": "Formados",
        "EVADIDOS": "Evadidos",
        "RETIDOS": "Retidos",
        "ATIVOS": "Ativos",
        "MIGRADOS": "Migrados UFNT",
        "TAXA_SUCESSO": "Sucesso (%)",
        "IDX_EVASAO": "Evasão (%)",
        "IDX_RETENCAO": "Retenção (%)",
    }
    tabela_final = indicadores.rename(columns=colunas_exib)[list(colunas_exib.values())]

    st.dataframe(
        tabela_final,
        width="stretch",
        height=460,
        hide_index=True,
        column_config={"Ano Ingresso": st.column_config.NumberColumn(format="%d")},
    )

    # Os arquivos só são gerados no clique (callable) e não ficam em cache:
    # nada de uma planilha guardada na memória por combinação de filtros.
    col_dl1, col_dl2 = st.columns(2)

    with col_dl1:
        st.download_button(
            label="Baixar Indicadores (.xlsx)",
            icon=":material/download:",
            data=lambda: gerar_excel_indicadores(tabela_final),
            file_name="indicadores_uft.xlsx",
            mime=MIME_XLSX,
            on_click="ignore",
        )

    with col_dl2:
        st.download_button(
            label="Baixar Relatório Completo (.xlsx)",
            icon=":material/download:",
            data=lambda: gerar_excel_completo(tabela_final, filtros.chave(), versao_arquivo),
            file_name="relatorio_indicadores_uft.xlsx",
            mime=MIME_XLSX,
            help="Duas abas: Indicadores e Base Filtrada (sem dados pessoais).",
            on_click="ignore",
        )
