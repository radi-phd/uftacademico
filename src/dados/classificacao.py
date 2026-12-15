"""
CLASSIFICAÇÃO DE SITUAÇÕES + DEDUPLICAÇÃO SEGURA

Uma ENTRADA = o mesmo aluno (matrícula), no mesmo curso e campus,
com o mesmo ano e semestre de ingresso. Todas as entradas são contadas.
"""

import pandas as pd

from src.config import (
    CHAVE_ENTRADA, PRIORIDADE_GRUPO, SITUACOES_ATIVO, SITUACOES_EVASAO,
    SITUACOES_FORA_DO_CALCULO, SITUACOES_MIGRACAO, SITUACOES_SUCESSO,
)


def classifica_situacao(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adiciona coluna SITUACAO_GRUPO com valores:
        EVASAO | SUCESSO | ATIVO | MIGRADO | OUTRO
    """
    df = df.copy()

    cond_evasao  = df["FORMAEVASAO"].isin(SITUACOES_EVASAO)
    cond_sucesso = df["FORMAEVASAO"].isin(SITUACOES_SUCESSO)
    cond_ativo   = df["FORMAEVASAO"].isin(SITUACOES_ATIVO)
    cond_migrado = df["FORMAEVASAO"].isin(SITUACOES_MIGRACAO)

    df["SITUACAO_GRUPO"] = "OUTRO"
    df.loc[cond_ativo,   "SITUACAO_GRUPO"] = "ATIVO"
    df.loc[cond_migrado, "SITUACAO_GRUPO"] = "MIGRADO"
    df.loc[cond_evasao,  "SITUACAO_GRUPO"] = "EVASAO"
    df.loc[cond_sucesso, "SITUACAO_GRUPO"] = "SUCESSO"

    return df


def resolver_mesma_entrada(df: pd.DataFrame) -> pd.DataFrame:
    """
    Mantém UMA linha inteira por entrada. Entre linhas da mesma entrada fica:
      1) a linha com situação Formado;
      2) senão, a de saída mais recente (sem saída = ainda ativa);
      3) senão, a de maior prioridade (Formado > Ativo > Migrado > Evasão > Outro);
      4) senão, a primeira linha do arquivo.
    Linhas de cursos ou ingressos diferentes nunca competem entre si.
    Requer a coluna SITUACAO_GRUPO (classifica_situacao).
    """
    df = df.copy()
    df["_ORDEM"] = range(len(df))
    df["_FORMADO"] = df["SITUACAO_GRUPO"].eq("SUCESSO")
    per_saida = pd.to_numeric(df["PERIODO_EVASAO"], errors="coerce").fillna(0)
    # Saída como número ordenável (ano*10 + semestre); vazia = infinito (ativa).
    df["_SAIDA"] = (df["ANO_EVASAO"] * 10 + per_saida).fillna(float("inf"))
    df["_PRIO"] = df["SITUACAO_GRUPO"].map(PRIORIDADE_GRUPO).fillna(9)

    ordenado = df.sort_values(
        CHAVE_ENTRADA + ["_FORMADO", "_SAIDA", "_PRIO", "_ORDEM"],
        ascending=[True] * len(CHAVE_ENTRADA) + [False, False, True, True],
    )
    return (
        ordenado.loc[~ordenado.duplicated(CHAVE_ENTRADA, keep="first")]
        .sort_values("_ORDEM")
        .drop(columns=["_ORDEM", "_FORMADO", "_SAIDA", "_PRIO"])
    )


def consolidar_entradas(df: pd.DataFrame, impressao: pd.Series):
    """
    1. remove cópias exatas (todas as colunas iguais, exceto dados pessoais,
       comparadas pela impressão digital lida do ODS — ver leitor_ods);
    2. deixa UMA linha por entrada (resolver_mesma_entrada);
    3. retira as situações fora do cálculo (SITUACOES_FORA_DO_CALCULO)
       e qualquer situação não mapeada;
    4. confere que não sobrou entrada repetida e que a conta de linhas fecha.
    Retorna (df_consolidado, funil) — funil = contagens de cada etapa,
    usadas na aba "Entenda os Cálculos".
    A matrícula nunca é convertida para maiúsculas/minúsculas:
    na base 16.11.03a, "…x" e "…X" são alunos diferentes.
    """
    lidas = len(df)

    df = df.loc[~impressao.duplicated().to_numpy()]             # 1
    sem_copias = len(df)

    df = resolver_mesma_entrada(classifica_situacao(df))        # 2
    entradas = len(df)

    mapeadas = SITUACOES_EVASAO | SITUACOES_SUCESSO | SITUACOES_ATIVO | SITUACOES_MIGRACAO
    fora = df["FORMAEVASAO"].isin(SITUACOES_FORA_DO_CALCULO) | ~df["FORMAEVASAO"].isin(mapeadas)
    fora_por_situacao = df.loc[fora, "FORMAEVASAO"].value_counts().to_dict()
    df = df.loc[~fora]                                          # 3

    # 4 · verificações: o painel para com erro se algo não fechar.
    if df.duplicated(CHAVE_ENTRADA).any():
        raise ValueError("Deduplicação incompleta: ainda há entradas repetidas.")
    if lidas - (lidas - sem_copias) - (sem_copias - entradas) - int(fora.sum()) != len(df):
        raise ValueError("A conciliação de linhas não fecha; revise a consolidação.")

    funil = {
        "lidas": lidas,
        "copias": lidas - sem_copias,
        "repetidas": sem_copias - entradas,
        "fora": fora_por_situacao,
        "usadas": len(df),
    }
    return df.drop(columns=["SITUACAO_GRUPO"]).reset_index(drop=True), funil
