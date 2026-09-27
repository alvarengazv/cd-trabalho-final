"""Testes locais de sessão, paginação e retomada; não usam conta Strava."""

import json

import pytest

from src.ingest.strava import StravaAccessError, StravaDataError
from src.scraper import collect_details as scraper


def segment():
    return {
        "id": "123",
        "metadata": {"name": "Teste", "displayLocation": "São Paulo", "activityType": "Run"},
        "location": [[-23.5, -46.6], [-23.51, -46.61]],
        "totalAthletes": 26,
        "totalEfforts": 78,
        "measurements": {"distance": 1234.5},
    }


class FakePage:
    url = "https://www.strava.com/dashboard"

    def __init__(self, status=200, final_url=None, body=None):
        self.calls = []
        self.status = status
        self.final_url = final_url
        self.body = body

    def evaluate(self, script, args):
        self.calls.append(args)
        path = args["path"]
        if self.body is not None:
            body = self.body
        elif args["json"]:
            page = int(path.split("page=")[1])
            body = json.dumps(
                {
                    "totalCount": 26,
                    "entries": [
                        {"athleteId": i, "extra": {"preserve": True}}
                        for i in range((page - 1) * 25, min(26, page * 25))
                    ],
                }
            )
        else:
            body = (
                '<script type="application/json">'
                + json.dumps({"props": {"pageProps": {"segment": segment()}}})
                + "</script>"
            )
        return {
            "status": self.status,
            "url": self.final_url or scraper.BASE + path,
            "body": body,
            "content_type": "application/json" if args["json"] else "text/html",
        }


@pytest.fixture(autouse=True)
def no_delay(monkeypatch):
    monkeypatch.setattr(scraper.time, "sleep", lambda _: None)


def test_csv_bom_quoted_names_filter_and_duplicate_conflicts(tmp_path):
    csv = tmp_path / "input.csv"
    csv.write_text(
        '\ufeffid,nome,esporte\n123,"Teste, parque",Run\n124,Bike,Ride\n', encoding="utf-8"
    )
    rows, info = scraper.load_csv(csv)
    assert [r["id"] for r in rows] == ["123"]
    assert rows[0]["nome"] == "Teste, parque"
    assert info["sports"] == {"Run": 1, "Ride": 1}
    assert len(scraper.load_csv(csv, True)[0]) == 2
    csv.write_text("id,esporte\n123,Run\n123,Ride\n", encoding="utf-8")
    with pytest.raises(StravaDataError, match="conflitantes"):
        scraper.load_csv(csv)


@pytest.mark.parametrize("sid", ["../123", "0", "1.5", "", "https://evil.example"])
def test_invalid_csv_ids_rejected(tmp_path, sid):
    csv = tmp_path / "input.csv"
    csv.write_text(f"id,esporte\n{sid},Run\n", encoding="utf-8")
    with pytest.raises(StravaDataError):
        scraper.load_csv(csv)


def test_complete_two_page_collection_and_raw_provenance(tmp_path):
    page = FakePage()
    result = scraper.collect_one(scraper.BrowserClient(page), {"id": "123"}, tmp_path)
    assert len(page.calls) == 3
    assert result["leaderboard"]["rows_obtained"] == 26
    assert result["leaderboard"]["entries"][-1]["extra"] == {"preserve": True}
    assert result["requested_fields"]["measurements"]["distance"] == 1234.5
    assert result["geometry_status"] == "pending"
    assert "coordinate-order" in result["geometry_error"]
    assert result["normalized_segment"] is None
    provenance = json.loads((tmp_path / "leaderboard_000002.json.provenance.json").read_text())
    assert provenance["sha256"] == scraper.digest(
        (tmp_path / "leaderboard_000002.json").read_bytes()
    )
    assert not any(k in provenance for k in ("cookies", "password", "headers", "token"))


@pytest.mark.parametrize(
    "status,final_url,body",
    [
        (401, None, "denied"),
        (403, None, "denied"),
        (429, None, "rate limit"),
        (200, "https://www.strava.com/login", "<html>Login</html>"),
        (200, None, '<form><input type="password"></form>'),
        (200, "https://example.com/redirect", "redirect"),
        (200, None, "<html>Challenge</html>"),
    ],
)
def test_access_failure_stops_further_requests(tmp_path, status, final_url, body):
    page = FakePage(status, final_url, body)
    client = scraper.BrowserClient(page)
    path = "/frontend/segments/123/leaderboard?filter_type=all&gender=overall&page=1"
    with pytest.raises(StravaAccessError):
        client.get(path, tmp_path / "first.json", expect_json=True)
    assert (tmp_path / "first.json").exists()
    with pytest.raises(StravaAccessError):
        client.get(path, tmp_path / "second.json", expect_json=True)
    assert len(page.calls) == 1
    assert not (tmp_path / "second.json").exists()


def test_foreign_origin_and_endpoint_rejected_before_fetch(tmp_path):
    page = FakePage()
    client = scraper.BrowserClient(page)
    with pytest.raises(StravaDataError):
        client.get("https://evil.example", tmp_path / "bad")
    page.url = "https://www.strava.com.evil.example"
    with pytest.raises(StravaAccessError):
        client.get("/segments/123", tmp_path / "bad")
    assert page.calls == []


def test_page_limit_is_partial_not_truncated_success(tmp_path):
    with pytest.raises(StravaDataError, match="excedem"):
        scraper.collect_one(scraper.BrowserClient(FakePage()), {"id": "123"}, tmp_path, max_pages=1)
    assert (tmp_path / "leaderboard_000001.json").exists()
    assert not (tmp_path / "leaderboard_000002.json").exists()


def args_for(tmp_path, monkeypatch):
    monkeypatch.setattr(scraper, "ROOT", tmp_path)
    csv = tmp_path / "input.csv"
    csv.write_text("id,esporte\n123,Run\n", encoding="utf-8")
    return scraper.parser().parse_args(["--csv", str(csv), "--run", "test", "--limit", "1"])


def test_resume_skips_verified_completed_and_detects_tampering(tmp_path, monkeypatch):
    args = args_for(tmp_path, monkeypatch)
    first = scraper.prepare_run(args)
    assert scraper.run_batch(args, scraper.BrowserClient(FakePage()), first) == 0
    completed = scraper.prepare_run(args)
    page = FakePage()
    assert scraper.run_batch(args, scraper.BrowserClient(page), completed) == 0
    assert page.calls == []
    output = completed[3] / "segment_123.json"
    output.write_text("{}", encoding="utf-8")
    with pytest.raises(StravaDataError, match="ausente/alterada"):
        scraper.prepare_run(args)


def test_failed_attempt_preserved_and_restart_fetches_page_one(tmp_path, monkeypatch):
    args = args_for(tmp_path, monkeypatch)
    failed = FakePage(body="<script>{}</script>")
    assert scraper.run_batch(args, scraper.BrowserClient(failed), scraper.prepare_run(args)) == 2
    partial_files = list((tmp_path / "data/raw").rglob("segment.html"))
    assert len(partial_files) == 1
    before = partial_files[0].read_bytes()
    page = FakePage()
    assert scraper.run_batch(args, scraper.BrowserClient(page), scraper.prepare_run(args)) == 0
    assert "page=1" in page.calls[1]["path"]
    assert partial_files[0].read_bytes() == before
    assert len(list((tmp_path / "data/raw").rglob("segment.html"))) == 2


def test_changed_csv_does_not_mix_snapshots(tmp_path, monkeypatch):
    args = args_for(tmp_path, monkeypatch)
    scraper.prepare_run(args)
    args.csv.write_text("id,esporte\n124,Run\n", encoding="utf-8")
    with pytest.raises(StravaDataError, match="mudou"):
        scraper.prepare_run(args)


def test_interrupt_retains_raw_and_does_not_mark_complete(tmp_path, monkeypatch):
    args = args_for(tmp_path, monkeypatch)
    page = FakePage()
    original = page.evaluate

    def interrupted(script, params):
        if params["json"]:
            raise KeyboardInterrupt
        return original(script, params)

    page.evaluate = interrupted
    assert scraper.run_batch(args, scraper.BrowserClient(page), scraper.prepare_run(args)) == 2
    report = json.loads(
        (tmp_path / "data/processed/strava_authenticated/test/collection_report.json").read_text(
            encoding="utf-8"
        )
    )
    assert report["status"] == "partial"
    assert report["remaining"] == 1
    assert report["completed"] == {}


@pytest.mark.parametrize("key", ["totalAthletes", "totalEfforts", "location", "measurements"])
def test_missing_fields_never_completed(key):
    raw = segment()
    del raw[key]
    with pytest.raises(StravaDataError):
        scraper.requested_fields(raw)


def test_coordinate_order_only_applied_when_explicit(tmp_path):
    result = scraper.collect_one(
        scraper.BrowserClient(FakePage()), {"id": "123"}, tmp_path, coordinate_order="latlon"
    )
    assert result["normalized_segment"]["geometry"]["coordinates"][0] == [-46.6, -23.5]
    assert result["geometry_status"] == "pending_official_boundary"


def test_chrome_is_default_browser():
    args = scraper.parser().parse_args([])
    assert args.channel == "chrome"
