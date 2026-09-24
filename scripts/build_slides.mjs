import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const workspaceDir = process.cwd();
const runtime = 'C:/Users/alvarengazv/.cache/codex-runtimes/codex-primary-runtime/dependencies';
process.env.RUNTIME_NODE_MODULES=path.join(runtime,'node/node_modules');
process.env.RUNTIME_PYTHON=path.join(runtime,'python/python.exe');
const SKILL_DIR = 'C:/Users/alvarengazv/.codex/plugins/cache/openai-primary-runtime/presentations/26.904.11930/skills/presentations';
const { Presentation, PresentationFile } = await import(pathToFileURL(path.join(runtime,'node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs')));
const { finalizePresentation } = await import(pathToFileURL(path.join(SKILL_DIR,'container_tools/artifact_tool_utils.mjs')));
const tmp = path.join(workspaceDir,'tmp/slides');
const output = path.join(workspaceDir,'slides');
await fs.mkdir(tmp,{recursive:true}); await fs.mkdir(output,{recursive:true});
const pres = Presentation.create({slideSize:{width:1280,height:720}});
const C={bg:'#F7F5EF',ink:'#163244',muted:'#526571',accent:'#006D77',white:'#FFFFFF'};
const notes=[];
function txt(s,t,x,y,w,h,size=28,bold=false,color=C.ink){
 const o=s.shapes.add({geometry:'textbox',name:t.slice(0,55),position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 o.text=t; o.text.style={typeface:'Arial',fontSize:size,bold,color,autoFit:'none'}; return o;
}
function slide(title,note,dark=false){
 const s=pres.slides.add();s.background.fill=dark?C.ink:C.bg;
 if(title)txt(s,title,70,50,1140,100,44,true,dark?C.white:C.ink);
 txt(s,String(pres.slides.items.length).padStart(2,'0'),1160,666,50,28,18,false,dark?'#C1D9DC':C.muted);
 s.speakerNotes.textFrame.setText(note); notes.push({title,note});return s;
}
function row(s,label,body,y,labelWidth=260){txt(s,label,72,y,labelWidth,75,27,true,C.accent);txt(s,body,72+labelWidth+22,y,1090-labelWidth-22,85,27);}

let s=slide('', 'Tempo: 40 segundos. Apresentar os autores e explicar que o trabalho está na etapa de pré-projeto. O recorte atual substitui a dependência de Strava Metro por dados de entrada do Metrô, mantendo a pergunta sobre mobilidade e criminalidade. Fontes: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf e proposta inicial fornecidos pelo usuário.',true);
txt(s,'Mobilidade urbana e criminalidade\nem São Paulo',70,128,1140,190,62,true,C.white);
txt(s,'Associações no entorno das estações do Metrô, 2022–2025',74,350,1100,85,31,false,'#C1D9DC');
txt(s,'Pré-projeto',74,460,1000,45,26,true,C.white);
txt(s,'Élcio Costa Amorim Neto\nGuilherme Alvarenga de Azevedo',74,540,1000,80,24,false,C.white);

s=slide('Introdução e problema de pesquisa','Tempo: 60 segundos. A circulação pode se relacionar com o crime por mecanismos distintos: vigilância informal ou oportunidade. Tratar essas explicações como hipóteses concorrentes, não como resultados. A pergunta exige comparar áreas e meses e considerar o contexto urbano. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf.');
txt(s,'Como as entradas de passageiros se associam aos crimes no entorno das estações?',74,188,1075,145,41,true);
row(s,'Hipóteses', 'Maior circulação pode favorecer a vigilância informal ou ampliar oportunidades para crimes.',370);
row(s,'Questão temporal','O fluxo e os crimes de meses anteriores apresentam associação com valores posteriores?',497);

s=slide('Recorte e mudança da proposta','Tempo: 60 segundos. O novo desenho prioriza execução com fontes públicas e unidade temporal compatível. A série de entradas mede uso do sistema e pode não capturar circulação de pessoas que não usam o Metrô. Validação com contagens CET depende de disponibilidade, localização e período compatíveis. O recorte inicial considera linhas 1, 2, 3 e 15, condicionado à cobertura dos CSV diários. Não se presume cobertura de linhas concedidas. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf.');
row(s,'2022–2025','Janeiro de 2022 a dezembro de 2025, no município de São Paulo.',180);
row(s,'Estação × mês','Estação ou complexo integrado como unidade de análise.',290);
row(s,'Strava Metro','Substituição para tornar o estudo executável com fontes públicas e cobertura auditável.',400);
row(s,'Proxy','Entradas de passageiros representam uso do transporte. Contagens CET poderão validar sua relação com pedestres.',520);

s=slide('Objetivos do trabalho','Tempo: 60 segundos. O objetivo geral é analisar associações e desempenho preditivo, respeitando limitações de dados observacionais. Os objetivos específicos formam uma sequência de entregas verificáveis. Não há compromisso com sinal negativo ou positivo para a relação. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf.');
txt(s,'Analisar a associação entre mobilidade por metrô e crimes no entorno das estações.',74,180,1090,120,37,true);
row(s,'01  Integrar','Construir um painel mensal com crimes, entradas e contexto urbano.',340,250);
row(s,'02  Analisar','Comparar padrões espaciais, não linearidade e defasagens.',440,250);
row(s,'03  Avaliar','Prever crimes no mês seguinte e identificar perfis de estações.',540,250);

s=slide('Fontes, extração e natureza dos dados','Tempo: 90 segundos. Metrô: downloads oficiais, conferir unidade e periodicidade antes de agregar. SSP: ocorrências administrativas, com duplicações, subnotificação e ausência de coordenadas a auditar. IBGE e camadas espaciais contextualizam o entorno. GeoSampa: download ou WFS. OSM: consulta com cache e data de referência, sem fingir que um retrato atual representa todos os anos. CET é validação condicional. SPTrans GTFS permanece opcional. Fontes planejadas no resumo de fluxo fornecido.');
row(s,'Metrô SP','Entradas por estação: contagens e datas. Download de arquivos oficiais.',170);
row(s,'SSP-SP','Registros de crimes: categorias, datas e coordenadas. Download oficial.',260);
row(s,'IBGE 2022','População e contexto socioeconômico. Tabelas e malhas geográficas.',350);
row(s,'GeoSampa / OSM','Estações, limites, POIs e ruas. Download/WFS e OSMnx com cache.',440);
row(s,'CET / SPTrans','Pedestres para validação, se compatíveis. GTFS como contexto opcional.',530);

s=slide('Tratamento e integração espacial','Tempo: 85 segundos. Padronizar datas, identificadores e categorias. Preservar ausência como ausência, não zero. Definir taxonomia versionada e deduplicação transparente. Trabalhar no CRS EPSG:31983. Os buffers usam 500 metros como análise principal e 800 para sensibilidade. Resolver sobreposição pela estação elegível mais próxima, com regra de desempate determinística. Complexos evitam contar integrações como áreas independentes. Particionar também áreas de população e contexto pela estação mais próxima, sem sobreposição de denominadores. Excluir da atribuição registros sem coordenadas válidas e registrar perdas. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf.');
row(s,'Qualidade','Schemas, datas, duplicatas, categorias de crime e cobertura mensal.',180);
row(s,'Geometria','SIRGAS 2000 / UTM 23S, EPSG:31983, para distâncias em metros.',290);
row(s,'500 m e 800 m','Raio principal de 500 m e análise de sensibilidade de 800 m.',400);
row(s,'Atribuição','Cada ocorrência válida pertence à estação elegível mais próxima. Complexos integrados evitam duplicação.',510);

s=slide('Fluxo completo e painel mensal','Tempo: 85 segundos. Este é o fluxo planejado, ainda sem ingestão de dados reais. Arquivos brutos permanecem imutáveis. Cada transformação terá registros de origem, regras e testes. A tabela station_month.parquet será a base única para análise e modelagem. Checar chaves únicas, perdas de geolocalização e cobertura antes de avançar. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf.');
const steps=[['01','Arquivos brutos','Metrô, SSP e contexto'],['02','Limpeza','Schemas e taxonomia'],['03','Integração espacial','Buffers e atribuição'],['04','Painel mensal','Arquivo Parquet'],['05','Análises','EDA, estatística e ML']];
for(let i=0;i<steps.length;i++){let x=74+i*230;txt(s,steps[i][0],x,204,190,62,44,true,C.accent);txt(s,steps[i][1],x,289,205,83,29,true);txt(s,steps[i][2],x,388,197,90,23,false,C.muted);}
txt(s,'station_month.parquet: uma linha por estação e mês',74,520,1100,47,30,true);
txt(s,'Entradas, crimes total/patrimonial/violento, população, contexto urbano e defasagens',74,585,1080,64,26);

s=slide('Exploração e modelos estatísticos','Tempo: 80 segundos. Separar crime total, patrimonial e violento, conforme taxonomia. Primeiro descrever mapas, séries e dispersões. Estimar Poisson e binomial negativa com diagnóstico de sobredispersão, ajustes de estação e calendário. Os efeitos fixos de estação absorvem controles estáticos. Separar a especificação longitudinal da análise complementar de contexto urbano. Investigar mobilidade ao quadrado e lags de um e dois meses nas duas direções, com especificação adequada à variável resposta. PVAR e Granger são extensões condicionadas à viabilidade. Associação ajustada e precedência temporal não sustentam alegação causal. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf.');
row(s,'Exploração','Mapas, séries mensais e dispersões por tipo de crime. Matplotlib, Plotly, Folium e QGIS.',175);
row(s,'Contagens','Poisson e binomial negativa. Ajustes de estação e calendário e diagnóstico de sobredispersão.',290);
row(s,'Relações temporais','Mobilidade² e defasagens de 1–2 meses. Análises nas duas direções, conforme a variável resposta.',410);
txt(s,'Interpretação: associação e precedência temporal',74,566,1120,66,34,true,C.accent);

s=slide('Previsão de crimes e perfis urbanos','Tempo: 95 segundos. Prever t+1 usando apenas variáveis conhecidas no instante da previsão, respeitando o atraso de publicação. O split usa o ano do alvo: alvos 2022–2023 para treino, 2024 para validação e 2025 para teste. Descartar origens sem histórico suficiente e sem alvo observado. Comparar baseline de persistência e sazonal com Random Forest e HistGradientBoosting. Avaliar MAE, RMSE e deviance de Poisson quando aplicável. Ajustar transformações apenas no treino. KMeans é uma análise descritiva distinta, com padronização e silhouette. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf e operacionalização do protocolo.');
txt(s,'Alvo: número de crimes no mês seguinte',74,173,1110,61,36,true);
txt(s,'Treino 2022–2023      Validação 2024      Teste 2025',74,259,1130,56,30,true,C.accent);
txt(s,'Separação pelo ano do alvo. Preditores disponíveis até a origem da previsão.',74,328,1110,72,26);
row(s,'Modelos','Baselines de persistência/sazonal, Random Forest e HistGradientBoosting. MAE e RMSE.',434);
row(s,'Clustering','KMeans com padronização e silhouette para descrever perfis urbanos.',551);

s=slide('Repositório e reprodutibilidade','Tempo: 65 segundos. A estrutura local prepara as fases seguintes. Python com uv, pandas, DuckDB, GeoPandas, statsmodels e scikit-learn formam a stack. AGENTS.md e configurações registram decisões metodológicas. Git versiona código e documentação, com remoto a configurar. Dados restritos ou volumosos permanecem fora do Git. Metadados registram URL, data, licença e hash. IA auxilia engenharia e documentação, enquanto a dupla aprova decisões científicas. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf.');
row(s,'Dados','data/raw, interim e processed. Parquet/GeoParquet e DuckDB.',175);
row(s,'Código','Python 3.12+, uv, src/, configs/, notebooks/ e tests/.',280);
row(s,'Documentos','docs/, reports/ e slides/. AGENTS.md registra regras para agentes.',385);
row(s,'Histórico','Git, metadados de origem, hashes, versões e testes. Publicação remota após configuração.',490);

s=slide('Cronograma proposto','Tempo: 65 segundos. O cronograma é relativo ao início aprovado e depende da auditoria de disponibilidade. A prova de conceito limita-se a duas ou três estações e alguns meses antes da escala. O presente marco entrega somente pré-projeto e estrutura. Se houver restrição de tempo, preservar painel, exploração, um modelo estatístico, um modelo de ML e clustering. Cortar primeiro dashboard e fontes ou métodos opcionais. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf, com duração relativa proposta de oito semanas.');
row(s,'Semanas 1–2','Pré-projeto e prova de conceito com 2–3 estações.',180);
row(s,'Semanas 3–4','Ingestão auditada, integração espacial e painel mensal.',285);
row(s,'Semanas 5–6','Exploração visual e modelos estatísticos.',390);
row(s,'Semanas 7–8','ML, clustering, robustez e relatório final.',495);

s=slide('Contribuições esperadas e limites','Tempo: 75 segundos. A pretensão é produzir evidência reproduzível sobre associações locais e verificar a utilidade de previsão mensal. Não há dados analisados nem resultados empíricos nesta etapa. As principais ameaças são diferenças de cobertura, subnotificação, localização incompleta e confusão entre uso do metrô e circulação real. Contexto urbano estático requer cuidado na interpretação histórica. Encerrar destacando que disponibilidade e qualidade orientarão a continuidade. Fonte: resumo_fluxo_projeto_mobilidade_criminalidade_SP.pdf e Pr_Projeto.pdf.',true);
txt(s,'Painel reproduzível e análise defensável',74,182,1110,67,42,true,C.white);
txt(s,'Associações por tipo de crime, previsão mensal comparada a baselines e perfis de estações.',74,278,1060,105,31,false,'#C1D9DC');
txt(s,'Limites: proxy de circulação, subnotificação, cobertura desigual e geolocalização incompleta.',74,419,1080,110,29,false,C.white);
txt(s,'Entrega atual: pré-projeto. Resultados dependem da execução e validação dos dados.',74,571,1080,65,26,true,'#C1D9DC');

const refs={
  2:'Ceccato e Moreira (2021), https://doi.org/10.1007/s10610-020-09462-3. Li e Kim (2023), https://doi.org/10.1177/00111287221114803.',
  3:'Metrô SP, https://transparencia.metrosp.com.br/dataset/demanda. CET, https://www.cetsp.com.br/media/1113490/relatorio-msvp-2019-revisao-2-junho-22.pdf (2019, compatibilidade futura a verificar).',
  5:'Metrô: https://transparencia.metrosp.com.br/dataset/demanda. SSP: https://www.ssp.sp.gov.br/estatistica/nota-tecnica. IBGE: https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/26565-malhas-de-setores-censitarios-divisoes-intramunicipais.html. GeoSampa: https://download.geosampa.prefeitura.sp.gov.br/PaginasPublicas/_SBC.aspx. OSM: https://www.openstreetmap.org/copyright.',
  8:'Ceccato e Moreira (2021), https://doi.org/10.1007/s10610-020-09462-3. Moreira e Ceccato (2021), https://doi.org/10.1016/j.jtrangeo.2021.103116. Zhang et al. (2022), https://doi.org/10.1016/j.apgeog.2022.102666.',
  12:'Antecedente próximo: Delevedove (2026), https://doi.org/10.11606/D.55.2026.tde-06072026-145037. A proposta não reivindica novidade absoluta na integração entre mobilidade e criminalidade.'
};
for(const [n,ref] of Object.entries(refs)){notes[Number(n)-1].note+=' Referências verificadas: '+ref;pres.slides.items[Number(n)-1].speakerNotes.textFrame.setText(notes[Number(n)-1].note);}
const candidatePath=path.join(tmp,'candidate.pptx');
await (await PresentationFile.exportPptx(pres)).save(candidatePath);
for(let i=0;i<pres.slides.items.length;i++){
 const b=await pres.export({slide:pres.slides.items[i],format:'png',scale:1.5});
 await fs.writeFile(path.join(tmp,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await b.arrayBuffer()));
 const layout=await pres.slides.items[i].export({format:'layout'});
 await fs.writeFile(path.join(tmp,`slide-${String(i+1).padStart(2,'0')}.layout.json`),await layout.text());
}
const finalPath=path.join(output,process.env.SLIDES_FILENAME || 'pre_projeto_mobilidade_criminalidade_SP_v3.pptx');
const result=await finalizePresentation({workspaceDir,candidatePath,finalPath,pythonExecutable:path.join(runtime,'python/python.exe'),integrityValidatorPath:path.join(SKILL_DIR,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(SKILL_DIR,'container_tools/inspect_presentation_layout_geometry.py'),explicitTotalSlideCount:12,requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],fontPolicy:{basis:'design',families:['Arial']},verifyArtifactToolImport:true,receiptPath:path.join(tmp,path.basename(finalPath)+'.validation.json')});
await fs.writeFile(path.join(output,'roteiro_apresentacao.md'),'# Roteiro da apresentação\n\nDuração estimada: 14 minutos. Os tempos incluem transições breves.\n\n'+notes.map((n,i)=>`## ${i+1}. ${n.title||'Mobilidade urbana e criminalidade em São Paulo'}\n\n${n.note}\n`).join('\n'));
console.log(JSON.stringify(result));
