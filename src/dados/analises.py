"""
ANÁLISES DA EVASÃO · momento, forma e perfil (turno)

Funções puras (sem Streamlit). Todas recebem o df_filtrado, que já traz
a coluna SITUACAO_GRUPO_FINAL, e consideram só os alunos EVADIDOS.
"""

import unicodedata

import pandas as pd

from src.config import (
    COLUNAS_TURNO, MAX_FORMAS_EVASAO, ORDEM_TURNOS, PERIODO_MAX_GRAFICO,
    TURNO_NAO_IDENTIFICADO, TURNO_POR_LETRA_DO_CODIGO,
)


def evadidos(df: pd.DataFrame) -> pd.DataFrame:
    """Linhas dos alunos classificados como EVASÃO (mesmo critério dos KPIs)."""
    return df[df["SITUACAO_GRUPO_FINAL"] == "EVASAO"]


# ------------------------------------------------------------
# 2 · MOMENTO DA EVASÃO
# ------------------------------------------------------------

def periodo_da_evasao(df: pd.DataFrame):
    """
    Período do curso em que cada aluno evadiu, em semestres, contando o
    semestre de ingresso (mesma regra da retenção):

        período = 2 × (ano_saída − ano_ingresso) + (sem_saída − sem_ingresso) + 1

    Quem sai no semestre em que entrou está no 1º período.
    Retorna (períodos válidos como int, info com as exclusões).
    """
    ev = evadidos(df)
    # astype(str): na base compartilhada os períodos são "category".
    per_ing = pd.to_numeric(ev["PERIODO_INGRESSO"].astype(str), errors="coerce").fillna(1)
    per_sai = pd.to_numeric(ev["PERIODO_EVASAO"].astype(str), errors="coerce").fillna(1)
    periodo = 2 * (ev["ANO_EVASAO"].astype(float) - ev["ANO_INGRESSO"]) + (per_sai - per_ing) + 1

    sem_data = int(periodo.isna().sum())
    com_data = periodo.dropna()
    inconsistentes = int((com_data < 1).sum())          # saída antes do ingresso
    validos = com_data[com_data >= 1].astype(int)
    return validos, {"total": len(ev), "sem_data": sem_data, "inconsistentes": inconsistentes}


def evasao_por_periodo(df: pd.DataFrame):
    """
    Evasões por período do curso. Colunas: PERIODO, ROTULO, EVASOES,
    PERCENTUAL e ACUMULADO (% das evasões que já ocorreram até o período).
    Períodos acima de PERIODO_MAX_GRAFICO são somados em "Nº ou mais".
    Retorna (DataFrame, info). info["metade_ate"] = rótulo do período em
    que o acumulado chega a 50%.
    """
    validos, info = periodo_da_evasao(df)
    colunas = ["PERIODO", "ROTULO", "EVASOES", "PERCENTUAL", "ACUMULADO"]
    info["metade_ate"] = None
    if validos.empty:
        return pd.DataFrame(columns=colunas), info

    limite = min(int(validos.max()), PERIODO_MAX_GRAFICO)
    contagem = validos[validos <= limite].value_counts().reindex(range(1, limite + 1), fill_value=0)
    linhas = [(p, f"{p}º", int(n)) for p, n in contagem.items()]
    acima = int((validos > limite).sum())
    if acima:
        linhas.append((limite + 1, f"{limite + 1}º ou mais", acima))

    resultado = pd.DataFrame(linhas, columns=["PERIODO", "ROTULO", "EVASOES"])
    resultado["PERCENTUAL"] = (resultado["EVASOES"] / len(validos) * 100).round(1)
    resultado["ACUMULADO"] = (resultado["EVASOES"].cumsum() / len(validos) * 100).round(1)
    info["metade_ate"] = resultado.loc[resultado["ACUMULADO"] >= 50, "ROTULO"].iloc[0]
    return resultado[colunas], info


# ------------------------------------------------------------
# 3 · FORMAS DE EVASÃO
# ------------------------------------------------------------

def contagem_formas(df: pd.DataFrame) -> pd.Series:
    """Evasões por forma (FORMAEVASAO), da maior para a menor."""
    # astype(str): numa coluna "category", value_counts lista também as
    # situações com zero casos (Formado, Vinculado…).
    return evadidos(df)["FORMAEVASAO"].astype(str).value_counts()


def evasao_por_forma(df: pd.DataFrame):
    """
    Evasões por forma. Colunas: FORMA, EVASOES, PERCENTUAL.
    Mostra as MAX_FORMAS_EVASAO maiores e soma o resto em "Outros".
    Retorna (DataFrame, lista das formas agrupadas em "Outros").
    """
    cont = contagem_formas(df)
    agrupadas = []
    if len(cont) > MAX_FORMAS_EVASAO:
        agrupadas = list(cont.index[MAX_FORMAS_EVASAO:])
        outros = int(cont.iloc[MAX_FORMAS_EVASAO:].sum())
        cont = pd.concat([cont.iloc[:MAX_FORMAS_EVASAO], pd.Series({"Outros": outros})])

    resultado = pd.DataFrame({"FORMA": cont.index.astype(str), "EVASOES": cont.to_numpy().astype(int)})
    total = resultado["EVASOES"].sum()
    resultado["PERCENTUAL"] = (resultado["EVASOES"] / total * 100).round(1) if total else 0.0
    return resultado, agrupadas


# ------------------------------------------------------------
# 4 · PERFIL DOS EVADIDOS (turno)
# ------------------------------------------------------------

_TURNOS_EQUIVALENTES = {
    "MATUTINO": "Matutino", "MANHA": "Matutino",
    "VESPERTINO": "Vespertino", "TARDE": "Vespertino",
    "NOTURNO": "Noturno", "NOITE": "Noturno",
    "INTEGRAL": "Integral",
}


def _normaliza_turno(valor) -> str:
    """Padroniza o texto do turno (sem acento/caixa) para as quatro categorias."""
    if pd.isna(valor) or str(valor).strip() == "":
        return TURNO_NAO_IDENTIFICADO
    texto = "".join(
        c for c in unicodedata.normalize("NFKD", str(valor)) if not unicodedata.combining(c)
    ).strip().upper()
    return _TURNOS_EQUIVALENTES.get(texto, str(valor).strip().title())


def turno_dos_alunos(df: pd.DataFrame):
    """
    Turno de cada linha de `df`. Usa a coluna de COLUNAS_TURNO, se existir
    na base; senão deduz da letra do código do curso.
    Retorna (Series de turnos, origem: texto que descreve a fonte).
    """
    for coluna in COLUNAS_TURNO:
        if coluna in df.columns:
            return df[coluna].astype(object).map(_normaliza_turno), f"coluna {coluna}"
    letra = df["COD_CURSO"].astype(str).str.strip().str[2:3].str.upper()
    turnos = letra.map(TURNO_POR_LETRA_DO_CODIGO).fillna(TURNO_NAO_IDENTIFICADO)
    return turnos, "código do curso"


def evasao_por_turno(df: pd.DataFrame):
    """
    Evasões por turno. Colunas: TURNO, EVASOES, PERCENTUAL (sobre todas as evasões).
    Os quatro turnos principais aparecem sempre; outros valores e "Não identificado"
    só aparecem se houver alunos. Retorna (DataFrame, origem do turno).
    """
    ev = evadidos(df)
    turnos, origem = turno_dos_alunos(ev)
    cont = turnos.value_counts()

    extras = sorted(t for t in cont.index if t not in ORDEM_TURNOS and t != TURNO_NAO_IDENTIFICADO)
    ordem = ORDEM_TURNOS + extras + ([TURNO_NAO_IDENTIFICADO] if cont.get(TURNO_NAO_IDENTIFICADO, 0) else [])

    resultado = pd.DataFrame({"TURNO": ordem, "EVASOES": [int(cont.get(t, 0)) for t in ordem]})
    total = len(ev)
    resultado["PERCENTUAL"] = (resultado["EVASOES"] / total * 100).round(1) if total else 0.0
    return resultado, origem
