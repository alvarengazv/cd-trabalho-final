"""Casos controlados: polilinha, ponto-linha e deduplicação conservadora SSP."""

import hashlib
import json

import numpy as np
import pytest
from shapely.geometry import LineString, box

from scripts import build_strava_pilot as pilot
from src.geo.assignment import nearest_assignment
from src.ingest.strava_api import TEST_IDS, decode_polyline


def test_known_google_polyline_coordinates_and_order():
    # Exemplo público do algoritmo Google; a saída deve ser lon/lat.
    result = decode_polyline("_p~iF~ps|U_ulLnnqC_mqNvxq`@")
    assert np.allclose(result, [[-120.2, 38.5], [-120.95, 40.7], [-126.453, 43.252]])


@pytest.mark.parametrize("encoded", ["", "_", "????", "\x00"])
def test_invalid_or_degenerate_polyline_is_not_a_zero_location(encoded):
    with pytest.raises(ValueError):
        decode_polyline(encoded)


def test_user_ids_are_deduplicated():
    assert len(TEST_IDS) == len(set(TEST_IDS)) == 21


def test_distance_uses_line_interior_and_unique_numeric_tie_break():
    # O ponto está perto do meio da linha longa, longe de seus vértices.
    lines = [LineString([(0, 0), (1000, 0)]), LineString([(450, 50), (550, 50)])]
    owners, distances = nearest_assignment(np.array([[500, 1], [500, 25]]), lines, [30, 20])
    assert owners.tolist() == [30, 20]
    assert distances.tolist() == [1, 25]
    assert len(owners) == 2  # Não retorna dois segmentos no empate.


def test_empty_points_and_invalid_lines():
    owners, distances = nearest_assignment([], [LineString([(0, 0), (1, 0)])], [1])
    assert len(owners) == len(distances) == 0
    with pytest.raises(ValueError):
        nearest_assignment([[0, 0]], [], [])


def fixture_row(key, date="2025-05-01", lat=-23.55, lon=-46.635, kind="Via Pública"):
    return {
        "id_linha": key,
        "chave_bo_candidata_sha256": key,
        "data_ocorrencia": date,
        "localidade": {"latitude": lat, "longitude": lon},
        "local": {"tipo": kind},
        "tipo_crime": {"natureza_apurada": "FURTO"},
    }


def prepare_ssp(tmp_path, monkeypatch, rows):
    monkeypatch.setattr(pilot, "ROOT", tmp_path)
    path = tmp_path / "data/processed/ssp/ssp_capital_2025.json"
    path.parent.mkdir(parents=True)
    content = (
        '{"registros":[\n' + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]}\n"
    )
    path.write_text(content, encoding="utf-8")
    path.with_suffix(".manifest.json").write_text(
        json.dumps(
            {
                "saida": {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()},
                "fonte": {"sha256": "synthetic-test-source"},
            }
        ),
        encoding="utf-8",
    )
    return path


def test_ssp_merge_and_conflict_even_when_other_row_is_outside_year(tmp_path, monkeypatch):
    rows = [
        fixture_row("same"),
        fixture_row("same"),
        fixture_row("conflict"),
        fixture_row("conflict", date="2024-12-31"),
        fixture_row("mixed"),
        fixture_row("mixed", kind="Residência"),
        fixture_row("zero", lat=0),
        fixture_row("missing", lat=None),
    ]
    prepare_ssp(tmp_path, monkeypatch, rows)
    region = box(*pilot.transform(pilot.TO_UTM, box(-46.64, -23.56, -46.63, -23.54)).bounds)
    records, audit, _ = pilot.read_ssp(2025, region, box(-47, -24, -46, -23))
    assert len(records) == 2
    assert sorted(r["rows"] for r in records) == [2, 2]
    assert sum(r["public_road"] for r in records) == 1
    assert audit["candidate_keys_excluded_date_coordinate_conflict"] == 1
    assert audit["rows_zero_or_out_of_range_coordinates"] == 1
    assert audit["rows_missing_or_invalid_coordinates"] == 1


def test_ssp_hash_mismatch_blocks_build(tmp_path, monkeypatch):
    path = prepare_ssp(tmp_path, monkeypatch, [fixture_row("a")])
    path.write_bytes(path.read_bytes() + b"\n")
    region = pilot.transform(pilot.TO_UTM, box(-46.64, -23.56, -46.63, -23.54))
    with pytest.raises(ValueError, match="SHA-256"):
        pilot.read_ssp(2025, region, box(-47, -24, -46, -23))


def test_all_sports_and_long_segments_are_included_but_cross_boundary_is_flagged(
    tmp_path, monkeypatch
):
    # O trecho de exemplo tem centenas de km: nenhum antigo limite de comprimento
    # ou de modalidade deve excluí-lo quando toda a linha estiver no município sintético.
    ids = [1, 2, 3, 4, 5]
    responses = []
    for segment_id, sport in zip(ids, ["Run", "Ride", "InlineSkate", "Walk", "Ride"]):
        encoded = "_p~iF~ps|U_ulLnnqC"
        if segment_id == 5:
            encoded += "_mqNvxq`@"  # Último ponto fora do limite controlado.
        responses.append(
            {
                "id": segment_id,
                "status": 200,
                "collected_at_utc": "2026-09-27T12:00:00Z",
                "body": {
                    "id": segment_id,
                    "name": sport,
                    "activity_type": sport,
                    "distance": 250000,
                    "effort_count": 0 if sport == "Walk" else (100 if segment_id == 1 else 20),
                    "athlete_count": 0 if sport == "Walk" else 10,
                    "map": {"polyline": encoded},
                },
            }
        )
    raw = tmp_path / "segments.json"
    raw.write_text(json.dumps({"responses": responses}), encoding="utf-8")
    monkeypatch.setattr(pilot, "RAW", raw)
    monkeypatch.setattr(pilot, "TEST_IDS", ids)
    inventory, selected, _ = pilot.read_segments(box(-121, 38, -120, 41))
    assert {s["activity_type"] for s in selected} == {"Run", "Ride", "InlineSkate", "Walk"}
    assert len(selected) == 4
    walk = next(s for s in selected if s["activity_type"] == "Walk")
    assert walk["efforts_per_athlete"] is None
    assert walk["combined_index"] == 0
    crossing = next(s for s in inventory if s["id"] == 5)
    assert crossing["municipality"] == "crosses_boundary"
    assert not crossing["selected"]


def test_effort_priority_changes_index_relative_to_equal_weights(tmp_path, monkeypatch):
    import math

    raw = {
        "responses": [
            {
                "id": i,
                "status": 200,
                "collected_at_utc": "2026-09-27T12:00:00Z",
                "body": {
                    "id": i,
                    "name": "controle",
                    "activity_type": "Run",
                    "distance": 250000,
                    "effort_count": e,
                    "athlete_count": a,
                    "map": {"polyline": "_p~iF~ps|U_ulLnnqC"},
                },
            }
            for i, e, a in [(1, 100, 10), (2, 50, 50)]
        ]
    }
    path = tmp_path / "snapshot.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    monkeypatch.setattr(pilot, "RAW", path)
    monkeypatch.setattr(pilot, "TEST_IDS", [1, 2])
    _, segments, _ = pilot.read_segments(box(-121, 38, -120, 41))
    first = segments[0]
    # Primeiro segmento lidera em tentativas, mas não em atletas.
    assert first["combined_index"] == pytest.approx(0.6 + 0.4 * math.log(11) / math.log(51))
    assert first["combined_index"] > (first["effort_index"] + first["athlete_index"]) / 2
