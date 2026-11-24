import pandas as pd

from src.analysis import taxonomy as tx
from src.analysis.bo import to_bo


def test_norm_unifica_acentos_caixa_e_travessao():
    assert tx.norm("Lesão Corporal Culposa – Outras") == "LESAO CORPORAL CULPOSA - OUTRAS"
    assert tx.norm("  Via   pública ") == "VIA PUBLICA"
    assert tx.norm(None) == ""


def test_grafias_variantes_caem_no_mesmo_grupo():
    assert tx.nature_group("TRÁFICO DE ENTORPECENTES") == tx.nature_group(
        "TRAFICO DE ENTORPECENTES"
    )
    assert tx.nature_group("Furto de Veículo") == "furto_veiculo"
    assert tx.nature_group("NATUREZA INEXISTENTE") is None


def test_transito_e_atividade_policial_fora_do_total():
    crime = {g for g, (_, is_crime) in tx.GROUPS.items() if is_crime}
    assert "transito" not in crime and "atividade_policial" not in crime
    assert {"roubo", "furto", "violencia_letal"} <= crime


def test_hierarquia_escolhe_o_mais_grave():
    assert tx.main_group({"furto", "roubo"}) == "roubo"
    assert tx.main_group({"lesao_dolosa", "violencia_letal", None}) == "violencia_letal"
    assert tx.main_group({None}) is None


def test_faixa_usa_hora_e_depois_texto():
    assert tx.period_of("05:59:00", "A NOITE") == "madrugada"
    assert tx.period_of("18:00:00", None) == "noite"
    assert tx.period_of(None, "Pela manhã") == "manha"
    assert tx.period_of("xx", None) == "incerto"


def _rows(**over):
    base = {
        "ano_arquivo": 2025,
        "id_linha": "a",
        "chave": "k1",
        "data_fato": "2025-03-01",
        "data_registro": "2025-03-01",
        "hora": "20:10:00",
        "periodo": None,
        "lat": -23.5,
        "lon": -46.6,
        "status_coord": "plausivel_envelope_capital",
        "rubrica": None,
        "natureza": "FURTO - OUTROS",
        "conduta": None,
        "tipo_local": None,
        "subtipo_local": "Via Pública",
        "bairro": None,
        "logradouro_vedado": False,
    }
    base.update(over)
    return base


def test_bo_com_duas_naturezas_conta_uma_vez_no_grupo_mais_grave():
    rows = pd.DataFrame([_rows(), _rows(id_linha="b", natureza="ROUBO - OUTROS")])
    bo = to_bo(rows)
    assert len(bo) == 1
    assert bo.loc[0, "grupo"] == "roubo"
    assert bo.loc[0, "via_publica"] and not bo.loc[0, "conflito"]
    assert bo.loc[0, "faixa"] == "noite" and bo.loc[0, "dia_semana"] == 5


def test_conflito_de_coordenada_e_via_publica_parcial():
    rows = pd.DataFrame([_rows(), _rows(id_linha="b", lat=-23.6, subtipo_local="Residência")])
    bo = to_bo(rows)
    assert bo.loc[0, "conflito"]
    assert not bo.loc[0, "via_publica"]
