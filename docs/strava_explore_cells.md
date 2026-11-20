# Descoberta Strava por células de 500 m

Executar da raiz do projeto no ambiente `.venv`. O código não inicia nem altera
o timer existente de detalhes. Reutiliza o cofre `pass` (`strava/oauth`) no Linux
ou DPAPI no Windows, incluindo Client ID, Client Secret e tokens. Para atualizar
o cadastro no Fedora: `python -m scripts.strava_automatic --setup`.

## Preparar e executar

```bash
.venv/bin/python -m scripts.strava_explore_cells --plan-only
.venv/bin/python -m scripts.strava_explore_cells --max-requests 1
.venv/bin/python -m scripts.strava_explore_cells
```

O segundo comando permite conferir acesso ao endpoint com uma única consulta.
Repetir o terceiro retoma as consultas pendentes, respeitando a pausa persistida.
Cada invocação executa um lote e termina por cota, erro, interrupção ou conclusão;
não fica esperando internamente nem instala serviço. Um agendador pode executar
esse mesmo comando a cada 15 minutos. Não se estima prazo sem conhecer as cotas
efetivamente retornadas e o consumo compartilhado da aplicação.

6482 células × `running` e `riding` = 12964 consultas iniciais na grade atual.
O limite `--max-requests` inclui novas tentativas após 401; OAuth é adicional.
`Ctrl+C` uma vez ou SIGTERM solicita parada após salvar a resposta em andamento.

## Restrições da API e interpretação

Referência verificada em 17/11/2026:
https://developers.strava.com/docs/reference/#api-Segments-exploreSegments

`GET /api/v3/segments/explore` retorna até dez segmentos por consulta e requer
Extended Access Tier com permissão concedida. Se a aplicação não tiver acesso,
o coletor não contorna a restrição. HTTP 403 interrompe com diagnóstico; não marca
a célula como concluída. Não há paginação documentada nesse endpoint.
HTTP 401 persistente após renovação também pode indicar restrição de acesso ao
endpoint; a mensagem genérica `Authorization Error` não permite concluir a causa
isoladamente. Conferir o tier/permissão da aplicação e os escopos efetivamente
concedidos antes de repetir os lotes. Renovar não amplia permissões.

São consultados os envelopes WGS84 dos polígonos das células existentes, em ordem
determinística, sem filtros de subida (`min_cat`/`max_cat`). O envelope de uma célula
recortada/rotacionada pode conter área fora do município e se sobrepor ao envelope
vizinho. Os IDs são candidatos observados: não validam pertencimento municipal,
nem demonstram que todos os segmentos da célula foram encontrados. Uma resposta
com dez resultados sinaliza o teto observado, sem permitir conhecer o total real.
Não há enriquecimento automático via detalhes, leaderboard, associação a crimes,
filtro temporal ou alteração dos CSVs anteriores.

## Persistência e segurança

- `data/raw/strava/explore_500m.sqlite3`: plano imutável, snapshots dos IDs conhecidos,
  respostas HTTP brutas em bytes, URL/parâmetros, acesso UTC, SHA-256 por resposta,
  cabeçalhos de cota, diagnósticos e proveniência célula/modalidade/ID.
- `data/processed/strava/explore_500m/segmentos_descobertos.csv`: IDs deduplicados,
  primeira resposta observada e flag `known_before` relativa ao inventário inicial.
- `novos_ids.csv`: coluna `id`, compatível com a entrada do coletor de detalhes.
- `consultas.csv`: plano, bounds na ordem sul/oeste/norte/leste e data de conclusão.
- `status.json`: hashes das entradas, cobertura, termos e progresso.

Hashes de grade e inventário são conferidos ao retomar; alterações exigem **outro
checkpoint e outra pasta de saída**, sem apagar o anterior. Originais são somente
lidos. SQLite é a fonte primária e confirma cada resposta e seus IDs na mesma
transação; os CSVs são substituídos atomicamente no início e encerramento do lote.
Em fechamento forçado, reconstruir CSVs sem API:

```bash
.venv/bin/python -m scripts.strava_explore_cells --export-only
```

Somente HTTP 200 com `segments` válido (inclusive lista vazia) conclui a consulta.
401 renova OAuth e repete uma única vez por consulta; o refresh token mais recente
é salvo no cofre. 403, 404, outros HTTP, 5xx e falha de rede deixam a consulta
pendente. HTTP 200 malformado preserva a resposta e também permanece pendente.
As cotas geral e de leitura são reutilizadas de `strava_batch.cooldown`, incluindo
429 e pausa diária conservadora sem cabeçalhos suficientes. Pausas do checkpoint
de detalhes também são respeitadas antes de iniciar o lote. As cotas são da aplicação;
outros consumidores podem consumir requisições.

Locks do sistema cobrem o checkpoint e o mesmo cofre do lançador automático,
evitando concorrência local e duas rotações simultâneas. Os arquivos de lock não
devem ser apagados durante execução. Não executar simultaneamente em outro
computador com cópia dos mesmos refresh tokens. Segredos nunca são exportados
nos CSVs ou no banco. Manter todos os resultados locais em `data`, ignorado pelo Git;
condições de redistribuição não foram verificadas.
