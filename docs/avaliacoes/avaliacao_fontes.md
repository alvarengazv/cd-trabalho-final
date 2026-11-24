# Avaliação independente da pesquisa bibliográfica e de notícias

**Objeto:** `reports/Crime e mobilidade ativa em São Paulo.md` (relatório de síntese), as 7 notas em `research_notes/Crime e mobilidade ativa em São Paulo/` e `docs/analises_exploratorias.md`.
**Data da avaliação:** 23/11/2026.
**Método:** leitura integral dos 9 arquivos; checagem aritmética de todas as variações percentuais do confronto com os dados do projeto; conferência na web de 28 afirmações com link (WebFetch/WebSearch, Crossref e extração de texto de 3 PDFs); busca por literatura que faltou. Nenhum arquivo avaliado foi editado.

---

## 1. Nota: **6,5 / 10**

### Justificativa objetiva

**O que sustenta a nota (pontos fortes reais)**

1. **Cobertura e estrutura muito acima do esperado para a graduação.** O material cobre as teorias concorrentes (Jacobs, atividades rotineiras, padrão criminal, CPTED, eficácia coletiva), o problema do denominador e da população ambiente, quase-experimentos (Chang & Jacobson, Twinam, Nivette), a validade dos dois bancos (SPDados e contadores Strava), a metodologia espacial (MAUP, EB, LQ, Gi\*/FDR, LISA bivariado) e o contexto paulistano (OD 2023, Censo 2022, Cracolândia, Smart Sampa).
2. **Imparcialidade em geral boa.** As evidências contrárias à hipótese aparecem: Chang & Jacobson "contradiz parcialmente" a hipótese; Chapel Hill é contraponto às greenways; a origem das fichas de trilhas em entidades defensoras é sinalizada; CESeC × Prefeitura no Smart Sampa; Sou da Paz × governo no homicídio; FECAP com o rótulo de sigilo exposto. A conclusão rebaixa a pergunta de pesquisa para "co-localização", e não para risco ou causalidade.
3. **Rotulagem epistêmica acima da média.** Há uma convenção explícita (*inferência*, *não verificado*, "registro bibliográfico"). Números lembrados "de memória" ficaram fora do texto (Nivette, Chang & Jacobson, Welsh & Farrington). As lacunas estão listadas.
4. **Boa taxa de acerto factual na amostra.** Das 28 afirmações conferidas, 19 foram verificadas, 5 parcialmente e 1 não pôde ser verificada na fonte citada. **3 estavam incorretas.**
5. **A aritmética do confronto com o projeto confere.** Todas as variações percentuais de `dados_do_projeto.md` e do relatório foram recalculadas, e nenhuma está errada.

**O que derruba a nota**

1. **Um erro de leitura de fonte inverte o principal "achado" do confronto com os dados.** O "31 latrocínios em 2024" da SSP é, na verdade, o acumulado de janeiro a julho. O total do ano foi de 53 vítimas. A "discrepância mais relevante" que o relatório atribui ao projeto deixa de existir, mas o erro se propaga para o resumo, as tabelas, as lacunas e a conclusão. Ver P1.
2. **Erro de atribuição bibliográfica.** O DOI atribuído a "Chalfin et al. 2021" pertence a outro artigo, Ramos et al. 2021, sobre Belo Horizonte. O erro está no relatório e na análise exploratória. Ver P2.
3. **Leitura errada de uma fonte sustenta uma inferência central sobre o Strava.** No caso da Pampulha, a fonte apresenta uma hipótese de 50% como cenário, e o relatório a leu como resultado medido. Ver P3.
4. **Fontes frágeis para as séries de crime.** As tendências da capital, que são o eixo do confronto, apoiam-se em agregadores e em veículos de baixa confiabilidade: Crime Brasil, cuja "proveniência pouco documentada" as próprias notas admitem; Diário do Centro do Mundo; B News SP; PAIPEE; SP Diário. As tabelas oficiais da SSP por município não foram extraídas, embora sejam públicas. Ver P5.
5. **A convenção epistêmica do próprio relatório é violada em vários pontos.** Links que só foram vistos via snippet ou síntese de busca aparecem como "conferidos". Ver P4.
6. **Omissões seletivas pontuais.** O Ibirapuera tem uma tendência oposta dentro do parque que ficou de fora, e a queda do furto em 2023→2024 também. Ver P6 e P7.

Uma nota de 6,5 reflete um material amplo, honesto na intenção e majoritariamente correto, mas com erros factuais que atingem justamente a seção de maior valor original (o confronto com os dados do projeto), além de dependência excessiva de fontes secundárias fracas nas séries criminais. Com as correções de P1 a P5, o material ficaria facilmente na faixa de 8 a 8,5.

---

## 2. Tabela de verificação da amostra (28 afirmações)

Legenda: **V** = verificado; **P** = parcialmente verificado; **NV** = não verificado (fonte inacessível ou sem o dado); **I** = incorreto.

| # | Afirmação (onde) | Fonte citada | Resultado | Observação |
|---|---|---|---|---|
| 1 | 498 homicídios em 2024 e 5.463 em 2001 na capital (rel. l.15) | Prefeitura de SP | **V** | Números conferem. A página não informa a unidade (ocorrências ou vítimas). A Folha/JB fala em "498 vítimas". |
| 2 | Roubos 133.324 (2023) → 115.172 (2024), −13,6% (rel. l.11) | Jornal de Brasília/Folha | **V** | Ano completo contra ano completo (matéria de 31/01/2025). A mesma matéria traz furto 250.825 → 241.369 (−3,8%), dado omitido no relatório (ver P7). |
| 3 | 49 vítimas de latrocínio até nov/2024 contra 43 em 2023 (rel. l.17) | Jornal de Brasília/Folha | **V** | Confere. |
| 4 | "A SSP fala em 31 ocorrências [de latrocínio] em 2024 e 'queda histórica'" (rel. l.17, 24, 166, 192) | Agência SP, 29/08/2025 | **I** | A matéria compara jan–jul/2025 (24) com o mesmo período de 2024 (31). A Agência SP de 30/09/2025 dá jan–ago/2025 = 26, "dez a menos" que em jan–ago/2024 (36); menos os 5 de agosto/2024, chega-se aos 31 de jan–jul. O total de 2024 na capital foi de **53 vítimas** (+23,2%), segundo a SSP via Estadão/InfoMoney (01/04/2025). Ver P1. |
| 5 | Furto-outros 241.369 → 250.168 (+3,6%); homicídio 481 → 501 vítimas (rel. l.13, 15) | Crime Brasil | **V** | Os números conferem. A fonte declara que homicídio é contado em vítimas, mas **não declara a unidade do furto**. A fonte é independente e de baixa confiabilidade. |
| 6 | Jan–set/2026: 64.306 roubos (−15,6%), 2.458 estupros (+11,5%), homicídios 338 × 376 (rel. l.11, 17) | DCM | **V** | Conferem. A matéria repassa balanços da SSP publicados por UOL e R7 (fonte terciária) e confirma que o indicador soma estupro e estupro de vulnerável. |
| 7 | Crime Brasil: 68.478 × 83.389 roubos (−18%); ~21% sem hora; picos às 20h–21h (7,7%), às 5h na periferia (8,6%), 4h–6h 19,9% × 7,3% (rel. l.11, 33) | Crime Brasil | **P** | Totais e "sem hora" conferem. Os percentuais horários estão só em gráficos, sem tabela. A contagem usa toda a **rubrica "Roubo (art. 157)"**, deduplicada por BO×rubrica, ou seja, inclui roubo de veículo e outros. Não é "roubo-outros" (ver P8). |
| 8 | Estado 2025: furto de celular +1,77% e roubo −19,70%; Pinheiros 6.429; Paulista 2.354 → 1.791; "Vedação…" 4.592 (rel. l.13, 29) | FECAP | **V** | Conferem. A unidade são ocorrências. |
| 9 | Bicicletas: 3.347 ocorrências na capital em 2025 (−1%); 89,1% furtos; 55,4% em via pública; 5 DPs = 18,2% (rel. l.29, 37) | Aliança Bike | **V** | Conferem (610/3.347 = 18,2%). |
| 10 | Ibirapuera: furtos e roubos de celular 472 → 800 (708 + 92); a concessionária nega assaltos dentro do parque em 2026, e um relatório próprio contou 50 furtos em três meses (rel. l.37) | Acessa/Folhapress | **P/I** | Os 800 se referem ao **entorno** (av. Quarto Centenário, República do Líbano, Pedro Álvares Cabral). **Dentro do parque, os casos caíram de 115 para 88 (−23,5%)**, dado omitido. O relatório de "50 furtos" e a negativa da concessionária sobre 2026 não estão nessa fonte: a Urbia fala em "bolha de segurança" e em nenhum furto a quiosque em março. Ver P6. |
| 11 | Sou da Paz: 268 vítimas de homicídio no 1º sem/2025 contra 232 (+15,5%) (rel. l.15) | Sou da Paz | **V** | Confere, assim como estupro +3,2% na capital, roubo-outros estadual 83.673 (−15,2%) e celular = 87,4%. |
| 12 | Microdados por BO "a partir de março de 2023" "de modo individualizado"; RDO→SPJ com "ausência de informações geográficas precisas"; indicadores "equivocadamente" divulgados como produtividade (rel. l.41, 69, 162) | SSP, Relatório Final do GT | **V** | Os três trechos foram conferidos no texto integral do PDF. |
| 13 | Roubos nos 3º e 77º DPs: 3.547 (mai–set/2022) → 1.305 (mai–set/2025) (rel. l.41) | SMSU/Prefeitura | **V** | Confere. A fonte é parte interessada, como o relatório sinaliza. |
| 14 | OD 2023: a Sé recebe 222.501 viagens por dia, "cerca de 8 vezes" seus 23.832 residentes; 11 distritos recebem ≥ 3× mais viagens do que geram (rel. l.132) | Gestão Urbana/SMUL | **V** | Confere com a fonte. Pela aritmética, a razão é **9,3×**: o "8 vezes" é arredondamento da própria Prefeitura. A lista é introduzida como "distritos como", ou seja, pode ser ilustrativa e não exaustiva. |
| 15 | Bicicleta: 212.501 → 238.988 viagens por dia, "único modo individual que cresceu" (rel. l.132) | Gestão Urbana ?p=50888 | **NV** | A página consultada só traz participações (1% → 2%), e a caminhada também cresceu (28% → 31%). Os absolutos são incompatíveis com essas participações: 238.988/21,07 mi = 1,1%, e não 2%. A fonte correta precisa ser identificada (talvez o IU 71). |
| 16 | PNAD 2009: 70,56% dos roubos de bicicleta, 68,81% dos furtos de celular e 6,44% dos roubos de carro não notificados (rel. l.75) | Caetano et al. 2020 (SciELO) | **V** | Conferem (Tabela 4). O efeito de renda só é significativo até 1 salário mínimo. |
| 17 | Strava Metro = 1–5% do volume; mais de 3/4 homens; "intrinsically predisposed to being recreational"; R² = 0,356 (Charlotte) a R = 0,83 (Glasgow) (rel. l.81) | Lee & Sener 2021 (PDF) | **V** | Os trechos foram conferidos no texto integral. Porém o relatório **mistura R² ajustado e R** na mesma faixa: R = 0,83 equivale a R² ≈ 0,69 (ver P10). |
| 18 | "Na orla esportiva da Pampulha, o Strava captou cerca de metade dos ciclistas" (rel. l.81; strava l.48, 54) | Observatório da Bicicleta | **I** | Os autores supõem, **como cenário hipotético**, que 50% dos ciclistas fora da janela de 7h–19h são atletas, e por isso "dobram" o Strava **só nessa faixa**. Não é uma taxa de captura medida (ver P3). |
| 19 | Fechamento de restaurantes: furtos de/em veículos até ~30% maiores, "efeito que desapareceu com a reabertura" (rel. l.53) | USC News | **P** | O ~30% num raio de 1/4 de milha confere. O desaparecimento do efeito com a reabertura **não consta** da fonte citada. A mesma fonte dá +14–16% (1/4 de milha) e +23–24% (1/8 de milha) para dispensários, números que as notas declararam "não confirmados". |
| 20 | Nivette et al. 2021: 27 cidades em 23 países, "queda considerável", restrições mais rígidas com quedas maiores (rel. l.53) | Repositório Utrecht | **V** | O repositório devolveu 403, mas o conteúdo foi confirmado por outros repositórios e pela busca. A queda média de 37% e o efeito menor sobre homicídio são localizáveis, ao contrário do que dizem as notas. |
| 21 | Browning & Jackson 2013: curva não linear, "evidência limitada" de moderação pelo anonimato, nenhuma pela eficácia coletiva (rel. l.47, 49) | MDSOAR | **V** | Confere com o resumo. **O texto completo está aberto no PMC (PMC5878058)**: a lacuna do "limiar" podia ter sido fechada. |
| 22 | Malleson & Andresen 2015: com tweets como denominador, o centro de Leeds deixa de ser hot spot (rel. l.59) | White Rose | **V** | Confere, mas o estudo é sobre **crime violento**, tipo que o relatório omite. Isso também gera tensão não discutida com Andresen 2006, em que a base ambiente *não* foi melhor para crime violento. |
| 23 | "Chalfin et al. 2021, DOI 10.1007/s10940-020-09474-6": a concentração é em parte artefato e "mais fraca do que a literatura sugere" (rel. l.89; metodologia l.16; análises l.16) | DOI | **I** | Pela Crossref, o DOI corresponde a **Ramos, Silva, Clarke & Prates (2021), "Too Fine to be Good?", JQC 37:419–443**, sobre Belo Horizonte. O artigo de Chalfin, Kaplan & Cuellar (2021) é do *J. Research in Crime and Delinquency*, DOI 10.1177/0022427820984213. A citação literal não foi conferida em nenhum dos dois (ver P2). |
| 24 | Justice Quarterly 2026: em Baltimore, Chicago e Filadélfia, as ligações causais entre população ambiente e crime são "frágeis" (rel. l.59) | T&F, DOI 10.1080/07418825.2026.2747582 | **P** | O artigo existe: Albors Zumel, Tizzoni, Hernández & Campedelli, "Ambient Population and Crime: The Fragility of Causal Links…", online em 10/11/2026 (Crossref). Cidades, dados e conclusão não foram conferidos (403), e as próprias notas dizem que só tinham a síntese da busca. |
| 25 | Em Portland, os dados de pedestres do Strava Metro "só foram úteis em totais anuais" (rel. l.81) | arXiv 2609.12173 | **V** | Confere no texto integral (seção 2). É uma **menção incidental num preprint de ML** sobre volume de pedestres, e não um resultado de validação. O resumo não fala em Strava. |
| 26 | API Agreement vigente desde 1/6/2026: dados de outros usuários não podem ser exibidos "mesmo que publicamente visíveis" (rel. l.83) | Strava Legal | **V** | Confere. O texto não menciona IA nem pesquisa, como as notas registram. |
| 27 | Strava Metro for Academic Researchers: edital encerrado em 23/10/2026; "over 200 million users" (rel. l.83; strava l.88) | Strava Press | **V** | Confere (17h PT; release de 08–09/09/2026). |
| 28 | "Hebraica-Rebouças x Cidade Jardim": 1,49 km, 2º segmento de ciclismo mais popular do mundo, mais de 26 mil usuários, período de 01/09/2024 a 30/08/2025 (rel. l.136) | Cycling Weekly | **V** | Confere. |

**Resumo da amostra:** 19 V, 5 P (inclui o #10 P/I), 1 NV e 3 I. As afirmações incorretas atingem justamente o confronto com os dados (#4), a base bibliográfica da metodologia (#23) e a validade do Strava (#18).

**Recálculo aritmético** (sem erros): roubo −13,3% / −14,6% / −16,1%; furto +3,4% e −7,8%; homicídio +4,3% e −11,4%; DCM −10,1%; Sou da Paz +15,5%; Crime Brasil +4,2% e −17,9%; Ibirapuera +69,5%; razões projeto/externo do roubo de 0,974, 0,978 e 0,978 (diferença sistemática de ~2–3%); no furto, a razão é de 0,995–0,997, ou seja, **menos de 1%**, e não 2–3%.

---

## 3. Problemas encontrados (por gravidade)

### Críticos

**P1. O latrocínio "31 em 2024" é jan–jul, não o ano inteiro, e todo o confronto com o latrocínio está errado.**
- **Onde:** relatório l.3 ("**contradizem** ou não reproduzem a contagem oficial de latrocínio de 2024"), l.17, tabela l.24, l.166 ("O **latrocínio de 2024** é a discrepância mais relevante… 51 BOs, contra as 31 ocorrências da SSP"), tabela l.192 ("Não reproduz; a explicar"), Lacunas l.231, Conclusão l.246 ("divergem justamente nos indicadores raros… como latrocínio"); `crime_sao_paulo_tendencias.md` l.20; `dados_do_projeto.md` l.27.
- **Evidência:** pela aritmética das duas notas da Agência SP (29/08/2025 e 30/09/2025), os 31 casos são de jan–jul/2024. O total anual da capital em 2024 foi de 53 vítimas (SSP, via Estadão/InfoMoney, 01/04/2025). Os 51 BOs do projeto para 2024 são **coerentes** com 53 vítimas (BO ≤ vítimas) e com as 49 vítimas até novembro.
- **Correção:** reclassificar o latrocínio como "Valida (BO ≠ vítima)"; retirar o latrocínio do resumo, da tabela de vereditos, das lacunas e da conclusão; trocar a fonte pelo total anual oficial da SSP (tabela por município); conferir se o "queda histórica" se refere ao período parcial de 2025. A conclusão de que o projeto "diverge justamente nos indicadores raros e politicamente sensíveis" fica apoiada apenas no estupro, que ainda não foi reconciliado.

**P2. DOI atribuído ao autor errado (Chalfin × Ramos).**
- **Onde:** relatório l.89; `metodologia_espacial.md` l.16; `docs/analises_exploratorias.md` l.16 ("Chalfin et al. 2021").
- **Evidência:** pela Crossref, o DOI 10.1007/s10940-020-09474-6 corresponde a Ramos, Silva, Clarke & Prates (2021), *JQC* 37:419–443, "Too Fine to be Good?", o mesmo artigo que as notas listam como "autores e DOI não confirmados" (metodologia l.17 e l.35). O artigo de Chalfin, Kaplan & Cuellar (2021) é "Measuring Marginal Crime Concentration", *JRCD*, DOI 10.1177/0022427820984213. A frase entre aspas "mais fraca do que a literatura sugere" não foi conferida em nenhum dos dois.
- **Correção:** citar as duas obras separadamente, com o DOI correto, e só manter a citação literal depois de lida no artigo. Ramos et al. é ainda mais relevante para o projeto (granularidade da grade, evidência brasileira).

**P3. Pampulha: um cenário hipotético foi apresentado como taxa de captura medida.**
- **Onde:** relatório l.81 ("o Strava captou cerca de metade dos ciclistas… A fração Strava/total varia, portanto, em uma ordem de grandeza"); `dados_strava_validade.md` l.48 e l.54.
- **Evidência:** o Observatório supõe, hipoteticamente, que 50% dos ciclistas **antes das 7h e depois das 19h** são atletas, e por isso dobra o Strava **nessa faixa** para estimar o total.
- **Correção:** remover a afirmação e a inferência da "ordem de grandeza", ou reescrevê-la como hipótese plausível sem evidência local. Para heterogeneidade espacial da taxa de uso, apoiar-se em "Strava usage rate" (Safety 2021) e Roy et al. (2019), que as notas já citam.

### Graves

**P4. A convenção epistêmica do relatório é violada.**
- **Onde:** relatório l.5 ("Afirmações seguidas de link foram conferidas… ao menos no resumo ou registro").
- **Evidência:** vários links do relatório foram vistos apenas via snippet ou síntese de busca, segundo as próprias notas:
  - Weisburd: percentuais via Wikipedia, l.89;
  - Sou da Paz, Analisa 2017: "via síntese de busca", l.97 (metodologia l.82);
  - Grade IBGE: "via síntese de busca", l.89 e l.140 (metodologia l.22);
  - Justice Quarterly 2026: as notas dizem "a síntese não informa", l.59 (strava l.194);
  - Urban Policy and Research 2024: "dados pela síntese da busca", tabela l.221.
  - Além disso, a nota sobre o furto da Crime Brasil omite que a unidade não foi declarada.
- **Correção:** criar um quarto rótulo, "(snippet/síntese de busca)", e aplicá-lo nesses itens, ou abrir as fontes. Substituir a Wikipedia pelo resumo de Weisburd (2015) ou pela revisão de Lee et al. (2017).

**P5. As séries de crime dependem de fontes de baixa confiabilidade quando há fonte primária disponível.**
- **Onde:** relatório, seção "Tendências" (l.11–25), tabela l.19–25 e confronto l.156–168.
- **Evidência:** os pontos-chave das séries vêm de:
  - Crime Brasil: furto 2024→2025, homicídio 2025, picos horários;
  - DCM, veículo partidário que repassa UOL/R7, como fonte de todos os números de 2026;
  - B News SP: os 98 mil de 2025;
  - PAIPEE, SP Diário e Urgente News: roubo de motos.

  As próprias notas reconhecem que não extraíram as tabelas mensais oficiais da SSP para a capital (tendências l.54–56). O "~98 mil (não confirmado)" serve, ainda assim, de referência para dizer que o projeto "reproduz com fidelidade" (l.156).
- **Correção:** baixar as tabelas oficiais da SSP por município (capital, 2022–2025, por natureza, separando ocorrências e vítimas) e usá-las como referência única do confronto. Manter a imprensa apenas como contexto. Rebaixar o DCM a "repasse; ver SSP".

**P6. Ibirapuera: entorno apresentado como parque, e tendência oposta omitida.**
- **Onde:** relatório l.37; tabela l.201 ("Ibirapuera +70%"); `crime_sao_paulo_tendencias.md` l.143 e l.149.
- **Evidência:** o +70% (472 → 800) é das avenidas do entorno. Dentro do parque, os casos caíram 23,5% (115 → 88), segundo a mesma matéria. A frase sobre a concessionária e o relatório de "50 furtos" não estão na fonte citada.
- **Correção:** "No **entorno** do Ibirapuera… 472 → 800; **dentro do parque**, 115 → 88 (−23,5%)"; atribuir o relatório de 50 casos à fonte correta (Metrópoles?) ou retirá-lo. O contraste dentro × fora do parque é, aliás, um dado relevante para a hipótese de geradores.

**P7. "O furto não caiu": omissão da queda de 2023→2024.**
- **Onde:** relatório, título da seção l.9 ("furto resiste"), l.13, tabela l.22 ("Estável ou em alta até 2025"), l.156 ("confirma… que **o furto não caiu**").
- **Evidência:** a fonte já citada (Folha/JB) traz furto 250.825 (2023) → 241.369 (2024), −3,8%. A própria análise exploratória mostra que parte da alta do furto em via pública pode ser mudança de preenchimento do subtipo de local (l.69).
- **Correção:** "o furto caiu 3,8% em 2024, subiu 3,6% em 2025 e caiu em 2026: oscila em torno de 240–250 mil, sem a queda forte do roubo". Retirar o "de forma independente do discurso oficial" (ver P9).

### Moderados

**P8. Comparação entre recortes diferentes (Crime Brasil × projeto).**
- **Onde:** relatório l.11 e l.156; `dados_do_projeto.md` l.22.
- **Evidência:** a Crime Brasil conta toda a rubrica "Roubo (art. 157)" (68.478 em jan–set/2026), e o projeto conta o roubo-outros (62.420). O relatório compara só as variações percentuais (−16,1% "entre" −15,6% e −18%) e explica a diferença de 4 mil casos entre a oficial e a Crime Brasil por "critério", sem citar que a Crime Brasil inclui roubo de veículo, de carga etc.
- **Correção:** declarar a diferença de escopo e comparar níveis apenas com a série oficial de roubo-outros.

**P9. "Validação" e "independência" superestimadas.**
- **Onde:** relatório l.3 ("**confirmam**"), l.156 ("de forma independente do discurso oficial"), tabela l.187–201 ("Valida"), versus l.152, que reconhece corretamente que as duas séries vêm dos mesmos BOs.
- **Correção:** trocar "valida/confirma" por "reproduz (mesma fonte primária)". "Validação" só cabe para o processamento, não para o fato.

**P10. Métricas misturadas (R × R²).**
- **Onde:** relatório l.81; `dados_strava_validade.md` l.12 ("R² ≈ 0,36–0,83").
- **Correção:** reportar a faixa numa só métrica (por exemplo, R² ajustado de 0,36 a R² ≈ 0,69, ou listar os valores originais com o rótulo de cada um).

**P11. Bicicleta na OD sem fonte localizável e incoerente.**
- **Onde:** relatório l.132; `contexto_urbano_sp.md` l.24.
- **Correção:** citar a tabela da OD 2023 ou o IU 71 que contém os absolutos; conciliar com a participação de 2%; retirar "único modo individual que cresceu", porque a caminhada também cresceu, salvo se a classificação da OD a tratar como não motorizada (explicitar).

**P12. Subnotificação "de cerca de 88% no furto" no resumo, sem ressalva.**
- **Onde:** relatório l.3.
- **Evidência:** o número vem de fonte secundária (Prattein) não conferida, de uma série de 2003–2018. O corpo do texto ressalva (l.41), mas o resumo não.
- **Correção:** "segundo série Insper 2003–2018 (fonte secundária)" ou usar a PNAD 2009 (68,81% para furto de celular), que foi verificada.

**P13. Chang & Jacobson: o "efeito desapareceu com a reabertura" não está na fonte.**
- **Onde:** relatório l.53; `teoria_presenca_pessoas_crime.md` l.66 e l.140.
- **Correção:** retirar ou conferir no artigo (eScholarship). Usar os tamanhos de efeito que a fonte já traz (+14–16% e +23–24% para dispensários).

**P14. A conclusão transforma "não encontrado" em "não existe".**
- **Onde:** relatório l.244 ("Nenhum estudo revisado por pares cruzou o Strava com registros criminais"), versus l.55 ("…foi encontrado").
- **Correção:** manter a forma "não foi encontrado nas buscas". Citar o análogo metodológico mais próximo, Ferster et al. (2021), que usam o Strava como denominador de exposição para hot spots, ainda que de sinistros e não de crimes.

### Menores

- **P15.** `analises_exploratorias.md` l.16: "O padrão **confirma** a lei de concentração (Weisburd 2015)". A lei se refere a micro-lugares (segmentos de rua), e não a células de 1 km. Usar "é compatível com". A mesma linha diz que o Gini da grade vai "entre 0,58 e 0,73", mas a tabela vai até 0,71.
- **P16.** `analises_exploratorias.md` l.38: o dado da Runner's World (amostra online, autosselecionada, não brasileira) é usado sem ressalva. O relatório (l.63) ressalva.
- **P17.** Relatório l.59: falta registrar que Malleson & Andresen (2015) tratam de crime violento e que isso tensiona Andresen (2006). É uma divergência entre fontes que não foi reportada.
- **P18.** Lacunas fecháveis que ficaram abertas: o limiar de Browning & Jackson (texto completo no PMC5878058); os números de Nivette (37%; homicídio pouco afetado), disponíveis em repositórios abertos; Ramos et al. (2021) e Melo, Matias & Andresen (2015), já identificados nas notas, mas não lidos.
- **P19.** Pequena incoerência entre as notas e o relatório. `dados_strava_validade.md` l.204 recomenda o Strava "como covariável de exposição **ou denominador**", e `teoria_presenca_pessoas_crime.md` l.49 o propõe como denominador (c). O relatório (l.93) proíbe essa leitura. O relatório está certo, mas as notas deveriam registrar a decisão.
- **P20.** Estupro (relatório l.168 e tabela l.193): o veredito "provável efeito de data e atraso" é uma hipótese não testada. A pendência de `dados_do_projeto.md` l.28 (se a fonte externa inclui estupro de vulnerável) está resolvida: inclui, segundo o DCM. Reescrever como "hipótese a testar contando por data de registro".
- **P21.** Ceccato et al. "2020" é Ceccato & Moreira, *EJCPR* 27(3):353–373 (2021; online em 2020).

---

## 4. Distinção entre fato, inferência e não verificado

- **Pontos positivos:** o marcador *(inferência)* é aplicado de forma consistente no relatório, inclusive em conclusões geométricas ("inferência geométrica, sem literatura específica"). As notas separam "Cited Findings", "Inferences" e "Gaps", e números de memória foram isolados.
- **Falhas:**
  - o rótulo "conferido" cobre itens vistos apenas por snippet (P4);
  - vereditos da tabela de confronto ("Valida", "provável") têm força de fato sem o ser (P9, P20);
  - leituras erradas de fonte entraram como fato (P1, P3, P6);
  - o resumo executivo eleva a fato números que o corpo ressalva (P12).

## 5. Coerência entre relatório, notas e dados do projeto

- **Coerente:** a aritmética; a direção das tendências; a leitura da supressão de coordenadas (o relatório amplia corretamente a nota da SSP com os 181.104 BOs); o viés de idade dos segmentos (o relatório corrige honestamente a inferência das notas); a recomendação de grade e de Strava como covariável.
- **Incoerente:**
  - latrocínio (P1);
  - estupro: os dados do projeto pedem verificação e o relatório já oferece uma explicação (P20);
  - os 98 mil "não confirmados" usados como gabarito (P5);
  - a diferença de "2–3%" generalizada para "crimes volumosos", quando no furto é menor que 1%;
  - as notas permitem o Strava como denominador e o relatório o proíbe (P19);
  - a análise exploratória herda o erro de Chalfin (P2) e o "confirma" de Weisburd (P15).

---

## 6. Seleção curada de fontes para continuar a pesquisa (15)

Legenda de confiabilidade: **A** = primária oficial ou revisada por pares, conferida; **A−** = revisada por pares, conferida só nos metadados; **B** = institucional ou relatório técnico.

| # | Referência completa | Link | Por que importa para este projeto | Confiab. | O que extrair |
|---|---|---|---|---|---|
| 1 | SSP-SP. *Estatísticas por município (Capital), Res. SSP 160/2001*, e *SPDadosCriminais 2022–2026* com o dicionário "CAMPOS_DA_TABELA_SPDADOS" | https://www.ssp.sp.gov.br/estatistica/consultas | Única referência oficial para reconciliar as contagens do projeto, substituindo DCM, Crime Brasil e B News (corrige P1, P5, P7) | A (aplicação JS; baixar manualmente) | Totais anuais e mensais 2022–2025 por natureza (ocorrências × vítimas); latrocínio de 2024 completo; definições de RUBRICA, NATUREZA_APURADA e campos de data |
| 2 | SSP-SP. *Relatório Final do GT (Res. SSP 35/2023)*, 20/12/2023, e *Manual de Interpretação dos Dados Criminais* | https://www.ssp.sp.gov.br/assets/download/RELATORIO_FINAL_20DEZ23_NotaIII_NotaIV.pdf | Documenta a quebra de 2022, a origem dos microdados e as regras de BO complementar e de circunscrição (conferido no texto integral) | A (autoavaliação governamental) | Tabelas de correção mensal de 2022 por indicador, para decidir se 2022 entra na série; regra de contagem por circunscrição |
| 3 | Fórum Brasileiro de Segurança Pública. *Anuário Brasileiro de Segurança Pública* 2025 e 2026 (dados de 2024 e 2025) | https://forumseguranca.org.br/wp-content/uploads/2025/07/anuario-2025.pdf (link das notas; não aberto nesta avaliação) | Fonte padronizada nacional, com tabelas municipais de celular e MVI; contraponto independente à SSP | A/B | Taxa de roubo e furto de celular da capital por 100 mil hab.; grupos de qualidade de dados de SP |
| 4 | Ramos, R. G.; Silva, B. F. A.; Clarke, K. C.; Prates, M. (2021). Too Fine to be Good? Issues of Granularity, Uniformity and Error in Spatial Crime Analysis. *Journal of Quantitative Criminology*, 37, 419–443 | https://doi.org/10.1007/s10940-020-09474-6 | Evidência brasileira (BH) sobre granularidade e erro: informa diretamente a escolha entre 500 m e 1 km e a leitura do Gini (é o DOI hoje atribuído por engano a Chalfin) | A− | Como o erro de posicionamento e a uniformidade afetam a concentração em escala fina; recomendações de unidade mínima |
| 5 | Melo, S. N.; Matias, L. F.; Andresen, M. A. (2015). Crime concentrations and similarities in spatial crime patterns in a Brazilian context. *Applied Geography*, 62, 314–324 | https://doi.org/10.1016/j.apgeog.2015.05.012 | Um dos poucos estudos revisados por pares de concentração do crime numa cidade paulista (Campinas) | A− | Percentuais de concentração por tipo; teste de similaridade espacial (índice S de Andresen) aplicável à comparação entre anos da grade |
| 6 | Weisburd, D. (2015). The law of crime concentration and the criminology of place. *Criminology*, 53(2), 133–157; com Chalfin, A.; Kaplan, J.; Cuellar, M. (2021). Measuring Marginal Crime Concentration. *J. Research in Crime and Delinquency*, 58(4) | https://doi.org/10.1111/1745-9125.12070 ; https://doi.org/10.1177/0022427820984213 | Base e crítica da "lei" usada na análise exploratória; a crítica de Chalfin trata exatamente do artefato de baixa densidade | A / A− | Faixas reais de concentração (sem Wikipedia); o método de concentração marginal com aleatorização, aplicável à violência letal (2.890 eventos) |
| 7 | Browning, C. R.; Jackson, A. L. (2013). The Social Ecology of Public Space: Active Streets and Violent Crime in Urban Neighborhoods. *Criminology*, 51(4), 1009–1043 | https://pmc.ncbi.nlm.nih.gov/articles/PMC5878058/ | Teste direto e não linear de "olhos na rua", com texto completo aberto | A | O valor do limiar e a forma funcional, para orientar o binned scatter Strava × crime (decis) |
| 8 | Malleson, N.; Andresen, M. A. (2015). The impact of using social media data in crime rate calculations. *Cartography and GIS*, 42(2), 112–121; e (2016) Exploring the impact of ambient population measures on London crime hotspots. *J. Criminal Justice*, 46, 52–63 | https://eprints.whiterose.ac.uk/80371 ; https://eprints.whiterose.ac.uk/97074 | Análogo direto do uso de dados crowdsourced como denominador; 2016 compara cinco medidas de população ambiente | A | A diferença por tipo de crime (violento × furto à pessoa); qual medida venceu e por quê |
| 9 | Felson, M.; Boivin, R. (2015). Daily crime flows within a city. *Crime Science*, 4, 31 | https://doi.org/10.1186/s40163-015-0039-0 | Usa pesquisa OD (Montreal) como população ambiente: modelo direto para a OD 2023 de SP | A (conferido via notas; não reaberto) | Especificação do modelo (visitantes × residentes por setor) para replicar com viagens atraídas por zona OD |
| 10 | Albors Zumel, A.; Tizzoni, M.; Hernández, W.; Campedelli, G. M. (2026). Ambient Population and Crime: The Fragility of Causal Links in Urban Environments. *Justice Quarterly*, online em 10/11/2026 | https://doi.org/10.1080/07418825.2026.2747582 | O contraponto mais recente e mais forte à leitura causal da população ambiente | A− (existência confirmada; conteúdo não lido) | Dados usados, desenho de identificação e quais efeitos "desaparecem"; argumento para manter o projeto descritivo |
| 11 | Chang, T. Y.; Jacobson, M. (2017). Going to pot? The impact of dispensary closures on crime. *Journal of Urban Economics*, 100, 120–136 | https://escholarship.org/content/qt97r97669/qt97r97669.pdf | Melhor identificação causal na microescala; contradiz parcialmente a hipótese do projeto | A | Tamanhos de efeito por raio (1/8 e 1/4 de milha) e por tipo de crime; heterogeneidade por walkability; se o efeito some na reabertura |
| 12 | Lee, K.; Sener, I. N. (2021). Strava Metro data for bicycle monitoring: a literature review. *Transport Reviews*, 41(1), 27–47 | https://doi.org/10.1080/01441647.2020.1798558 | Referência sobre validade e vieses do Strava (conferida no texto integral) | A | Tabela 6 com as correlações por métrica; vieses demográficos; recomendações de agregação |
| 13 | Ferster, C.; Nelson, T.; Laberee, K.; Winters, M. (2021). Mapping bicycling exposure and safety risk using Strava Metro. *Applied Geography*, 127, 102388 (acesso aberto) | https://doi.org/10.1016/j.apgeog.2021.102388 | Método publicado de normalizar hot spots pela exposição do Strava; os hot spots migram depois do ajuste. É o análogo metodológico mais próximo do projeto, ausente do material | A− | Fórmula de normalização, tratamento de zeros e baixa exposição, e como apresentar "risco relativo à exposição" |
| 14 | Ceccato, V.; Moreira, G. (2021). The Dynamics of Thefts and Robberies in São Paulo's Metro, Brazil. *European Journal on Criminal Policy and Research*, 27(3), 353–373 | https://www.sakraplatser.abe.kth.se/wp-content/uploads/sites/13/2020/08/Robbery_Theft_MetroSP_OnlinePDF.pdf | Estudo revisado por pares sobre geradores (estações) em SP; justifica a "distância à estação" como controle obrigatório | A− | Concentração por estação e linha, padrão horário e efeito do entorno imediato |
| 15 | Caetano, A. J.; Ribeiro, F. G.; Yeung, L.; Ghiggi, M. P. (2020). Cifra oculta do crime no Brasil. *Estudos Econômicos*, 50(4) (PNAD 2009); complementar com Metrô, *Pesquisa OD 2023*, e IBGE, *Grade Estatística 2022* | http://www.scielo.br/j/ee/a/R9pWKkmKBctxjGvDHzpXfTt/?lang=pt ; https://transparencia.metrosp.com.br/node/5366/download ; https://biblioteca.ibge.gov.br/visualizacao/livros/liv102184.pdf | Subnotificação diferencial por objeto e perfil (conferida), mais os dois denominadores públicos (circulante e residente) | A | Cifra oculta por objeto para a seção de validade de construto; viagens atraídas por zona; população por célula de 200 m agregada para 1 km |

Fonte de dados complementar, fora da lista: **Strava Metro for Academic Researchers** (https://metro.strava.com/academics). É o único caminho para contagens datadas e legalmente utilizáveis. O próximo edital deve abrir por volta de set/out de 2027.

---

## 7. Limitações desta avaliação

1. **Amostra.** Foram conferidas 28 de cerca de 200 afirmações com link (~14%), escolhidas de propósito entre números centrais e fontes de tipos diferentes, e não por sorteio. A taxa de erro na amostra (3/28) não deve ser extrapolada mecanicamente.
2. **Leitura automatizada.** A maior parte das páginas foi lida por WebFetch, que resume com um modelo auxiliar e pode errar. Os trechos decisivos (SSP GT, Lee & Sener, arXiv) foram conferidos por extração direta do texto do PDF. A conclusão do P1 depende da aritmética de duas notas da Agência SP e de uma matéria do Estadão/InfoMoney, e não da tabela oficial da SSP, que não foi aberta (portal em JavaScript).
3. **Fontes inacessíveis.** Repositório Utrecht, Nature, Taylor & Francis e Springer devolveram 403 ou redirecionaram para login. Nesses casos, usei repositórios alternativos, a busca e a Crossref (metadados). As fontes novas 4, 5, 6 (Chalfin), 10, 13 e 14 foram conferidas só nos metadados (título, autores, revista, DOI), e não no conteúdo.
4. **Não auditei os dados do projeto.** Recalculei as variações a partir dos números publicados em `dados_do_projeto.md` e em `analises_exploratorias.md`, mas não rodei os scripts nem abri os parquet e CSV.
5. **Escopo.** Não avaliei `docs/revisao_metodologica.md` nem os demais documentos metodológicos, a não ser quando citados. A avaliação trata da pesquisa de fontes, e não do método estatístico.
6. **Viés do avaliador.** O juízo sobre o peso das fontes (por exemplo, rebaixar DCM e Crime Brasil) é qualitativo. Outro avaliador poderia tolerar mais as fontes jornalísticas num trabalho de graduação.
