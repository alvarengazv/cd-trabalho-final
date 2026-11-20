"""Coleta retomável de detalhes públicos de segmentos; checkpoint SQLite local."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import signal
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

from src.ingest.strava_api import RATE_HEADERS


def utcnow():
    return datetime.now(timezone.utc)


def read_ids(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if "id" not in (reader.fieldnames or []):
            raise ValueError("CSV precisa da coluna id")
        ids = []
        for line, row in enumerate(reader, 2):
            value = (row.get("id") or "").strip()
            if not value.isascii() or not value.isdigit() or int(value) <= 0:
                raise ValueError(f"ID inválido na linha {line}")
            ids.append(int(value))
    return list(dict.fromkeys(ids))


def cooldown(headers, status, now=None):
    """Usa ambas as cotas; UTC e margem de cinco segundos na renovação."""
    now = now or utcnow()
    deadlines = []
    for limit, usage in ((RATE_HEADERS[0], RATE_HEADERS[1]),
                         (RATE_HEADERS[2], RATE_HEADERS[3])):
        try:
            limits = [int(x) for x in headers[limit].split(",")]
            used = [int(x) for x in headers[usage].split(",")]
            if used[0] >= limits[0]:
                deadlines.append(now.replace(second=0, microsecond=0)
                                 + timedelta(minutes=15 - now.minute % 15, seconds=5))
            if used[1] >= limits[1]:
                deadlines.append(now.replace(hour=0, minute=0, second=0, microsecond=0)
                                 + timedelta(days=1, seconds=5))
        except (KeyError, ValueError, IndexError, AttributeError):
            pass
    if status == 429:
        # Sem cabeçalhos suficientes, pausa conservadora até o próximo dia UTC.
        if not deadlines:
            deadlines.append(now.replace(hour=0, minute=0, second=0, microsecond=0)
                             + timedelta(days=1, seconds=5))
        try:
            deadlines.append(now + timedelta(seconds=float(headers["Retry-After"])))
        except (KeyError, ValueError):
            pass
    return max(deadlines).isoformat() if deadlines else None


def flatten(body, prefix=""):
    result = {}
    for key, value in body.items():
        key = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            result.update(flatten(value, key))
        elif isinstance(value, list):
            result[key] = json.dumps(value, ensure_ascii=False)
        else:
            result[key] = value
    return result


def export_csv(db, output):
    rows = []
    for sid, status, at, body in db.execute(
        "SELECT id, status, collected_at, body FROM responses "
        "WHERE status IN (200,404) ORDER BY id"
    ):
        row = {"segment_id": sid, "http_status": status, "collected_at_utc": at}
        if status == 200:
            row.update({f"api.{k}": v for k, v in flatten(json.loads(body)).items()})
        rows.append(row)
    fields = ["segment_id", "http_status", "collected_at_utc"]
    fields += sorted({key for row in rows for key in row} - set(fields))
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(output)


def run(source, checkpoint, output, max_requests=None, export_only=False):
    ids = read_ids(source)
    digest = hashlib.sha256(Path(source).read_bytes()).hexdigest()
    checkpoint = Path(checkpoint)
    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    # Lock do SO: liberado inclusive se o processo for encerrado abruptamente.
    with checkpoint.with_suffix(".lock").open("a+b") as lock:
        lock.seek(0)
        lock.write(b"0")
        lock.flush()
        lock.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise RuntimeError("Já existe coleta/exportação usando este checkpoint") from None
        with sqlite3.connect(checkpoint) as db:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT)")
            db.execute("CREATE TABLE IF NOT EXISTS responses "
                       "(seq INTEGER PRIMARY KEY, id INTEGER, status INTEGER, collected_at TEXT, "
                       "body TEXT, sha256 TEXT, headers TEXT, resume_after TEXT)")
            stored = db.execute("SELECT value FROM meta WHERE key='source_sha256'").fetchone()
            if stored and stored[0] != digest:
                raise ValueError("Entrada mudou: use outro checkpoint e outra saída")
            metadata = {
                "source_sha256": digest, "source_path": str(Path(source).resolve()),
                "coverage": f"{len(ids)} IDs únicos da busca observada; não censo municipal",
                "endpoint": "https://www.strava.com/api/v3/segments/{id}",
                "terms": "https://www.strava.com/legal/api; redistribuição não verificada",
            }
            db.executemany("INSERT OR IGNORE INTO meta VALUES (?,?)", metadata.items())
            db.commit()
            export_csv(db, output)
            if export_only:
                return
            last = db.execute("SELECT resume_after FROM responses ORDER BY seq DESC LIMIT 1").fetchone()
            if last and last[0] and utcnow() < datetime.fromisoformat(last[0]):
                print(f"Cota: retome depois de {last[0]} (UTC).")
                return
            completed = {r[0] for r in db.execute(
                "SELECT DISTINCT id FROM responses WHERE status IN (200,404)"
            )}
            pending = [sid for sid in ids if sid not in completed]
            print(f"IDs: {len(ids)}; concluídos: {len(completed)}; pendentes: {len(pending)}")
            if not pending:
                return
            token = os.environ.get("STRAVA_ACCESS_TOKEN")
            if not token:
                raise ValueError("Defina STRAVA_ACCESS_TOKEN no ambiente do processo")
            stopped = False

            def stop(signum, frame):
                nonlocal stopped
                stopped = True
                print("Pausa solicitada; aguardando salvar a requisição em andamento.")

            previous = signal.signal(signal.SIGINT, stop)
            try:
                with requests.Session() as session:
                    session.headers["Authorization"] = f"Bearer {token}"
                    for count, sid in enumerate(pending):
                        if stopped or (max_requests is not None and count >= max_requests):
                            break
                        url = f"https://www.strava.com/api/v3/segments/{sid}"
                        try:
                            response = session.get(url, timeout=(10, 35), allow_redirects=False)
                        except requests.RequestException:
                            print("Falha de rede; retome com o mesmo comando.")
                            break
                        at = utcnow().isoformat()
                        if response.status_code == 200:
                            try:
                                body = response.json()
                                if not isinstance(body, dict) or body.get("id") != sid:
                                    raise ValueError("ID da resposta não corresponde ao pedido")
                            except ValueError:
                                print("HTTP 200 com conteúdo inválido; ID permanece pendente.")
                                break
                        headers = {k: response.headers[k] for k in RATE_HEADERS if k in response.headers}
                        resume = cooldown(headers, response.status_code)
                        # SQLite é o registro primário; CSV pode ser reconstruído sem API.
                        db.execute("INSERT INTO responses "
                                   "(id,status,collected_at,body,sha256,headers,resume_after) "
                                   "VALUES (?,?,?,?,?,?,?)", (
                                       sid, response.status_code, at, response.text,
                                       hashlib.sha256(response.content).hexdigest(),
                                       json.dumps(headers), resume))
                        db.commit()
                        print(f"ID {sid}: HTTP {response.status_code}", flush=True)
                        if response.status_code not in (200, 404) or resume:
                            print(f"Coleta interrompida; progresso salvo. Retomada: {resume or 'após corrigir erro/token'}")
                            break
            finally:
                signal.signal(signal.SIGINT, previous)
                export_csv(db, output)
                print(f"CSV atualizado: {output}")
