# Indicadores Acadêmicos · UFT

Painel em Streamlit que calcula, por **campus · curso · ano de ingresso**, três indicadores a partir do relatório 16.11.03a (ODS) da Universidade Federal do Tocantins:

- **Índice de Evasão**: evadidos ÷ total × 100
- **Índice de Retenção**: retidos ÷ total × 100
- **Taxa de Sucesso**: formados ÷ total × 100

Elaborado pela Coordenação de Avaliação e Educação (CAE) · Pró-Reitoria de Graduação (PROGRAD).

---

## Como executar

1. Instale o Python 3.10 ou superior.
2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
3. Coloque o relatório em `data/16.11.03a.ods` (nome exato).
4. (Opcional) Coloque o logo em `assets/logo_uft.png`. Sem ele, o painel usa um ícone vetorial preto do Google Fonts.
5. Rode:
   ```bash
   streamlit run app.py
   ```

Na primeira abertura a base é lida e consolidada (pode levar alguns instantes). Depois disso ela fica em memória e é compartilhada por todos os usuários. Se o arquivo ODS for substituído, a base é recarregada automaticamente.

---

## Estrutura do projeto

```
indicadores_uft/
├── app.py                  Orquestra a tela: chama as funções de src/
├── requirements.txt
├── data/                   Relatório 16.11.03a.ods
├── assets/                 logo_uft.png
└── src/
    ├── config.py           Caminhos, cores, regras de negócio, prazos PPC, limites
    ├── rotulos.py          Funções puras de texto (nomes de cursos e campi)
    ├── dados/              Cálculo (sem Streamlit na lógica)
    │   ├── leitor_ods.py       Leitura do ODS com parser SAX (baixo uso de memória)
    │   ├── classificacao.py    Classificação de situações e deduplicação
    │   ├── prazos.py           Prazo dos cursos e regra de retenção
    │   ├── base.py             Base tratada, compartilhada e somente leitura
    │   ├── indicadores.py      Índices, resumo geral e tabela por curso
    │   ├── analises.py         Momento, forma e perfil (turno) da evasão
    │   ├── insights.py         Avisos inteligentes
    │   ├── resultados.py       calcular_painel: tudo por filtro, em cache
    │   └── exportacao.py       Geração dos arquivos Excel
    ├── ui/                 Peças visuais compartilhadas
    │   ├── estilos.py, layout.py, logo.py, tema.py, componentes.py
    │   ├── sidebar.py          Filtros
    │   └── carga.py            Validação e carga do ODS
    ├── painel/             Aba "Painel de Indicadores" (uma seção por arquivo)
    │   ├── aba.py              Monta a ordem das seções (render_painel)
    │   └── kpis, avisos, velocimetros, evolucao, campus, heatmap,
    │       momento, formas, perfil, ranking, dispersao, tabela
    └── metodologia/        Aba "Entenda os Cálculos"
        ├── aba.py, secoes.py, textos.py
```

### Fluxo de execução

```
ODS → leitor_ods → classificacao → prazos → base (cache único)
                                              │
              filtros (sidebar) ──► filtrar_base + regra de retenção
                                              │
                               calcular_painel (cache por filtro)
                                              │
                      painel/* e metodologia/* desenham a tela
```

---

## Metodologia resumida

Cada **entrada** (um aluno, em um curso, em um ano/semestre de ingresso) cai em exatamente uma situação:

| Situação | Significado |
|---|---|
| Formado | Concluiu o curso |
| Evadido | Saiu sem concluir (desistência, desvinculado, matrícula cancelada, jubilado, transferências, reopção, troca de turno) |
| Retido | Ativo, com tempo no curso acima de **prazo + tolerância** |
| Ativo | Ativo e dentro do prazo |
| Migrado UFNT | Alunos de Araguaína e Tocantinópolis transferidos para a UFNT em 2023. Ficam no total, mas não contam como evasão nem como sucesso |

**Fora do cálculo:** declinante, falecimento, habilitação, encerramentos (intercâmbio, mobilidade, aluno especial, convênio, apostilamento) e "Em análise".

**Retenção:**

```
tempo = 2 × (ano_ref − ano_ingresso) + (sem_ref − sem_ingresso) + 1
retido se tempo > prazo + 2 × tolerância(anos)
```

O prazo vem de `PRAZOS_OFICIAIS` (PPC), quando informado. Se não, é estimado pelos formados do próprio curso e, em último caso, por um curso equivalente do mesmo campus. Sem prazo definido, o aluno ativo não é classificado como retido.

Esta é uma metodologia interna da UFT, inspirada nos indicadores do Inep, e não substitui os indicadores oficiais (Inep/TCU). A explicação completa, com exemplos do filtro escolhido, está na aba **Entenda os Cálculos** do painel.

---

## Como estender

| Quero... | Edite |
|---|---|
| Mudar cor, prazo PPC, limite ou regra de situação | `src/config.py` |
| Criar um novo cálculo | função em `src/dados/` + campo novo em `ResultadosPainel` (`resultados.py`) |
| Criar uma nova seção na tela | arquivo `render_*` em `src/painel/` + chamada em `painel/aba.py` |
| Criar um novo filtro | `Filtros` e `filtros_sidebar()` em `src/ui/sidebar.py` |
| Criar um novo aviso inteligente | função `_aviso_xxx` em `src/dados/insights.py` e inclusão em `gerar_insights()` |
| Acrescentar texto à aba "Entenda os Cálculos" | `src/metodologia/secoes.py` e `aba.py` |

### Exemplo: nova seção no painel

1. Calcule o que precisa em `src/dados/resultados.py` e adicione um campo em `ResultadosPainel`.
2. Crie `src/painel/minha_secao.py` com `def render_minha_secao(dados): ...`.
3. Importe e chame em `src/painel/aba.py`, dentro de `render_painel`.

Os `render_*` recebem números já calculados, nunca a base inteira.

### Prazos oficiais (PPC)

Em `src/config.py`:

```python
PRAZOS_OFICIAIS = {
    "23I500G": 12,   # Medicina · Palmas (semestres)
}
```

O valor oficial substitui a estimativa e deixa a retenção exata.

---

## Boas práticas e cuidados

- **A base é somente leitura.** Ela é compartilhada por todos os usuários (`st.cache_resource`). `filtrar_base` sempre devolve um DataFrame novo; nunca altere `base.df`.
- **LGPD.** Nome, CPF e matrícula não ficam na memória após a consolidação, e a exportação não inclui dados pessoais.
- **Matrícula é sensível a maiúsculas.** Na base 16.11.03a, "…x" e "…X" são alunos diferentes; não normalize a caixa.
- **Cache de resultados.** Cada combinação de filtros fica em cache (64 combinações, 1 hora). Ajuste em `config.py` (`CACHE_FILTROS_MAX`, `CACHE_FILTROS_TTL`).
- **Turmas recentes são incompletas.** Compare turmas antigas com antigas. O painel marca em cinza as turmas em andamento.

---

## Requisitos

Streamlit 1.50 ou superior, pandas, numpy, plotly e xlsxwriter (ver `requirements.txt`).
