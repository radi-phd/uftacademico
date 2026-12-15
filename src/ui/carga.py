"""CARGA DA BASE · valida o arquivo, prepara a base e trata erros."""

import os

import streamlit as st

from src.config import CAMINHO_ODS
from src.dados.base import BaseIndicadores, carregar_base, versao_do_arquivo


def carregar_dados() -> tuple[BaseIndicadores, tuple]:
    """
    Devolve (base compartilhada, versão do arquivo).
    Mostra o erro na tela e interrompe a execução se algo falhar.
    """
    if not os.path.isfile(CAMINHO_ODS):
        st.error(
            f"Arquivo não encontrado: **{CAMINHO_ODS}**\n\n"
            "Verifique se o arquivo está na pasta data/ do projeto "
            "e se o nome está correto (16.11.03a.ods).",
            icon=":material/error:",
        )
        st.stop()

    try:
        versao_arquivo = versao_do_arquivo(CAMINHO_ODS)
        base = carregar_base(CAMINHO_ODS, versao_arquivo)
    except Exception as e:
        st.error(f"Erro ao carregar arquivo: {e}", icon=":material/error:")
        st.stop()

    return base, versao_arquivo
