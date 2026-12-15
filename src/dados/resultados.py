"""
RESULTADOS DO PAINEL · tudo o que a tela mostra, por filtro

Os números de cada combinação de filtros são calculados uma vez e
reaproveitados por todos os usuários (cache limitado: CACHE_FILTROS_MAX
combinações, expiram em CACHE_FILTROS_TTL segundos). O resultado é
pequeno (tabelas agregadas), ao contrário da base, que não é copiada.

Para uma análise nova: calcule-a aqui, acrescente um campo em
ResultadosPainel e crie o render_* correspondente em src/painel/.
"""

from dataclasses import dataclass

import pandas as pd
import streamlit as st

from src.config import CACHE_FILTROS_MAX, CACHE_FILTROS_TTL, CAMINHO_ODS, CAMPI_UFNT
from src.dados.analises import (
    contagem_formas, evasao_por_forma, evasao_por_periodo, evasao_por_turno,
)
from src.dados.base import carregar_base, filtrar_base
from src.dados.indicadores import (
    ResumoGeral, calcular_indicadores, calcular_tabela_cursos, contar_por,
    resumo_geral,
)
from src.dados.insights import Insight, gerar_insights


@dataclass(frozen=True)
class ResultadosPainel:
    resumo: ResumoGeral
    indicadores: pd.DataFrame        # campus × curso × ano
    por_ano: pd.DataFrame
    por_campus: pd.DataFrame
    por_curso: pd.DataFrame          # ranking e dispersão
    ufnt: dict                       # total, migrados, evadidos (Araguaína + Tocantinópolis)
    periodo: pd.DataFrame            # momento da evasão
    periodo_info: dict
    formas: pd.DataFrame             # formas de evasão (com "Outros")
    formas_agrupadas: list
    turno: pd.DataFrame              # perfil dos evadidos
    turno_origem: str
    insights: list[Insight]


@st.cache_data(
    max_entries=CACHE_FILTROS_MAX,
    ttl=CACHE_FILTROS_TTL,
    show_spinner="Calculando indicadores…",
)
def calcular_painel(versao_arquivo, campi: tuple, cursos: tuple,
                    anos: tuple, tolerancia: int, grupo_estudantil: tuple = ("Geral",)):
    """
    Todos os números do painel para uma combinação de filtros.
    Retorna None quando o filtro não tem alunos.
    """
    base = carregar_base(CAMINHO_ODS, versao_arquivo)
    df = filtrar_base(base, campi, cursos, anos, tolerancia, grupo_estudantil)
    if df.empty:
        return None

    indicadores = calcular_indicadores(df)
    periodo, periodo_info = evasao_por_periodo(df)
    formas, formas_agrupadas = evasao_por_forma(df)
    turno, turno_origem = evasao_por_turno(df)
    por_campus_curso = (
        indicadores.groupby(["CAMPUS", "COD_CURSO", "CURSO"], as_index=False)
        [["EVADIDOS", "TOTAL"]].sum()
    )
    ufnt = df[df["CAMPUS"].isin(CAMPI_UFNT)]["SITUACAO_GRUPO_FINAL"]

    return ResultadosPainel(
        resumo=resumo_geral(df),
        indicadores=indicadores,
        por_ano=contar_por(df, ["ANO_INGRESSO"]).sort_values("ANO_INGRESSO"),
        por_campus=contar_por(df, ["CAMPUS"]),
        por_curso=calcular_tabela_cursos(df),
        ufnt={
            "total": len(ufnt),
            "migrados": int((ufnt == "MIGRADO").sum()),
            "evadidos": int((ufnt == "EVASAO").sum()),
        },
        periodo=periodo,
        periodo_info=periodo_info,
        formas=formas,
        formas_agrupadas=formas_agrupadas,
        turno=turno,
        turno_origem=turno_origem,
        insights=gerar_insights(
            por_campus_curso, periodo, periodo_info,
            contagem_formas(df), turno, turno_origem,
        ),
    )
