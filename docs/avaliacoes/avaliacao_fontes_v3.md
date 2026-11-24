# Terceira avaliação independente da pesquisa bibliográfica e de notícias (v3)

**Objeto:**
- `reports/Crime e mobilidade ativa em São Paulo.md`, versão revista após `avaliacao_fontes_v2.md` (rodada 2 do registro `correcoes_fontes.md`);
- as 8 notas em `research_notes/Crime e mobilidade ativa em São Paulo/`, incluindo a nova `ssp_oficial_capital.md` (tabela oficial da SSP para a capital e teste do critério de data);
- `docs/analises_exploratorias.md`, quanto ao uso da literatura;
- os arquivos arquivados em `data/raw/ssp_oficial/` (8 JSON e `MANIFESTO.json`).

**Data:** 23/11/2026.

**Método:**
- leitura de `avaliacao_fontes.md`, `avaliacao_fontes_v2.md` e `correcoes_fontes.md`;
- leitura integral do relatório, de `ssp_oficial_capital.md` e `dados_do_projeto.md`; leitura dirigida das demais notas (trechos ligados a R1–R12 e às séries criminais) e da seção 2 de `analises_exploratorias.md`;
- **conferência dos números oficiais por três vias independentes:**
  1. SHA-256 recalculado dos 8 JSON arquivados e comparado com `MANIFESTO.json`;
  2. tabulação própria dos JSON (totais anuais, somas jan–jul, jan–ago, jan–set, jan–jun, jan–nov e meses isolados) para 2019–2026;
  3. chamada direta à API pública (`RecuperaDadosMensaisAgrupados`, `idGrupo=565`) para 2024 e 2026, via WebFetch, e comparação com o arquivo;
- **reprodução independente do teste do critério de data** a partir de `data/interim/ssp/ssp_linhas_2022_2026.parquet` (script próprio, fora do projeto, contando BOs únicos por natureza e por `data_registro`, jan–set);
- reabertura na web de fontes de imprensa e acadêmicas alteradas na rodada 2 (Agência SP, Acessa/Folhapress, SBT News, SMSU, Gomes et al. 2023, Crossref de Ramos et al.);
- recálculo das variações percentuais e razões projeto/oficial do relatório.

Nenhum arquivo avaliado foi editado.

---

## 1. Nota: **9,0 / 10**

### Justificativa

**O que sustenta a subida de 8,0 para 9,0**

1. **A fragilidade estrutural das duas avaliações anteriores foi resolvida (R2).** O confronto agora tem um gabarito oficial único, primário e reproduzível: a tabela da SSP por município, extraída da API que alimenta a página "Dados Mensais", com endpoint documentado, data de acesso e respostas JSON arquivadas com SHA-256. Conferi:
   - os 8 hashes, que batem com o manifesto;
   - **todas as células** da tabela de `ssp_oficial_capital.md` (13 indicadores × 6 colunas) contra os JSON, sem nenhuma divergência;
   - a API ao vivo (2024 e 2026), que devolve os mesmos valores do arquivo; em 2026, `publicado = 9` (dados até setembro).
2. **As leituras que antes eram inferências agora estão ancoradas na fonte oficial, e corretamente.**
   - **Latrocínio:** a soma jan–jul/2024 da tabela é exatamente 31 (7+5+5+1+5+3+5), e jan–jul/2025 é 24. Jan–ago dá 36 × 26, o que também confirma a nota da Agência SP de 30/09/2025 citada na v1.
   - **Roubo:** os "roubos em geral" (98.358 = 96.638 + 0 banco + 1.720 carga) estão corretos.
   - **Homicídio:** ocorrências × vítimas estão corretas. Outros números de imprensa também batem com a tabela:
     - Sou da Paz: 268 × 232 vítimas no 1º semestre;
     - Jovem Pan: 292 × 258 ocorrências em jan–jul;
     - Folha: 49 vítimas de latrocínio até novembro de 2024;
     - Agência SP: 34 homicídios em ago/2025 (−27,6%).
   - **Estupro:** a composição está confirmada (598 + 1.860 = 2.458).
3. **O teste do critério de data é real e reprodutível.** Recontei pela data de registro a partir do parquet do projeto e obtive:
   - roubo – outros 74.887 / 63.401, idêntico ao oficial e ao valor da nota;
   - furto – outros 188.907 / 177.929, contra 188.907 / 177.926 na nota (diferença de 3 BOs);
   - estupro + vulnerável 2.191 / 2.436, idêntico à nota.

   Isso mostra, de forma convincente, que a estatística oficial conta pelo mês de registro e que o processamento do projeto não perde registros.
4. **Os problemas R1, R3, R4 (no que era possível), R5, R6, R7, R8, R10, R11 e R12 foram resolvidos.** R9 foi resolvido com rótulo honesto ("não reconferido nesta rodada"). O texto mantém a distinção "reprodução ≠ validação independente" e registra as próprias correções, uma prática exemplar.
5. **A aritmética está correta.** Recalculei 30 variações e razões do relatório (seções de tendências e de confronto) e não encontrei erro.

**O que impede uma nota maior**

1. **O relatório e `dados_do_projeto.md` não foram atualizados depois do teste do critério de data (N1).** Em quatro lugares, o furto de jan–set/2026 (razão 0,970) aparece como "explicação plausível, não testada". A própria nota `ssp_oficial_capital.md` mostra que o teste foi feito e que a explicação se confirma. A atribuição da diferença residual à "regra de BO complementar e à hierarquia de um grupo por BO" também ficou superada: pela data de registro, o roubo bate exatamente.
2. **Lacunas e pendências desatualizadas (N2).** O relatório ainda lista "Arquivamento da tabela oficial" como lacuna aberta, e a nota de tendências diz que 2019–2021 "não foram extraídos" e que falta "arquivar as respostas JSON". As duas coisas já foram feitas.
3. **Falta código versionado para a extração da API e para o teste de data (N3).** Nenhum arquivo em `src/` ou `scripts/` faz a chamada à API ou a contagem por `DATA_REGISTRO`. Reproduzi o teste, mas o projeto não documenta como ele foi feito. Isso contraria o próprio `AGENTS.md`, que pede registro de origem e verificação.
4. **Números de notas oficiais mensais não foram reconciliados com a tabela que já está à mão (N4).** O exemplo mais claro: "outubro de 2025 teve 25 casos, o menor da série e metade de outubro de 2024". A tabela dá 28 × 40, e a própria nota da SMSU dá 25 × 40 (−37,5%, não "metade").
5. **Leituras acadêmicas pendentes continuam pendentes.** Browning & Jackson (PMC), Nivette, Chang & Jacobson, Ceccato & Moreira, Melo et al. e Ferster et al. seguem só com metadados ou resumos. Isso está declarado com honestidade, mas limita a seção teórica.
6. **Restam imprecisões menores de redação** (N5–N9).

Uma nota de 9,0 reconhece que a fundamentação agora tem um eixo empírico oficial, arquivado e verificável, sem erros factuais na amostra. Registra também que a última rodada não propagou o próprio teste de data para o relatório e para as notas. Os problemas restantes são de consistência interna e de completude, não de exatidão. Corrigindo N1–N4, o material fica em 9,5.

---

## 2. Status dos problemas remanescentes da v2

| # | Problema (v2) | Status | Evidência no material atual |
|---|---|---|---|
| R1 | OD 2023: base de viagens atraídas e "caminhada também cresceu" | **Resolvido** | Rel. l.137: bicicleta 0,8% → 1,1%, caminhada 29,1% → 26,2% (IU 70, gráfico 2b), página ?p=50888 como base distinta não declarada, "não afirma que a caminhada cresceu". `contexto_urbano_sp.md` l.24, com o mesmo conteúdo. Resíduo: l.23 da nota ainda atribui "a pé 28% → 31%; bicicleta 1% → 2%" ao IU 70 junto com a página da Gestão Urbana, sem dizer a base (menor; ver N9) |
| R2 | Tabela oficial da SSP ausente | **Resolvido** | Convenção (l.5), tabela de tendências (l.21–28), confronto (l.161–171), vereditos (l.208–222), fonte prioritária #1. Conferido contra o arquivo, o hash e a API ao vivo (seção 3) |
| R3 | "Mínimas mensais na capital" atribuídas à Agência SP | **Resolvido** | Rel. l.15 cita só a queda estadual de 3,1% (2.438 × 2.517). Reabri a página: ela não traz número de homicídio da capital |
| R4 | Ramos et al. (2021) "não lido" e achado omitido | **Resolvido** (no limite do acessível) | Rel. l.94: achado incorporado com rótulo "resumo conferido, texto integral não lido", apresentado como evidência contrária à aplicação acrítica da "lei". `analises_exploratorias.md` l.45, com rótulo. Fonte #5 atualizada. Ressalva: não consegui reconfirmar o resumo (KrimDok recusou a conexão; Crossref não traz resumo; Springer exige login). O rótulo se apoia na leitura da v2 |
| R5 | Análise exploratória: "como prevê a lei" e Gini 0,73 | **Resolvido** | `analises_exploratorias.md` l.43 ("só compatível… numa escala mais grossa, e não a testa") e l.44 (0,58–0,71, coerente com a tabela) |
| R6 | Latrocínio jan–jul apresentado como fato sem fonte decisiva | **Resolvido** | Rel. l.17 e nota de tendências: registra que as notas de 29/08 dizem "em todo o ano" e ancora a leitura jan–jul na tabela oficial. Conferi: a soma jan–jul de 2024 é 31 ocorrências (32 vítimas) |
| R7 | "Reproduz" do latrocínio com teste fraco; "confirma" | **Resolvido** | Rel. l.179 e l.213: comparação com ocorrências (51 × 52, razão 0,98). L.183: "são coerentes" e "indica que os pesos são praticamente irrelevantes" |
| R8 | Ibirapuera sem contexto municipal | **Resolvido** | Rel. l.42: cidade 163.437 → 161.666 (−1,1%), com "desvio local" marcado como inferência. Reconferido na Acessa/Folhapress |
| R9 | Gomes et al. 2023: síntese seletiva | **Resolvido, com resíduo** | Rel. l.58 e teoria l.102 incluem as quedas (homicídio, latrocínio, estupro) e as altas (lesão, ameaça, feminicídio), com rótulo "não reconferido". Reabri o artigo: confere. Resíduo: o artigo também relata alta do porte de entorpecentes e dos maus-tratos, e as mudanças são lidas por cargas de componentes principais, não por contagens (N8) |
| R10 | SBT / Linha Azul | **Resolvido, com resíduo** | Rel. l.141 registra a Linha 1-Azul com maior volume e sugere controle por linha. Resíduo: o texto fala da "Paulista como a estação mais crítica", mas a matéria fala da **Avenida** Paulista, com três estações da Linha 2-Verde (N7) |
| R11 | "SSP via Estadão" para 53 latrocínios | **Resolvido** | Nota de tendências (latrocínio): "a InfoMoney não nomeia a SSP para o total anual, mas a tabela oficial dá o mesmo número". Conferido: 53 vítimas em 2024 |
| R12 | Fontes prioritárias | **Resolvido** | #1 com conteúdo conferido; #2 (SMSU) rebaixada a complemento; Faria (2024) como 5a; FBSP (#4) com alternativa. Resíduo: a coluna "O que extrair" da #1 ainda manda "arquivar as respostas JSON", o que já foi feito (N2) |

**Saldo:** 12 de 12 resolvidos, 3 deles com resíduo menor (R9, R10, R12). P15 e P16 da v1, que dependiam de `analises_exploratorias.md`, também estão resolvidos.

---

## 3. Verificação independente (22 afirmações)

Legenda: **V** = verificado; **P** = parcialmente verificado; **NV** = não verificado; **I** = incorreto.

| # | Afirmação (local) | Fonte / método | Resultado | Observação |
|---|---|---|---|---|
| 1 | Os JSON de 2019–2026 estão arquivados com SHA-256 (`ssp_oficial_capital.md` l.63) | `sha256sum` × `MANIFESTO.json` | **V** | Os 8 hashes conferem. O acesso foi em 24/11/2026 00:20 UTC (23/11, 21:20 em Brasília) |
| 2 | Tabela oficial da capital, 13 indicadores × 6 colunas (`ssp_oficial_capital.md` l.13–25; rel. l.21–28) | Tabulação própria dos JSON | **V** | As 78 células conferem, inclusive tentativa, lesão dolosa, roubo e furto de veículo e as colunas jan–set 2025 |
| 3 | Os valores de 2024 são os da API pública (convenção, l.5) | API ao vivo, `ano=2024` | **V** | Latrocínio 52; roubo – outros 112.914; "Total de roubo – outros (1)" 115.172; furto 241.369; homicídio 481; estupro 3.012. Jan–jul do latrocínio: 7, 5, 5, 1, 5, 3, 5 = 31 |
| 4 | Os valores de 2026 vão até setembro (l.5, 19) | API ao vivo, `ano=2026` | **V** | `publicado = 9`, outubro zerado. Totais 339 / 354 / 23 / 2.458 / 63.401 / 178.022 iguais ao arquivo |
| 5 | Variações oficiais: −13,5%, −14,4% e −15,3% (roubo); −3,8%, +3,6% e −5,8% (furto); +4,2% e +6,4%, −9,8% e −11,9% (homicídio); −25% (latrocínio); +11,5% (estupro) (rel. l.11–17, 23–27) | Recálculo | **V** | Todas corretas no arredondamento |
| 6 | Os "31" latrocínios são jan–jul/2024; a "queda histórica" compara jan–jul (24 × 31) (rel. l.17, 179) | JSON | **V** | 31 ocorrências (32 vítimas) em jan–jul/2024; 24 em jan–jul/2025; jan–ago 36 × 26 |
| 7 | "Roubos em geral" (133.324, 115.172, 98.358) incluem banco e carga (rel. l.11, 23) | JSON | **V** | 96.638 + 0 + 1.720 = 98.358; 112.914 + 1 + 2.257 = 115.172; 130.499 + 6 + 2.819 = 133.324. São a linha oficial "TOTAL DE ROUBO – OUTROS (1)" da mesma tabela (N5). As somas SMSU jan–set (64.306 × 76.188) e jan–ago (58.093 × 68.222) também coincidem com essa linha |
| 8 | Teste do critério de data: projeto por registro reproduz o oficial (`ssp_oficial_capital.md` l.50–58) | Contagem própria no parquet `ssp_linhas` | **V** | Roubo 74.887 / 63.401 (exatos); furto 188.907 / 177.929 (nota: 177.926, diferença de 3); estupro 2.191 / 2.436 (exatos) |
| 9 | Razões e variações do projeto (rel. l.163–171, 175–177, 210–214) | Recálculo | **V** | 0,993 / 0,985; 0,991 / 0,970; 0,98 / 0,96; −16,1%; −7,8%; −3,9%; +3,4%; +4,3%; −11,4%; +3,9%; +11,2%; 0,99; "200–400 casos abaixo" (239 e 417) |
| 10 | Sou da Paz: 268 × 232 vítimas no 1º semestre, "maior desde 2021" (rel. l.15; tendências l.20) | JSON | **V** | 268 e 232 vítimas em jan–jun. Os anos anteriores dão 318 (2021), 260 (2022) e 266 (2023), o que confirma "maior desde 2021" |
| 11 | 49 vítimas de latrocínio até nov/2024 (Folha) (rel. l.17) | JSON | **V** | Jan–nov/2024 = 49 vítimas |
| 12 | Agosto de 2025: 34 homicídios, −27,6% (tendências l.29) | JSON | **V** | 34 × 47 = −27,7% |
| 13 | **Outubro de 2025: 25 casos, "o menor da série e metade" de out/2024** (tendências l.29) | SMSU (reaberta) e JSON | **I** (reprodução sem ressalva) | A SMSU diz 25 × 40 (−37,5%) e chama isso de "metade", o que a própria conta desmente. A tabela atual dá **28** ocorrências (28 vítimas) × 40. A nota transcreve sem reconciliar (N4) |
| 14 | SMSU set/2026: 44 × 50 homicídios, "provavelmente ocorrências"; O Liberal: 50 vítimas (−3,85%) (tendências l.30) | JSON | **P** | Set/2025 tem 50 ocorrências e 52 vítimas; set/2026, 45 ocorrências e 50 vítimas. O Liberal confere (50 × 52). Os 44 da SMSU são ocorrências com revisão posterior (+1), algo que a tabela já permite afirmar |
| 15 | Correio da Manhã 338 × 376 = ocorrências; diferença de 1 por atualização (rel. l.15) | JSON | **V** | A tabela atual dá 339 × 376, e a inferência está corretamente rotulada |
| 16 | Agência SP, balanço 2025: estado 2.438 × 2.517 (−3,1%), sem números da capital (rel. l.15; R3) | Página reaberta | **V** | Nenhuma menção a mínimas mensais na capital |
| 17 | Ibirapuera: entorno 472 → 800 (708 furtos + 92 roubos), interior 115 → 88, cidade 163.437 → 161.666 (−1,1%) (rel. l.42) | Acessa/Folhapress reaberta | **V** | Confere. A matéria atribui à SSP os números do parque e da cidade, e não nomeia a fonte do entorno. O relatório diz "segundo dados da SSP obtidos pela Folhapress" para os três, uma generalização leve |
| 18 | SBT: 4.188 casos em jan–fev/2025 (SSP), "Paulista como a estação mais crítica", maior volume na Linha 1-Azul (rel. l.141) | SBT News reaberta | **P** | Números e fonte conferem. A matéria fala da **Avenida** Paulista (três estações da Linha Verde), não de uma estação, e não dá número para a Linha Azul (N7) |
| 19 | Gomes et al. 2023: patrimônio e drogas caem; homicídio, latrocínio e estupro caem; lesão, ameaça e feminicídio sobem; desenho transversal (rel. l.58) | RBSP reaberta | **P** | Confere no essencial. Omite a alta do porte de entorpecentes e dos maus-tratos, e as variações são lidas por cargas de componentes principais. O próprio artigo usa linguagem causal além do desenho (N8) |
| 20 | Ramos, Silva, Clarke & Prates (2021), *JQC* 37(2):419–443 (rel. l.94) | Crossref | **V** (metadados); **NV** (resumo) | Metadados conferem (online em 12/09/2020). O conteúdo do resumo não pôde ser reaberto (KrimDok recusou a conexão; Springer exige login) |
| 21 | 2024: 481 ocorrências e 498 vítimas; os "498" da Prefeitura são vítimas (rel. l.15; tendências l.17) | JSON | **V** | — |
| 22 | Estupro total 2024–2025 = 3.012 / 2.934; SMSU 781 → 744 = só "estupro" (rel. l.17) | JSON | **V** | — |

**Resumo:** 16 V, 4 P (14, 18, 19 e 20 no conteúdo), 1 I (13, número de nota oficial reproduzido sem reconciliar) e o item 20 parcialmente NV. Nenhum dos números centrais do relatório estava incorreto. O único "I" está numa nota de pesquisa, em dado de contexto mensal.

---

## 4. Problemas remanescentes (por gravidade)

### Moderados

**N1. O teste do critério de data não foi propagado (inconsistência interna).**
- **Onde:**
  - relatório l.175 ("Uma explicação plausível, não testada, é o critério de data"), l.211 ("provável efeito da data do fato, não testado") e l.231 (lacuna "o furto de 2026 (razão 0,970) pode ter o mesmo efeito");
  - `dados_do_projeto.md` l.26 ("hipótese não testada");
  - relatório l.175 e `ssp_oficial_capital.md` l.46 ("a diferença residual é coerente com a regra de BO complementar e com a hierarquia de um grupo por BO").
- **Evidência:** a seção "Teste do critério de data" de `ssp_oficial_capital.md` (l.50–60) e a minha reprodução mostram que, pela data de registro, o projeto reproduz o roubo exatamente e o furto a 0,05%. A diferença de 2026 vem, portanto, da escolha de data. A explicação por "BO complementar e hierarquia" perde força: a comparação por data de registro usa BO único por natureza, sem hierarquia, e bate exatamente.
- **Correção:**
  - trocar "não testada" por "confirmada pelo teste de data de registro (`ssp_oficial_capital.md`)" e fechar a lacuna do furto;
  - reescrever a frase do resíduo: "a diferença residual por data do fato decorre sobretudo do critério de data; a hierarquia de um grupo por BO responde por uma parcela pequena, não medida";
  - acrescentar ao relatório uma linha da tabela de confronto com a contagem por data de registro do roubo e do furto.

**N2. Lacunas, pendências e fonte prioritária desatualizadas após o arquivamento.**
- **Onde:**
  - relatório l.230 (lacuna "Arquivamento da tabela oficial…: salvar as respostas JSON…") e l.253 (fonte #1, "O que extrair: arquivar as respostas JSON com SHA-256");
  - `crime_sao_paulo_tendencias.md` l.73 ("os anos de 2019–2021 não foram extraídos") e l.75 ("Pendente: arquivar as respostas JSON");
  - `correcoes_fontes.md`, "Pendências após a rodada 2" (arquivamento; 2019–2021).
- **Evidência:** `data/raw/ssp_oficial/` contém 2019–2026, com `MANIFESTO.json` e hashes que conferem (verificação 1).
- **Correção:** marcar como feito (com caminho, data de acesso e menção ao manifesto) e manter só a "repetição após cada fechamento mensal". Opcionalmente, usar 2019–2021 para situar o patamar pré-pandemia: homicídio 650, 659 e 561 ocorrências; roubo – outros 137.369, 124.552 e 125.518.

**N3. Extração da API e teste de data sem código versionado.**
- **Onde:** `ssp_oficial_capital.md` l.6–8 e l.48–63; ausência de script em `src/` e `scripts/` (busca por `RecuperaDadosMensais` e `DATA_REGISTRO` só encontra o manifesto e a ingestão).
- **Evidência:** a nota diz que o acesso foi "pelo navegador", mas o manifesto tem `acesso_utc` com microssegundos, o que sugere um script que não foi versionado. As contagens por registro não têm script nem saída arquivada. Reproduzi o teste, com diferença de 3 BOs no furto de 2026 (177.929 × 177.926), o que mostra que pequenas escolhas (normalização de grafia, deduplicação) não estão documentadas.
- **Correção:** versionar um script de extração (endpoint, anos, gravação e hash) e um script do teste por data de registro, com regra de normalização e deduplicação declarada; gravar a saída em `data/processed` com manifesto.

### Menores

**N4. Números mensais de notas oficiais não reconciliados com a tabela já disponível.**
- **Onde:** `crime_sao_paulo_tendencias.md` l.29 (out/2025: "25 casos, o menor da série e metade de outubro de 2024") e l.30 (SMSU set/2026: "44… provavelmente ocorrências").
- **Evidência:** a tabela dá 28 × 40 em out/2025 e 45 × 50 ocorrências em set/2026 × set/2025. A própria SMSU dá 25 × 40, que é −37,5%, e não "metade".
- **Correção:** acrescentar "tabela oficial atual: 28 × 40 (−30%); a nota da SMSU, de 01/12/2025, deu 25 (revisão posterior); 'metade' não confere nem com os números da própria nota". Para set/2026: "ocorrências (45 na tabela atual)".

**N5. A origem dos "roubos em geral" é oficial e não foi nomeada.**
- **Onde:** relatório l.11 e l.23; `ssp_oficial_capital.md` l.28.
- **Evidência:** 133.324, 115.172 e 98.358, e as somas SMSU de jan–set (64.306 × 76.188), são exatamente a linha "TOTAL DE ROUBO – OUTROS (1)" da mesma tabela da SSP. O relatório os atribui só à imprensa e à SMSU e diz que a soma da SMSU "fica acima do roubo – outros oficial".
- **Correção:** "correspondem à linha oficial 'Total de roubo – outros' (roubo – outros + banco + carga) da mesma tabela". Isso reforça a conclusão sobre a origem da diferença de escopo.

**N6. "Mínimo histórico" na linha de homicídio da tabela.**
- **Onde:** relatório l.25.
- **Evidência:** o mínimo da série 2019–2025 é 481 ocorrências (2023 e 2024). Em 2025 foram 501.
- **Correção:** "mínimo histórico em 2023–2024; alta em 2025".

**N7. SBT: "estação" × "avenida".**
- **Onde:** relatório l.141.
- **Correção:** "com a Avenida Paulista (três estações da Linha 2-Verde) como local mais crítico". A nota `contexto_urbano_sp.md` l.165 já usa "local".

**N8. Gomes et al. 2023: resíduo de síntese.**
- **Onde:** relatório l.58; `teoria_presenca_pessoas_crime.md` l.104.
- **Correção:** acrescentar que o porte de entorpecentes e os maus-tratos subiram e que as variações vêm de cargas da ACP, não de contagens; o rótulo "não reconferido" pode virar "conferido em 23/11/2026 (v3)".

**N9. Resíduos pontuais de redação.**
- `ssp_oficial_capital.md` l.46: diz "entre 98% e 99,8%… em todos os indicadores". Isso vale para anos completos. Em jan–set/2026 por data do fato, o furto é 0,970, o homicídio 0,965 e o estupro cerca de 0,83, como o relatório (l.245) diz corretamente ao restringir a "anos completos".
- `contexto_urbano_sp.md` l.23: atribui "a pé 28% → 31%; bicicleta 1% → 2%" à SMUL e ao IU 70 na mesma linha, sem dizer a base. A l.24 corrige, mas a l.23 deveria remeter a ela.
- Relatório l.42: generaliza "dados da SSP obtidos pela Folhapress" aos números do entorno, para os quais a matéria não nomeia a fonte.
- `ssp_oficial_capital.md` l.7: a "regra da SSP" (mês de registro, fechamento no dia 10) deveria citar o Manual de Interpretação (já citado no relatório, l.74) e o teste empírico.

**N10. Leituras acadêmicas ainda por fazer** (continuação de P18/R4, sem penalidade adicional por estar declarada): texto integral de Ramos et al.; Browning & Jackson (PMC5878058); percentuais de Nivette et al.; Chang & Jacobson (eScholarship); Ceccato & Moreira; Melo et al.; Ferster et al.; Malleson & Andresen 2016. Para a fase de fundamentação, a principal é Browning & Jackson (limiar), que está aberta.

---

## 5. Relevância, imparcialidade, exatidão e rotulagem

- **Relevância:** alta. A tabela oficial atende diretamente o confronto, e o teste de data transforma uma divergência (estupro) em lição metodológica pertinente ao projeto (declarar o critério de data). Ramos et al. e Chalfin et al. estão no lugar certo (escala).
- **Imparcialidade:** boa.
  - A fonte governamental interessada (SMSU) foi rebaixada a complemento.
  - Os contrastes capital × estado e ocorrência × vítima são apresentados sem tomar partido.
  - O relatório reconhece quando o discurso oficial ("queda histórica") se refere a período parcial.
  - A evidência contrária (Ramos et al., Chang & Jacobson, Chapel Hill, Albors Zumel et al.) está presente.
  - Não identifiquei seleção enviesada.
- **Exatidão:** nenhum erro nos números centrais. Conferi 78 células oficiais e 30 cálculos. O único item incorreto (N4) está numa nota, em dado mensal de contexto, e reproduz um erro da própria fonte governamental.
- **Fato, inferência e não verificado:** consistente e acima do usual para graduação. Os rótulos "inferência", "não reconferido", "resumo conferido" e "registro bibliográfico" são aplicados com cuidado. A falha desta rodada é inversa à das anteriores: um fato já estabelecido (o teste de data) continua rotulado como hipótese "não testada" (N1).
- **Utilidade da seleção de fontes prioritárias:** boa. A lista tem 18 itens, todos com status de verificação e ação concreta. A #1 agora é fonte primária conferida, Faria (2024) entrou e o FBSP tem alternativa. Ajuste necessário: retirar "arquivar JSON" da #1 e trocar por "versionar o script de extração e repetir após cada fechamento" (N2, N3).

## 6. Coerência entre relatório, notas e dados

- **Coerente:**
  - tabela oficial idêntica em `ssp_oficial_capital.md`, `crime_sao_paulo_tendencias.md`, `dados_do_projeto.md` e no relatório;
  - razões projeto/oficial idênticas;
  - latrocínio, homicídio (unidades) e estupro (composição e critério) coerentes em todos os arquivos;
  - análise exploratória coerente com a literatura (R5).
- **Incoerente:**
  - "não testada" (relatório e `dados_do_projeto.md`) × teste feito (`ssp_oficial_capital.md`) (N1);
  - lacuna de arquivamento aberta (relatório e tendências) × arquivo existente (N2);
  - out/2025 "25" (tendências) × 28 na tabela (N4).

---

## 7. Limitações desta avaliação

1. **Amostra.** Foram 22 afirmações, escolhidas de propósito entre os números oficiais e as fontes alteradas na rodada 2, sem sorteio. Somadas às cerca de 50 das avaliações anteriores, cerca de 70 afirmações foram conferidas, ainda uma minoria das cerca de 200 com link.
2. **API e arquivo.** A API ao vivo foi consultada só para 2024 e 2026, via WebFetch, que resume a resposta com um modelo auxiliar. A comparação célula a célula foi feita sobre os JSON arquivados, cuja integridade conferi pelo hash. Não chamei 2019–2023 e 2025 ao vivo.
3. **Reprodução do teste de data.** Usei o parquet intermediário do projeto (`ssp_linhas_2022_2026.parquet`), sem auditar a ingestão desde os arquivos brutos da SSP. A reprodução confirma a consistência interna, não a cadeia completa. Não reproduzi as contagens por data do fato (tabela de confronto), que tomei de `dados_do_projeto.md`.
4. **Fontes acadêmicas.** O resumo de Ramos et al. não pôde ser reaberto, e Gomes et al. foi lido por WebFetch (síntese automatizada). Não reabri o IU 70 nesta rodada: R1 foi avaliado pela coerência do texto com a leitura do PDF feita na v2.
5. **Notas lidas de forma dirigida.** Li integralmente `ssp_oficial_capital.md`, `dados_do_projeto.md` e o relatório. As demais notas foram lidas nos trechos ligados a R1–R12 e às séries criminais. Erros fora desses trechos podem ter escapado.
6. **Juízo qualitativo.** O peso de N1–N3 (consistência e reprodutibilidade, não exatidão) é um juízo do avaliador. Outro avaliador poderia considerá-los menores e dar nota um pouco mais alta, ou tratar N3 como questão de método, fora desta avaliação de fontes.
