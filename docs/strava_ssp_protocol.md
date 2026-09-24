# Protocolo ativo: segmentos do Strava e registros da SSP-SP

A abordagem ativa passa a usar **segmentos de esportes a pé do Strava** e as quatro
planilhas SSP fornecidas pelo usuário, nominalmente de 2022 a 2025. Esta etapa
autoriza descoberta e extração de dados, preparação de JSON e auditoria de
proveniência. Cruzamento espacial, estimação, previsão e conclusões empíricas
continuam pendentes. Os PDFs, slides, notebooks e textos do pré-projeto do Metrô
são material histórico e não descrevem este protocolo atualizado.

## Pergunta e unidade de observação

A pergunta a desenvolver é se a popularidade acumulada dos segmentos amostrados
se relaciona espacialmente com os registros criminais disponíveis em suas
proximidades no município de São Paulo. A unidade inicial é **segmento × snapshot
de coleta**. O suporte espacial é uma linha, e não uma estação ou um ponto.

Os contadores `totalAthletes` e `totalEfforts` são acumulados até o momento em que
o site os informa. Um snapshot obtido em 2026 **não mede circulação em 2022–2025**
e não pode ser usado como exposição mensal ou variável histórica de previsão.
A janela criminal e a janela do Strava são diferentes. Eventual associação será
descritiva, com essa defasagem explícita; relações temporais exigiriam fonte
comparável datada, cuja disponibilidade não foi demonstrada.

## Descoberta e conteúdo Strava

Ponto de entrada solicitado:
[mapa Night Heatmap com RunLike](https://www.strava.com/maps/global-heatmap/segments/night-heatmap?sport=RunLike).

1. Registrar data/hora UTC, filtro, enquadramento do mapa e meio de descoberta.
2. Obter IDs dos links `/segments/{id}` exibidos nos cartões ou no HTML acessível.
   Deduplicar o ID, mantendo a origem de cada descoberta.
3. Acessar a página do segmento e extrair somente o JSON correspondente ao
   segmento, preservando o HTML original localmente quando coletado.
4. Registrar geometria `location`, `measurements.distance`,
   `totalAthletes`, `totalEfforts`, `metadata.displayLocation` e
   `metadata.name`. Campos ausentes permanecem nulos ou tornam a extração
   explicitamente incompleta; uma página de login não é segmento sem atletas.
5. Consultar o leaderboard solicitado e registrar as linhas efetivamente
   retornadas, os totais informados, páginas, instantes e falhas. Na primeira
   resposta, `ceil(totalCount / 25)` é o número esperado de páginas conforme o
   contrato descrito pelo usuário, a confirmar na resposta real. Solicitar todas
   as páginas disponíveis não demonstra que todos os atletas estejam visíveis.
6. Interromper a coleta perante autenticação ausente, bloqueio ou limite do
   serviço; preservar o estado incompleto. Não contornar controle de acesso.

O [Strava documenta](https://support.strava.com/en-us/articles/15402007-how-do-i-find-segments-on-the-strava-website)
que a descoberta mostra uma seleção influenciada pela popularidade, sem garantir
todos os segmentos. Um conjunto de IDs extraídos do mapa é uma **amostra de
segmentos visíveis**, e não um cadastro censitário da capital. Registrar regiões
visitadas permite descrever o esforço de busca, mas não comprova cobertura
exhaustiva. Caminhos coincidentes e segmentos de tamanhos diferentes podem
representar trechos sobrepostos.

O [Night Heatmap](https://support.strava.com/en-us/articles/15401610-night-heatmap)
considera atividades entre pôr e nascer do sol no último ano; a opção de esportes
a pé inclui corrida, corrida em trilha, caminhada e hiking. Essa janela pertence
à camada de calor: não transforma o contador acumulado nem o leaderboard de cada
segmento em medição exclusivamente noturna.

A [referência oficial da API](https://developers.strava.com/docs/reference/)
documenta distância em metros, polilinha e contadores de segmentos. Os endpoints
HTML e `frontend/segments/.../leaderboard` pedidos pelo usuário são interfaces
do site; seu formato não recebe garantia por constar na API oficial. A geometria
de um segmento não revela trajetórias completas de usuários.

Os [resultados de segmentos](https://support.strava.com/en-us/articles/15401900-how-do-i-view-my-segment-results-on-strava)
apresentam classificação baseada em melhores esforços. As
[configurações de privacidade](https://support.strava.com/en-us/articles/15401987-how-do-my-activity-privacy-controls-work-on-strava)
afetam a inclusão em resultados públicos. O leaderboard não é um histórico de
todas as tentativas. Não equiparar `totalCount`, número de linhas baixadas,
`totalAthletes` e `totalEfforts` sem validar suas definições. A mesma pessoa pode
estar em múltiplos segmentos, portanto a soma de atletas entre segmentos não
produz número de pessoas distintas na cidade. Paginação feita em momentos
diferentes pode sofrer alterações da classificação.

## Recorte municipal e cruzamento espacial futuro

`metadata.displayLocation` é um rótulo descritivo para triagem. Confirmar São Paulo
capital exige limite municipal oficial com fonte, versão, CRS e hash registrados.
Uma caixa envolvente não exclui municípios vizinhos, e um nome de cidade não
valida todos os pontos de uma linha.

Validar a ordem das coordenadas antes de gerar GeoJSON: o padrão GeoJSON é
`[longitude, latitude]`. Preservar a representação original para auditoria.
Para medir distâncias, projetar ocorrências e linhas para **EPSG:31983**. A
distância relevante é do ponto à linha completa do segmento; não usar o centro,
um vértice isolado ou distância euclidiana em graus.

Segmentos que atravessam o limite municipal devem ser sinalizados e revisados.
Se a geometria for recortada, os contadores continuam pertencendo ao segmento
inteiro; não distribuí-los automaticamente pela proporção de comprimento.
Verificar também segmentos duplicados ou parcialmente coincidentes.

O raio principal e os raios de sensibilidade ainda precisam de justificativa
substantiva para linhas de circulação. Os 500 m e 800 m do desenho do Metrô
**não são transferidos automaticamente**. Para cada cenário aprovado, cada
ocorrência elegível deverá pertencer a no máximo um segmento: o mais próximo
dentro do raio, com desempate por ID numérico crescente. Registrar distâncias,
casos não atribuídos, empates, perdas e geometrias inválidas. Os totais de cenários
diferentes não devem ser somados.

## SSP: extração fiel, seguida de auditoria

Os quatro arquivos entregues são preservados em `data/raw/ssp` com SHA-256. A
extração produz registros JSON rastreáveis até arquivo, aba e linha de origem.
São preservados os valores de `RUBRICA` e `NATUREZA_APURADA` disponíveis,
logradouro, latitude, longitude, datas disponíveis, descrição de local e
`DESCR_CONDUTA`. Campos inexistentes ou vazios não são inventados.

Não aplicar a seleção antiga de crimes patrimoniais/violentos ao exportar:
preservar todas as categorias presentes nos arquivos e relatar a distribuição
observada. A expressão “todos os crimes” só poderá significar todas as linhas
e categorias disponibilizadas nesses arquivos, sob seus filtros; não comprova
todos os crimes ocorridos ou todos os BOs registrados na cidade.

O nome anual do arquivo não comprova 12 meses completos nem determina a data do
fato. Distinguir data da ocorrência, do registro e outras datas; conferir a
referência temporal usada no arquivo. Não reinterpretar silenciosamente a data
de registro como data do crime. Município declarado e geocodificação são
verificações distintas; crimes com campos ausentes precisam aparecer na auditoria.

Uma linha exportada não é necessariamente uma ocorrência única: o mesmo BO pode
aparecer por natureza, vítima, objeto ou outro desdobramento. A chave de ocorrência
e a regra para múltiplas naturezas permanecem pendentes de auditoria. Contagens
brutas de linhas não devem ser chamadas de incidência de crimes. Celular, quando
identificado, é subconjunto; latrocínio não poderá entrar duas vezes em um total
analítico. A taxonomia antiga continua guardada, vazia de mapeamentos e desativada.

## Qualidade, interpretação e divulgação

Ausência não é zero. Documentar cobertura por arquivo, aba, categoria, município e
data, validade das coordenadas, perdas, falhas de acesso e divergências entre
totais declarados e retornados. Um mapa sem segmento visível ou uma página sem
resultados não comprova ausência de atividade física. Não somar unidades
incompatíveis nem substituir registros ausentes por zero.

A população do Strava é seletiva; popularidade de segmentos depende de adoção da
plataforma, prática esportiva, idade e comprimento do segmento, contexto urbano
e seleção do mapa. Contadores não são fluxo total de pedestres, exposição
populacional nem observações independentes entre trechos sobrepostos. A SSP mede
registros, sujeitos a subnotificação e diferenças de geocodificação. Não inferir
causalidade, segurança de uma pessoa ou risco individual a partir da proximidade.

Guardar localmente os originais e as linhas individuais retornadas; não publicar
nomes/perfis de atletas, coordenadas de ocorrências individuais ou identificadores
que facilitem reidentificação. A análise proposta requer geometria e agregados
por segmento, não identificação de pessoas nem ligação entre um atleta e um BO.
Qualquer divulgação será agregada, com revisão de termos, licenças e risco de
identificação. A proveniência distingue arquivos entregues pelo usuário, respostas
reais do site, testes sintéticos e etapas ainda não executadas.

## Relação com o projeto anterior

As configurações anteriores estão em `configs/archive/metro_initial/`, e a
arquitetura e o dicionário anteriores em `docs/archive/metro_initial/`.
`reports/pre_projeto.md`, PDFs, slides, seis notebooks e funções de estação
preservam a proposta anterior. Não são resultados nem especificação do novo
desenho. Reescrever os entregáveis acadêmicos finais exige consolidar esta
viabilidade e as auditorias; nesta etapa eles não foram regenerados.