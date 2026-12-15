"""PRAZOS DOS CURSOS E DETECÇÃO DE RETENÇÃO"""

import numpy as np
import pandas as pd

from src.config import (
    INGRESSO_REGULAR, MIN_FORMADOS_PARA_ESTIMAR, PRAZO_MAX_SEM, PRAZO_MIN_SEM,
    PRAZOS_OFICIAIS, SITUACOES_SUCESSO,
)


def estimar_prazos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Define o prazo (em semestres) de cada curso.

    1. PRAZOS_OFICIAIS[código], se informado  → fonte "Oficial (PPC)"
    2. senão, estimado dos formados do curso    → fonte "Estimado dos formados"
       = menor DURAÇÃO-SEM com ≥ 10% dos formados de ingresso regular
         (PS/SISU), exigindo ≥ MIN_FORMADOS_PARA_ESTIMAR formados e
         resultado entre PRAZO_MIN_SEM e PRAZO_MAX_SEM.
    3. senão, o prazo de um curso EQUIVALENTE no mesmo campus, quando
       houver um único valor possível:
         a) mesmo nome de curso (ex.: código novo de um curso antigo);
         b) mesma família de código — 2 primeiros dígitos
            (ex.: Letras Núcleo Comum 44M600NC ↔ habilitações 44M601P).
    4. senão → prazo vazio (NaN), fonte "Sem prazo": o ativo não é
       classificado como retido (não há como saber).

    Retorna DataFrame: CAMPUS, COD_CURSO, PRAZO_SEM, PRAZO_FONTE, FORMADOS_USADOS
    """
    cursos = df[["CAMPUS", "COD_CURSO", "CURSO"]].drop_duplicates(["CAMPUS", "COD_CURSO"])
    formados = df[
        df["FORMAEVASAO"].isin(SITUACOES_SUCESSO)
        & df["FORMAINGRESSO"].astype(str).str.match(INGRESSO_REGULAR)
        & df["DURAÇÃO-SEM"].notna()
    ]

    def primeiro_pico(duracoes):
        contagem = duracoes.value_counts().sort_index()
        candidatos = contagem[contagem >= 0.10 * len(duracoes)]
        return candidatos.index.min() if len(candidatos) else float("nan")

    est = (
        formados.groupby(["CAMPUS", "COD_CURSO"])["DURAÇÃO-SEM"]
        .agg(FORMADOS_USADOS="size", ESTIMADO=primeiro_pico)
        .reset_index()
    )
    prazos = cursos.merge(est, on=["CAMPUS", "COD_CURSO"], how="left")
    prazos["FORMADOS_USADOS"] = prazos["FORMADOS_USADOS"].fillna(0).astype(int)
    valido = (
        prazos["FORMADOS_USADOS"].ge(MIN_FORMADOS_PARA_ESTIMAR)
        & prazos["ESTIMADO"].between(PRAZO_MIN_SEM, PRAZO_MAX_SEM)
    )
    prazos["PRAZO_SEM"] = prazos["ESTIMADO"].where(valido)
    prazos["PRAZO_FONTE"] = valido.map({True: "Estimado dos formados", False: "Sem prazo"})

    # Curso equivalente no mesmo campus (só quando o valor é único).
    prazos["FAMILIA"] = prazos["COD_CURSO"].astype(str).str[:2]
    com_prazo = prazos[prazos["PRAZO_SEM"].notna()]
    for chave, rotulo in [("CURSO", "mesmo nome"), ("FAMILIA", "mesma família de código")]:
        unicos = com_prazo.groupby(["CAMPUS", chave])["PRAZO_SEM"].agg(["nunique", "first"])
        unicos = unicos[unicos["nunique"] == 1]["first"]
        sem = prazos["PRAZO_SEM"].isna()
        achado = pd.Series(
            [unicos.get((c, k)) for c, k in zip(prazos["CAMPUS"], prazos[chave])],
            index=prazos.index,
        )
        usar = sem & achado.notna()
        prazos.loc[usar, "PRAZO_SEM"] = achado[usar]
        prazos.loc[usar, "PRAZO_FONTE"] = f"Curso equivalente ({rotulo})"

    oficial = prazos["COD_CURSO"].map(PRAZOS_OFICIAIS)
    prazos.loc[oficial.notna(), "PRAZO_SEM"] = oficial
    prazos.loc[oficial.notna(), "PRAZO_FONTE"] = "Oficial (PPC)"
    return prazos.drop(columns=["ESTIMADO", "FAMILIA", "CURSO"])


def semestre_referencia(df: pd.DataFrame) -> tuple[int, int]:
    """Último semestre registrado na base (ingresso ou saída) → (ano, semestre)."""
    per_ing = pd.to_numeric(df["PERIODO_INGRESSO"], errors="coerce").fillna(1)
    per_sai = pd.to_numeric(df["PERIODO_EVASAO"], errors="coerce").fillna(1)
    codigo = max(
        (df["ANO_INGRESSO"] * 10 + per_ing).max(),
        (df["ANO_EVASAO"] * 10 + per_sai).max(),
    )
    return int(codigo // 10), int(codigo % 10)


def tempo_no_curso(df: pd.DataFrame, referencia: tuple[int, int]) -> pd.Series:
    """
    Semestres desde o ingresso até o semestre de referência, contando o
    semestre de entrada:

        tempo = 2 × (ano_ref − ANO_INGRESSO) + (sem_ref − PERIODO_INGRESSO) + 1

    Não depende da tolerância, por isso é calculado uma vez na base.
    """
    ano_ref, sem_ref = referencia
    per_ing = pd.to_numeric(df["PERIODO_INGRESSO"], errors="coerce").fillna(1)
    return 2 * (ano_ref - df["ANO_INGRESSO"]) + (sem_ref - per_ing) + 1


def situacao_final(df: pd.DataFrame, anos_tolerancia: int) -> np.ndarray:
    """
    SITUACAO_GRUPO com a retenção aplicada (só nas linhas do filtro,
    uma comparação vetorizada, sem recarregar a base):

        RETIDO se ATIVO e TEMPO_SEM > PRAZO_SEM + 2 × anos_tolerancia

    Ativos de cursos sem prazo (PRAZO_SEM vazio) continuam ATIVO.
    """
    retido = (
        df["SITUACAO_GRUPO"].eq("ATIVO")
        & df["PRAZO_SEM"].notna()
        & df["TEMPO_SEM"].gt(df["PRAZO_SEM"] + 2 * anos_tolerancia)
    )
    return np.where(retido.to_numpy(), "RETIDO", df["SITUACAO_GRUPO"].astype(str).to_numpy())
