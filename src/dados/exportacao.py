"""
EXPORTAÇÃO · geração das planilhas Excel para download

O Excel é escrito linha a linha pelo xlsxwriter em modo "constant_memory"
(cada linha vai para o disco assim que é escrita). Os arquivos são
gerados só no clique e NÃO ficam em cache.
"""

import io

import pandas as pd
import xlsxwriter

from src.config import CAMINHO_ODS, COLUNAS_EXPORTACAO
from src.dados.base import carregar_base, filtrar_base


def _escrever_aba(workbook, df: pd.DataFrame, nome: str, largura_max: int) -> None:
    ws = workbook.add_worksheet(nome)
    negrito = workbook.add_format({"bold": True})
    # Largura pelo maior texto da coluna (amostra das primeiras linhas)
    amostra = df.head(2000)
    for i, col in enumerate(df.columns):
        maior = max([len(str(col))] + [len(str(v)) for v in amostra[col].tolist()])
        ws.set_column(i, i, min(maior + 4, largura_max))
    ws.write_row(0, 0, [str(c) for c in df.columns], negrito)
    ws.freeze_panes(1, 0)
    valores = df.astype(object).where(df.notna(), None)   # vazio → célula em branco
    for n_linha, linha in enumerate(valores.itertuples(index=False, name=None), start=1):
        ws.write_row(n_linha, 0, linha)


def _gerar_xlsx(abas) -> bytes:
    """abas: lista de (DataFrame, nome da aba, largura máxima)."""
    buffer = io.BytesIO()
    workbook = xlsxwriter.Workbook(buffer, {"constant_memory": True})
    for df, nome, largura_max in abas:
        _escrever_aba(workbook, df, nome, largura_max)
    workbook.close()
    return buffer.getvalue()


def gerar_excel_indicadores(df_indicadores: pd.DataFrame) -> bytes:
    """Planilha resumida (aba "Indicadores")."""
    return _gerar_xlsx([(df_indicadores, "Indicadores", 50)])


def gerar_excel_completo(df_indicadores: pd.DataFrame, filtros: tuple, versao_arquivo) -> bytes:
    """Duas abas: "Indicadores" e "Base Filtrada" (registros sem dados pessoais)."""
    base = carregar_base(CAMINHO_ODS, versao_arquivo)
    df_base = filtrar_base(base, *filtros)
    colunas = [c for c in COLUNAS_EXPORTACAO if c in df_base.columns]
    df_base = df_base[colunas].rename(columns=COLUNAS_EXPORTACAO)
    # Categorias → texto simples (o Excel não tem tipo "categoria")
    df_base = df_base.astype({c: str for c in df_base.columns
                              if isinstance(df_base[c].dtype, pd.CategoricalDtype)})
    return _gerar_xlsx([
        (df_indicadores, "Indicadores", 50),
        (df_base, "Base Filtrada", 60),
    ])
