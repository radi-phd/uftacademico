"""METODOLOGIA · textos e categorias usados na aba "Entenda os Cálculos"."""

from src.config import (
    ANO_TRANSICAO_UFNT, COR_ACENTO, COR_EVASAO, COR_RETENCAO, COR_SUCESSO,
    COR_TEXTO_LEVE,
)

# Categorias na ordem em que aparecem na explicação.
CATEGORIAS_DIDATICAS = [
    ("SUCESSO", ":material/check_circle:", "Formado", COR_SUCESSO,
     "Concluiu o curso.",
     "Formado"),
    ("EVASAO", ":material/trending_down:", "Evadido", COR_EVASAO,
     "Saiu do curso sem concluir.",
     "Desistência, Desvinculado, Matrícula Cancelada, Jubilado, Transferência "
     "Interna/Externa/Ex-offício, Reopção de Curso, Troca de Turno"),
    ("RETIDO", ":material/schedule:", "Retido", COR_RETENCAO,
     "Ainda matriculado, mas já passou do prazo do curso + tolerância.",
     "Vinculado ou Reingresso Administrativo, com tempo acima do limite"),
    ("ATIVO", ":material/description:", "Ativo no prazo", COR_ACENTO,
     "Ainda matriculado e dentro do prazo.",
     "Vinculado ou Reingresso Administrativo, com tempo dentro do limite"),
    ("MIGRADO", ":material/sync_alt:", "Migrado para a UFNT", COR_TEXTO_LEVE,
     f"Era aluno de Araguaína ou Tocantinópolis e foi transferido para a UFNT em {ANO_TRANSICAO_UFNT}.",
     "Transição UFNT"),
]

EXPLICA_FORA = {
    "Declinante": "aprovados que não chegaram a cursar",
    "Falecimento": "falecimento não é evasão",
    "Habilitação": "o aluno segue na habilitação escolhida (outra entrada, já contada)",
    "Encerramento Intercâmbio Internacional": "vínculo temporário, não é aluno regular do curso",
    "Encerramento Mobilidade Acadêmica": "vínculo temporário, não é aluno regular do curso",
    "Encerramento Aluno Especial": "vínculo temporário, não é aluno regular do curso",
    "Encerramento de Convênio": "vínculo temporário, não é aluno regular do curso",
    "Encerramento/Apostilamento": "registro administrativo, não é trajetória de aluno",
    "Em análise": "situação ainda não definida",
}
