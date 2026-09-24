"""Coleta pública ou importa captura feita pelo usuário no navegador autenticado."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.ingest.strava import (  # noqa: E402
    MAP_URL,
    PublicClient,
    StravaAccessError,
    StravaDataError,
    discover_segment_ids,
    normalize_segment,
    paginate_leaderboard,
    segment_from_html,
    utc_now,
    validate_municipality,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--segment-id", type=int, action="append", default=[])
    parser.add_argument("--map-url", default=MAP_URL)
    parser.add_argument("--map-html", type=Path)
    parser.add_argument("--browser-export", type=Path)
    parser.add_argument("--coordinate-order", choices=("latlon", "lonlat"))
    parser.add_argument(
        "--municipality-geojson", type=Path, help="Limite oficial SP capital em WGS84"
    )
    parser.add_argument("--leaderboard-entries-key")
    parser.add_argument("--max-pages", type=int)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    args = parser.parse_args()
    if any(i <= 0 for i in args.segment_id):
        parser.error("IDs devem ser inteiros positivos")
    if args.max_pages is not None and args.max_pages < 1:
        parser.error("--max-pages deve ser inteiro positivo")
    stamp = utc_now().replace(":", "").replace("+", "_")
    raw_dir = args.data_dir / "raw/strava" / stamp
    output = args.data_dir / "processed/strava" / stamp
    output.mkdir(parents=True, exist_ok=False)
    client = PublicClient(raw_dir)
    report = {
        "started_at_utc": utc_now(),
        "coverage": "observed_sample_not_city_census",
        "segments": [],
        "errors": [],
    }
    exports = {}
    boundary = None
    ids = set(args.segment_id)
    features = []
    try:
        if args.municipality_geojson:
            boundary_bytes = args.municipality_geojson.read_bytes()
            boundary = json.loads(boundary_bytes)
            report["municipal_boundary"] = {
                "path": str(args.municipality_geojson),
                "sha256": hashlib.sha256(boundary_bytes).hexdigest(),
                "crs_required": "EPSG:4326",
                "official_source_verification": "user_supplied_boundary",
            }
        if args.browser_export:
            shutil.copyfile(args.browser_export, raw_dir / "browser_capture.json")
            capture_bytes = args.browser_export.read_bytes()
            captured = json.loads(capture_bytes)
            if not isinstance(captured, dict) or not isinstance(captured.get("segments"), list):
                raise StravaDataError("Captura deve conter array segments")
            for item in captured["segments"]:
                if not isinstance(item, dict):
                    raise StravaDataError("Item inválido em segments da captura")
                sid = item.get("segment_id")
                if isinstance(sid, bool) or not isinstance(sid, int) or sid <= 0 or sid in exports:
                    raise StravaDataError("ID inválido ou repetido na captura")
                exports[sid] = item
            report["browser_export_sha256"] = hashlib.sha256(capture_bytes).hexdigest()
            report["capture_provenance"] = {
                k: captured.get(k)
                for k in (
                    "captured_at_utc",
                    "source_map_url",
                    "discovered_ids",
                    "discovery_provenance",
                    "errors",
                    "status",
                )
            }
            if captured.get("errors"):
                report["errors"].append(
                    "Captura do navegador contém erros; consulte capture_provenance.errors"
                )
            discovered = captured.get("discovered_ids", [])
            if not isinstance(discovered, list):
                raise StravaDataError("discovered_ids deve ser array")
            for sid in discovered:
                if isinstance(sid, bool) or not str(sid).isdigit() or int(sid) <= 0:
                    raise StravaDataError("ID inválido em discovered_ids")
                ids.add(int(sid))
            ids.update(exports)
        elif args.map_html or not ids:
            if args.map_html:
                shutil.copyfile(args.map_html, raw_dir / "map_import.html")
                map_bytes = args.map_html.read_bytes()
                html = map_bytes.decode("utf-8-sig")
                report["map_import_sha256"] = hashlib.sha256(map_bytes).hexdigest()
            else:
                html = client.get(args.map_url, "map.html")
            discovered = discover_segment_ids(html)
            report["map_discovered_ids"] = discovered
            report["map_discovery_context"] = {
                "map_url": args.map_url,
                "observed_at_utc": utc_now(),
                "geographic_coverage": "not_verified_from_static_html",
            }
            ids.update(discovered)
            if not discovered:
                report["errors"].append(
                    "HTML do mapa não contém links de segmentos; "
                    "descoberta depende do mapa renderizado/autenticado"
                )
        report["ids_requested_or_discovered"] = sorted(ids)
        for segment_id in sorted(ids):
            status = {
                "segment_id": segment_id,
                "detail_status": "pending",
                "leaderboard_status": "pending",
            }
            report["segments"].append(status)
            captured_segment = exports.get(segment_id)
            if args.browser_export and captured_segment is None:
                status.update(detail_status="not_captured", leaderboard_status="not_captured")
                continue  # Importar captura local nunca inicia novas requisições de rede.
            try:
                raw_segment = (
                    captured_segment.get("segment")
                    if captured_segment is not None
                    else segment_from_html(
                        client.get(
                            f"https://www.strava.com/segments/{segment_id}",
                            f"segment_{segment_id}.html",
                        ),
                        segment_id,
                    )
                )
                segment = normalize_segment(raw_segment, segment_id, args.coordinate_order)
                segment["source_url"] = f"https://www.strava.com/segments/{segment_id}"
                segment["collected_at_utc"] = (
                    captured_segment.get("collected_at_utc")
                    if captured_segment is not None
                    else utc_now()
                )
                if captured_segment is not None:
                    segment["discovery_provenance"] = captured_segment.get("discovery_provenance")
                if boundary is not None:
                    segment = validate_municipality(segment, boundary)
                (output / f"segment_{segment_id}.json").write_text(
                    json.dumps(segment, ensure_ascii=False, indent=2), encoding="utf-8"
                )
                status["detail_status"] = "extracted"
                status["municipality_validation"] = segment["municipality_validation"]
                status["foot_sport_verified"] = segment["foot_sport_verified"]
                if (
                    segment["foot_sport_verified"]
                    and segment["municipality_validation"] == "inside"
                ):
                    features.append(
                        {
                            "type": "Feature",
                            "geometry": segment["geometry"],
                            "properties": {k: v for k, v in segment.items() if k != "geometry"},
                        }
                    )
            except StravaAccessError as exc:
                status.update(
                    detail_status="blocked",
                    detail_error=str(exc),
                    leaderboard_status="not_attempted_after_access_failure",
                )
                raise
            except (StravaDataError, KeyError) as exc:
                status["detail_status"] = "incomplete"
                status["detail_error"] = str(exc)
            try:

                def fetch(page):
                    if captured_segment is not None:
                        pages = captured_segment.get("leaderboard_pages", [])
                        if not isinstance(pages, list) or page > len(pages):
                            raise StravaDataError(f"Captura não inclui página {page}")
                        return pages[page - 1]
                    url = f"https://www.strava.com/frontend/segments/{segment_id}/leaderboard?filter_type=all&gender=overall&page={page}"
                    return client.get(
                        url, f"leaderboard_{segment_id}_{page}.json", expect_json=True
                    )

                ranking = paginate_leaderboard(fetch, args.leaderboard_entries_key, args.max_pages)
                (output / f"leaderboard_{segment_id}.json").write_text(
                    json.dumps(ranking, ensure_ascii=False, indent=2), encoding="utf-8"
                )
                status["leaderboard_status"] = "complete_visible_pagination"
                status["leaderboard_rows"] = ranking["rows_obtained"]
            except StravaAccessError as exc:
                status.update(leaderboard_status="blocked", leaderboard_error=str(exc))
                raise
            except (StravaDataError, KeyError) as exc:
                status["leaderboard_status"] = "incomplete"
                status["leaderboard_error"] = str(exc)
    except (StravaDataError, OSError, ValueError, KeyError) as exc:
        report["errors"].append(str(exc))
    finally:
        if features:
            (output / "segments_sao_paulo.geojson").write_text(
                json.dumps({"type": "FeatureCollection", "features": features}, ensure_ascii=False),
                encoding="utf-8",
            )
        report["eligible_municipal_segments"] = len(features)
        report["ids_requested_or_discovered"] = sorted(ids)
        attempted = {s["segment_id"] for s in report["segments"]}
        report["ids_not_attempted"] = sorted(ids - attempted)
        report["finished_at_utc"] = utc_now()
        complete = (
            bool(ids)
            and len(attempted) == len(ids)
            and not report["errors"]
            and all(
                s["detail_status"] == "extracted"
                and s["leaderboard_status"] == "complete_visible_pagination"
                and s.get("foot_sport_verified")
                and s.get("municipality_validation") == "inside"
                for s in report["segments"]
            )
        )
        report["status"] = "complete_for_supplied_ids" if complete else "partial_or_blocked"
        (output / "collection_report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    print(
        json.dumps(
            {
                "report": str(output / "collection_report.json"),
                "status": report["status"],
                "ids_attempted": len(report["segments"]),
                "eligible_segments": len(features),
            },
            ensure_ascii=False,
        )
    )
    return 0 if report["status"] == "complete_for_supplied_ids" else 2


if __name__ == "__main__":
    raise SystemExit(main())
