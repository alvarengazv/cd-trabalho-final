import csv
import sqlite3
from datetime import datetime, timezone
from unittest.mock import Mock, patch

from src.ingest.strava_batch import cooldown, read_ids, run


def test_ids_and_quota(tmp_path):
    source = tmp_path / "in.csv"
    source.write_text("id,nome\n1,A\n1,A\n2,B\n", encoding="utf-8")
    assert read_ids(source) == [1, 2]
    now = datetime(2026, 10, 26, 12, 14, tzinfo=timezone.utc)
    assert cooldown({"X-ReadRateLimit-Limit": "100,1000",
                     "X-ReadRateLimit-Usage": "100,200"}, 200, now) == "2026-10-26T12:15:05+00:00"
    assert cooldown({"X-RateLimit-Limit": "200,2000",
                     "X-RateLimit-Usage": "10,2000"}, 200, now) == "2026-10-27T00:00:05+00:00"


def response(sid, status=200):
    result = Mock(status_code=status, headers={})
    result.text = '{"id": %d, "name": "Teste", "map": {"polyline": "abc"}}' % sid
    result.content = result.text.encode()
    result.json.return_value = {"id": sid}
    return result


def test_resume_and_export_without_api(tmp_path, monkeypatch):
    source, checkpoint, output = [tmp_path / name for name in ("in.csv", "state.db", "out.csv")]
    source.write_text("id\n1\n2\n3\n", encoding="utf-8")
    monkeypatch.setenv("STRAVA_ACCESS_TOKEN", "test-only")
    session = Mock()
    session.headers = {}
    session.get.side_effect = [response(1), response(2, 401)]
    with patch("src.ingest.strava_batch.requests.Session") as factory:
        factory.return_value.__enter__.return_value = session
        run(source, checkpoint, output)
        assert session.get.call_count == 2
        session.get.reset_mock()
        session.get.side_effect = [response(2, 404), response(3)]
        run(source, checkpoint, output)
        assert session.get.call_count == 2
        assert session.get.call_args_list[0].args[0].endswith("/2")
        session.get.reset_mock()
        run(source, checkpoint, output, export_only=True)
        session.get.assert_not_called()
    with output.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert [row["http_status"] for row in rows] == ["200", "404", "200"]
    assert rows[1]["api.name"] == ""
    with sqlite3.connect(checkpoint) as db:
        assert db.execute("SELECT count(*) FROM responses").fetchone()[0] == 4
