# Documentação do projeto

Guia do que existe nesta pasta e nas pastas vizinhas, na ordem sugerida de leitura.

## Etapa atual: fundamentação, revisão e exploração (nov/2026)

| Documento | O que é |
|---|---|
| [`analises_exploratorias.md`](analises_exploratorias.md) | Resultados: concentração do crime, associação crime × Strava com intervalos de confiança por bootstrap espacial, controles de centralidade, horários e tendências. Base para o artigo. |
| [`revisao_metodologica.md`](revisao_metodologica.md) | Revisão geral do fluxo anterior: o que estava incoerente, o que mudou, o que foi mantido e por quê (18 decisões). |
| [`../reports/Crime e mobilidade ativa em São Paulo.md`](../reports/Crime%20e%20mobilidade%20ativa%20em%20S%C3%A3o%20Paulo.md) | Dossiê de pesquisa: crime em SP 2019–2026, teoria (olhos na rua, geradores de crime, população ambiente), validade dos dados SSP e Strava, recomendações de método e fontes prioritárias. |
| [`../research_notes/Crime e mobilidade ativa em São Paulo/`](../research_notes/Crime%20e%20mobilidade%20ativa%20em%20S%C3%A3o%20Paulo/) | Notas de pesquisa por tema, incluindo a tabela oficial da SSP para a capital (`ssp_oficial_capital.md`) e o perfil dos dados do projeto (`dados_do_projeto.md`). |
| [`avaliacoes/`](avaliacoes/) | Três rodadas de avaliação independente (fontes, método, aplicação), com notas, problemas e o registro das correções. |

## Aplicação exploratória

O código fica em `src/viz/explorador/` e os dados são gerados por `scripts/build_explorer.py`; o passo a passo está no [README principal](../README.md#explorador-de-dados-trabalho-final). A aba "Como ler" da própria aplicação explica cada medida.

## Fluxo de dados (código)

| Etapa | Script | Módulo |
|---|---|---|
| XLSX SSP → JSON por ano | `scripts/export_ssp_json.py` | `src/ingest/ssp.py` |
| JSON → tabela de linhas (Parquet) | `scripts/build_ssp_table.py` | `src/ingest/ssp_table.py` |
| Linhas → BOs, grupos, distrito | `scripts/build_bo_table.py` | `src/analysis/taxonomy.py`, `src/analysis/bo.py` |
| Strava + BOs → agregados da aplicação | `scripts/build_explorer.py` | `src/analysis/strava.py` |
| Análises com IC | `scripts/analyze_explorer.py` | `src/analysis/stats.py` |
| Confronto com a estatística oficial SSP | `scripts/validate_ssp_oficial.py` | — |

## Etapa anterior (pré-projeto)

[`strava_ssp_protocol.md`](strava_ssp_protocol.md), [`introducao_problematizacao.md`](introducao_problematizacao.md), [`municipal_boundary.md`](municipal_boundary.md), [`strava_batch.md`](strava_batch.md) e [`strava_explore_cells.md`](strava_explore_cells.md) documentam o piloto e as coletas. Onde divergirem da revisão de novembro, vale a [revisão metodológica](revisao_metodologica.md).
