# Dicionário ativo: Strava × SSP

A unidade Strava é **segmento × snapshot**. A unidade do exportador SSP é
**linha da planilha**, sem deduplicação analítica. Os nomes abaixo descrevem os
contratos de saída implementados; a presença de um campo no contrato não prova que
uma coleta tenha conseguido preenchê-lo. Os relatórios locais registram o resultado
real. O dicionário de estação–mês permanece em
`docs/archive/metro_initial/data_dictionary.md`.

## Segmento Strava

Arquivo: `data/processed/strava/<snapshot>/segment_<id>.json`.

| Campo de saída | Origem / significado |
|---|---|
| `segment_id` | ID numérico do segmento solicitado, conferido contra o objeto encontrado |
| `name` | `metadata.name`; nome do segmento |
| `display_location` | `metadata.displayLocation` ou rótulo equivalente explicitamente tratado no parser; triagem, não limite geográfico |
| `activity_type` | Tipo de atividade quando disponível no objeto do segmento |
| `foot_sport_verified` | Verdadeiro apenas se o tipo informado estiver entre Run, TrailRun, Walk e Hike |
| `city_label_matches_sao_paulo` | Comparação normalizada do rótulo; não valida o município |
| `municipality_validation` | `pending_official_boundary`, `inside`, `crosses_boundary` ou `outside`; validação depende do polígono fornecido |
| `distance_m` | `measurements.distance`, numérico, em metros; medida declarada pela fonte, diferente de comprimento recalculado |
| `total_athletes_all_time` | `totalAthletes`; contador acumulado informado no snapshot, não população mensal nem total de pedestres |
| `total_efforts_all_time` | `totalEfforts`; tentativas acumuladas informadas no snapshot, não distribuição histórica |
| `geometry` | GeoJSON LineString em WGS84, coordenadas `[longitude, latitude]` |
| `source_coordinate_order` | Ordem de pares declarada ao parser, ou `labelled_coordinates` para pontos com rótulos |
| `source_url` | Página do segmento realmente solicitado |
| `collected_at_utc` | Instante da aquisição ou da captura importada; não data das tentativas |

Quando os pares de `location` não têm rótulos, a CLI exige
`--coordinate-order latlon` ou `lonlat`; não assume ordem com base apenas em
intervalos numéricos plausíveis. Campos centrais ausentes, ID divergente ou
geometria inválida produzem extração incompleta, registrada no relatório.

`segments_sao_paulo.geojson` só é produzido com segmentos cujo esporte a pé foi
verificado e cuja linha inteira está coberta pelo polígono municipal fornecido.
É responsabilidade da proveniência confirmar que esse arquivo de limites é a
camada oficial de São Paulo capital; validar um polígono não certifica sua origem.
Trechos que atravessam a fronteira ficam sinalizados e não entram nesse mapa.

## Leaderboard Strava

Arquivo: `data/processed/strava/<snapshot>/leaderboard_<id>.json`, produzido apenas
quando a paginação declarada é validada.

| Campo de saída | Significado |
|---|---|
| `total_count_declared` | `totalCount` informado pela primeira resposta |
| `pages_expected` / `pages_obtained` | Páginas esperadas/obtidas segundo 25 linhas por página; a primeira resposta é consultada mesmo quando o total é zero |
| `rows_obtained` | Quantidade de linhas efetivamente recebidas |
| `pagination_complete` | Paginação declarada conferida; não significa cadastro completo de atletas do segmento |
| `athlete_identity_verified` | Todas as linhas tinham um identificador reconhecido para verificar repetição |
| `population` | Identifica o universo como entradas visíveis do leaderboard |
| `entries` | Objetos JSON retornados pela fonte, preservados localmente; sem ampliar para trajetórias ou perfis não retornados |

O array pode ter nome diferente conforme a resposta; a CLI oferece
`--leaderboard-entries-key`. O parser sinaliza alteração de `totalCount`,
páginas repetidas, quantidade inesperada de linhas e identidades repetidas quando
identificáveis. Isso verifica a paginação disponível, não os atletas ocultos por
privacidade nem todas as tentativas históricas. A coleta não requer juntar atletas
à SSP.

`collection_report.json` registra IDs tentados, estados da extração de detalhes e
leaderboard, erros, elegibilidade municipal e instante. HTML/JSON brutos e
proveniência HTTP/hash ficam em `data/raw/strava/<snapshot>/`. Uma resposta de
login não gera um segmento fictício com contadores zero.

## Exportação SSP

Arquivo anual: `data/processed/ssp/ssp_capital_<ano>.json`. A raiz contém
`schema_version` (`ssp_local_v1`), `fonte`, `unidade`
(`linha_original_sem_deduplicacao`), `recorte` e `registros`.
A seleção é pela informação municipal disponível na planilha; a certificação
geográfica por polígono continua pendente.

`fonte` registra arquivo, caminho preservado, SHA-256, instante de acesso local,
ano nominal e condições conhecidas. `url_download` e `download_em` permanecem
nulos quando a origem disponível é apenas o arquivo enviado pelo usuário.
A licença não é inferida do nome nem do recebimento local.

| Campo de cada registro | Significado |
|---|---|
| `id_linha` | Identificador rastreável da linha exportada; não é chave de ocorrência única |
| `aba` / `linha` | Posição no arquivo original |
| `chave_bo_candidata_sha256` | Hash de chave candidata composta de delegacia, número e ano do BO; não certifica unicidade nem anonimização definitiva |
| `municipio_ocorrencia` / `municipio_registro` | Municípios disponíveis, mantidos separados |
| `codigo_ibge` | Código municipal disponível na fonte; divergências são sinalizadas |
| `localidade.logradouro` / `numero` / `bairro` | Componentes do endereço disponíveis |
| `localidade.latitude` / `longitude` | Coordenadas convertidas quando válidas; nulas se ausentes/inválidas |
| `localidade.latitude_original` / `longitude_original` | Valores originais para auditoria da conversão |
| `tipo_crime.rubrica` / `natureza_apurada` | Valores brutos de RUBRICA/NATUREZA_APURADA, sem impor a taxonomia antiga |
| `data_ocorrencia` / `data_registro` | Datas normalizadas separadamente; nulas quando indisponíveis/inválidas |
| `data_ocorrencia_original` / `data_registro_original` | Valores originais usados na conversão |
| `hora_ocorrencia` / `periodo_ocorrencia` | Informações temporais da fonte, sem inferir horários ausentes |
| `local.tipo` / `subtipo` | Descrição do local, como via pública/terminal quando esse valor existir na planilha |
| `descr_conduta` | DESCR_CONDUTA disponível na fonte; não derivada do nome do crime |
| `mes_estatistica` / `ano_estatistica` | Referência estatística fornecida, distinta da data da ocorrência |
| `formulas_originais` | Fórmulas das células da linha, atributos OOXML e presença de cache; valores salvos preservados, sem execução ou verificação do cálculo |
| `qualidade.formula_cache_nao_verificado` | A linha possui fórmula com cache não recalculado; deve ser auditada antes de análise |
| `qualidade.coordenadas` | Estado da validação/conversão das coordenadas |
| `qualidade.data_ocorrencia` / `data_registro` | Estado de cada conversão de data |
| `qualidade.fato_fora_ano_arquivo` | Sinaliza divergência entre ano do fato e ano nominal da planilha |
| `qualidade.registro_anterior_fato` | Sinaliza inversão cronológica nas datas disponíveis |
| `qualidade.codigo_ibge_divergente` | Sinaliza código municipal incompatível com a seleção da capital |

O manifesto `ssp_capital_<ano>.manifest.json` resume a exportação;
`reports/ssp_extraction_<ano>.json` contém auditoria detalhada.
Os originais ficam em `data/raw/ssp/`. O recorte, as quantidades efetivas e as
categorias observadas devem ser lidos nesses relatórios, sem presumir completude
pelo ano nominal. Este dicionário não afirma que as quatro planilhas tenham
schemas idênticos ou dados completos.

## Contratos para integração futura

Ainda não há tabela analítica certificada. Os campos futuros devem identificar
segmento, snapshot, janela criminal, cenário espacial, raio, distância à linha,
regra de atribuição, categorias brutas/validadas e status de cobertura. A chave de
contagem exige uma ocorrência auditada; a linha exportada não a substitui.
Cada ocorrência entra em no máximo um segmento por cenário. Os raios permanecem
indefinidos, sem herdar automaticamente 500 m e 800 m do desenho anterior.

Somente cobertura de fonte, categoria, município e período verificada autoriza
interpretar uma contagem ausente como zero observado. Campos nulos não são zeros.
Os contadores all-time não entram em previsão histórica. Dados pessoais e
coordenadas de ocorrências individuais ficam locais; a divulgação exige
agregação e revisão.