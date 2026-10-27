"""Piloto local Strava x SSP; sem modelos, inferência causal ou dados pessoais no mapa.

Uso: python -m scripts.build_strava_pilot [--collect] [--year 2025]
--collect usa STRAVA_ACCESS_TOKEN do ambiente, nunca de arquivo versionado.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image
from pyproj import Transformer
from scipy.ndimage import gaussian_filter
from shapely import distance, points
from shapely.geometry import LineString, Point, shape
from shapely.ops import transform, unary_union

from src.geo.assignment import nearest_assignment
from src.ingest.strava_api import TEST_IDS, collect, decode_polyline

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/strava/piloto_api_2026-09-27.json"
RADII = [500, 1000, 2000]
DEFAULT_RADIUS = 2000
REGION_PADDING = max(RADII) + 400
TO_UTM = Transformer.from_crs(4326, 31983, always_xy=True).transform
TO_WGS = Transformer.from_crs(31983, 4326, always_xy=True).transform
TO_WEB = Transformer.from_crs(4326, 3857, always_xy=True).transform
FROM_WEB = Transformer.from_crs(3857, 4326, always_xy=True).transform
WEB_TO_UTM = Transformer.from_crs(3857, 31983, always_xy=True).transform
UTM_TO_WEB = Transformer.from_crs(31983, 3857, always_xy=True).transform


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_segments(boundary):
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    inventory = []
    for response in raw["responses"]:
        if response["status"] != 200:
            continue
        b = response["body"]
        if b.get("id") != response["id"]:
            raise ValueError("ID da resposta divergente")
        coordinates = decode_polyline(b.get("map", {}).get("polyline"))
        line = LineString(coordinates)
        metric = transform(TO_UTM, line)
        for field in ("effort_count", "athlete_count"):
            value = b.get(field)
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{b['id']}: {field} ausente ou inválido")
        inventory.append(
            {
                **{
                    k: b.get(k)
                    for k in (
                        "id",
                        "name",
                        "activity_type",
                        "distance",
                        "effort_count",
                        "athlete_count",
                        "created_at",
                        "updated_at",
                        "total_elevation_gain",
                        "average_grade",
                        "maximum_grade",
                        "hazardous",
                    )
                },
                "collected_at_utc": response["collected_at_utc"],
                "coordinates": coordinates,
                "geometry_length_m": round(metric.length, 2),
                "municipality": "inside"
                if boundary.covers(line)
                else "crosses_boundary"
                if boundary.intersects(line)
                else "outside",
            }
        )
    if {s["id"] for s in inventory} != set(TEST_IDS):
        raise ValueError("Coleta incompleta; revisar antes de selecionar o piloto")
    for segment in inventory:
        segment["selected"] = segment["municipality"] == "inside"
        segment["selection_reason"] = (
            "incluído; modalidade e comprimento sem restrição"
            if segment["selected"]
            else "fora ou cruza limite municipal"
        )
    selected = sorted([s for s in inventory if s["selected"]], key=lambda s: s["id"])
    emax = max(math.log1p(s["effort_count"]) for s in selected)
    amax = max(math.log1p(s["athlete_count"]) for s in selected)
    for s in selected:
        s["effort_index"] = math.log1p(s["effort_count"]) / emax if emax else 0
        s["athlete_index"] = math.log1p(s["athlete_count"]) / amax if amax else 0
        s["combined_index"] = 0.6 * s["effort_index"] + 0.4 * s["athlete_index"]
        s["efforts_per_athlete"] = (
            s["effort_count"] / s["athlete_count"] if s["athlete_count"] else None
        )
    return inventory, selected, raw


def read_ssp(year, region, boundary):
    """Lê o formato local linha a linha, sem carregar 0,5 GB de JSON de uma vez."""
    path = ROOT / f"data/processed/ssp/ssp_capital_{year}.json"
    manifest = json.loads(path.with_suffix(".manifest.json").read_text(encoding="utf-8"))
    signatures, conflicts, candidates = {}, set(), {}
    audit = Counter()
    digest = hashlib.sha256()
    west, south, east, north = transform(TO_WGS, region).bounds
    with path.open("rb") as stream:
        for raw_line in stream:
            digest.update(raw_line)
            text = raw_line.decode("utf-8").strip().rstrip(",")
            if not text.startswith('{"id_linha"'):
                continue
            r = json.loads(text)
            audit["source_rows"] += 1
            key = r.get("chave_bo_candidata_sha256")
            loc = r["localidade"]
            lat, lon, date = loc.get("latitude"), loc.get("longitude"), r.get("data_ocorrencia")
            signature = (date, lat, lon)
            if key:
                previous = signatures.setdefault(key, signature)
                if previous != signature:
                    conflicts.add(key)
            if not date or not date.startswith(f"{year}-"):
                audit["rows_outside_occurrence_year_or_missing"] += 1
                continue
            audit["rows_in_occurrence_year"] += 1
            if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in (lat, lon)):
                audit["rows_missing_or_invalid_coordinates"] += 1
                continue
            if not (-90 <= lat <= 90 and -180 <= lon <= 180) or lat == 0 or lon == 0:
                audit["rows_zero_or_out_of_range_coordinates"] += 1
                continue
            audit["rows_with_valid_numeric_coordinates"] += 1
            if not (west <= lon <= east and south <= lat <= north):
                continue
            audit["rows_in_pilot_bbox"] += 1
            if not key:
                audit["rows_missing_candidate_key_in_bbox"] += 1
                continue
            group = candidates.setdefault(
                key,
                {
                    "lat": lat,
                    "lon": lon,
                    "date": date,
                    "types": set(),
                    "natures": set(),
                    "rows": 0,
                },
            )
            group["types"].add(r["local"].get("tipo"))
            group["natures"].add(
                r["tipo_crime"].get("natureza_apurada")
                or r["tipo_crime"].get("rubrica")
                or "Não informada"
            )
            group["rows"] += 1
    if digest.hexdigest() != manifest["saida"]["sha256"]:
        raise ValueError("SSP difere do SHA-256 da extração auditada")
    audit["candidate_keys_in_bbox"] = len(candidates)
    valid = []
    for key, c in candidates.items():
        if key in conflicts:
            audit["candidate_keys_excluded_date_coordinate_conflict"] += 1
            continue
        if not boundary.covers(Point(c["lon"], c["lat"])):
            audit["candidate_keys_excluded_outside_municipality"] += 1
            continue
        c["x"], c["y"] = TO_UTM(c["lon"], c["lat"])
        c["public_road"] = c["types"] == {"Via Pública"}
        valid.append(c)
    audit["candidate_keys_valid_in_bbox"] = len(valid)
    print(json.dumps({"ssp_audit": audit}, ensure_ascii=False), flush=True)
    return (
        valid,
        dict(audit),
        {
            "path": str(path.relative_to(ROOT)),
            "sha256": digest.hexdigest(),
            "source_workbook_sha256": manifest["fonte"]["sha256"],
            "scope": "fatos no ano selecionado, presentes somente no arquivo nominal desse ano",
        },
    )


def png_uri(values, maximum):
    import base64
    import io

    scaled = np.clip(values / maximum, 0, 1) if maximum else np.zeros_like(values)
    stops = np.array([0, 0.22, 0.45, 0.66, 0.84, 1])
    colors = np.array(
        [
            [46, 196, 125],
            [111, 234, 89],
            [220, 242, 83],
            [255, 197, 66],
            [255, 113, 62],
            [246, 57, 104],
        ]
    )
    rgb = np.stack([np.interp(scaled, stops, colors[:, i]) for i in range(3)], axis=-1)
    alpha = np.where(scaled < 0.015, 0, np.minimum(0.85, scaled * 3.0)) * 255
    rgba = np.dstack([rgb, alpha]).astype(np.uint8)
    buffer = io.BytesIO()
    Image.fromarray(rgba).save(buffer, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def make_surfaces(selected, records, region):
    # Raster em Web Mercator para registro correto no Leaflet; distâncias em EPSG:31983.
    bounds = transform(TO_WEB, transform(TO_WGS, region)).bounds
    xmin, ymin, xmax, ymax = bounds
    width = max(220, math.ceil((xmax - xmin) / 20))
    height = max(220, math.ceil((ymax - ymin) / 20))
    xs = xmin + (np.arange(width) + 0.5) * (xmax - xmin) / width
    ys = ymax - (np.arange(height) + 0.5) * (ymax - ymin) / height
    wx, wy = np.meshgrid(xs, ys)
    ux, uy = WEB_TO_UTM(wx, wy)
    lines = [transform(TO_UTM, LineString(s["coordinates"])) for s in selected]
    surfaces = {metric: np.zeros((height, width)) for metric in ("combined", "effort", "athlete")}
    for segment, line in zip(selected, lines):
        if segment["effort_count"] == segment["athlete_count"] == 0:
            continue  # Traçado visível, sem fabricar intensidade para contadores zero.
        west, south, east, north = line.bounds
        mask = (ux >= west - 135) & (ux <= east + 135) & (uy >= south - 135) & (uy <= north + 135)
        dist = distance(points(np.column_stack([ux[mask], uy[mask]])), line)
        kernel = np.where(dist <= 135, np.exp(-0.5 * (dist / 45) ** 2), 0)
        for metric, surface in surfaces.items():
            surface[mask] = np.maximum(surface[mask], kernel * segment[f"{metric}_index"])
    strava = {metric: png_uri(surface, 1) for metric, surface in surfaces.items()}
    # Metros por pixel calculados no centro; projeção local aproximada para a suavização.
    cy, cx = height // 2, width // 2
    step_x = math.hypot(ux[cy, cx + 1] - ux[cy, cx], uy[cy, cx + 1] - uy[cy, cx])
    step_y = math.hypot(ux[cy + 1, cx] - ux[cy, cx], uy[cy + 1, cx] - uy[cy, cx])
    scenarios, crime_arrays = {}, {}
    xy = np.array([[r["x"], r["y"]] for r in records])
    owners, distances = nearest_assignment(xy, lines, [s["id"] for s in selected])
    for local in ("public", "all"):
        for radius in RADII:
            eligible = [
                i
                for i, r in enumerate(records)
                if distances[i] <= radius and (local == "all" or r["public_road"])
            ]
            segment_counts = Counter(int(owners[i]) for i in eligible)
            cells = Counter(
                (math.floor(records[i]["x"] / 100), math.floor(records[i]["y"] / 100))
                for i in eligible
            )
            raster = np.zeros((height, width))
            displayed = 0
            for (gx, gy), count in cells.items():
                # Agrega em células de 100 m; o HTML não recebe pontos ou IDs de BOs.
                if count < 3:
                    continue
                displayed += count
                px, py = UTM_TO_WEB((gx + 0.5) * 100, (gy + 0.5) * 100)
                col = int((px - xmin) / (xmax - xmin) * width)
                row = int((ymax - py) / (ymax - ymin) * height)
                if 0 <= row < height and 0 <= col < width:
                    raster[row, col] += count
            smooth = gaussian_filter(raster, (75 / step_y, 75 / step_x), mode="constant")
            density = smooth / (step_x * step_y) * 1e6
            key = f"{local}_{radius}"
            scenarios[key] = {
                "local": local,
                "radius_m": radius,
                "candidate_bos": len(eligible),
                "source_rows": sum(records[i]["rows"] for i in eligible),
                "counts_by_segment": {str(s["id"]): segment_counts[s["id"]] for s in selected},
                "months": dict(sorted(Counter(records[i]["date"][:7] for i in eligible).items())),
                "nature_memberships": dict(
                    Counter(n for i in eligible for n in records[i]["natures"]).most_common()
                ),
                "displayed_bos": displayed,
                "suppressed_bos": len(eligible) - displayed,
                "cells": len(cells),
                "cells_shown": sum(v >= 3 for v in cells.values()),
            }
            crime_arrays[key] = density
            assert sum(segment_counts.values()) == len(eligible)
    # Escala SSP compartilhada por todos os filtros; comparação de cores entre cenários possível.
    crime_max = max(float(a.max()) for a in crime_arrays.values())
    for key, array in crime_arrays.items():
        scenarios[key]["image"] = png_uri(array, crime_max)
    west, south = FROM_WEB(xmin, ymin)
    east, north = FROM_WEB(xmax, ymax)
    return {
        "bounds": [[south, west], [north, east]],
        "strava": strava,
        "crime_scale_max_per_km2": math.ceil(crime_max),
        "scenarios": scenarios,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("--year", type=int, default=2025)
    args = parser.parse_args()
    if args.collect:
        collect(RAW)
    boundary_path = ROOT / "data/interim/geography/sao_paulo_capital_ibge_2022_wgs84.geojson"
    geo = json.loads(boundary_path.read_text(encoding="utf-8"))
    boundary = (
        unary_union([shape(f["geometry"]) for f in geo["features"]])
        if geo["type"] == "FeatureCollection"
        else shape(geo.get("geometry", geo))
    )
    inventory, selected, raw = read_segments(boundary)
    lines = [transform(TO_UTM, LineString(s["coordinates"])) for s in selected]
    region = unary_union(lines).envelope.buffer(REGION_PADDING).envelope
    anchor = next(s for s in selected if s["id"] == 17785829)
    center = transform(TO_UTM, LineString(anchor["coordinates"])).centroid
    west, south, east, north = transform(TO_WGS, center.buffer(3200).envelope).bounds
    records, audit, source = read_ssp(args.year, region, boundary)
    if not records:
        raise ValueError("Nenhum BO candidato elegível no entorno; revisar auditoria")
    surfaces = make_surfaces(selected, records, region)
    overlaps = []
    for i, line in enumerate(lines):
        for j in range(i + 1, len(lines)):
            shared = min(
                line.intersection(lines[j].buffer(15)).length / line.length,
                lines[j].intersection(line.buffer(15)).length / lines[j].length,
            )
            if shared >= 0.25:
                overlaps.append(
                    {
                        "ids": [selected[i]["id"], selected[j]["id"]],
                        "minimum_shared_fraction_within_15m": round(shared, 3),
                    }
                )
    result = {
        "schema": "strava_ssp_pilot_v2",
        "focus_bounds": [[south, west], [north, east]],
        "default_radius_m": DEFAULT_RADIUS,
        "radii_m": RADII,
        "sports": dict(Counter(s["activity_type"] for s in selected)),
        "built_at_utc": datetime.now(timezone.utc).isoformat(),
        "year": args.year,
        "snapshot_date": raw["responses"][0]["collected_at_utc"][:10],
        "inventory": inventory,
        "segments": selected,
        "audit": audit,
        "ssp_source": source,
        "strava_raw_sha256": sha256(RAW),
        "boundary_sha256": sha256(boundary_path),
        "api_fields_observed": sorted(set().union(*(r["body"].keys() for r in raw["responses"]))),
        "overlap_audit": overlaps,
        "api_last_limits": raw["responses"][-1]["headers"],
        "method": {
            "crs_distance": "EPSG:31983",
            "anchor_id": 17785829,
            "sports_scope": "all_returned_sports",
            "max_segment_m": None,
            "max_anchor_distance_m": None,
            "municipality_policy": "exclude_cross_boundary_keep_full_original_lines",
            "region_padding_m": REGION_PADDING,
            "raster_web_mercator_pixel_m": 20,
            "crime_cell_m": 100,
            "minimum_bos_per_cell": 3,
            "crime_kernel_sigma_m": 75,
            "strava_kernel_sigma_m": 45,
            "strava_overlap": "maximum_not_sum",
            "tie_tolerance_m": 1e-6,
            "crime_unit": "chave candidata delegacia + NUM_BO + ANO_BO",
            "combined": "0.6*log1p(E)/max(log1p(E)) + 0.4*log1p(A)/max(log1p(A))",
            "source_crs": "WGS84 para Strava; SSP assumido compatível, sem metadado CRS confirmado",
        },
        **surfaces,
    }
    out = ROOT / "data/processed/strava/piloto_api_2026-09-27.json"
    out.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    template = (ROOT / "src/viz/strava_pilot.html").read_text(encoding="utf-8")
    html = template.replace(
        "__PILOT_DATA__", json.dumps(result, ensure_ascii=False).replace("</", "<\\/")
    )
    (ROOT / "output").mkdir(exist_ok=True)
    (ROOT / "output/strava_ssp_piloto.html").write_text(html, encoding="utf-8")
    print(
        json.dumps(
            {
                "selected": [s["id"] for s in selected],
                "scenarios": {
                    k: {x: v for x, v in s.items() if x not in {"image", "nature_memberships"}}
                    for k, s in surfaces["scenarios"].items()
                },
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
