"""
LEITURA DO ARQUIVO ODS COM PARSER SAX
(Evita carregar >500 MB de XML diretamente em memória)

Guarda só as colunas usadas nos cálculos (COLUNAS_OBRIGATORIAS e
COLUNAS_OPCIONAIS) e uma "impressão digital" de cada linha inteira, sem
dados pessoais, para achar cópias exatas sem manter tudo na memória.
"""

import xml.sax
import zipfile

import pandas as pd

from src.config import (
    CAMPUS_UFT, COLUNAS_OBRIGATORIAS, COLUNAS_OPCIONAIS, COLUNAS_PESSOAIS,
)
from src.rotulos import nome_curso_sem_campus


class ODSHandler(xml.sax.ContentHandler):
    """
    Lê o content.xml de um arquivo ODS linha a linha via SAX.

    A 1ª linha é o cabeçalho. Das demais, guarda apenas as colunas
    desejadas (self.rows) e uma impressão digital da linha inteira sem
    dados pessoais (self.hashes).
    """

    def __init__(self, colunas_desejadas):
        super().__init__()
        self.colunas_desejadas = colunas_desejadas
        self.in_text = False
        self.current_row = []
        self.current_text = ""
        self.repeat_count = 1
        self.header = None
        self.colunas = []
        self.idx_guardar = []
        self.idx_hash = []
        self.min_len = 0
        self.rows = []
        self.hashes = []

    # ---- SAX callbacks ----

    def startElement(self, name, attrs):
        if name == "table:table-row":
            self.current_row = []

        elif name == "table:table-cell":
            self.current_text = ""
            rep = attrs.get("table:number-columns-repeated", "1")
            try:
                rc = int(rep)
                self.repeat_count = rc if rc <= 50 else 1
            except ValueError:
                self.repeat_count = 1

        elif name == "text:p":
            self.in_text = True

    def characters(self, content):
        if self.in_text:
            self.current_text += content

    def endElement(self, name):
        if name == "text:p":
            self.in_text = False

        elif name == "table:table-cell":
            self.current_row.extend([self.current_text] * self.repeat_count)
            self.current_text = ""
            self.repeat_count = 1

        elif name == "table:table-row":
            row = self.current_row
            self.current_row = []
            # Remove células vazias à direita
            while row and row[-1] == "":
                row.pop()
            if not row:
                return
            if self.header is None:
                self._definir_cabecalho(row)
                return
            if len(row) < self.min_len:        # descarta linhas muito curtas
                return
            n = len(self.header)
            row = [c.strip() for c in (row + [""] * n)[:n]]
            self.rows.append(tuple(row[i] for i in self.idx_guardar))
            self.hashes.append(hash(tuple(row[i] for i in self.idx_hash)))

    def _definir_cabecalho(self, header):
        # Renomeia colunas duplicadas (COL, COL.1, COL.2…)
        vistos = {}
        nomes = []
        for c in (h.strip() for h in header):
            if c in vistos:
                vistos[c] += 1
                nomes.append(f"{c}.{vistos[c]}")
            else:
                vistos[c] = 0
                nomes.append(c)
        self.header = nomes
        self.min_len = max(5, len(nomes) // 3)
        self.colunas = [c for c in nomes if c in self.colunas_desejadas]
        self.idx_guardar = [nomes.index(c) for c in self.colunas]
        self.idx_hash = [i for i, c in enumerate(nomes) if c not in COLUNAS_PESSOAIS]


def carregar_ods(caminho: str) -> tuple[pd.DataFrame, pd.Series]:
    """
    Abre o arquivo ODS e retorna (DataFrame enxuto, impressão digital de
    cada linha), já restrito aos campi da UFT e com os tipos convertidos.
    Sem cache próprio: quem guarda o resultado é src.dados.base.
    """
    with zipfile.ZipFile(caminho, "r") as zf:
        with zf.open("content.xml") as xml_file:
            handler = ODSHandler(set(COLUNAS_OBRIGATORIAS + COLUNAS_OPCIONAIS))
            parser = xml.sax.make_parser()
            parser.setContentHandler(handler)
            parser.parse(xml_file)

    if not handler.rows:
        raise ValueError("Nenhuma linha encontrada no arquivo ODS.")

    colunas_ausentes = sorted(set(COLUNAS_OBRIGATORIAS) - set(handler.colunas))
    if colunas_ausentes:
        raise ValueError(
            "Colunas obrigatórias ausentes no ODS: " + ", ".join(colunas_ausentes)
        )

    df = pd.DataFrame.from_records(handler.rows, columns=handler.colunas)
    impressao = pd.Series(handler.hashes, dtype="int64")
    del handler

    # Mantém apenas campus válidos da UFT
    manter = df["CAMPUS"].isin(CAMPUS_UFT).to_numpy()
    df = df.loc[manter].reset_index(drop=True)
    impressao = impressao.loc[manter].reset_index(drop=True)

    # Conversão de tipos (aceita vírgula decimal: "4,5")
    for col in ["ANO_INGRESSO", "ANO_EVASAO", "DURAÇÃO-SEM", "DURAÇÃO-ANO"]:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col].astype(str).str.replace(",", ".", regex=False),
                errors="coerce",
            )

    # Corrige nomes incompletos e elimina a cidade repetida no nome.
    # Calculado uma vez por combinação distinta (e não por linha).
    trios = df[["COD_CURSO", "CURSO", "CAMPUS"]].drop_duplicates()
    trios["CURSO_NOVO"] = [
        nome_curso_sem_campus(codigo, curso, campus)
        for codigo, curso, campus in trios.itertuples(index=False)
    ]
    df["CURSO"] = df.merge(
        trios, on=["COD_CURSO", "CURSO", "CAMPUS"], how="left"
    )["CURSO_NOVO"].to_numpy()

    return df, impressao
