# Validação do ambiente inicial

Executada em 20/09/2026 no Windows, Python3.12.14, uv0.12.17.

## Evidências executadas

| Verificação | Resultado observado |
|---|---|
| `uv sync --all-extras --python <Python3.12.14 existente>` | 78 pacotes resolvidos e instalados em `.venv`; `uv.lock` gerado |
| `uv lock --check` | 78 pacotes; exit0 |
| `uv run --locked pytest -q` | 19 testes aprovados |
| `uv run --locked python -m src.pipeline check` | `scope: scaffolding_only`, erros vazios |
| `uv run --locked ruff check src tests scripts/check_environment.py` | All checks passed |
| `uv run --locked python scripts/check_environment.py --all-extras` | 26 imports aprovados, exit0 |

Imports exercitados: pandas, numpy, duckdb, pyarrow, geopandas, shapely, pyproj,
osmnx, networkx, scipy, statsmodels, sklearn, matplotlib, plotly, folium, requests,
yaml, openpyxl, esda, libpysal, pytest, pandera, nbformat, reportlab, pypdf e docx.
As versões exatas e os hashes dos pacotes estão em `uv.lock`.

A tentativa inicial `uv sync --all-extras --python 3.12` falhou ao criar um link do
Python gerenciado pelo uv no Windows. A instalação foi retomada com o interpretador
Python3.12.14 já existente no ambiente; o ambiente virtual resultante funciona com
os comandos `uv run --locked` usuais. A cópia entre unidades C: e E: usou fallback
sem hardlinks, sem erro de instalação.

## Alcance

Os testes verificam contratos, configurações, notebooks, bloqueio das etapas futuras
e integridade do scaffolding. Não são validação de dados, modelos ou resultados.
Nenhuma fonte de pesquisa foi baixada ou analisada. A verificação de imports testa
carregamento das bibliotecas, não a disponibilidade de serviços externos.

Para reproduzir em outra máquina com Python3.12 e uv:

```powershell
uv sync --all-extras --locked
uv run --locked pytest -q
uv run --locked ruff check src tests scripts/check_environment.py
uv run --locked python -m src.pipeline check
uv run --locked python scripts/check_environment.py --all-extras
```
