<a id="topo"></a>

<div align="center">
<h1> 🎓 Indicadores Acadêmicos · UFT</h1>
</div>

Painel em Streamlit que calcula, por **campus · curso · ano de ingresso**, três indicadores a partir do relatório 16.11.03a (ODS) da Universidade Federal do Tocantins:

- **Índice de Evasão**: evadidos ÷ total × 100
- **Índice de Retenção**: retidos ÷ total × 100
- **Taxa de Sucesso**: formados ÷ total × 100

Elaborado pela Coordenação de Avaliação e Educação (CAE) · Pró-Reitoria de Graduação (PROGRAD).

## 🧭 Sumário

| # | Seção |
|---:|---|
| 1️⃣ | [Sobre o projeto](#sobre-o-projeto) |
| 2️⃣ | [Objetivos e indicadores](#objetivos-e-indicadores) |
| 3️⃣ | [Funcionalidades e visualizações](#funcionalidades-e-visualizacoes) |
| 4️⃣ | [Tecnologias utilizadas](#tecnologias-utilizadas) |
| 5️⃣ | [Estrutura e fluxo do projeto](#estrutura-e-fluxo-do-projeto) |
| 6️⃣ | [Bases de dados e metodologia](#bases-de-dados-e-metodologia) |
| ↳ | [Regras de retenção](#regras-de-retencao) |
| 7️⃣ | [Instalação e execução](#instalacao-e-execucao) |
| 8️⃣ | [Boas práticas e cuidados](#boas-praticas-e-cuidados) |
| 9️⃣ | [Como estender](#como-estender) |
| 🔟 | [Autoria e créditos](#autoria-e-creditos) |

---

<a id="sobre-o-projeto"></a>
## 1. 📘 Sobre o projeto

O Indicadores Acadêmicos é um painel para explorar indicadores acadêmicos da UFT por campus, curso e ano de ingresso. A aplicação lê o relatório institucional 16.11.03a em formato ODS, consolida os registros e apresenta os resultados com filtros.

Esta metodologia é interna da UFT, inspirada nos indicadores do Inep, e não substitui os indicadores oficiais (Inep/TCU).

[⬆️ Voltar ao topo](#topo)

---

<a id="objetivos-e-indicadores"></a>
## 2. 🎯 Objetivos e indicadores

O painel organiza os registros dos estudantes para apoiar a leitura de evasão, retenção e conclusão por turma de ingresso. Cada indicador é calculado sobre o total considerado no recorte selecionado:

| Indicador | Cálculo |
|---|---|
| Índice de Evasão | evadidos ÷ total × 100 |
| Índice de Retenção | retidos ÷ total × 100 |
| Taxa de Sucesso | formados ÷ total × 100 |

[⬆️ Voltar ao topo](#topo)

---

<a id="funcionalidades-e-visualizacoes"></a>
## 3. 📊 Funcionalidades e visualizações

O painel oferece filtros e visualizações para explorar os dados e seus recortes. A implementação está organizada em seções na aba **Painel de Indicadores**:

- Indicadores e resumo geral;
- avisos inteligentes;
- velocímetros e evolução;
- comparações por campus, mapa de calor e análises de momento, forma e perfil da evasão;
- ranking, dispersão e tabela por curso;
- exportação dos resultados em Excel.

Os nomes das seções correspondem aos módulos em `src/painel/`. A explicação dos cálculos fica na aba **Entenda os Cálculos**.

[⬆️ Voltar ao topo](#topo)

---

<a id="tecnologias-utilizadas"></a>
## 4. 🛠️ Tecnologias utilizadas

| Componente | Tecnologia ou recurso |
|---|---|
| Aplicação | Python · Streamlit |
| Dados e cálculos | pandas · numpy |
| Gráficos | plotly |
| Leitura da base | ODS, com parser SAX |
| Exportação | Excel, via xlsxwriter |

As dependências estão listadas em `requirements.txt`.

[⬆️ Voltar ao topo](#topo)

---

<a id="estrutura-e-fluxo-do-projeto"></a>
## 5. 🗂️ Estrutura e fluxo do projeto

```text
indicadores_uft/
├── app.py                  Orquestra a tela: chama as funções de src/
├── requirements.txt
├── data/                   Relatório 16.11.03a.ods
├── assets/                 logo_uft.png
└── src/
    ├── config.py           Caminhos, cores, regras, prazos PPC e limites
    ├── rotulos.py          Funções de texto (nomes de cursos e campi)
    ├── dados/              Cálculos e tratamento, sem Streamlit na lógica
    │   ├── leitor_ods.py       Leitura do ODS com parser SAX
    │   ├── classificacao.py    Classificação de situações e deduplicação
    │   ├── prazos.py           Prazo dos cursos e regra de retenção
    │   ├── base.py             Base tratada, compartilhada e somente leitura
    │   ├── indicadores.py      Índices, resumo geral e tabela por curso
    │   ├── analises.py         Momento, forma e perfil (turno) da evasão
    │   ├── insights.py         Avisos inteligentes
    │   ├── resultados.py       Resultados por filtro, em cache
    │   └── exportacao.py       Geração dos arquivos Excel
    ├── ui/                 Peças visuais compartilhadas
    │   ├── estilos.py, layout.py, logo.py, tema.py, componentes.py
    │   ├── sidebar.py          Filtros
    │   └── carga.py            Validação e carga do ODS
    ├── painel/             Aba "Painel de Indicadores"
    │   ├── aba.py              Ordem das seções (render_painel)
    │   └── kpis, avisos, velocimetros, evolucao, campus, heatmap,
    │       momento, formas, perfil, ranking, dispersao, tabela
    └── metodologia/        Aba "Entenda os Cálculos"
        └── aba.py, secoes.py, textos.py
```

### Fluxo de execução

```text
ODS → leitor_ods → classificacao → prazos → base (cache único)
                                              │
              filtros (sidebar) ──► filtrar_base + regra de retenção
                                              │
                               calcular_painel (cache por filtro)
                                              │
                      painel/* e metodologia/* desenham a tela
```

[⬆️ Voltar ao topo](#topo)

---

<a id="bases-de-dados-e-metodologia"></a>
## 6. 🧮 Bases de dados e metodologia

A fonte é o relatório **16.11.03a**, em ODS. Cada entrada (um aluno, em um curso, em um ano/semestre de ingresso) é classificada em uma situação:

| Situação | Significado |
|---|---|
| Formado | Concluiu o curso. |
| Evadido | Saiu sem concluir: desistência, desvinculado, matrícula cancelada, jubilado, transferências, reopção ou troca de turno. |
| Retido | Ativo, com tempo no curso acima do prazo mais tolerância. |
| Ativo | Ativo e dentro do prazo. |
| Migrado UFNT | Alunos de Araguaína e Tocantinópolis transferidos para a UFNT em 2023. Ficam no total, mas não contam como evasão nem como sucesso. |

**Fora do cálculo:** declinante, falecimento, habilitação, encerramentos (intercâmbio, mobilidade, aluno especial, convênio, apostilamento) e “Em análise”.

### Regras de retenção

```text
tempo = 2 × (ano_ref − ano_ingresso) + (sem_ref − sem_ingresso) + 1
retido se tempo > prazo + 2 × tolerância(anos)
```

O prazo vem de `PRAZOS_OFICIAIS` (PPC), quando informado. Caso contrário, é estimado pelos formados do próprio curso e, em último caso, por curso equivalente do mesmo campus. Sem prazo definido, o aluno ativo não é classificado como retido.

A explicação completa, com exemplos do filtro escolhido, está na aba **Entenda os Cálculos** do painel.

[⬆️ Voltar ao topo](#topo)

---

<a id="instalacao-e-execucao"></a>
## 7. ▶️ Instalação e execução

1. Instale o Python 3.10 ou superior.
2. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

3. Coloque o relatório em `data/16.11.03a.ods` (nome exato).
4. Opcionalmente, coloque o logo em `assets/logo_uft.png`. Sem ele, o painel usa um ícone vetorial preto do Google Fonts.
5. Inicie a aplicação:

   ```bash
   streamlit run app.py
   ```

Na primeira abertura, a base é lida e consolidada, o que pode levar alguns instantes. Depois, fica em memória e é compartilhada por todos os usuários. Se o ODS for substituído, a base é recarregada automaticamente.

[⬆️ Voltar ao topo](#topo)

---

<a id="boas-praticas-e-cuidados"></a>
## 8. 🔒 Boas práticas e cuidados

- **Base somente para leitura:** ela é compartilhada por todos os usuários (`st.cache_resource`). `filtrar_base` sempre devolve um DataFrame novo; não altere `base.df`.
- **LGPD:** nome, CPF e matrícula não ficam na memória após a consolidação, e a exportação não inclui dados pessoais.
- **Matrícula diferencia maiúsculas e minúsculas:** na base 16.11.03a, “...x” e “...X” são alunos diferentes; não normalize a caixa.
- **Cache de resultados:** cada combinação de filtros fica em cache (64 combinações, 1 hora). Ajuste em `config.py` (`CACHE_FILTROS_MAX`, `CACHE_FILTROS_TTL`).
- **Turmas recentes incompletas:** compare turmas antigas com antigas. O painel marca em cinza as turmas em andamento.

[⬆️ Voltar ao topo](#topo)

---

<a id="como-estender"></a>
## 9. 🧩 Como estender

| Quero... | Edite |
|---|---|
| Mudar cor, prazo PPC, limite ou regra de situação | `src/config.py` |
| Criar um novo cálculo | Função em `src/dados/` e campo em `ResultadosPainel` (`resultados.py`) |
| Criar uma seção na tela | Arquivo `render_*` em `src/painel/` e chamada em `painel/aba.py` |
| Criar um filtro | `Filtros` e `filtros_sidebar()` em `src/ui/sidebar.py` |
| Criar um aviso inteligente | Função `_aviso_xxx` em `src/dados/insights.py` e inclusão em `gerar_insights()` |
| Acrescentar texto à aba "Entenda os Cálculos" | `src/metodologia/secoes.py` e `aba.py` |

### Exemplo: nova seção no painel

1. Calcule o necessário em `src/dados/resultados.py` e adicione um campo a `ResultadosPainel`.
2. Crie `src/painel/minha_secao.py` com `def render_minha_secao(dados): ...`.
3. Importe e chame a função em `src/painel/aba.py`, dentro de `render_painel`.

As funções `render_*` recebem números já calculados, nunca a base inteira.

### Prazos oficiais (PPC)

Em `src/config.py`:

```python
PRAZOS_OFICIAIS = {
    "23I500G": 12,   # Medicina · Palmas (semestres)
}
```

O valor oficial substitui a estimativa e deixa a retenção exata.

[⬆️ Voltar ao topo](#topo)

---

<a id="autoria-e-creditos"></a>
## 10. 👥 Autoria e créditos

Elaborado pela **Coordenação de Avaliação e Educação (CAE)** · **Pró-Reitoria de Graduação (PROGRAD)** da Universidade Federal do Tocantins (UFT).

[⬆️ Voltar ao topo](#topo)
