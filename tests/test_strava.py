"""Fixtures sintéticas de contrato; não simulam execução autenticada real."""

import json

import pytest

from src.ingest.strava import (
    StravaDataError,
    discover_segment_ids,
    normalize_segment,
    paginate_leaderboard,
    segment_from_html,
    validate_municipality,
)


def sample_segment():
    return {
        "id": "123",
        "metadata": {
            "name": "Teste sintético",
            "displayLocation": "São Paulo",
            "activityType": "Run",
        },
        "location": [[-23.5, -46.6], [-23.51, -46.61]],
        "totalAthletes": 0,
        "totalEfforts": 0,
        "measurements": {"distance": 1500.5},
    }


def test_extract_next_data_and_observed_links():
    html = (
        '<a href="/segments/123">Ver segmento</a><script type="application/json">'
        + json.dumps({"props": {"pageProps": {"segment": sample_segment()}}})
        + "</script>"
    )
    assert discover_segment_ids(html) == [123]
    raw = segment_from_html(html, 123)
    row = normalize_segment(raw, 123, "latlon")
    assert row["geometry"]["coordinates"][0] == [-46.6, -23.5]
    assert row["total_athletes_all_time"] == 0
    assert row["municipality_validation"] == "pending_official_boundary"


def test_partial_public_response_does_not_invent_zero():
    with pytest.raises(StravaDataError, match="Resposta parcial"):
        normalize_segment({"id": "123", "metadata": {"name": "public"}}, 123)


def test_coordinate_order_is_never_guessed():
    with pytest.raises(StravaDataError, match="coordinate-order"):
        normalize_segment(sample_segment(), 123)


@pytest.mark.parametrize("bad", [None, -1, True, float("nan"), "1.234"])
def test_invalid_counts_fail(bad):
    raw = sample_segment()
    raw["totalAthletes"] = bad
    with pytest.raises(StravaDataError):
        normalize_segment(raw, 123, "latlon")


def test_city_label_does_not_prove_geometry_inside():
    raw = sample_segment()
    raw["location"] = [[0, 0], [0, 2]]
    segment = normalize_segment(raw, 123, "latlon")
    polygon = {"type": "Polygon", "coordinates": [[[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]]]}
    assert segment["city_label_matches_sao_paulo"]
    assert validate_municipality(segment, polygon)["municipality_validation"] == "crosses_boundary"


def test_paginate_ceiling_and_keep_every_returned_field():
    calls = []

    def fetch(page):
        calls.append(page)
        return {
            "totalCount": 26,
            "entries": [
                {"athleteId": n, "raw_other": "keep"}
                for n in range((page - 1) * 25, min(page * 25, 26))
            ],
        }

    result = paginate_leaderboard(fetch)
    assert calls == [1, 2]
    assert result["rows_obtained"] == 26
    assert result["athlete_identity_verified"]
    assert result["entries"][-1]["raw_other"] == "keep"


def test_zero_is_valid_empty_leaderboard():
    assert paginate_leaderboard(lambda _: {"totalCount": 0, "entries": []})["rows_obtained"] == 0


@pytest.mark.parametrize(
    "mode", ["truncated", "changed_total", "repeated_athlete", "repeated_page"]
)
def test_incomplete_pagination_never_claimed_complete(mode):
    def fetch(page):
        total = 50
        batch = [{"athlete_id": n} for n in range((page - 1) * 25, page * 25)]
        if page == 2:
            if mode == "truncated":
                batch = []
            if mode == "changed_total":
                total = 51
            if mode == "repeated_athlete":
                batch[0]["athlete_id"] = 0
            if mode == "repeated_page":
                batch = [{"athlete_id": n} for n in range(25)]
        return {"totalCount": total, "entries": batch}

    with pytest.raises(StravaDataError):
        paginate_leaderboard(fetch)


def test_unknown_ranking_schema_requires_explicit_key():
    with pytest.raises(StravaDataError, match="entries-key"):
        paginate_leaderboard(lambda _: {"totalCount": 1, "unknown": [{"athleteId": 1}]})
    result = paginate_leaderboard(
        lambda _: {"totalCount": 1, "unknown": [{"athleteId": 1}]}, "unknown"
    )
    assert result["rows_obtained"] == 1


@pytest.mark.parametrize("raw", [None, [], {"id": "123", "metadata": None}])
def test_malformed_segment_is_controlled(raw):
    with pytest.raises(StravaDataError):
        normalize_segment(raw, 123, "latlon")


def test_geojson_declares_actual_coordinate_order():
    raw = sample_segment()
    raw["location"] = {"type": "LineString", "coordinates": [[-46.6, -23.5], [-46.61, -23.51]]}
    row = normalize_segment(raw, 123, "latlon")
    assert row["source_coordinate_order"] == "lonlat"
    assert row["geometry"]["coordinates"][0] == [-46.6, -23.5]


@pytest.mark.parametrize(
    "polygon",
    [
        {
            "type": "Polygon",
            "coordinates": [
                [[320000, 7300000], [330000, 7300000], [330000, 7310000], [320000, 7300000]]
            ],
        },
        {"type": "FeatureCollection", "features": []},
        {
            "type": "Polygon",
            "coordinates": [[[0, 0], [1, 0], [1, 1], [0, 0]]],
            "crs": {"properties": {"name": "EPSG:31983"}},
        },
    ],
)
def test_invalid_boundary_never_treated_as_wgs84(polygon):
    with pytest.raises(StravaDataError):
        validate_municipality(normalize_segment(sample_segment(), 123, "latlon"), polygon)


def mock_response(status=200, body="<html></html>", url="https://www.strava.com/segments/123"):
    from requests import Response

    result = Response()
    result.status_code = status
    result._content = body.encode("utf-8")
    result.url = url
    result.encoding = "utf-8"
    result.headers["Content-Type"] = "text/html"
    return result


@pytest.mark.parametrize(
    "response",
    [
        mock_response(403),
        mock_response(429),
        mock_response(url="https://www.strava.com/login"),
        mock_response(
            body='<form action="/session"><input name="password" type="password"></form>'
        ),
    ],
)
def test_restricted_response_stops_subsequent_requests(tmp_path, monkeypatch, response):
    from src.ingest.strava import PublicClient, StravaAccessError

    client = PublicClient(tmp_path)
    calls = []

    def get(*args, **kwargs):
        calls.append(args[0])
        return response

    monkeypatch.setattr(client.session, "get", get)
    with pytest.raises(StravaAccessError):
        client.get("https://www.strava.com/segments/123", "first.html")
    with pytest.raises(StravaAccessError):
        client.get("https://www.strava.com/segments/456", "second.html")
    assert len(calls) == 1
    assert (tmp_path / "first.html.provenance.json").is_file()


def test_timeout_preserves_failure_provenance(tmp_path, monkeypatch):
    from requests import Timeout

    from src.ingest.strava import PublicClient, StravaAccessError

    client = PublicClient(tmp_path)

    def get(*args, **kwargs):
        raise Timeout()

    monkeypatch.setattr(client.session, "get", get)
    with pytest.raises(StravaAccessError, match="Timeout"):
        client.get("https://www.strava.com/segments/123", "first.html")
    provenance = json.loads((tmp_path / "first.html.provenance.json").read_text(encoding="utf-8"))
    assert provenance["response_received"] is False
    assert not (tmp_path / "first.html").exists()


def run_import(tmp_path, monkeypatch, segments, *, discovered=None, boundary=False):
    from scripts.collect_strava import main
    from src.ingest.strava import PublicClient

    capture = tmp_path / "capture.json"
    capture.write_text(
        json.dumps(
            {
                "segments": segments,
                "discovered_ids": discovered or [],
                "discovery_provenance": [
                    {
                        "segment_id": 123,
                        "map_url": "https://www.strava.com/maps",
                        "observed_at_utc": "2026-09-24T01:00:00Z",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    argv = [
        "collect_strava.py",
        "--browser-export",
        str(capture),
        "--coordinate-order",
        "latlon",
        "--data-dir",
        str(tmp_path / "data"),
    ]
    if boundary:
        path = tmp_path / "boundary.json"
        path.write_text(
            json.dumps(
                {
                    "type": "Polygon",
                    "coordinates": [[[-47, -24], [-46, -24], [-46, -23], [-47, -23], [-47, -24]]],
                }
            ),
            encoding="utf-8",
        )
        argv += ["--municipality-geojson", str(path)]
    monkeypatch.setattr("sys.argv", argv)

    def no_network(*args, **kwargs):
        pytest.fail("Import de captura não deve usar rede")

    monkeypatch.setattr(PublicClient, "get", no_network)
    code = main()
    report_path = next((tmp_path / "data/processed/strava").glob("*/collection_report.json"))
    return code, json.loads(report_path.read_text(encoding="utf-8"))


def captured_item(segment=None):
    return {
        "segment_id": 123,
        "segment": sample_segment() if segment is None else segment,
        "leaderboard_pages": [{"totalCount": 0, "entries": []}],
    }


def test_complete_pages_without_municipal_boundary_remain_partial(tmp_path, monkeypatch):
    code, report = run_import(tmp_path, monkeypatch, [captured_item()])
    assert code == 2
    assert report["status"] == "partial_or_blocked"
    assert report["segments"][0]["municipality_validation"] == "pending_official_boundary"
    assert report["capture_provenance"]["discovery_provenance"][0]["segment_id"] == 123


def test_captured_null_segment_and_missing_discovered_id_produce_report(tmp_path, monkeypatch):
    item = captured_item()
    item["segment"] = None
    code, report = run_import(tmp_path, monkeypatch, [item], discovered=["123", "456"])
    assert code == 2
    assert report["segments"][0]["detail_status"] == "incomplete"
    assert report["segments"][1]["detail_status"] == "not_captured"


@pytest.mark.parametrize("activity, expected", [("Run", 0), ("Ride", 2), (None, 2)])
def test_completion_requires_confirmed_foot_and_municipality(
    tmp_path, monkeypatch, activity, expected
):
    raw = sample_segment()
    raw["metadata"]["activityType"] = activity
    code, report = run_import(tmp_path, monkeypatch, [captured_item(raw)], boundary=True)
    assert code == expected
    assert report["eligible_municipal_segments"] == (1 if expected == 0 else 0)


def test_map_access_failure_still_saves_report(tmp_path, monkeypatch):
    from scripts.collect_strava import main
    from src.ingest.strava import PublicClient, StravaAccessError

    def blocked(*args, **kwargs):
        raise StravaAccessError("HTTP 429; coleta interrompida")

    monkeypatch.setattr(PublicClient, "get", blocked)
    monkeypatch.setattr("sys.argv", ["collect_strava.py", "--data-dir", str(tmp_path)])
    assert main() == 2
    report_path = next((tmp_path / "processed/strava").glob("*/collection_report.json"))
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["status"] == "partial_or_blocked"
    assert "429" in report["errors"][0]


def test_next_page_props_real_shape_and_leaderboard_key():
    from src.ingest.strava import leaderboard_page

    raw = sample_segment()
    page_props = {"segmentId": "123", "metadata": raw["metadata"],
                  "measurements": raw["measurements"],
                  "streams": {"location": raw["location"]},
                  "totalAthletes": 26, "totalEfforts": 78}
    html = '<script id="__NEXT_DATA__" type="application/json">' + json.dumps(
        {"props": {"pageProps": page_props}}) + "</script>"
    found = segment_from_html(html, 123)
    assert found["source_shape"] == "next_page_props"
    assert normalize_segment(found, 123, "latlon")["distance_m"] == 1500.5
    assert leaderboard_page({"totalCount": 1, "leaderboard": [{"athleteId": 7}]}) == (
        1, [{"athleteId": 7}]
    )
