"""Estatísticas simples e explicáveis para as análises exploratórias.

- ``spearman``: correlação de postos (robusta a assimetria e à escala log).
- ``partial_spearman``: correlação de postos após remover, por regressão linear nos postos,
  o efeito de uma ou mais variáveis de controle (ex.: distância ao centro).
- ``gini``: desigualdade da distribuição de contagens entre áreas.
- ``morans_i``: autocorrelação espacial global com vizinhança de grade (8 vizinhos).
- ``block_bootstrap``: intervalo de confiança reamostrando BLOCOS espaciais inteiros, em vez de
  células, para respeitar a autocorrelação (células vizinhas não são independentes).
"""

from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd


def rank(x) -> np.ndarray:
    return pd.Series(np.asarray(x, float)).rank().to_numpy()


def spearman(x, y) -> float:
    rx, ry = rank(x), rank(y)
    if rx.std() == 0 or ry.std() == 0:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


def partial_spearman(x, y, controls) -> float:
    """Spearman parcial: resíduos dos postos de x e y regredidos nos postos dos controles."""
    controls = np.column_stack([rank(c) for c in np.atleast_2d(np.asarray(controls, float))])
    design = np.column_stack([np.ones(len(controls)), controls])
    res = []
    for v in (rank(x), rank(y)):
        beta, *_ = np.linalg.lstsq(design, v, rcond=None)
        res.append(v - design @ beta)
    return float(np.corrcoef(res[0], res[1])[0, 1])


def gini(values) -> float:
    v = np.sort(np.asarray(values, float))
    n, total = len(v), v.sum()
    if not total:
        return float("nan")
    return float((2 * np.arange(1, n + 1) - n - 1).dot(v) / (n * total))


def morans_i(values, ix, iy) -> float:
    """I de Moran com pesos binários entre células de grade adjacentes (inclui diagonais)."""
    values = np.asarray(values, float)
    pos = {(a, b): k for k, (a, b) in enumerate(zip(ix, iy))}
    z = values - values.mean()
    num, w_sum = 0.0, 0
    for k, (a, b) in enumerate(zip(ix, iy)):
        for da in (-1, 0, 1):
            for db in (-1, 0, 1):
                j = pos.get((a + da, b + db))
                if (da or db) and j is not None:
                    num += z[k] * z[j]
                    w_sum += 1
    return float(len(values) / w_sum * num / (z**2).sum()) if w_sum else float("nan")


def block_bootstrap(
    stat: Callable[[np.ndarray], float], blocks, n_boot: int = 1000, seed: int = 7
) -> tuple[float, float]:
    """IC 95% percentil de ``stat(indices)`` reamostrando blocos espaciais com reposição."""
    rng = np.random.default_rng(seed)
    blocks = np.asarray(blocks)
    members = [np.flatnonzero(blocks == b) for b in np.unique(blocks)]
    draws = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(members), len(members))
        idx = np.concatenate([members[p] for p in pick])
        value = stat(idx)
        if not np.isnan(value):
            draws.append(value)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return float(lo), float(hi)
