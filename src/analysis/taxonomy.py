"""Taxonomia explícita das naturezas SSP e harmonização de campos categóricos.

As planilhas SPDados misturam crimes, sinistros de trânsito e indicadores de atividade
policial (apreensões de drogas, porte de arma). Somá-los como "criminalidade" mistura
fenômenos diferentes; por isso cada natureza recebe um grupo e um BO com várias naturezas
recebe UM grupo principal pela hierarquia abaixo (inspirada na regra hierárquica do UCR/FBI),
evitando contagem dupla. Os grupos ``transito`` e ``atividade_policial`` ficam fora do total
de crimes e aparecem separados na interface.
"""

from __future__ import annotations

import unicodedata

# grupo -> (rótulo, entra no total de crimes?)
GROUPS = {
    # inclui extorsão mediante sequestro (~7% do grupo): violência grave contra a pessoa
    "violencia_letal": ("Violência grave (homicídio, latrocínio, tentativa, sequestro)", True),
    "violencia_sexual": ("Estupro e estupro de vulnerável", True),
    "roubo_veiculo": ("Roubo de veículo", True),
    "roubo": ("Roubo (outros)", True),
    # roubo de carga é ~94% do grupo; fica acima de lesão e furto na hierarquia
    "carga_banco": ("Roubo/furto de carga e roubo a banco", True),
    "lesao_dolosa": ("Lesão corporal dolosa", True),
    "furto_veiculo": ("Furto de veículo", True),
    "furto": ("Furto (outros)", True),
    "transito": ("Sinistros de trânsito (culposos)", False),
    "atividade_policial": ("Drogas e armas (atividade policial)", False),
    "culposo_outros": ("Outros culposos", False),
}

# Ordem de prioridade quando um mesmo BO tem várias naturezas (menor índice vence).
HIERARCHY = list(GROUPS)

NATURE_GROUP = {
    "HOMICIDIO DOLOSO": "violencia_letal",
    "TENTATIVA DE HOMICIDIO": "violencia_letal",
    "LATROCINIO": "violencia_letal",
    "LESAO CORPORAL SEGUIDA DE MORTE": "violencia_letal",
    "EXTORSAO MEDIANTE SEQUESTRO": "violencia_letal",
    "ESTUPRO": "violencia_sexual",
    "ESTUPRO DE VULNERAVEL": "violencia_sexual",
    "ROUBO DE VEICULO": "roubo_veiculo",
    "ROUBO - OUTROS": "roubo",
    "LESAO CORPORAL DOLOSA": "lesao_dolosa",
    "FURTO DE VEICULO": "furto_veiculo",
    "FURTO - OUTROS": "furto",
    "ROUBO DE CARGA": "carga_banco",
    "FURTO DE CARGA": "carga_banco",
    "ROUBO A BANCO": "carga_banco",
    "LESAO CORPORAL CULPOSA POR ACIDENTE DE TRANSITO": "transito",
    "HOMICIDIO CULPOSO POR ACIDENTE DE TRANSITO": "transito",
    # Natureza rara cujo nome indica trânsito; mantida com trânsito para não inflar letalidade.
    "HOMICIDIO DOLOSO POR ACIDENTE DE TRANSITO": "transito",
    "TRAFICO DE ENTORPECENTES": "atividade_policial",
    "PORTE DE ENTORPECENTES": "atividade_policial",
    "APREENSAO DE ENTORPECENTES": "atividade_policial",
    "PORTE DE ARMA": "atividade_policial",
    "LESAO CORPORAL CULPOSA - OUTRAS": "culposo_outros",
    "HOMICIDIO CULPOSO OUTROS": "culposo_outros",
}

# Faixas do campo DESC_PERIODO e equivalência para HORA_OCORRENCIA_BO.
PERIODS = ["madrugada", "manha", "tarde", "noite", "incerto"]
PERIOD_TEXT = {
    "DE MADRUGADA": "madrugada",
    "PELA MANHA": "manha",
    "A TARDE": "tarde",
    "A NOITE": "noite",
    "EM HORA INCERTA": "incerto",
}


def norm(value) -> str:
    """Maiúsculas, sem acentos, travessões unificados e espaços colapsados."""
    if value is None:
        return ""
    text = str(value).replace("–", "-").replace("—", "-")
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    return " ".join(text.upper().split())


def nature_group(natureza) -> str | None:
    """Grupo da natureza apurada; ``None`` para naturezas desconhecidas (auditar)."""
    return NATURE_GROUP.get(norm(natureza))


def main_group(groups) -> str | None:
    """Grupo principal de um BO pela hierarquia; ignora ``None``."""
    valid = [g for g in groups if g is not None]
    return min(valid, key=HIERARCHY.index) if valid else None


def is_public_road(subtipo_local) -> bool:
    """Via pública pelo subtipo, único campo de local presente em 2022–2026."""
    return norm(subtipo_local) == "VIA PUBLICA"


def hour_of(hora) -> int | None:
    """Hora inteira de 'HH:MM:SS'; ``None`` se ausente ou inválida."""
    text = norm(hora)
    if len(text) >= 2 and text[:2].isdigit() and 0 <= int(text[:2]) <= 23:
        return int(text[:2])
    return None


def period_of(hora, periodo) -> str:
    """Faixa do dia: usa a hora quando existe; senão o texto do período; senão 'incerto'."""
    hour = hour_of(hora)
    if hour is not None:
        return (
            "madrugada" if hour < 6 else "manha" if hour < 12 else "tarde" if hour < 18 else "noite"
        )
    return PERIOD_TEXT.get(norm(periodo), "incerto")
