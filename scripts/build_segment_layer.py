"""Exporta somente trajetos e identificação dos segmentos coletados para o mapa."""
import csv
import json
from pathlib import Path

from src.ingest.strava_api import decode_polyline

ROOT = Path(__file__).resolve().parents[1]


def main():
    source = ROOT / 'data/processed/strava/segmentos_busca_ampliada_api.csv'
    output = ROOT / 'data/processed/grades_crimes/segmentos.geojson'
    features = []
    unavailable = []
    invalid = []
    with source.open(encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            if row['http_status'] != '200':
                unavailable.append(row['segment_id'])
                continue
            try:
                coords = decode_polyline(row['api.map.polyline'])
            except ValueError as exc:
                invalid.append({'id':row['segment_id'],'motivo':str(exc)})
                continue
            features.append({'type':'Feature', 'geometry':{'type':'LineString','coordinates':coords},
                             'properties':{'id':row['segment_id'], 'nome':row['api.name'],
                                           'modalidade':row['api.activity_type']}})
    output.write_text(json.dumps({'type':'FeatureCollection','features':features},
                                ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    output.with_suffix('.manifest.json').write_text(json.dumps({
        'fonte':str(source), 'trajetos_exportados':len(features),
        'http_sem_trajeto':unavailable, 'polylines_invalidas':invalid,
        'transformacao':'Decodificação das polylines originais; sem recorte nem filtro temporal'
    },ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'{len(features)} trajetos exportados; {len(unavailable)} HTTP sem trajeto; {len(invalid)} polylines inválidas.')


if __name__ == '__main__':
    main()
