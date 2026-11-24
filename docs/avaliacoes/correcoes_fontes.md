# Registro de correções da pesquisa de fontes (resposta a `avaliacao_fontes.md`)

**Data:** 23/11/2026.
**Arquivos editados:**
- `reports/Crime e mobilidade ativa em São Paulo.md`;
- em `research_notes/Crime e mobilidade ativa em São Paulo/`: `crime_sao_paulo_tendencias.md`, `dados_do_projeto.md`, `metodologia_espacial.md`, `dados_strava_validade.md`, `teoria_presenca_pessoas_crime.md` e `contexto_urbano_sp.md`.

**Verificação:** as fontes foram abertas por WebFetch em 23/11/2026, com Crossref para os metadados e extração de texto do PDF do Informe Urbano 70. Os números do projeto não foram alterados.

| Problema | O que foi feito | Fonte verificada |
|---|---|---|
| **P1** Latrocínio "31 em 2024" | Os 31 foram reclassificados como acumulado de jan–jul/2024 e a "discrepância" saiu do resumo, da tabela de tendências, do confronto, da tabela de vereditos, das lacunas e da conclusão. O latrocínio passou para "Reproduz (BO ≤ vítima)": 51 BOs contra 53 vítimas no ano. A linha de `dados_do_projeto.md` foi corrigida. A "queda histórica" foi atribuída ao período parcial de 2025 (24 × 31) | [Agência SP 29/08/2025](https://www.agenciasp.sp.gov.br/latrocinios-e-roubos-tem-queda-historica-no-ano-na-capital-paulista/); [Jovem Pan 30/08/2025](https://jovempan.com.br/brasil/latrocinios-e-roubos-tem-queda-historica-no-ano-em-sp-mas-homicidio-tem-alta-16/) (jan–jul); [Estadão Conteúdo/InfoMoney 01/04/2025](https://www.infomoney.com.br/?p=2814201) (53 vítimas, +23,2%); [Folhapress/JB](https://jornaldebrasilia.com.br/noticias/brasil/roubos-e-furtos-caem-na-cidade-de-sao-paulo-em-meio-a-alta-de-mortes-em-latrocinios/) (49 até nov.) |
| **P2** DOI de Chalfin × Ramos | O DOI 10.1007/s10940-020-09474-6 foi atribuído a Ramos, Silva, Clarke & Prates (2021), JQC 37(2):419–443. Chalfin, Kaplan & Cuellar (2021) passaram a ser citados com o DOI 10.1177/0022427820984213, e a frase entre aspas foi substituída pela frase original do resumo ("considerably weaker than has been documented in the empirical literature") | Crossref (metadados de ambos; resumo de Chalfin et al.) |
| **P3** Pampulha | O trecho foi reescrito como cenário hipotético (50% fora de 7h–19h, "dobra" só nessa faixa) e a inferência de "ordem de grandeza" foi removida. A heterogeneidade espacial passou a se apoiar em "Strava usage rate" (Safety 2021) e Roy et al. (2019) | [Observatório da Bicicleta](https://observatoriodabicicleta.org.br/ciclistas-pampulha/) |
| **P4** Convenção epistêmica | A convenção foi reescrita com os rótulos "(não verificado na íntegra)", "(não confirmado em fonte oficial)", "(fonte secundária)" e "registro bibliográfico". Os rótulos foram aplicados a: Weisburd via Wikipedia, Sou da Paz Analisa 2017, Grade IBGE, Justice Quarterly 2026 e Crime Brasil. O item Urban Policy and Research saiu da lista de fontes prioritárias | — |
| **P5** Séries via agregadores | As séries de roubo, furto, homicídio, latrocínio e estupro passaram a ter como referência notas da SMSU/Prefeitura com dados da SSP ou matérias da Folhapress e do Estadão Conteúdo que citam a SSP. Os agregadores foram rebaixados a "fonte secundária". Os números de 2023–2026 conferidos e os que não puderam ser confirmados estão listados abaixo da tabela | Ver abaixo |
| **P6** Ibirapuera | O texto agora distingue o entorno (472 → 800, +69%) do interior do parque (115 → 88, −23,5%). Os "50 crimes" passaram a ser atribuídos a relatórios da Urbia obtidos pelo Metrópoles, com a ressalva sobre o local. O veredito "Ibirapuera +70%" foi corrigido | [Acessa/Folhapress 18/03/2026](https://www.acessa.com/noticias/2026/03/315628-frequentadores-e-comerciantes-relatam-sensacao-de-inseguranca-no-ibirapuera.html); [Metrópoles 23/02/2026](https://www.metropoles.com/sao-paulo/ibirapuera-tem-50-crimes-3-meses) |
| **P7** Furto "não caiu" | Foi incluída a queda de −3,8% em 2023→2024. O furto passou a ser descrito como "oscila em torno de 240–250 mil" e o título "furto resiste" virou "furto oscila". "De forma independente do discurso oficial" foi retirado | [Folhapress/JB 31/01/2025](https://jornaldebrasilia.com.br/noticias/brasil/roubos-e-furtos-caem-na-cidade-de-sao-paulo-em-meio-a-alta-de-mortes-em-latrocinios/); [Estadão Conteúdo/Viva 30/01/2026](https://viva.com.br/noticias/homicidios-e-furtos-sobem-na-cidade-de-sp-em-2025-roubos-diminuem.html) |
| **P8** Crime Brasil × projeto | Ficou declarado que a Crime Brasil conta toda a rubrica "Roubo (art. 157)". Os níveis passaram a ser comparados só com a série oficial | — |
| **P9** "Valida/confirma" | Os vereditos passaram a "Reproduz (mesma fonte primária)" e "Coerente", e o resumo e a seção de confronto foram reescritos. As razões projeto/oficial foram explicitadas: 0,974–0,978 no roubo e 0,995–0,997 no furto (< 1%, e não 2–3%) | Recálculo aritmético |
| **P10** R × R² | A faixa foi separada por métrica: R² de 0,356 (ajustado) a 0,82; R de 0,55 a 0,83 (R² ≈ 0,69). Corrigido no relatório e em `dados_strava_validade.md` | Lee & Sener 2021 (tabela já transcrita nas notas) |
| **P11** Bicicleta na OD | Os absolutos 212.501 → 238.988 passaram a ser atribuídos ao Informe Urbano 70 (viagens **atraídas**; único modo com aumento). Ficou registrado que, em participação, a caminhada também cresceu (28% → 31%) e que absolutos e participações não se conciliam (≈1,1% × 2%) | [IU 70, p. 3](https://prefeitura.sp.gov.br/documents/d/licenciamento/iu_70_panorama_final-1-) (texto do PDF); [Gestão Urbana ?p=50888](https://gestaourbana.prefeitura.sp.gov.br/?p=50888) |
| **P12** "88% no furto" no resumo | O número foi substituído pela PNAD 2009 (68,81% para furto de celular, verificado) e pela série Insper marcada como fonte secundária | Caetano et al. 2020 (verificado pela avaliação) |
| **P13** Chang & Jacobson, "some com a reabertura" | A frase foi retirada do relatório e da nota de teoria. Entraram os efeitos da fonte: +14–16% (1/4 de milha) e +23–24% (1/8 de milha) para dispensários, "até 30%" para restaurantes, na janela de 10 dias | [USC News](https://today.usc.edu/shuttered-businesses-linked-to-a-rise-in-property-crimes/) |
| **P14** "Não existe" | A conclusão agora diz "nenhum… foi encontrado nas buscas" e cita Ferster et al. (2021) como análogo (só metadados) | — |
| **P15, P16** `analises_exploratorias.md` | **Não corrigido**: arquivo fora do escopo pedido. O erro de DOI de Chalfin (P2), o "confirma" de Weisburd e a ressalva da Runner's World continuam ali | — |
| **P17** Malleson & Andresen × Andresen 2006 | O texto agora registra que Malleson & Andresen (2015) tratam de crime violento e a tensão com Andresen (2006) | Notas (resumo White Rose; NCJRS) |
| **P18** Lacunas fecháveis | As lacunas apontam o PMC5878058 (Browning & Jackson), o eScholarship (Chang & Jacobson), Ramos et al. e Melo et al. Os números de Nivette continuam fora do texto: não foram conferidos nesta revisão | — |
| **P19** Strava como denominador nas notas | A decisão "não usar como denominador" foi registrada em `dados_strava_validade.md` e `teoria_presenca_pessoas_crime.md` | — |
| **P20** Estupro | O texto foi reescrito como "não reconciliado; hipótese a testar contando por data de registro". A inclusão do estupro de vulnerável é afirmada só pelo DCM e ficou marcada como não confirmada em fonte oficial | [DGABC/Estadão Conteúdo 29/10/2026](https://www.dgabc.com.br/Noticia/4365888/cidade-de-sp-tem-alta-de-4-7-nos-estupros-em-setembro-roubos-e-homicidios-caem) |
| **P21** Ceccato "2020" | A referência passou a ser Ceccato & Moreira (2021), EJCPR 27(3):353–373, online em 2020 | Crossref |
| Hierarquia de grupos | A frase foi atualizada em `dados_do_projeto.md` e no relatório: Violência grave (homicídio, latrocínio, tentativa, sequestro) > sexual > roubo de veículo > roubo > carga/banco > lesão dolosa > furto de veículo > furto > trânsito > atividade policial > outros culposos. O rótulo do grupo passou a "violência grave" | `src/analysis/taxonomy.py` |
| Fontes prioritárias | A seção foi movida para o fim do relatório e reconstruída a partir da seleção curada (17 itens), com uma coluna que distingue conteúdo conferido de metadados | — |

## Números de crime da capital conferidos nesta revisão

| Indicador | Valor | Fonte (página aberta) |
|---|---|---|
| Roubo 2023 → 2024 | 133.324 → 115.172 (−13,6%) | Folhapress/JB, 31/01/2025 |
| Roubo 2025 | 98.358 (−14,6%; "inclui banco e carga") | SMSU/Prefeitura, dados SSP; Estadão Conteúdo 30/01/2026 (−14,6%) |
| Roubo jan–set 2026 | 64.306 × 76.188 (−15,6%) | Soma de SMSU jan–ago (58.093 × 68.222) e SMSU set (6.213 × 7.966); cálculo próprio |
| Furto 2023 → 2024 | 250.825 → 241.369 (−3,8%) | Folhapress/JB |
| Furto 2025 | 250,1 mil (+3,6%) | Estadão Conteúdo/Viva, 30/01/2026 |
| Furto set/2026 | 18.469 × 22.171 (−16,7%) | SMSU |
| Homicídio 2024 / 2025 | 498 / 530 vítimas (+6,4%) | Folhapress/JB; Estadão Conteúdo/Viva |
| Homicídio jan–set 2026 | 338 × 376 (−10,1%) | Correio da Manhã, 30/10/2026, dados SSP |
| Latrocínio 2024 | 53 vítimas (+23,2%) | Estadão Conteúdo/InfoMoney, 01/04/2025 |
| Latrocínio jan–set 2026 | 23 × 28 | Correio da Manhã |
| Estupro jan–set 2026 | 2.458 (+11,5%) | DGABC e O Liberal (Estadão Conteúdo), 29/10/2026 |

## Não resolvido ou não confirmado em fonte oficial

- **Tabela oficial da SSP por município:** não foi aberta (portal em JavaScript). Todas as referências acima são notas da Prefeitura ou imprensa de referência que citam a SSP.
- **Furto de jan–set 2026 (178.022, −5,8%):** só aparece no DCM. Está marcado como não confirmado e não serve de gabarito.
- **Composição do indicador de estupro de 2026** (com ou sem estupro de vulnerável): só o DCM a informa.
- **Latrocínio anual de 2025:** a SMSU informa −25%, mas a frase com 39 × 52 é ambígua quanto ao período. Ficou marcado como não confirmado.
- **Unidade dos totais de roubo e furto:** ocorrências, segundo as notas; não está confirmada em tabela oficial. O roubo de 2025 inclui banco e carga, o que explica parte da diferença de nível em relação ao roubo-outros do projeto.
- **`docs/analises_exploratorias.md`:** P2 (Chalfin), P15 e P16 continuam ali, porque o arquivo está fora do escopo desta correção.
- **Conteúdo de Ramos et al., Melo et al., Ferster et al., Ceccato & Moreira e Albors Zumel et al.:** conferido só nos metadados.

---

# Rodada 2 (resposta a `avaliacao_fontes_v2.md`, nota 8,0)

**Data:** 23/11/2026.

**Fonte nova:** a tabela oficial da SSP-SP para o município de São Paulo, de 2022 a set/2026. Ela foi obtida da API pública que alimenta a página oficial "Números sem Mistério → Dados Mensais" (<https://www.ssp.sp.gov.br/estatistica/dados-mensais>), pela requisição `GET https://www.ssp.sp.gov.br/v1/OcorrenciasMensais/RecuperaDadosMensaisAgrupados?ano={ano}&grupoDelito=6&tipoGrupo=MUNICÍPIO&idGrupo=565`, com acesso em 23/11/2026. Os valores, a unidade, o critério de data e o confronto com o projeto estão em `research_notes/Crime e mobilidade ativa em São Paulo/ssp_oficial_capital.md`. Nesta rodada, todos os números oficiais foram transcritos dessa nota. Nenhuma página web foi reaberta, e as variações percentuais são cálculo próprio sobre a tabela.

**Arquivos editados:**
- `reports/Crime e mobilidade ativa em São Paulo.md`;
- em `research_notes/Crime e mobilidade ativa em São Paulo/`: `crime_sao_paulo_tendencias.md`, `dados_do_projeto.md`, `contexto_urbano_sp.md`, `metodologia_espacial.md`, `teoria_presenca_pessoas_crime.md` e `dados_ssp_validade.md`.

`docs/analises_exploratorias.md` não foi editado: o R5 já havia sido corrigido.

| Problema | O que foi feito |
|---|---|
| **R2** Gabarito oficial ausente | A tabela da SSP (Dados Mensais) passou a ser o gabarito principal na convenção epistêmica, no resumo, na seção de tendências (nova tabela 2022–2026, com ocorrências e vítimas), no confronto (nova tabela projeto × oficial, com razões), na tabela de vereditos, na conclusão e na fonte prioritária #1, agora com "conteúdo conferido". SMSU, Agência SP e imprensa ficaram como complemento. Em `crime_sao_paulo_tendencias.md`, a tabela entrou no topo da seção 1 e cada bullet foi relido à luz dela. Em `dados_do_projeto.md`, o confronto foi refeito contra a tabela oficial |
| Números corrigidos pela tabela oficial | **Roubo:** o gabarito passou a ser o "roubo – outros", com 130.499, 112.914 e 96.638 em 2023–2025 e 74.887 → 63.401 em jan–set (−15,3%). Os valores 133.324, 115.172 e 98.358 (e a soma de 64.306 da SMSU) foram reclassificados como "roubos em geral", com banco e carga. As razões projeto/oficial passaram de 0,974–0,978 para 0,995–0,998, porque a diferença de 2–3% era de escopo. **Furto:** o valor de 178.022 em jan–set 2026 (−5,8%) agora está confirmado; 2025 = 250.168; 2023→2024 do projeto (−3,9%) agora tabulado. **Homicídio:** 2025 = 501 ocorrências e 530 vítimas; 2024 = 481 e 498. Os 481 → 501 da Crime Brasil deixaram de ser "divergentes", porque são as ocorrências oficiais. Jan–set 2026 = 339 × 376 ocorrências (−9,8%) e 354 × 402 vítimas; o Correio da Manhã dava 338. **Estupro:** a composição com estupro de vulnerável (598 + 1.860 = 2.458) está confirmada, e os 781 → 744 da SMSU são só a natureza "estupro" |
| **R6** Latrocínio jan–jul | O confronto foi reescrito como confirmado pela fonte oficial. A soma jan–jul de 2024 na tabela é 31, e o ano tem 52 ocorrências e 53 vítimas; 2025 = 39 (−25%). O texto agora registra que as notas de 29/08/2025 (Agência SP e Jovem Pan) dizem "em todo o ano" e não explicitam o período. A nota da Agência SP de 30/09/2025 não foi citada: sua URL não consta das notas, e a tabela oficial a dispensa |
| **R7** "Reproduz" com teste fraco; "confirma" | O latrocínio passou a ser comparado com as ocorrências (51 × 52, razão 0,98), e não mais por BO ≤ vítima. "Confirma"/"confirmam, um a um" virou "é coerente com", e "confirma que os pesos são irrelevantes" virou "indica que os pesos são praticamente irrelevantes" |
| Estupro (hipótese de data) | O texto foi reescrito como "explicado pelo critério de data (registro × fato)". Por data do fato, o projeto dá 1.965 → 2.041 (+3,9%); por data de registro, 2.191 → 2.436 (+11,2%, razão 0,99), contra 2.204 → 2.458 (+11,5%) oficial. O texto registra que as duas leituras respondem a perguntas diferentes. A medição detalhada do atraso por natureza segue pendente e entrou nas lacunas |
| **R1** OD 2023 | O relatório e `contexto_urbano_sp.md` passaram a usar a base de viagens atraídas do IU 70 (p. 3, gráfico 2b): bicicleta 0,8% → 1,1% e caminhada 29,1% → 26,2%. A afirmação de que "a caminhada também cresceu" foi removida. A página ?p=50888 (28% → 31%; 1% → 2%) foi descrita como base distinta e não declarada, e a frase "não se conciliam… ainda não esclarecidas" saiu |
| **R3** "Mínimas mensais na capital" | A atribuição à Agência SP foi removida. O trecho cita agora só o que a nota traz: a queda de 3,1% no estado (2.438 × 2.517) |
| **R4** Ramos et al. (2021) | O achado foi incorporado ao relatório (seção de escala) e a `metodologia_espacial.md`: concentração menos intensa que a prevista, 11–23% das unidades com metade do crime, escala ótima entre segmento e bairro. O rótulo passou a "resumo conferido" (KrimDok/síntese de busca, conforme a reavaliação); o texto integral não foi lido. Fonte prioritária #5 atualizada |
| **R8** Ibirapuera | Entrou o contexto municipal da mesma matéria (celular na cidade, 163.437 → 161.666, −1,1%), no relatório e na nota de tendências; a leitura de "desvio local" ficou marcada como inferência |
| **R9** Gomes et al. (2023) | Entrou que homicídio, latrocínio e estupro também caíram e que lesão corporal, ameaça à mulher e feminicídio subiram. A atribuição é à leitura da reavaliação v2, marcada como "não reconferido nesta rodada" (relatório e `teoria_presenca_pessoas_crime.md`) |
| **R10** SBT / Linha Azul | O relatório registra que a Paulista é a estação mais crítica, mas que o maior volume está na Linha 1-Azul (4.188 casos em jan–fev/2025). Entrou também a sugestão, marcada como inferência, de estimar o controle por linha. A nota `contexto_urbano_sp.md` já trazia isso |
| **R11** "SSP via Estadão" para os 53 latrocínios | A atribuição da rodada 1 ia além do texto da InfoMoney, que não nomeia a SSP para o total anual. O número agora tem lastro direto na tabela oficial (53 vítimas), e a nota de tendências registra a ressalva |
| **R12** Fontes prioritárias | A fonte #1 (SSP) passou a "conteúdo conferido" (tabela mensal), com o dicionário de campos ainda não aberto. Faria (2024) entrou como item 5a, com os números conferidos pela reavaliação; o título do artigo não consta das notas e não foi inventado. A fonte #4 (FBSP) segue não aberta, agora com uma alternativa indicada. A fonte #2 (SMSU) foi rebaixada a complemento |
| Lacunas | A linha "tabelas oficiais da SSP não extraídas" foi trocada por "arquivar as respostas JSON com SHA-256 e repetir a extração". A linha "reconciliação do estupro" foi trocada por "atraso de registro por natureza" |
| `dados_ssp_validade.md` | Registrado que a reconciliação com a tabela oficial foi feita para os totais anuais e de jan–set, mas não mês a mês |

## Pendências após a rodada 2

- **Arquivamento:** as respostas JSON da API não estão salvas em `data/raw` com SHA-256. A SSP pode revisar valores, como sugerem os 338 × 339 do homicídio em jan–set 2026.
- **Furto de jan–set 2026:** a razão projeto/oficial é de 0,970. A explicação pelo critério de data é plausível, mas **não testada**.
- **Atraso de registro por natureza:** não medido em detalhe.
- **Leituras ainda não feitas:** o texto integral de Ramos et al. (só o resumo foi lido), Browning & Jackson (PMC), os números de Nivette, Chang & Jacobson, Ceccato & Moreira, Melo et al. e Ferster et al. (só metadados).
- **Sem reconferência nesta rodada:** a síntese de Gomes et al. (R9) e os números de Faria (2024), que vêm da reavaliação v2.
- **Base da página ?p=50888 da OD:** não identificada.
- **Anos de 2019–2021 da tabela oficial:** não extraídos.
- **FBSP (fonte #4) e dicionário SPDados:** não abertos.
