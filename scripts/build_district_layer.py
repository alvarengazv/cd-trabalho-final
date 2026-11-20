"""Prepara camada local de referência dos 96 distritos oficiais do GeoSampa."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from shapely.geometry import mapping, shape
from shapely import make_valid

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/raw/geosampa/distritos_municipais.geojson'
OUTPUT = ROOT / 'data/processed/grades_crimes/distritos.geojson'
URL = ('https://wfs.geosampa.prefeitura.sp.gov.br/geoserver/geoportal/wfs?'
       'service=WFS&version=2.0.0&request=GetFeature&typeNames=geoportal:distrito_municipal'
       '&outputFormat=application%2Fjson&srsName=EPSG:4326')


def main():
    data = json.loads(SOURCE.read_text())
    if len(data['features']) != 96:
        raise ValueError('Esperados 96 distritos')
    features = []
    repaired = []
    for f in data['features']:
        geom = shape(f['geometry'])
        if not geom.is_valid:
            repaired.append(f['properties']['nm_distrito_municipal'])
            geom = make_valid(geom)
        if geom.is_empty or not geom.is_valid:
            raise ValueError('Não foi possível corrigir geometria distrital')
        label = geom.representative_point()
        p = f['properties']
        features.append({'type':'Feature', 'geometry':mapping(geom), 'properties':{
            'nome':p['nm_distrito_municipal'], 'codigo':p['cd_distrito_municipal'],
            'rotulo':[label.y,label.x]}})
    OUTPUT.write_text(json.dumps({'type':'FeatureCollection','features':features},
                                ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    manifest = {'url':URL, 'acesso_em_utc':datetime.now(timezone.utc).isoformat(),
                'fonte':'Prefeitura de São Paulo / GeoSampa — Distrito',
                'sha256_original':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                'sha256_saida':hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),
                'crs':'EPSG:4326', 'feicoes':96, 'reparo_make_valid':repaired,
                'uso':'Referência visual atual; limites não harmonizados historicamente com crimes ou IBGE 2022',
                'licenca':'CC BY-SA conforme página Version do GeoSampa; versão não identificada'}
    SOURCE.with_suffix('.manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print('96 distritos válidos exportados')


if __name__ == '__main__':
    main()
