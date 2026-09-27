# Segmentos e atletas com perfil separado do Chrome

Para usar a aba do Chrome em que sua conta **já está logada**, consulte primeiro
[README-chrome-logado.md](README-chrome-logado.md). O fluxo abaixo sempre abre
um perfil separado para o Playwright; sua sessão habitual não é reaproveitada.

O coletor `collect_details.py` lê `data/scraped/segmentos_sao_paulo.csv`, abre uma
janela do Chrome e espera você entrar no Strava. Você digita senha e eventual 2FA
**somente no site**. Depois, volta ao terminal e pressiona Enter. O programa usa
`fetch` nessa aba, com a sessão que você acabou de abrir.

O perfil do navegador fica em `data/local/strava-browser/chrome/`, separado do
seu perfil habitual. Ele preserva o login para as próximas execuções. Esse perfil
contém dados de sessão: mantenha-o local. Não precisa copiar cookies, fornecer
senha ao script, criar token de API ou enviar credenciais a outra pessoa.

## Executar no PowerShell

Na raiz do projeto:

```powershell
Set-Location -LiteralPath 'E:\geral\Ciencia de Dados\runners-crime-relationship'
& '.venv/Scripts/python.exe' -m ensurepip --upgrade
& '.venv/Scripts/python.exe' -m pip install 'playwright>=1.50,<2'
& '.venv/Scripts/python.exe' -m src.scraper.collect_details --dry-run
```

No CSV fornecido em 26/09/2026 foram encontrados 5.036 IDs únicos: 4.282 `Run` e
754 `Ride`. O padrão seleciona esportes a pé (`Run`, `TrailRun`, `Walk`, `Hike`),
portanto seleciona 4.282 IDs deste arquivo. O filtro não altera o CSV.

Primeiro execute um segmento para verificar o acesso e o schema real:

```powershell
& '.venv/Scripts/python.exe' -m src.scraper.collect_details --run corrida_sp --limit 1
```

1. Faça login na janela aberta pelo programa, usando sua conta.
2. Deixe essa janela aberta em uma página do Strava.
3. Volte ao terminal e pressione Enter.
4. Confira `data/processed/strava_authenticated/corrida_sp/collection_report.json`.
   O piloto bem-sucedido terá um segmento em `completed` e os demais em `remaining`.

Para coletar o restante, repita sem `--limit`:

```powershell
& '.venv/Scripts/python.exe' -m src.scraper.collect_details --run corrida_sp
```

O login costuma permanecer salvo, mas o programa sempre dá a oportunidade de
conferir a conta antes de continuar. Pode haver expiração de sessão pelo Strava.

Para incluir **todos os 5.036 IDs, inclusive ciclismo**, use outro lote:

```powershell
& '.venv/Scripts/python.exe' -m src.scraper.collect_details --run todos_sp --all-sports --limit 1
& '.venv/Scripts/python.exe' -m src.scraper.collect_details --run todos_sp --all-sports
```

`--limit` limita segmentos pendentes por execução, não páginas de atletas. Mesmo
no piloto, todas as páginas declaradas daquele segmento serão consultadas. Não
execute dois comandos de coleta simultaneamente com o mesmo lote ou perfil.

## O que é salvo

Para cada ID, o coletor consulta `/segments/{id}`, lê o JSON de `<script>` sem
executá-lo e preserva o objeto original inteiro, além de destacar:

- `location`: coordenadas exatamente como retornadas;
- `totalAthletes`: atletas acumulados;
- `totalEfforts`: tentativas acumuladas;
- `metadata.displayLocation` e `metadata.name`;
- `measurements.distance`: distância em metros, conforme o contrato esperado.

Depois consulta:

```text
/frontend/segments/{id}/leaderboard?filter_type=all&gender=overall&page={pagina}
```

A primeira página fornece `totalCount`. O número de páginas segue
`ceil(totalCount / 25)`; quando o total é zero, a primeira resposta vazia ainda
é preservada. O coletor verifica o tamanho de cada página, mudanças no total e
repetições. **Todos os campos de cada pessoa retornada são preservados**, sem
redução para somente nome/ID. Não visita páginas de perfis individuais.

| Caminho, relativo à raiz | Conteúdo |
|---|---|
| `data/raw/strava_authenticated/<lote>/input.csv` | Cópia da lista de entrada |
| `data/raw/strava_authenticated/<lote>/<id>/<instante>/` | HTML, JSON extraído, cada página do ranking e proveniências com SHA-256 |
| `data/processed/strava_authenticated/<lote>/segment_<id>.json` | Campos solicitados, objeto original, leaderboard inteiro e situação geográfica |
| `data/processed/strava_authenticated/<lote>/collection_report.json` | Concluídos, pendentes, falhas e hash do CSV |
| `data/interim/strava_authenticated/<lote>/progress.json` | Índice para retomada |
| `data/local/strava-browser/` | Perfil local de login |

Esses arquivos ficam em `data`, já ignorado pelo Git. O hash das respostas é do
texto convertido para UTF-8 pelo navegador, não dos bytes comprimidos em trânsito.
Cada resposta registra sua URL, instante, tipo, status e hash. A disponibilidade
na conta não confirma licença de redistribuição.

## Interrupção, retomada e limites

Use Ctrl+C no terminal. As respostas já recebidas ficam salvas. Repita o mesmo
comando, mantendo `--run`, CSV e opções de interpretação. Segmentos concluídos
são verificados pelo hash e pulados. O segmento interrompido é consultado de
novo desde a página 1, em outra pasta de tentativa: não são misturadas páginas
antigas e novas de um ranking que pode mudar. A tentativa anterior permanece.

A coleta é sequencial e espera pelo menos dois segundos entre respostas. Para
reduzir a frequência, acrescente `--delay 5`. HTTP 401, 403, 429, redirecionamento
para login ou resposta incompatível interrompem o lote; não há repetição
automática para contornar restrições. No caso de 429, aguarde o período informado
pelo site antes de retomar. A conta só fornece os dados que o Strava disponibiliza
a ela; login não garante que todo o ranking esteja acessível.

Mudança de CSV, filtro de esporte, ordem de coordenadas ou limite geográfico exige
outro `--run`. Isso evita misturar contratos de coleta. Como o lote pode durar
vários dias, cada segmento registra seu próprio início e fim; o conjunto não é
um instantâneo simultâneo.

Se aparecer uma chave inesperada no leaderboard, a resposta fica salva para
inspeção. `--leaderboard-entries-key NOME_REAL` permite informar o nome de um array
na raiz; não use uma chave adivinhada. Arrays aninhados ou mudanças no JSON do
segmento exigem ajustar o parser usando uma resposta real. Nenhum campo ausente
é substituído por zero.

Um `--max-pages 100` opcional interrompe segmentos que precisariam de mais de
100 páginas e mantém o parcial, sem rotulá-lo como completo. Não há esse limite
por padrão.

## Coordenadas e município

Sem confirmação da ordem de pares em `location`, a extração pode concluir e
salvar coordenadas originais, mas `normalized_segment` fica nulo e a validação
geográfica fica pendente. Isso é diferente de uma falha de extração do ranking.

Se a fonte confirmar `[latitude, longitude]`, acrescente `--coordinate-order latlon`.
Se confirmar `[longitude, latitude]`, use `--coordinate-order lonlat`. Pontos com
campos nomeados ou GeoJSON não precisam dessa suposição. Para verificar a linha
inteira contra a malha municipal já disponível, use, em um novo lote:

```powershell
# Exemplo somente após confirmar latlon na resposta da fonte:
& '.venv/Scripts/python.exe' -m src.scraper.collect_details --run corrida_validada --coordinate-order latlon --municipality-geojson 'data/interim/geography/sao_paulo_capital_ibge_2022_wgs84.geojson' --limit 1
```

O resultado registra `inside`, `crosses_boundary`, `outside` ou validação pendente.
O rótulo São Paulo na busca não comprova que a linha inteira esteja no município.
O CSV representa os resultados observados da busca textual; não demonstra censo
de todos os segmentos da capital. Os atletas do leaderboard são as entradas
visíveis desse ranking, não todas as tentativas históricas. Contadores acumulados
na data da coleta não representam exposição mensal nos anos criminais 2022–2025.

## Caso o navegador não abra

O padrão usa o Chrome instalado. Para usar Edge, acrescente
`--channel msedge`. Cada opção usa um perfil separado. Se nenhum estiver
instalado, instale o Chromium do Playwright e escolha esse canal:

```powershell
& '.venv/Scripts/python.exe' -m playwright install chromium
& '.venv/Scripts/python.exe' -m src.scraper.collect_details --run corrida_sp --channel chromium --limit 1
```

Execute em um terminal interativo do Windows. Não feche a janela enquanto coleta
nem navegue a aba para outro site. Se o login ou o provedor de identidade recusar
esse navegador, não use flags para esconder automação; a alternativa já existente
é a captura por snippet na aba habitual, documentada em
[docs/strava_collection_guide.md](../../docs/strava_collection_guide.md).

Implementação baseada no
[perfil persistente do Playwright](https://playwright.dev/python/docs/api/class-browsertype#browser-type-launch-persistent-context).
A documentação recomenda uma pasta própria, sem automatizar o perfil habitual
do Chrome. O script usa essa separação e não exporta o estado de autenticação.

## Verificação realizada em 26/09/2026

Foram aprovados 108 testes do projeto, incluindo 25 novos casos de CSV, login
expirado/HTTP restrito, paginação, interrupção e retomada. Ruff passou nos dois
arquivos Python novos. O Chrome também abriu com perfil temporário em teste
headless: três requisições foram interceptadas e respondidas com fixtures locais.
Não houve login nem consulta real ao Strava nesse teste. A validação da resposta
autenticada real deve ser feita pelo piloto na sua conta.
