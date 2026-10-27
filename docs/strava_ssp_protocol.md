# Protocolo ativo — piloto Strava × SSP-SP

Atualização: 27/09/2026. Entrega autorizada: limpeza reversível, relatório LaTeX, apresentação e MVP. Modelos permanecem propostos, sem execução.

## Fontes e recorte

- API oficial `GET /api/v3/segments/{id}`: 24 entradas recebidas, 21 IDs únicos e 21 HTTP 200. Snapshot preservado em 27/09/2026.
- 20 linhas inteiramente no município: 11 Run, 7 Ride, 1 InlineSkate, 1 Walk. ID 37939346 cruza a divisa e é excluído sem repartir contadores. Walk com contadores zero mantém linha tracejada, sem calor artificial.
- Descoberta via `src/scraper/coletar_segmentos_sp.js`: busca Run/Ride, CSV de 5.036 candidatos e filtro textual São Paulo. Isso não é censo municipal nem descoberta completa de todos os esportes. IDs de teste vieram da lista fornecida.
- SSP: fatos de 2025 presentes no arquivo nominal de 2025. Arquivos 2022–2025 preservados. Filtrar data do fato; ano nominal não garante completude.
- Todas as naturezas disponíveis. Filtro de vias públicas exige concordância entre linhas da chave; alternativa de todos os tipos de local.
- Metrô apenas alternativa com outro desenho; CET retirada por falta de base adequada confirmada para este recorte.

## Unidade, qualidade e geometria

Segmento × snapshot no Strava; chave candidata delegacia + número + ano do BO na SSP. Não somar múltiplas naturezas como novas ocorrências. A chave ainda exige validação semântica.

Preservar raw, hashes e manifestos. Excluir datas e coordenadas inválidas/ausentes, coordenadas zero, pontos fora da capital e chaves com conflitos. CRS SSP assumido compatível com WGS84, ainda sem confirmação da fonte.

Validar a linha completa contra IBGE 2022. Distâncias euclidianas à linha em EPSG:31983. Atribuir cada candidato ao segmento mais próximo; empate até 1 micrômetro pelo menor ID. Seleção de segmentos independente da distribuição criminal.

Raios 500/1.000/2.000 m; inicial 2.000 m. São cenários exploratórios, sem calibração como área de influência ou distância em rede. Maior raio amplia contexto e enfraquece interpretação de proximidade imediata. Janela de processamento: maior raio + 400 m. Cada candidato pertence a um único segmento por cenário. Zero atribuído não significa inexistência de BO no entorno.

## Índice e mapas

`I = 100 × [0,6 log1p(E)/max(log1p(E)) + 0,4 log1p(A)/max(log1p(A))]`.

Máximos nos 20 segmentos, fixos entre filtros SSP. Máximo nulo contribui zero; ausência não é zero. O código guarda 0–1 e a interface mostra 0–100. 60/40 prioriza passagens registradas, mantendo alcance de atletas. Preferência do estudo, não superioridade comprovada. Comparar 50/50, 60/40, 70/30 e componentes isolados em etapa posterior.

Fundamentação: OCDE/JRC 2008, pp. impressas 27–31 (normalização/pesos), 84 (referência máxima e log), 103 (agregação linear, eq.31) e 117 (sensibilidade). A fórmula Strava e os pesos são elaboração própria; log1p adapta o log para zero.

- Strava: gaussiana da distância à linha, sigma 45 m, corte 135 m, máximo entre sobreposições. Intensidade relativa; não densidade populacional nem passagens observadas fora da linha.
- SSP: células de 100 m, suprimir células com menos de 3 candidatos, suavizar centros com sigma 75 m. Densidade de candidatos exibidos/km²; totais mantêm suprimidos. Escala fixa entre cenários. Sem pontos ou IDs individuais no HTML. Supressão não garante anonimização formal.
- Raster Web Mercator; aproximação métrica no centro para a suavização. Cor pode ultrapassar buffers/divisa após suavização.
- Escalas e unidades diferentes nos dois painéis. 18 combinações de filtros; enquadramento e zoom são navegação.

## Temporalidade e inferência

Contadores acumulados sem datas das tentativas. Datas de criação/atualização pertencem ao segmento. Não estimar exposição mensal nem crimes por atleta. Atletas podem repetir-se entre segmentos; provas, idade, modalidade e comprimento influem no indicador. O snapshot de 2026 não é preditor histórico disponível em 2025.

Modelagem futura: contagem SSP em unidades fixas, baseline, Poisson e boosting, validação por blocos espaciais, ajustes só no treino, MAE e desvio de Poisson. Depende de ampliar/auditar dados e verificar condições de uso. Alternativa temporal apenas SSP, com cortes pela data do alvo. Nenhum treinamento executado.

Prints globais/noturnos ainda não fornecidos; futura evidência qualitativa com data, filtros e enquadramento. Não atribuir a janela desses heatmaps aos contadores por segmento.

## Execução e evidências

O [README](../README.md) concentra tutoriais de ambiente, API, descoberta, SSP, MVP, LaTeX e slides. `reports/pre_projeto.tex` é a fonte acadêmica, com imagens reais e atlas completo. Os slides têm 18 páginas principais com 13 min 25 s nas notas e 19 páginas de reserva.

Contagens por raio: vias públicas 53.637 / 70.735 / 98.475; todos os locais 63.200 / 83.381 / 115.804. Valores de viabilidade técnica, não evidência de associação estatística. Auditoria completa no JSON processado.

Brutos e extrações continuam locais. Código, documentos e entregas antigos estão em histórico externo recuperável. Credenciais e perfis individuais não entram nas entregas. Licença e proveniência exata das planilhas precisam de confirmação antes de publicação.
