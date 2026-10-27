# Coleta ampliada pela API Strava

## Execução automática configurada

A automação do chat `Retomar coleta Strava` executa `scripts.strava_automatic` a cada
15 minutos. Esse lançador respeita a pausa persistida, inclusive a diária, e protege
as credenciais locais em `data/local/strava_credentials.dpapi` com Windows DPAPI.
O arquivo é vinculado ao usuário Windows e nunca deve ser publicado. Os tokens
rotativos são substituídos atomicamente após renovação OAuth; Client ID, segredo e
tokens não entram no CSV nem no banco de respostas. A renovação é solicitada após
401 ou antes do vencimento conhecido. Falha OAuth permanente bloqueia novas
renovações até intervenção. O Chrome não é necessário. A automação precisa do
computador e do Codex disponíveis; não é um serviço instalado no Windows.

O teste local de proteção/desproteção DPAPI passou em Python 3.12.14 no Windows;
a renovação real só será verificada quando o token precisar ser renovado.

## Execução manual alternativa

Na raiz do projeto, Windows/PowerShell, usando o ambiente `.venv` existente.
A coleta não foi iniciada na preparação do código. Nenhuma credencial fica no código.

Comando recomendado nesta máquina (o lançador contorna o executável quebrado da
`.venv` usando Python 3.12 do Codex e os pacotes já existentes):

```powershell
powershell -ExecutionPolicy Bypass -File scripts/collect_strava_segments.ps1
```

Ele solicita o token sem exibi-lo. Aceita `-MaxRequests 20` e `-ExportOnly`.
O bloco abaixo é alternativa para instalações com `.venv` funcional.

```powershell
$credential = Read-Host 'Token de acesso Strava' -AsSecureString
$env:STRAVA_ACCESS_TOKEN = [System.Net.NetworkCredential]::new('', $credential).Password
try {
    .\.venv\Scripts\python.exe -m scripts.collect_strava_segments
} finally {
    Remove-Item Env:\STRAVA_ACCESS_TOKEN -ErrorAction SilentlyContinue
    Remove-Variable credential -ErrorAction SilentlyContinue
}
```

Para um lote menor, acrescente `--max-requests 20` ao comando Python. Para pausar,
pressione **Ctrl+C uma vez** e aguarde a requisição em andamento e a exportação.
Execute o mesmo comando para retomar; não apague o checkpoint.

Entrada padrão: `data/scraped/segmentos_sao_paulo_busca_ampliada.csv`, coluna `id`.
IDs são validados e deduplicados, mantendo a ordem. A entrada original é preservada.

Saídas locais, ignoradas pelo Git:

- `data/raw/strava/busca_ampliada.sqlite3`: checkpoint primário, respostas brutas,
  HTTP, data UTC, cabeçalhos de cota, SHA-256 de cada corpo, origem e hash da entrada.
- `data/processed/strava/segmentos_busca_ampliada_api.csv`: uma linha por ID concluído,
  status HTTP, data e todos os campos retornados pelo endpoint; objetos viram colunas
  com pontos (`api.map.polyline`), listas ficam como JSON. Ausência permanece vazia.

HTTP 404 é concluído como indisponível, sem preencher informações com zero.
HTTP 401/403, falhas de rede, 5xx e outros erros interrompem; o ID fica pendente.
Para 401, informe novo token e repita. Não há renovação OAuth automática: segredo de
cliente e refresh token não são necessários para este modo.

As cotas gerais e de leitura são verificadas pelos cabeçalhos de cada resposta.
Ao atingir uma delas, o processo salva e encerra, exibindo a data UTC de retomada.
HTTP 429 também interrompe; sem informações suficientes, aguarda até o próximo dia
UTC por precaução. O próximo comando respeita a pausa persistida. O limite de 15
minutos renova em intervalos naturais; o diário, à meia-noite UTC (21h de Brasília).
A cota é compartilhada pela aplicação; outros usos podem consumir requisições.
Referência: https://developers.strava.com/docs/rate-limits/.

Cada resposta é confirmada em transação SQLite antes de avançar. O CSV é reconstruído
no início e no encerramento normal/pausa. Se houver fechamento forçado, o CSV pode
estar desatualizado, mas respostas já confirmadas continuam no checkpoint. A chamada
interrompida antes da confirmação poderá ser repetida. Mantenha o CSV fechado no
Excel durante a exportação. Se o CSV estiver bloqueado, os dados já confirmados ficam
salvos; feche o Excel e reconstrua sem consumir API:

```powershell
.\.venv\Scripts\python.exe -m scripts.collect_strava_segments --export-only
```

O lock impede duas execuções usando o mesmo checkpoint no Windows e é liberado pelo
sistema ao encerrar o processo. Não altere o CSV de entrada para retomar: o hash é
conferido. Para uma nova coleta/snapshot, escolha **outros caminhos** com `--checkpoint`
e `--output`, preservando os anteriores. Não mova/copie o banco durante execução.

O endpoint é `GET https://www.strava.com/api/v3/segments/{id}`; o token precisa de
acesso aos segmentos consultados. Referência: https://developers.strava.com/docs/reference/.
Não são coletados leaderboards adicionais. Campos da resposta podem incluir dados
específicos do atleta autenticado; mantenha os arquivos locais. A busca é amostra
observada; cidade textual não valida a geometria no município. Os contadores são
snapshots cumulativos com datas de acesso distintas, não exposição mensal de 2022–2025.
Condições de redistribuição não foram verificadas; termos: https://www.strava.com/legal/api.
