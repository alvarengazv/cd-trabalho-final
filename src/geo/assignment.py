"""Atribuição espacial única pela distância à linha completa."""

def nearest_assignment(xy, lines, ids):
    """Distância à linha completa em metros; empate de 1 micrômetro pelo menor ID."""
    import numpy as np
    from shapely import distance, points

    if len(lines) != len(ids) or not len(lines):
        raise ValueError("Linhas e IDs não vazios e de mesmo tamanho exigidos")
    if len(xy) == 0:
        return np.array([], dtype=int), np.array([], dtype=float)
    order = np.argsort(ids)
    matrix = np.column_stack([distance(points(xy), lines[i]) for i in order])
    minimum = matrix.min(axis=1)
    chosen = np.argmax(matrix <= minimum[:, None] + 1e-6, axis=1)
    return np.asarray(ids)[order][chosen], minimum
