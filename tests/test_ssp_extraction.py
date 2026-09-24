"""Casos controlados sintéticos para transformação, recorte e preservação SSP."""

import json
from datetime import datetime
from pathlib import Path

import pytest
from openpyxl import Workbook, load_workbook

from src.ingest.ssp import (
    WorkbookStream,
    coordinate_status,
    export_ssp_workbook,
    normalize_record,
    parse_date,
    sha256_file,
)


def _fixture(path: Path, rows=None) -> Path:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "JAN-JUN_2022"
    headers = [
        "NOME_DELEGACIA",
        "NUM_BO",
        "ANO_BO",
        "CIDADE",
        "NOME_MUNICIPIO_CIRCUNSCRICAO",
        "DATA_OCORRENCIA_BO",
        "DATA_COMUNICACAO_BO",
        "LATITUDE",
        "LONGITUDE",
        "RUBRICA",
        "NATUREZA_APURADA",
        "LOGRADOURO",
        "DESCR_SUBTIPOLOCAL",
        "DESCR_CONDUTA",
    ]
    sheet.append(headers)
    example = [
        "TESTE",
        "1/2022",
        2022,
        "OUTRA CIDADE",
        "São Paulo",
        datetime(2021, 12, 31),
        datetime(2022, 1, 2),
        -23.5,
        -46.6,
        "RUBRICA SINTÉTICA",
        "NATUREZA SINTÉTICA",
        "VIA SINTÉTICA",
        "Via pública",
        "NULL",
    ]
    if rows is None:
        rows = [
            example,
            example,
            ["TESTE", "2/2022", 2022, "SÃO PAULO", "OUTRA CIDADE", "01/01/2022", "02/01/2022"],
            [
                "TESTE",
                "3/2022",
                2022,
                "SÃO PAULO",
                "SAO PAULO",
                None,
                "31/02/2022",
                0,
                None,
                None,
                None,
            ],
        ]
    for row in rows:
        sheet.append(row)
    workbook.save(path)
    return path


def test_export_retains_capital_missing_and_duplicate_rows(tmp_path):
    source = _fixture(tmp_path / "SPDadosCriminais_2022.xlsx")
    original_hash = sha256_file(source)
    report = export_ssp_workbook(source, tmp_path / "output", tmp_path / "report", tmp_path / "raw")
    result = json.loads((tmp_path / "output/ssp_capital_2022.json").read_text("utf-8"))
    assert report["contagens"] == {"linhas_fonte": 4, "capital": 3, "outro_municipio": 1}
    records = result["registros"]
    assert len(records) == 3
    assert len({row["id_linha"] for row in records}) == 3
    assert records[0]["data_ocorrencia"] == "2021-12-31"
    assert records[0]["data_registro"] == "2022-01-02"
    assert records[0]["qualidade"]["fato_fora_ano_arquivo"] is True
    assert records[0]["descr_conduta"] is None
    assert records[0]["local"]["tipo"] is None
    assert records[0]["municipio_registro"] == "OUTRA CIDADE"
    assert records[2]["qualidade"]["coordenadas"] == "ausente_ou_incompleta"
    assert records[2]["qualidade"]["data_registro"] == "nao_interpretavel"
    assert report["duplicatas_capital"]["linhas_exatas_repetidas_em_todas_colunas"] == 1
    assert report["duplicatas_capital"]["chaves_bo_candidatas_distintas"] == 2
    assert sha256_file(source) == original_hash
    assert sha256_file(tmp_path / "raw" / source.name) == original_hash
    assert not report["fonte"]["raw_preexistente"]
    assert sum(row["linhas"] for row in report["contagens_por_mes_fato_categoria_recorte"]) == 4


def test_missing_actual_municipality_fails_without_fallback_to_registration(tmp_path):
    source = _fixture(tmp_path / "SPDadosCriminais_2022.xlsx")
    workbook = load_workbook(source)
    workbook.active["E1"] = "CAMPO_DESCONHECIDO"
    workbook.save(source)
    with pytest.raises(ValueError, match="município do fato ausente"):
        export_ssp_workbook(source, tmp_path / "output", tmp_path / "report")
    assert not (tmp_path / "output/ssp_capital_2022.json").exists()


def test_raw_collision_never_overwrites(tmp_path):
    source = _fixture(tmp_path / "SPDadosCriminais_2022.xlsx")
    raw = tmp_path / "raw"
    raw.mkdir()
    existing = raw / source.name
    existing.write_bytes(b"conteudo original diferente")
    with pytest.raises(FileExistsError):
        export_ssp_workbook(source, tmp_path / "out", tmp_path / "report", raw)
    assert existing.read_bytes() == b"conteudo original diferente"


@pytest.mark.parametrize(
    "lat,lon,status",
    [
        (None, None, "ausente_ou_incompleta"),
        (0, -46.6, "zero"),
        ("-23,5", "-46,6", "plausivel_envelope_capital"),
        ("x", "-46", "nao_numerica"),
        (float("nan"), -46, "nao_numerica"),
        (100, 190, "fora_limites_globais"),
        (-22, -45, "fora_envelope_aproximado_capital"),
    ],
)
def test_coordinate_validation_keeps_anomalies_distinct(lat, lon, status):
    assert coordinate_status(lat, lon)[2] == status


def test_dates_missing_impossible_and_registration_alias():
    assert parse_date("NULL") == (None, "ausente")
    assert parse_date("31/02/2024") == (None, "nao_interpretavel")
    assert parse_date("29/02/2024") == ("2024-02-29", "valida")
    record = normalize_record(
        {
            "DATA_OCORRENCIA_BO": "03/01/2025",
            "DATA_REGISTRO": "02/01/2025",
            "DESC_PERIODO": "NOITE",
            "DESCR_TIPOLOCAL": "Via pública",
        },
        "2025",
        2,
        2025,
    )
    assert record["qualidade"]["registro_anterior_fato"]
    assert record["local"]["tipo"] == "Via pública"
    assert record["periodo_ocorrencia"] == "NOITE"


def test_reader_matches_openpyxl_values_and_rejects_formula(tmp_path):
    source = _fixture(tmp_path / "SPDadosCriminais_2022.xlsx")
    baseline = load_workbook(source, read_only=True, data_only=True)
    stream = WorkbookStream(source)
    values = list(stream.rows(stream.sheets[0][1]))
    assert list(values[1][1].values()) == list(
        next(baseline.active.iter_rows(min_row=2, max_row=2, values_only=True))
    )
    stream.close()
    baseline.close()
    workbook = load_workbook(source)
    workbook.active["F2"] = "=NOW()"
    workbook.save(source)
    stream = WorkbookStream(source)
    with pytest.raises(ValueError, match="Fórmula"):
        list(stream.rows(stream.sheets[0][1]))
    stream.close()


@pytest.mark.parametrize(
    "value,expected",
    [
        ("S.PAULO", True),
        ("s.paulo", True),
        ("S. PAULO", True),
        ("SÃO PAULO", True),
        ("São Paulo", True),
        (" SAO  PAULO ", True),
        ("PAULO DE FARIA", False),
        ("SÃO PAULO DO POTENGI", False),
        ("SAO PAULO II", False),
        ("S.PAULO DO POTENGI", False),
        (None, False),
    ],
)
def test_verified_capital_aliases_are_exact(value, expected):
    from src.ingest.ssp import is_sao_paulo_capital

    assert is_sao_paulo_capital(value) is expected


def test_real_source_city_alias_and_registration_disagreement(tmp_path):
    rows = [
        ["TESTE", "1", 2022, "OUTRA CIDADE", "S.PAULO", "01/01/2022", "02/01/2022"],
        ["TESTE", "2", 2022, "S.PAULO", "OUTRA CIDADE", "01/01/2022", "02/01/2022"],
        ["TESTE", "3", 2022, "S.PAULO", None, "01/01/2022", "02/01/2022"],
    ]
    source = _fixture(tmp_path / "SPDadosCriminais_2022.xlsx", rows)
    report = export_ssp_workbook(source, tmp_path / "out", tmp_path / "report")
    records = json.loads((tmp_path / "out/ssp_capital_2022.json").read_text("utf-8"))["registros"]
    assert len(records) == 1
    assert records[0]["municipio_ocorrencia"] == "S.PAULO"
    assert report["contagens"]["capital"] == 1
    assert report["contagens"]["outro_municipio"] == 1
    assert report["contagens"]["municipio_ausente"] == 1


def test_cli_parallel_annual_files(tmp_path):
    import subprocess
    import sys

    source_dir = tmp_path / "inputs"
    source_dir.mkdir()
    one = _fixture(source_dir / "SPDadosCriminais_2022.xlsx")
    two = _fixture(source_dir / "SPDadosCriminais_2023.xlsx")
    script = Path(__file__).resolve().parents[1] / "scripts/export_ssp_json.py"
    result = subprocess.run(
        [
            sys.executable,
            str(script),
            str(one),
            str(two),
            "--workers",
            "2",
            "--output-dir",
            str(tmp_path / "output"),
            "--report-dir",
            str(tmp_path / "report"),
            "--raw-dir",
            str(tmp_path / "raw"),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    for year in (2022, 2023):
        payload = json.loads((tmp_path / f"output/ssp_capital_{year}.json").read_text("utf-8"))
        assert len(payload["registros"]) == 3
    assert not list((tmp_path / "output").glob("*.partial"))


def test_export_preserves_formula_cache_without_executing(tmp_path):
    from zipfile import ZipFile

    source = _fixture(tmp_path / "SPDadosCriminais_2022.xlsx")
    with ZipFile(source) as archive:
        items = {name: archive.read(name) for name in archive.namelist()}
    xml = items["xl/worksheets/sheet1.xml"].decode()
    xml = xml.replace("<v>-46.6</v>", "<f>1+1</f><v>-46.6</v>", 1)
    items["xl/worksheets/sheet1.xml"] = xml.encode()
    with ZipFile(source, "w") as archive:
        for name, content in items.items():
            archive.writestr(name, content)
    report = export_ssp_workbook(source, tmp_path / "out", tmp_path / "report")
    data = json.loads((tmp_path / "out/ssp_capital_2022.json").read_text("utf-8"))
    row = data["registros"][0]
    assert row["localidade"]["longitude"] == -46.6
    assert row["formulas_originais"]["LONGITUDE"]["formula"] == "1+1"
    assert row["qualidade"]["formula_cache_nao_verificado"] is True
    assert report["contagens"]["celulas_com_formula"] == 1
