"""Gera mapa local de contagens SSP por grade municipal; não publica microdados."""
import csv
import hashlib
import json
import math
import struct
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from pyproj import Transformer
from shapely.geometry import Point, Polygon, MultiPolygon, box, mapping
from shapely.ops import transform, unary_union
from shapely import prepare

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT / 'data/raw/ibge/SP_Municipios_2022.zip'
OUT = ROOT / 'data/processed/grades_crimes'
TO_METRIC = Transformer.from_crs(4674, 31983, always_xy=True).transform
TO_MAP = Transformer.from_crs(31983, 4326, always_xy=True).transform


def municipal_features():
    """Lê municípios e nomes na malha original, em EPSG:31983."""
    with ZipFile(ZIP) as z:
        shp = z.read('SP_Municipios_2022.shp')
        dbf = z.read('SP_Municipios_2022.dbf')
    count, header, size = struct.unpack_from('<IHH', dbf, 4)
    fields, offset = [], 1
    for pos in range(32, header - 1, 32):
        if dbf[pos] == 13: break
        name = dbf[pos:pos+11].split(b'\0')[0].decode('ascii')
        width = dbf[pos+16]
        fields.append((name, offset, width)); offset += width
    pos = 100
    for i in range(count):
        length = struct.unpack_from('>i', shp, pos+4)[0]*2
        data = shp[pos+8:pos+8+length]; pos += 8+length
        attributes = {name: dbf[header+i*size+o:header+i*size+o+n].decode('utf-8').strip() for name,o,n in fields}
        yield attributes, polygon_geometry(data)


def polygon_geometry(data):
    typ = struct.unpack_from('<i', data)[0]
    if typ != 5: raise ValueError('Geometria municipal inesperada')
    nparts, npoints = struct.unpack_from('<ii', data, 36)
    parts = list(struct.unpack_from(f'<{nparts}i', data, 44)) + [npoints]
    start = 44 + 4*nparts
    coords = [struct.unpack_from('<dd', data, start+16*i) for i in range(npoints)]
    rings = [coords[parts[i]:parts[i+1]] for i in range(nparts)]
    # Shapefile: anéis externos no sentido horário; interiores anti-horário.
    shells, holes = [], []
    for ring in rings:
        poly = Polygon(ring)
        (holes if poly.exterior.is_ccw else shells).append(poly)
    if not shells: raise ValueError('Anéis externos não identificados')
    polys = [Polygon(p.exterior.coords, [h.exterior.coords for h in holes if p.contains(h.representative_point())]) for p in shells]
    geom = transform(TO_METRIC, unary_union(polys))
    if not geom.is_valid: raise ValueError('Limite municipal inválido')
    return geom


def municipal_boundary():
    return next(geom for attributes, geom in municipal_features() if attributes['CD_MUN'] == '3550308')


def export_neighbors(boundary):
    """Contexto municipal até 20 km da capital; sem dados criminais externos."""
    features = []
    for attributes, geom in municipal_features():
        if attributes['CD_MUN'] == '3550308' or geom.distance(boundary) > 20000:
            continue
        label = transform(TO_MAP, geom.representative_point())
        features.append({'type':'Feature', 'geometry':mapping(transform(TO_MAP, geom)),
                         'properties':{'codigo_ibge':attributes['CD_MUN'],
                                       'nome':attributes['NM_MUN'],
                                       'rotulo':[label.y,label.x]}})
    (OUT/'municipios_entorno.geojson').write_text(json.dumps({
        'type':'FeatureCollection', 'features':features,
        'fonte':'IBGE, malha municipal 2022', 'criterio':'distância à capital até 20 km em EPSG:31983'
    },ensure_ascii=False,separators=(',',':')),encoding='utf-8')


def main():
    boundary = municipal_boundary(); prepare(boundary)
    OUT.mkdir(parents=True, exist_ok=True)
    export_neighbors(boundary)
    audit = Counter(); records = {}; conflicts = set(); sources = {}
    for year in range(2022, 2027):
        folder = ROOT / ('data/processed/ssp_2025_reprocessado' if year == 2025 else 'data/processed/ssp')
        p = folder / f'ssp_capital_{year}.json'
        manifest = json.loads(p.with_suffix('.manifest.json').read_text())
        with p.open('rb') as f: digest = hashlib.file_digest(f, 'sha256').hexdigest()
        if digest != manifest['saida']['sha256']: raise ValueError(f'Hash divergente: {p}')
        sources[str(year)] = digest
        with p.open(encoding='utf-8') as f:
            for line in f:
                if not line.startswith('{"id_linha"'): continue
                r = json.loads(line.rstrip().rstrip(',')); audit['linhas'] += 1
                key = r.get('chave_bo_candidata_sha256'); date = r.get('data_ocorrencia'); loc = r['localidade']
                lat, lon = loc.get('latitude'), loc.get('longitude')
                if not key: audit['sem_chave'] += 1; continue
                signature = (date, lat, lon)
                if key in records and records[key] != signature: conflicts.add(key)
                else: records[key] = signature
    audit['chaves_candidatas'] = len(records); audit['chaves_conflitantes'] = len(conflicts)
    cells = {500: Counter(), 1000: Counter()}
    for key, (date, lat, lon) in records.items():
        if key in conflicts: continue
        if not date or not date[:4].isdigit() or not 2022 <= int(date[:4]) <= 2026:
            audit['data_ausente_ou_fora_periodo'] += 1; continue
        if not isinstance(lat, (float,int)) or not isinstance(lon, (float,int)) or not (-24.1 < lat < -23.3 and -46.9 < lon < -46.3):
            audit['coordenada_invalida_ou_fora_envelope'] += 1; continue
        x, y = TO_METRIC(lon, lat)
        if not boundary.covers(Point(x,y)): audit['fora_limite'] += 1; continue
        audit['bo_candidatos_elegiveis'] += 1
        for size in cells: cells[size][(math.floor(x/size), math.floor(y/size), date[:4])] += 1
    xmin,ymin,xmax,ymax = boundary.bounds
    for size in cells:
        features = []
        for ix in range(math.floor(xmin/size), math.floor(xmax/size)+1):
            for iy in range(math.floor(ymin/size), math.floor(ymax/size)+1):
                geom = boundary.intersection(box(ix*size, iy*size, (ix+1)*size, (iy+1)*size))
                if geom.is_empty or geom.area < 0.01: continue
                counts = [cells[size][(ix,iy,str(y))] for y in range(2022,2027)]
                # Valores de 1 ou 2 são suprimidos; zero significa nenhum registro elegível.
                props = {'id':f'{ix}_{iy}', 'area_m2':round(geom.area), **{str(y): (n if n>=3 else None) for y,n in zip(range(2022,2027),counts)}}
                features.append({'type':'Feature','geometry':mapping(transform(TO_MAP,geom)),'properties':props})
        (OUT/f'grade_{size}m.geojson').write_text(json.dumps({'type':'FeatureCollection','features':features},separators=(',',':')),encoding='utf-8')
    (OUT/'auditoria.json').write_text(json.dumps({'contagens':dict(audit),'fontes_sha256':sources,'ibge_zip_sha256':hashlib.sha256(ZIP.read_bytes()).hexdigest(),'ibge_url':'https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2022/UFs/SP/SP_Municipios_2022.zip','observacoes':'Chave candidata, deduplicação entre arquivos; conflitos excluídos. Ausência não é zero. CRS SSP assumido compatível com SIRGAS 2000, não confirmado.'},ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(audit),ensure_ascii=False))

if __name__ == '__main__': main()
