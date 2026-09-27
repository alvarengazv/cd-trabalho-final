# Preparação da coleta autenticada — 26/09/2026

- Projeto: `E:/geral/Ciencia de Dados/runners-crime-relationship`.
- Entrada preservada: `data/scraped/segmentos_sao_paulo.csv`.
- SHA-256: `11436bc36e3af8fc3dea1efdfc64d0355c32ebc2ca3f908fd261f537ba09b697`.
- 5.036 linhas e IDs únicos; Run: 4.282; Ride: 754. Seleção padrão: esportes a pé.
- Coletor: `src/scraper/collect_details.py`; guia: `src/scraper/README-coleta-autenticada.md`.
- Python 3.12.14; Playwright 1.63.0; pip instalado no .venv.
- `python -m pytest -q`: 108 passed in 4.86s.
- Ruff: aprovado no coletor novo e seus testes.
- Chrome: inicialização de perfil temporário e navegação sintética aprovadas
  em teste headless, sem consultas reais ao Strava. O teste anterior de
  paginação com 3 respostas interceptadas foi executado no Edge.
- O piloto no perfil separado do Chrome foi encerrado após o usuário informar
  que já está logado no seu Chrome habitual. A snippet local para essa aba está em
  `src/scraper/coletar_detalhes_chrome.js`; o schema autenticado real ainda
  precisa ser verificado pelo piloto de 1 segmento.
- Nenhum segmento real ou atleta adicional foi coletado nesta implementação.

Respostas reais e sessões permanecerão locais em data, ignorado pelo Git.
A paginação completa se refere às entradas visíveis declaradas pela resposta,
não a todas as tentativas. O CSV não comprova cobertura censitária municipal.

## Captura no Chrome habitual

- Guia: `src/scraper/README-chrome-logado.md`.
- Parser/seleção: 4 testes Node aprovados.
- Integração Chrome headless: 2 segmentos sintéticos, 3 páginas no total,
  salvamento, retomada sem repetição e parada em HTTP 429 com resposta preservada.
- Suíte Python após a mudança: 110 testes aprovados em 20,24 segundos.
- Nenhum dado Strava autenticado real foi consultado neste ambiente.

## Correção após o piloto real de 862574 — 26/09/2026

O HTML autenticado de `data/raw/strava_chrome/.../862574/` veio HTTP 200 e
contém `__NEXT_DATA__.props.pageProps`, com `segmentId` e `streams.location`.
Foram confirmados 75 pontos, 74 atletas, 86 tentativas e 963,4420166015625 m.
A chave `initialLeaderboard.leaderboard` contém 25 linhas e `totalCount=74`.
O parser JS/Python foi adaptado. A snippet passou com esse HTML real e três
páginas simuladas; nenhuma nova chamada Strava foi feita na validação. A suíte
Python passou com 111 testes e os cinco testes Node passaram. O leaderboard
real do endpoint permanece a confirmar quando o usuário executar a snippet
atualizada em sua aba autenticada.

## Página curta em 685414 — 26/09/2026

No lote `csv_11436bc36e3af8fc_todos`, o endpoint retornou 20 páginas para o
segmento 685414. `totalCount=9731` ficou constante, sem IDs repetidos entre 499
linhas recebidas. As páginas 1–19 tinham 25 linhas; a página 20 tinha 24. A
resposta era HTTP 200 e não expôs cursor alternativo. A fonte ainda não foi
consultada na página 21. A snippet foi ajustada para registrar `short_pages` e
continuar; se uma página posterior vier vazia, repetida ou recusada por HTTP
400/404/416, preservará o parcial em `limited` sem afirmar completude.
Verificação: teste de navegador sintético para página curta, esgotamento vazio,
HTTP 400 posterior e retomada de outros IDs aprovado. Não houve nova requisição
Strava nesta correção.

## Variação de totalCount em 685414 — 26/09/2026

Nova tentativa guardou 58 páginas. `totalCount=9731` nas páginas 1–57 e 9730
na página 58; 1.447 entradas e 1.447 IDs de atleta únicos. A antiga verificação
de igualdade exata bloqueava o lote. A snippet agora registra o histórico de
totais e duplicações, mantém o maior total observado para calcular páginas e
classifica a coleção como inconsistente se o ranking mudar. Teste sintético em
Chrome com queda de totalCount e paginação concluída passou; não foram feitas
novas requisições à conta durante esta correção.
