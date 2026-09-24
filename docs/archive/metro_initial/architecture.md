# Arquitetura e limites desta entrega

Este repositório entrega pré-projeto e scaffolding. Os módulos são contratos que
levantam `PipelineNotImplementedError`. Nenhuma coleta, painel, modelo ou figura
analítica existe. A CLI expõe somente `status` e `check`.

## Execução futura

1. Auditar recursos anuais, schemas, unidades, cobertura e licenças (Metrô/SSP/IBGE/GeoSampa).
2. PoC com 2–3 complexos e alguns meses; registrar viabilidade antes de ampliar.
3. Baixar originais imutáveis com hash, data e URL em `data/raw/<fonte>`.
4. Limpar em `data/interim`; validar naturezas, coordenadas, município e duplicações.
5. Consolidar cadastro canônico de complexos e reprojetar para EPSG:31983.
6. Atribuir ocorrência uma única vez ao complexo elegível mais próximo até800m;
   desempatar pelo ID estável e obter principal500m e sensibilidade800m pela distância.
7. Construir controles IBGE por interseção ponderada e contexto OSM com snapshot/cache.
8. Gerar painéis mensais por cenário em Parquet/GeoParquet; consultar com DuckDB.
9. Produzir EDA, associação ajustada, previsão e agrupamento; registrar limitações.
10. Exportar relatório, figuras agregadas e slides reproduzíveis.

## Contratos por módulo

| Caminho | Responsabilidade futura |
|---|---|
| src/ingest | Downloads oficiais, cache e metadados; não raspar HTML se houver recurso oficial |
| src/clean | Normalização, auditoria, deduplicação e taxonomia |
| src/geo | CRS, geometrias, complexos, vizinho mais próximo e população |
| src/features | Calendário, cobertura, painel, defasagens e atributos sem futuro |
| src/analysis | Correlações, Poisson/NB, efeitos de estação e calendário, mobilidade² |
| src/models | Baseline, RF/boosting e clustering; avaliação temporal |
| src/viz | Mapas agregados, séries, dispersões, heatmaps e perfis |
| notebooks | Seis roteiros não executados, sem lógica de produção nem resultados fictícios |

## Decisões metodológicas

Entradas no Metrô são proxy de circulação, não contagem total de pedestres. CET será
validação condicional à disponibilidade comparável. Censo2022 e snapshot OSM são
contexto estático com limitação temporal explícita. Áreas vizinhas não são
independentes: discutir autocorrelação, sobreposição e MAUP; Moran/LISA são opcionais.
A área para população e denominadores deve corresponder ao suporte espacial dos
crimes; se houver buffers sobrepostos, registrar a comparação com áreas de influência
exclusivas como sensibilidade. Não inferir causalidade de lags, Granger ou regressões.

Previsão: features observáveis até t → crimes em t+1. Split pelo **ano do alvo**:
2022–2023 treino;2024 validação;2025 teste. Exemplo: dezembro/2023→janeiro/2024
pertence à validação. Dezembro/2025 não possui alvo no período do estudo. Sem2021,
as primeiras janelas de2022 ficam indisponíveis. Reportar perdas por aquecimento,
cobertura e disponibilidade real de publicação. Avaliação rolling origin de um passo
pode usar observações anteriores do teste apenas depois de observadas, sem ajustar
hiperparâmetros no teste. O treinamento e toda transformação são ajustados somente
no treino; repetir protocolo para500/800m sem escolher o raio por desempenho no teste.

## Dependências e comandos reais

Python3.12 e uv. Após resolução do lock: `uv sync --all-extras --locked`.
Verificar: `uv run python -m src.pipeline check`, `uv run pytest`,
`uv run ruff check .`, `uv run python scripts/check_environment.py --all-extras`.
`download`, `build` e `train` deliberadamente não são comandos disponíveis.
Dependências: pandas/NumPy/DuckDB/PyArrow; GeoPandas/Shapely/PyProj/OSMnx;
SciPy/statsmodels/scikit-learn; Matplotlib/Plotly/Folium; requests/PyYAML/openpyxl.
Extras: ESDA/libpysal; pytest/ruff/pandera/nbformat; ReportLab/pypdf/python-docx.
Nenhuma API paga, token ou banco servidor é necessário nesta entrega.
