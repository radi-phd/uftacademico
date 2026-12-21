"""
BASE TRATADA · UMA CÓPIA COMPARTILHADA POR TODOS OS USUÁRIOS

leitura → consolidação → prazos → classificação, uma vez por servidor.
st.cache_resource NÃO copia o objeto a cada acesso (st.cache_data
copiava a base inteira a cada clique de cada usuário). Por isso a base
é SOMENTE LEITURA: filtrar_base sempre devolve um DataFrame novo.
"""

import os
import unicodedata
from dataclasses import dataclass

import pandas as pd
import streamlit as st

from src.config import COLUNAS_CATEGORIA
from src.dados.classificacao import classifica_situacao, consolidar_entradas
from src.dados.leitor_ods import carregar_ods
from src.dados.prazos import (
    estimar_prazos, semestre_referencia, situacao_final, tempo_no_curso,
)
from src.rotulos import chave_ordenacao_texto


@dataclass(frozen=True)
class BaseIndicadores:
    """Base pronta para os filtros. SOMENTE LEITURA: nunca altere `df`."""
    df: pd.DataFrame
    funil: dict
    referencia: tuple
    campi: tuple
    cursos: pd.DataFrame     # catálogo: COD_CURSO, CURSO, CAMPI, ROTULO
    ano_min: int
    ano_max: int

    def nome_curso(self, codigo: str) -> str:
        linha = self.cursos.loc[self.cursos["COD_CURSO"] == codigo, "CURSO"]
        return linha.iat[0] if len(linha) else codigo


def versao_do_arquivo(caminho: str) -> tuple:
    """Data de modificação e tamanho: muda quando o ODS é substituído."""
    return os.path.getmtime(caminho), os.path.getsize(caminho)


def _catalogo_cursos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Um item por código de curso, com o nome mais frequente e o(s) campus em
    que é ofertado. Ordenado pelo nome, ignorando acentos.
    """
    cat = (
        df.groupby(["COD_CURSO", "CURSO", "CAMPUS"], observed=True)
        .size().rename("N").reset_index()
        .astype({"COD_CURSO": str, "CURSO": str, "CAMPUS": str})
    )
    nomes = cat.sort_values("N", ascending=False).drop_duplicates("COD_CURSO")
    campi_por_codigo = cat.groupby("COD_CURSO")["CAMPUS"].agg(lambda s: tuple(sorted(set(s))))
    cursos = nomes[["COD_CURSO", "CURSO"]].copy()
    cursos["CAMPI"] = cursos["COD_CURSO"].map(campi_por_codigo)
    cursos["ROTULO"] = [
        f"{nome} · {', '.join(campi)} ({codigo})"
        for codigo, nome, campi in zip(cursos["COD_CURSO"], cursos["CURSO"], cursos["CAMPI"])
    ]
    ordem = sorted(range(len(cursos)), key=lambda i: (
        chave_ordenacao_texto(cursos["CURSO"].iat[i]),
        chave_ordenacao_texto(", ".join(cursos["CAMPI"].iat[i])),
        cursos["COD_CURSO"].iat[i].casefold(),
    ))
    return cursos.iloc[ordem].reset_index(drop=True)


@st.cache_resource(
    show_spinner="Preparando a base de dados (acontece só na primeira abertura)…",
    max_entries=1,
)
def carregar_base(caminho: str, versao_arquivo) -> BaseIndicadores:
    """
    Lê o ODS, consolida, estima prazos e classifica — uma única vez por
    servidor. `versao_arquivo` invalida o cache quando o ODS é trocado.
    A regra de retenção (que depende da tolerância) fica para filtrar_base.
    """
    df, impressao = carregar_ods(caminho)
    df, funil = consolidar_entradas(df, impressao)
    del impressao

    prazos = estimar_prazos(df)
    referencia = semestre_referencia(df)
    df = df.merge(prazos[["CAMPUS", "COD_CURSO", "PRAZO_SEM", "PRAZO_FONTE"]],
                  on=["CAMPUS", "COD_CURSO"], how="left", validate="many_to_one")
    df = classifica_situacao(df)
    df["TEMPO_SEM"] = tempo_no_curso(df, referencia)

    # MATRICULA só serve para a deduplicação: sai daqui (memória + LGPD).
    df = df.drop(columns=["MATRICULA"])
    for col in COLUNAS_CATEGORIA:
        if col in df.columns:
            df[col] = df[col].astype("category")
    for col in ["ANO_EVASAO", "DURAÇÃO-SEM", "DURAÇÃO-ANO", "PRAZO_SEM", "TEMPO_SEM"]:
        if col in df.columns:
            df[col] = df[col].astype("float32")
    df = df.reset_index(drop=True)

    anos = df["ANO_INGRESSO"].dropna()
    return BaseIndicadores(
        df=df,
        funil=funil,
        referencia=referencia,
        campi=tuple(sorted(df["CAMPUS"].dropna().astype(str).unique())),
        cursos=_catalogo_cursos(df),
        ano_min=int(anos.min()),
        ano_max=int(anos.max()),
    )


def _chave_grupo(valor) -> str:
    """Normaliza apenas caixa e acentos para comparar rótulos registrados."""
    texto = "" if pd.isna(valor) else str(valor).strip().casefold()
    return "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )


def filtrar_base(base: BaseIndicadores, campi: tuple, cursos: tuple,
                 anos: tuple, tolerancia: int, grupo_estudantil: tuple = ("Geral",)) -> pd.DataFrame:
    """
    Recorte da base conforme os filtros + regra de retenção.
    `campi`/`cursos` vazios = todos. Retorna um DataFrame NOVO, com a
    coluna SITUACAO_GRUPO_FINAL (a base compartilhada não é alterada).
    """
    df = base.df
    mask = df["ANO_INGRESSO"].between(anos[0], anos[1])
    if campi:
        mask = mask & df["CAMPUS"].isin(campi)
    if cursos:
        mask = mask & df["COD_CURSO"].isin(cursos)
    grupos = set(grupo_estudantil or ("Geral",))
    if "Geral" not in grupos:
        grupo_mask = pd.Series(False, index=df.index)
        etnias = {"Indígenas": "indigena", "Pretos": "preta", "Pardos": "parda"}
        if "ETNIA" in df.columns:
            etnia_normalizada = df["ETNIA"].map(_chave_grupo)
            for rotulo, valor in etnias.items():
                if rotulo in grupos:
                    grupo_mask |= etnia_normalizada.eq(valor)
        if "Quilombolas" in grupos:
            # Regra documentada na planilha citada: FORMAINGRESSO contendo
            # "Quilombola". Os grupos podem se sobrepor; a máscara OR evita
            # contar o mesmo vínculo mais de uma vez.
            grupo_mask |= df["FORMAINGRESSO"].map(_chave_grupo).str.contains("quilombola", regex=False)
        mask &= grupo_mask
    recorte = df.loc[mask]
    return recorte.assign(SITUACAO_GRUPO_FINAL=situacao_final(recorte, tolerancia))
