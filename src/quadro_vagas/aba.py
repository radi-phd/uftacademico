"""Aba comparativa de vagas ofertadas e inscritos por processo seletivo."""

from pathlib import Path
import re
import unicodedata

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.config import (
    COR_ACENTO, COR_PRIMARIA, COR_SECUNDARIA, RAIZ_PROJETO,
)

CAMINHO_QUADRO = Path(RAIZ_PROJETO) / "data" / "Quadro_de_Vagas_UFT.xlsx"
PROCESSOS = {
    "VESTIBULAR": ("Vestibular Tradicional", "Vestibular"),
    "SISU": ("SISU", "SISU"),
    "PSEXATO": ("PS Exato", "PS Exato"),
}
SIGLAS_TURNO = {"matutino": "M", "vespertino": "V", "noturno": "N", "integral": "I"}


@st.cache_data(show_spinner="Carregando o quadro de vagas…")
def _carregar_dados(caminho: str, mtime: float) -> pd.DataFrame:
    """Lê as duas fontes sem combinar totais de vestibular com cotas."""
    vestibular = pd.read_excel(caminho, sheet_name="Quadro de Vagas VESTIBULAR")
    vestibular = vestibular.rename(columns={
        "INSCRITOS TOTAL": "INSCRITOS",
        "VAGA OFERTADAS": "VAGAS",
    })
    vestibular["PROCESSO SELETIVO"] = "VESTIBULAR"

    demais = pd.read_excel(caminho, sheet_name="Quadro de Vagas")
    demais = demais.rename(columns={
        "VAGA OFERTADAS": "VAGAS",
    })
    dados = pd.concat([
        vestibular[["ANO", "SEMESTRE", "PROCESSO SELETIVO", "CAMPUS", "CURSO", "GRAU", "TURNO", "VAGAS", "INSCRITOS"]],
        demais[["ANO", "SEMESTRE", "PROCESSO SELETIVO", "CAMPUS", "CURSO", "GRAU", "TURNO", "VAGAS", "INSCRITOS"]],
    ], ignore_index=True)

    for coluna in ("ANO", "SEMESTRE", "VAGAS", "INSCRITOS"):
        dados[coluna] = pd.to_numeric(dados[coluna], errors="coerce")
    dados = dados.dropna(subset=["ANO", "SEMESTRE"])
    dados = dados.loc[dados[["VAGAS", "INSCRITOS"]].notna().any(axis=1)]
    dados["ANO"] = dados["ANO"].astype(int)
    dados["SEMESTRE"] = dados["SEMESTRE"].astype(int)
    dados["PROCESSO SELETIVO"] = dados["PROCESSO SELETIVO"].astype(str).str.strip().str.upper()
    dados["PROCESSO SELETIVO"] = dados["PROCESSO SELETIVO"].replace({"PSEXATO IA": "PSEXATO"})
    return dados


def _serie_semestres(dados: pd.DataFrame, processo: str, separar_ofertas: bool = False) -> pd.DataFrame:
    recorte = dados.loc[dados["PROCESSO SELETIVO"] == processo].copy()
    # Os inscritos históricos dessas modalidades não são completos antes destes marcos.
    if processo == "SISU":
        recorte = recorte.loc[(recorte["ANO"] > 2025) | ((recorte["ANO"] == 2025) & (recorte["SEMESTRE"] >= 1))]
    elif processo == "PSEXATO":
        recorte = recorte.loc[(recorte["ANO"] > 2025) | ((recorte["ANO"] == 2025) & (recorte["SEMESTRE"] >= 2))]

    if recorte.empty:
        return pd.DataFrame(columns=["SEMESTRE_LABEL", "VAGAS", "INSCRITOS", "SERIE"])
    chaves = ["ANO", "SEMESTRE"]
    if separar_ofertas:
        chaves += ["COD_CURSO", "CAMPUS", "CURSO", "GRAU", "TURNO"]
    resumo = recorte.groupby(chaves, as_index=False, sort=True, observed=True).agg(
        VAGAS=("VAGAS", lambda serie: serie.sum(min_count=1) if serie.notna().all() else float("nan")),
        INSCRITOS=("INSCRITOS", lambda serie: serie.sum(min_count=1) if serie.notna().all() else float("nan")),
    )
    resumo["SEMESTRE_LABEL"] = resumo.apply(
        lambda linha: f"{int(linha.ANO)}.{int(linha.SEMESTRE)}", axis=1
    )
    if separar_ofertas:
        resumo["SERIE"] = resumo.apply(
            lambda linha: (
                f"{linha.CURSO} ({linha.COD_CURSO}) · {linha.GRAU} · "
                f"{linha.TURNO} ({SIGLAS_TURNO.get(_normalizar_turno(linha.TURNO), '?')}) · {linha.CAMPUS}"
            ), axis=1
        )
    primeiro_semestre = (2025, 1) if processo == "SISU" else (2025, 2) if processo == "PSEXATO" else (2016, 1)
    periodos = [
        (ano, semestre)
        for ano in range(primeiro_semestre[0], 2027)
        for semestre in (1, 2)
        if (ano, semestre) >= primeiro_semestre
    ]
    if separar_ofertas:
        series = resumo[["COD_CURSO", "CAMPUS", "CURSO", "GRAU", "TURNO", "SERIE"]].drop_duplicates()
        grade = pd.DataFrame(
            [(ano, semestre, *valores) for ano, semestre in periodos
             for valores in series[["COD_CURSO", "CAMPUS", "CURSO", "GRAU", "TURNO", "SERIE"]].itertuples(index=False, name=None)],
            columns=["ANO", "SEMESTRE", "COD_CURSO", "CAMPUS", "CURSO", "GRAU", "TURNO", "SERIE"],
        )
        resumo = grade.merge(resumo, on=["ANO", "SEMESTRE", "COD_CURSO", "CAMPUS", "CURSO", "GRAU", "TURNO", "SERIE"], how="left")
    else:
        grade = pd.DataFrame(periodos, columns=["ANO", "SEMESTRE"])
        resumo = grade.merge(resumo, on=["ANO", "SEMESTRE"], how="left")
    resumo["SEMESTRE_LABEL"] = resumo.apply(
        lambda linha: f"{int(linha.ANO)}.{int(linha.SEMESTRE)}", axis=1
    )
    return resumo


def _grafico(resumo: pd.DataFrame, titulo: str) -> go.Figure:
    figura = go.Figure()
    grupos = [(None, resumo)]
    if "SERIE" in resumo.columns:
        grupos = list(resumo.groupby("SERIE", sort=True, observed=True))
    for serie, dados_serie in grupos:
        sufixo = f" · {serie}" if serie else ""
        figura.add_trace(go.Bar(
            x=dados_serie["SEMESTRE_LABEL"], y=dados_serie["VAGAS"],
            name=f"Vagas ofertadas{sufixo}",
            marker={"color": COR_SECUNDARIA},
            hovertemplate="%{x}<br>Vagas ofertadas: %{y:,.0f}<extra></extra>",
        ))
        figura.add_trace(go.Bar(
            x=dados_serie["SEMESTRE_LABEL"], y=dados_serie["INSCRITOS"],
            name=f"Inscritos{sufixo}",
            marker={"color": COR_ACENTO},
            hovertemplate="%{x}<br>Inscritos: %{y:,.0f}<extra></extra>",
        ))
    figura.update_layout(
        title={"text": titulo, "x": 0.02, "xanchor": "left"},
        xaxis_title="Semestre", yaxis_title="Quantidade",
        barmode="group", bargap=0.2, bargroupgap=0.06,
        hovermode="x unified", template="plotly_white", height=390,
        margin={"l": 20, "r": 20, "t": 60, "b": 25},
        legend={"orientation": "h", "y": 1.12, "x": 0},
        font={"family": "Inter, sans-serif", "color": COR_PRIMARIA},
    )
    figura.update_xaxes(type="category", showgrid=False)
    figura.update_yaxes(rangemode="tozero", gridcolor="#E2E8F0", separatethousands=True)
    return figura


def _normalizar_rotulo(valor: str) -> str:
    texto = unicodedata.normalize("NFKD", str(valor)).encode("ascii", "ignore").decode("ascii")
    texto = texto.casefold().strip()
    texto = re.sub(r"\*+\s*$", "", texto)
    texto = re.sub(r"^(curso de|abi)\s+", "", texto)
    texto = re.sub(r"^tecnologia em\s+", "", texto)
    texto = re.sub(r"\s+(matutino|vespertino|noturno|integral)\s*$", "", texto)
    texto = re.sub(r"\s*\((bacharelado|licenciatura|tecnologico)\)", "", texto)
    texto = re.sub(r"[^a-z0-9]+", " ", texto).strip()
    if texto in {"interdisciplinar em inteligencia artificial", "inteligencia artificial"}:
        return "inteligencia artificial"
    return texto


def _chave_curso_ampla(valor: str) -> str:
    texto = unicodedata.normalize("NFKD", str(valor)).encode("ascii", "ignore").decode("ascii")
    texto = re.sub(r"\*+\s*$", "", texto)
    texto = re.sub(r"^(curso de|abi)\s+", "", texto, flags=re.IGNORECASE)
    texto = re.sub(r"^tecnologia em\s+", "", texto, flags=re.IGNORECASE)
    texto = re.sub(r"\s+(matutino|vespertino|noturno|integral)\s*$", "", texto, flags=re.IGNORECASE)
    texto = re.sub(r"\([^)]*\)", " ", texto)
    return _normalizar_rotulo(texto)


def _normalizar_grau(valor: str) -> str:
    chave = _normalizar_rotulo(valor)
    return {"tecnologico": "tecnologico", "tecnologia": "tecnologico"}.get(chave, chave)


def _grau_do_nome(valor: str) -> str:
    texto = unicodedata.normalize("NFKD", str(valor)).encode("ascii", "ignore").decode("ascii").casefold()
    return next((grau for grau in ("bacharelado", "licenciatura", "tecnologico")
                 if re.search(rf"\b{grau}\b", texto)), "")


def _normalizar_turno(valor: str) -> str:
    return _normalizar_rotulo(valor)


def _aplicar_filtros(dados: pd.DataFrame, filtros, base) -> pd.DataFrame:
    """Cruza as ofertas com códigos do ODS e aplica campus e curso sem inferência fuzzy."""
    campi_base = {_normalizar_rotulo(campi) for campi in base.campi}
    recorte = dados.loc[dados["CAMPUS"].map(_normalizar_rotulo).isin(campi_base)].copy()
    if filtros.campi:
        campi_sel = {_normalizar_rotulo(campi) for campi in filtros.campi}
        recorte = recorte.loc[
            recorte["CAMPUS"].map(_normalizar_rotulo).isin(campi_sel)
        ]

    if filtros.cursos:
        colunas = ["COD_CURSO", "CURSO", "CAMPUS"]
        if "TURNO" in base.df.columns:
            colunas.append("TURNO")
        catalogo = base.df[colunas].drop_duplicates().copy()
        catalogo["CHAVE_CURSO"] = catalogo["CURSO"].map(_normalizar_rotulo)
        catalogo["CHAVE_CURSO_AMPLA"] = catalogo["CURSO"].map(_chave_curso_ampla)
        catalogo["CHAVE_CAMPUS"] = catalogo["CAMPUS"].map(_normalizar_rotulo)
        catalogo["CHAVE_TURNO"] = (
            catalogo["TURNO"].map(_normalizar_turno)
            if "TURNO" in catalogo.columns
            else catalogo["COD_CURSO"].astype(str).str[2].map(
                {"M": "matutino", "V": "vespertino", "N": "noturno", "I": "integral"}
            )
        )
        recorte["CHAVE_CURSO"] = recorte["CURSO"].map(_normalizar_rotulo)
        recorte["CHAVE_CURSO_AMPLA"] = recorte["CURSO"].map(_chave_curso_ampla)
        recorte["CHAVE_CAMPUS"] = recorte["CAMPUS"].map(_normalizar_rotulo)
        recorte["CHAVE_TURNO"] = recorte["TURNO"].map(_normalizar_turno)
        recorte["CHAVE_GRAU"] = recorte["GRAU"].map(_normalizar_grau)

        # Quando o ODS explicita a formação no nome do curso, compara com o
        # grau registrado no quadro. O sufixo do código não é usado para
        # inferir grau: se houver mais de um candidato, a linha fica sem vínculo.
        catalogo["CHAVE_GRAU"] = catalogo["CURSO"].map(_grau_do_nome)

        chaves = ["CHAVE_CAMPUS", "CHAVE_TURNO"]
        identidade = catalogo[[*chaves, "CHAVE_CURSO", "CHAVE_CURSO_AMPLA", "COD_CURSO", "CHAVE_GRAU"]].drop_duplicates()
        identidade = identidade.rename(columns={"CHAVE_GRAU": "GRAU_CATALOGO"})
        recorte["_ID_LINHA"] = range(len(recorte))

        def filtrar_por_grau(candidatos: pd.DataFrame) -> pd.DataFrame:
            candidatos_validos = candidatos.loc[candidatos["COD_CURSO"].notna()].copy()
            ids_com_grau_explicito = set(
                candidatos_validos.loc[candidatos_validos["GRAU_CATALOGO"].ne(""), "_ID_LINHA"]
            )
            grau_da_origem = candidatos_validos["CHAVE_GRAU"]
            grau_do_catalogo = candidatos_validos["GRAU_CATALOGO"]
            tem_grau_explicito = candidatos_validos["_ID_LINHA"].isin(ids_com_grau_explicito)
            sem_grau_na_origem = grau_da_origem.eq("")
            grau_compativel = grau_do_catalogo.eq(grau_da_origem)
            grau_desconhecido_sem_alternativa = (
                ~tem_grau_explicito & grau_do_catalogo.eq("")
            )
            manter = sem_grau_na_origem | (tem_grau_explicito & grau_compativel) | grau_desconhecido_sem_alternativa
            return candidatos_validos.loc[manter]

        exatos = recorte.merge(
            identidade, on=[*chaves, "CHAVE_CURSO"], how="left", validate="many_to_many",
        )
        exatos = filtrar_por_grau(exatos)
        ids_com_match_exato = set(exatos["_ID_LINHA"])
        ids_sem_match_exato = set(recorte["_ID_LINHA"]) - ids_com_match_exato
        if ids_sem_match_exato:
            ampliados = recorte.loc[recorte["_ID_LINHA"].isin(ids_sem_match_exato)].merge(
                identidade, on=[*chaves, "CHAVE_CURSO_AMPLA"], how="left", validate="many_to_many",
            )
            ampliados = filtrar_por_grau(ampliados)
            exatos = pd.concat([exatos, ampliados], ignore_index=True)
        exatos = exatos.dropna(subset=["COD_CURSO"])
        candidatos_por_linha = exatos.groupby("_ID_LINHA")["COD_CURSO"].transform("nunique")
        exatos = exatos.loc[candidatos_por_linha == 1]
        recorte = exatos
        recorte = recorte.loc[recorte["COD_CURSO"].isin(filtros.cursos)]
    return recorte


def render_quadro_vagas(filtros, base) -> None:
    """Desenha as séries independentes de cada processo seletivo."""
    st.markdown("### Vagas ofertadas e inscritos por semestre")
    st.info("Dados coletados entre 2016 e 2026.", icon=":material/info:")
    st.caption(
        "Valores agregados por modalidade conforme os filtros selecionados. "
        "Lacunas indicam semestres sem registro na planilha e não são preenchidas com zero; "
        "a fonte não permite distinguir, nesses casos, falta de oferta de falta de dado."
    )
    if not CAMINHO_QUADRO.is_file():
        st.error(f"Planilha do quadro de vagas não encontrada: {CAMINHO_QUADRO}")
        return

    try:
        dados = _carregar_dados(str(CAMINHO_QUADRO), CAMINHO_QUADRO.stat().st_mtime)
    except Exception as erro:
        st.error(f"Não foi possível ler a planilha do quadro de vagas: {erro}")
        return

    dados = _aplicar_filtros(dados, filtros, base)
    if filtros.cursos and dados.empty:
        st.warning(
            "Não há registros da planilha que possam ser associados com segurança "
            "ao(s) código(s) selecionado(s), considerando nome, campus, grau e turno. "
            "A fonte não contém códigos de curso; nomes genéricos ou ambíguos não são atribuídos."
        )
    if filtros.campi or filtros.cursos:
        partes = []
        if filtros.campi:
            partes.append("campus: " + ", ".join(filtros.campi))
        if filtros.cursos:
            partes.append(f"curso(s): {len(filtros.cursos)} selecionado(s)")
        st.caption("Filtro aplicado — " + "; ".join(partes) + ".")
        if filtros.cursos:
            st.caption(
                "O XLSX não contém códigos de curso. Os registros só são atribuídos quando "
                "nome, campus, grau e turno resultam em um código único; ambiguidades são omitidas."
            )

    for codigo, (titulo, _) in PROCESSOS.items():
        resumo = _serie_semestres(dados, codigo, separar_ofertas=bool(filtros.cursos))
        if resumo.empty:
            st.info(f"Ainda não há dados de {titulo} disponíveis na planilha.")
            continue
        with st.container(border=True):
            st.plotly_chart(_grafico(resumo, titulo), use_container_width=True)

    st.caption(
        "Fonte: Quadro_de_Vagas_UFT.xlsx. Vestibular usa a coluna “INSCRITOS TOTAL”; "
        "SISU e PS Exato (incluindo PS Exato IA) usam “INSCRITOS” da aba geral. "
        "SISU exibido desde 2025.1 e PS Exato desde 2025.2."
    )
