"""Extração verificável de respostas Strava, sem presumir acesso ou cobertura."""

from __future__ import annotations

import hashlib
import json
import math
import re
import unicodedata
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

MAP_URL = "https://www.strava.com/maps/global-heatmap/segments/night-heatmap?sport=RunLike"
FOOT_TYPES = {"Run", "TrailRun", "Walk", "Hike"}


class StravaDataError(ValueError):
    """Resposta ausente, restrita ou incompatível com o contrato observado."""


class StravaAccessError(StravaDataError):
    """Acesso interrompido; não tentar outros endpoints no mesmo lote."""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ScriptParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.current = []

    def handle_data(self, data):
        if self.current is not None:
            self.current.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self.current is not None:
            self.scripts.append("".join(self.current))
            self.current = None


def objects(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from objects(child)
    elif isinstance(value, list):
        for child in value:
            yield from objects(child)


def discover_segment_ids(html: str) -> list[int]:
    """IDs observados em links HTML/DOM; não infere IDs nem garante censo."""
    return sorted({int(x) for x in re.findall(r"/segments/(\d+)(?=[/?#\s\"'<]|$)", html)})


def segment_from_html(html: str, segment_id: int) -> dict:
    parser = ScriptParser()
    parser.feed(html)
    matches = []
    for script in parser.scripts:
        try:
            document = json.loads(script)
        except (ValueError, TypeError):
            continue  # Não executa JavaScript arbitrário do site.
        for obj in objects(document):
            metadata = obj.get("metadata")
            if isinstance(metadata, dict) and "name" in metadata:
                obj_id = obj.get("id", obj.get("_id", obj.get("segmentId")))
                if str(obj_id) == str(segment_id):
                    if obj.get("segmentId") is not None and isinstance(obj.get("streams"), dict):
                        matches.append(
                            {
                                "id": obj["segmentId"],
                                "metadata": metadata,
                                "measurements": obj.get("measurements"),
                                "location": obj["streams"].get("location"),
                                "totalAthletes": obj.get("totalAthletes"),
                                "totalEfforts": obj.get("totalEfforts"),
                                "source_shape": "next_page_props",
                            }
                        )
                    else:
                        matches.append(obj)
    unique = {json.dumps(x, sort_keys=True): x for x in matches}
    if len(unique) != 1:
        raise StravaDataError(
            f"Esperado um objeto segment para ID {segment_id}; encontrados {len(unique)}"
        )
    return next(iter(unique.values()))


def _number(value, field, integer=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise StravaDataError(f"{field}: número ausente ou inválido")
    if not math.isfinite(value) or value < 0 or (integer and int(value) != value):
        raise StravaDataError(f"{field}: número fora do domínio")
    return int(value) if integer else float(value)


def normalize_geometry(location, coordinate_order=None):
    """GeoJSON sempre lon/lat; pares sem rótulo exigem ordem explícita."""
    if isinstance(location, dict) and location.get("type") == "LineString":
        location = location.get("coordinates")
        coordinate_order = "lonlat"
    if not isinstance(location, list) or len(location) < 2:
        raise StravaDataError("location: linha com pelo menos dois pontos exigida")
    coordinates = []
    for point in location:
        if isinstance(point, dict):
            lat = point.get("lat", point.get("latitude"))
            lon = point.get("lng", point.get("lon", point.get("longitude")))
        elif isinstance(point, (list, tuple)) and len(point) == 2:
            if coordinate_order not in {"latlon", "lonlat"}:
                raise StravaDataError("Confirme --coordinate-order para pares de location")
            lat, lon = point if coordinate_order == "latlon" else reversed(point)
        else:
            raise StravaDataError("location: formato de ponto desconhecido")
        if any(isinstance(x, bool) or not isinstance(x, (int, float)) for x in (lat, lon)):
            raise StravaDataError("location: coordenadas não numéricas")
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise StravaDataError("location: coordenadas fora de WGS84")
        coordinates.append([lon, lat])
    if len({tuple(p) for p in coordinates}) < 2:
        raise StravaDataError("location: linha degenerada")
    return {"type": "LineString", "coordinates": coordinates}


def normalize_segment(raw: dict, segment_id: int, coordinate_order=None) -> dict:
    if not isinstance(raw, dict):
        raise StravaDataError("Resposta do segmento ausente ou incompatível")
    metadata = raw.get("metadata", {})
    if not isinstance(metadata, dict):
        raise StravaDataError("metadata deve ser objeto JSON")
    if str(raw.get("id", raw.get("_id"))) != str(segment_id):
        raise StravaDataError("ID da resposta diverge do ID solicitado")
    missing = [
        key
        for key in ("location", "totalAthletes", "totalEfforts", "measurements")
        if key not in raw
    ]
    if missing:
        raise StravaDataError("Resposta parcial; faltam " + ", ".join(missing))
    geometry = normalize_geometry(raw["location"], coordinate_order)
    measurements = raw["measurements"]
    if not isinstance(measurements, dict):
        raise StravaDataError("measurements deve ser objeto JSON")
    start = raw.get("startLocation")
    city = metadata.get(
        "displayLocation", start.get("displayLocation") if isinstance(start, dict) else None
    )
    if city is not None and not isinstance(city, str):
        raise StravaDataError("displayLocation deve ser texto")
    activity = metadata.get("activityType", raw.get("activityType"))
    if activity is not None and not isinstance(activity, str):
        raise StravaDataError("activityType deve ser texto")
    name = metadata.get("name")
    if not isinstance(name, str) or not name.strip():
        raise StravaDataError("metadata.name ausente")
    city_key = (
        unicodedata.normalize("NFKD", city or "").encode("ascii", "ignore").decode().casefold()
    )
    return {
        "segment_id": segment_id,
        "name": name,
        "display_location": city,
        "activity_type": activity,
        "foot_sport_verified": activity in FOOT_TYPES,
        "city_label_matches_sao_paulo": city_key.strip() == "sao paulo",
        "municipality_validation": "pending_official_boundary",
        "distance_m": _number(measurements.get("distance"), "measurements.distance"),
        "total_athletes_all_time": _number(raw["totalAthletes"], "totalAthletes", True),
        "total_efforts_all_time": _number(raw["totalEfforts"], "totalEfforts", True),
        "geometry": geometry,
        "source_coordinate_order": "lonlat"
        if isinstance(raw["location"], dict)
        else coordinate_order or "labelled_coordinates",
    }


def validate_municipality(segment: dict, boundary: dict) -> dict:
    """Valida toda a linha: nada de selecionar município apenas pelo ponto inicial."""
    from shapely.geometry import shape
    from shapely.ops import unary_union

    if not isinstance(boundary, dict):
        raise StravaDataError("Limite municipal deve ser objeto GeoJSON")
    if boundary.get("crs") is not None:
        crs = boundary["crs"]
        declared = str(crs.get("properties", {}).get("name", "")) if isinstance(crs, dict) else ""
        if declared not in {
            "EPSG:4326",
            "urn:ogc:def:crs:OGC:1.3:CRS84",
            "urn:ogc:def:crs:EPSG::4326",
        }:
            raise StravaDataError("Limite municipal deve estar em WGS84 / EPSG:4326")
    try:
        if boundary.get("type") == "FeatureCollection":
            polygon = unary_union([shape(f["geometry"]) for f in boundary["features"]])
        elif boundary.get("type") == "Feature":
            polygon = shape(boundary["geometry"])
        else:
            polygon = shape(boundary)
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise StravaDataError("Limite municipal GeoJSON incompatível") from exc
    if (
        polygon.geom_type not in {"Polygon", "MultiPolygon"}
        or polygon.is_empty
        or not polygon.is_valid
    ):
        raise StravaDataError("Limite municipal deve ser polígono válido WGS84")
    west, south, east, north = polygon.bounds
    if not (-180 <= west <= east <= 180 and -90 <= south <= north <= 90):
        raise StravaDataError("Coordenadas do limite municipal fora de WGS84")
    line = shape(segment["geometry"])
    state = (
        "inside"
        if polygon.covers(line)
        else "crosses_boundary"
        if polygon.intersects(line)
        else "outside"
    )
    return {**segment, "municipality_validation": state}


def leaderboard_page(payload: dict, entries_key=None) -> tuple[int, list]:
    if not isinstance(payload, dict):
        raise StravaDataError("Leaderboard deve ser objeto JSON")
    total = _number(payload.get("totalCount"), "totalCount", True)
    if entries_key:
        entries = payload.get(entries_key)
    else:
        keys = [
            k
            for k in ("leaderboard", "entries", "results", "efforts", "data", "topResults")
            if isinstance(payload.get(k), list)
        ]
        if len(keys) != 1:
            raise StravaDataError(
                "Informe --leaderboard-entries-key; array de pessoas não identificado"
            )
        entries = payload[keys[0]]
    if not isinstance(entries, list) or not all(isinstance(x, dict) for x in entries):
        raise StravaDataError("Array do leaderboard incompatível")
    return total, entries


def paginate_leaderboard(fetch_page, entries_key=None, max_pages=None) -> dict:
    """Todas as páginas declaradas; interrompe truncamento, repetição ou mudança."""
    if max_pages is not None and (
        isinstance(max_pages, bool) or not isinstance(max_pages, int) or max_pages < 1
    ):
        raise StravaDataError("max_pages deve ser inteiro positivo")
    first = fetch_page(1)
    total, first_entries = leaderboard_page(first, entries_key)
    pages = max(1, math.ceil(total / 25))
    if max_pages is not None and pages > max_pages:
        raise StravaDataError(f"{pages} páginas exigidas excedem limite configurado {max_pages}")
    entries = []
    page_hashes = set()
    for page in range(1, pages + 1):
        payload = first if page == 1 else fetch_page(page)
        observed_total, batch = (
            (total, first_entries) if page == 1 else leaderboard_page(payload, entries_key)
        )
        if observed_total != total:
            raise StravaDataError("totalCount mudou durante paginação; snapshot inconsistente")
        expected = min(25, max(0, total - (page - 1) * 25))
        if len(batch) != expected:
            raise StravaDataError(f"Página {page}: esperados {expected}, recebidos {len(batch)}")
        fingerprint = json.dumps(batch, sort_keys=True)
        if fingerprint in page_hashes and batch:
            raise StravaDataError("Página repetida; paginação possivelmente ignorada pelo servidor")
        page_hashes.add(fingerprint)
        entries.extend(batch)
    identities = []
    for row in entries:
        athlete = row.get("athlete") or {}
        identities.append(
            row.get(
                "athleteId",
                row.get("athlete_id", athlete.get("id") if isinstance(athlete, dict) else None),
            )
        )
    known = [str(x) for x in identities if x is not None]
    if len(set(known)) != len(known):
        raise StravaDataError(
            "Atletas repetidos entre páginas; ranking pode ter mudado durante coleta"
        )
    return {
        "total_count_declared": total,
        "pages_expected": pages,
        "pages_obtained": pages,
        "rows_obtained": len(entries),
        "pagination_complete": True,
        "athlete_identity_verified": len(known) == len(entries),
        "population": "visible_leaderboard_entries_not_all_efforts_or_all_pedestrians",
        "entries": entries,
    }


class PublicClient:
    """HTTP público. Login/403/429 interrompem, sem buscar credenciais do navegador."""

    def __init__(self, raw_dir: Path, delay_seconds=1.0):
        import requests

        self.session = requests.Session()
        self.raw_dir = raw_dir
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.delay_seconds = max(1.0, delay_seconds)
        self.last_request = 0.0
        self.blocked_reason = None

    def get(self, url: str, filename: str, expect_json=False):
        import time

        import requests

        if self.blocked_reason:
            raise StravaAccessError(self.blocked_reason)
        if urlparse(url).hostname != "www.strava.com":
            raise StravaDataError("Cliente restrito ao host www.strava.com")
        wait = self.delay_seconds - (time.monotonic() - self.last_request)
        if wait > 0:
            time.sleep(wait)
        path = self.raw_dir / filename
        try:
            response = self.session.get(url, timeout=40)
        except requests.RequestException as exc:
            self.blocked_reason = f"Falha de rede ({type(exc).__name__}); coleta interrompida"
            provenance = {
                "source_url": url,
                "accessed_at_utc": utc_now(),
                "request_error": type(exc).__name__,
                "response_received": False,
            }
            with path.with_suffix(path.suffix + ".provenance.json").open(
                "x", encoding="utf-8"
            ) as stream:
                json.dump(provenance, stream, ensure_ascii=False, indent=2)
            raise StravaAccessError(self.blocked_reason) from exc
        finally:
            self.last_request = time.monotonic()
        with path.open("xb") as stream:
            stream.write(response.content)
        provenance = {
            "source_url": url,
            "final_url": response.url,
            "accessed_at_utc": utc_now(),
            "status_code": response.status_code,
            "content_type": response.headers.get("Content-Type"),
            "sha256": hashlib.sha256(response.content).hexdigest(),
            "bytes": len(response.content),
            "license_or_terms": "Strava; redistribution license not verified",
        }
        with path.with_suffix(path.suffix + ".provenance.json").open(
            "x", encoding="utf-8"
        ) as stream:
            json.dump(provenance, stream, ensure_ascii=False, indent=2)
        if response.status_code in {401, 403, 429}:
            self.blocked_reason = f"HTTP {response.status_code}; coleta interrompida"
            raise StravaAccessError(self.blocked_reason)
        if response.status_code != 200:
            raise StravaDataError(f"HTTP {response.status_code}; coleta interrompida")
        if urlparse(response.url).hostname != "www.strava.com":
            self.blocked_reason = "Redirecionamento para outro host; coleta interrompida"
            raise StravaAccessError(self.blocked_reason)
        login_path = re.search(
            r"/(?:login|signin|sign_in)(?:/|$)", urlparse(response.url).path, re.I
        )
        password_form = re.search(
            r"<form\b[^>]*>[\s\S]*?<input\b[^>]*\btype\s*=\s*['\"]?password\b", response.text, re.I
        )
        if login_path or password_form:
            self.blocked_reason = "Autenticação exigida: resposta contém página de login"
            raise StravaAccessError(self.blocked_reason)
        if expect_json:
            try:
                return response.json()
            except ValueError as exc:
                raise StravaDataError("Endpoint retornou HTML em vez de JSON") from exc
        return response.text
