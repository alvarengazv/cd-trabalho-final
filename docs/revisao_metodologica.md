# Revisão metodológica geral — novembro de 2026

Revisão de todo o fluxo (extração SSP, coleta Strava, piloto, grade de crimes e mapa) à luz dos dados reais de 2022–2026 e da pesquisa bibliográfica em [`reports/Crime e mobilidade ativa em São Paulo.md`](../reports/Crime%20e%20mobilidade%20ativa%20em%20S%C3%A3o%20Paulo.md). Para cada ponto: o que existia, a evidência, a decisão e onde está implementado. Números são contagens do projeto, não estatísticas oficiais.

## Resumo das decisões

| # | Ponto | Situação anterior | Decisão | Gravidade |
|---|---|---|---|---|
| 1 | Mistura de naturezas | Grade somava todas as naturezas | **Mudou**: taxonomia explícita; trânsito e drogas/armas fora do total | Alta |
| 2 | Contagem bruta por célula | Contagem sem área | **Mudou**: BOs/km²/ano com área recortada | Alta |
| 3 | Índice 60/40 | Pesos tratados como decisão central | **Mudou**: tentativas/ano por segmento; pesos são irrelevantes | Média |
| 4 | Contadores acumulados | Sem correção de idade | **Mudou**: anualização desde `created_at` | Média |
| 5 | Atribuição ao segmento mais próximo com raio 0,5–2 km | Métrica principal do piloto | **Rebaixada**: grade passa a ser a unidade principal | Alta |
| 6 | Filtro "via pública" | Campo `DESCR_TIPOLOCAL` (só 2025–2026) | **Mudou**: `DESCR_SUBTIPOLOCAL` normalizado (2022–2026) | Alta |
| 7 | Comparação entre anos | Mapas anuais lado a lado | **Mantida com aviso**: cobertura de coordenadas muda com o tempo | Média |
| 8 | Unidade BO | Chave delegacia+número+ano | **Mantida**, com hierarquia de grupo para BOs com várias naturezas | — |
| 9 | Ano do fato × arquivo | Piloto lia só o arquivo do ano | **Mudou** na nova camada: une os 5 arquivos pela data do fato | Baixa |
| 10 | Segmentos inválidos/fora da cidade | Sem filtro de contagem; rótulo textual | **Mudou**: filtros de contagem e ≥ 90% do traçado no município | Média |
| 11 | Supressão de pequenos números | Antes da interface | **Mudou**: depois dos filtros, em toda a interface (mapa, barras, QL, tooltips); arquivos locais guardam contagens exatas | Média |
| 12 | Extração SSP (`src/ingest/ssp.py`) | Fluxo auditado, preserva raw | **Mantida** | — |
| 13 | Limite IBGE e EPSG:31983 | Distâncias e recorte métricos | **Mantido** | — |
| 14 | Coleta Strava e cotas | Checkpoint SQLite, cotas respeitadas | **Mantida**; `explore` sem acesso (401) | — |
| 15 | Incerteza | Nenhuma | **Nova**: IC 95% por bootstrap de blocos espaciais de 5 km (1.000 reamostragens; sensibilidade com 10 km), justificado pelo I de Moran de 0,62 a 0,87 na grade de 1 km | Alta |
| 16 | Strava × nº de segmentos | Não considerado | **Nova sensibilidade**: parcial por distância + log(nº de segmentos) e subconjunto de células com um único segmento; o nº de segmentos mistura uso e esforço de descoberta | Alta |
| 17 | Corrida × ciclismo | Máximo entre modalidades | **Mudou**: sempre separados (escalas diferentes) | Média |
| 18 | Quociente locacional | Denominador = crimes | **Mudou**: um tipo de crime é comparado ao total de crimes; "Todos os crimes", trânsito e atividade policial, ao total de BOs | Baixa |

## 1. As planilhas SPDados não são só crime

As 2.264.755 linhas da capital (2022 a 30/09/2026) têm 31 grafias de natureza. Além de crimes, incluem **sinistros de trânsito culposos** (65.999 BOs) e **apreensões de entorpecentes e porte de arma** (33.849 BOs), que medem atividade policial e não vitimização — e quase não aparecem em 2022 (1.240 BOs), o que cria uma quebra de série. A grade anterior (`scripts/build_crime_grid.py`) somava tudo. A literatura de análise espacial recomenda separar tipos com geografias e denominadores diferentes (Andresen 2006, 2007).

**Implementação**: `src/analysis/taxonomy.py` define 11 grupos, quais entram no total de crimes e a hierarquia para BOs com mais de uma natureza (0,5% dos BOs). Uma natureza nova sem grupo interrompe o processamento em vez de ser descartada em silêncio (`scripts/build_bo_table.py`). Testes em `tests/test_taxonomy.py`.

## 2. Contagem bruta não compara células

Células de borda são recortadas pelo limite municipal (áreas de 0,003 a 1 km² na grade de 1 km). As represas Guarapiranga e Billings fazem parte do território municipal no IBGE e **não** foram recortadas: células sobre a água mantêm área cheia e subestimam a densidade nas margens. Isso é uma limitação conhecida; um recorte por massa d'água (GeoSampa) é uma melhoria possível. A contagem bruta favorece células inteiras e esconde concentrações em células pequenas. A interface passa a mostrar **BOs por km² por ano** (área real da célula recortada; 2026 com peso 0,75 por ir até setembro). Densidade não é risco por pessoa: o Centro recebe até 8 vezes mais viagens que seus residentes (Pesquisa OD 2023), então nenhuma taxa por residente foi adotada como camada principal. Células com menos de 0,05 km² não recebem cor de densidade.

## 3 e 4. O índice Strava: pesos irrelevantes, idade relevante

Nos 20.303 segmentos com contagens válidas, tentativas e atletas têm Spearman **0,967**. O índice 60/40 ordena os segmentos quase igual às tentativas sozinhas (0,994) e ao 50/50 (0,9996). Discutir 60/40 contra outras divisões não muda nenhuma análise baseada em postos. A normalização pelo máximo do piloto também depende de quais segmentos entram na amostra.

O fator mais relevante para a medida é a idade: contagens acumuladas desde 2011 crescem com os anos de existência do segmento (Spearman 0,22). Após dividir pelos anos desde a criação, o viés praticamente some (0,03). **Medida adotada**: tentativas por ano desde a criação (`src/analysis/strava.py`). O piloto antigo permanece reproduzível como registro do pré-projeto.

Por célula, usa-se o **máximo** de tentativas/ano entre os segmentos que a cruzam (fluxo do trecho mais usado), não a soma: segmentos sobrepostos (dezenas na ciclovia do Rio Pinheiros) contariam várias vezes as mesmas passagens. **Corrida e ciclismo nunca são misturados**: o ciclismo tem escala cerca de duas vezes maior, e um máximo entre as duas modalidades seria, em 84% das células do tercil alto, simplesmente o ciclismo. A medida também carrega o **número de segmentos encontrados**: na grade de 1 km, o máximo e a contagem de segmentos de ciclismo têm Spearman de cerca de 0,8. Como a descoberta veio de uma busca textual no site, "sem segmento" significa "não encontrado", e não "sem uso". Por isso as análises trazem duas sensibilidades: controle pelo log do número de segmentos e o subconjunto de células com um único segmento. O controle não separa uso de esforço de descoberta, porque áreas com mais ciclistas também geram mais segmentos (ver [análises](analises_exploratorias.md)). A medida segue sendo relativa, de usuários do Strava (majoritariamente homens, renda mais alta, uso esportivo), sem validação contra contagens de campo — a literatura só valida o Strava Metro, com 1–5% do volume real de ciclistas.

## 5. Buffers de 0,5–2 km favorecem segmentos longos

No piloto, cada BO até 2 km era atribuído ao segmento mais próximo. Um buffer de 2 km cobre mais de 12 km² e captura quarteirões sem relação com a via; segmentos longos e isolados acumulam mais BOs ("São Silvestre — 14.170 BOs próximos" reflete o comprimento do percurso no Centro). A nova camada inverte a lógica: **crime e Strava são agregados na mesma grade**, e a associação é lida por postos (Spearman) e por um mapa bivariado 3×3 por tercis. Valor-p não é mostrado porque a autocorrelação espacial o torna otimista (Clifford et al. 1989); no lugar, as análises trazem intervalos de 95% por bootstrap de blocos espaciais de 5 km × 5 km, que reamostram regiões inteiras em vez de células isoladas.

## 6. "Via pública" só existia em 2025–2026

`DESCR_TIPOLOCAL` aparece apenas nos arquivos de 2025 e 2026. `DESCR_SUBTIPOLOCAL` existe em todos os anos, com grafias "Via Pública"/"Via pública". Em 2025–2026 os dois campos concordam: 618.786 linhas "Via Pública" nos dois, 13.370 marcadas só no tipo. O filtro harmonizado usa o subtipo normalizado e subestima a via pública em cerca de 2% em 2025–2026, em troca de uma série comparável.

## 7. Comparar anos mistura crime com geocodificação

A proporção de BOs com coordenada utilizável vai de ~80% (2022–2025) a 87% (2026). Em 2022 sobe de 76% (jan) a 82% (jun), na transição RDO→SPJ que a SSP documenta. A violência letal cai de 76% para 58%, e a violência sexual tem 0% (endereço vedado em 181.104 BOs). A interface mostra, para cada tipo e ano, a fração que chega ao mapa (aba Qualidade) e a série mensal com e sem coordenada (aba Tempo).

## 8 e 9. Unidade e ano

A chave candidata é mantida: 2.254.139 BOs; 716 com data ou coordenada divergente entre linhas ficam fora do mapa. Os arquivos são organizados pelo ano de registro: cerca de 1,5% dos fatos de um ano só aparecem no arquivo seguinte, e a nova camada junta os cinco arquivos pela data do fato. Contra a tabela oficial da SSP para a capital (`research_notes/.../ssp_oficial_capital.md`), as contagens anuais de roubo e furto ficam entre 99,5% e 99,8%, e por data de registro o roubo jan–set bate exatamente. Elas e reproduzem as tendências oficiais de roubo, furto e homicídio. Latrocínio 2024 (51 BOs) é coerente com as 53 vítimas do ano informadas pela SSP. O número de 31 que circulou era o acumulado de janeiro a julho. A diferença em estupro 2026 se explica pelo critério de data (registro × fato).

## 10. Segmentos Strava

Dos 20.423 IDs: 8 sem resposta (404); 112 com contagem impossível (negativa ou menos tentativas que atletas, incluindo os 21 negativos), excluídos; 2 sem traçado válido; 917 com menos de 90% do traçado no município (o campo `state` inclui até "Goiás"), excluídos; os demais são recortados pelo limite. Restam 19.384 segmentos (13.032 de ciclismo e 6.352 de corrida). O endpoint `/segments/explore` exige Extended Access e respondeu 401 em todas as tentativas — a descoberta por células não produziu dados e não deve ser citada como fonte.

## 11. Privacidade

Nenhum ponto ou identificador sai do Python: só contagens por célula, distrito, mês ou hora. Os filtros da interface podem recriar contagens pequenas, então a supressão de valores 1–2 é aplicada **depois** dos filtros (Kounadi & Leitner 2014), em todos os elementos da tela (mapa, KPIs, barras, QL, mapa de calor e tooltips). Os arquivos agregados guardam as contagens exatas, necessárias para somar filtros corretamente; por isso a pasta `output/explorador/` é ignorada pelo Git e não deve ser publicada. O CSV local do Strava também contém IDs e perfis de "Local Legends" e recordes do dono do token, que nunca chegam ao explorador. As respostas da API Strava contêm IDs de atletas ("local legend") e não devem ser publicadas. O API Agreement de junho/2026 restringe exibir dados de outros usuários; a aplicação fica local (`output/` ignorado pelo Git).

## O que foi mantido e por quê

- **Extração SSP** (`src/ingest/ssp.py`): leitura em fluxo do XLSX, preservação do raw, hash, auditoria de fórmulas e duplicatas, recorte pelo município da circunscrição do fato. Robusta; nenhuma mudança.
- **Geometria**: limite IBGE 2022 e distâncias em EPSG:31983, como recomenda a literatura.
- **Coleta Strava**: checkpoint transacional, respeito às cotas, 404 sem preencher zero. Escolhida por viabilidade (limites de 100 leituras/15 min e 1.000/dia, timeouts) e mantida.
- **Supressão k ≥ 3**: convenção razoável sem norma brasileira; mantida.

## Pendências recomendadas (não implementadas)

1. Taxa por residente com Bayes empírico (Censo 2022, grade 200 m → 1 km), sempre com o aviso "residente ≠ exposto".
2. Exposição por viagens atraídas (Pesquisa OD 2023, por zona), melhor denominador para furto no Centro.
3. Gi* com correção FDR como teste formal dos hot spots locais (o Moran global já é calculado).
4. Recortar as represas da área das células (camada de hidrografia do GeoSampa).
5. Pedir acesso ao Strava Metro for Academic Researchers, com contagens datadas que permitiriam alinhar o período ao dos BOs.
