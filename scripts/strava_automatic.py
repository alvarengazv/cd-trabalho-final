"""Lote automático com OAuth e credenciais locais protegidas por Windows DPAPI."""

import ctypes
import json
import os
import sqlite3
import subprocess
import sys
import getpass
from ctypes import wintypes
from pathlib import Path

import requests

from src.ingest.strava_batch import read_ids, run, utcnow

VAULT = Path("data/local/strava_credentials.dpapi")
CHECKPOINT = Path("data/raw/strava/busca_ampliada.sqlite3")
SOURCE = Path("data/scraped/segmentos_sao_paulo_busca_ampliada.csv")
OUTPUT = Path("data/processed/strava/segmentos_busca_ampliada_api.csv")


class Blob(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("data", ctypes.POINTER(ctypes.c_ubyte))]


def crypt(data, decrypt=False):
    buffer = ctypes.create_string_buffer(data)
    source = Blob(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_ubyte)))
    result = Blob()
    library = ctypes.WinDLL("crypt32", use_last_error=True)
    function = library.CryptUnprotectData if decrypt else library.CryptProtectData
    function.argtypes = [ctypes.POINTER(Blob), ctypes.c_void_p, ctypes.c_void_p,
                         ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD,
                         ctypes.POINTER(Blob)]
    function.restype = wintypes.BOOL
    if not function(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(result)):
        raise RuntimeError("Falha no armazenamento DPAPI do usuário Windows")
    try:
        return ctypes.string_at(result.data, result.size)
    finally:
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.LocalFree.argtypes = [ctypes.c_void_p]
        kernel.LocalFree(ctypes.cast(result.data, ctypes.c_void_p))


def save(credentials):
    if os.name != "nt":
        subprocess.run(["pass", "insert", "-m", "-f", "strava/oauth"],
                       input=json.dumps(credentials), text=True, check=True,
                       stdout=subprocess.DEVNULL)
        return
    VAULT.parent.mkdir(parents=True, exist_ok=True)
    temporary = VAULT.with_suffix(".tmp")
    temporary.write_bytes(crypt(json.dumps(credentials).encode()))
    temporary.replace(VAULT)


def main():
    # Um lote pode abrir/fechar o checkpoint; lock externo cobre também OAuth.
    VAULT.parent.mkdir(parents=True, exist_ok=True)
    with VAULT.with_suffix(".lock").open("a+b") as lock:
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
            print("Outro lote automático em andamento.")
            return
        reset_vault = os.environ.get("STRAVA_RESET_VAULT") == "1"
        if os.name != "nt":
            if "--setup" in sys.argv:
                credentials = {key: getpass.getpass(f"{label}: ").strip() for key, label in (
                    ("client_id", "Client ID"), ("client_secret", "Client secret"),
                    ("access_token", "Access token"), ("refresh_token", "Refresh token"))}
                if not all(credentials.values()):
                    raise ValueError("Todos os campos são obrigatórios")
                save(credentials)
                print("Credenciais salvas no pass. Execute novamente sem --setup para coletar.")
                return
            credentials = json.loads(subprocess.run(["pass", "show", "strava/oauth"],
                                     capture_output=True, text=True, check=True).stdout)
        else:
            credentials = json.loads(crypt(VAULT.read_bytes(), True)) if VAULT.exists() and not reset_vault else {
            "client_id": os.environ["STRAVA_CLIENT_ID"],
            "client_secret": os.environ["STRAVA_CLIENT_SECRET"],
            "access_token": os.environ["STRAVA_ACCESS_TOKEN"],
            "refresh_token": os.environ["STRAVA_REFRESH_TOKEN"],
        }
        if os.name == "nt":
            save(credentials)
        if reset_vault:
            if not refresh(credentials):
                print("Novo cofre criado, mas renovação falhou; verificar credenciais.")
                return
            print("Cofre DPAPI reparado.")
        if credentials.get("auth_failed"):
            print("OAuth bloqueado após falha anterior; requer intervenção.")
            return
        if CHECKPOINT.exists():
            with sqlite3.connect(CHECKPOINT) as db:
                last = db.execute("SELECT resume_after FROM responses ORDER BY seq DESC LIMIT 1").fetchone()
                from datetime import datetime

                if last and last[0] and utcnow() < datetime.fromisoformat(last[0]):
                    print(f"Aguardando cota até {last[0]}.")
                    return
                done = {row[0] for row in db.execute(
                    "SELECT DISTINCT id FROM responses WHERE status IN (200,404)"
                )}
                if set(read_ids(SOURCE)) <= done:
                    print("COLETA CONCLUÍDA")
                    return
        if credentials.get("expires_at", float("inf")) < utcnow().timestamp() + 120:
            if not refresh(credentials):
                return
        os.environ["STRAVA_ACCESS_TOKEN"] = credentials["access_token"]
        try:
            run(SOURCE, CHECKPOINT, OUTPUT)
            with sqlite3.connect(CHECKPOINT) as db:
                last = db.execute("SELECT status FROM responses ORDER BY seq DESC LIMIT 1").fetchone()
            if last and last[0] == 401:
                if refresh(credentials):
                    os.environ["STRAVA_ACCESS_TOKEN"] = credentials["access_token"]
                    run(SOURCE, CHECKPOINT, OUTPUT)
        finally:
            os.environ.pop("STRAVA_ACCESS_TOKEN", None)


def refresh(credentials):
    try:
        response = requests.post("https://www.strava.com/oauth/token", data={
            "client_id": credentials["client_id"],
            "client_secret": credentials["client_secret"],
            "refresh_token": credentials["refresh_token"],
            "grant_type": "refresh_token",
        }, timeout=(10, 35), allow_redirects=False)
        if response.status_code != 200:
            print(f"Renovação OAuth falhou: HTTP {response.status_code}.")
            if response.status_code in (400, 401, 403):
                credentials["auth_failed"] = True
                save(credentials)
            return False
        body = response.json()
        updated = {key: body[key] for key in ("access_token", "refresh_token", "expires_at")}
        credentials.update(updated)
        save(credentials)
        print("Token renovado e salvo no cofre local.")
        return True
    except (requests.RequestException, ValueError, KeyError):
        print("Falha transitória na renovação OAuth; nenhuma credencial exibida.")
        return False


if __name__ == "__main__":
    main()
