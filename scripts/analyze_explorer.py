"""Executar da raiz (após scripts.build_explorer): python -m scripts.analyze_explorer

Análises exploratórias reprodutíveis sobre os agregados do explorador. Grava
``output/explorador/data/analises.json`` e ``analises.md`` (locais) e imprime as tabelas.

Recorte: BOs em via pública, fatos de 2022–2025 (anos completos); áreas de grade com
≥ 0,25 km² (células de borda menores são instáveis). Corrida e ciclismo são analisados
SEPARADAMENTE (escalas diferentes). Incerteza: IC 95% por bootstrap de blocos espaciais de
5 km × 5 km (as células vizinhas são autocorrelacionadas; reamostrar células isoladas daria
intervalos estreitos demais). Distritos (n = 96) entram só como leitura descritiva.

1. Autocorrelação (I de Moran) — justifica o bootstrap em blocos.
2. Concentração: fração dos BOs nas 5%/10% áreas com mais registros e Gini, por escala.
3. Associação crime × Strava: Spearman, parcial pela distância ao Marco Zero e parcial pela
   distância + nº de segmentos encontrados (a medida Strava cresce com o nº de segmentos).
4. Roubo por faixa horária e tercil de Strava (ciclismo e corrida).
5. Variação 2022→2025 por tercil de Strava (ciclismo), com IC da diferença alto − baixo.
6. Distritos fora da diagonal (descritivo).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer

from src.analysis import taxonomy as tx
from src.analysis.stats import block_bootstrap, gini, morans_i, partial_spearman, spearman

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "output/explorador/data"
GROUPS = list(tx.GROUPS)
CRIME = [i for i, g in enumerate(GROUPS) if tx.GROUPS[g][1]]
FULL_YEARS = [0, 1, 2, 3]  # 2022–2025
MIN_AREA = 0.25
BLOCK_M = 5000
N_BOOT = 1000
SE_X, SE_Y = Transformer.from_crs(4326, 31983, always_xy=True).transform(-46.6339, -23.5503)
SPORT = {
    "ride": ("ciclismo", 2, 0),
    "run": ("corrida", 3, 1),
}  # (rótulo, índice máx, índice nº seg)


def load(name, size):
    raw = json.loads((DATA / name).read_text(encoding="utf-8"))
    units = raw.get("celulas") or raw.get("unidades")
    cube = pd.DataFrame(
        np.array(raw["cubo"]).reshape(-1, 6), columns=["u", "ano", "grupo", "via", "faixa", "n"]
    )
    info = pd.DataFrame(units)
    info["area_km2"] = info["area"] / 1e6
    s = np.array([x["s"] for x in units])
    for sport, (_, imax, iseg) in SPORT.items():
        info[sport], info[f"nseg_{sport}"] = s[:, imax], s[:, iseg]
    if size != "dist":
        ij = info["id"].str.split("_", expand=True).astype(int)
        info["ix"], info["iy"] = ij[0], ij[1]
        cx, cy = (ij[0] + 0.5) * size, (ij[1] + 0.5) * size
        info["dist_km"] = np.hypot(cx - SE_X, cy - SE_Y) / 1000
        info["bloco"] = (
            (cx // BLOCK_M).astype(int).astype(str) + "_" + (cy // BLOCK_M).astype(int).astype(str)
        )
        km = 10  # blocos maiores: sensibilidade do bootstrap ao tamanho do bloco
        info["bloco10"] = (cx // (km * 1000)).astype(int).astype(str) + "_" + (
            cy // (km * 1000)
        ).astype(int).astype(str)
    return info, cube


def counts(cube, n_units, groups, years=FULL_YEARS, faixas=None):
    f = cube[cube["grupo"].isin(groups) & cube["ano"].isin(years) & (cube["via"] == 1)]
    if faixas is not None:
        f = f[f["faixa"].isin(faixas)]
    return np.bincount(f["u"], weights=f["n"], minlength=n_units)


def ci_txt(v, ci):
    return f"{v:+.2f} [{ci[0]:+.2f}; {ci[1]:+.2f}]"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out, md = {"parametros": {"bloco_m": BLOCK_M, "n_boot": N_BOOT, "area_min_km2": MIN_AREA}}, []
    loaded = {
        "1 km": load("celulas_1000.json", 1000),
        "500 m": load("celulas_500.json", 500),
        "distrito": load("distritos.json", "dist"),
    }
    labels = {g: tx.GROUPS[g][0] for g in GROUPS}
    labels["crime"] = "Todos os crimes"
    gidx = lambda g: CRIME if g == "crime" else [GROUPS.index(g)]  # noqa: E731

    # 1. Autocorrelação
    info, cube = loaded["1 km"]
    keep = (info["area_km2"] >= MIN_AREA).to_numpy()
    md.append("## 1. Autocorrelação espacial (I de Moran, grade de 1 km, 8 vizinhos)\n")
    md.append("| Variável | I de Moran |\n|---|---|")
    moran = {}
    for g in ["crime", "roubo", "furto", "lesao_dolosa"]:
        dens = counts(cube, len(info), gidx(g)) / info["area_km2"].to_numpy()
        moran[g] = morans_i(np.log1p(dens[keep]), info["ix"][keep], info["iy"][keep])
        md.append(f"| {labels[g]} (log densidade) | {moran[g]:.2f} |")
    for sport, (lab, _, _) in SPORT.items():
        moran[sport] = morans_i(np.log1p(info[sport][keep]), info["ix"][keep], info["iy"][keep])
        md.append(f"| Strava {lab} (log tent./ano) | {moran[sport]:.2f} |")
    out["moran_1km"] = moran

    # 2. Concentração
    md.append("\n## 2. Concentração espacial (via pública, 2022–2025)\n")
    md.append(
        "| Tipo | Escala | BOs | % nas 5% áreas | % nas 10% áreas | Gini |\n|---|---|---|---|---|---|"
    )
    conc = []
    for g in [
        "roubo",
        "furto",
        "furto_veiculo",
        "roubo_veiculo",
        "lesao_dolosa",
        "violencia_letal",
    ]:
        for scale, (inf, cub) in loaded.items():
            k = (inf["area_km2"] >= (MIN_AREA if scale != "distrito" else 0)).to_numpy()
            c = counts(cub, len(inf), gidx(g))[k]
            srt = np.sort(c)[::-1]
            k5, k10 = max(1, round(len(c) * 0.05)), max(1, round(len(c) * 0.10))
            row = {
                "grupo": g,
                "escala": scale,
                "bos": int(c.sum()),
                "top5": srt[:k5].sum() / c.sum(),
                "top10": srt[:k10].sum() / c.sum(),
                "gini": gini(c),
            }
            conc.append(row)
            md.append(
                f"| {labels[g]} | {scale} | {row['bos']:,} | {row['top5']:.1%} | "
                f"{row['top10']:.1%} | {row['gini']:.2f} |"
            )
    out["concentracao"] = conc

    # 3. Associação
    md.append(
        "\n## 3. Spearman entre densidade de crime (BOs/km²) e Strava (tent./ano do trecho mais usado)\n"
    )
    md.append(
        "Áreas com segmento da modalidade e ≥ 0,25 km². IC 95% por bootstrap de blocos de 5 km. "
        "Controles: distância ao Marco Zero; distância + log(nº de segmentos encontrados).\n"
    )
    md.append(
        "| Tipo | Escala | Modalidade | n | ρ [IC95] | ρ parcial: distância [IC95] | "
        "ρ parcial: distância + nº seg. [IC95] |\n|---|---|---|---|---|---|---|"
    )
    assoc = []
    for g in ["crime", "roubo", "furto", "lesao_dolosa", "roubo_veiculo", "violencia_letal"]:
        for scale in ["1 km", "500 m"]:
            inf, cub = loaded[scale]
            dens = counts(cub, len(inf), gidx(g)) / inf["area_km2"].to_numpy()
            for sport, (lab, _, _) in SPORT.items():
                ok = ((inf[sport] > 0) & (inf["area_km2"] >= MIN_AREA)).to_numpy()
                x, y = inf[sport].to_numpy()[ok], dens[ok]
                d = inf["dist_km"].to_numpy()[ok]
                nseg = np.log(inf[f"nseg_{sport}"].to_numpy()[ok])
                blocks = inf["bloco"].to_numpy()[ok]
                stats = {
                    "rho": lambda i: spearman(x[i], y[i]),
                    "parcial_dist": lambda i: partial_spearman(x[i], y[i], [d[i]]),
                    "parcial_dist_nseg": lambda i: partial_spearman(x[i], y[i], [d[i], nseg[i]]),
                }
                row = {"grupo": g, "escala": scale, "modalidade": sport, "n": int(ok.sum())}
                allidx = np.arange(ok.sum())
                for name, f in stats.items():
                    row[name] = f(allidx)
                    row[name + "_ic"] = block_bootstrap(f, blocks, N_BOOT)
                assoc.append(row)
                md.append(
                    f"| {labels[g]} | {scale} | {lab} | {row['n']} | {ci_txt(row['rho'], row['rho_ic'])} | "
                    f"{ci_txt(row['parcial_dist'], row['parcial_dist_ic'])} | "
                    f"{ci_txt(row['parcial_dist_nseg'], row['parcial_dist_nseg_ic'])} |"
                )
    out["associacao"] = assoc
    inf, cub = loaded["distrito"]
    md.append(
        "\nDistritos (n = 96, descritivo, sem IC): "
        + "; ".join(
            f"{labels[g]} × {SPORT[s][0]} ρ = "
            f"{spearman(inf[s], counts(cub, len(inf), gidx(g)) / inf['area_km2']):+.2f}"
            for g in ["crime", "roubo", "furto", "violencia_letal"]
            for s in SPORT
        )
        + "."
    )
    out["distritos_rho"] = {
        f"{g}_{s}": spearman(inf[s], counts(cub, len(inf), gidx(g)) / inf["area_km2"])
        for g in ["crime", "roubo", "furto", "violencia_letal"]
        for s in SPORT
    }
    info, cube = loaded["1 km"]
    ok = ((info["ride"] > 0) & (info["area_km2"] >= MIN_AREA)).to_numpy()
    out["rho_max_vs_nseg_ciclismo"] = spearman(info["ride"][ok], info["nseg_ride"][ok])
    md.append(
        f"\nSpearman entre máximo de tent./ano e nº de segmentos de ciclismo na célula (1 km): "
        f"{out['rho_max_vs_nseg_ciclismo']:.2f}."
    )

    # 3b. Sensibilidades: tamanho do bloco e células com um único segmento (1 km)
    md.append("\n### 3b. Sensibilidades (1 km)\n")
    md.append(
        "| Tipo | Modalidade | ρ parcial dist.+nº seg.: IC blocos 5 km | IC blocos 10 km | "
        "células com 1 segmento | ρ parcial (dist.) nelas [IC 5 km] | "
        "ρ parcial (dist.) entre nº de segmentos e crime |\n|---|---|---|---|---|---|---|"
    )
    sens = []
    for g in ["crime", "roubo", "furto", "lesao_dolosa"]:
        dens = counts(cube, len(info), gidx(g)) / info["area_km2"].to_numpy()
        for sport, (lab, _, _) in SPORT.items():
            ok = ((info[sport] > 0) & (info["area_km2"] >= MIN_AREA)).to_numpy()
            x, y, d = info[sport].to_numpy()[ok], dens[ok], info["dist_km"].to_numpy()[ok]
            ns = info[f"nseg_{sport}"].to_numpy()[ok]
            b5, b10 = info["bloco"].to_numpy()[ok], info["bloco10"].to_numpy()[ok]

            def f2(i, x=x, y=y, d=d, ns=ns):
                return partial_spearman(x[i], y[i], [d[i], np.log(ns[i])])

            ci5, ci10 = block_bootstrap(f2, b5, N_BOOT), block_bootstrap(f2, b10, N_BOOT)
            one = ns == 1

            def f1(i, x=x[one], y=y[one], d=d[one]):
                return partial_spearman(x[i], y[i], [d[i]])

            r1 = f1(np.arange(one.sum()))
            ci1 = block_bootstrap(f1, b5[one], N_BOOT)
            rn = partial_spearman(ns, y, [d])
            sens.append({"grupo": g, "modalidade": sport, "ic5": ci5, "ic10": ci10,
                         "n_um_segmento": int(one.sum()), "rho_um_segmento": r1,
                         "ic_um": ci1, "rho_nseg_crime_dist": rn})
            md.append(
                f"| {labels[g]} | {lab} | [{ci5[0]:+.2f}; {ci5[1]:+.2f}] | "
                f"[{ci10[0]:+.2f}; {ci10[1]:+.2f}] | {int(one.sum())} | {ci_txt(r1, ci1)} | {rn:+.2f} |"
            )
    out["sensibilidades"] = sens

    # 4 e 5. Tercis por modalidade (1 km)
    roubo, furto = GROUPS.index("roubo"), GROUPS.index("furto")
    md.append(
        "\n## 4. Roubo em via pública por faixa horária e tercil de Strava (1 km, 2022–2025)\n"
    )
    out["faixa_por_tercil"], out["tendencia_por_tercil"] = {}, {}
    big = (info["area_km2"] >= MIN_AREA).to_numpy()
    for sport, (lab, _, _) in SPORT.items():
        has = big & (info[sport] > 0).to_numpy()
        terc = pd.qcut(info[sport][has], 3, labels=["baixo", "médio", "alto"]).astype(str)
        tgroup = np.full(len(info), None, dtype=object)
        tgroup[big & (info[sport] == 0).to_numpy()] = "sem segmento"
        tgroup[np.flatnonzero(has)] = terc.to_numpy()
        by_faixa = np.stack(
            [counts(cube, len(info), [roubo], faixas=[f]) for f in range(5)], axis=1
        )
        md.append(f"**{lab.capitalize()}**\n")
        md.append(
            "| Tercil | Células | Madrugada | Manhã | Tarde | Noite | Incerta |\n|---|---|---|---|---|---|---|"
        )
        shares = {}
        for t in ["sem segmento", "baixo", "médio", "alto"]:
            idx = tgroup == t
            share = by_faixa[idx].sum(0) / by_faixa[idx].sum()
            shares[t] = share.tolist()
            md.append(f"| {t} | {int(idx.sum())} | " + " | ".join(f"{v:.1%}" for v in share) + " |")
        contrasts = {}
        for ref in ["sem segmento", "baixo"]:
            sel = np.flatnonzero(np.isin(tgroup, [ref, "alto"]))

            def diff_madrugada(i, sel=sel, ref=ref, tgroup=tgroup, by_faixa=by_faixa):
                cells = sel[i]
                a, z = cells[tgroup[cells] == "alto"], cells[tgroup[cells] == ref]
                if not len(a) or not len(z):
                    return float("nan")
                share_a = by_faixa[a, 0].sum() / by_faixa[a].sum()
                return share_a - by_faixa[z, 0].sum() / by_faixa[z].sum()

            dm = diff_madrugada(np.arange(len(sel)))
            ci = block_bootstrap(diff_madrugada, info["bloco"].to_numpy()[sel], N_BOOT)
            contrasts[ref] = {"dif": dm, "ic": ci}
            md.append(
                f"\nDiferença na fatia da madrugada (alto − {ref}): {dm * 100:+.1f} p.p. "
                f"[IC95 {ci[0] * 100:+.1f}; {ci[1] * 100:+.1f}]."
            )
        md.append("")
        out["faixa_por_tercil"][sport] = {"fatias": shares, "contrastes_madrugada": contrasts}

        # 5. Tendência
        trend = []
        for gname, gi in [("roubo", roubo), ("furto", furto)]:
            c22 = counts(cube, len(info), [gi], years=[0])
            c25 = counts(cube, len(info), [gi], years=[3])
            for t in ["sem segmento", "baixo", "médio", "alto"]:
                idx = tgroup == t
                trend.append(
                    {
                        "grupo": gname,
                        "tercil": t,
                        "2022": int(c22[idx].sum()),
                        "2025": int(c25[idx].sum()),
                        "var": c25[idx].sum() / c22[idx].sum() - 1,
                    }
                )
            sel2 = np.flatnonzero(np.isin(tgroup, ["baixo", "alto"]))

            def diff_var(i, sel2=sel2, tgroup=tgroup, c22=c22, c25=c25):
                cells = sel2[i]
                a, b = cells[tgroup[cells] == "alto"], cells[tgroup[cells] == "baixo"]
                if not len(a) or not len(b):
                    return float("nan")
                return (c25[a].sum() / c22[a].sum()) - (c25[b].sum() / c22[b].sum())

            dv = diff_var(np.arange(len(sel2)))
            civ = block_bootstrap(diff_var, info["bloco"].to_numpy()[sel2], N_BOOT)
            trend.append({"grupo": gname, "dif_alto_menos_baixo": dv, "ic": civ})
        out["tendencia_por_tercil"][sport] = trend

    md.append("\n## 5. Variação 2022→2025 por tercil de Strava (via pública, 1 km)\n")
    for sport, (lab, _, _) in SPORT.items():
        md.append(f"**{lab.capitalize()}**\n")
        md.append("| Tipo | Tercil | 2022 | 2025 | Variação |\n|---|---|---|---|---|")
        for r in out["tendencia_por_tercil"][sport]:
            if "tercil" in r:
                md.append(
                    f"| {labels[r['grupo']]} | {r['tercil']} | {r['2022']:,} | {r['2025']:,} | {r['var']:+.1%} |"
                )
            else:
                md.append(
                    f"| {labels[r['grupo']]} | alto − baixo | | | {r['dif_alto_menos_baixo'] * 100:+.1f} p.p. "
                    f"[IC95 {r['ic'][0] * 100:+.1f}; {r['ic'][1] * 100:+.1f}] |"
                )
        md.append("")

    # 6. Quadrantes por distrito (ciclismo)
    inf, cub = loaded["distrito"]
    inf["dens"] = counts(cub, len(inf), CRIME) / inf["area_km2"]
    mc, ms = inf["dens"].median(), inf["ride"].median()
    hi_lo = inf[(inf["dens"] >= mc) & (inf["ride"] < ms)].sort_values("dens", ascending=False)
    lo_hi = inf[(inf["dens"] < mc) & (inf["ride"] >= ms)].sort_values("ride", ascending=False)
    md.append(
        "## 6. Distritos fora da diagonal (todos os crimes em via pública × ciclismo, descritivo)\n"
    )
    md.append("Muito crime e pouco Strava: " + ", ".join(hi_lo["nome"].head(12)) + ".\n")
    md.append("Pouco crime e muito Strava: " + ", ".join(lo_hi["nome"].head(12)) + ".")
    out["quadrantes_distrito"] = {
        "muito_crime_pouco_strava": hi_lo["nome"].tolist(),
        "pouco_crime_muito_strava": lo_hi["nome"].tolist(),
    }

    (DATA / "analises.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2, default=float), encoding="utf-8"
    )
    (DATA / "analises.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
