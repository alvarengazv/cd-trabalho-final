import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const runtime = process.env.CODEX_RUNTIME_DEPS || 'C:/Users/alvarengazv/.cache/codex-runtimes/codex-primary-runtime/dependencies';
const skill = process.env.PRESENTATIONS_SKILL_DIR || 'C:/Users/alvarengazv/.codex/plugins/cache/openai-primary-runtime/presentations/26.905.11957/skills/presentations';
process.env.RUNTIME_NODE_MODULES = path.join(runtime, 'node/node_modules');
process.env.RUNTIME_PYTHON = path.join(runtime, 'python/python.exe');
const { Presentation, PresentationFile, FileBlob } = await import(pathToFileURL(path.join(runtime, 'node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs')));
const { finalizePresentation } = await import(pathToFileURL(path.join(skill, 'container_tools/artifact_tool_utils.mjs')));
const build = path.join(root, 'tmp/slides');
const output = path.join(root, 'output');
await fs.mkdir(build, {recursive:true}); await fs.mkdir(output, {recursive:true});
const deck = Presentation.create({slideSize:{width:1280,height:720}});
const C = {white:'#FAFAF9',black:'#171717',gray:'#777777',light:'#DDDEDB'};
const sources = {
 strava:'https://developers.strava.com/docs/reference/#api-Segments-getSegmentById',
 ssp:'https://www.ssp.sp.gov.br/estatistica/consultas',
 oecd:'https://doi.org/10.1787/9789264043466-en',
 ibge:'https://biblioteca.ibge.gov.br/visualizacao/livros/liv100364.pdf',
 datafolha:'https://datafolha.folha.uol.com.br/opiniao-e-sociedade/2025/01/53-praticam-atividades-fisicas-no-dia-a-dia-indice-e-mais-alto-entre-os-mais-instruidos-e-entre-os-mais-ricos.shtml',
 anuario:'https://forumseguranca.org.br/wp-content/uploads/2026/07/anuario-2026.pdf',
 infographic:'https://forumseguranca.org.br/wp-content/uploads/2026/07/anuario-2026-infografico.pdf',
 chang:'https://escholarship.org/uc/item/97r97669',
 biderman:'https://pesquisa-eaesp.fgv.br/sites/gvpesquisa.fgv.br/files/arquivos/pax.pdf',
 ruotti:'https://teses.usp.br/teses/disponiveis/8/8132/tde-24112016-130450/pt-br.html',
 alvarenga:'https://scielo.br/j/cgpc/a/HkrjwYcKq9CjjcLyGw3v8sd/?lang=pt',
 distritos:'https://legislacao.prefeitura.sp.gov.br/lei-11220-de-20-de-maio-de-1992/consolidado',
};
const notes=[];
function text(s,value,x,y,w,h,size=30,color=C.black,bold=false,font='Arial') {
 const obj=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 obj.text=value; obj.text.style={typeface:font,fontSize:size,color,bold,autoFit:'none'}; return obj;
}
function slide(title,note,{dark=false,section='',seconds=0}={}) {
 const s=deck.slides.add(); s.background.fill=dark?C.black:C.white;
 if(section)text(s,section.toUpperCase(),60,29,990,24,16,dark?C.light:C.gray);
 if(title)text(s,title,60,77,1160,109,48,dark?C.white:C.black);
 text(s,String(deck.slides.items.length).padStart(2,'0'),1170,662,58,27,18,dark?C.light:C.gray);
 const full=`${seconds?`Tempo sugerido: ${seconds} segundos. `:''}${note}`;
 s.speakerNotes.textFrame.setText(full);notes.push({slide:deck.slides.items.length,title,seconds,note:full});return s;
}
function source(s,label){text(s,label,64,665,1070,25,17,C.gray);}
function line(s,title,body,y){text(s,title,64,y,370,78,30,C.black,true);text(s,body,452,y,746,106,28,C.gray);}
async function image(s,name,x,y,w,h){s.images.add({blob:new Uint8Array(await fs.readFile(path.join(root,'reports/figures',name))),contentType:'image/png',position:{left:x,top:y,width:w,height:h},fit:'contain',alt:name});}
function table(s,values,widths,{top=220,height=380,size=24}={}){
 const t=s.tables.add({rows:values.length,columns:widths.length,left:64,top,width:widths.reduce((a,b)=>a+b,0),height,columnWidths:widths,values});
 for(let r=0;r<values.length;r++)for(let c=0;c<widths.length;c++){
  const cell=t.getCell(r,c);cell.fill=r===0?C.black:C.white;
  cell.text.style={typeface:'Arial',fontSize:size,color:r===0?C.white:C.black,bold:false};
 }
 t.borders.assign({fill:C.light,width:1,style:'solid'});return t;
}
let s=slide('', 'Estudo sobre dados de segmentos esportivos e registros criminais em São Paulo. Universidade Federal de Ciência e Inovação de Minas Gerais. Disciplina Ciência de Dados. Professor Higor Alexandre Duarte Mascarenhas. Autores Élcio Costa Amorim Neto e Guilherme Alvarenga de Azevedo. Divinópolis, MG, outubro de 2026.',{dark:true,seconds:20});
text(s,'CIÊNCIA DE DADOS',62,38,810,32,18,C.light);
text(s,'Universidade Federal de Ciência\ne Inovação de Minas Gerais',62,96,850,115,31,C.light);
text(s,'01',946,36,270,221,160,C.white);
text(s,'Esporte, território\ne registros criminais',60,275,1100,180,70,C.white);
text(s,'Professor\nHigor Alexandre Duarte Mascarenhas',63,513,650,93,23,C.light);
text(s,'Élcio Costa Amorim Neto\nGuilherme Alvarenga de Azevedo',758,530,450,81,22,C.light);
text(s,'Divinópolis, MG · outubro de 2026',63,632,940,37,20,C.light);

s=slide('Atividade física e uso da cidade',`Datafolha: 53% das pessoas de 16 anos ou mais declararam prática habitual de atividade física. Coleta de 9 a 11/12/2024, 2.006 entrevistas, margem de erro de 2 pontos percentuais. O dado inclui ambientes fechados. IBGE PNAD 2015: 38,8 milhões de praticantes de esporte com 15 anos ou mais, dos quais 21,2% usavam principalmente espaços públicos abertos com equipamentos. Cálculo aproximado: 38,8 milhões × 21,2% = 8,2 milhões. Essa categoria não cobre toda prática ao ar livre. Não comparar os levantamentos como evolução: perguntas e populações distintas. Fontes: ${sources.datafolha}; ${sources.ibge}, pp. 29 e 35.`,{section:'Contexto',seconds:55});
text(s,'53%',65,210,510,124,94);
text(s,'Prática habitual de atividade física\nBrasil, 16 anos ou mais, 2024',68,365,530,103,29);
text(s,'≈ 8,2 milhões',657,231,560,98,64);
text(s,'Esporte em espaços públicos\nabertos com equipamentos\nBrasil, 15 anos ou mais, 2015',660,365,550,146,29);
text(s,'53% inclui ambientes fechados. O recorte de 2015 cobre parte da prática ao ar livre.',65,568,1132,76,25,C.gray);
source(s,'Fontes: Datafolha, pesquisa de dezembro/2024. IBGE, PNAD 2015, tabela 7.');

s=slide('Violência no Brasil em 2025',`610.959 registros de roubo, tabela 15, pp. 101–102, e 40.775 vítimas de mortes violentas intencionais, tabela 1, p. 28. Cálculos: 31.536.000 segundos / 610.959 = 51,617 s, arredondado a 52 s. 31.536.000 / 40.775 = 773,415 s, aproximadamente 12 min 53 s. Médias anuais, sem periodicidade regular ou probabilidade individual. Registros de roubo não são uma contagem de pessoas assaltadas. MVI inclui homicídio doloso, latrocínio, lesão corporal seguida de morte e mortes decorrentes de intervenções policiais. Fonte: ${sources.anuario}.`,{section:'Problematização',seconds:55});
text(s,'52 segundos',65,216,555,112,73);
text(s,'Um registro de roubo\n610.959 registros no ano',68,362,535,100,31);
text(s,'12 min 53 s',662,216,548,112,73);
text(s,'Uma morte violenta intencional\n40.775 vítimas no ano',664,362,550,100,30);
text(s,'Equivalências calculadas pela média anual.\nNão representam intervalos regulares nem risco individual.',66,556,1135,84,27,C.gray);
source(s,'Fonte: FBSP, Anuário 2026, dados de 2025, tabelas 1 e 15.');

s=slide('Outras dimensões da criminalidade',`Em 2025: 84.388 vítimas de estupro e estupro de vulnerável, 1.571 vítimas de feminicídio, 2.261.055 registros de estelionato. Categorias com unidades e situações diferentes, sem soma entre elas. Feminicídios podem estar incluídos em outras contagens de mortes. Esses números contextualizam o problema, sem sugerir que todos esses crimes acontecem na rua ou integram o piloto. Fonte: ${sources.infographic}, pp. 1–2.`,{section:'Brasil, 2025',seconds:40});
line(s,'84.388 vítimas','Estupro e estupro de vulnerável',205);
line(s,'1.571 vítimas','Feminicídio',346);
line(s,'2,26 milhões','Registros de estelionato',486);
source(s,'Fonte: FBSP, infográfico do Anuário 2026. Categorias distintas, sem soma dos totais.');


const publicSpaceStats=JSON.parse(await fs.readFile(path.join(root,'data/processed/ssp/ssp_vias_publicas_2025_resumo.json'),'utf8'));
const publicCrimeFigures=[
 ['FURTO - OUTROS','Furtos, exceto\nveículos e cargas'],
 ['ROUBO - OUTROS','Roubos, exceto\nveículos e cargas'],
 ['LESAO CORPORAL DOLOSA','Lesões corporais\nintencionais'],
 ['TENTATIVA DE HOMICIDIO','Tentativas\nde homicídio'],
 ['HOMICIDIO DOLOSO','Homicídios\nintencionais'],
 ['LATROCINIO','Roubos seguidos de morte\n(latrocínios)'],
];
const publicNumbers=publicCrimeFigures.map(([category,label])=>`${category}: ${publicSpaceStats.naturezas_em_via_publica[category]} BOs`).join('\n');
s=slide('Crimes em vias públicas de São Paulo',`Recorte da cidade de São Paulo na planilha SPDadosCriminais_2025.xlsx fornecida pelo usuário, disponível a partir do portal ${sources.ssp}. Cálculos próprios sobre a base local, e não reprodução dos totais oficiais por ano de registro.
Selecionados fatos de 01/01/2025 a 31/12/2025 com tipo de local exatamente Via Pública. Um BO é identificado pela delegacia, número e ano. Cada BO conta uma vez em cada natureza apurada, mesmo quando há várias linhas. As categorias podem compartilhar boletins e não devem ser somadas como total de crimes ou de vítimas.
${publicNumbers}
Total de BOs do recorte em vias públicas: ${publicSpaceStats.contagens.street_bo}. O arquivo possui 468.052 linhas da capital, que foram agrupadas antes da contagem. Foram excluídos fatos de outros anos ou sem data, um BO com datas divergentes e três BOs com tipos de local divergentes. Coordenadas ausentes não excluem o BO deste resumo, pois não há análise de pontos neste slide.
Furtos e roubos correspondem às naturezas FURTO - OUTROS e ROUBO - OUTROS. Lesões corporais intencionais correspondem a LESAO CORPORAL DOLOSA, homicídios intencionais a HOMICIDIO DOLOSO e roubos seguidos de morte a LATROCINIO. Os números representam boletins, não pessoas.
Via Pública é a classificação informada no BO e pode incluir situações em veículos. Não identifica a atividade da vítima nem cobre todos os ambientes ao ar livre. O arquivo anual não abrange crimes sem BO ou fatos registrados somente em outro arquivo anual. Resumo agregado e critérios salvos no projeto. SHA-256 do arquivo fornecido: ${publicSpaceStats.fonte_xlsx_sha256}.`,{section:'Capital paulista, fatos de 2025',seconds:50});
text(s,'Local informado no BO: “Via Pública”. Contagens de boletins únicos.',65,179,1134,39,26,C.gray);
for(let i=0;i<publicCrimeFigures.length;i++){
 const [category,label]=publicCrimeFigures[i];const value=publicSpaceStats.naturezas_em_via_publica[category];
 if(!Number.isInteger(value)||value<0)throw new Error(`Contagem inválida: ${category}`);
 const x=64+(i%3)*399;const y=i<3?225:433;
 text(s,value.toLocaleString('pt-BR'),x,y,363,100,76,C.black);
 text(s,label,x+3,y+106,355,76,27,C.gray);
}
text(s,`${publicSpaceStats.contagens.street_bo.toLocaleString('pt-BR')} BOs em vias públicas no recorte. Categorias podem compartilhar boletins.`,67,624,1130,32,21,C.gray);
source(s,'Fonte: SSP-SP. Cálculo sobre a planilha de 2025 fornecida ao projeto.');

s=slide('Olhos da rua e presença protetora',`Jane Jacobs (1961), no capítulo sobre segurança das calçadas, propõe que a presença de moradores, comerciantes e pessoas circulando pode favorecer a observação do espaço público. É uma explicação teórica, sem percentual universal de redução. Fonte: https://www.columbia.edu/itc/journalism/stille/Politics%20Fall%202007/Readings%20--%20Weeks%201-5/Jane%20Jacobs%20Sidewalks.pdf.
Chicago: McMillen, Sarmiento-Barbieri e Singh (2019), Do more eyes on the street reduce Crime? Evidence from Chicago's Safe Passage Program. O estudo estima redução média de 14% nos crimes violentos com monitores civis em trajetos escolares. Os monitores tinham uma função de observação e proteção, diferente da simples passagem de pedestres. Fonte: https://ignaciomsarmiento.github.io/assets/Safe_Passage_JUE.pdf, resumo e resultados, DOI 10.1016/j.jue.2019.01.001.
Los Angeles: Chang e Jacobson (2017) encontraram aumento local de crimes durante fechamentos de estabelecimentos de cannabis medicinal e um padrão semelhante em fechamentos temporários de restaurantes por violações sanitárias. A perda de presença de pessoas é um mecanismo sugerido, sem medir diretamente um percentual de efeito de cada pedestre. Fontes: ${sources.chang}; https://doi.org/10.1016/j.jue.2017.04.001. Notícia enviada pelo usuário: https://www.upi.com/Science_News/2017/07/20/Study-finds-inverse-relationship-between-foot-traffic-and-crime/2501500568704/.
Columbus: Browning e colaboradores (2010), Commercial density, residential concentration, and crime. Em 184 setores, homicídios e agressões graves passaram a diminuir após certo nível de concentração de comércio e moradias, mas os roubos continuaram aumentando com essa concentração. A relação não é igual para todos os crimes. Fontes: https://doi.org/10.1177/0022427810365906; https://news.osu.edu/mixed-use-neighborhoods-reduce-some-violent-crimes-study-says/.
Seattle: Lee e colaboradores (2023), Street environments and crime around low-income and minority schools, analisam 656 trechos de rua no entorno de 14 escolas e crimes de 2013 a 2017. Melhor manutenção das ruas e qualidade visual dos edifícios se associaram a menos crimes. A pesquisa também encontrou relações positivas entre iluminação/observação percebida e crimes patrimoniais, sem demonstrar causalidade ou que a iluminação aumenta crimes. Não é uma comprovação automática de olhos da rua. Fonte: https://pmc.ncbi.nlm.nih.gov/articles/PMC9879312/, resumo e discussão, DOI 10.1016/j.landurbplan.2022.104676.`,{section:'Presença de pessoas e ambiente urbano',seconds:45});
text(s,'Jane Jacobs (1961): moradores, comerciantes e pessoas\ncirculando podem favorecer a observação do espaço público.',66,190,1148,80,29);
function relationRow(slide,label,body,y){text(slide,label,66,y,273,66,25,C.black,true);text(slide,body,365,y,843,70,26,C.gray);}
relationRow(s,'Chicago (2019)','14% menos crimes violentos com monitores civis\nem trajetos escolares.',300);
relationRow(s,'Los Angeles (2017)','Crimes aumentaram durante fechamentos\nde estabelecimentos e restaurantes.',380);
relationRow(s,'Columbus (2010)','Comércio e moradias: menos homicídios e agressões\na partir de certa concentração, mas mais roubos.',460);
relationRow(s,'Seattle (2023)','Ruas e edifícios bem cuidados associados\na menos crimes no entorno de 14 escolas.',540);
text(s,'Resultados locais. Observação, comércio e manutenção são situações diferentes.',66,624,1140,30,21,C.gray);
source(s,'Fontes: Jacobs; McMillen et al.; Chang e Jacobson; Browning et al.; Lee et al.');

s=slide('Movimento e oportunidades de crime',`A presença de pessoas pode favorecer a observação da rua e também criar oportunidades de crime. Quantidade de ocorrências não equivale a risco individual. Separar contexto, intensidade do movimento e tipo de crime.
Pequim: Song e colaboradores, Residents, Employees and Visitors: Effects of Three Types of Ambient Population on Theft on Weekdays and Weekends in Beijing, China. Publicado online em 2021, edição de 2023. Estudo com 49.280 furtos em espaços externos em 2014 e 2.104 áreas de 1 km². No modelo que considera moradores, trabalhadores e visitantes simultaneamente, mil visitantes adicionais na medida de presença média diária se associaram a aproximadamente 3,8% mais furtos. Trata-se de uma associação ajustada, sem inferir causa ou aumento do risco por pessoa. Fonte: https://pmc.ncbi.nlm.nih.gov/articles/PMC8638235/, resultados, modelo 4.
Santiago: Díaz, Felson, Fernandez, Fossati e Trajtenberg (2026), Eyes on the Street, Threshold Dynamics, and Property Crime, preprint disponibilizado em 08/09/2026. Análise de 72 feiras itinerantes em 3.560 dias de 2013 a 2022. Os furtos se concentraram nos picos de movimento e apareceram entre feiras cujo pico alcançava aproximadamente três vezes o nível sem feira. Não se detectou resposta nos roubos. Esse limite pertence ao contexto e à medida do estudo e não é um valor universal. Fonte: https://www.crimrxiv.com/pub/3j6kkaki, resumo, DOI 10.21428/cb6ab371.ad72fd4e.
Chicago: Pim Pinitjitsamut (2026), How does an Active Street Life Affect Crime? An Investigation into Criminal Opportunities and Deterrence. Estudo preliminar disponibilizado no SSRN em 01/08/2026, escrito em 18/07/2026. Utiliza interdições de ruas em 2018–2019. Interdições para festivais e festas locais elevaram o movimento em cerca de 61% e os crimes em espaços externos no quarteirão interditado em 59%. Sem deslocamento significativo para vizinhos ou efeito detectado em crimes internos ou residenciais. O contexto são eventos, e não prática esportiva cotidiana. Fonte: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7140078, resumo, DOI 10.2139/ssrn.7140078.
Detroit: Mao e colaboradores (2025), Unraveling the Nexus: how street network morphology influences crime in Detroit. Crimes de 2019 em 879 áreas. Mais estabelecimentos de alimentação se associaram a mais agressões, roubos, furtos e furtos de veículos; mais cruzamentos se associaram a menores frequências desses crimes no modelo. São relações ajustadas entre características das áreas, não efeitos comprovados de abrir restaurantes ou cruzamentos. Os pontos de interesse são de 2023, com limitação de período em relação aos crimes de 2019. Fonte: https://www.nature.com/articles/s41599-025-05362-1, resultados e discussão.
Os dois estudos marcados com asterisco são versões preliminares em repositórios e devem ser apresentados como evidências ainda sujeitas a revisão. Esses resultados não fornecem uma previsão para os segmentos esportivos em São Paulo.`,{section:'Relações que dependem do contexto',seconds:45});
text(s,'A relação depende da intensidade do movimento,\ndo tipo de crime e das condições do lugar.',66,190,1148,80,29);
relationRow(s,'Pequim (2023)','+3,8% de furtos por mil visitantes adicionais\nna estimativa do modelo.',300);
relationRow(s,'Santiago (2026)*','Feiras com picos ≈3× o movimento habitual:\nmais furtos, sem efeito detectado nos roubos.',380);
relationRow(s,'Chicago (2026)*','Festivais e festas de rua: ≈61% mais movimento\ne 59% mais crimes em espaços externos.',460);
relationRow(s,'Detroit (2025)','Mais restaurantes associados a mais crimes.\nMais cruzamentos associados a menos crimes.',540);
text(s,'Ocorrências não equivalem a risco individual. *Estudos preliminares.',66,624,1140,30,21,C.gray);
source(s,'Fontes: Song et al.; Díaz et al.*; Pinitjitsamut*; Mao et al.');

s=slide('Crime organizado na cidade de São Paulo',`Fontes sobre a capital paulista.
Ruotti (USP, 2016): tese sobre a atuação do PCC nos distritos periféricos do município. Discute imposição de regras, resolução de conflitos e uso da força. Fonte: ${sources.ruotti}, resumo.
Biderman, De Mello, De Lima e Schneider (2019): estudo sobre 510 favelas da capital e dados de 2005–2009. A presença do PCC foi associada a 11% menos crimes violentos, sem efeito detectado em crimes contra o patrimônio. Combina Disque-Denúncia, Infocrim e localização das favelas. Fonte: ${sources.biderman}, resumo e seção de dados, DOI 10.1007/s10940-018-9393-x.
Alvarenga (2024): compara distritos da capital e questiona atribuir ao PCC o papel principal na queda dos homicídios. Considera condições sociais, população e policiamento. A proporção de moradores em favelas representa indiretamente a possível influência da facção, sem medir sua presença diretamente. Fonte: ${sources.alvarenga}, conclusões, DOI 10.12660/cgpc.v29.90191.
As pesquisas têm períodos e métodos diferentes. Seus dados sobre presença do PCC não foram incorporados ao piloto Strava/SSP.`,{section:'Pesquisas sobre a capital paulista',seconds:45});
line(s,'Ruotti (USP, 2016)','Atuação do PCC nas periferias da capital:\nregras, conflitos e uso da força.',204);
line(s,'Biderman et al. (2019)','11% menos crimes violentos no recorte de 2005–2009.\nSem efeito detectado nos crimes contra o patrimônio.',350);
line(s,'Alvarenga (2024)','Análise dos distritos da capital questiona atribuir\na queda dos homicídios principalmente ao PCC.',497);
source(s,'Fontes: Ruotti, USP, 2016. Biderman et al., 2019. Alvarenga, 2024.');

s=slide('Direção do estudo',`Explorar a distribuição de percursos esportivos e registros criminais em São Paulo, conhecer as bases e identificar caminhos de análise. Não antecipar uma conclusão de relação ou causa. São Paulo concentrou 20% dos registros nacionais de roubo e furto de celular em 2025, com 5,6% da população brasileira. Essa estatística contextualiza a escolha da cidade, não é resultado do piloto. Fonte: ${sources.infographic}, p. 1.`,{section:'Objetivo',seconds:40});
text(s,'Explorar dados do Strava e da SSP\npara conhecer sua distribuição\nna cidade de São Paulo.',66,207,1134,213,47);
text(s,'São Paulo concentrou 20% dos registros de roubo e furto\nde celular do país em 2025.',67,505,1110,103,30,C.gray);
source(s,'Fonte do dado de contexto: FBSP, infográfico do Anuário 2026.');

s=slide('Percursos esportivos do Strava',`O site fornece nome, Local, modalidade, ID e link. A API fornece distância, traçado e contagens acumuladas de tentativas e atletas. athlete_count conta atletas por segmento, não pessoas únicas em toda a cidade. effort_count conta tentativas acumuladas. A consulta não fornece as datas individuais dessas tentativas. Todas as modalidades disponíveis nos segmentos do piloto foram incluídas. A busca no site usada pelo coletor apresenta somente corrida e ciclismo. Imagem da documentação da API, não um segmento do piloto. Fonte: ${sources.strava}, imagem capturada em 27/09/2026.`,{section:'Fonte e conteúdo dos dados',seconds:45});
await image(s,'strava_fonte.png',48,185,780,465);
text(s,'Tentativas\n\nAtletas\n\nTraçado',858,224,350,268,35);
const pl=text(s,'polyline',859,532,345,48,28,C.gray);pl.text.style={typeface:'Arial',fontSize:28,color:C.gray,italic:true};
source(s,'Fonte: documentação da API Strava. Contagens acumuladas por segmento.');

s=slide('Registros criminais da SSP-SP',`As planilhas fornecem identificação do BO, data do fato, data de registro, natureza da ocorrência, tipo de local e coordenadas quando preenchidas. O piloto usa crimes de 2025, ano completo mais recente nas planilhas fornecidas. Há arquivos de 2022 a 2025 para verificações futuras. A unidade de contagem é o boletim após reunir linhas do mesmo BO, respeitando as informações que cada uma acrescenta. Não contar linhas como crimes independentes. Imagem do portal em 27/09/2026. Fonte: ${sources.ssp}.`,{section:'Fonte e conteúdo dos dados',seconds:45});
await image(s,'ssp_fonte.png',48,185,780,465);
text(s,'Datas\n\nTipo de crime\n\nLocalização',858,229,350,277,35);
text(s,'Piloto: crimes de 2025',860,554,343,65,27,C.gray);
source(s,'Fonte: SSP-SP. Arquivos fornecidos de 2022 a 2025.');

s=slide('Tipos de dados nas duas bases',`IDs de segmentos e de BOs são identificadores: apesar dos dígitos, não faz sentido calcular sua média. Contagens são números inteiros. Coordenadas e distâncias são números decimais com unidades e faixa válida. Modalidade, tipo de crime e tipo de local são categorias. Nomes e links são texto. Datas devem representar claramente fato, registro ou consulta. polyline é um texto codificado que representa o trajeto, e precisa ser convertido para desenhá-lo. Fontes: esquema das bases do projeto; ${sources.strava}; ${sources.ssp}.`,{section:'Conhecimento das bases',seconds:45});
table(s,[['Campo','Tipo de dado','Uso e cuidado'],['ID de segmento ou BO','Identificador','Unir e reconhecer registros'],['Tentativas e atletas','Número inteiro','Contagem, com ausente ≠ zero'],['Coordenadas e distância','Número decimal','Localização e unidade de medida'],['Modalidade e tipo de crime','Categoria','Separar grupos comparáveis'],['Nome e link','Texto','Conferir formato e preenchimento'],['Datas','Data e hora','Distinguir fato, registro e consulta']],[340,300,510],{top:202,height:420,size:24});
source(s,'Fontes: campos do Strava e das planilhas SSP utilizadas.');

s=slide('Busca por bairros e outros nomes',`O JavaScript já implementa as buscas ampliadas. A lista inclui os 96 distritos oficiais, variações como Artur/Arthur Alvim e Mooca/Moóca, parques Ibirapuera e Villa-Lobos, vias como Barão de Limeira e nomes de segmentos como Anhangabaú Riders. O campo de busca considera nome e Local, então consultas menores buscam resultados não alcançados pela palavra São Paulo. O limite observado é 334 páginas. Ao atingir o limite ou repetir uma página, o script subdivide por categorias 0 a 5 e depois por terrenos disponíveis na página. Faz consultas Run e Ride. Somente Local exatamente São Paulo é aceito, inclusive ao importar CSVs. Elimina IDs repetidos e salva progresso no navegador. Exporta id,nome,local,modalidade,link. Não garante todos os segmentos. O CSV consolidado atual tem 5.042 IDs, sem ganho verificado da nova coleta. Fontes: src/scraper/coletar_segmentos_sp.js e ${sources.distritos}, art. 2.`,{section:'Extração já implementada',seconds:70});
line(s,'96 distritos','Nomes de bairros, parques, vias\ne segmentos conhecidos.',201);
line(s,'Buscas menores','Categoria e terreno quando a consulta\natinge as 334 páginas observadas.',351);
line(s,'Uma linha por ID','Somente Local igual a “São Paulo”.\nCSV com nome, modalidade e link.',503);
source(s,'Fonte: coletor JavaScript atualizado. Ampliação da busca sem garantia de cobertura total.');

s=slide('Dados ruidosos no Strava',`Distinguir erro de variação real. Buscas diferentes repetem IDs e a lista já os reúne. Nomes semelhantes não garantem duplicação: ID define a linha do segmento. Percursos podem se sobrepor e continuar sendo segmentos distintos. O traçado pode conter imprecisões. As modalidades devem ser examinadas separadamente ao comparar usos. As contagens são acumuladas e atletas podem aparecer em vários segmentos. O uso da plataforma depende de adesão e não cobre toda a população. Valores ausentes exigem nova consulta ou sinalização, sem substituição automática por zero. Fonte: dados do projeto e ${sources.strava}.`,{section:'Qualidade dos dados',seconds:45});
line(s,'Resultados repetidos','Mesmo ID em diferentes buscas.\nNomes parecidos podem ser reais.',205);
line(s,'Traçados imprecisos','Percursos sobrepostos e erros de localização\nexigem conferência.',355);
line(s,'Cobertura desigual','Usuários do aplicativo e várias modalidades.\nContagens acumuladas por segmento.',504);

s=slide('Dados ruidosos na SSP',`Linhas do mesmo boletim podem representar diferentes informações e não devem ser somadas como crimes independentes. Reunir por delegacia, número e ano do BO. Verificar coordenadas ausentes, zeros, valores impossíveis e precisão. Distinguir datas do fato e do registro, formatos e preenchimentos inválidos. Nomes de categorias e tipo de local devem ser padronizados com um registro das escolhas. Crimes sem BO não aparecem na base. Coordenadas sem validade impedem aquela análise de localização, sem exclusão do original. Fonte: planilhas SSP utilizadas; ${sources.ssp}.`,{section:'Qualidade dos dados',seconds:45});
line(s,'Linhas do mesmo BO','Reunir pela identificação do boletim.\nConservar as informações complementares.',205);
line(s,'Datas e coordenadas','Fato e registro são datas diferentes.\nCampos ausentes ou inválidos.',355);
line(s,'Crimes não registrados','O mapa representa os BOs da base.\nNão representa todos os crimes ocorridos.',505);

s=slide('Normalização dos dados',`Distinguir padronização de formatos e ajuste de escala. Formatos: datas, espaços em textos, categorias e unidades. São cuidados do fluxo de preparação, com correções verificadas contra a fonte. Escala: o piloto aplica log(1+contagem), depois divide pelo maior resultado da respectiva medida nos segmentos do mapa. O log reduz a distância entre grandes e pequenas contagens, preservando a ordem. A divisão coloca cada medida entre 0 e 1 para combinar pesos. A escala depende da seleção e precisa ser recalculada quando ela muda. Na normalização pelo maior valor, se todos os valores forem zero, a medida continua zero. Não substitui ausência por zero. Inspiração geral: ${sources.oecd}, pp. 27–31, 84, 103 e 117.`,{section:'Preparação para comparar',seconds:50});
text(s,'Padronização de formatos',65,217,1110,65,38);
text(s,'Datas, textos, categorias e unidades\npara organizar e unir os registros.',67,296,1104,104,30,C.gray);
text(s,'Ajuste das contagens',65,441,1110,65,38);
text(s,'Logaritmo para reduzir diferenças muito grandes.\nDivisão pelo maior valor para comparar as medidas.',67,521,1104,104,30,C.gray);
source(s,'Fonte: cálculo do piloto, inspirado em princípios do manual OCDE/JRC, 2008.');

s=slide('Pesos da pontuação exploratória',`Após o ajuste de escala, a combinação usa 60% de tentativas e 40% de atletas, multiplicada por 100. Tentativas ganham maior peso para destacar o uso repetido, mantendo atletas no cálculo. Pesos iguais dariam a mesma importância às duas medidas. Essa escolha ainda não foi demonstrada melhor para estudar crimes e deve ser comparada com 50%/50%. Contagens correlacionadas, modalidades diferentes e alteração da seleção precisam de verificação. A pontuação não representa número de pessoas, segurança ou risco de assalto. A fórmula específica é do projeto. O manual OCDE/JRC dá fundamentos gerais, sem recomendar essa fórmula para Strava. Fonte: ${sources.oecd}.`,{section:'Escolha a comparar no estudo',seconds:40});
text(s,'60%',68,218,500,153,105);
text(s,'Tentativas\nMaior peso para uso repetido',70,400,536,117,30);
text(s,'40%',674,218,500,153,105,C.gray);
text(s,'Atletas\nParticipação por segmento',676,400,520,117,30,C.gray);
text(s,'Comparar com 50% / 50%. A pontuação não mede risco de crime.',68,584,1110,60,27);
source(s,'Fonte: escolha exploratória do projeto. Fundamentos: OCDE/JRC, 2008.');

s=slide('Valores ausentes e exclusão de linhas',`A tabela distingue ações adequadas, sem afirmar que todo preenchimento já foi feito. Originais preservados. ID de segmento repetido é reunido na lista. Coordenadas inválidas retiram o BO da análise de localização, sem inventar um ponto médio. Contagem ausente: repetir consulta ou sinalizar, sem assumir zero. Textos: corrigir apenas formato confirmado. Reunir linhas do mesmo BO exige identificar boletim e informações complementares, não apagar tudo com coordenadas iguais. Substituição pela mediana é uma possibilidade futura para campos numéricos apropriados, com justificativa e comparação do resultado, nunca para IDs, coordenadas ou contagens acumuladas do piloto. Nenhuma substituição desse tipo foi realizada. Fonte: regras de preparação das bases do projeto.`,{section:'Tratamento com justificativa',seconds:55});
table(s,[['Problema','Ação adequada','Cuidado'],['ID repetido','Reunir em uma linha','Preservar originais'],['Coordenada inválida','Retirar do mapa','Não usar a média'],['Contagem ausente','Consultar ou sinalizar','Ausência não é zero'],['Texto irregular','Padronizar o formato','Conservar o significado']],[310,420,420],{top:220,height:328,size:24});
text(s,'Mediana: possibilidade para campos adequados, com justificativa.\nNão foi aplicada às coordenadas ou contagens do piloto.',67,578,1120,67,24,C.gray);

s=slide('Primeira visualização conjunta',`21 segmentos foram usados no teste piloto. A imagem mostra 20 traçados no mapa do recorte municipal do piloto, incluindo corrida, ciclismo, patinação e caminhada, com a combinação 60%/40%, vias públicas e distância de até 2 km. Um segmento que ultrapassava a divisa foi retirado nessa versão. A regra atual da lista de descoberta é Local exatamente São Paulo, que deve ser distinguida desse recorte do piloto. O mapa permite observar os dados e escolher perguntas. As manchas representam concentração com suavização, não limites de segurança ou posição precisa de cada BO. Usar uma imagem sem catálogo de todos os filtros. Fontes: Strava 27/09/2026, SSP 2025, https://www.openstreetmap.org/copyright.`,{section:'MVP do piloto',seconds:40});
await image(s,'piloto_combined_public_2000.png',52,185,1120,417);
text(s,'21 segmentos consultados. Comparação inicial por localização.',67,620,1090,32,23,C.gray);
source(s,'Fontes: Strava, consulta de setembro/2026. SSP, crimes de 2025. OpenStreetMap.');

s=slide('Limitações da comparação',`A API não fornece as datas de cada tentativa dos atletas. Portanto, não conseguimos ligar o uso acumulado dos segmentos à temporalidade dos crimes das mesmas áreas. SSP 2025 versus consulta Strava setembro/2026 são períodos diferentes. athlete_count não pode ser somado entre segmentos como pessoas únicas. A descoberta não garante um censo, e o filtro Local é o rótulo exibido pelo site. Nem todos usam Strava e nem todo crime gera BO. Pesos, distâncias e suavização mudam a visualização. Não classificar local como seguro ou perigoso pelo calor e não inferir causa. Fontes: documentação Strava e bases do piloto.`,{section:'Interpretação dos resultados',seconds:50});
text(s,'Sem datas individuais das tentativas\nContagens de períodos diferentes\nCobertura parcial nas duas fontes',65,218,1147,230,40);
text(s,'A comparação inicial é por localização.\nO mapa não demonstra que o esporte reduz ou aumenta crimes.',67,533,1120,112,29,C.gray);

s=slide('Próximas etapas de exploração',`Prioridades: executar e conferir a coleta ampliada já implementada, verificar cobertura e dados ausentes, separar modalidades e tipos de crime quando a análise exigir, examinar distribuições e mapas, comparar pesos e distâncias e registrar critérios de exclusão. Iluminação, comércio, parques e população são possíveis informações adicionais dependentes de novas fontes. Aprendizagem de máquina é uma possibilidade secundária do brainstorm, sem modelo definido ou treinamento. Metrô permanece como alternativa caso o Strava se torne inviável. CET foi retirada porque não se encontrou base completa adequada ao objetivo. O objetivo segue aberto e será refinado ao conhecer os dados.`,{section:'Desenvolvimento do trabalho',seconds:45});
line(s,'Ampliar e conferir','Executar a busca por bairros e outros nomes.\nVerificar cobertura e preenchimento.',204);
line(s,'Explorar os padrões','Separar esportes e tipos de crime.\nComparar mapas, pesos e distâncias.',351);
text(s,'Aprendizagem de máquina: possibilidade secundária, sem modelo definido.',67,519,1120,85,28,C.gray);
text(s,'Metrô: alternativa. CET: retirada da proposta.',67,613,1110,38,24,C.gray);

s=slide('', 'O trabalho começa pelo conhecimento das fontes e seus limites. A coleta por nomes de bairros e outros termos já está implementada, enquanto a análise inicial continua exploratória. As próximas perguntas devem surgir das verificações dos dados, sem presumir relação causal entre prática esportiva e criminalidade.',{dark:true,seconds:25});
text(s,'CONCLUSÃO',65,44,1050,35,18,C.light);
text(s,'Conhecer os dados\npara explorar a cidade',60,173,1150,191,66,C.white);
text(s,'Qualidade das fontes\nPerguntas orientadas pelos dados',64,438,1030,150,37,C.light);

const referenceGroups = [
 {heading:'Contexto e fontes dos dados',items:[
  ['Datafolha (2025)','Prática de atividade física no Brasil', '53% praticam atividades físicas no dia a dia. Pesquisa de dezembro de 2024, publicada em janeiro de 2025.', sources.datafolha],
  ['IBGE (PNAD 2015)','Esporte e atividade física', 'Práticas de esporte e atividade física: 2015. Rio de Janeiro: IBGE, 2017. Páginas 29 e 35, tabela 7.', sources.ibge],
  ['FBSP (2026)','Anuário de Segurança Pública', 'Anuário Brasileiro de Segurança Pública 2026. Dados de 2025, tabelas 1 e 15.', sources.anuario],
  ['FBSP (2026)','Infográfico do Anuário', 'Infográfico do Anuário Brasileiro de Segurança Pública 2026, páginas 1 e 2.', sources.infographic],
  ['Ruotti (USP, 2016)','Atuação do PCC nas periferias', 'RUOTTI, Caren. Pretensão de legitimidade do PCC: justificação e reconhecimento de suas práticas nas periferias da cidade de São Paulo. Tese de doutorado em Sociologia, FFLCH, Universidade de São Paulo, 2016. DOI: 10.11606/T.8.2016.tde-24112016-130450.', sources.ruotti],
  ['Strava','API de segmentos', 'API Reference: Get Segment; DetailedSegment. Consulta do piloto em 27/09/2026.', sources.strava],
  ['Strava','Limites de acesso à API', 'Rate Limits. Documentação dos limites de requisições.', 'https://developers.strava.com/docs/rate-limits/'],
  ['SSP-SP','Base de dados criminais', 'São Paulo (Estado). Secretaria da Segurança Pública. Consultas: Base de Dados. Planilhas SPDadosCriminais de 2022 a 2025. Piloto: 2025. Contagens de BOs em vias públicas: cálculo próprio sobre a planilha fornecida de 2025, com seleção pela data do fato.', sources.ssp],
  ['IBGE (2022)','Malha municipal de São Paulo', 'Malha municipal 2022: São Paulo. Arquivo SP_Municipios_2022.zip. Fonte do recorte municipal.', 'https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2022/UFs/SP/'],
 ]},
 {heading:'Estudos sobre pessoas e crimes',items:[
  ['Biderman et al. (2019)','PCC e crimes na capital (2005–09)', 'BIDERMAN, Ciro; DE MELLO, João Manoel Pinho; DE LIMA, Renato Sérgio; SCHNEIDER, Alexandre. Pax Monopolista and Crime: The Case of the Emergence of the Primeiro Comando da Capital in São Paulo. Journal of Quantitative Criminology, 35, 573–605, 2019. DOI: 10.1007/s10940-018-9393-x.', sources.biderman],
  ['Jacobs (1961)','Morte e vida de grandes cidades', 'JACOBS, Jane. The Death and Life of Great American Cities. Capítulo The uses of sidewalks: safety. Nova York: Random House, 1961. Trecho sobre segurança das calçadas e olhos da rua.', 'https://www.columbia.edu/itc/journalism/stille/Politics%20Fall%202007/Readings%20--%20Weeks%201-5/Jane%20Jacobs%20Sidewalks.pdf'],
  ['McMillen et al. (2019)','Monitores civis em Chicago', "MCMILLEN; SARMIENTO-BARBIERI; SINGH. Do more eyes on the street reduce Crime? Evidence from Chicago's Safe Passage Program. Journal of Urban Economics, 2019. DOI: 10.1016/j.jue.2019.01.001.", 'https://ignaciomsarmiento.github.io/assets/Safe_Passage_JUE.pdf'],
  ['Chang e Jacobson (2017)','Fechamentos em Los Angeles', 'CHANG, Tom Y.; JACOBSON, Mireille. Going to Pot: The Impact of Dispensary Closures on Crime. Journal of Urban Economics, 2017. DOI: 10.1016/j.jue.2017.04.001. Artigo disponível também em https://doi.org/10.1016/j.jue.2017.04.001.', sources.chang],
  ['Browning et al. (2010)','Comércio e moradias em Columbus', 'BROWNING et al. Commercial density, residential concentration, and crime: Land use patterns and violence in neighborhood context. Journal of Research in Crime and Delinquency, 2010. DOI: 10.1177/0022427810365906.', 'https://doi.org/10.1177/0022427810365906'],
  ['Lee et al. (2023)','Ambiente das ruas em Seattle', 'LEE et al. Street environments and crime around low-income and minority schools: Adopting an environmental audit tool to assess crime prevention through environmental design (CPTED). Landscape and Urban Planning, 232, 104676, 2023. DOI: 10.1016/j.landurbplan.2022.104676. Publicado online em 2022.', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC9879312/'],
  ['Song et al. (2023)','Moradores e visitantes em Pequim', 'SONG et al. Residents, Employees and Visitors: Effects of Three Types of Ambient Population on Theft on Weekdays and Weekends in Beijing, China. Journal of Quantitative Criminology, edição de 2023, publicação online em 2021. DOI: 10.1007/s10940-021-09538-1.', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC8638235/'],
  ['Díaz et al. (2026)*','Movimento nas feiras de Santiago', 'DÍAZ, Carlos; FELSON, Marcus; FERNANDEZ, Franco; FOSSATI, Sebastian; TRAJTENBERG, Nicolas. Eyes on the Street, Threshold Dynamics, and Property Crime. CrimRxiv, 08/09/2026. Estudo preliminar. DOI: 10.21428/cb6ab371.ad72fd4e.', 'https://www.crimrxiv.com/pub/3j6kkaki'],
  ['Pinitjitsamut (2026)*','Eventos de rua em Chicago', 'PINITJITSAMUT, Pim. How does an Active Street Life Affect Crime? An Investigation into Criminal Opportunities and Deterrence. SSRN, disponibilizado em 01/08/2026. Estudo preliminar. DOI: 10.2139/ssrn.7140078.', 'https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7140078'],
  ['Mao et al. (2025)','Ruas e estabelecimentos em Detroit', 'MAO et al. Unraveling the Nexus: how street network morphology influences crime in Detroit. Humanities and Social Sciences Communications, 12, 981, 2025. DOI: 10.1057/s41599-025-05362-1.', 'https://www.nature.com/articles/s41599-025-05362-1'],
 ]},
 {heading:'Métodos e fontes complementares',items:[
  ['Alvarenga (2024)','PCC e queda dos homicídios', 'ALVARENGA, Bruno de Freitas. PCC ou políticas públicas? Uma análise da redução dos homicídios em São Paulo. Cadernos Gestão Pública e Cidadania, 29, 2024. DOI: 10.12660/cgpc.v29.90191. Comparação dos distritos do município de São Paulo.', sources.alvarenga],
  ['OCDE, União Europeia e JRC (2008)','Normalização e escolha de pesos', 'OECD; EUROPEAN UNION; JOINT RESEARCH CENTRE. Handbook on Constructing Composite Indicators: Methodology and User Guide. Paris: OECD Publishing, 2008. Páginas 27–31, 84, 103 e 117. A fórmula específica do piloto é uma escolha do projeto.', sources.oecd],
  ['Google','Codificação do traçado', 'Encoded Polyline Algorithm Format. Documentação do traçado codificado.', 'https://developers.google.com/maps/documentation/utilities/polylinealgorithm'],
  ['SciPy','Suavização do mapa de calor', 'scipy.ndimage.gaussian_filter. Documentação da função usada na suavização do piloto.', 'https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.gaussian_filter.html'],
  ['Scikit-learn','Regressão de Poisson', 'Poisson regression and non-normal loss. Referência anterior sobre uma possibilidade de aprendizagem de máquina. Uso secundário, sem modelo treinado ou aplicação no piloto.', 'https://scikit-learn.org/stable/auto_examples/linear_model/plot_poisson_regression_non_normal_loss.html'],
  ['OpenStreetMap Contributors','Cartografia e licença', 'Copyright and License. Fonte da cartografia das capturas do piloto.', 'https://www.openstreetmap.org/copyright'],
  ['São Paulo (Município, 1992)','Lei 11.220: os 96 distritos', 'Lei nº 11.220, de 20 de maio de 1992, artigo 2. Lista de distritos usada para ampliar os termos da busca de segmentos.', sources.distritos],
  ['UPI (2017)','Notícia sobre Los Angeles', 'Study finds inverse relationship between foot traffic and crime. 20/07/2017. Notícia sobre o estudo de Chang e Jacobson, não uma pesquisa independente.', 'https://www.upi.com/Science_News/2017/07/20/Study-finds-inverse-relationship-between-foot-traffic-and-crime/2501500568704/'],
  ['Ohio State University (2010)','Notícia sobre Columbus', 'Mixed-use neighborhoods reduce some violent crimes, study says. Divulgação institucional do estudo de Browning e colaboradores, não uma pesquisa independente.', 'https://news.osu.edu/mixed-use-neighborhoods-reduce-some-violent-crimes-study-says/'],
 ]},
];
const completeReferences=referenceGroups.map(g=>g.heading+'\n'+g.items.map(([label,short,title,url])=>`${label}. ${title}\n${url}`).join('\n\n')).join('\n\n');
s=slide('Referências',`Lista completa das fontes da introdução, dos estudos sobre presença de pessoas e crimes e das referências anteriores sobre dados, mapas e métodos. As referências do slide são abreviadas para caber em uma página. Os títulos completos e os links estão abaixo. Os dois estudos marcados com asterisco são versões preliminares. Scikit-learn é uma referência para uma possibilidade secundária, sem aplicação no piloto. UPI e Ohio State divulgam estudos que também aparecem nas referências acadêmicas.\n\n${completeReferences}`,{seconds:0});
for(let col=0;col<referenceGroups.length;col++){
 const g=referenceGroups[col]; const x=64+col*398;
 text(s,g.heading,x,172,377,35,21,C.black,true);
 for(let row=0;row<g.items.length;row++){
  const [label,short]=g.items[row]; const y=216+row*43;
  text(s,label,x,y,377,24,19,C.black);
  text(s,short,x,y+20,377,24,18.5,C.gray);
 }
}
source(s,'*Estudos preliminares. Títulos completos e links de todas as fontes nas notas deste slide.');

const candidate=path.join(build,'candidate.pptx');
await (await PresentationFile.exportPptx(deck)).save(candidate);
console.log('Slides criados:',deck.slides.items.length,'tempo sugerido:',notes.reduce((a,n)=>a+n.seconds,0),'segundos');
const finalPath=path.join(build,'validated',`slides-${Date.now()}.pptx`);
await fs.mkdir(path.dirname(finalPath),{recursive:true});
await finalizePresentation({
 workspaceDir:root,candidatePath:candidate,finalPath,
 pythonExecutable:path.join(runtime,'python/python.exe'),
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit','--require-native-table-slide','12','--require-native-table-slide','18'],
 explicitTotalSlideCount:23,requiredNativeTableOwnerSlides:[12,18],requiredNativeChartOwnerSlides:[],
 fontPolicy:{basis:'design',families:['Arial']},verifyArtifactToolImport:true,
 receiptPath:path.join(build,`${path.basename(finalPath)}.validation.json`),
});
const rendered=await PresentationFile.importPptx(await FileBlob.load(finalPath));
for(let i=0;i<rendered.slides.items.length;i++){
 const png=await rendered.export({slide:rendered.slides.items[i],format:'png',scale:1});
 await fs.writeFile(path.join(build,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));
}
await fs.writeFile(path.join(build,'speaker-notes.json'),JSON.stringify(notes,null,2));
await fs.writeFile(path.join(build,'latest-final-path.txt'),finalPath);
console.log('Versão validada e renderizada:',finalPath);
let deliveredPath=path.join(output,'pre-projeto-slides-ELCIO-GUILHERME.pptx');
try { await fs.copyFile(finalPath,deliveredPath); } catch(error) {
 if (!['EBUSY','EACCES','EPERM'].includes(error.code)) throw error;
 deliveredPath=path.join(output,'pre-projeto-slides-ELCIO-GUILHERME-revisado.pptx');
 await fs.copyFile(finalPath,deliveredPath);
}
console.log('PPTX atualizado:',deliveredPath);
