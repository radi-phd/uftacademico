"""
ABA "ENTENDA OS CÁLCULOS" (explicação para o usuário leigo)

Todos os exemplos usam os dados do filtro atual da barra lateral.
Para acrescentar uma seção: crie a função em secoes.py e chame-a abaixo.
"""

from src.metodologia.secoes import (
    introducao, secao_analises_evasao, secao_cuidados, secao_formulas,
    secao_ler_painel, secao_quem_entra, secao_retencao, secao_situacoes,
    secao_ufnt,
)
from src.metodologia.textos import CATEGORIAS_DIDATICAS


def mostrar_metodologia(resultados, funil, tolerancia, referencia) -> None:
    """
    Aba didática: explica em linguagem simples de onde vem cada número.
    `resultados`: ResultadosPainel já calculado e em cache.
    """
    total = resultados.resumo.total_alunos
    contagem = resultados.resumo.contagem
    n = {chave: contagem[chave] for chave, *_ in CATEGORIAS_DIDATICAS}

    def pct(valor):
        return round(valor / total * 100, 1) if total else 0.0

    ano_ref, sem_ref = referencia

    introducao()
    secao_situacoes(n, total, pct)
    secao_formulas(n, total, pct)
    secao_quem_entra(funil)
    secao_retencao(tolerancia, ano_ref, sem_ref)
    secao_ufnt(resultados.ufnt)
    secao_ler_painel()
    secao_analises_evasao()
    secao_cuidados()
