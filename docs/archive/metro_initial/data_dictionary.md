# Dicionário proposto — ainda sem dados

Unidade: complexo-estação × mês, janeiro/2022–dezembro/2025. Cada arquivo representa
um raio (500 m principal; 800 m sensibilidade). Chave única: `station_id, year_month`.
Se os cenários forem empilhados, acrescentar `radius_m` à chave. Nenhum schema bruto
foi auditado. Os nomes abaixo são **contratos de saída propostos**, não campos
alegadamente existentes nas fontes.

| Campo | Tipo proposto | Significado / regra |
|---|---|---|
| station_id | string | ID estável do complexo, definido em cadastro versionado; não nome livre |
| station_name | string | Nome legível do complexo |
| year_month | date | Primeiro dia do mês de referência |
| radius_m | int | 500 ou 800; documentado também no metadado do arquivo |
| metro_entries | float nullable | Total mensal de entradas apenas se a unidade da fonte permitir soma |
| entries_daily_mean | float nullable | Média diária observada, explicitando tipo de dia e cobertura |
| days_with_data / days_expected | int nullable | Cobertura temporal da fonte, sem presumir dias sem registros como zero |
| metro_coverage_status | category | complete, partial, missing, not_operating, unknown |
| ssp_coverage_status | category | complete, partial, missing, unknown; inclui competência e categorias auditadas |
| station_active | bool nullable | Operação do complexo naquele mês, após auditoria |
| crime_property | int nullable | Ocorrências únicas patrimoniais selecionadas |
| crime_violent | int nullable | Ocorrências únicas violentas selecionadas, mutuamente exclusivas das patrimoniais |
| crime_total | int nullable | Soma das duas categorias; não representa toda criminalidade municipal |
| crime_cellphone | int nullable | Subconjunto de crime_property; jamais adicionado novamente ao total |
| crime_day / crime_night / crime_time_unknown | int nullable | Partição por horário da ocorrência após protocolo; não implica medição de fluxo horário |
| resident_population | float nullable | População Censo2022 ponderada pela proporção de área na região de influência |
| population_density | float nullable | Habitantes por km² na área efetivamente usada |
| poi_count / commercial_poi_count | int nullable | POIs deduplicados de snapshot OSM datado |
| restaurant_count / bar_count / bus_stop_count | int nullable | Subconjuntos de POIs; não somar novamente ao total |
| street_length | float nullable | Comprimento em metros da rede selecionada, sem duplicar arestas |
| intersection_density | float nullable | Cruzamentos por km²; regra de simplificação documentada |
| metro_entries_log | float nullable | log1p de entradas válidas; não preencher nulos com zero |
| mobility_lag_1 / mobility_lag_2 | float nullable | Entradas em meses-calendário anteriores dentro do mesmo complexo |
| crime_lag_1 / crime_lag_2 | int nullable | Total criminal em meses-calendário anteriores; lacunas continuam nulas |
| rolling_crime_3m / rolling_mobility_3m | float nullable | Janela t,t−1,t−2, sem observar t+1 |
| target_month | date nullable | Mês t+1; guia do particionamento preditivo |
| crime_total_next_month | int nullable | Alvo t+1; não existe em dezembro/2025 sem fonte2026 |
| year / month | int | Componentes da data de referência; calendário futuro conhecido pode ser usado |

Campos opcionais (não bloquear MVP): `rain_mm`, `temperature`, validação CET e
acessibilidade GTFS. Informar versões e datas de referência de cada fonte estática.

## Integridade e ausências

Zero exige cobertura observada e validada da fonte, categoria e mês. Nulo significa
indisponibilidade, falha, estação inativa ou cobertura insuficiente, distinguida pelas
flags. Limiares serão definidos após auditoria; não há imputação automática. Crimes
sem coordenadas, naturezas desconhecidas e duplicatas ficam em relatórios de
exclusão, nunca desaparecem silenciosamente. O total exige as duas categorias
cobertas; não somar apenas a parcela disponível.

Para múltiplas naturezas em um BO, a regra de seleção/hierarquia e chave de
ocorrência dependem de auditoria e aprovação humana da taxonomia. O mapeamento
bruto em `configs/crime_taxonomy.yml` permanece vazio e bloqueado.

## Proveniência planejada

Cada coleta: fonte, URL do recurso, data/hora UTC, tamanho, SHA-256, licença/termos,
competência, unidade, schema, versão do código e status de cobertura. A documentação
de um portal não prova a disponibilidade do dado necessário. Cadastro de complexos
precisa tratar integrações, renomeações, inaugurações, concessões e unidades de
contagem, sem somar medidas duplicadas de uma mesma transferência.
