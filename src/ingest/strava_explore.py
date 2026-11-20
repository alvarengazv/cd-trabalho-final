"""Descoberta Strava por célula: checkpoint local, respostas brutas e retomada."""
import csv
import hashlib
import json
import os
import signal
import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path

import requests
from shapely.geometry import shape

from src.ingest.strava_api import RATE_HEADERS
from src.ingest.strava_batch import cooldown, flatten, read_ids, utcnow

ENDPOINT = 'https://www.strava.com/api/v3/segments/explore'
ACTIVITIES = ('running', 'riding')


@contextmanager
def exclusive_lock(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a+b') as lock:
        lock.seek(0)
        lock.write(b'0')
        lock.flush()
        lock.seek(0)
        try:
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise RuntimeError('Outro coletor/exportador está usando este checkpoint ou o cofre OAuth') from None
        yield


def sha256(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def build_plan(grid):
    data = json.loads(Path(grid).read_text(encoding='utf-8'))
    tasks, seen = [], set()
    for feature in data['features']:
        cell = str(feature['properties']['id'])
        geom = shape(feature['geometry'])
        if cell in seen or geom.is_empty or not geom.is_valid:
            raise ValueError('Célula repetida, vazia ou inválida')
        seen.add(cell)
        west, south, east, north = geom.bounds
        if not (-180 <= west < east <= 180 and -90 <= south < north <= 90):
            raise ValueError('Grade precisa estar em longitude/latitude WGS84')
        bounds = ','.join(format(x, '.10f') for x in (south, west, north, east))
        tasks.extend((cell, activity, bounds) for activity in ACTIVITIES)
    if not tasks:
        raise ValueError('Grade vazia')
    return sorted(tasks)


def initialize(db, grid, known):
    db.executescript('''
        PRAGMA synchronous=FULL;
        CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT);
        CREATE TABLE IF NOT EXISTS tasks(
            cell TEXT,activity TEXT,bounds TEXT,done_at TEXT,
            PRIMARY KEY(cell,activity));
        CREATE TABLE IF NOT EXISTS known(id INTEGER PRIMARY KEY);
        CREATE TABLE IF NOT EXISTS responses(
            seq INTEGER PRIMARY KEY,cell TEXT,activity TEXT,url TEXT,
            collected_at TEXT,status INTEGER,body BLOB,sha256 TEXT,
            headers TEXT,resume_after TEXT,valid INTEGER,error TEXT);
        CREATE TABLE IF NOT EXISTS discoveries(
            id INTEGER PRIMARY KEY,first_seen TEXT,body TEXT);
        CREATE TABLE IF NOT EXISTS hits(
            cell TEXT,activity TEXT,id INTEGER,
            PRIMARY KEY(cell,activity,id));
    ''')
    expected = {'grid_sha256':sha256(grid), 'known_sha256':sha256(known),
                'schema_version':'1', 'endpoint':ENDPOINT, 'activities':json.dumps(ACTIVITIES)}
    stored = dict(db.execute('SELECT key,value FROM meta'))
    if stored:
        if any(stored.get(k) != v for k, v in expected.items()):
            raise ValueError('Grade/inventário/configuração mudou: use outro checkpoint e outra pasta de saída')
        return
    tasks = build_plan(grid)
    ids = read_ids(known)
    expected.update({'grid_path':str(Path(grid).resolve()),
                     'known_path':str(Path(known).resolve()),
                     'created_at':utcnow().isoformat(),
                     'coverage':'Top 10 por retângulo e modalidade; amostra observada, não censo',
                     'bounds_policy':'Envelope WGS84 das células recortadas; pode incluir área fora da capital',
                     'license':'Condições de redistribuição não verificadas; https://www.strava.com/legal/api'})
    with db:
        db.executemany('INSERT INTO meta VALUES (?,?)', expected.items())
        db.executemany('INSERT INTO tasks(cell,activity,bounds) VALUES (?,?,?)', tasks)
        db.executemany('INSERT INTO known VALUES (?)', ((sid,) for sid in ids))


def atomic_csv(path, fields, rows):
    tmp = path.with_suffix(path.suffix + '.tmp')
    with tmp.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def export(db, directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    rows = []
    for sid, at, body, known in db.execute(
        'SELECT d.id,d.first_seen,d.body,k.id FROM discoveries d '
        'LEFT JOIN known k ON k.id=d.id ORDER BY d.id'
    ):
        rows.append({'id':sid,'known_before':known is not None,'first_seen_utc':at,
                     **{f'api.{k}':v for k,v in flatten(json.loads(body)).items()}})
    fields = ['id','known_before','first_seen_utc']
    fields += sorted({k for row in rows for k in row} - set(fields))
    atomic_csv(directory/'segmentos_descobertos.csv', fields, rows)
    atomic_csv(directory/'novos_ids.csv', ['id'],
               ({'id':r['id']} for r in rows if not r['known_before']))
    atomic_csv(directory/'consultas.csv', ['cell','activity','bounds','done_at'],
               (dict(zip(['cell','activity','bounds','done_at'], r)) for r in db.execute(
                   'SELECT cell,activity,bounds,done_at FROM tasks ORDER BY cell,activity')))
    total, done = db.execute('SELECT count(*),count(done_at) FROM tasks').fetchone()
    status = {'consultas_planejadas':total,'concluidas':done,'pendentes':total-done,
              'ids_unicos':len(rows),'novos_ids':sum(not r['known_before'] for r in rows),
              'meta':dict(db.execute('SELECT key,value FROM meta'))}
    tmp = directory/'status.json.tmp'
    tmp.write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8')
    tmp.replace(directory/'status.json')
    return status


def parse_segments(response):
    body = response.json()
    segments = body.get('segments') if isinstance(body,dict) else None
    if not isinstance(segments,list) or len(segments)>10:
        raise ValueError('Resposta não contém lista segments de até 10 elementos')
    if any(not isinstance(s,dict) or type(s.get('id')) is not int or s['id']<=0 for s in segments):
        raise ValueError('Segmento sem ID inteiro positivo')
    if len({s['id'] for s in segments}) != len(segments):
        raise ValueError('IDs duplicados na mesma resposta')
    return segments


def collect(db, credentials_loader, renew, max_requests=None):
    deadlines = [r[0] for r in db.execute('SELECT resume_after FROM responses WHERE resume_after IS NOT NULL')]
    if deadlines and utcnow() < max(datetime.fromisoformat(x) for x in deadlines):
        print(f'Aguardando cota até {max(deadlines)} (UTC).')
        return
    pending = db.execute('SELECT cell,activity,bounds FROM tasks WHERE done_at IS NULL ORDER BY cell,activity').fetchall()
    if not pending or max_requests == 0:
        print('COLETA CONCLUÍDA' if not pending else 'Nenhuma requisição solicitada.')
        return
    credentials = credentials_loader()
    if credentials.get('auth_failed'):
        raise RuntimeError('OAuth bloqueado após falha anterior; atualize o cofre com --setup do strava_automatic')
    stopped = False

    def stop(signum, frame):
        nonlocal stopped
        stopped = True
        print('Pausa solicitada; salvando a resposta em andamento.')

    previous = {sig:signal.signal(sig,stop) for sig in (signal.SIGINT,signal.SIGTERM)}
    count = 0
    try:
        with requests.Session() as session:
            for cell, activity, bounds in pending:
                retried = False
                while True:
                    if stopped or (max_requests is not None and count >= max_requests):
                        return
                    if credentials.get('expires_at',0) < utcnow().timestamp()+120:
                        if not renew(credentials):
                            return
                    session.headers['Authorization'] = f"Bearer {credentials['access_token']}"
                    count += 1
                    try:
                        response = session.get(ENDPOINT,params={'bounds':bounds,'activity_type':activity},
                                               timeout=(10,35),allow_redirects=False)
                    except requests.RequestException:
                        print('Falha de rede; consulta permanece pendente.')
                        return
                    at = utcnow().isoformat()
                    headers = {k:response.headers[k] for k in RATE_HEADERS if k in response.headers}
                    resume = cooldown(headers,response.status_code)
                    valid, error, segments = False, None, []
                    if response.status_code == 200:
                        try:
                            segments = parse_segments(response)
                            valid = True
                        except ValueError as exc:
                            error = str(exc)
                    with db:
                        db.execute('INSERT INTO responses(cell,activity,url,collected_at,status,body,sha256,headers,resume_after,valid,error) '
                                   'VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                                   (cell,activity,response.url,at,response.status_code,response.content,
                                    hashlib.sha256(response.content).hexdigest(),json.dumps(headers),resume,int(valid),error))
                        if valid:
                            db.execute('UPDATE tasks SET done_at=? WHERE cell=? AND activity=?',(at,cell,activity))
                            for segment in segments:
                                db.execute('INSERT OR IGNORE INTO discoveries VALUES (?,?,?)',
                                           (segment['id'],at,json.dumps(segment,ensure_ascii=False)))
                                db.execute('INSERT OR IGNORE INTO hits VALUES (?,?,?)',(cell,activity,segment['id']))
                    print(f'Célula {cell} / {activity}: HTTP {response.status_code}; {len(segments) if valid else "pendente"}',flush=True)
                    if resume:
                        print(f'Cota: retome após {resume} (UTC).')
                        return
                    if valid:
                        break
                    if response.status_code == 401 and not retried and not stopped:
                        if max_requests is not None and count >= max_requests:
                            print('HTTP 401: limite de consultas deste lote atingido. '
                                  'Sem nova renovação OAuth; consulta permanece pendente. '
                                  'Verifique permissões do endpoint e escopos concedidos.')
                            return
                        retried = True
                        if not renew(credentials):
                            return
                        continue
                    if response.status_code == 403:
                        print('Acesso negado: verificar permissão Extended Access Tier do endpoint; consulta pendente.')
                    elif response.status_code == 401 and retried:
                        print('HTTP 401 persistiu após renovação OAuth. Verifique o acesso da aplicação ao '
                              '/segments/explore (Extended Access Tier com permissão) e os escopos '
                              'concedidos. Renovar token novamente pode não resolver. Consulta pendente; '
                              'respostas brutas preservadas.')
                    else:
                        print('Consulta pendente; repita após resolver erro/rede. Resposta bruta preservada.')
                    return
    finally:
        for sig, handler in previous.items():
            signal.signal(sig,handler)


def run(grid, known, checkpoint, output, credentials_loader, renew,
        max_requests=None, offline=False):
    checkpoint = Path(checkpoint)
    checkpoint.parent.mkdir(parents=True,exist_ok=True)
    with exclusive_lock(checkpoint.with_suffix('.lock')):
        with closing(sqlite3.connect(checkpoint)) as db:
            initialize(db,grid,known)
            export(db,output)
            try:
                if not offline:
                    collect(db,credentials_loader,renew,max_requests)
            finally:
                status = export(db,output)
                print(f"Concluídas: {status['concluidas']}/{status['consultas_planejadas']}; "
                      f"IDs novos: {status['novos_ids']}; pendentes: {status['pendentes']}")
    return status
