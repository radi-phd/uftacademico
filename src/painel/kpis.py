"""PAINEL · cartões de indicadores (KPIs globais)."""

import streamlit as st

from src.config import (
    ANO_TRANSICAO_UFNT, COR_ACENTO, COR_EVASAO, COR_PRIMARIA, COR_RETENCAO,
    COR_SECUNDARIA, COR_SUCESSO, COR_TEXTO_LEVE,
)
from src.ui.componentes import comparacao_uft, kpi_card


def render_kpis(resumo, tolerancia: int, resumo_uft=None) -> None:
    """
    Linha de cartões com totais e índices do filtro atual.
    `resumo_uft`: resumo da UFT inteira no mesmo período e tolerância.
    Quando informado, os cartões de índice mostram a diferença em p.p.
    """
    r = resumo

    def _conta(parte, total, pct):
        return f"= {parte:,} ÷ {total:,} × 100 = {pct}%"

    def _comparar(campo, maior_e_melhor):
        if resumo_uft is None:
            return ""
        return comparacao_uft(getattr(r, campo), getattr(resumo_uft, campo), maior_e_melhor)

    cartoes = [
        kpi_card(":material/groups:", f"{r.total_alunos:,}", "TOTAL ALUNOS", COR_PRIMARIA, ajuda=(
            "Alunos considerados no filtro atual.\n"
            "Cada aluno conta 1 vez por curso e por ingresso.\n"
            "Não entram: declinantes, falecimentos e encerramentos\n"
            "de mobilidade/intercâmbio. Consulte a aba Entenda os Cálculos.")),
        kpi_card(":material/check_circle:", f"{r.formados_total:,}", "FORMADOS", COR_SUCESSO, f"Sucesso: {r.taxa_sucesso_geral}%", ajuda=(
            "Taxa de Sucesso = Formados ÷ Total × 100\n"
            + _conta(r.formados_total, r.total_alunos, r.taxa_sucesso_geral)),
            comparacao=_comparar("taxa_sucesso_geral", True)),
        kpi_card(":material/trending_down:", f"{r.evadidos_total:,}", "EVADIDOS", COR_EVASAO, f"Evasão: {r.idx_evasao_geral}%", ajuda=(
            "Saíram do curso sem concluir (desistência, desvínculo,\n"
            "cancelamento, jubilamento, transferência, reopção…).\n"
            "Índice de Evasão = Evadidos ÷ Total × 100\n"
            + _conta(r.evadidos_total, r.total_alunos, r.idx_evasao_geral)),
            comparacao=_comparar("idx_evasao_geral", False)),
        kpi_card(":material/schedule:", f"{r.retidos_total:,}", "RETIDOS", COR_RETENCAO, f"Retenção: {r.idx_retencao_geral}%", ajuda=(
            f"Ativos há mais tempo que o prazo do curso + {tolerancia} ano(s).\n"
            "Índice de Retenção = Retidos ÷ Total × 100\n"
            + _conta(r.retidos_total, r.total_alunos, r.idx_retencao_geral)),
            comparacao=_comparar("idx_retencao_geral", False)),
        kpi_card(":material/description:", f"{r.ativos_total:,}", "ATIVOS (no prazo)", COR_ACENTO, ajuda=(
            "Alunos ainda matriculados e dentro do prazo do curso\n"
            "(ou em cursos novos, ainda sem prazo definido).")),
    ]
    if r.migrados_total:
        cartoes.append(kpi_card(":material/sync_alt:", f"{r.migrados_total:,}", "MIGRADOS UFNT", COR_TEXTO_LEVE, f"Migração: {r.idx_migracao_geral}%", ajuda=(
            f"Alunos de Araguaína e Tocantinópolis transferidos para a UFNT em {ANO_TRANSICAO_UFNT}.\n"
            "Continuam no total, mas NÃO contam como evasão nem como sucesso.\n"
            + _conta(r.migrados_total, r.total_alunos, r.idx_migracao_geral))))
    cartoes += [
        kpi_card(":material/location_on:", f"{r.total_campus}", "CAMPUS", COR_PRIMARIA),
        kpi_card(":material/list_alt:", f"{r.total_cursos}", "CURSOS", COR_SECUNDARIA),
    ]
    st.markdown('<div class="kpi-wrapper">' + "".join(cartoes) + "</div>", unsafe_allow_html=True)
    if resumo_uft is not None:
        st.caption(
            "▲▼ Diferença em pontos percentuais (p.p.) para a UFT inteira no mesmo período de "
            "ingresso e com a mesma tolerância. Verde = melhor que a UFT; vermelho = pior."
        )
