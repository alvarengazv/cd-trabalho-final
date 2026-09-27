"""Coleta local autenticada: CSV -> segmentos e leaderboard, com retomada."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import re
import time
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlparse

from src.ingest.strava import (
    FOOT_TYPES,
    StravaAccessError,
    StravaDataError,
    normalize_segment,
    paginate_leaderboard,
    segment_from_html,
    utc_now,
    validate_municipality,
)

ROOT = Path(__file__).resolve().parents[2]
BASE = "https://www.strava.com"
FETCH_JS = """async ({path, json}) => {
    const r = await fetch(path, {
        credentials: 'same-origin', cache: 'no-store',
        headers: json ? {Accept: 'application/json', 'X-Requested-With': 'XMLHttpRequest'}
                      : {Accept: 'text/html'},
        signal: AbortSignal.timeout(45000)
    });
    return {status: r.status, url: r.url,
            content_type: r.headers.get('content-type'), body: await r.text()};
}"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    """Substituição atômica apenas de índices/derivados, nunca de respostas raw."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def load_csv(path, all_sports=False):
    data = path.read_bytes()
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    if not {"id", "esporte"}.issubset(reader.fieldnames or []):
        raise StravaDataError("CSV precisa das colunas id e esporte")
    unique = {}
    count = 0
    for count, row in enumerate(reader, 1):
        sid = (row.get("id") or "").strip()
        if not re.fullmatch(r"[1-9][0-9]*", sid):
            raise StravaDataError(f"ID inválido na linha {count + 1}")
        row = {**row, "id": sid, "esporte": (row.get("esporte") or "").strip()}
        if sid in unique and unique[sid] != row:
            raise StravaDataError(f"ID {sid} tem linhas conflitantes")
        unique[sid] = row
    selected = [r for r in unique.values() if all_sports or r["esporte"] in FOOT_TYPES]
    if not selected:
        raise StravaDataError("Nenhum ID selecionado pelo filtro de esporte")
    return selected, {
        "path": str(path.resolve()),
        "sha256": digest(data),
        "rows": count,
        "unique_ids": len(unique),
        "selected_ids": len(selected),
        "sports": dict(Counter(r["esporte"] for r in unique.values())),
        "all_sports": all_sports,
        "coverage": "csv_search_results_not_verified_city_census",
    }


@contextmanager
def exclusive_lock(path):
    """Lock liberado pelo sistema também quando o processo termina abruptamente."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as stream:
        stream.seek(0, 2)
        if stream.tell() == 0:
            stream.write(b"0")
            stream.flush()
        stream.seek(0)
        try:
            if __import__("os").name == "nt":
                import msvcrt

                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise StravaDataError("Outra coleta está usando este lote/perfil") from exc
        try:
            yield
        finally:
            stream.seek(0)
            if __import__("os").name == "nt":
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream, fcntl.LOCK_UN)


class BrowserClient:
    """fetch na aba do usuário; não lê/exporta senha, cookies ou tokens."""

    def __init__(self, page, delay=2.0):
        self.page = page
        self.delay = max(2.0, delay)
        self.last_request = 0.0
        self.blocked = False

    def get(self, path, raw_file, expect_json=False):
        if self.blocked:
            raise StravaAccessError("Acesso já interrompido neste lote")
        if not re.fullmatch(
            r"/segments/[1-9][0-9]*|/frontend/segments/[1-9][0-9]*/leaderboard"
            r"\?filter_type=all&gender=overall&page=[1-9][0-9]*",
            path,
        ):
            raise StravaDataError("Endpoint não permitido pelo coletor")
        origin = urlparse(self.page.url)
        if origin.scheme != "https" or origin.netloc != "www.strava.com":
            self.blocked = True
            raise StravaAccessError("Mantenha a aba do coletor no site www.strava.com")
        wait = self.delay - (time.monotonic() - self.last_request)
        if wait > 0:
            time.sleep(wait)
        try:
            response = self.page.evaluate(FETCH_JS, {"path": path, "json": expect_json})
        except Exception as exc:
            self.blocked = True
            raise StravaAccessError("Falha no navegador/rede; execução interrompida") from exc
        finally:
            self.last_request = time.monotonic()
        body = response["body"]
        data = body.encode("utf-8")
        raw_file.parent.mkdir(parents=True, exist_ok=True)
        with raw_file.open("xb") as stream:
            stream.write(data)
        # O hash é do texto UTF-8 salvo pelo fetch, não dos bytes comprimidos na rede.
        provenance = {
            "source_url": BASE + path,
            "accessed_at_utc": utc_now(),
            "status_code": response["status"],
            "sha256": digest(data),
            "bytes": len(data),
            "content_type": response.get("content_type"),
            "representation": "browser_response_text_utf8",
            "license_or_terms": "Strava; redistribution license not verified",
        }
        with raw_file.with_suffix(raw_file.suffix + ".provenance.json").open(
            "x", encoding="utf-8"
        ) as stream:
            json.dump(provenance, stream, ensure_ascii=False, indent=2)
        target = urlparse(response["url"])
        login = re.search(r"/(login|signin|sign_in)(/|$)", target.path, re.I)
        password = re.search(r"<input\b[^>]*type\s*=\s*['\"]?password\b", body, re.I)
        if (
            response["status"] in {401, 403, 429}
            or login
            or password
            or target.netloc != "www.strava.com"
            or target.scheme != "https"
        ):
            self.blocked = True
            raise StravaAccessError(
                f"HTTP {response['status']}: login, restrição ou limite de acesso; coleta parada"
            )
        if response["status"] != 200:
            raise StravaDataError(f"HTTP {response['status']}; resposta raw preservada")
        if expect_json:
            try:
                return json.loads(body)
            except ValueError as exc:
                self.blocked = True
                raise StravaAccessError(
                    "Leaderboard retornou HTML/não JSON; coleta parada"
                ) from exc
        return body


def requested_fields(raw):
    """Valida campos pedidos, mantendo location como veio até confirmar sua ordem."""
    metadata, measurements = raw.get("metadata"), raw.get("measurements")
    if not isinstance(metadata, dict) or not isinstance(measurements, dict):
        raise StravaDataError("Resposta parcial: metadata/measurements ausentes")
    for key in ("name", "displayLocation"):
        if not isinstance(metadata.get(key), str) or not metadata[key].strip():
            raise StravaDataError(f"metadata.{key} ausente")
    for key, value, integer in (
        ("totalAthletes", raw.get("totalAthletes"), True),
        ("totalEfforts", raw.get("totalEfforts"), True),
        ("measurements.distance", measurements.get("distance"), False),
    ):
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value < 0
            or (integer and int(value) != value)
        ):
            raise StravaDataError(f"{key} ausente/inválido; não substituído por zero")
    location = raw.get("location")
    points = location.get("coordinates") if isinstance(location, dict) else location
    if not isinstance(points, list) or len(points) < 2:
        raise StravaDataError("location ausente ou sem uma linha de coordenadas")
    return {
        "location": location,
        "totalAthletes": raw["totalAthletes"],
        "totalEfforts": raw["totalEfforts"],
        "metadata": {k: metadata[k] for k in ("displayLocation", "name")},
        "measurements": {"distance": measurements["distance"]},
    }


def collect_one(
    client,
    row,
    attempt,
    *,
    coordinate_order=None,
    boundary=None,
    entries_key=None,
    max_pages=None,
    all_sports=False,
):
    sid = int(row["id"])
    started = utc_now()
    raw = segment_from_html(client.get(f"/segments/{sid}", attempt / "segment.html"), sid)
    write_json(attempt / "segment_extracted.json", raw)
    fields = requested_fields(raw)
    sport = raw.get("metadata", {}).get("activityType", raw.get("activityType"))
    if not all_sports and sport not in FOOT_TYPES:
        raise StravaDataError("Esporte a pé não confirmado na resposta do segmento")
    normalized = None
    geometry_status = "pending"
    geometry_error = None
    try:
        normalized = normalize_segment(raw, sid, coordinate_order)
        if boundary is not None:
            normalized = validate_municipality(normalized, boundary)
        geometry_status = normalized["municipality_validation"]
    except StravaDataError as exc:
        geometry_error = str(exc)

    def fetch_page(page):
        print(f"  segmento {sid}: leaderboard página {page}", flush=True)
        path = f"/frontend/segments/{sid}/leaderboard?filter_type=all&gender=overall&page={page}"
        return client.get(path, attempt / f"leaderboard_{page:06}.json", expect_json=True)

    ranking = paginate_leaderboard(fetch_page, entries_key, max_pages)
    return {
        "segment_id": sid,
        "collection_status": "complete_visible_pagination",
        "started_at_utc": started,
        "finished_at_utc": utc_now(),
        "source_url": f"{BASE}/segments/{sid}",
        "csv_row": row,
        "requested_fields": fields,
        "segment_raw": raw,
        "normalized_segment": normalized,
        "geometry_status": geometry_status,
        "geometry_error": geometry_error,
        "leaderboard": ranking,
        "counts_scope": "all_time_at_collection_not_historical_exposure",
        "raw_attempt": str(attempt.resolve()),
    }


def prepare_run(args):
    rows, csv_info = load_csv(args.csv, args.all_sports)
    boundary_data = args.municipality_geojson.read_bytes() if args.municipality_geojson else None
    config = {
        "schema_version": 1,
        "csv_sha256": csv_info["sha256"],
        "all_sports": args.all_sports,
        "coordinate_order": args.coordinate_order,
        "entries_key": args.leaderboard_entries_key,
        "boundary_sha256": digest(boundary_data) if boundary_data else None,
    }
    state_path = ROOT / "data/interim/strava_authenticated" / args.run / "progress.json"
    output = ROOT / "data/processed/strava_authenticated" / args.run
    if state_path.exists():
        state = json.loads(state_path.read_text(encoding="utf-8"))
        if state["config"] != config:
            raise StravaDataError("CSV/configuração mudou: escolha outro --run para novo snapshot")
        for sid, info in state["completed"].items():
            path = output / f"segment_{sid}.json"
            if not path.exists() or digest(path.read_bytes()) != info["sha256"]:
                raise StravaDataError(
                    f"Saída concluída {sid} ausente/alterada; restaure ou use novo lote"
                )
    else:
        state = {
            "config": config,
            "csv": csv_info,
            "started_at_utc": utc_now(),
            "completed": {},
            "errors": {},
        }
        raw_dir = ROOT / "data/raw/strava_authenticated" / args.run
        raw_dir.mkdir(parents=True, exist_ok=True)
        source = raw_dir / "input.csv"
        if source.exists() and digest(source.read_bytes()) != csv_info["sha256"]:
            raise StravaDataError("CSV raw existente diverge; escolha novo --run")
        if not source.exists():
            with source.open("xb") as stream:
                stream.write(args.csv.read_bytes())
        write_json(state_path, state)
    return rows, state, state_path, output, json.loads(boundary_data) if boundary_data else None


def run_batch(args, client, prepared):
    rows, state, state_path, output, boundary = prepared
    pending = [r for r in rows if r["id"] not in state["completed"]]
    attempted = 0
    state["stop_reason"] = None
    try:
        for row in pending:
            if args.limit is not None and attempted >= args.limit:
                break
            attempted += 1
            sid = row["id"]
            stamp = utc_now().replace(":", "").replace("+", "_")
            attempt = ROOT / "data/raw/strava_authenticated" / args.run / sid / stamp
            attempt.mkdir(parents=True, exist_ok=False)
            print(f"[{len(state['completed']) + 1}/{len(rows)}] segmento {sid}", flush=True)
            try:
                result = collect_one(
                    client,
                    row,
                    attempt,
                    coordinate_order=args.coordinate_order,
                    boundary=boundary,
                    entries_key=args.leaderboard_entries_key,
                    max_pages=args.max_pages,
                    all_sports=args.all_sports,
                )
                destination = output / f"segment_{sid}.json"
                write_json(destination, result)
                state["completed"][sid] = {
                    "sha256": digest(destination.read_bytes()),
                    "rows": result["leaderboard"]["rows_obtained"],
                    "finished_at_utc": result["finished_at_utc"],
                    "geometry_status": result["geometry_status"],
                }
                state["errors"].pop(sid, None)
            except StravaDataError as exc:
                state["errors"][sid] = {
                    "message": str(exc),
                    "at_utc": utc_now(),
                    "attempt": str(attempt),
                }
                # Primeiro erro é suficiente para inspecionar o schema/acesso sem repetir o lote.
                state["stop_reason"] = str(exc)
                print(f"Interrompido: {exc}", flush=True)
                break
            finally:
                write_json(state_path, state)
    except KeyboardInterrupt:
        state["stop_reason"] = "Interrompido pelo usuário; segmento parcial será reiniciado"
    finally:
        complete = len(state["completed"]) == len(rows)
        state["status"] = "complete_for_selected_ids" if complete else "partial"
        state["remaining"] = len(rows) - len(state["completed"])
        state["updated_at_utc"] = utc_now()
        write_json(state_path, state)
        write_json(output / "collection_report.json", state)
        print(
            json.dumps(
                {
                    "status": state["status"],
                    "completed": len(state["completed"]),
                    "remaining": state["remaining"],
                    "report": str(output / "collection_report.json"),
                },
                ensure_ascii=False,
            )
        )
    return 0 if complete or (args.limit and not state["stop_reason"]) else 2


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv", type=Path, default=ROOT / "data/scraped/segmentos_sao_paulo.csv")
    p.add_argument("--run", default="coleta_sp", help="Nome do lote; repetir retoma o mesmo lote")
    p.add_argument("--all-sports", action="store_true", help="Inclui também ciclismo do CSV")
    p.add_argument("--channel", choices=("msedge", "chrome", "chromium"), default="chrome")
    p.add_argument("--limit", type=int, help="Máximo de segmentos pendentes nesta execução")
    p.add_argument("--max-pages", type=int, help="Se exceder, guarda parcial e interrompe")
    p.add_argument("--delay", type=float, default=2.0, help="Intervalo mínimo em segundos, >=2")
    p.add_argument("--coordinate-order", choices=("latlon", "lonlat"))
    p.add_argument("--municipality-geojson", type=Path)
    p.add_argument("--leaderboard-entries-key")
    p.add_argument("--dry-run", action="store_true", help="Audita CSV sem abrir navegador")
    return p


def main(argv=None):
    p = parser()
    args = p.parse_args(argv)
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", args.run):
        p.error("--run: use letras, números, _ ou - (até 64 caracteres)")
    if any(v is not None and v < 1 for v in (args.limit, args.max_pages)):
        p.error("--limit e --max-pages precisam ser positivos")
    if not math.isfinite(args.delay) or args.delay < 2:
        p.error("--delay deve ser finito e >= 2 segundos")
    try:
        _, info = load_csv(args.csv, args.all_sports)
        print(json.dumps(info, ensure_ascii=False, indent=2))
        if args.dry_run:
            return 0
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            p.error('Instale: .venv/Scripts/python.exe -m pip install "playwright>=1.50,<2"')
        profile = ROOT / "data/local/strava-browser" / args.channel
        lock = ROOT / "data/local/strava-browser" / f"{args.channel}.lock"
        batch_lock = ROOT / "data/interim/strava_authenticated" / args.run / "batch.lock"
        with exclusive_lock(lock), exclusive_lock(batch_lock):
            prepared = prepare_run(args)
            if len(prepared[1]["completed"]) == len(prepared[0]):
                print("Todos os IDs selecionados deste lote já foram coletados.")
                return 0
            with sync_playwright() as playwright:
                kwargs = {} if args.channel == "chromium" else {"channel": args.channel}
                context = playwright.chromium.launch_persistent_context(
                    str(profile), headless=False, **kwargs
                )
                try:
                    page = context.pages[0] if context.pages else context.new_page()
                    page.goto(BASE + "/login", wait_until="domcontentloaded", timeout=60000)
                    print("Entre na SUA conta na janela aberta. Senha e 2FA são digitados no site.")
                    input("Após entrar, mantenha a aba no Strava e pressione Enter aqui: ")
                    return run_batch(args, BrowserClient(page, args.delay), prepared)
                finally:
                    context.close()
    except (StravaDataError, OSError, ValueError) as exc:
        print(f"Não foi possível continuar: {exc}")
        return 2
    except (KeyboardInterrupt, EOFError):
        print("Execução interrompida. Repita o comando para retomar.")
        return 130
    except Exception as exc:
        # Evita imprimir dumps de automação que possam conter detalhes de sessão.
        print(f"Falha {type(exc).__name__} ao usar o navegador. Consulte o guia de coleta local.")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
