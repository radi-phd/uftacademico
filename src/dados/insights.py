"""
AVISOS INTELIGENTES · resumo automático dos resultados

Cada aviso é uma frase gerada a partir dos números já calculados para o
filtro atual (src.dados.resultados). Para criar um aviso novo: escreva
uma função _aviso_xxx(...) que devolva um Insight (ou None, se não se
aplicar) e acrescente-a na lista de gerar_insights().
"""

from dataclasses import dataclass
from html import escape

import pandas as pd

from src.config import TURNO_NAO_IDENTIFICADO


@dataclass(frozen=True)
class Insight:
    icone: str
    texto: str          # pode conter <b>…</b>; valores vindos da base já vêm escapados


def _pct(parte, total) -> float:
    return round(parte / total * 100, 1) if total else 0.0


def _aviso_curso(por_campus_curso: pd.DataFrame):
    """por_campus_curso: CAMPUS, COD_CURSO, CURSO, EVADIDOS, TOTAL."""
    if por_campus_curso.empty or por_campus_curso["EVADIDOS"].max() == 0:
        return None
    topo = por_campus_curso.loc[por_campus_curso["EVADIDOS"].idxmax()]
    n, alunos_curso = int(topo["EVADIDOS"]), int(topo["TOTAL"])
    nome = escape(str(topo["CURSO"]))
    if por_campus_curso["CAMPUS"].nunique() > 1:          # só cita o campus se houver mais de um
        nome += f" ({escape(str(topo['CAMPUS']))})"
    return Insight(
        ":material/location_on:",
        f"O curso com maior número de evasões é <b>{nome}</b>: {n:,} evasões, "
        f"{_pct(n, alunos_curso)}% dos {alunos_curso:,} alunos dele no filtro.",
    )


def _aviso_periodo(por_periodo: pd.DataFrame, info: dict):
    if por_periodo.empty:
        return None
    # O pico é procurado entre os períodos individuais. A barra
    # "Nº ou mais" soma vários semestres e venceria sempre na comparação.
    individuais = por_periodo[~por_periodo["ROTULO"].astype(str).str.endswith("ou mais")]
    candidatos = individuais if individuais["EVASOES"].sum() else por_periodo
    topo = candidatos.loc[candidatos["EVASOES"].idxmax()]
    rotulo = str(topo["ROTULO"])
    if rotulo.endswith("ou mais"):
        onde = f"<b>depois do {int(topo['PERIODO']) - 1}º período</b>"
    else:
        onde = f"no <b>{rotulo} período</b>"
    # Além do pico, quando metade das evasões já aconteceu.
    metade = info.get("metade_ate")
    complemento = (
        f" Metade das evasões acontece até o <b>{metade} período</b>."
        if metade and not str(metade).endswith("ou mais") else ""
    )
    return Insight(
        ":material/schedule:",
        f"O maior número de evasões ocorre {onde}: {int(topo['EVASOES']):,} evasões "
        f"({topo['PERCENTUAL']}% das que têm data de saída).{complemento}",
    )


def _aviso_forma(formas: pd.Series):
    if formas.empty:
        return None
    n = int(formas.iloc[0])
    return Insight(
        ":material/trending_down:",
        f"<b>{escape(str(formas.index[0]))}</b> é a principal forma de evasão: "
        f"{n:,} casos ({_pct(n, int(formas.sum()))}% das evasões).",
    )


def _aviso_turno(por_turno: pd.DataFrame, origem: str):
    identificados = por_turno[por_turno["TURNO"] != TURNO_NAO_IDENTIFICADO]
    if identificados.empty or identificados["EVASOES"].max() == 0:
        return None
    topo = identificados.loc[identificados["EVASOES"].idxmax()]
    nota = " Turno deduzido do código do curso." if origem == "código do curso" else ""
    return Insight(
        ":material/schedule:",
        f"O turno <b>{escape(str(topo['TURNO']).lower())}</b> concentra a maior quantidade de "
        f"alunos evadidos: {int(topo['EVASOES']):,} ({topo['PERCENTUAL']}%).{nota}",
    )


def gerar_insights(por_campus_curso, por_periodo, info_periodo, formas,
                   por_turno, origem_turno) -> list[Insight]:
    """Lista de avisos do filtro atual (na ordem em que aparecem na tela)."""
    if formas.empty:
        return [Insight(":material/check_circle:", "Nenhuma evasão registrada no filtro atual.")]

    avisos = [
        _aviso_curso(por_campus_curso),
        _aviso_periodo(por_periodo, info_periodo),
        _aviso_forma(formas),
        _aviso_turno(por_turno, origem_turno),
    ]
    return [a for a in avisos if a is not None]
