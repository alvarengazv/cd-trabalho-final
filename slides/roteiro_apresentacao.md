# Roteiro da apresentação

Duração estimada: 14 minutos. Os tempos incluem transições breves.

## 1. Mobilidade urbana e criminalidade em São Paulo

Tempo: 40 segundos. Apresentar os autores e explicar que o trabalho está na etapa de pré-projeto. O recorte atual substitui a dependência de Strava Metro por dados de entrada do Metrô, mantendo a pergunta sobre mobilidade e criminalidade. Fontes: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf e proposta inicial fornecidos pelo usuário.

## 2. Introdução e problema de pesquisa

Tempo: 60 segundos. A circulação pode se relacionar com o crime por mecanismos distintos: vigilância informal ou oportunidade. Tratar essas explicações como hipóteses concorrentes, não como resultados. A pergunta exige comparar áreas e meses e considerar o contexto urbano. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf. Referências verificadas: Ceccato e Moreira (2021), https://doi.org/10.1007/s10610-020-09462-3. Li e Kim (2023), https://doi.org/10.1177/00111287221114803.

## 3. Recorte e mudança da proposta

Tempo: 60 segundos. O novo desenho prioriza execução com fontes públicas e unidade temporal compatível. A série de entradas mede uso do sistema e pode não capturar circulação de pessoas que não usam o Metrô. Validação com contagens CET depende de disponibilidade, localização e período compatíveis. O recorte inicial considera linhas 1, 2, 3 e 15, condicionado à cobertura dos CSV diários. Não se presume cobertura de linhas concedidas. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf. Referências verificadas: Metrô SP, https://transparencia.metrosp.com.br/dataset/demanda. CET, https://www.cetsp.com.br/media/1113490/relatorio-msvp-2019-revisao-2-junho-22.pdf (2019, compatibilidade futura a verificar).

## 4. Objetivos do trabalho

Tempo: 60 segundos. O objetivo geral é analisar associações e desempenho preditivo, respeitando limitações de dados observacionais. Os objetivos específicos formam uma sequência de entregas verificáveis. Não há compromisso com sinal negativo ou positivo para a relação. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf.

## 5. Fontes, extração e natureza dos dados

Tempo: 90 segundos. Metrô: downloads oficiais, conferir unidade e periodicidade antes de agregar. SSP: ocorrências administrativas, com duplicações, subnotificação e ausência de coordenadas a auditar. IBGE e camadas espaciais contextualizam o entorno. GeoSampa: download ou WFS. OSM: consulta com cache e data de referência, sem fingir que um retrato atual representa todos os anos. CET é validação condicional. SPTrans GTFS permanece opcional. Fontes planejadas no resumo de fluxo fornecido. Referências verificadas: Metrô: https://transparencia.metrosp.com.br/dataset/demanda. SSP: https://www.ssp.sp.gov.br/estatistica/nota-tecnica. IBGE: https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/26565-malhas-de-setores-censitarios-divisoes-intramunicipais.html. GeoSampa: https://download.geosampa.prefeitura.sp.gov.br/PaginasPublicas/_SBC.aspx. OSM: https://www.openstreetmap.org/copyright.

## 6. Tratamento e integração espacial

Tempo: 85 segundos. Padronizar datas, identificadores e categorias. Preservar ausência como ausência, não zero. Definir taxonomia versionada e deduplicação transparente. Trabalhar no CRS EPSG:31983. Os buffers usam 500 metros como análise principal e 800 para sensibilidade. Resolver sobreposição pela estação elegível mais próxima, com regra de desempate determinística. Complexos evitam contar integrações como áreas independentes. Particionar também áreas de população e contexto pela estação mais próxima, sem sobreposição de denominadores. Excluir da atribuição registros sem coordenadas válidas e registrar perdas. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf.

## 7. Fluxo completo e painel mensal

Tempo: 85 segundos. Este é o fluxo planejado, ainda sem ingestão de dados reais. Arquivos brutos permanecem imutáveis. Cada transformação terá registros de origem, regras e testes. A tabela station_month.parquet será a base única para análise e modelagem. Checar chaves únicas, perdas de geolocalização e cobertura antes de avançar. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf.

## 8. Exploração e modelos estatísticos

Tempo: 80 segundos. Separar crime total, patrimonial e violento, conforme taxonomia. Primeiro descrever mapas, séries e dispersões. Estimar Poisson e binomial negativa com diagnóstico de sobredispersão, ajustes de estação e calendário. Os efeitos fixos de estação absorvem controles estáticos. Separar a especificação longitudinal da análise complementar de contexto urbano. Investigar mobilidade ao quadrado e lags de um e dois meses nas duas direções, com especificação adequada à variável resposta. PVAR e Granger são extensões condicionadas à viabilidade. Associação ajustada e precedência temporal não sustentam alegação causal. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf. Referências verificadas: Ceccato e Moreira (2021), https://doi.org/10.1007/s10610-020-09462-3. Moreira e Ceccato (2021), https://doi.org/10.1016/j.jtrangeo.2021.103116. Zhang et al. (2022), https://doi.org/10.1016/j.apgeog.2022.102666.

## 9. Previsão de crimes e perfis urbanos

Tempo: 95 segundos. Prever t+1 usando apenas variáveis conhecidas no instante da previsão, respeitando o atraso de publicação. O split usa o ano do alvo: alvos 2022–2023 para treino, 2024 para validação e 2025 para teste. Descartar origens sem histórico suficiente e sem alvo observado. Comparar baseline de persistência e sazonal com Random Forest e HistGradientBoosting. Avaliar MAE, RMSE e deviance de Poisson quando aplicável. Ajustar transformações apenas no treino. KMeans é uma análise descritiva distinta, com padronização e silhouette. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf e operacionalização do protocolo.

## 10. Repositório e reprodutibilidade

Tempo: 65 segundos. A estrutura local prepara as fases seguintes. Python com uv, pandas, DuckDB, GeoPandas, statsmodels e scikit-learn formam a stack. AGENTS.md e configurações registram decisões metodológicas. Git versiona código e documentação, com remoto a configurar. Dados restritos ou volumosos permanecem fora do Git. Metadados registram URL, data, licença e hash. IA auxilia engenharia e documentação, enquanto a dupla aprova decisões científicas. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf.

## 11. Cronograma proposto

Tempo: 65 segundos. O cronograma é relativo ao início aprovado e depende da auditoria de disponibilidade. A prova de conceito limita-se a duas ou três estações e alguns meses antes da escala. O presente marco entrega somente pré-projeto e estrutura. Se houver restrição de tempo, preservar painel, exploração, um modelo estatístico, um modelo de ML e clustering. Cortar primeiro dashboard e fontes ou métodos opcionais. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf, com duração relativa proposta de oito semanas.

## 12. Contribuições esperadas e limites

Tempo: 75 segundos. A pretensão é produzir evidência reproduzível sobre associações locais e verificar a utilidade de previsão mensal. Não há dados analisados nem resultados empíricos nesta etapa. As principais ameaças são diferenças de cobertura, subnotificação, localização incompleta e confusão entre uso do metrô e circulação real. Contexto urbano estático requer cuidado na interpretação histórica. Encerrar destacando que disponibilidade e qualidade orientarão a continuidade. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf e Pr_Projeto.pdf. Referências verificadas: Antecedente próximo: Delevedove (2026), https://doi.org/10.11606/D.55.2026.tde-06072026-145037. A proposta não reivindica novidade absoluta na integração entre mobilidade e criminalidade.
