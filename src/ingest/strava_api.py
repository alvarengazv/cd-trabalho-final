"""Cliente da API oficial: token apenas em memória e snapshot local retomável."""

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import requests

TEST_IDS = list(
    dict.fromkeys(
        [
            17785829,
            8409917,
            22435402,
            21314036,
            38035993,
            37939346,
            3718680,
            22533694,
            22754983,
            23337300,
            3718680,
            2261025,
            38312540,
            16735547,
            10183924,
            15900933,
            15582134,
            3971043,
            8409917,
            38325576,
            23376074,
            10183924,
            18375572,
            40187774,
        ]
    )
)
RATE_HEADERS = (
    "X-RateLimit-Limit",
    "X-RateLimit-Usage",
    "X-ReadRateLimit-Limit",
    "X-ReadRateLimit-Usage",
    "Retry-After",
)


def decode_polyline(encoded: str) -> list[list[float]]:
    """Google encoded polyline (precisão 1e-5), saída GeoJSON lon/lat."""
    if not isinstance(encoded, str) or not encoded:
        raise ValueError("Polilinha ausente")
    coords, cursor, lat, lon = [], 0, 0, 0
    while cursor < len(encoded):
        pair = []
        for _ in range(2):
            value, shift = 0, 0
            while True:
                if cursor >= len(encoded) or shift > 30:
                    raise ValueError("Polilinha truncada ou inválida")
                byte = ord(encoded[cursor]) - 63
                cursor += 1
                if not 0 <= byte <= 63:
                    raise ValueError("Caractere inválido na polilinha")
                value |= (byte & 31) << shift
                shift += 5
                if byte < 32:
                    break
            pair.append(~(value >> 1) if value & 1 else value >> 1)
        lat += pair[0]
        lon += pair[1]
        if not (-90e5 <= lat <= 90e5 and -180e5 <= lon <= 180e5):
            raise ValueError("Coordenadas fora de WGS84")
        coords.append([lon / 1e5, lat / 1e5])
    if len(set(map(tuple, coords))) < 2:
        raise ValueError("Linha degenerada")
    return coords


def collect(path: Path, ids=TEST_IDS) -> dict:
    """Reutiliza HTTP 200; interrompe 401/403/429; nunca imprime credenciais."""
    token = os.environ.get("STRAVA_ACCESS_TOKEN")
    if not token:
        raise ValueError("Defina STRAVA_ACCESS_TOKEN somente no ambiente do processo")
    state = (
        json.loads(path.read_text(encoding="utf-8"))
        if path.exists()
        else {
            "schema": "strava_official_api_pilot_v1",
            "requested_ids": list(dict.fromkeys(ids)),
            "terms": "https://www.strava.com/legal/api; redistribuição não verificada",
            "responses": [],
        }
    )
    completed = {r["id"] for r in state["responses"] if r["status"] == 200}
    with requests.Session() as session:
        session.headers["Authorization"] = "Bearer " + token
        for segment_id in ids:
            if segment_id in completed:
                continue
            url = f"https://www.strava.com/api/v3/segments/{segment_id}"
            try:
                response = session.get(url, timeout=35, allow_redirects=False)
            except requests.RequestException as exc:
                raise RuntimeError("Falha de rede; coleta interrompida") from exc
            try:
                body = response.json()
            except ValueError:
                body = {"non_json_response": True}
            record = {
                "id": segment_id,
                "url": url,
                "status": response.status_code,
                "collected_at_utc": datetime.now(timezone.utc).isoformat(),
                "headers": {k: response.headers.get(k) for k in RATE_HEADERS},
                "response_sha256": hashlib.sha256(response.content).hexdigest(),
                "response_text": response.text,
                "body": body,
            }
            state["responses"].append(record)
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary = path.with_suffix(".tmp")
            temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
            temporary.replace(path)
            print(
                json.dumps(
                    {
                        "id": segment_id,
                        "status": response.status_code,
                        "name": body.get("name"),
                        "activity": body.get("activity_type"),
                        "efforts": body.get("effort_count"),
                        "athletes": body.get("athlete_count"),
                    },
                    ensure_ascii=False,
                ),
                flush=True,
            )
            if response.status_code in (401, 403, 429):
                raise RuntimeError(f"HTTP {response.status_code}; coleta interrompida")
            if response.status_code not in (200, 404):
                raise RuntimeError(f"HTTP {response.status_code}; resposta inesperada")
            for limit_key, usage_key in [
                (RATE_HEADERS[0], RATE_HEADERS[1]),
                (RATE_HEADERS[2], RATE_HEADERS[3]),
            ]:
                if response.headers.get(limit_key) and response.headers.get(usage_key):
                    limits = list(map(int, response.headers[limit_key].split(",")))
                    usage = list(map(int, response.headers[usage_key].split(",")))
                    if any(u >= lim for u, lim in zip(usage, limits)):
                        print("Cota atingida; snapshot salvo. Retome após a renovação.", flush=True)
                        return state
    return state
