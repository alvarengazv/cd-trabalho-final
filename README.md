# Strava × SSP-SP — pré-projeto e piloto

Estudo espacial exploratório de segmentos esportivos e registros criminais próximos em São Paulo. Autores: Élcio Costa Amorim Neto e Guilherme Alvarenga de Azevedo.

## O que apresentar

- `output/pre-projeto-ELCIO-GUILHERME.pdf`: relatório atual. A fonte editável é `reports/pre_projeto.tex`.
- `output/pre-projeto-slides-ELCIO-GUILHERME.pptx`: apresentação atual com 18 slides, com roteiro de aproximadamente **13 min 25 s** nas notas.
- `output/strava_ssp_piloto.html`: MVP interativo, com tentativas, atletas e índice **60%/40%**, dois tipos de local e três raios.

As imagens dos portais e do piloto são capturas reais em `reports/figures`, compartilhadas pelo relatório e pelos slides. Os documentos mostram as fontes e duas vistas do piloto, sem páginas extras para cada combinação de filtros. As imagens globais/noturnas do Strava ainda não foram fornecidas.

As entregas atuais usam os nomes listados acima. Os scripts de reconstrução geram `pre_projeto.pdf` e `pre_projeto_slides.pptx`; se o arquivo estiver bloqueado, usam o sufixo `_revisado`.

## Abrir o mapa

No PowerShell, a partir da raiz deste repositório:

```powershell
.\.venv\Scripts\python.exe -m http.server 8765 --bind 127.0.0.1 --directory output
```

Abra <http://127.0.0.1:8765/strava_ssp_piloto.html>. Mantenha o terminal aberto; Ctrl+C encerra. Se já existir um servidor nessa porta, use o existente ou outra porta. Leaflet e cartografia precisam de internet; as capturas do relatório e slides funcionam offline.

## Explorador de dados (trabalho final)

Aplicação web local que compara crimes (SSP 2022–2026) e uso de segmentos do Strava em grade de 1 km, grade de 500 m ou distritos. Ela traz mapas de crime, Strava, bivariado e perfil por quociente locacional, além de séries mensais, um mapa de calor hora × dia, uma dispersão com Spearman, um ranking e um painel de qualidade dos dados. As decisões de método estão em [`docs/revisao_metodologica.md`](docs/revisao_metodologica.md), e a base bibliográfica em [`reports/Crime e mobilidade ativa em São Paulo.md`](reports/Crime%20e%20mobilidade%20ativa%20em%20S%C3%A3o%20Paulo.md).

Insumos locais necessários (fora do Git; ver `data/README.md` e o manifesto de cada pasta):

| Insumo | Caminho | Origem |
|---|---|---|
| Planilhas SSP 2022–2026 | `data/raw/ssp/SPDadosCriminais_*.xlsx` | SSP-SP, Consultas → Dados criminais |
| Limite municipal IBGE 2022 | `data/interim/geography/sao_paulo_capital_ibge_2022_wgs84.geojson` | recorte de `SP_Municipios_2022.zip` ([docs](docs/municipal_boundary.md)) |
| Grades 500 m e 1 km e distritos | `data/processed/grades_crimes/grade_*m.geojson`, `distritos.geojson` | `scripts.build_crime_grid` e `scripts.build_district_layer` (GeoSampa) |
| Segmentos Strava (API) | `data/processed/strava/segmentos_busca_ampliada_api.csv` | `scripts.collect_strava_segments --export-only` a partir de `data/raw/strava/busca_ampliada.sqlite3`; uma coleta nova exige token e semanas de cota |

O `meta.json` do explorador registra o SHA-256 de cada insumo usado.

```powershell
uv sync --frozen --extra dev --extra analysis
.\.venv\Scripts\python.exe -m scripts.export_ssp_json          # XLSX → JSON por ano (demorado)
.\.venv\Scripts\python.exe -m scripts.build_ssp_table          # JSONs → Parquet de linhas
.\.venv\Scripts\python.exe -m scripts.build_bo_table           # linhas → BOs, grupos, distrito
.\.venv\Scripts\python.exe -m scripts.build_explorer           # agregados + app em output/explorador
.\.venv\Scripts\python.exe -m scripts.analyze_explorer         # análises com IC (docs/analises_exploratorias.md)
.\.venv\Scripts\python.exe -m http.server 8770 --bind 127.0.0.1 --directory output/explorador
```

Abra <http://127.0.0.1:8770/> (Leaflet, D3 e o mapa de fundo vêm da internet). Os agregados em `output/explorador/data` derivam de fontes sem autorização de redistribuição e ficam fora do Git. Nenhum ponto ou BO individual é exportado.

## Ambiente e reconstrução

O ambiente `.venv` existente foi preservado. Para preparar outro ambiente, instale Python 3.12 ou 3.13 e [uv](https://docs.astral.sh/uv/), e execute:

```powershell
uv sync --frozen --extra dev --extra analysis --extra scraper --extra reports
.\.venv\Scripts\python.exe -m scripts.build_strava_pilot
.\.venv\Scripts\python.exe -m pytest -q
```

A construção padrão reutiliza dados locais e **não consulta a API**. Ela precisa do snapshot Strava, do limite municipal e do JSON SSP de 2025 com seu manifesto. Os arquivos reais não entram no Git, portanto um clone sem esses insumos não reconstrói o piloto. A reconstrução substitui o HTML e o JSON derivado do piloto.

## Descobrir IDs e URLs no Strava

1. Abra a busca do Strava no navegador em que está autenticado: <https://www.strava.com/segments/search?filter_type=Run&keywords=Sao+Paulo>.
2. Em DevTools → Sources → Snippets, cole o conteúdo de `src/scraper/coletar_segmentos_sp.js` e execute com Ctrl+Enter.
3. O script pesquisa vários nomes e filtros, guarda progresso em IndexedDB e baixa `segmentos_sao_paulo_busca_ampliada.csv`. Para pausar: `stravaSegmentosSP.pause()`. Para exportar parcial: `stravaSegmentosSP.downloadPartial()`.

A busca ampliada percorre Run/Ride usando os 96 distritos, nomes de vias, parques e segmentos. Aceita somente o campo Local exatamente igual a São Paulo e divide buscas limitadas por categorias e terrenos. Finalizar as buscas não comprova todos os segmentos da cidade. O [tutorial do coletor](src/scraper/README-scraper.md) explica importação, retomada e configuração. A união dos três CSVs originais está em `data/scraped/segmentos_sao_paulo_ids_unicos.csv`: são 5.042 IDs distintos, ordenados, com `id,nome,local,modalidade,link`. Os três originais foram preservados; nenhum segmento foi acrescentado com base apenas no campo city da API. O piloto usa os 21 IDs fornecidos separadamente.

## Coletar os segmentos de teste pela API oficial

Para coletar os IDs de `segmentos_sao_paulo_busca_ampliada.csv` com checkpoint e outro
CSV, siga o [tutorial da coleta ampliada](docs/strava_batch.md). Execute
`.\.venv\Scripts\python.exe -m scripts.collect_strava_segments`; Ctrl+C pausa e o
mesmo comando retoma os pendentes. Essa coleta é independente do piloto abaixo.

O cliente está em `src/ingest/strava_api.py`. O piloto já tem as 21 respostas; este comando é necessário apenas para completar uma coleta ausente. O coletor reutiliza os HTTP 200 existentes, respeita cabeçalhos de cota e interrompe 401/403/429. O token não deve ser salvo em código ou versionado.

```powershell
$credential = Read-Host 'Token Strava' -AsSecureString
$env:STRAVA_ACCESS_TOKEN = [System.Net.NetworkCredential]::new('', $credential).Password
try {
    .\.venv\Scripts\python.exe -m scripts.build_strava_pilot --collect
} finally {
    Remove-Item Env:\STRAVA_ACCESS_TOKEN -ErrorAction SilentlyContinue
}
```

O comando não coleta automaticamente os 5.042 IDs do CSV unificado. A expansão é outra etapa. Para renovar o snapshot, use outro arquivo/data no código e preserve o original. Os limites observados foram 100 leituras/15 min e 1.000/dia, sujeitos aos cabeçalhos efetivos e ao uso compartilhado da aplicação.

## Extrair novamente as planilhas SSP

Os XLSX originais de 2022–2026 (2026 até setembro) ficam em `data/raw/ssp`. As extrações e auditorias ficam juntas em `data/processed/ssp`.

```powershell
.\.venv\Scripts\python.exe -m scripts.export_ssp_json --workers 1
```

Essa extração pode demorar e só é necessária quando o JSON correspondente não está pronto ou quando há uma nova fonte. `--workers 1` reduz o consumo simultâneo de memória. O piloto padrão usa fatos de 2025 do arquivo nominal de 2025; trocar `--year` reconstrói a mesma saída com outro ano e exige novas capturas e revisão dos documentos.

## Compilar o relatório em LaTeX

A fonte é `reports/pre_projeto.tex`; suas figuras estão em `reports/figures`. Não é preciso Python para a compilação. Nesta máquina há um executável portátil Tectonic no ambiente local. Execute:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build_report.ps1
```

O resultado é `output/pre_projeto.pdf`. Para outro computador, obtenha o executável no [projeto oficial Tectonic](https://tectonic-typesetting.github.io/en-US/install.html) e informe seu caminho:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build_report.ps1 -Tectonic 'C:\ferramentas\tectonic.exe'
```

Na primeira compilação, Tectonic baixa os pacotes TeX necessários. A compilação é local. O relatório pode ser aberto no editor LaTeX do Codex; nesta sessão, o compilador integrado falhou na inicialização, e o PDF foi compilado com Tectonic 0.17.0. O script usa a fonte e as figuras do repositório e registra o log em `tmp`.

## Atualizar as capturas e os slides

Para recapturar o mapa, instale o extra `scraper`, tenha Chrome instalado e reconstrua antes o piloto:

```powershell
.\.venv\Scripts\python.exe -m scripts.capture_figures --sources
```

São geradas 18 combinações, a área completa e duas páginas institucionais. O manifesto registra origem, data, hash do HTML e hash das capturas. Não são capturados perfis nem pontos individuais de BO.

Os slides usam Node.js e `@oai/artifact-tool` do runtime do Codex. Nesta máquina:

```powershell
& "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe" scripts/build_slides.mjs
```

Para outra instalação do Codex, configure `CODEX_RUNTIME_DEPS` com a pasta de dependências e `PRESENTATIONS_SKILL_DIR` com a skill Presentations instalada. O script exporta, valida e renderiza o PPTX, mantendo a saída estável em `output`. A reconstrução dos slides utiliza as figuras existentes; não chama Strava nem SSP. A abertura do arquivo no PowerPoint permite editar textos, tabela, cores e notas.

## Estrutura essencial

| Área | Responsabilidade |
|---|---|
| `src` e `scripts` | API, descoberta de URLs, extração SSP, atribuição espacial, mapa e entregas |
| `tests` | Casos controlados da extração e do piloto |
| `data` | Brutos preservados, extrações, geografia, snapshots e manifestos locais |
| `reports` | LaTeX e imagens compartilhadas |
| `docs` | Protocolo metodológico e proveniência do limite municipal |
| `output` | PDF, PPTX e HTML para demonstrar |
| `historico` | Material anterior e backup, preservados localmente |

Documentação detalhada: [protocolo](docs/strava_ssp_protocol.md) e [limite municipal](docs/municipal_boundary.md).

## Histórico preservado e limites

O projeto foi centralizado nesta pasta em 30/09/2026. As fontes, os documentos e o piloto mais recentes permanecem nos diretórios de trabalho. O material da antiga pasta `runners-crime-relationship_historico_20260927` foi reunido em `historico`, junto com `runners-crime-relationship_backup_preprojeto_20260927.zip`. Os 342 arquivos transferidos e o ZIP foram conferidos por SHA-256. `.git`, `.venv`, `.agents`, os dados brutos e os três CSVs originais foram preservados. O histórico permanece local e não entra no Git; os scripts recriam seus temporários quando executados.

O snapshot de 2026 não mede exposição mensal de 2025; o índice não é quantidade de pessoas nem taxa criminal. BO é uma chave candidata e o CRS SSP ainda exige confirmação. Modelos são propostas, sem treinamento nesta entrega. CET permanece fora do fluxo ativo e Metrô é apenas alternativa. O material permanece local, com condições de redistribuição das fontes ainda a verificar.
