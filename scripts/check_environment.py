"""Smoke test de imports; não baixa dados nem chama funções da pipeline."""

import argparse
import importlib
import json
import sys
from importlib.metadata import PackageNotFoundError, version

CORE = {
    "pandas": "pandas",
    "numpy": "numpy",
    "duckdb": "duckdb",
    "pyarrow": "pyarrow",
    "geopandas": "geopandas",
    "shapely": "shapely",
    "pyproj": "pyproj",
    "osmnx": "osmnx",
    "networkx": "networkx",
    "scipy": "scipy",
    "statsmodels": "statsmodels",
    "sklearn": "scikit-learn",
    "matplotlib": "matplotlib",
    "plotly": "plotly",
    "folium": "folium",
    "requests": "requests",
    "yaml": "pyyaml",
    "openpyxl": "openpyxl",
}
EXTRAS = {
    "esda": "esda",
    "libpysal": "libpysal",
    "pytest": "pytest",
    "pandera": "pandera",
    "nbformat": "nbformat",
    "reportlab": "reportlab",
    "pypdf": "pypdf",
    "docx": "python-docx",
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all-extras", action="store_true")
    args = parser.parse_args()
    results = []
    modules = CORE | EXTRAS if args.all_extras else CORE
    for module, distribution in modules.items():
        try:
            importlib.import_module(module)
            results.append({"module": module, "version": version(distribution), "ok": True})
        except (ImportError, PackageNotFoundError, OSError) as exc:
            results.append({"module": module, "ok": False, "error": str(exc)})
    print(json.dumps({"python": sys.version, "imports": results}, indent=2, ensure_ascii=False))
    return int(not all(item["ok"] for item in results))


if __name__ == "__main__":
    raise SystemExit(main())
