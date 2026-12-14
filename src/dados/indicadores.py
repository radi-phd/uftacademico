"""
CÁLCULO DOS ÍNDICES (evasão, retenção, sucesso)

Funções puras (sem Streamlit). Recebem o recorte filtrado, que já traz
a coluna SITUACAO_GRUPO_FINAL (src.dados.base.filtrar_base).
"""

from dataclasses import dataclass

import pandas as pd

from src.config import MIN_ALUNOS_RANKING

GRUPOS_SAIDA = {
    "EVADIDOS": "EVASAO",
    "RETIDOS": "RETIDO",
    "FORMADOS": "SUCESSO",
    "ATIVOS": "ATIVO",
    "MIGRADOS": "MIGRADO",
}


def contar_por(df: pd.DataFrame, chaves: list) -> pd.DataFrame:
    """
    Conta as situações por grupo e calcula os índices:
        ÍNDICE DE EVASÃO   = (evadidos / total) × 100
        ÍNDICE DE RETENÇÃO = (retidos  / total) × 100
        TAXA DE SUCESSO    = (formados / total) × 100
    Colunas: chaves…, TOTAL, EVADIDOS, RETIDOS, FORMADOS, ATIVOS, MIGRADOS,
             IDX_EVASAO, IDX_RETENCAO, TAXA_SUCESSO
    """
    contagens = (
        df.groupby(chaves + ["SITUACAO_GRUPO_FINAL"], observed=True, dropna=False)
        .size()
        .unstack(fill_value=0)
    )
    resultado = pd.DataFrame(index=contagens.index)
    resultado["TOTAL"] = contagens.sum(axis=1).astype(int)
    for coluna_saida, situacao in GRUPOS_SAIDA.items():
        resultado[coluna_saida] = (
            contagens[situacao].astype(int) if situacao in contagens.columns else 0
        )
    resultado["IDX_EVASAO"] = (resultado["EVADIDOS"] / resultado["TOTAL"] * 100).round(2)
    resultado["IDX_RETENCAO"] = (resultado["RETIDOS"] / resultado["TOTAL"] * 100).round(2)
    resultado["TAXA_SUCESSO"] = (resultado["FORMADOS"] / resultado["TOTAL"] * 100).round(2)
    resultado = resultado.reset_index()
    # Categorias viram texto: os resultados são pequenos e seguem para gráficos.
    for c in chaves:
        if isinstance(resultado[c].dtype, pd.CategoricalDtype):
            resultado[c] = resultado[c].astype(str)
    return resultado


def calcular_indicadores(df: pd.DataFrame) -> pd.DataFrame:
    """
    Índices por coorte (CAMPUS × COD_CURSO × CURSO × ANO_INGRESSO).

    Colunas: CAMPUS, COD_CURSO, CURSO, ANO, TOTAL, EVADIDOS, RETIDOS,
    FORMADOS, ATIVOS, MIGRADOS, IDX_EVASAO, IDX_RETENCAO, TAXA_SUCESSO
    """
    resultado = contar_por(df, ["CAMPUS", "COD_CURSO", "CURSO", "ANO_INGRESSO"])
    resultado = resultado.rename(columns={"ANO_INGRESSO": "ANO"})
    resultado["ANO"] = resultado["ANO"].astype(int)
    return resultado.sort_values(
        ["CAMPUS", "CURSO", "COD_CURSO", "ANO"]
    ).reset_index(drop=True)


# ------------------------------------------------------------
# Resumo geral do filtro atual (alimenta KPIs e velocímetros)
# ------------------------------------------------------------

@dataclass(frozen=True)
class ResumoGeral:
    total_alunos: int
    total_cursos: int
    total_campus: int
    evadidos_total: int
    retidos_total: int
    formados_total: int
    ativos_total: int
    migrados_total: int
    idx_evasao_geral: float
    idx_retencao_geral: float
    taxa_sucesso_geral: float
    idx_migracao_geral: float

    @property
    def contagem(self) -> dict:
        """Alunos por situação, nas chaves usadas pela metodologia."""
        return {
            "SUCESSO": self.formados_total,
            "EVASAO": self.evadidos_total,
            "RETIDO": self.retidos_total,
            "ATIVO": self.ativos_total,
            "MIGRADO": self.migrados_total,
        }


def resumo_geral(df_filtrado: pd.DataFrame) -> ResumoGeral:
    """Totais e índices gerais do filtro (1 linha = 1 entrada aluno/curso/ingresso)."""
    total_alunos = len(df_filtrado)
    contagem = pd.Series(df_filtrado["SITUACAO_GRUPO_FINAL"]).value_counts()
    n = {g: int(contagem.get(g, 0)) for g in GRUPOS_SAIDA.values()}

    def pct(parte):
        return round(parte / max(total_alunos, 1) * 100, 1)

    return ResumoGeral(
        total_alunos=total_alunos,
        total_cursos=int(df_filtrado["COD_CURSO"].nunique()),
        total_campus=int(df_filtrado["CAMPUS"].nunique()),
        evadidos_total=n["EVASAO"],
        retidos_total=n["RETIDO"],
        formados_total=n["SUCESSO"],
        ativos_total=n["ATIVO"],
        migrados_total=n["MIGRADO"],
        idx_evasao_geral=pct(n["EVASAO"]),
        idx_retencao_geral=pct(n["RETIDO"]),
        taxa_sucesso_geral=pct(n["SUCESSO"]),
        idx_migracao_geral=pct(n["MIGRADO"]),
    )


# ------------------------------------------------------------
# Tabela por curso (alimenta ranking e dispersão)
# ------------------------------------------------------------

def calcular_tabela_cursos(df_filtrado: pd.DataFrame) -> pd.DataFrame:
    """Contagens e índices por curso (COD_CURSO × CURSO), com 1 casa decimal."""
    return contar_por(df_filtrado, ["COD_CURSO", "CURSO"]).round(
        {"IDX_EVASAO": 1, "TAXA_SUCESSO": 1, "IDX_RETENCAO": 1}
    )


def filtrar_ranking(tab_cursos: pd.DataFrame) -> pd.DataFrame:
    """Só cursos com alunos suficientes (MIN_ALUNOS_RANKING) entram em rankings e dispersão."""
    return tab_cursos[tab_cursos["TOTAL"] >= MIN_ALUNOS_RANKING]
