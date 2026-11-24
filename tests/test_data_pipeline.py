"""Casos controlados das etapas de dados novas (sem dados reais)."""

import json

import numpy as np
import pandas as pd
from shapely.geometry import box

from scripts.build_explorer import cube, encode_polyline
from src.analysis.bo import locate
from src.analysis.strava import load_segments
from src.ingest.ssp_table import build_table


def _record(i, lat=-23.55, lon=-46.63, logradouro="RUA A"):
    return {
        "id_linha": f"2025:aba:{i}",
        "chave_bo_candidata_sha256": f"k{i}",
        "data_ocorrencia": "2025-01-02",
        "data_registro": "2025-01-03",
        "hora_ocorrencia": "10:00:00",
        "periodo_ocorrencia": None,
        "localidade": {"latitude": lat, "longitude": lon, "logradouro": logradouro, "bairro": None},
        "qualidade": {"coordenadas": "plausivel_envelope_capital"},
        "tipo_crime": {"rubrica": "Furto (art. 155)", "natureza_apurada": "FURTO - OUTROS"},
        "descr_conduta": None,
        "local": {"tipo": None, "subtipo": "Via Pública"},
    }


def test_build_table_confere_hash_e_marca_vedacao(tmp_path):
    import hashlib

    src = tmp_path / "ssp_capital_2025.json"
    lines = ['{"schema_version":"x","registros":[']
    recs = [_record(1), _record(2, lat=0.0, lon=0.0, logradouro="VEDAÇÃO DA DIVULGAÇÃO")]
    lines += [json.dumps(r, ensure_ascii=False) + ("," if k == 0 else "") for k, r in enumerate(recs)]
    lines.append("]}")
    src.write_text("\n".join(lines) + "\n", encoding="utf-8")
    digest = hashlib.sha256(src.read_bytes()).hexdigest()
    src.with_suffix(".manifest.json").write_text(json.dumps({"saida": {"sha256": digest}}))
    out = tmp_path / "t.parquet"
    info = build_table({2025: src}, out)
    table = pd.read_parquet(out)
    assert info["linhas_por_arquivo"] == {2025: 2}
    assert table["logradouro_vedado"].tolist() == [False, True]
    # manifesto adulterado interrompe a construção
    src.with_suffix(".manifest.json").write_text(json.dumps({"saida": {"sha256": "0" * 64}}))
    try:
        build_table({2025: src}, out)
    except ValueError:
        pass
    else:
        raise AssertionError("hash divergente deveria falhar")


def test_cube_agrega_so_unidades_conhecidas():
    frame = pd.DataFrame(
        {
            "c": ["a", "a", "b", "z"],
            "ano": [2022, 2022, 2025, 2022],
            "grupo": ["roubo", "roubo", "furto", "roubo"],
            "via_publica": [True, True, False, True],
            "faixa": ["noite", "noite", "manha", "noite"],
        }
    )
    flat = np.array(cube(frame, "c", {"a": 0, "b": 1})).reshape(-1, 6)
    assert flat.shape[0] == 2  # "z" fora do índice não entra
    row_a = flat[flat[:, 0] == 0][0]
    assert row_a[-1] == 2 and row_a[3] == 1


def test_locate_exclui_conflito_e_fora_do_limite():
    bo = pd.DataFrame(
        {
            "lat": [-23.55, -23.55, -23.0],
            "lon": [-46.63, -46.63, -46.0],
            "status_coord": ["plausivel_envelope_capital"] * 3,
            "conflito": [False, True, False],
        }
    )
    boundary = box(-46.7, -23.6, -46.6, -23.5)
    districts = [{"geometry": box(-46.7, -23.6, -46.6, -23.5).__geo_interface__,
                  "properties": {"codigo": "1"}}]
    out = locate(bo, boundary, districts)
    assert out["no_municipio"].tolist() == [True, False, False]
    assert out["distrito"].tolist()[0] == "1" and pd.isna(out["x"].iloc[1])


def test_load_segments_filtra_contagens_impossiveis_e_fora_da_cidade(tmp_path):
    from pyproj import Transformer

    to_utm = Transformer.from_crs(4326, 31983, always_xy=True).transform
    inside = encode_polyline([(-46.65, -23.55), (-46.64, -23.55)])
    outside = encode_polyline([(-47.5, -23.55), (-47.49, -23.55)])
    rows = [
        (1, 200, 1000, 50, inside),   # válido
        (2, 200, 10, 50, inside),     # tentativas < atletas
        (3, 200, -5, 1, inside),      # negativo
        (4, 200, 1000, 50, outside),  # fora do município
        (5, 404, None, None, None),   # sem resposta
    ]
    df = pd.DataFrame(
        [
            {"segment_id": i, "http_status": st, "api.id": i, "api.name": f"s{i}",
             "api.activity_type": "Ride", "api.effort_count": e, "api.athlete_count": a,
             "api.created_at": "2020-01-01T00:00:00Z", "api.map.polyline": poly,
             "collected_at_utc": "2026-01-01T00:00:00+00:00"}
            for i, st, e, a, poly in rows
        ]
    )
    csv = tmp_path / "seg.csv"
    df.to_csv(csv, index=False)
    x0, y0 = to_utm(-46.70, -23.60)
    x1, y1 = to_utm(-46.60, -23.50)
    seg, audit = load_segments(csv, box(x0, y0, x1, y1))
    assert seg["id"].tolist() == [1]
    assert audit["contagem_invalida"] == 2 and audit["fora_municipio"] == 1
    assert audit["http_nao_200"] == 1
    assert abs(seg["anos"].iloc[0] - 6.0) < 0.01  # anualização desde a criação
