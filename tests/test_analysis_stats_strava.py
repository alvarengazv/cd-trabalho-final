import numpy as np
import pandas as pd
import pytest
from shapely.geometry import LineString, box

from scripts.build_explorer import encode_polyline
from src.analysis.stats import block_bootstrap, gini, morans_i, partial_spearman, spearman
from src.analysis.strava import grid_exposure
from src.ingest.strava_api import decode_polyline


def test_spearman_monotonico_e_constante():
    x = np.arange(10)
    assert spearman(x, x**3) == pytest.approx(1.0)
    assert np.isnan(spearman(x, np.ones(10)))


def test_parcial_remove_confundidor_comum():
    rng = np.random.default_rng(0)
    z = rng.normal(size=2000)
    x, y = z + 0.1 * rng.normal(size=2000), z + 0.1 * rng.normal(size=2000)
    assert spearman(x, y) > 0.9
    assert abs(partial_spearman(x, y, [z])) < 0.15


def test_gini_extremos():
    assert gini([5, 5, 5, 5]) == 0
    assert gini([0, 0, 0, 10]) == 0.75


def test_moran_positivo_para_gradiente_e_proximo_de_zero_para_ruido():
    ix, iy = np.meshgrid(range(20), range(20))
    ix, iy = ix.ravel(), iy.ravel()
    assert morans_i(ix.astype(float), ix, iy) > 0.8
    noise = np.random.default_rng(1).normal(size=len(ix))
    assert abs(morans_i(noise, ix, iy)) < 0.1


def test_block_bootstrap_cobre_o_valor_e_reamostra_blocos():
    blocks = np.repeat(np.arange(30), 10)
    values = np.random.default_rng(2).normal(size=300)
    lo, hi = block_bootstrap(lambda i: values[i].mean(), blocks, 300)
    assert lo < values.mean() < hi


def test_polilinha_ida_e_volta():
    coords = [(-46.63391, -23.55031), (-46.6501, -23.5612), (-46.64, -23.5)]
    decoded = decode_polyline(encode_polyline(coords))
    assert np.allclose(decoded, coords, atol=1e-5)


def test_exposicao_usa_maximo_nao_soma_em_segmentos_sobrepostos():
    line = LineString([(100, 500), (900, 500)])
    seg = pd.DataFrame(
        [
            {"modalidade": "Ride", "tentativas_ano": 100.0, "geometry": line},
            {"modalidade": "Ride", "tentativas_ano": 300.0, "geometry": line},
            {"modalidade": "Run", "tentativas_ano": 50.0, "geometry": line},
        ]
    )
    exp = grid_exposure(seg, ["0_0", "1_0"], 1000).set_index(["celula", "modalidade"])
    assert exp.loc[("0_0", "Ride"), "max_tentativas_ano"] == 300.0
    assert exp.loc[("0_0", "Ride"), "segmentos"] == 2
    assert exp.loc[("0_0", "Run"), "max_tentativas_ano"] == 50.0
    assert ("1_0", "Ride") not in exp.index  # célula sem traçado não recebe exposição
    assert box(0, 0, 1000, 1000).contains(line)
