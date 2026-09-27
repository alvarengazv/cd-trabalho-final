# Coleta na aba do Chrome em que você já está logado

O Chrome abre um perfil separado ao ser controlado pelo Playwright. Para usar **a
sua sessão já aberta**, execute
[coletar_detalhes_chrome.js](coletar_detalhes_chrome.js) como uma Snippet do DevTools
na própria aba `www.strava.com`. A snippet usa apenas requisições ao Strava com a
sessão dessa aba; não pede, lê nem exporta senha, cookies ou token.

## Passo a passo

1. No **Chrome habitual**, abra <https://www.strava.com/segments/search> e confirme
   que está logado.
2. Pressione F12, abra **Sources / Fontes → Snippets / Trechos → New snippet**.
3. Abra `src/scraper/coletar_detalhes_chrome.js` no projeto, copie todo o conteúdo,
   cole na snippet e execute com **Ctrl+Enter**. Aparecerá o painel **Coleta Strava
   pelo CSV** no canto superior direito da aba.
4. Clique em **1. Selecionar CSV** e escolha
   `E:\geral\Ciencia de Dados\runners-crime-relationship\data\scraped\segmentos_sao_paulo.csv`.
5. Clique em **2. Selecionar pasta data** e escolha
   `E:\geral\Ciencia de Dados\runners-crime-relationship\data`. O Chrome
   solicitará permissão para gravar nessa pasta; sem ela, não consegue salvar ou
   retomar a coleta. Escolha somente essa pasta do projeto.
6. Clique em **3. Testar 1**. Quando o painel mostrar 1 concluído, confira
   `data/processed/strava_chrome/<lote>/collection_report.json` e
   `segment_<id>.json`. O nome do lote usa o início do SHA-256 do CSV e o filtro
   de esporte.
7. Clique em **4. Continuar todos**. Deixe a aba e o computador ativos. A coleta
   pode demorar muitas horas ou dias, conforme a quantidade de páginas.

O padrão inclui esportes a pé. Marque **Incluir ciclismo (Ride)** se também quiser
os 754 IDs de ciclismo do CSV. O lote de ciclismo é separado do lote a pé. A
pesquisa textual do CSV não comprova cobertura censitária de todos os segmentos
no município.

## Resultados e retomada

A pasta escolhida receberá:

- `raw/strava_chrome/<lote>/input.csv`: cópia do CSV;
- `raw/strava_chrome/<lote>/<id>/<tentativa>/`: HTML do segmento na tentativa
  inicial, páginas recebidas do leaderboard e proveniência com SHA-256. Tentativas
  retomadas têm `resume_from.json`, que aponta para a tentativa anterior;
- `processed/strava_chrome/<lote>/segment_<id>.json`: campos solicitados,
  resposta completa do segmento, todas as pessoas e campos retornados pelo
  leaderboard, com `totalCount` e validação da paginação;
- `processed/strava_chrome/<lote>/collection_report.json`: IDs concluídos,
  pendentes, erro da tentativa e `in_progress` com a próxima página;
- `processed/strava_chrome/<lote>/checkpoint_<id>.json`: última página válida,
  próxima página e lista das tentativas que contêm as respostas brutas.

Use **Pausar** para interromper antes da próxima requisição. Depois, na mesma
aba, clique novamente **Continuar todos**. Se fechar/recarregar a aba, execute a
versão atual da snippet outra vez, escolha **o mesmo CSV e a mesma pasta data**,
mantenha a mesma opção **Incluir ciclismo (Ride)** e continue. Segmentos concluídos
são pulados. Se um segmento parou no meio, as páginas brutas com status 200,
URL e SHA-256 válidos são relidas em ordem; a próxima requisição começa na
primeira página ausente. Uma resposta HTTP 429 também fica salva, mas não conta
como página concluída. As respostas antigas permanecem intactas; o arquivo
final registra todas as tentativas usadas em `raw_attempts`. Como o ranking
pode mudar entre as tentativas, confira `total_count_changes`, `short_pages` e
`duplicate_known_athletes` antes de usar as entradas em uma análise.

O programa para no primeiro HTTP 401/403/429, login ou resposta inesperada.
Páginas com menos de 25 linhas são registradas em `short_pages` e a coleta
continua. Se uma página vier vazia antes do total declarado, repetir uma página
anterior ou for recusada com HTTP 400/404/416 depois da página 1, o segmento
fica em `limited`, com `pagination_complete=false`, e a coleta segue aos próximos
IDs. Os registros recebidos são preservados. O relatório distingue `completed`,
`limited` e `remaining`; `pages_fetched_with_inconsistencies` indica que todas as páginas calculadas
foram requisitadas, mas houve lacunas, variação de `totalCount` ou IDs repetidos.
O arquivo de cada segmento guarda `total_count_changes`, `short_pages`,
`duplicate_known_athletes` e `row_count_matches_declared`.
Nenhum desses estados significa que todas as tentativas históricas ficaram
acessíveis. Em caso de 429, respeite o limite informado pelo site antes de retomar.

As coordenadas ficam **como o Strava as devolveu**. A ordem de pares em `location`
não é inferida. Os contadores `totalAthletes` e `totalEfforts` são acumulados no
instante de coleta, sem correspondência mensal direta com os dados SSP 2022–2025.
Dados de atletas e ocorrências devem permanecer locais em `data`, ignorado pelo
Git; não publique a pasta nem compartilhe o relatório junto com microdados.

A seleção de arquivo/pasta é feita pela
[API de arquivos do Chrome](https://developer.chrome.com/docs/capabilities/browser-fs-access).
O Chrome exige uma ação sua para autorizar a pasta. A
[restrição do Chrome ao perfil padrão](https://developer.chrome.com/blog/remote-debugging-port)
impede que uma automação assuma a sessão normal já aberta por depuração remota;
por isso o código roda nessa aba, após você executar a snippet.

**Verificação local:** testes no Chrome com respostas e arquivos simulados
confirmaram a retomada da primeira página ausente após HTTP 429 sem repetir as
páginas anteriores. Não houve login nem consulta real ao Strava nessa verificação.

## Se o teste de 862574 parou com “objeto JSON ... (0)”

A resposta autenticada desse ID foi inspecionada em 26/09/2026. No HTML salvo,
`segmentId`, `metadata`, `measurements`, `totalAthletes` e `totalEfforts` estão em
`__NEXT_DATA__.props.pageProps`; a geometria está em `streams.location`. A snippet
foi corrigida para essa estrutura. O ranking inicial usa a chave `leaderboard`.

1. Recarregue **a aba autenticada** do Strava; isso remove a versão antiga da
   snippet instalada na memória da página.
2. Abra a Snippet no DevTools e substitua seu conteúdo pela versão atual de
   `src/scraper/coletar_detalhes_chrome.js`; execute com Ctrl+Enter.
3. Escolha **o mesmo CSV e a mesma pasta `data`**. Clique em **Testar 1**. A
   tentativa anterior permanece em `raw`; esse ID será reconsultado em outra
   pasta de tentativa.
4. Se o relatório indicar 1 concluído, clique em **Continuar todos**.

A correção foi verificada com o HTML real salvo do segmento 862574 e ranking
sintético de 74 entradas. Isso confirmou a leitura do segmento, mas o endpoint
de leaderboard autenticado ainda precisa ser conferido no piloto da sua aba.

## Se a página 20 de 685414 retornou 24 em vez de 25

Na resposta salva em 26/09/2026, as páginas 1–19 tinham 25 linhas; a página 20
trazia 24 linhas, sem repetição de atleta nas 20 páginas. O `totalCount` permaneceu
9.731 e não havia outro cursor de paginação. Isso, por si só, não prova o fim do
ranking. A versão atual não para nessa página: registra a lacuna e consulta a
página 21. Se a fonte mostrar um limite antes das 390 páginas calculadas, a
extração desse segmento será marcada parcial, sem inventar linhas ausentes.

Para atualizar, **recarregue a aba do Strava**, substitua o conteúdo da Snippet
pela versão atual do arquivo JS e execute novamente. Selecione o mesmo CSV e a
mesma pasta `data`; marque **Incluir ciclismo (Ride)** para continuar o lote
`csv_11436bc36e3af8fc_todos`. Depois clique **Testar 1**. A tentativa anterior
continua em `data/raw`. Com a versão atual, uma tentativa nova reutiliza as
páginas válidas da tentativa mais recente e começa na primeira página ausente.

## Se `totalCount` mudou na página 58 de 685414

Na tentativa autenticada de 26/09/2026, `totalCount` era 9.731 nas páginas 1–57
e 9.730 na página 58. As 1.447 entradas recebidas tinham IDs de atleta
distintos. A versão atual usa o primeiro total como referência, aumenta a
quantidade de páginas se observar um total maior, e registra toda mudança em
`total_count_changes`. Ela não para apenas por uma variação do total. Se houver
IDs repetidos em páginas posteriores, preserva as linhas e registra a contagem;
`athlete_identity_verified` fica falso. Isso descreve um ranking mutável, sem
representar um instante único.

Para retomar, recarregue a aba Strava, substitua a Snippet pela versão atual,
selecione o mesmo CSV e a mesma pasta `data`, marque **Incluir ciclismo (Ride)** e
clique **Testar 1**. O segmento continua após a última página válida da tentativa
mais recente; as tentativas antigas permanecem preservadas. Com 9.731 pessoas declaradas e pausa
mínima de 2 segundos, as 390 páginas previstas exigem ao menos cerca de 13
minutos, caso o site as disponibilize todas.

## Se houve HTTP 429 na página 146 de 685414

Na tentativa de 26/09/2026, o HTML e as páginas 1–145 foram conferidos por
status HTTP 200 e SHA-256. A página 146 recebeu HTTP 429 e ficou salva como
resposta recusada. O relatório antigo mostra `0 concluídos` porque o segmento
inteiro ainda não terminou; isso não significa perda das 145 páginas.

Depois que o limite do Strava permitir novas requisições, recarregue a aba
autenticada, substitua a Snippet pela versão atual do JS e execute com Ctrl+Enter.
Selecione novamente `segmentos_sao_paulo.csv`, a **mesma pasta `data`** e marque
**Incluir ciclismo (Ride)** para o lote `csv_11436bc36e3af8fc_todos`. Clique em
**Testar 1**. O painel deve indicar 145 páginas salvas e fazer a primeira nova
requisição na página 146. O checkpoint aparecerá em
`data/processed/strava_chrome/csv_11436bc36e3af8fc_todos/checkpoint_685414.json`.
Se o site ainda responder 429, a coleta para novamente sem apagar as páginas.
