"""RÓTULOS · funções puras de texto para cursos e campi (sem Streamlit)."""

import re
import unicodedata

import pandas as pd

from src.config import ANO_TRANSICAO_UFNT, CAMPI_UFNT, NOMES_CURSO_POR_CODIGO


def nome_curso_sem_campus(codigo, curso, campus):
    """Retorna o nome completo do curso, sem repetir a cidade do campus."""
    codigo = "" if pd.isna(codigo) else str(codigo).strip()
    curso = "" if pd.isna(curso) else str(curso).strip()
    campus = "" if pd.isna(campus) else str(campus).strip()

    if codigo in NOMES_CURSO_POR_CODIGO:
        return NOMES_CURSO_POR_CODIGO[codigo]

    if campus:
        # Remove somente a cidade usada como sufixo, inclusive quando ela vem
        # antes de um complemento entre parênteses, sem apagar outros termos.
        padrao = rf"\s*-\s*{re.escape(campus)}(?=\s*\(|\s*$)"
        curso = re.sub(padrao, "", curso, flags=re.IGNORECASE)

    return re.sub(r"\s{2,}", " ", curso).strip(" -")


def chave_ordenacao_texto(texto):
    """Ordena alfabeticamente, ignorando acentos e pontuação."""
    sem_acentos = "".join(
        caractere
        for caractere in unicodedata.normalize("NFKD", str(texto))
        if not unicodedata.combining(caractere)
    ).casefold()
    return re.sub(r"[^a-z0-9]+", " ", sem_acentos).strip()


def rotulo_campus(campus: str) -> str:
    """Nome do campus para os gráficos, sinalizando os que viraram UFNT."""
    return f"{campus} (UFNT {ANO_TRANSICAO_UFNT})" if campus in CAMPI_UFNT else campus
