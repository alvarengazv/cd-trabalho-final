# Extração SSP-SP e estado da coleta Strava

## Resultado SSP

Exportação local dos quatro arquivos fornecidos, com seleção pelo município do fato.
São contagens de linhas originais, sem deduplicação analítica ou filtragem de categorias.
O ano abaixo identifica o arquivo, não garante o ano da ocorrência.

| Arquivo | Linhas lidas | Linhas da capital | Coordenadas plausíveis no envelope | Ausentes/incompletas |
|---|---:|---:|---:|---:|
| 2022 | 1.197.973 | 487.152 | 386.137 | 56.783 |
| 2023 | 1.241.911 | 501.552 | 403.017 | 59.836 |
| 2024 | 1.191.814 | 476.988 | 382.447 | 56.354 |
| 2025 | 1.161.132 | 468.052 | 375.795 | 39.439 |

Coordenadas plausíveis no envelope não são certificação pelo limite municipal.
Coordenadas ausentes, inválidas e fora desse envelope permanecem nos JSONs com sinalização.

## Arquivos e verificação

- Dados: `data/processed/ssp/ssp_capital_2022.json` a `ssp_capital_2025.json`.
- Manifestos: arquivos adjacentes `.manifest.json`, com origem, SHA-256 e qualidade.
- Auditorias detalhadas: `reports/ssp_extraction_<ano>.json`.
- Conferência independente: `reports/ssp_output_verification.json`.
- Originais preservados: `data/raw/ssp/SPDadosCriminais_<ano>.xlsx`.

Todos os registros JSON foram relidos em fluxo, com verificação de estrutura, campos,
identidade da linha, fechamento, contagens, hashes de saída e hashes dos originais.
O leitor OOXML também foi confrontado com openpyxl em 234.234 células das primeiras
1.001 linhas de cada uma das oito abas: zero divergências nessa amostra.

As fórmulas da fonte não foram executadas. Seus valores salvos foram preservados,
com fórmula original e cache não verificado explicitamente sinalizados.

## Qualidade que afeta uso posterior

- **2022:** fato entre 0202-01-28 e 2023-01-20; 9.375 linhas com fato fora do ano nominal; 0 repetições exatas preservadas; 0 linhas da capital com fórmulas sinalizadas.
- **2023:** fato entre 2003-02-04 e 2024-01-03; 8.479 linhas com fato fora do ano nominal; 0 repetições exatas preservadas; 420 linhas da capital com fórmulas sinalizadas.
- **2024:** fato entre 2004-02-01 e 2024-12-31; 8.781 linhas com fato fora do ano nominal; 5 repetições exatas preservadas; 0 linhas da capital com fórmulas sinalizadas.
- **2025:** fato entre 2005-01-01 e 2026-01-03; 8.726 linhas com fato fora do ano nominal; 2 repetições exatas preservadas; 0 linhas da capital com fórmulas sinalizadas.

O ano 0202 observado no arquivo de 2022 é uma anomalia da fonte e foi preservado,
com sinalização de ano divergente; não representa cobertura histórica válida.
O campo DESCR_TIPOLOCAL não está presente nos arquivos 2022–2024; o subtipo
disponível foi preservado. Em 2025, o tipo está ausente em uma linha da capital.

A chave candidata de BO não certifica ocorrência única. A deduplicação entre anos,
a taxonomia analítica, a cobertura completa e o cruzamento espacial continuam pendentes.
Tipo de local, subtipo, RUBRICA, NATUREZA_APURADA e DESCR_CONDUTA permanecem como
fornecidos; campos inexistentes não foram preenchidos por inferência.

## Strava

Coletor e captura no navegador preparados. A execução autenticada permanece pendente:
o HTML público de /segments/8993656 não contém geometria, distância ou contadores,
e a página 1 do leaderboard redireciona para login. O navegador automatizado falhou
ao iniciar com erro Windows 1260. Nenhum ranking de pessoas foi extraído nesta execução.
Veja `docs/strava_collection_guide.md` para capturar no navegador já autenticado.
O limite municipal original IBGE 2022 está disponível em `data/interim/geography/`.

## Ambiente e checks

Python 3.12.14, Windows-11-10.0.26200-SP0, ambiente `.venv` do projeto.
83 testes passaram; Ruff dos arquivos de implementação alterados passou;
`src.pipeline check` e a verificação sintática do JavaScript passaram.
Ruff global detectou problemas preexistentes nos builders acadêmicos antigos,
que não foram modificados. Não houve modelo, cruzamento ou conclusão crime–Strava.

Os dados individuais permanecem locais e ignorados pelo Git.
