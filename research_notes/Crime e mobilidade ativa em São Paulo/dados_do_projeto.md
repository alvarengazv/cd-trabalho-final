# Perfil empírico dos dados do próprio projeto (para confronto com a literatura)

Gerado em 23/11/2026 a partir de `data/interim/ssp/ssp_bo_2022_2026.parquet` (scripts `build_ssp_table` e `build_bo_table`) e de `data/processed/strava/segmentos_busca_ampliada_api.csv`. Unidade SSP: **BO candidato** (delegacia + NUM_BO + ANO_BO), um grupo por BO pela hierarquia (Violência grave (homicídio, latrocínio, tentativa, sequestro) > sexual > roubo de veículo > roubo > carga/banco > lesão dolosa > furto de veículo > furto > trânsito > atividade policial > outros culposos; ver `src/analysis/taxonomy.py`). Ano = ano da **data do fato**, juntando os cinco arquivos (cada arquivo é organizado pelo ano de registro; ~1,5% dos fatos de um ano só aparecem no arquivo do ano seguinte). Estas são contagens do projeto, não estatísticas oficiais.

## SSP — composição e cobertura

- 2.264.755 linhas da capital (2022–2026; 2026 só até 30/09/2026) → 2.254.139 BOs candidatos. 10.299 BOs (0,5%) têm mais de uma natureza; 716 têm data ou coordenada divergente entre linhas (excluídos do mapa).
- A base **não é só crime**: inclui sinistros de trânsito culposos (65.999 BOs), indicadores de atividade policial — tráfico, porte e apreensão de entorpecentes e porte de arma (33.849) — e outros culposos (3.487). A grade de crimes anterior do projeto somava tudo isso.
- Naturezas presentes (31 grafias, 24 após normalizar acentos/maiúsculas): furto-outros, roubo-outros, furto/roubo de veículo, lesão corporal dolosa, homicídio doloso, tentativa, latrocínio, lesão seguida de morte, estupro, estupro de vulnerável, extorsão mediante sequestro, roubo/furto de carga, roubo a banco, trânsito, entorpecentes, porte de arma, culposos. Ausentes: estelionato, violência doméstica como natureza própria, ameaça, celular como natureza (celular é base separada da SSP).
- **Atividade policial quase ausente em 2022** (1.240 BOs, 2% com coordenada) contra ~7–8 mil/ano em 2023–2026 → quebra de série coerente com a publicação BO a BO iniciada em 2023 e com a migração RDO→SPJ de 2022.
- Coordenada utilizável (plausível e dentro do limite IBGE 2022): ~80% dos BOs em 2022–2025 e 87% em 2026. Por grupo: roubo 88%, furto 79%, roubo de veículo 90%, trânsito 97%, lesão dolosa 51%, **violência grave 76% (2022) → 58% (2026)**, **violência sexual 0%** (coordenada 0,0 e logradouro "VEDAÇÃO DA DIVULGAÇÃO DOS DADOS RELATIVOS…" em 181.104 BOs). Mapas de violência sexual e, em parte, de violência grave e lesão dolosa são, portanto, inviáveis ou enviesados.
- Em 2022 a cobertura de coordenadas sobe de 76% (jan) a 82% (jun) e estabiliza — consistente com a transição para o SPJ concluída em abril/2022 descrita pela SSP.
- Linhas sem coordenada caem de ~12% (2022–2024) para 1,2% no arquivo 2026; zeros sobem de 8% para 10,7%. Comparar mapas entre anos mistura mudança de crime com mudança de geocodificação/supressão.
- Tipo de local: `DESCR_TIPOLOCAL` só existe em 2025–2026; `DESCR_SUBTIPOLOCAL` existe em todos os anos (com grafias "Via Pública"/"Via pública"). O filtro de via pública do piloto anterior só funcionava em 2025. Proporção em via pública (subtipo): roubo 90%, furto 71%, veículos ~88%, lesão dolosa 46%, violência grave 55%, sexual 11%.
- Hora disponível em 66% dos BOs; período textual em 21–43% das linhas.

## SSP — confronto com a tabela oficial da SSP (capital)

Gabarito: tabela oficial da SSP-SP para o município de São Paulo, obtida da API pública que alimenta a página oficial "Números sem Mistério → Dados Mensais" (<https://www.ssp.sp.gov.br/estatistica/dados-mensais>), requisição `GET https://www.ssp.sp.gov.br/v1/OcorrenciasMensais/RecuperaDadosMensaisAgrupados?ano={ano}&grupoDelito=6&tipoGrupo=MUNICÍPIO&idGrupo=565`, acesso em 23/11/2026 (valores e método em `ssp_oficial_capital.md`). Unidade oficial: ocorrências (ou vítimas, quando indicado), pelo mês de registro. Imprensa e notas da Prefeitura ficam só como complemento. **Revisão de 23/11/2026 (rodada 2):** as linhas abaixo substituem a versão que usava notas da SMSU e imprensa como referência.

| Indicador | Projeto (BOs, data do fato) | Oficial (SSP, Dados Mensais) | Leitura |
|---|---|---|---|
| Roubo-outros 2023 / 2024 / 2025 | 129.895 / 112.638 / 96.146 | Roubo – outros: 130.499 / 112.914 / 96.638 | Razão 0,995 / 0,998 / 0,995; mesma tendência. A versão anterior comparava com "roubos em geral" (133.324 / 115.172 / 98.358, com banco e carga) e registrava diferença de 2–3%, que era sobretudo de escopo. |
| Roubo Jan–Set 2025→2026 | 74.361 → 62.420 (−16,1%) | 74.887 → 63.401 (−15,3%) | Razão 0,993 / 0,985. Coerente. A soma das notas da SMSU (76.188 → 64.306, −15,6%) é de roubos em geral; a Crime Brasil (−18%) conta a rubrica art. 157 inteira (fonte secundária). |
| Furto-outros 2023 / 2024 / 2025 | 250.318 / 240.650 / 248.794 (−3,9%; +3,4%) | 250.825 / 241.369 / 250.168 (−3,8%; +3,6%) | Razão 0,998 / 0,997 / 0,995. O furto oscila (caiu em 2024, subiu em 2025), sem a queda forte do roubo. |
| Furto Jan–Set 2025→2026 | 187.365 → 172.685 (−7,8%) | 188.976 → 178.022 (−5,8%) | Mesma direção; 178.022 agora **confirmado em fonte oficial**. Razão 0,991 / 0,970: a razão menor em 2026 é compatível com o critério de data (fatos de 2026 ainda não registrados até 30/09), hipótese não testada. |
| BOs com homicídio doloso 2024 / 2025 | 470 / 490 (+4,3%) | 481 / 501 ocorrências (+4,2%); 498 / 530 vítimas (+6,4%) | Razão 0,98 / 0,98 sobre ocorrências. Alta em 2025 na capital; a queda divulgada pelo governo é do estado. Os 481 → 501 da Crime Brasil coincidem com as ocorrências oficiais. |
| Homicídio doloso Jan–Set 2025→2026 | 369 → 327 (−11,4%) | 376 → 339 ocorrências (−9,8%); 402 → 354 vítimas (−11,9%) | Coerente. O Correio da Manhã noticiara 338 × 376. |
| BOs com latrocínio 2024 | 51 | 52 ocorrências / 53 vítimas; soma jan–jul 2024 = 31 | Razão 0,98. **Confirmado pela fonte oficial:** os "31" divulgados são o acumulado de jan–jul/2024, não o total anual. Em 2025, 39 (−25%). |
| Estupro + vulnerável Jan–Set 2025→2026, por **data do fato** | Grupo sexual 1.965 → 2.041 (+3,9%); natureza estupro 521 → 523 | Total de estupro 2.204 → 2.458 (+11,5%), mês de registro; inclui estupro de vulnerável (confirmado) | **Explicado pelo critério de data (registro × fato).** |
| Idem, por **data de registro** (BO único com natureza "estupro") | 2.191 → 2.436 (+11,2%) | 2.204 → 2.458 (+11,5%) | Razão 0,99. Contando pela data de registro, o projeto reproduz a alta oficial. Pela data do fato, a alta é menor porque parte dos fatos de 2026 ainda não foi registrada e parte dos registros de 2026 refere-se a fatos antigos. Declarar o critério em qualquer comparação temporal de crimes sexuais. |
| Pico horário do roubo | 20h (8,0%), 21h (7,6%), 22h (7,2%); segundo pico 5h (5,2%) | Pico 20–21h; pico às 5h na periferia | Coerente. |
| Pico horário do furto | 18h (6,3%), 19h (6,1%); dia comercial 10–17h ~5%/h | — | Furto é diurno/comercial, roubo é noturno. |
| Roubo por dia da semana | sex 16,2% ... dom 12,5% | Fim de semana proporcionalmente menor | Coerente (domingo é o menor). |
| Distritos com mais roubo 2023–25 | República, Capão Redondo, Campo Limpo, Grajaú, Pinheiros, Itaim Bibi, Jd. Ângela, Sé | Roubo de celular liderado por DPs periféricos (Capão Redondo, Campo Limpo) | Coerente: roubo é bimodal centro + periferia sul. |
| Distritos com mais furto 2023–25 | República, Pinheiros, Sé, Consolação, Brás, Itaim Bibi, Bela Vista | Furto de celular no centro/sudoeste | Coerente. |
| Violência grave 2023–25 | Grajaú, Jd. São Luís, Jd. Ângela, Capão Redondo, Campo Limpo, Cid. Tiradentes, Brasilândia | Mapa da Desigualdade: homicídios na periferia | Coerente; padrão oposto ao do Strava. |

## Strava — perfil dos 20.423 IDs coletados (API, 27/10–13/11/2026)

- 20.415 HTTP 200 (8 × 404). 13.935 Ride, 6.480 Run; nenhum Walk/outros (a busca web só oferece Run/Ride).
- Anomalias: 21 segmentos com `effort_count` negativo; 112 com tentativas < atletas (impossível se cada atleta tem ≥ 1 tentativa) → excluídos. Comprimentos de 0 a 201,7 km; 1.526 segmentos > 20 km. Campo `state` inclui "Goiás" e outros → o rótulo textual "São Paulo" não garante o município; recorte geométrico obrigatório.
- Correlação de postos (Spearman) entre tentativas e atletas: **0,967**; índice 60/40 vs tentativas sozinhas: 0,994; 60/40 vs 50/50: 0,9996. Os pesos do índice quase não alteram a ordenação.
- Viés de idade: Spearman(tentativas acumuladas, anos desde a criação) = 0,22; após anualizar (tentativas/ano), 0,03. Segmentos criados de 2011 a 2026.
- Mediana de tentativas: Ride 4.565, Run 1.964; razão tentativas/atleta mediana 4,6 (p99 50,5; máx. 619 — voltas repetidas em circuitos).
- O endpoint `/segments/explore` retornou HTTP 401 nas 8 tentativas (requer Extended Access); nenhuma descoberta por células foi obtida.
- Respostas contêm campos do atleta autenticado e de "local legend" (IDs de atletas) → dados pessoais; não publicar.
