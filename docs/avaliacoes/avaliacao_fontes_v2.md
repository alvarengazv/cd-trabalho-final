# Reavaliação independente da pesquisa bibliográfica e de notícias (v2)

**Objeto:**
- `reports/Crime e mobilidade ativa em São Paulo.md`, versão revista após `avaliacao_fontes.md`;
- as 7 notas em `research_notes/Crime e mobilidade ativa em São Paulo/`;
- `docs/analises_exploratorias.md`, quanto ao uso da literatura.

**Data:** 23/11/2026.

**Método:**
- leitura integral do relatório, da análise exploratória e de `dados_do_projeto.md`;
- leitura dirigida das demais notas, com busca por todos os trechos ligados aos problemas P1–P21;
- conferência na web de **23 afirmações com link**, diferentes das 28 já conferidas na primeira avaliação e priorizando as fontes novas ou alteradas. Foram usados WebFetch, WebSearch, Crossref e a extração direta de texto do PDF do Informe Urbano 70;
- recálculo da aritmética das somas e variações novas.

Nenhum arquivo avaliado foi editado.

---

## 1. Nota: **8,0 / 10**

### Justificativa

**O que melhorou de fato (e sustenta a subida de 6,5 para 8,0)**

1. **Os três erros críticos foram corrigidos em todos os pontos em que apareciam.**
   - Latrocínio (P1): os 31 casos agora são o acumulado de jan–jul. O resumo, as tabelas, o confronto, as lacunas, a conclusão e as notas foram corrigidos, e o relatório registra o erro anterior de forma transparente.
   - DOI de Chalfin × Ramos (P2): corrigido também na análise exploratória.
   - Pampulha (P3): agora descrita como cenário hipotético.
2. **A base das séries criminais mudou de patamar.** As séries de roubo, furto, homicídio, latrocínio e estupro passaram a se apoiar em notas da SMSU/Prefeitura e da Agência SP, ou em Folhapress e Estadão Conteúdo citando a SSP. Conferi 10 dessas fontes, e todos os números conferem. A soma jan–ago + set de 2026 (58.093 + 6.213 = 64.306; 68.222 + 7.966 = 76.188; −15,6%) está correta. Os agregadores (Crime Brasil, DCM, B News, PAIPEE, SP Diário) foram rebaixados a "fonte secundária" e não servem mais de gabarito.
3. **A convenção epistêmica agora é aplicada de forma visível e quase sempre correta.** Há rótulos para quatro situações: "não verificado na íntegra", "não confirmado em fonte oficial", "fonte secundária" e "registro bibliográfico". Pendências como o furto de jan–set/2026, a composição do estupro e o latrocínio anual de 2025 são declaradas, e não escondidas.
4. **A imparcialidade melhorou.**
   - Ibirapuera: o entorno (+69%) aparece agora ao lado do interior do parque (−23,5%).
   - O furto aparece como "oscila", e não como "não caiu".
   - A divergência entre Malleson & Andresen e Andresen (2006) foi registrada.
   - Os vereditos passaram de "valida" para "reproduz (mesma fonte primária)".
   - A conclusão diz "não encontrado nas buscas".
5. **A taxa de acerto na nova amostra é alta.** Das 23 afirmações, 18 foram verificadas, 5 parcialmente e **nenhuma estava incorreta**.

**O que impede uma nota maior**

1. **O gabarito oficial continua ausente (P5, parcial).** A tabela da SSP por município não foi extraída. A referência do confronto é uma fonte governamental com interesse no resultado (a SMSU) mais a imprensa. Unidades (ocorrências × vítimas × "registros") e critérios de data seguem sem confirmação em tabela oficial. Para a seção de maior valor original do trabalho, essa ainda é a fragilidade estrutural principal.
2. **Uma incoerência dada como "não esclarecida" pode ser esclarecida pela própria fonte citada (OD/IU 70).** O IU 70 mostra, no mesmo gráfico 2b, que a bicicleta tem 0,8% → 1,1% das viagens atraídas e que a caminhada **caiu** de 29,1% para 26,2% nessa base. O relatório afirma, em vez disso, que "a caminhada também cresceu", com base em outra página cuja base não é declarada. Ver R1.
3. **Leituras úteis continuam por fazer, embora já identificadas.** O resumo de Ramos et al. (2021) é acessível e dá exatamente a recomendação de escala que o projeto precisa: granularidade ótima entre segmento e bairro, e concentração menos intensa que a prevista pela "lei". Mesmo assim, continua classificado como "conteúdo não lido". Browning & Jackson (PMC) e Nivette também seguem sem leitura.
4. **Restam pequenas atribuições sem lastro na fonte citada.** O caso mais claro são as "mínimas mensais na capital" atribuídas à Agência SP. Algumas sínteses também são simplificadas: Gomes et al. 2023 e os vereditos do latrocínio.
5. **Erros menores da análise exploratória continuam ali.** O Gini aparece como "0,58 e 0,73", mas a tabela vai até 0,71. A "lei" de micro-lugares é aplicada a células de 1 km sem ressalva.

Uma nota de 8,0 reconhece uma revisão séria e honesta, que eliminou os erros que invertiam conclusões. Ela também registra que o material ainda não fecha o confronto com a fonte oficial e deixa algumas leituras e uma incoerência de denominador por resolver. Com R1–R4 resolvidos, sobretudo com a extração da tabela da SSP, o material chegaria a 8,5–9.

---

## 2. Status dos problemas da avaliação anterior

| # | Problema | Status | Evidência no texto atual |
|---|---|---|---|
| P1 | Latrocínio "31 em 2024" | **Resolvido** | Rel. l.3, 17, 24, 160, 194 e 226; `crime_sao_paulo_tendencias.md` l.21; `dados_do_projeto.md` l.27. Ressalva menor: a leitura jan–jul é inferida por aritmética entre duas notas, e a nota decisiva, da Agência SP de 30/09/2025, não é citada. As fontes citadas dizem "em todo o ano" (ver R6) |
| P2 | DOI Chalfin × Ramos | **Resolvido** | Rel. l.89; `metodologia_espacial.md` l.16–17; `analises_exploratorias.md` l.45. Conferi Chalfin, Kaplan & Cuellar, *JRCD* 58(4):467–504, e a frase "considerably weaker…" na Crossref |
| P3 | Pampulha como taxa medida | **Resolvido** | Rel. l.81; `dados_strava_validade.md` l.48 e l.54 |
| P4 | Convenção epistêmica violada | **Resolvido, com resíduo** | Convenção reescrita (l.5) e aplicada a Weisburd, Sou da Paz 2017, Grade IBGE, Justice Quarterly e Crime Brasil. Resíduo: "mínimas mensais na capital" atribuídas à Agência SP (l.15), sem lastro na página (R3) |
| P5 | Séries via agregadores | **Parcialmente resolvido** | Os agregadores foram rebaixados e as notas da SMSU e a imprensa de referência foram conferidas. A tabela oficial da SSP continua não extraída (l.5, 211; fonte prioritária #1 "não aberto") |
| P6 | Ibirapuera: entorno × parque | **Resolvido** | Rel. l.37 e l.203. Conferi Acessa/Folhapress e Metrópoles |
| P7 | "Furto não caiu" | **Resolvido** | Rel. l.7, 13, 22, 156 e 192 |
| P8 | Crime Brasil × projeto (escopo) | **Resolvido** | Rel. l.11, 33 e 156 |
| P9 | "Valida/confirma" | **Resolvido, com resíduo** | Rel. l.3, 152 e 187. Resíduo: l.164 ainda usa "confirma" e "confirmam, um a um" para anomalias, e o "Reproduz" do latrocínio é um teste fraco (R7) |
| P10 | R × R² | **Resolvido** | Rel. l.81; `dados_strava_validade.md` l.12, com a inconsistência interna da fonte sobre Glasgow registrada (l.22) |
| P11 | Bicicleta na OD | **Parcialmente resolvido** | Os absolutos foram atribuídos corretamente ao IU 70 (conferido). Mas a "não conciliação" é resolvível pelo próprio IU 70, e "a caminhada também cresceu" contradiz a base de viagens atraídas (R1) |
| P12 | "88% no furto" no resumo | **Resolvido** | Rel. l.3 usa a PNAD 2009 e marca a série do Insper como fonte secundária |
| P13 | Chang & Jacobson, "reabertura" | **Resolvido** | Rel. l.53; teoria l.66, 91 e 140. Conferi a USC News: +14–16%, +23–24%, "up to 30%" e janela de 10 dias |
| P14 | "Não existe" → "não encontrado" | **Resolvido** | Rel. l.55 e 224, com citação de Ferster et al. |
| P15 | Weisburd "confirma"; Gini 0,73 | **Não resolvido** (no essencial) | `analises_exploratorias.md` l.43: "como prevê a 'lei de concentração'" aplicado a 5% de células de 1 km. l.44: "entre 0,58 e 0,73", mas a tabela vai até 0,71. O registro de correções declara o arquivo fora do escopo (R5) |
| P16 | Runner's World sem ressalva | **Resolvido** | O trecho saiu de `analises_exploratorias.md`. O relatório (l.63) e as notas (teoria l.136) mantêm a ressalva "online e autosselecionada" |
| P17 | Malleson & Andresen × Andresen 2006 | **Resolvido** | Rel. l.59 |
| P18 | Lacunas fecháveis | **Parcialmente resolvido** | Agora estão apontadas (l.215–216), mas não fechadas. Browning & Jackson (PMC), Nivette e Ramos et al. continuam sem leitura, e o resumo de Ramos é acessível (R2) |
| P19 | Strava como denominador nas notas | **Resolvido** | A decisão foi registrada nas notas e o relatório está coerente (l.93) |
| P20 | Estupro: hipótese como veredito | **Resolvido** | Rel. l.168 e l.195. A DGABC confirma que a matéria não informa se o estupro de vulnerável está incluído |
| P21 | Ceccato "2020" | **Resolvido** | Rel. l.136 e l.248 |

**Saldo:** 16 resolvidos (2 com resíduo), 4 parcialmente resolvidos (P5, P11, P18 e, em parte, P4/P9 pelos resíduos) e 1 não resolvido (P15).

---

## 3. Nova verificação independente (23 afirmações)

Legenda: **V** = verificado; **P** = parcialmente verificado; **NV** = não verificado; **I** = incorreto.

| # | Afirmação (local) | Fonte citada | Resultado | Observação |
|---|---|---|---|---|
| 1 | Latrocínio 2024: 53 vítimas, +23,2% (rel. l.17, 24, 160) | Estadão Conteúdo/InfoMoney, 01/04/2025 | **V** | Frase literal confirmada. O texto não atribui o total anual explicitamente à SSP (só os dados de fevereiro). `correcoes_fontes.md` diz "SSP via Estadão": é uma atribuição levemente forçada |
| 2 | "Queda histórica": 24 (2025) × 31 (2024), em jan–jul (rel. l.17) | Agência SP, 29/08/2025 | **P** | Os números conferem, mas a página diz "Em todo o ano" e não declara jan–jul para o latrocínio. A leitura jan–jul é inferência coerente (os demais indicadores são de "sete meses", mais a aritmética da nota de 30/09/2025), mas o relatório a apresenta como fato, sem citar a nota decisiva |
| 3 | Idem (rel. l.17) | Jovem Pan, 30/08/2025 | **P** | Mesma situação. A matéria traz ainda homicídios na capital em jan–jul: 292 × 258 |
| 4 | Homicídio 2025: 530 × 498 vítimas (+6,4%); furto 250,1 × 241,3 mil (+3,6%); roubo −14,6% (rel. l.13, 15) | Estadão Conteúdo/Viva, 30/01/2026 | **V** | As unidades conferem: vítimas no homicídio, ocorrências no furto. O relatório usa 241.369 (Folha) para 2024 e `dados_do_projeto.md` usa 241,3 mil, uma diferença desprezível |
| 5 | Roubos 2025: 98.358, "inclui banco e carga"; 115.172 em 2024; latrocínio −25%, com redação ambígua (rel. l.11, 17) | SMSU/Prefeitura | **V** | Confere. A ambiguidade do latrocínio é real ("39" em "dezembro" × 52), e o relatório a sinaliza corretamente |
| 6 | Roubos jan–ago 2026: 58.093 × 68.222 (rel. l.11) | SMSU, ago/2026 | **V** | Confere, com dados atribuídos à SSP |
| 7 | Setembro/2026: roubos 6.213 × 7.966; furtos 18.469 × 22.171 (−16,7%) (rel. l.11, 13) | SMSU, set/2026 | **V** | Confere. A nota não traz acumulado, então a soma jan–set é cálculo do relatório, como ele declara. A aritmética está correta |
| 8 | Homicídio jan–set 2026: 338 × 376 (−10,1%), capital (rel. l.15, 23) | Correio da Manhã, 30/10/2026 | **V** | O texto é explicitamente sobre a capital. Latrocínio: 23 × 28 |
| 9 | Estupro jan–set 2026: 2.458, +11,5%, capital (rel. l.17, 25, 168) | DGABC/Estadão Conteúdo, 29/10/2026 | **V** | Confere ("ocorrências"). A matéria não diz se inclui estupro de vulnerável, o que é coerente com o rótulo do relatório |
| 10 | 268 × 232 homicídios no 1º sem/2025, "repetido pela SSP" (rel. l.15) | Estadão Conteúdo/InfoMoney, 01/08/2025 | **V** | Atribuído à SSP (divulgação de 31/07/2025) |
| 11 | "O governo destacou mínimas mensais na capital e queda de 3,1% no estado" (rel. l.15) | Agência SP (balanço 2025) | **P** | O estado teve −3,1% (2.438 × 2.517), o que confere. As **"mínimas mensais na capital" não constam** da página (R3) |
| 12 | Ibirapuera: entorno 472 → 800 (+69%); interior 115 → 88 (−23,5%); Urbia "não refletem necessariamente…", "bolha de segurança" (rel. l.37) | Acessa/Folhapress, 18/03/2026 | **V** | Confere. A matéria traz também o contexto municipal (furto e roubo de celular na cidade de 163.437 para 161.666, −1,1%), que o relatório omite e que reforçaria o contraste (R8) |
| 13 | Ao menos 50 furtos ou tentativas, out–dez/2025, relatórios da Urbia, sem garantia de que foram dentro do parque (rel. l.37) | Metrópoles, 23/02/2026 | **V** | 43 furtos + 7 tentativas. A ressalva de local é fiel (10 têm logradouro "Parque Ibirapuera"; 114 furtos de celular estão na Av. Pedro Álvares Cabral) |
| 14 | Viagens atraídas: bicicleta 212.501 → 238.988 (+12%), único modo com aumento; a pé e coletivo perdem ~2 milhões cada (rel. l.132) | Informes Urbanos 70, p. 3 (texto extraído do PDF) | **V** | Confere literalmente (−2.215.914 a pé e −2.019.767 no coletivo). A mesma página também traz as participações nas viagens atraídas: bicicleta 0,8% → 1,1% e **a pé 29,1% → 26,2%**. Ver R1 |
| 15 | Participação: caminhada 28% → 31% e bicicleta 1% → 2% (rel. l.132) | Gestão Urbana ?p=50888 | **P** | Os números conferem, mas a página não declara a base (fala em "total de deslocamentos"). O relatório os opõe aos absolutos de viagens atraídas como se fossem a mesma base. As duas séries vêm de bases diferentes, e o IU 70 resolve a "não conciliação" (R1) |
| 16 | Sé: 222.501 viagens atraídas × 23.832 residentes, "8 vezes"; 11 distritos ≥ 3× (rel. l.132) | (relatório cita Gestão Urbana; conferido no IU 70, p. 5) | **V** | Confere no IU 70, inclusive a lista dos 11 distritos. A razão aritmética é 9,3×, e o "8 vezes" é da própria Prefeitura |
| 17 | Ramos, Silva, Clarke & Prates (2021), *JQC* 37(2):419–443, sobre BH e granularidade (rel. l.89; análises l.45) | Crossref e KrimDok (resumo via busca) | **V** (metadados); **P** (uso) | Metadados conferem. O resumo, acessível por KrimDok e pela busca, diz que a granularidade ótima fica entre segmento e bairro, que 11–23% das unidades concentram metade do crime e que a concentração é "menos intensa" que a prevista pela lei. Isso sustenta o uso feito na análise exploratória (instabilidade em escala fina), mas o relatório ainda o trata como "conteúdo não lido" e não usa o achado (R2) |
| 18 | Chalfin, Kaplan & Cuellar (2021), *JRCD* 58(4):467–504; "considerably weaker than has been documented in the empirical literature" (rel. l.89) | Crossref | **V** | Volume, páginas e frase conferem |
| 19 | Chang & Jacobson via USC: +14–16% (1/4 de milha) e +23–24% (1/8 de milha); restaurantes "até 30%"; janela de 10 dias (rel. l.53) | USC News | **V** | Confere. Os restaurantes reabriram, em média, em 2 dias, e as notas registram isso |
| 20 | Desde nov/2024, os termos do Strava proíbem o uso de dados da API em IA, sem exceção para pesquisa (rel. l.83) | Strava Press | **V** | Vigente desde 11/11/2024; anúncio de 15/11, atualizado em 19/11. Não há exceção para pesquisa |
| 21 | Faria (2024): 25% dos furtos em 0,4% dos segmentos (2021), Gini perto de 0,90 (rel. l.89; metodologia l.17) | DOAJ (403); conferido no OpenEdition/Confins | **V** | 25% em 0,40% e 50% em 2,56%. O Gini do furto vai de 0,88 a 0,91. A estabilidade dos hot spots é de 72,32% (2018 → 2021) |
| 22 | Rede cicloviária de 767,7 km "em maio de 2025"; meta de 1.000 km até 2028 (rel. l.136) | SETRAM | **V** | Confere. A data de referência é implícita (publicação de 07/05/2025) |
| 23 | Cerca de 70 crimes por dia nos arredores de estações no início de 2025, com a Paulista em destaque (rel. l.136) | SBT News | **V** | 4.188 casos em jan–fev/2025 (furto, roubo e lesão; dados da SSP). Nuance omitida: o maior volume está nas vias da Linha Azul |
| — | Gomes et al. (2023): "crimes patrimoniais e de drogas diminuíram em 2020", desenho transversal (rel. l.53) | RBSP | **P** (extra) | O desenho foi descrito corretamente. A síntese é seletiva: homicídio, latrocínio e estupro também caíram, enquanto lesão corporal, ameaça à mulher e feminicídio subiram (R9) |

**Resumo:** 18 V, 5 P (2, 3, 11, 15 e 17, mais o item extra), 0 NV e 0 I. Diferentemente da primeira amostra, nenhuma leitura inverte a conclusão. As parciais são de atribuição, de base ou de completude.

---

## 4. Problemas remanescentes (por gravidade)

### Graves

**R1. OD 2023: a incoerência dada como "não esclarecida" é resolvível, e a afirmação sobre a caminhada está na base errada.**
- **Onde:** relatório l.132; `contexto_urbano_sp.md`, trecho correspondente.
- **Evidência:** no IU 70, p. 3 (gráfico 2b), as viagens atraídas pelo município mostram:
  - bicicleta de 0,8% (2017) para 1,1% (2023), o que concilia exatamente com 238.988 / 21,07 milhões;
  - caminhada de 29,1% para 26,2%.

  Os 28% → 31% e 1% → 2% da página ?p=50888 vêm de uma base não declarada: provavelmente viagens produzidas por residentes, ou outro recorte. O relatório escreve "a caminhada também cresceu", o que contradiz a base de viagens atraídas que ele próprio usa para a exposição.
- **Correção:**
  - "Nas viagens atraídas (IU 70), a bicicleta passou de 0,8% para 1,1% e a caminhada caiu de 29,1% para 26,2%";
  - citar a página ?p=50888 como base distinta e não declarada;
  - remover "não se conciliam… ainda não esclarecidas".

  Como a OD é o denominador proposto para a exposição, a base precisa ser explícita.

**R2. A tabela oficial da SSP continua não extraída, e o confronto depende de parte interessada (continuação de P5).**
- **Onde:** relatório l.5, 152, 156–160, 211 e fonte prioritária #1.
- **Evidência:** o gabarito do confronto é a SMSU/Prefeitura, que é parte interessada (o próprio relatório o reconhece), mais a imprensa. As unidades variam entre "registros", "ocorrências" e "vítimas", e o critério de data (fato × registro) não está confirmado. Isso é central para a hipótese do estupro (data de registro).
- **Correção:** exportar manualmente as estatísticas mensais da capital (Res. 160) de 2022–2026 no portal da SSP e citá-las como gabarito único. Manter SMSU e imprensa só como corroboração. Se a exportação for impossível, declarar isso como limitação do confronto já no resumo (l.3).

### Moderados

**R3. Atribuição sem lastro: "mínimas mensais na capital" (Agência SP).**
- **Onde:** relatório l.15.
- **Evidência:** a nota do balanço de 2025 da Agência SP traz só números estaduais (homicídio −3,1%, "menor número… pelo terceiro ano") e não menciona mínimas mensais na capital.
- **Correção:** retirar "mínimas mensais na capital" ou citar a nota mensal que as contém.

**R4. Ramos et al. (2021) segue "não lido", embora o resumo esteja acessível e seja diretamente pertinente (continuação de P18).**
- **Onde:** relatório l.89 e l.216; fonte prioritária #5; `metodologia_espacial.md` l.17; `analises_exploratorias.md` l.45, onde é citado sem rótulo.
- **Evidência:** pelo resumo (KrimDok), a granularidade ótima para roubo, furto a residência e homicídio em BH fica entre segmento e bairro, 11–23% das unidades concentram metade do crime, e a concentração é menos intensa que a prevista pela lei. Isso é **evidência contrária à aplicação acrítica da "lei"** e a favor da grade de 500 m/1 km do projeto. Omiti-la enfraquece o equilíbrio da seção de escala.
- **Correção:** incorporar o achado ao relatório (l.89), com o rótulo "resumo conferido". Na análise exploratória, dizer que o artigo trata da instabilidade de contagens em escala fina, e não de "artefato de baixa densidade", argumento que é de Chalfin et al.

**R5. Erros menores da análise exploratória (continuação de P15).**
- **Onde:** `analises_exploratorias.md` l.43 e l.44.
- **Evidência:**
  - "Quase 42% dos BOs caem em 5% do território, como prevê a 'lei de concentração'": a lei trata de micro-lugares (cerca de 50% em 2–6% dos segmentos), e não de células de 1 km;
  - o Gini aparece como "entre 0,58 e 0,73", mas a tabela vai de 0,58 a 0,71.
- **Correção:** trocar por "é compatível com o padrão de concentração descrito por Weisburd (2015), ainda que em escala mais grossa"; corrigir para 0,71.

**R6. Latrocínio jan–jul: a inferência correta é apresentada como fato, sem a fonte decisiva.**
- **Onde:** relatório l.17, l.24 e l.160.
- **Evidência:** a Agência SP de 29/08/2025 e a Jovem Pan dizem "em todo o ano" e não declaram jan–jul para o latrocínio. A reclassificação depende da nota da Agência SP de 30/09/2025 (jan–ago: 26 × 36) e da aritmética, e essa nota não é citada.
- **Correção:** citar a nota de 30/09/2025 e acrescentar que "a nota de 29/08 não explicita o período; jan–jul deduzido da nota de 30/09".

### Menores

- **R7.** O veredito "Reproduz" do latrocínio (l.194) se baseia em BO ≤ vítima (51 ≤ 53), um teste fraco: qualquer número até 53 passaria. Usar "Coerente". A l.164 ainda diz "confirma"/"confirmam, um a um"; preferir "é coerente com".
- **R8.** Ibirapuera (l.37): falta o contexto municipal da mesma matéria (celular na cidade −1,1%), que torna o +69% do entorno mais informativo.
- **R9.** Gomes et al. 2023 (l.53): a síntese só menciona as quedas patrimoniais e de drogas. Incluir que homicídio, latrocínio e estupro também caíram e que lesão corporal e ameaça à mulher subiram.
- **R10.** SBT (l.136): a Paulista é "a mais perigosa" por estação, mas o maior volume está nas vias da Linha Azul. Vale registrar, porque o controle proposto (distância à estação) depende de qual linha domina.
- **R11.** Ao atribuir os 53 latrocínios ("SSP via Estadão"), o registro de correções vai além do texto da InfoMoney, que não nomeia a SSP para o total anual.
- **R12.** Fontes prioritárias: Faria (2024), já conferido e com Gini e estabilidade de hot spots, poderia entrar na lista como referência brasileira de concentração. A lista continua com dois itens centrais "não abertos": #1 (SSP) e #4 (FBSP).

---

## 5. Relevância, imparcialidade, exatidão e rotulagem

- **Relevância:** alta e bem focada. As fontes novas (SMSU, Correio da Manhã, DGABC, Metrópoles, IU 70) atendem diretamente ao confronto e ao denominador. Ramos e Chalfin entram no lugar certo, a escala.
- **Imparcialidade:** boa.
  - Evidência contrária presente: Chang & Jacobson "contradiz parcialmente"; Chapel Hill; Albors Zumel et al.; Sou da Paz × governo explicado pela escala; CESeC × Prefeitura.
  - Riscos residuais: a omissão do achado "menos concentrado que a lei" de Ramos et al. (R4) e sínteses seletivas pontuais (R9).
  - Não identifiquei cherry-picking sistemático.
- **Exatidão:** nenhum erro factual na nova amostra. Ficam erros de base (R1) e de atribuição (R3).
- **Fato, inferência e não verificado:** a separação agora é boa e consistente. O relatório chega a registrar as próprias correções ("versões anteriores…"), uma prática exemplar. Exceções: a inferência jan–jul tratada como fato (R6) e Ramos citado sem rótulo na análise exploratória (R4).
- **Utilidade da seleção prioritária:** boa. Os 17 itens têm a coluna "Verificação" e uma ação concreta em "O que extrair". A ordem é útil: a fonte oficial primeiro, depois escala, teoria, Strava e denominadores. O ponto fraco é que o item #1, o mais importante, continua sem acesso, e a lista não traz uma alternativa (por exemplo, pedido via LAI ou a exportação manual com print/CSV arquivado).

## 6. Coerência entre relatório, notas e dados

- **Coerente:**
  - latrocínio, homicídio, roubo e furto, sem diferenças entre relatório, `dados_do_projeto.md` e notas de tendências;
  - razões projeto/oficial (0,974–0,978; 0,995–0,997);
  - R × R²;
  - Strava como covariável, e não como denominador;
  - hierarquia de grupos idêntica no relatório e em `dados_do_projeto.md`.
- **Incoerente ou frágil:**
  - OD (R1);
  - a análise exploratória ainda carrega o Gini 0,73 e o "como prevê a lei" (R5);
  - furto de 2024: 241.369 (Folha) no relatório e 241,3 mil (Estadão) em `dados_do_projeto.md`, diferença desprezível, mas convém usar um só valor.

---

## 7. Limitações desta reavaliação

1. **Amostra.** Foram 23 afirmações novas, mais uma extra, escolhidas de propósito entre as fontes novas ou alteradas e entre os números centrais, sem sorteio. Somadas às 28 da primeira avaliação, cerca de 50 afirmações foram conferidas, uma fração minoritária das cerca de 200 com link.
2. **Leitura automatizada.** A maioria das páginas foi lida por WebFetch, que resume com um modelo auxiliar e pode errar. O IU 70 foi conferido por extração direta do texto do PDF. O resumo de Ramos et al. veio da síntese de busca (KrimDok/Springer), porque o Springer redirecionou para login. Por isso, R4 se apoia no resumo, e não no texto integral.
3. **Fonte oficial não aberta.** Também não acessei a tabela da SSP por município (portal em JavaScript). A conclusão de R6 depende da aritmética da primeira avaliação e não foi reconferida.
4. **Notas lidas de forma dirigida.** Busquei os trechos ligados a P1–P21 e às fontes alteradas, mas não li as sete notas linha a linha (cerca de 270 KB). Erros fora desses trechos podem ter escapado.
5. **Dados do projeto não auditados.** Não rodei scripts nem abri os parquet. Os números do projeto foram tomados de `dados_do_projeto.md` e `analises_exploratorias.md`.
6. **Juízo qualitativo.** O peso dado à ausência da tabela oficial (R2) é um juízo do avaliador. Outro avaliador poderia aceitar notas da Prefeitura e imprensa de referência como suficientes para a graduação.
