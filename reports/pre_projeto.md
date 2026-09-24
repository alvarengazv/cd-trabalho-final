# Mobilidade urbana e criminalidade em São Paulo

## Análise espaço temporal das áreas de influência das estações do Metrô entre 2022 e 2025

Pré-projeto de Ciência dos Dados

Élcio Costa Amorim Neto e Guilherme Alvarenga de Azevedo

Divinópolis, MG
Setembro de 2026

## 1 Introdução

A circulação de pessoas pode favorecer a vigilância informal dos espaços públicos e, simultaneamente, ampliar a disponibilidade de alvos para crimes de oportunidade. Essa tensão motiva a investigação da relação entre mobilidade urbana e criminalidade. A ideia dos “olhos na rua”, associada a Jane Jacobs (1961), oferece uma interpretação possível, mas não autoriza pressupor que maior movimento sempre corresponde a menor criminalidade. Os padrões podem variar conforme o tipo de ocorrência e as características urbanas.

Este projeto propõe investigar associações entre entradas de passageiros no Metrô e registros policiais nas áreas de influência das estações situadas no município de São Paulo, de janeiro de 2022 a dezembro de 2025. A unidade de observação será estação ou complexo metroviário por mês. O período permite estudar uma janela posterior às restrições mais intensas de 2020 e 2021, sem pressupor que a recuperação da mobilidade foi homogênea ou que todas as bases já estejam completas.

As entradas nas estações serão utilizadas como proxy de intensidade de circulação humana no entorno, e não como medição direta do fluxo total de pedestres. O desenho substitui a dependência de acesso ao Strava Metro por arquivos públicos de demanda do Metrô. Contagens da CET, quando compatíveis no espaço e no tempo, serão utilizadas para investigar a validade desse proxy. A proposta é reproduzir e estender uma linha de pesquisa já existente sobre transporte, ambiente urbano e crime, sem alegar ineditismo da relação estudada.

Ceccato e Moreira (2021) constituem um antecedente direto sobre furtos e roubos no Metrô de São Paulo; Moreira e Ceccato (2021) orientam a discussão de precedência temporal. Li e Kim (2023) e Zhang et al. (2022) apoiam a consideração conjunta de passageiros e contexto urbano. Delevedove (2026) aproxima mobilidade e criminalidade na Região Metropolitana e reforça a distinção entre população residente e população ambiente. A contribuição proposta concentra-se no painel mensal de áreas de estações, na janela de 2022 a 2025 e na comparação entre associação e previsão.

## 2 Descrição do problema e perguntas de pesquisa

O problema consiste em integrar fontes com unidades, coberturas e frequências distintas sem confundir passageiros, população residente, pedestres e pessoas efetivamente expostas ao crime. Também é necessário evitar que áreas sobrepostas de estações contabilizem a mesma ocorrência várias vezes e que a disponibilidade futura de informações contamine a avaliação preditiva.

Pergunta principal: existe associação entre a intensidade de circulação, aproximada pelas entradas de passageiros, e a incidência de registros criminais nas áreas de influência das estações do Metrô de São Paulo, e existem associações temporais defasadas entre essas variáveis?

As perguntas secundárias são: a associação difere entre furtos, roubos e crimes violentos? Há indícios de não linearidade? O histórico de mobilidade acrescenta informação à previsão de crimes e o histórico de crimes antecede mudanças na mobilidade? Existem perfis de áreas com características semelhantes? A composição dos crimes por período do dia varia entre áreas com diferentes níveis de circulação?

## 3 Hipóteses

- H1: maior circulação poderá estar associada a menor incidência de determinados crimes violentos, de modo compatível com vigilância informal, mas também a maior incidência de furtos, de modo compatível com oportunidades de vitimização.
- H2: a associação poderá ser não linear; serão comparados termos linear e quadrático da mobilidade, sem presumir previamente um ponto de inflexão.
- H3: mobilidade nos meses anteriores poderá acrescentar informação à análise de crimes no mês corrente, e crimes anteriores poderão acrescentar informação à análise da mobilidade. Serão examinadas defasagens de um e dois meses em ambas as direções.
- H4: áreas de estações poderão formar grupos com diferentes combinações de circulação, registros criminais, população e ambiente urbano. Os nomes dos grupos serão definidos após a análise.
- H5: a composição diurna e noturna dos registros poderá diferir entre áreas. Essa comparação não será apresentada como associação com fluxo horário, pois a disponibilidade de entradas diárias não implica disponibilidade de circulação por hora.

As hipóteses são expectativas a testar. Resultados nulos, sinais opostos ou desempenho preditivo inferior ao baseline serão reportados e não constituirão falha do projeto.

## 4 Objetivos

### 4.1 Objetivo geral

Analisar a associação espaço temporal entre a circulação aproximada pelas entradas do Metrô e os registros criminais nas áreas de influência das estações de São Paulo entre 2022 e 2025, considerando contexto urbano, heterogeneidade entre tipos de crime e capacidade de previsão mensal.

### 4.2 Objetivos específicos

- Documentar e integrar dados públicos de mobilidade, registros criminais, população e ambiente urbano em um painel reproduzível.
- Avaliar completude, consistência temporal, coordenadas e limites de interpretação de cada fonte.
- Atribuir cada ocorrência a uma única estação ou complexo e comparar áreas de influência de 500 e 800 metros.
- Descrever padrões espaciais, sazonais e diferenças por categoria de crime.
- Estimar associações ajustadas e defasadas com modelos de contagem, incluindo a possibilidade de não linearidade.
- Comparar previsões para o mês seguinte com um baseline simples, usando separação cronológica dos dados.
- Identificar perfis de áreas por agrupamento e avaliar a estabilidade dos principais resultados.
- Disponibilizar documentação, código e resultados agregados compatíveis com as condições de uso das fontes.

## 5 Delimitação e viabilidade

Serão elegíveis estações ou complexos dentro do município de São Paulo que disponham de localização verificável e registros de demanda compatíveis com o período estudado. A presença de uma estação no mapa da rede não garante sua inclusão: linhas concedidas, mudanças operacionais, inaugurações e diferentes critérios de contabilização poderão limitar a amostra. A lista final será definida por auditoria de cobertura, antes da modelagem, e terá exclusões justificadas.

O alvo é uma janela de 48 meses, não uma promessa de painel completo para todas as estações. Meses anteriores à abertura serão estruturalmente inelegíveis. Falhas de extração ou cobertura não serão convertidas em zero. Uma análise de sensibilidade utilizará o subconjunto com cobertura estável e, se necessário, a janela de 2022 a 2024.

O primeiro marco de execução futura será uma prova de conceito com duas ou três estações e poucos meses. Ela verificará acesso às fontes, identificação de complexos, compatibilidade de datas e coordenadas e possibilidade de produzir as contagens. A ampliação dependerá dessa verificação. Esta entrega compreende o pré-projeto, sua apresentação e a estrutura inicial; nenhuma análise empírica é apresentada como concluída.

## 6 Bases e natureza dos dados

### 6.1 Metrô de São Paulo

Arquivos oficiais de demanda fornecerão entradas por estação e dia, quando disponíveis, agregadas em totais mensais e médias dos dias observados. São dados tabulares longitudinais com identificadores categóricos, datas e contagens numéricas não negativas. Serão registrados os dias esperados, os dias com informação e a cobertura mensal. Não será extrapolado automaticamente um mês incompleto. A unidade e a metodologia de cada recurso serão conferidas: médias, milhares de passageiros, entradas e transferências não serão tratados como grandezas equivalentes.

### 6.2 SSP de São Paulo

Bases oficiais de boletins ou ocorrências fornecerão natureza, município, data de ocorrência e, quando disponíveis, horário e coordenadas. Os dados combinam categorias nominais, datas, horários e números reais geográficos. A data de ocorrência será priorizada; data de registro não será substituída silenciosamente. A disponibilidade dos campos e a unidade de cada linha serão verificadas por recurso.

Um boletim pode aparecer em múltiplas linhas ou arquivos, e registros de boletins não equivalem automaticamente às estatísticas oficiais de crimes. Antes das contagens, será definido um identificador de ocorrência e um protocolo para múltiplas naturezas, vítimas e objetos. A seleção se restringirá às categorias documentadas. Caso as bases acessíveis se restrinjam a recortes temáticos, como celulares ou veículos, o desfecho e o título das análises serão restringidos explicitamente a esse universo; não serão estimados furtos ou roubos gerais a partir desses subconjuntos. As hipóteses relativas a grupos sem cobertura serão registradas como não testadas. O nome crime_total designará o total de ocorrências elegíveis desse universo, e não toda a criminalidade do município.

### 6.3 IBGE e GeoSampa

O Censo 2022 fornecerá malhas de setores e atributos populacionais; o GeoSampa fornecerá limites municipais, estações e camadas urbanas oficiais. As geometrias são vetoriais, e os atributos incluem códigos categóricos, contagens e indicadores contínuos. Os códigos dos setores serão preservados como texto. A malha e a tabela censitária deverão corresponder à mesma versão. A população de 2022 será tratada como referência estática, sem inventar estimativas mensais para 2023 a 2025.

### 6.4 OpenStreetMap e CET

O OpenStreetMap fornecerá pontos de interesse, rede de ruas e indicadores de acessibilidade, mediante consultas delimitadas com OSMnx e cache local. São geometrias e atributos categóricos, posteriormente agregados em contagens, comprimentos e densidades. O instante da extração será documentado: uma fotografia atual não será apresentada como retrato fiel de cada mês histórico.

As contagens observacionais da CET terão papel de validação complementar do proxy. A comparação exigirá proximidade espacial, dias e faixas horárias compatíveis. Serão examinados dispersão, correlação e sensibilidade à localização. Uma amostra pequena ou não representativa não validará automaticamente o proxy para toda a rede. Se não houver dados adequados, a validação será registrada como não realizada, mantendo essa limitação explícita.

### 6.5 Extensões condicionais

SPTrans por GTFS, clima, feriados e eventos poderão acrescentar controles, se houver informação histórica compatível. A API operacional em tempo real não substituirá uma série de 2022 a 2025. A Pesquisa Origem e Destino poderá apoiar uma extensão sobre população ambiente, mas não fornecerá, sozinha, uma série mensal histórica. Essas extensões, PVAR e dashboard não condicionam a entrega principal.

## 7 Metodologia

### 7.1 Extração e proveniência

Serão priorizados downloads oficiais em CSV, XLSX e formatos geográficos. Camadas vetoriais do GeoSampa poderão ser obtidas por download ou WFS, com descoberta de camadas via GetCapabilities e obtenção por GetFeature; WMS servirá à visualização, não substituirá os dados vetoriais necessários aos cálculos. Cada recurso terá URL, entidade responsável, data de acesso, período coberto, licença ou restrição conhecida, tamanho, versão e hash SHA-256 registrados em manifesto. A confirmação de uma página pública não será tomada como prova de que todos os arquivos ou campos necessários estão disponíveis.

Os originais serão preservados em data/raw, sem edição. Arquivos grandes e microdados não entrarão no versionamento. pandas e PyArrow serão usados na leitura e conversão, requests no acesso HTTP, GeoPandas nas camadas espaciais e DuckDB em consultas analíticas. Dados tabulares serão armazenados em Parquet e geográficos em GeoParquet.

### 7.2 Tratamento e qualidade

Serão padronizados nomes de estação, acentuação, identificadores, datas, separadores decimais e unidades. Um cadastro de correspondência ligará estações e complexos, com validade temporal e critérios para transferências. Só serão somadas entradas de componentes quando a documentação permitir afastar dupla contagem. Registros duplicados serão identificados pela chave oficial quando existente; na ausência dela, a chave composta e as colisões serão auditadas.

Coordenadas ausentes, invertidas, fora do município, no ponto zero ou incompatíveis com a documentação serão sinalizadas e quantificadas. Não haverá geocodificação especulativa de endereços. As perdas serão descritas por período e categoria. Valores extremos serão investigados; sua exclusão não será automática. Ausências serão distinguidas de zero observado, e exclusões serão registradas em relatório.

Uma taxonomia versionada definirá categorias antes da análise. A proposta inicial separa furtos e roubos patrimoniais de homicídio doloso, latrocínio e lesão corporal dolosa. Latrocínio pertencerá apenas ao grupo violento. Furtos e roubos de celular serão subconjuntos, não parcelas adicionais do total. O mapeamento para os rótulos efetivos da SSP e a regra para ocorrências com múltiplas naturezas serão validados pela dupla antes da contagem. O conjunto principal utilizará categorias mutuamente exclusivas; análises de múltiplos marcadores serão identificadas separadamente.

### 7.3 Integração espacial

As geometrias serão reprojetadas para SIRGAS 2000 / UTM zona 23S, EPSG:31983, antes de calcular distâncias em metros. Serão formadas áreas de influência de 500 metros para a análise principal e 800 metros para sensibilidade. O ponto representativo de cada complexo terá fonte e critério documentados.

Cada ocorrência será atribuída ao complexo elegível mais próximo, se a distância for de até 800 metros. Empates serão resolvidos por identificador estável e contabilizados na auditoria. A análise de 500 metros manterá apenas atribuições cuja distância não exceda 500 metros. Assim, uma ocorrência entrará uma única vez em cada cenário; ocorrências fora do alcance serão excluídas dessa amostra, sem serem apagadas da base limpa.

Para coerência dos denominadores, população e contexto serão calculados sobre áreas de influência particionadas pela estação mais próxima, recortadas pelo raio e pelo limite municipal. A população será estimada pela soma da população de cada setor multiplicada pela fração de sua área dentro da área de influência. Essa aproximação supõe distribuição uniforme no setor e terá limitações documentadas. Indicadores baseados em buffers circulares integrais, caso utilizados em sensibilidade, serão explicitamente distinguidos dos territórios exclusivos. Interseções e perdas serão inspecionadas também no QGIS.

### 7.4 Painel e construção de variáveis

O produto técnico central previsto é station_month.parquet. A chave será station_id e year_month; o cenário espacial será identificado em arquivos separados ou por uma coluna radius_m incorporada à chave. Cada linha reunirá entradas, cobertura das fontes, contagens por categoria, população, pontos de interesse, rede viária e calendário. O dicionário especificará nomes, tipos, unidades, nulabilidade e origem.

Serão construídas defasagens de um e dois meses dentro de cada estação e médias móveis de três meses usando apenas informações já disponíveis. O calendário será regularizado antes das defasagens, para que a linha anterior não seja confundida com o mês anterior quando houver lacunas. Contagens zero só serão produzidas quando a fonte cobrir aquele período e não houver ocorrências elegíveis. A população residente será controle contextual; taxas por habitantes serão complementares e não medidas exatas de risco para passageiros ou pedestres.

### 7.5 Análise exploratória e visualização

Serão produzidos mapas de estações e áreas de influência, distribuição agregada de ocorrências, séries mensais de mobilidade e crimes, dispersões por categoria, matriz de correlação e heatmap estação por mês. Pearson e Spearman serão ferramentas descritivas, acompanhadas da avaliação das distribuições e das tendências comuns. Mapas de agrupamentos completarão a caracterização urbana.

Matplotlib será usado para figuras estáticas, Plotly para exploração interativa, Folium para mapas e QGIS para inspeção geográfica e composição cartográfica. Toda figura informará período, unidade, fonte e tratamento de ausências. Mapas públicos serão agregados e evitarão a exposição de coordenadas individuais de ocorrências. A análise diurna e noturna dependerá da qualidade dos horários; o protocolo proposto separa 06h00–17h59 e 18h00–05h59, mantendo horário desconhecido em categoria própria e verificando sensibilidade dos cortes.

### 7.6 Estatística e relações temporais

Serão ajustados modelos de contagem Poisson e, quando houver sobredispersão relevante, Binomial Negativa. A especificação considerará mobilidade contemporânea, defasagens de um e dois meses, eventual histórico de crimes e efeitos de estação e calendário. O termo quadrático da mobilidade, preferencialmente transformada por log1p e centralizada, permitirá avaliar curvatura sem equiparar associação a efeito causal. A forma funcional final dependerá de diagnóstico de distribuição, convergência e estabilidade.

Efeitos fixos de estação absorvem características constantes, como população censitária e muitos atributos urbanos. Por isso, uma especificação longitudinal estimará associações dentro das estações com efeitos de estação e mês calendário; uma especificação complementar entre áreas ou com efeitos correlacionados investigará controles estáticos. Esses coeficientes não serão apresentados como se fossem simultaneamente identificados no mesmo modelo com efeitos fixos completos. Mobilidade não será imposta como offset no modelo principal, pois isso fixaria sua elasticidade em um; será uma covariável estimada.

Serão examinados resíduos, sobredispersão, autocorrelação e sensibilidade à inclusão de defasagens. Erros padrão agrupados por estação serão considerados, com cautela quanto ao número de unidades. Modelos com desfecho defasado e painel curto poderão apresentar viés; servirão como análise complementar. Moran e LISA serão opcionais, mediante definição da matriz de vizinhança e correção para comparações múltiplas quando cabível.

Na direção inversa, a mobilidade será a variável resposta em uma regressão de log1p das entradas mensais, com histórico da própria mobilidade, crimes defasados e efeitos de estação e calendário. Serão avaliados resíduos e estabilidade; diferenças nas escalas impedirão comparar diretamente seus coeficientes com os dos modelos de crime. Correlação cruzada e modelos de defasagens serão exploratórios. PVAR ou testes de precedência de Granger dependerão de tamanho amostral, estacionariedade, escolha de defasagens e diagnóstico. Com no máximo 48 meses por estação, não serão um requisito de conclusão. Precedência preditiva não estabelece causalidade; fatores omitidos, simultaneidade, policiamento e mudanças de registro continuarão sendo explicações possíveis.

### 7.7 Aprendizado de máquina e avaliação

A tarefa será prever a contagem de ocorrências elegíveis de uma estação no mês seguinte, com análises separadas por categoria quando viáveis. No instante de previsão, somente informações disponíveis até o mês de origem poderão ser usadas. Entradas ou crimes do mês alvo não serão atributos. A aplicação pressupõe que os dados do mês de origem já estejam publicados; se houver atraso, as variáveis serão recuadas até o último mês disponível e o atraso será documentado.

O baseline principal repetirá a contagem do mês anterior. Para avaliar a informação incremental da mobilidade, cada família de modelos será comparada com e sem esses atributos, mantendo a mesma amostra, divisões e métricas. Serão comparados modelos de contagem, Random Forest e HistGradientBoosting, com complexidade compatível com a amostra. Os atributos incluirão históricos, médias móveis, mobilidade, contexto e calendário conhecido. Transformações e imputação serão ajustadas somente no treino. Características urbanas extraídas após 2025 não serão usadas para alegar uma previsão prospectiva histórica: entrarão apenas em análise retrospectiva identificada, ou serão excluídas do experimento principal se não houver versão histórica.

A separação seguirá o ano do mês alvo: treino com alvos em 2022–2023, validação em 2024 e teste final em 2025. Por exemplo, dezembro de 2023 como origem e janeiro de 2024 como alvo pertence à validação. Dezembro de 2025 não será origem de uma amostra rotulada, pois seu alvo está fora da janela. Meses iniciais sem histórico suficiente serão inelegíveis. Todas as estações de um mesmo mês alvo pertencerão à mesma partição.

O teste de 2025 será consultado uma vez após a seleção na validação. O procedimento poderá reajustar o modelo escolhido com alvos até dezembro de 2024 e avaliar previsões mensais de um passo em 2025; os valores efetivamente observados de meses anteriores de 2025 poderão compor os atributos das previsões seguintes, simulando atualização mensal, sem retreinar ou escolher hiperparâmetros pelo teste. Serão reportados MAE, RMSE e desvio de Poisson, com R² auxiliar. Previsões estritamente positivas serão exigidas para o desvio de Poisson, documentando qualquer piso numérico. Serão comparadas métricas globais e por estação, para que áreas de alto volume não ocultem diferenças.

### 7.8 Agrupamento e robustez

KMeans com padronização será aplicado a indicadores agregados de mobilidade, crimes, população e ambiente urbano. A escolha do número de grupos considerará silhouette, tamanho dos grupos, estabilidade entre inicializações e interpretação substantiva. Não serão atribuídos rótulos de risco a indivíduos. O agrupamento será descritivo e não será avaliado como se fosse um modelo de previsão.

As análises centrais serão comparadas entre 500 e 800 metros, categorias patrimoniais e violentas, períodos de cobertura estável, e cenários com e sem extremos justificados. Serão registradas mudanças de sinal, magnitude e desempenho, e não apenas resultados favoráveis às hipóteses.

## 8 Fluxo completo de execução

1. Consolidar pré-projeto, critérios, taxonomia proposta, apresentação e estrutura do repositório.
2. Executar prova de conceito com duas ou três estações e poucos meses; verificar acesso, unidades e cobertura.
3. Obter os recursos históricos e registrar proveniência, hashes e versões, preservando os originais.
4. Normalizar demanda, registros, estações e setores; auditar duplicatas, ausências e coordenadas.
5. Construir complexos e áreas de influência, atribuir ocorrências à estação mais próxima e agregar contexto urbano.
6. Integrar o painel mensal, validar chaves, cobertura, contagens e calendário, e congelar uma versão documentada.
7. Produzir análise exploratória, mapas e diagnóstico de qualidade; investigar validação do proxy com CET.
8. Ajustar modelos de contagem, não linearidade e defasagens, com diagnósticos e limitações.
9. Comparar previsões com baseline e produzir agrupamentos descritivos das áreas.
10. Executar sensibilidade espacial e temporal; consolidar resultados, limitações, relatório e apresentação final.

O fluxo de arquivos será data/raw → data/interim → data/processed → análises e modelos → reports, slides e artifacts. O cronograma e as pastas antecipam o projeto completo; as etapas empíricas serão implementadas em solicitações posteriores.

## 9 Repositório, fontes de dados e reprodutibilidade

O repositório local metro-crime-relationship organizará módulos Python em src, configurações em configs, notebooks numerados, testes, documentação, fontes e produtos acadêmicos. Git será utilizado para histórico do código e, futuramente, um remoto GitHub poderá apoiar revisão e colaboração. Nenhum endereço remoto é pressuposto nesta entrega.

As fontes de dados e os respectivos sites de acesso serão descritos no repositório antes da coleta. A principal fonte de mobilidade será o Portal da Transparência do Metrô de São Paulo, no conjunto Demanda (https://transparencia.metrosp.com.br/dataset/demanda), usando os recursos de entradas diárias por estação para 2022, 2023, 2024 e 2025. O acesso será feito por download dos arquivos CSV oficiais, sem scraping do HTML. A unidade, o significado de entradas, transferências, dias úteis e valores ausentes serão conferidos em cada recurso.

Os registros criminais serão obtidos no portal de transparência da Secretaria da Segurança Pública de São Paulo (https://www.ssp.sp.gov.br/transparenciassp/), incluindo a documentação metodológica em https://www.ssp.sp.gov.br/estatistica/nota-tecnica. As planilhas ou arquivos oficiais serão baixados e preservados; a documentação será usada para definir a unidade do registro, a data do fato, as naturezas repetidas e a interpretação de boletins de ocorrência. O projeto não fará scraping de páginas quando existir arquivo oficial para download.

O contexto populacional virá do IBGE, especialmente da página de Malhas de Setores Censitários do Censo 2022 (https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/26565-malhas-de-setores-censitarios-divisoes-intramunicipais.html). Os dados serão baixados em SHP ou GPKG, associados às tabelas por geocódigo e documentados por edição. Limites, estações e camadas urbanas oficiais serão obtidos no GeoSampa (https://novogeosampa.prefeitura.sp.gov.br/), usando o catálogo de metadados e, quando adequado, os serviços WFS/WMS. O endpoint WFS documentado é https://wfs.geosampa.prefeitura.sp.gov.br/geoserver/geoportal/wfs.

Características urbanas complementares serão extraídas do OpenStreetMap (https://www.openstreetmap.org/copyright) com OSMnx e consultas delimitadas à API Overpass, com data do snapshot, tags, licença ODbL e cache registrados. O OSM será usado para POIs, rede viária, cruzamentos e paradas, e não como medição histórica direta do fluxo de pessoas.

Contagens observacionais da CET serão procuradas no portal da Companhia de Engenharia de Tráfego (https://www.cetsp.com.br/) e em seus relatórios de mobilidade. Só serão usadas para validação do proxy se houver compatibilidade espacial e temporal. A SPTrans (https://www.sptrans.com.br/) poderá fornecer GTFS para controles de acessibilidade, caso haja cobertura histórica adequada; a API Olho Vivo em tempo real não será tratada como série histórica.

O arquivo docs/sources_verified.md manterá a matriz de fontes, cobertura conhecida, pendências e links. O arquivo docs/references.bib manterá os trabalhos acadêmicos. Cada download futuro terá URL, data de acesso, entidade responsável, licença, período, tamanho e hash SHA-256 registrados em manifesto. Os arquivos brutos permanecerão em data/raw sem alterações.

Python 3.12 ou superior e uv serão a base de gerenciamento. As dependências de manipulação, geoprocessamento, estatística, aprendizado e visualização serão declaradas no pyproject.toml; o arquivo de resolução fixará versões quando sua geração for verificada. Scripts e documentação distinguirão comandos já disponíveis de etapas planejadas. Notebooks organizarão a análise, mantendo transformações reutilizáveis nos módulos.

AGENTS.md registrará limites de escopo, preservação dos dados, cálculo métrico, avaliação temporal e cuidados de interpretação. Skills locais apoiarão ingestão, geoprocessamento, qualidade, avaliação e produção acadêmica. Agentes revisores poderão conferir engenharia, metodologia e comunicação. As decisões científicas finais, inclusive taxonomia e exclusões, permanecerão sob responsabilidade dos autores. Testes com casos controlados verificarão as transformações quando forem implementadas; nesta fase, os testes se limitarão à estrutura e aos artefatos existentes.

## 10 Resultados esperados e limitações

Espera-se obter um painel agregado e documentado, mapas e séries reproduzíveis, estimativas de associação, comparação de previsões com baseline e uma tipologia descritiva de áreas de estações. A contribuição será a atualização do recorte temporal e a integração de análise explicativa e preditiva com sensibilidade espacial. Não se espera demonstrar que aumentar circulação necessariamente reduz crime.

As principais limitações são subnotificação e seletividade dos registros policiais; erros de localização; diferenças entre registro e ocorrência; mudanças de cobertura; representatividade restrita das estações; imperfeição do proxy; população e ambiente urbano estáticos; possível dependência espacial e temporal; e variáveis omitidas. Crimes violentos raros poderão inviabilizar modelos separados em determinadas áreas. Contagens baixas serão agregadas na divulgação quando necessário para reduzir exposição de eventos identificáveis.

O estudo não generalizará automaticamente conclusões para todos os pedestres, bairros ou modos de transporte da cidade. Serão preservadas as condições de uso e atribuição de cada fonte. Informações pessoais e coordenadas individuais não serão publicadas no repositório; a divulgação se concentrará em agregados e em scripts reproduzíveis.

## 11 Cronograma proposto

O cronograma é relativo ao início da execução e poderá ser ajustado à data de entrega da disciplina. A dupla compartilhará as decisões e revisará cruzadamente os produtos de engenharia e análise.

- Semana 1: pré-projeto, texto, slides, estrutura, critérios e protocolo de qualidade.
- Semana 2: prova de conceito e auditoria de acesso e cobertura; decisão sobre a amostra viável.
- Semana 3: aquisição histórica, proveniência e limpeza inicial.
- Semana 4: integração espacial, contexto e painel mensal validado.
- Semana 5: análise exploratória, visualizações e investigação das contagens CET.
- Semana 6: modelos de contagem, defasagens e diagnósticos.
- Semana 7: previsão mensal, comparação com baseline e agrupamento.
- Semana 8: robustez, revisão das limitações, relatório e apresentação final.

Se o prazo se reduzir, serão priorizados SSP, Metrô, IBGE, geografia oficial, painel, EDA, um modelo estatístico, um modelo de aprendizado, agrupamento e documentação. Dashboard, SPTrans, clima, PVAR e análises espaciais avançadas serão os primeiros itens a adiar.

## 12 Conclusão e pretensões

O pré-projeto estabelece um caminho verificável para estudar mobilidade e criminalidade nas áreas de influência do Metrô de São Paulo. A mudança para entradas de passageiros torna explícita uma medida operacional de circulação, enquanto o painel mensal, a atribuição espacial única e a avaliação cronológica tornam as comparações mais consistentes.

Pretende-se produzir evidências úteis à discussão de segurança e planejamento urbano, respeitando a distinção entre associação, precedência temporal e causalidade. A execução dependerá da auditoria inicial das fontes e poderá ajustar a amostra e ferramentas sem alterar a pergunta central. O próximo marco será validar a integração de poucas estações antes de ampliar o estudo.

## Referências

JACOBS, J. The Death and Life of Great American Cities. New York: Random House, 1961. Registro editorial: https://www.penguinrandomhouse.com/books/86058/the-death-and-life-of-great-american-cities-by-jane-jacobs/. Acesso em: 20 set. 2026.

CECCATO, V.; MOREIRA, G. The Dynamics of Thefts and Robberies in São Paulo’s Metro, Brazil. European Journal on Criminal Policy and Research, v. 27, p. 353–373, 2021. DOI: 10.1007/s10610-020-09462-3.

MOREIRA, G.; CECCATO, V. Testing theft transmission in and around São Paulo metro stations, Brazil. Journal of Transport Geography, v. 94, 103116, 2021. DOI: 10.1016/j.jtrangeo.2021.103116.

LI, N.; KIM, Y.-A. Subway Station and Neighborhood Crime: An Egohood Analysis Using Subway Ridership and Crime Data in New York City. Crime & Delinquency, v. 69, n. 11, p. 2303–2328, 2023. DOI: 10.1177/00111287221114803.

ZHANG, H.; ZAHNOW, R.; LIU, Y.; CORCORAN, J. Crime at train stations: The role of passenger presence. Applied Geography, v. 140, 102666, 2022. DOI: 10.1016/j.apgeog.2022.102666.

DELEVEDOVE, A. D. Além da residência: população ambiente e criminalidade na região metropolitana de São Paulo. Dissertação (Mestrado), ICMC, Universidade de São Paulo, São Carlos, 2026. DOI: 10.11606/D.55.2026.tde-06072026-145037.

COMPANHIA DO METROPOLITANO DE SÃO PAULO. Demanda. Portal da Transparência. https://transparencia.metrosp.com.br/dataset/demanda. Acesso em: 20 set. 2026.

SÃO PAULO (Estado). Secretaria da Segurança Pública. SSP Transparência: Apresentação. https://www.ssp.sp.gov.br/transparenciassp/Apresentacao.aspx. Acesso em: 20 set. 2026.

IBGE. Malha de Setores Censitários: Censo Demográfico 2022. Edição de 2024. https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/26565-malhas-de-setores-censitarios-divisoes-intramunicipais.html. Acesso em: 20 set. 2026.

SÃO PAULO (Município). GeoSampa: Sistema de Consulta do Mapa Digital da Cidade de São Paulo. https://download.geosampa.prefeitura.sp.gov.br/PaginasPublicas/_SBC.aspx. Acesso em: 20 set. 2026.

COMPANHIA DE ENGENHARIA DE TRÁFEGO. Mobilidade no Sistema Viário Principal 2019. Revisão 2, junho de 2022. https://www.cetsp.com.br/media/1113490/relatorio-msvp-2019-revisao-2-junho-22.pdf. Acesso em: 20 set. 2026. Referência contextual, não evidência de cobertura 2022–2025.

OPENSTREETMAP CONTRIBUTORS. Copyright and License. https://www.openstreetmap.org/copyright. Acesso em: 20 set. 2026.
