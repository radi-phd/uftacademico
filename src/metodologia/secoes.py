"""METODOLOGIA · uma função por seção da aba "Entenda os Cálculos"."""

from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.config import (
    ANO_TRANSICAO_UFNT, COR_BORDA, COR_EVASAO, COR_PRIMARIA, COR_SUCESSO,
    COR_TEXTO, COR_TEXTO_LEVE, LIMIAR_TURMA_EM_ANDAMENTO, SITUACOES_ATIVO,
    SITUACOES_EVASAO, SITUACOES_FORA_DO_CALCULO, SITUACOES_MIGRACAO,
    SITUACOES_SUCESSO,
)
from src.metodologia.textos import CATEGORIAS_DIDATICAS, EXPLICA_FORA
from src.ui.componentes import caixa_explicativa, materializar_icones, secao
from src.ui.tema import LAYOUT_BASE


def introducao() -> None:
    """Texto de abertura da aba."""
    caixa_explicativa(
        "Este painel responde a uma pergunta simples: <b>o que aconteceu com os alunos que "
        "entraram em cada curso da UFT?</b> Cada aluno é acompanhado até a situação registrada "
        "no relatório 16.11.03a e colocado em <b>uma</b> de cinco situações. Os índices mostram "
        "quanto cada situação representa do total.<br><br>"
        ":material/info: <b>Todos os exemplos desta página usam os números do filtro escolhido agora na barra "
        "lateral.</b> Mude o filtro e as contas mudam junto."
    )


def secao_situacoes(n, total, pct) -> None:
    """1. As cinco situações possíveis de um aluno"""
    secao("1. As cinco situações possíveis de um aluno")
    cartoes = []
    for chave, icone, nome, cor, significado, sistema in CATEGORIAS_DIDATICAS:
        cartoes.append(
            f'<div style="background:white;border:1px solid {COR_BORDA};border-left:6px solid {cor};'
            f'border-radius:12px;padding:14px 16px;flex:1;min-width:200px;">'
            f'<div style="font-size:1.3rem;">{icone} <b style="color:{COR_PRIMARIA};font-size:1rem;">{nome}</b></div>'
            f'<div style="font-family:\'Plus Jakarta Sans\',sans-serif;font-size:1.5rem;font-weight:800;color:{cor};margin:4px 0;">'
            f'{n[chave]:,} <span style="font-size:0.9rem;color:{COR_TEXTO_LEVE};">({pct(n[chave])}%)</span></div>'
            f'<div style="font-size:0.85rem;color:{COR_TEXTO};">{significado}</div>'
            f'<div style="font-size:0.72rem;color:{COR_TEXTO_LEVE};margin-top:6px;">'
            f'<b>No sistema:</b> {sistema}</div></div>'
        )
    st.markdown(materializar_icones('<div class="kpi-wrapper">' + "".join(cartoes) + "</div>"), unsafe_allow_html=True)

    # Barra 100%: mostra visualmente como o total se divide.
    fig = go.Figure()
    for chave, icone, nome, cor, *_ in CATEGORIAS_DIDATICAS:
        if n[chave]:
            fig.add_trace(go.Bar(
                y=["Total"], x=[pct(n[chave])], orientation="h", name=nome,
                marker_color=cor, text=f"{pct(n[chave])}%", textposition="inside",
                insidetextanchor="middle",
                hovertemplate=f"{nome}: {n[chave]:,} alunos ({pct(n[chave])}%)<extra></extra>",
            ))
    fig.update_layout(**LAYOUT_BASE)
    fig.update_layout(barmode="stack", height=170, showlegend=True,
                      legend=dict(orientation="h", y=-0.35, traceorder="normal"),
                      xaxis=dict(range=[0, 100], ticksuffix="%"), yaxis=dict(visible=False))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    soma = " + ".join(f"{n[c]:,}" for c, *_ in CATEGORIAS_DIDATICAS)
    st.caption(f"As cinco situações somam o total: {soma} = {total:,} alunos (100%). "
               "Nenhum aluno fica de fora e nenhum é contado duas vezes.")


def secao_formulas(n, total, pct) -> None:
    """2. As fórmulas"""
    secao("2. As fórmulas")
    caixa_explicativa(
        "Todo índice do painel é uma <b>proporção</b>: pega-se uma parte dos alunos, divide-se "
        "pelo total e multiplica-se por 100. O resultado responde à pergunta "
        "<b>“de cada 100 alunos que entraram, quantos…?”</b>"
    )
    c1, c2 = st.columns(2)
    with c1:
        st.latex(r"\text{Taxa de Sucesso} = \frac{\text{Formados}}{\text{Total de alunos}} \times 100")
        st.latex(r"\text{Índice de Evasão} = \frac{\text{Evadidos}}{\text{Total de alunos}} \times 100")
    with c2:
        st.latex(r"\text{Índice de Retenção} = \frac{\text{Retidos}}{\text{Total de alunos}} \times 100")
        st.latex(r"\text{Migração UFNT} = \frac{\text{Migrados}}{\text{Total de alunos}} \times 100")

    st.markdown("**Aplicando ao filtro atual:**")
    exemplos = pd.DataFrame([
        {"Índice": "Taxa de Sucesso", "Conta": f"{n['SUCESSO']:,} ÷ {total:,} × 100", "Resultado": f"{pct(n['SUCESSO'])}%"},
        {"Índice": "Índice de Evasão", "Conta": f"{n['EVASAO']:,} ÷ {total:,} × 100", "Resultado": f"{pct(n['EVASAO'])}%"},
        {"Índice": "Índice de Retenção", "Conta": f"{n['RETIDO']:,} ÷ {total:,} × 100", "Resultado": f"{pct(n['RETIDO'])}%"},
        {"Índice": "Migração UFNT", "Conta": f"{n['MIGRADO']:,} ÷ {total:,} × 100", "Resultado": f"{pct(n['MIGRADO'])}%"},
    ])
    st.dataframe(exemplos, width="stretch", hide_index=True)
    caixa_explicativa(
        f":material/info: <b>Em linguagem do dia a dia:</b> de cada 100 alunos deste filtro, "
        f"<b>{pct(n['SUCESSO'])}</b> se formaram, <b>{pct(n['EVASAO'])}</b> saíram sem concluir, "
        f"<b>{pct(n['RETIDO'])}</b> estão atrasados, <b>{pct(n['ATIVO'])}</b> estão cursando no prazo"
        + (f" e <b>{pct(n['MIGRADO'])}</b> foram transferidos para a UFNT." if n["MIGRADO"] else ".")
        + "<br><br>Os gráficos por ano, campus e curso usam <b>a mesma fórmula</b>, só que aplicada "
        "a cada grupo separadamente (por exemplo, só os alunos que entraram em 2018)."
    )


def secao_quem_entra(funil) -> None:
    """3. Quem entra na conta"""
    secao("3. Quem entra na conta")
    caixa_explicativa(
        "A unidade de contagem é a <b>entrada</b>: <b>um aluno, em um curso, em um ano/semestre de "
        "ingresso</b>. Na prática:<br>"
        "• O aluno que <b>trocou de curso</b> aparece nos dois cursos, porque teve uma história em cada um "
        "(saiu de um, entrou no outro).<br>"
        "• O aluno que <b>saiu e voltou</b> ao mesmo curso em outro ano aparece nas duas turmas.<br>"
        "• <b>Linhas repetidas</b> do relatório (a mesma entrada registrada duas vezes) são contadas "
        "<b>uma única vez</b>. Quando as linhas repetidas discordam, vale a que tem “Formado” ou, "
        "não havendo, a situação mais recente."
    )
    passos = [
        (":material/description:", "Linhas no relatório 16.11.03a", f"{funil['lidas']:,}", COR_PRIMARIA),
        (":material/remove:", "Cópias idênticas (mesma linha duas vezes)", f":material/remove: {funil['copias']:,}", COR_TEXTO_LEVE),
        (":material/remove:", "Repetições da mesma entrada com dados diferentes", f":material/remove: {funil['repetidas']:,}", COR_TEXTO_LEVE),
    ]
    for situacao, qtd in sorted(funil["fora"].items(), key=lambda x: -x[1]):
        motivo = EXPLICA_FORA.get(situacao, "situação não prevista nas regras")
        passos.append((":material/remove:", f"{situacao} <span style='color:{COR_TEXTO_LEVE};'>— {motivo}</span>",
                       f":material/remove: {qtd:,}", COR_TEXTO_LEVE))
    passos.append((":material/check_circle:", "<b>Alunos considerados nos cálculos</b>", f"<b>{funil['usadas']:,}</b>", COR_SUCESSO))
    linhas = "".join(
        f'<div style="display:flex;justify-content:space-between;gap:12px;padding:7px 4px;'
        f'border-bottom:1px solid {COR_BORDA};font-size:0.88rem;">'
        f'<span>{icone} {texto}</span><span style="color:{cor};white-space:nowrap;">{valor}</span></div>'
        for icone, texto, valor, cor in passos
    )
    caixa_explicativa(linhas)
    st.caption("Esta conta é da base inteira, antes dos filtros da barra lateral.")


def secao_retencao(tolerancia, ano_ref, sem_ref) -> None:
    """4. Como a retenção é medida"""
    secao("4. Como a retenção é medida")
    limite_extra = 2 * tolerancia
    tempo_ex = 2 * (ano_ref - 2019) + (sem_ref - 1) + 1
    limite_ex = 8 + limite_extra
    caixa_explicativa(
        "Um aluno é <b>retido</b> quando ainda está matriculado, mas já passou do tempo esperado para se formar. "
        "São três passos:<br><br>"
        "<b>① Prazo do curso</b> (em semestres). Vem do PPC quando informado no código "
        "(<code>PRAZOS_OFICIAIS</code>). Quando não está informado, é estimado pelos próprios formados do curso: "
        "é a menor duração em que se formaram pelo menos 10% dos alunos que entraram por processo seletivo. "
        "Por exemplo, Medicina fica com 12 semestres, Direito com 10 e Administração com 8.<br>"
        f"<b>② Tempo no curso</b>: semestres desde o ingresso até <b>{ano_ref}.{sem_ref}</b>, o último "
        "semestre registrado na base, contando o semestre de entrada.<br>"
        f"<b>③ Regra</b>: retido se o tempo for maior que <b>prazo + tolerância</b>. A tolerância está em "
        f"<b>{tolerancia} ano(s) = {limite_extra} semestre(s)</b> e pode ser mudada na barra lateral "
        "(item “:material/settings: Ajuste da retenção”)."
    )
    st.latex(r"\text{Tempo} = 2 \times (\text{ano}_{ref} - \text{ano}_{ingresso}) + "
             r"(\text{semestre}_{ref} - \text{semestre}_{ingresso}) + 1")
    caixa_explicativa(
        f":material/calculate: <b>Exemplo:</b> aluno que entrou em <b>2019.1</b> num curso de <b>8 semestres</b>, ainda matriculado.<br>"
        f"Tempo = 2 × ({ano_ref} − 2019) + ({sem_ref} − 1) + 1 = <b>{tempo_ex} semestres</b>.<br>"
        f"Limite = 8 + {limite_extra} = <b>{limite_ex} semestres</b>.<br>"
        + (f"Como {tempo_ex} &gt; {limite_ex}, ele é <b>retido</b>." if tempo_ex > limite_ex
           else f"Como {tempo_ex} ≤ {limite_ex}, ele está <b>no prazo</b>.")
    )


def secao_ufnt(ufnt) -> None:
    """5. Araguaína e Tocantinópolis: a transição para a UFNT"""
    secao("5. Araguaína e Tocantinópolis: a transição para a UFNT")
    caixa_explicativa(
        f"Em {ANO_TRANSICAO_UFNT}, os campi de <b>Araguaína</b> e <b>Tocantinópolis</b> passaram a formar a "
        "<b>Universidade Federal do Norte do Tocantins (UFNT)</b>, e os alunos desses campi foram "
        "transferidos automaticamente.<br><br>"
        "Esses alunos <b>não abandonaram o curso</b>, então não contam como evasão. Eles também <b>não se formaram "
        "na UFT</b>, então não contam como sucesso. Por isso formam uma situação própria, "
        "<b>Migrado para a UFNT</b>, e <b>continuam no total</b>, porque eram alunos da UFT até a transição."
    )
    if ufnt["total"]:
        tot_u, mig_u, ev_u = ufnt["total"], ufnt["migrados"], ufnt["evadidos"]
        errado = round(ev_u / (tot_u - mig_u) * 100, 1) if tot_u > mig_u else 100.0
        certo = round(ev_u / tot_u * 100, 1)
        col_e, col_c = st.columns(2)
        with col_e:
            caixa_explicativa(
                f":material/error: <b>Se tirássemos os migrados do total</b><br>"
                f"{ev_u:,} ÷ ({tot_u:,} − {mig_u:,}) × 100 = "
                f"<b style='color:{COR_EVASAO};font-size:1.3rem;'>{errado}%</b> de evasão<br>"
                f"<span style='font-size:0.8rem;color:{COR_TEXTO_LEVE};'>Sobrariam quase só os alunos que já "
                "tinham saído antes da transição, e a evasão ficaria inflada (em alguns cursos, 100%).</span>"
            )
        with col_c:
            caixa_explicativa(
                f":material/check_circle: <b>Mantendo os migrados no total (usado no painel)</b><br>"
                f"{ev_u:,} ÷ {tot_u:,} × 100 = "
                f"<b style='color:{COR_SUCESSO};font-size:1.3rem;'>{certo}%</b> de evasão<br>"
                f"<span style='font-size:0.8rem;color:{COR_TEXTO_LEVE};'>Mostra a evasão real enquanto esses "
                "alunos estavam na UFT.</span>"
            )
        st.caption(
            "Números de Araguaína e Tocantinópolis dentro do filtro atual. Nas turmas que entraram de 2022 "
            "a 2024 nesses campi, quase todos os alunos migraram. Por isso a taxa de sucesso dessas turmas "
            "é baixa: elas não tiveram tempo de se formar na UFT."
        )
    else:
        st.caption("O filtro atual não inclui Araguaína nem Tocantinópolis.")


def secao_ler_painel() -> None:
    """6. Como ler cada parte do painel"""
    secao("6. Como ler cada parte do painel")
    caixa_explicativa(
        ":material/analytics: <b>Velocímetros</b>: os três índices do filtro inteiro. Quanto mais cheio, maior o percentual.<br>"
        ":material/label: <b>Resumo dos filtros</b> (logo abaixo do título): mostra o que está sendo olhado. "
        "O botão <b>:material/restart_alt: Limpar</b> da barra lateral volta tudo ao padrão.<br>"
        "▲▼ <b>Comparação com a UFT</b>: quando o filtro olha só parte da UFT (um campus ou curso), os "
        "cartões do topo mostram a diferença, em pontos percentuais, para a UFT inteira no mesmo período. "
        "Verde = melhor que a UFT; vermelho = pior.<br>"
        ":material/trending_up: <b>Evolução por ano de ingresso</b>: cada ponto é uma turma (os alunos que entraram naquele ano). "
        "Turmas recentes ainda estão cursando, por isso têm pouco sucesso e pouca evasão, e isso é esperado. "
        f"A <b>faixa cinza</b> marca as turmas com {LIMIAR_TURMA_EM_ANDAMENTO}% ou mais dos alunos ainda "
        "matriculados. A linha tracejada marca a transição para a UFNT.<br>"
        ":material/location_on: <b>Comparativo por campus</b>: o mesmo índice calculado para cada campus. Os campi marcados "
        f"“(UFNT {ANO_TRANSICAO_UFNT})” têm alunos migrados no total.<br>"
        ":material/grid_view: <b>Mapa de calor</b>: evasão de cada curso em cada campus. Quanto mais vermelho, maior a evasão. "
        "O traço (–) significa que o curso não existe naquele campus, e não evasão zero. Passe o mouse "
        "para ver o total de alunos e de migrados.<br>"
        ":material/list_alt: <b>Top cursos</b> e :material/scatter_plot: <b>dispersão</b>: só entram cursos com pelo menos 20 alunos no filtro, para que "
        "um curso com 1 ou 2 alunos não apareça com 0% ou 100%.<br>"
        ":material/info: <b>Avisos inteligentes</b>: frases geradas sozinhas com os principais resultados do filtro "
        "(curso, período, forma e turno com mais evasões).<br>"
        ":material/schedule: <b>Momento</b>, :material/trending_down: <b>formas</b> e :material/groups: <b>perfil</b> da evasão: veja a seção 7 desta página.<br>"
        ":material/info: <b>Cartões do topo</b>: passe o mouse sobre eles para ver a conta de cada número."
    )


def secao_analises_evasao() -> None:
    """7. Momento, forma e perfil da evasão"""
    secao("7. Momento, forma e perfil da evasão")
    caixa_explicativa(
        "Estes três gráficos olham <b>só para os alunos evadidos</b> do filtro atual.<br><br>"
        ":material/schedule: <b>Momento (período).</b> É o número de semestres entre o ingresso e a saída, contando o "
        "semestre de entrada: quem sai no mesmo semestre em que entrou está no <b>1º período</b>. "
        "É contado pelo calendário, então um aluno que trancou o curso por um tempo "
        "aparece em um período maior do que o da grade. Evasões sem ano de saída, ou com saída anterior "
        "ao ingresso, ficam fora desse gráfico (o número aparece embaixo dele). A <b>linha</b> mostra o "
        "percentual acumulado: no ponto em que ela passa de 50%, metade das evasões já aconteceu.<br><br>"
        ":material/trending_down: <b>Formas.</b> É a situação registrada no sistema (Desistência, Matrícula Cancelada, Transferência…). "
        "Aparecem as mais frequentes e o restante é somado em “Outros”.<br><br>"
        ":material/groups: <b>Perfil (turno).</b> Vem da coluna de turno do relatório, quando existir; se não existir, "
        "é deduzido da letra do código do curso (M, V, N, I). Quando é deduzido, o painel avisa.<br><br>"
        ":material/info: <b>Avisos inteligentes</b> usam os mesmos números: apontam o item de maior contagem em cada "
        "análise. Um curso grande tende a ter mais evasões em número absoluto, por isso o aviso do curso "
        "mostra também o percentual sobre os alunos dele. O pico do momento da evasão é procurado entre "
        "os períodos individuais: a barra “13º ou mais” soma vários semestres e não entra nessa disputa."
    )


def secao_cuidados() -> None:
    """:material/warning: Cuidados ao interpretar (+ glossário)"""
    secao(":material/warning: Cuidados ao interpretar")
    caixa_explicativa(
        "• <b>Evasão do curso não é evasão da universidade.</b> Quem trocou de curso (transferência interna, "
        "reopção) conta como evasão do curso de origem, mesmo continuando na UFT.<br>"
        "• <b>É um retrato da data do relatório.</b> A situação de cada aluno é a registrada no arquivo "
        "16.11.03a. Alunos ativos ainda podem se formar ou evadir.<br>"
        "• <b>Turmas recentes estão incompletas.</b> Compare turmas antigas com antigas e recentes com recentes.<br>"
        "• <b>Prazos estimados</b> são uma aproximação. Com os prazos oficiais dos PPCs preenchidos no código, "
        "a retenção fica exata.<br>"
        "• Esta é uma <b>metodologia interna da UFT</b>, inspirada nos indicadores de trajetória do Inep, mas "
        "que não substitui os indicadores oficiais (Inep/TCU)."
    )

    # Sempre aberto e em tabela HTML — as explicações longas quebram a
    # linha em vez de ficarem cortadas numa tabela do Streamlit.
    secao(":material/menu_book: Glossário: situação no sistema → situação no painel")
    glossario = [(s_, ":material/check_circle: Formado") for s_ in sorted(SITUACOES_SUCESSO)]
    glossario += [(s_, ":material/trending_down: Evadido") for s_ in sorted(SITUACOES_EVASAO)]
    glossario += [(s_, ":material/menu_book: Ativo (no prazo) ou :material/schedule: Retido") for s_ in sorted(SITUACOES_ATIVO)]
    glossario += [(s_, ":material/sync_alt: Migrado para a UFNT") for s_ in sorted(SITUACOES_MIGRACAO)]
    glossario += [(s_, f":material/block: Fora da conta — {EXPLICA_FORA.get(s_, '')}")
                  for s_ in sorted(SITUACOES_FORA_DO_CALCULO)]
    linhas = "".join(
        f"<tr><td>{escape(sistema)}</td><td>{escape(no_painel)}</td></tr>"
        for sistema, no_painel in glossario
    )
    caixa_explicativa(
        '<table class="glossario"><thead><tr><th>Situação no sistema (FORMAEVASAO)</th>'
        f"<th>No painel</th></tr></thead><tbody>{linhas}</tbody></table>"
    )
