"""
CONFIGURAÇÃO CENTRAL · caminhos, paleta e regras de negócio.

Tudo o que é "valor ajustável" do painel fica aqui. Para mudar uma cor,
um prazo oficial (PPC) ou uma regra de classificação, edite este arquivo.
"""

import os

# ------------------------------------------------------------
# CAMINHOS
# ------------------------------------------------------------
# Raiz do projeto = pasta que contém app.py (um nível acima de src/).
RAIZ_PROJETO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Logo da UFT (assets/logo_uft.png). Sem ela, o painel usa o ícone preto Material Symbols analytics.
CAMINHO_LOGO = os.path.join(RAIZ_PROJETO, "assets", "logo_uft.png")

# Relatório 16.11.03a (ODS), dentro da pasta data/.
CAMINHO_ODS = os.path.join(RAIZ_PROJETO, "data", "16.11.03a.ods")

# ------------------------------------------------------------
# PÁGINA
# ------------------------------------------------------------
TITULO_PAGINA = "Indicadores Acadêmicos · UFT · v11"

# ------------------------------------------------------------
# PALETA INSTITUCIONAL
# (as cores também viram variáveis CSS: --cor-primaria, --cor-fundo, ...)
# ------------------------------------------------------------
COR_PRIMARIA   = "#002B49"
COR_SECUNDARIA = "#0A2540"
COR_ACENTO     = "#008566"
COR_DESTAQUE   = "#F3A61E"
COR_FUNDO      = "#F4F6F9"
COR_CARD       = "#FFFFFF"
COR_BORDA      = "#E2E8F0"
COR_TEXTO      = "#0F172A"
COR_TEXTO_LEVE = "#64748B"
COR_ALERTA     = "#E07B00"
COR_SUCESSO    = "#1B7A4A"
COR_EVASAO     = "#C0392B"
COR_RETENCAO   = "#E07B00"

SEQUENCIA_AZUL = [
    "#C8D8EE", "#93B5D8", "#5E92C2",
    "#2F6FAC", "#0D4C8B", "#0A3366"
]

# ------------------------------------------------------------
# CURSOS
# ------------------------------------------------------------
# Nomes que não podem ser recuperados apenas da coluna CURSO do ODS.
# No relatório 16.11.03a, estas habilitações aparecem genericamente como
# "Curso de Letras"; o código é a chave que distingue cada curso.
NOMES_CURSO_POR_CODIGO = {
    "44M600NC": "Curso de Letras - Matutino (Núcleo Comum)",
    "44M601P": "Curso de Letras - Língua Portuguesa e Literaturas - Matutino",
    "44M602I": "Curso de Letras - Língua Inglesa e Literaturas - Matutino",
    "44N600NC": "Curso de Letras - Noturno (Núcleo Comum)",
    "44N601P": "Curso de Letras - Língua Portuguesa e Literaturas - Noturno",
    "44N602I": "Curso de Letras - Língua Inglesa e Literaturas - Noturno",
    "51M600L": "Curso de Letras - Libras - Licenciatura",
}

# Campi reconhecidos da UFT: linhas de outros campi são descartadas na leitura.
CAMPUS_UFT = {
    "Araguaína", "Arraias", "Gurupi",
    "Miracema", "Palmas", "Porto Nacional", "Tocantinópolis"
}

# ------------------------------------------------------------
# CLASSIFICAÇÃO DE SITUAÇÕES
# ------------------------------------------------------------
#
# EVASÃO: aluno saiu do curso SEM concluir.
#   Inclui: Desistência, Desvinculado, Matrícula Cancelada, Jubilado,
#           Transferência Interna/Externa/Ex-offício,
#           Reopção de Curso, Troca de Turno.
#
# MIGRADO PARA A UFNT: "Transição UFNT" — continua no total, mas não é
#   evasão nem sucesso (categoria própria).
#
# FORA DO CÁLCULO (não entram no total nem em nenhum índice):
#   Declinante, Falecimento, Habilitação,
#   encerramentos de intercâmbio/mobilidade/aluno especial/convênio/
#   apostilamento e "Em análise".
#
# RETENÇÃO: aluno ATIVO cujo tempo no curso, em semestres, supera
#   o prazo do curso + tolerância.
#   tempo = 2 × (ano_ref − ano_ingresso) + (sem_ref − sem_ingresso) + 1
#   ano_ref/sem_ref = último semestre registrado na base.
#   prazo = PRAZOS_OFICIAIS[código] ou, se ausente, estimado dos formados
#           do próprio curso (ver src/dados/prazos.py).
#
# SUCESSO: aluno concluiu o curso com êxito (Formado).
#
# Todas as taxas são calculadas por COORTE de ingresso:
#   denominador = total ingressantes daquele (campus, curso, ano).

SITUACOES_EVASAO = {
    "Desistência",
    "Desvinculado",
    "Matrícula Cancelada",
    "Jubilado",
    "Transferência Interna",
    "Transferência Externa",
    "Transferência Ex-offício",
    "Reopção de Curso",
    "Troca de Turno",
}

SITUACOES_SUCESSO = {"Formado"}

SITUACOES_ATIVO = {"Vinculado", "Reingresso Administrativo"}

# Alunos de Araguaína e Tocantinópolis transferidos para a UFNT (2023).
# Categoria própria: ficam no total, mas não são evasão nem sucesso.
SITUACOES_MIGRACAO = {"Transição UFNT"}
CAMPI_UFNT = {"Araguaína", "Tocantinópolis"}
ANO_TRANSICAO_UFNT = 2023

# Situações retiradas da base ANTES de qualquer cálculo — não entram
# no total (denominador) nem em nenhum numerador.
SITUACOES_FORA_DO_CALCULO = {
    "Declinante",                              # não efetivou o curso
    "Falecimento",                             # não é evasão (critério Inep)
    "Habilitação",                             # segue na habilitação (outra entrada)
    "Encerramento Intercâmbio Internacional",  # vínculos temporários,
    "Encerramento Mobilidade Acadêmica",       # não são alunos regulares
    "Encerramento Aluno Especial",             # do curso
    "Encerramento de Convênio",
    "Encerramento/Apostilamento",
    "Em análise",                              # situação indefinida
}

# Prazo de integralização (em SEMESTRES) por código de curso, conforme PPC.
# Preencha quando tiver o valor oficial: ele substitui a estimativa.
# Exemplo: "23I500G": 12,   # Medicina · Palmas
PRAZOS_OFICIAIS = {}

# Estimativa do prazo quando o curso não está em PRAZOS_OFICIAIS:
# menor duração (DURAÇÃO-SEM) que concentra pelo menos 10% dos formados
# que ingressaram por processo seletivo (PS/SISU). Formados que chegam por
# transferência têm créditos aproveitados e distorceriam o valor.
MIN_FORMADOS_PARA_ESTIMAR = 20
PRAZO_MIN_SEM, PRAZO_MAX_SEM = 6, 12        # limites plausíveis de graduação
INGRESSO_REGULAR = r"^(PS |SISU|Processo Seletivo)"

# Uma ENTRADA = o mesmo aluno (matrícula), no mesmo curso e campus,
# com o mesmo ano e semestre de ingresso. Todas as entradas são contadas.
CHAVE_ENTRADA = ["MATRICULA", "COD_CURSO", "CAMPUS", "ANO_INGRESSO", "PERIODO_INGRESSO"]

# Desempate quando a MESMA entrada aparece em mais de uma linha
# (menor número = maior prioridade).
PRIORIDADE_GRUPO = {"SUCESSO": 0, "ATIVO": 1, "MIGRADO": 2, "EVASAO": 3, "OUTRO": 4}

# ------------------------------------------------------------
# RANKINGS E GRÁFICOS
# ------------------------------------------------------------
# Mesmo mínimo do gráfico de dispersão, para um curso com poucos
# alunos não liderar o ranking com 0% ou 100%.
MIN_ALUNOS_RANKING = 20

# ------------------------------------------------------------
# ANÁLISES DA EVASÃO (momento, forma e perfil)
# ------------------------------------------------------------
# Cor das barras que NÃO são o destaque (a maior fica em COR_EVASAO).
COR_EVASAO_CLARA = "#F7C5BE"

# Momento: períodos mostrados individualmente; acima disso vira "13º ou mais".
PERIODO_MAX_GRAFICO = 12

# Forma: quantas formas aparecem separadas; o restante é somado em "Outros".
MAX_FORMAS_EVASAO = 6

# Turno: nome da coluna no ODS (a primeira que existir é usada).
COLUNAS_TURNO = ["TURNO", "TURNO_CURSO"]

# Sem coluna de turno, o turno é deduzido do 3º caractere do código do curso
# (ex.: 44M601P → M = Matutino; 44N600NC → N = Noturno).
TURNO_POR_LETRA_DO_CODIGO = {
    "M": "Matutino",
    "V": "Vespertino",
    "N": "Noturno",
    "I": "Integral",
}
ORDEM_TURNOS = ["Matutino", "Vespertino", "Noturno", "Integral"]
TURNO_NAO_IDENTIFICADO = "Não identificado"

# ------------------------------------------------------------
# LEITURA DO ODS · base enxuta
# ------------------------------------------------------------
# Só estas colunas ficam na memória. As demais (ETNIA, DT_NASCIMENTO,
# NOME, CPF…) são descartadas já na leitura, linha a linha.
COLUNAS_OBRIGATORIAS = [
    "MATRICULA", "COD_CURSO", "CURSO", "CAMPUS",
    "ANO_INGRESSO", "PERIODO_INGRESSO", "FORMAINGRESSO",
    "FORMAEVASAO", "ANO_EVASAO", "PERIODO_EVASAO", "DURAÇÃO-SEM",
]
COLUNAS_OPCIONAIS = COLUNAS_TURNO + ["DURAÇÃO-ANO", "ETNIA"]

# Dados pessoais: nunca entram na base nem na comparação de cópias (LGPD).
COLUNAS_PESSOAIS = {"NOME", "CPF", "CPF_NUM"}

# Textos repetidos guardados como "category" (ocupam bem menos memória).
COLUNAS_CATEGORIA = [
    "CAMPUS", "COD_CURSO", "CURSO", "FORMAINGRESSO", "FORMAEVASAO", "ETNIA",
    "PERIODO_INGRESSO", "PERIODO_EVASAO", "PRAZO_FONTE", "SITUACAO_GRUPO",
] + COLUNAS_TURNO

# ------------------------------------------------------------
# FILTROS E CACHE
# ------------------------------------------------------------
TOLERANCIA_PADRAO = 2          # anos além do prazo do curso
TOLERANCIA_MAXIMA = 5

# Resultados por combinação de filtros, compartilhados entre usuários.
CACHE_FILTROS_MAX = 64         # combinações guardadas
CACHE_FILTROS_TTL = 3600       # segundos

# ------------------------------------------------------------
# APRIMORAMENTOS v11
# ------------------------------------------------------------
# Evolução: turmas com pelo menos este % de alunos ainda matriculados
# (ativos + retidos) ganham uma faixa cinza: os índices ainda vão mudar.
LIMIAR_TURMA_EM_ANDAMENTO = 50

# ------------------------------------------------------------
# EXPORTAÇÃO (aba "Base Filtrada" do Excel)
# ------------------------------------------------------------
# Sem MATRICULA, ETNIA nem DT_NASCIMENTO: o painel é público (LGPD).
COLUNAS_EXPORTACAO = {
    "CAMPUS": "CAMPUS",
    "COD_CURSO": "COD_CURSO",
    "CURSO": "CURSO",
    "TURNO": "TURNO",
    "ANO_INGRESSO": "ANO_INGRESSO",
    "PERIODO_INGRESSO": "PERIODO_INGRESSO",
    "FORMAINGRESSO": "FORMAINGRESSO",
    "FORMAEVASAO": "FORMAEVASAO",
    "ANO_EVASAO": "ANO_EVASAO",
    "PERIODO_EVASAO": "PERIODO_EVASAO",
    "DURAÇÃO-SEM": "DURAÇÃO-SEM",
    "PRAZO_SEM": "PRAZO_SEM",
    "PRAZO_FONTE": "PRAZO_FONTE",
    "TEMPO_SEM": "TEMPO_SEM",
    "SITUACAO_GRUPO_FINAL": "SITUACAO_NO_PAINEL",
}
