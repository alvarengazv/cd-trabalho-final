# Coleta local de segmentos do Strava

## CSV de IDs disponível: coleta autenticada em lote

Em 26/09/2026 foi fornecido `data/scraped/segmentos_sao_paulo.csv`, com 5.036
IDs únicos (4.282 Run e 754 Ride). Use o novo
[guia da aba já autenticada no Chrome](../src/scraper/README-chrome-logado.md)
para coletar detalhes e leaderboard a partir desse CSV. O fluxo abaixo continua
disponível como alternativa por captura no navegador e registro do diagnóstico anterior.

O coletor está preparado para extrair dados públicos acessíveis e importar uma
captura feita na aba autenticada do próprio usuário. **A coleta autenticada ainda
não foi executada nem seu schema real foi confirmado neste ambiente.** O programa
preserva falhas e campos ausentes; não produz contadores fictícios.

O [protocolo](strava_ssp_protocol.md) explica a amostra de segmentos, a diferença
entre contadores acumulados e a janela criminal 2022–2025, além dos critérios
espaciais. O [dicionário](data_dictionary.md) descreve os arquivos de saída.

## Estado efetivamente verificado

No diagnóstico de 24/09/2026, aproximadamente 01:14 UTC
(23/09/2026, aproximadamente 22:14 em São Paulo):

| Recurso | Resposta observada | Consequência |
|---|---|---|
| Mapa público RunLike | HTTP 200; nenhum link `/segments/{id}` encontrado no HTML recebido | Não houve descoberta de IDs pelo HTML estático |
| Segmento `8993656` | HTTP 200; “Pq. Ibirapuera (Volta Completa)”, tipo Run e rótulo São Paulo | Faltaram `location`, `totalAthletes`, `totalEfforts` e `measurements`; extração incompleta |
| Leaderboard desse segmento, página 1 | Redirecionamento para `https://www.strava.com/login`, com HTML e HTTP 200 final | Autenticação exigida; nenhuma página válida do ranking foi coletada |
| Automação do navegador neste ambiente | Inicialização CUA e sky falhou com erro Windows 1260 | Não foi possível usar a sessão autenticada pela automação |

A evidência está em
`data/processed/strava/2026-09-24T011431.805553_0000/collection_report.json`
e nas respostas/proveniências em
`data/raw/strava/2026-09-24T011431.805553_0000/`.
O relatório indica `partial_or_blocked` e zero segmentos geograficamente
validados. HTTP 200, isoladamente, não comprova recebimento dos dados.

A URL do mapa centrado na região da Faria Lima enviada pelo usuário descreve um
enquadramento do mapa. Ela não identifica o segmento exibido no cartão. O ID vem
do destino **Ver segmento**, no formato `https://www.strava.com/segments/123456`.
O ID `8993656` foi usado no diagnóstico acima; não é apresentado como o segmento
da imagem da Faria Lima.

## Preparação no projeto

Executar os comandos PowerShell a partir da raiz do projeto:

```powershell
Set-Location -LiteralPath 'E:\geral\Ciencia de Dados\runners-crime-relationship'
& '.venv/Scripts/python.exe' scripts/collect_strava.py --help
```

A CLI não carrega `.env` e não exige token ou cookie. A captura pelo navegador
usa a sessão que o usuário já tem no Strava; não lê nem exporta cookies, senhas ou
tokens. Os arquivos capturados ficam locais.

## Captura pela aba autenticada

1. Abrir no navegador em que o usuário já está autenticado o
   [mapa RunLike](https://www.strava.com/maps/global-heatmap/segments/night-heatmap?sport=RunLike)
   ou a URL de enquadramento da Faria Lima. Confirmar que o mapa e os cartões de
   segmentos estão acessíveis.
2. Abrir as ferramentas do desenvolvedor e selecionar o console dessa aba.
3. Ler [strava_browser_capture.js](../scripts/strava_browser_capture.js) e executar
   seu conteúdo integral no console. O script instala
   `window.stravaResearchCapture`, observa links de segmentos presentes no DOM e
   faz requisições apenas ao próprio Strava com a sessão já aberta.
4. Navegar pelo mapa e clicar nos segmentos desejados, deixando aparecer o cartão
   **Ver segmento**. Manter a aba do mapa aberta: recarregar ou navegar para outra
   página elimina a memória da captura. Registrar as regiões percorridas e o
   esforço de busca para descrever a amostra.
5. Conferir os IDs observados:

```javascript
stravaResearchCapture.ids()
```

Se um link de **Ver segmento** foi copiado e não apareceu automaticamente, adicioná-lo
explicitamente. No exemplo abaixo, substituir a URL pela que foi realmente copiada;
não usar um ID inventado ou inferido das coordenadas do mapa.

```javascript
stravaResearchCapture.add("https://www.strava.com/segments/ID_REAL_OBSERVADO")
```

O método só aceita um caminho `/segments/` seguido de dígitos no próprio domínio
do Strava. Uma URL de mapa não é aceita como segmento.

6. Depois da seleção, iniciar a extração:

```javascript
await stravaResearchCapture.exportAll()
```

O script consulta os detalhes de cada ID e o leaderboard com
`filter_type=all&gender=overall`. A primeira resposta fornece `totalCount`;
as páginas esperadas seguem `ceil(totalCount / 25)`, mantendo a primeira
consulta mesmo se o total declarado for zero. As respostas de cada página ficam
no arquivo de captura para validação posterior pelo Python. As requisições são
sequenciais, com uma pausa entre elas.

Ao final, o navegador baixa `strava_capture_<instante>.json`. O resultado pode ser
parcial e conter erros. Receber todas as páginas declaradas não prova que todos
os atletas do segmento estejam públicos, nem fornece todas as tentativas
históricas. O script também pode precisar de ajuste se a página autenticada
usar um JSON diferente daquele esperado.

Para interromper novas requisições:

```javascript
stravaResearchCapture.stop()
```

A requisição que já estiver em andamento pode terminar; o arquivo parcial é
preservado quando a exportação encerra. Para parar apenas a observação de novos
links:

```javascript
stravaResearchCapture.disconnect()
```

Login exigido, HTTP sem sucesso ou resposta incompatível devem permanecer como
falha, sem insistência para contornar o acesso. Não é necessário compartilhar a
sessão ou copiar cookies. Manter o JSON individual fora de Git e de publicações.

## Importação e validação pelo Python

Primeiro definir o caminho real do arquivo baixado. A linha abaixo é um modelo:
substituir o nome pela captura que de fato existe.

```powershell
$stravaCaptureFile = 'C:\Users\alvarengazv\Downloads\strava_capture_SUBSTITUIR_PELO_ARQUIVO_REAL.json'
& '.venv/Scripts/python.exe' scripts/collect_strava.py --browser-export $stravaCaptureFile
```

Pontos com latitude/longitude explicitamente rotuladas podem ser reconhecidos
pelo parser. Para `location` com pares sem rótulos, o coletor exige a ordem
confirmada da resposta. **Não escolher `latlon` ou `lonlat` por tentativa até o
mapa parecer correto.** Verificar a representação na fonte e a geometria de um
segmento conhecido; os intervalos de latitude e longitude de São Paulo permitem
ambas as ordens numericamente e, sozinhos, não resolvem a ambiguidade.

Depois de confirmar que os pares da resposta são `[latitude, longitude]`, usar:

```powershell
& '.venv/Scripts/python.exe' scripts/collect_strava.py --browser-export $stravaCaptureFile --coordinate-order latlon
```

Se a confirmação mostrar `[longitude, latitude]`, usar `--coordinate-order lonlat`.
A saída GeoJSON será sempre `[longitude, latitude]` em WGS84.

O nome do array de linhas do leaderboard ainda depende da resposta autenticada
real. O parser tenta reconhecer um único array entre os nomes implementados. Se
houver ambiguidade ou outro nome, usar `--leaderboard-entries-key` com a **chave
real do array na raiz do JSON**. Não supor que se chama `entries`. O exemplo
seguinte só se aplica quando `entries` tiver sido confirmado:

```powershell
& '.venv/Scripts/python.exe' scripts/collect_strava.py --browser-export $stravaCaptureFile --coordinate-order latlon --leaderboard-entries-key entries
```

Se o array estiver aninhado de forma não suportada, será necessário ajustar o
parser e seus testes a partir da resposta real. A chave configurada não transforma
uma página HTML de login em JSON.

## Recorte de São Paulo capital

A malha municipal original do IBGE de 2022 foi obtida e validada. O arquivo está em
`data/interim/geography/sao_paulo_capital_ibge_2022_wgs84.geojson`, com seleção
exclusiva de São Paulo (3550308), convertido de EPSG:4674 para EPSG:4326 sem
simplificação adicional. É um limite estatístico aproximado, não demarcação
cadastral. Veja [proveniência e limites](municipal_boundary.md). Sem passar o arquivo,
o segmento pode ser extraído, mas fica com
`municipality_validation: pending_official_boundary`. O rótulo São Paulo e a
caixa do mapa não substituem o limite.

Quando houver um arquivo GeoJSON auditado, contendo **somente o limite de São Paulo
capital**, em **WGS84/EPSG:4326**, registrar sua fonte, data, versão e licença e
passá-lo em `--municipality-geojson`:

```powershell
$stravaMunicipalBoundary = 'data/interim/geography/sao_paulo_capital_ibge_2022_wgs84.geojson'
& '.venv/Scripts/python.exe' scripts/collect_strava.py --browser-export $stravaCaptureFile --coordinate-order latlon --municipality-geojson $stravaMunicipalBoundary
```

Esse comando também pressupõe que `latlon` já foi confirmado. O coletor registra
o hash do limite e verifica a linha inteira. Uma coleção contendo outros
municípios ampliaria indevidamente o recorte, portanto não passar um arquivo
estadual inteiro. Segmentos que cruzam a fronteira ficam sinalizados; os
contadores do segmento inteiro não podem ser repartidos automaticamente.

`segments_sao_paulo.geojson` só é gerado quando houver segmentos com esporte a pé
verificado e linha inteira coberta pelo limite fornecido. Ele pode ser carregado
em uma ferramenta de mapas com fundo OpenStreetMap; não é gerado mapa de crimes
individuais nesta etapa. Medidas de distância posteriores usarão EPSG:31983,
conforme o protocolo.

## Arquivos e interpretação do resultado

Cada execução cria um novo snapshot:

| Caminho | Conteúdo |
|---|---|
| `data/raw/strava/<snapshot>/` | Respostas HTTP e proveniências, ou cópia da captura importada |
| `data/processed/strava/<snapshot>/segment_<id>.json` | Dados do segmento quando os campos centrais foram validados |
| `data/processed/strava/<snapshot>/leaderboard_<id>.json` | Linhas do ranking apenas quando a paginação foi validada |
| `data/processed/strava/<snapshot>/collection_report.json` | Sucessos, falhas, IDs tentados e elegibilidade municipal |
| `data/processed/strava/<snapshot>/segments_sao_paulo.geojson` | Apenas segmentos espacialmente elegíveis; pode não existir |

Ler o relatório mesmo quando a CLI terminar sem erro. Estados de conclusão
referem-se apenas aos IDs fornecidos/observados e às páginas declaradas, nunca
a todos os segmentos de São Paulo. Validar separadamente completude do JSON,
esporte, município, ordem das coordenadas e paginação.

`--max-pages` é uma proteção de quantidade: quando o total necessário supera o
limite, a paginação não é marcada como completa. `--data-dir` troca a raiz das
saídas. `--map-html` importa HTML local para descoberta de links, sem criar
autenticação. `--segment-id` é repetível e só deve receber IDs reais observados.

A chamada pública usada no diagnóstico pode ser reproduzida assim, mas a sessão
pública já retornou os bloqueios descritos acima:

```powershell
& '.venv/Scripts/python.exe' scripts/collect_strava.py --segment-id 8993656
```

Uma nova falha de acesso não deve virar zero. Os testes do parser usam casos
controlados; eles não certificam o schema autenticado vivo nem a cobertura
histórica dos contadores.