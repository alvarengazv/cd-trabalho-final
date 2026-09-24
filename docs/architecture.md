# Arquitetura ativa: extração Strava × SSP

O fluxo ativo prepara dados de segmentos do Strava e das planilhas SSP entregues
pelo usuário. A especificação metodológica está em
[strava_ssp_protocol.md](strava_ssp_protocol.md), e o contrato de variáveis em
[data_dictionary.md](data_dictionary.md). O desenho do Metrô foi preservado em
`docs/archive/metro_initial/` e `configs/archive/metro_initial/`.

## Camadas e responsabilidades

| Camada | Conteúdo e limite |
|---|---|
| `data/raw/ssp` | Cópias imutáveis das planilhas fornecidas e proveniência |
| `data/raw/strava` | HTML/JSON realmente obtidos, datados e rastreáveis; erros não são respostas válidas |
| `data/interim/geography` | Limite de São Paulo IBGE 2022 em WGS84, com manifesto e validação |
| `data/processed/ssp` e `data/processed/strava` | JSONs exportados e normalizados, manifestos e relatório de coleta; não equivalem a base analítica integrada |
| `src/ingest/ssp.py` | Exportação das planilhas por `export_ssp_workbook` |
| `src/ingest/strava.py` | Descoberta de IDs, parsing do segmento e paginação do leaderboard |
| `scripts/export_ssp_json.py` | CLI da extração SSP; consultar `--help` para argumentos efetivos |
| `scripts/collect_strava.py` | CLI de coleta/parsing Strava; consultar `--help` para argumentos efetivos |
| `src/pipeline.py` | Inventário real de arquivos e validação estrutural do protocolo |
| `src/clean`, `src/geo`, `src/features` | Contratos legados; limpeza analítica, atribuição a linhas e base integrada ainda pendentes |
| `src/analysis`, `src/models`, `src/viz` | Etapas futuras; extração não produz associação, previsão ou resultado empírico |
| `notebooks` | Seis roteiros históricos do Metrô, sem células executadas |

Datas de coleta, hashes, caminho de origem e logs devem permitir reproduzir a
exportação. Arquivos já preservados não são sobrescritos; novas respostas do site
correspondem a novos snapshots. A presença de um arquivo local não comprova
cobertura nem sucesso da aquisição. Examinar manifestos e auditorias de cada
extração para conhecer seu resultado.

## Decisões que precedem integração e análise

- Confirmar cobertura, unidade das linhas e datas das planilhas SSP; manter todas
  as categorias brutas e distinguir linhas de ocorrências.
- Quantificar a amostra descoberta no mapa e os limites de acesso às respostas
  Strava. Leaderboard não fornece todo o histórico de tentativas.
- Validar geometrias, limite municipal e trechos que cruzam a fronteira; o rótulo
  da cidade e uma caixa envolvente servem apenas como triagem.
- Escolher raios para linhas com justificativa; projetar em EPSG:31983 e atribuir
  cada ocorrência uma única vez por cenário à linha elegível mais próxima.
- Definir suporte espacial e população observada antes de interpretar contadores,
  com efeitos de sobreposição, comprimento, idade e seleção de segmentos.
- Tratar os contadores all-time como snapshot. Eles não podem reconstruir exposição
  mensal de 2022–2025 nem sustentar a previsão histórica do protocolo anterior.

`configs/pipeline.yml` habilita a preparação/extração e mantém análise, junção
espacial e previsão desabilitadas. A taxonomia histórica em
`configs/crime_taxonomy.yml` não filtra a exportação atual. Qualquer classificação
analítica depende da auditoria das categorias observadas.

## Verificação e execução

Ambiente previsto: Python 3.12 e dependências de `pyproject.toml`/`uv.lock`.
A instalação local efetivamente utilizada e os resultados dos testes devem ser
informados a cada execução; a lista de dependências não demonstra instalação.

```powershell
uv run python -m src.pipeline status
uv run python -m src.pipeline check
uv run python scripts/export_ssp_json.py --help
uv run python scripts/collect_strava.py --help
uv run pytest
uv run ruff check .
```

`status` inspeciona arquivos reais de `raw`, `interim` e `processed`; não usa
a antiga constante “nenhum dado coletado”. `check` verifica estrutura e bloqueios
metodológicos, sem certificar os dados. `download`, `build` e `train` continuam
fora da CLI geral. Testes de parsing e extração devem usar casos controlados; os
módulos analíticos ausentes continuam levantando `PipelineNotImplementedError`.

Os dados individuais e originais ficam locais e excluídos de Git. Versões públicas
devem conter apenas resultados agregados revisados, documentação e código.