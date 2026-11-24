# Avaliação independente — método estatístico e geográfico

Data: 23/11/2026. Objeto: `docs/revisao_metodologica.md`, `docs/analises_exploratorias.md` e o código que os implementa (`src/analysis/{taxonomy,bo,strava}.py`, `src/ingest/ssp_table.py`, `scripts/{build_bo_table,build_explorer,analyze_explorer}.py`, `src/viz/explorador/app.js`). Contexto lido: README, AGENTS, protocolo, piloto, grade anterior e a seção de recomendações do relatório de pesquisa. Nenhum arquivo avaliado foi alterado. As verificações foram feitas só com leitura, com scripts temporários fora do repositório.

## Nota: 7,0 / 10

**Justificativa.** O núcleo do fluxo está correto e é reprodutível. Os números dos documentos batem exatamente com `analises.json`, e as escolhas centrais são boas para uma graduação: taxonomia explícita com falha em natureza nova, BO único por hierarquia, densidade com área real, grade como unidade principal com teste de MAUP em três escalas, Spearman sem valor-p e um controle de centralidade. O texto, em geral, separa associação de causa.

A nota não é maior por três motivos:

1. **Parte das interpretações vai além do que os dados sustentam.** Três exemplos: o "sinal residual persistente" do furto, a frase "a escala muda a magnitude, não a direção" e a "queda menor do roubo nas áreas de mais Strava". As duas primeiras não resistem a uma verificação simples; a terceira, a uma verificação de incerteza.
2. **A medida Strava pelo máximo é, em grande parte, a contagem de segmentos descobertos.** O documento não discute esse confundidor, e ele anula o resíduo do ciclismo.
3. **Há defeitos concretos na interface.** O ρ de referência exibido na aba Método está errado, há vazamentos da supressão k < 3 que o documento diz garantir, e o mapa bivariado oculta células com zero crime. Há ainda afirmações factuais incorretas nos documentos: o recorte das represas e o arquivo `analises.md`.

Nada disso invalida o trabalho. Mas são problemas que uma banca atenta encontraria, e a maioria tem correção barata.

## Verificações executadas

| # | Verificação | Resultado |
|---|---|---|
| V1 | Reprodução das tabelas 1 e 2 a partir de `analises.json` | Todos os ρ, ρ parciais, n (934/1.277; 2.662/3.989; 96), percentuais de concentração e tercis conferem com o texto. |
| V2 | Taxonomia contra as 2.264.755 linhas | 31 grafias brutas reduzem-se a 24 naturezas normalizadas, todas mapeadas; nenhuma natureza nula; `grupo` nulo = 0. Os 7 testes de `tests/test_taxonomy.py` passam. |
| V3 | Hierarquia em BOs com várias naturezas (10.299) | Funciona como documentado. Casos anômalos são raros: "furto + roubo de carga" vai para furto (2) e "lesão dolosa + roubo de carga" para lesão (6). |
| V4 | Composição de "violência letal" | Inclui EXTORSÃO MEDIANTE SEQUESTRO: 454 linhas, cerca de 7% do grupo, sob o rótulo "Homicídio, latrocínio e tentativas". A tentativa de homicídio responde por mais da metade do grupo. |
| V5 | Via pública por ano (furto) | 66,3% (2022), 69,2%, 69,9%, 71,5% (2025) e **81,8% (2026)**. Isso confirma e reforça a ressalva de mudança de preenchimento da seção 4. |
| V6 | Grade: atribuição `floor(x/size)` × IDs da grade | `bos_fora_da_grade = 0` (1 km). A convenção está correta. |
| V7 | Área das células e "represas" | A soma das áreas dá 1.521,1 km², igual à área IBGE, que inclui os espelhos d'água. As células sobre a Guarapiranga (324_7377) e a Billings (330_7372) têm **área = 1,000 km²**. As represas **não** foram recortadas. |
| V8 | Anualização do Strava (20.303 válidos) | ρ(tentativas, idade) = 0,219 e ρ(tentativas/ano, idade) = 0,031, como no documento. Mas ρ(tentativas/ano, tentativas brutas) = **0,977**: a anualização quase não reordena os segmentos, assim como os pesos 60/40 (0,994). Segmentos com menos de 1,5 ano ficam no percentil médio 0,63 de tentativas/ano, contra 0,52 nos de 10 anos ou mais. 172 segmentos têm idade < 1 ano e são divididos por 1. |
| V9 | Contagens inválidas | 112 com tentativas < atletas, incluindo 21 negativos e 1 zero; nenhum `athlete_count` ≤ 0. Confere com o texto. |
| V10 | Máximo por célula × número de segmentos | ρ(máximo, nº de segmentos) = **0,82** (ciclismo) e **0,82** (corrida). Em 85% das células, o máximo "corrida ou ciclismo" vem do ciclismo, cuja mediana é 3.713 tentativas/ano, contra 1.346 da corrida. |
| V11 | Robustez do ρ parcial (1 km): IC 95% por *bootstrap* em blocos de 5 km e controles alternativos | Ver tabela abaixo. |
| V12 | Autocorrelação (I de Moran sobre postos, vizinhança torre, 1 km) | Strava (máximo de ciclismo): 0,65. Densidade de furto: 0,79. O n efetivo é muito menor que o n nominal. |
| V13 | Diferença de tendência do roubo, tercil alto − baixo (bootstrap em blocos) | +8 p.p., IC 95% [−2; +21]: **não distinguível de zero**. A diferença na fatia de madrugada (alto − baixo = −6,5 p.p., IC [−9; −4]) é robusta. |
| V14 | ρ de referência em `meta.json` (aba Método) | ρ corrida = **0,51**, mas só porque inclui 344 células sem corrida (valor 0, empatadas). Com corrida > 0, ρ = **0,25**, coerente com a tabela 2. |
| V15 | Aba Relação (exclui células com 1–2 BOs) × análise | Violência letal, corrida: n 934 → 576 e ρ 0,02 → 0,07. Ciclismo: 0,17 → 0,19. Lesão, corrida: 0,10 → 0,05. A interface e o documento dão números diferentes para o mesmo recorte. |
| V16 | Peso de 2026 | Último fato em 30/09/2026; 273/365 = 0,748 ≈ 0,75. Correto. |

**V11: Spearman crime (BOs/km²) × Strava (1 km), IC 95% por bootstrap em blocos de 5 km**

| Tipo | Modalidade | ρ [IC] | ρ parcial Sé [IC] | parcial policêntrico¹ | parcial Sé + nº de segmentos |
|---|---|---|---|---|---|
| Todos os crimes | corrida | +0,33 [+0,20; +0,44] | +0,15 [+0,03; +0,28] | +0,13 | +0,11 |
| Todos os crimes | ciclismo | +0,41 [+0,26; +0,53] | +0,06 [−0,05; +0,18] | +0,04 | −0,06 |
| Furto | corrida | +0,37 [+0,25; +0,49] | +0,16 [+0,02; +0,27] | +0,15 | +0,10 |
| Furto | ciclismo | +0,46 [+0,33; +0,57] | +0,11 [−0,00; +0,22] | +0,09 | **−0,05** |
| Roubo | corrida | +0,25 [+0,12; +0,38] | +0,15 [+0,01; +0,24] | +0,09 | +0,11 |
| Roubo | ciclismo | +0,33 [+0,18; +0,45] | +0,03 [−0,09; +0,14] | −0,03 | −0,04 |
| Lesão dolosa | ciclismo | +0,18 [+0,04; +0,34] | −0,15 [−0,25; −0,04] | −0,12 | −0,13 |
| Violência letal | ciclismo | +0,17 [+0,06; +0,28] | −0,03 [−0,11; +0,05] | −0,07 | −0,01 |

¹ Distância mínima a Sé, Paulista, Faria Lima e Berrini (pontos aproximados, escolhidos pelo avaliador).

**Leitura.** A associação bruta e a queda após o controle de centralidade são robustas. O resíduo do furto é frágil: o IC do ciclismo toca zero, o resíduo encolhe com um controle policêntrico e desaparece no ciclismo ao controlar o número de segmentos. O resíduo negativo de lesão × ciclismo é o único que se mantém sob todos os controles testados.

## Problemas por gravidade

### Bugs

**B1. ρ de referência errado na aba Método.**
- Onde: `scripts/build_explorer.py:267`, exibido em `app.js:545`.
- Problema: `has = (np.maximum(ride, run) > 0) & (area > 0.5)` usa a mesma máscara para as duas modalidades. Células sem corrida entram com valor 0 empatado, e o ρ corrida sai 0,51 em vez de 0,25 (V14). O usuário vê esse número como "referência para conferir a interface".
- Correção: usar uma máscara por modalidade (`ride > 0` e `run > 0`) e o mesmo limiar de área da análise (≥ 0,25 km²).

**B2. A supressão k < 3 vaza no painel de célula selecionada.**
- Onde: `app.js:344` e `app.js:347-348` (`selGroup` e `selYear` em `barsH`/`barsYear`, com rótulo em `app.js:361` e `:379`), mais o cartão "média por ano" em `app.js:329`.
- Problema: as barras mostram as contagens exatas por grupo e por ano da célula selecionada, inclusive 1 e 2. Isso contradiz a revisão (`revisao_metodologica.md:64`) e o cabeçalho de `app.js:3`.
- Correção: aplicar `c > 0 && c < 3 → "1–2"` (e barra neutra) a cada valor exibido para a seleção.

**B3. O quociente locacional permite recuperar contagens suprimidas.**
- Onde: `app.js:95`.
- Problema: o QL é calculado e exibido mesmo quando `count[i]` é 1 ou 2. Como `allCrime[i]` (≥ 20) e o total da cidade são visíveis em outras vistas, a contagem é recuperável por `QL × share × allCrime`.
- Correção: exigir `status[i] === "ok"` e, de preferência, contagem do tipo ≥ 3 (ou ≥ 5) para mostrar o QL.

**B4. A aba Relação descarta as células com 1–2 BOs e mantém as com zero.**
- Onde: `app.js:450`.
- Problema: isso abre uma "fenda" no meio da distribuição e muda o ρ em tipos raros (V15: violência letal com n de 934 para 576). A interface e o documento passam a divergir.
- Correção: calcular o ρ com todas as células, porque ele é agregado e não expõe a célula. A supressão fica só nos pontos desenhados e nos *tooltips*.

### Erros conceituais

**C1. O máximo de tentativas/ano mede, em boa parte, quantos segmentos foram descobertos.**
- Onde: `src/analysis/strava.py:305` e `revisao_metodologica.md:40`.
- Problema: o máximo é uma estatística de extremo, que cresce com o número de candidatos. ρ(máximo, nº de segmentos) = 0,82 (V10). Os segmentos vêm de uma busca textual (README:58; AGENTS: "amostra observada, não censo"), então a variável Strava mistura uso com esforço de descoberta. No distrito o efeito é maior: um único segmento muito usado (USP, Ibirapuera) define a unidade inteira. Ao controlar o nº de segmentos, o resíduo do furto × ciclismo desaparece (V11).
- Correção: reportar uma sensibilidade com (a) soma de km de traçado ponderada pelo uso (`km` já é calculado e não é usado), (b) nº de segmentos e (c) ρ parcial que inclua o nº de segmentos. Declarar nos documentos que "sem segmento" significa "nenhum segmento coletado", e não "sem atividade". O relatório de pesquisa recomendava ponderar pelo comprimento (seção "Hot spots…").

**C2. Corrida e ciclismo misturados numa mesma escala nos tercis.**
- Onde: `scripts/analyze_explorer.py:46` e `:176`; padrão `sport: "max"` em `app.js:24` e `:103`.
- Problema: `max(ride, run)` compara contagens de modalidades com escalas diferentes (mediana do ciclismo cerca de 2,8 vezes a da corrida). Em 84% das células do tercil alto, o valor vem do ciclismo. As seções 3 e 4 são, na prática, tercis de ciclismo, mas o texto diz "Strava".
- Correção: tercis por modalidade, ou máximo dos postos percentuais dentro de cada modalidade. No texto, dizer qual modalidade domina.

**C3. As represas não foram recortadas, embora o documento diga que sim.**
- Onde: `revisao_metodologica.md:32` e `scripts/build_crime_grid.py:123`.
- Problema: a grade só é cortada pelo limite IBGE, que inclui a Guarapiranga e a Billings (V7). A densidade das células de orla fica subestimada, e "células de borda… recortadas pelas represas" é falso.
- Correção: subtrair um polígono de massas d'água (GeoSampa ou IBGE BC250) antes de calcular `area_m2`, ou corrigir o texto e listar a limitação.

**C4. "Violência letal" inclui extorsão mediante sequestro.**
- Onde: `src/analysis/taxonomy.py:38`.
- Problema: essas 454 linhas, cerca de 7% do grupo, não são homicídio, latrocínio nem tentativa. O rótulo de `taxonomy.py:17` é enganoso.
- Correção: mover para "roubo" ou "outros violentos", ou renomear o grupo. Opcionalmente, separar tentativa de homicídio (maioria) do homicídio consumado.

**C5. Hierarquia: carga/banco abaixo de furto.**
- Onde: `src/analysis/taxonomy.py:24` e `:31`.
- Problema: roubo de carga e roubo a banco são roubos com violência ou grave ameaça. Pela lógica UCR invocada no próprio código, deveriam ficar acima de furto. O impacto é desprezível (cerca de 10 BOs, V3), mas a regra é incoerente.
- Correção: posicionar `carga_banco` logo após `roubo`.

### Riscos de interpretação

**I1. "O sinal residual do furto é pequeno, mas persistente".**
- Onde: `analises_exploratorias.md:37`; também na síntese, `:80`.
- Problema: sob bootstrap espacial, o IC do ciclismo inclui zero; com centralidade policêntrica cai para +0,09; com nº de segmentos vai a −0,05 (V11). Só o resíduo da corrida (+0,10 a +0,16) se mantém com alguma folga.
- Correção: trocar por "fraco e instável; depende da modalidade e do controle" e mostrar o IC.

**I2. "A escala muda a magnitude, não a direção".**
- Onde: `analises_exploratorias.md:39`.
- Problema: é falso para mais do que o roubo de veículo. Violência letal × ciclismo passa de +0,17 (1 km) a −0,17 (distrito); lesão × ciclismo, de +0,18 a −0,08; letal × corrida, de +0,02 a −0,26.
- Correção: reescrever. A direção muda para os crimes violentos entre a grade e o distrito, o que é justamente o achado de MAUP.

**I3. Citação seletiva da escala que confirma a hipótese.**
- Onde: `analises_exploratorias.md:38`.
- Problema: o texto usa o ρ = −0,26 por distrito (homicídio × corrida) como apoio a "menos crime violento onde há mais gente". Mas a própria revisão diz que o distrito é só uma leitura administrativa, e na grade o ρ bruto é ≈ 0 ou positivo. O sinal negativo só aparece no distrito ou após o controle parcial.
- Correção: apresentar primeiro o resultado da unidade principal e usar o distrito como sensibilidade, não como evidência.

**I4. A diferença de tendência do roubo por tercil não tem incerteza informada.**
- Onde: `analises_exploratorias.md:68`.
- Problema: a diferença entre os tercis alto e baixo (8 p.p.) tem IC [−2; +21] (V13). O grupo "sem segmento" tem só 2.635 BOs em 2022, e médio e alto não são monotônicos (−28% contra −31%).
- Correção: dizer "queda em todos os grupos; diferenças entre tercis não distinguíveis com essa incerteza" ou mostrar o IC.

**I5. Falta qualquer quantificação de incerteza ajustada pela autocorrelação.**
- Onde: `revisao_metodologica.md:44` e `analises_exploratorias.md:41`.
- Problema: omitir o valor-p é correto, mas deixa o leitor sem nenhum critério para separar +0,03 de +0,16. Com I de Moran de 0,65 a 0,79 (V12), o n efetivo é pequeno. O relatório de pesquisa classifica o "ajuste por autocorrelação" como prioridade Alta.
- Correção: o mais simples e explicável é um IC por *bootstrap* em blocos espaciais (5 km), já testado aqui com cerca de 15 linhas de código. Alternativa: teste de Dutilleul / Clifford.

**I6. "Todos os crimes" é, na prática, furto.**
- Onde: `analises_exploratorias.md`, tabela 2; seção 5 (`:74`).
- Problema: furto responde por cerca de metade dos BOs do total (54% de todos os BOs de crime; cerca de 49% no recorte via pública mapeado de 2022–2025). O próprio relatório de pesquisa recomenda que "grupos nunca são somados para obter o total". Os quadrantes da seção 5 usam esse total.
- Correção: refazer os quadrantes ao menos para roubo e furto separados, ou declarar o peso do furto.

**I7. A seleção do conjunto "sem segmento" não é discutida.**
- Onde: `analises_exploratorias.md:48` e `:68`.
- Problema: 293 células sem segmento coletado ficam sobretudo na periferia e no extremo sul, onde a busca textual tende a achar menos segmentos. A categoria mistura "pouco uso" com "não descoberto".
- Correção: uma frase de ressalva e, se possível, a contagem de células "sem segmento" por região.

**I8. A anualização é apresentada como o fator que importa.**
- Onde: `revisao_metodologica.md:38`.
- Problema: em postos, ela muda a ordenação quase tão pouco quanto os pesos (0,977 contra 0,994; V8). O denominador também supõe que as tentativas acumulam desde `created_at`; se o Strava casar atividades anteriores à criação, segmentos novos ficam inflados. O indício é compatível com isso: segmentos jovens estão no percentil 0,63. Isso não foi verificado na documentação do Strava.
- Correção: qualificar ("melhora a comparabilidade, mas pouco muda os postos") e fazer uma sensibilidade só com segmentos de 3 anos ou mais.

**I9. Concentração por distrito com contagem bruta.**
- Onde: `scripts/analyze_explorer.py:113`; `analises_exploratorias.md:16`.
- Problema: os distritos têm áreas muito desiguais, e uma agregação mais grossa sempre reduz o Gini. A frase "isso justifica a grade" é uma inferência fraca: a comparação ilustra o MAUP, mas não demonstra superioridade.
- Correção: usar densidade, ou relativizar a frase.

### Melhorias (baixa gravidade)

- **M1.** `analises_exploratorias.md:3` diz que o script "grava as tabelas completas em `analises.md`". Ele só grava `analises.json` e imprime o Markdown (`analyze_explorer.py:240-243`). Corrigir o texto ou gravar o arquivo.
- **M2.** `analises_exploratorias.md:16` diz "Gini entre 0,58 e 0,73" na grade, mas a violência letal a 500 m tem Gini de 0,80.
- **M3.** A distância ao Marco Zero usa o centro do quadrado inteiro, e não o da célula recortada (`analyze_explorer.py:82`). O efeito é pequeno, só em células de borda.
- **M4.** Os limiares de área são inconsistentes: 0,05 (cor), 0,25 (análise e dispersão) e 0,5 (referência em `build_explorer.py:267`). O cartão "5% das áreas" (`app.js:335`) inclui células minúsculas. Convém unificar em 0,25.
- **M5.** O mapa bivariado oculta células com segmento e zero crime (`app.js:133`, `!c`), justamente o quadrante "muito Strava, pouco crime". Na violência letal a 1 km, são 425 das 1.277 células com ciclismo. Classificar zero como tercil baixo.
- **M6.** O mapa de calor hora × dia e a série mensal não aplicam a supressão a contagens municipais 1–2 em tipos raros. O risco é baixo, mas a regra declarada é geral. A diferença entre filtros, como 2022–2025 menos 2022–2024, também pode recriar contagens pequenas. Declarar que a supressão não é anonimização formal, como já faz o protocolo.
- **M7.** O relatório recomenda um gráfico *binned* (decis de Strava × mediana e intervalo interquartil do crime) e a elasticidade log–log. Nenhum dos dois foi feito, e ambos seriam simples e explicáveis.
- **M8.** A violência letal é exibida na grade de 500 m, contra a regra do próprio relatório ("violência grave apenas em escala grossa").

## Pontos fortes

- **Taxonomia e auditoria.** O mapeamento é explícito, a construção falha diante de natureza nova (`build_bo_table.py:124-126`), há hierarquia contra dupla contagem, trânsito e atividade policial ficam fora do total, e há testes. O `audit.json` documenta cada perda (conflitos, coordenadas, vedação) e a cobertura por grupo e ano.
- **Coerência entre documento e código.** Todos os números das tabelas foram reproduzidos exatamente (V1).
- **Decisões bem fundamentadas.** O abandono dos *buffers* de 2 km, a densidade com área real, a harmonização de "via pública" pelo subtipo (com o custo de cerca de 2% quantificado), o ano do fato no lugar do ano do arquivo e o filtro de pelo menos 90% do traçado no município estão todos justificados com evidência própria.
- **Honestidade inferencial.** Não há valor-p ingênuo. O controle de centralidade foi feito, e o resultado principal ("é sobretudo centralidade") é robusto (V11). As ressalvas sobre subnotificação, geocodificação não aleatória e falta de data no Strava estão presentes, e a síntese não afirma causalidade.
- **Boas leituras de dados.** A quebra de série do furto em via pública (confirmada e ampliada em 2026, V5), o perfil horário como marcador de centro e periferia (robusto, V13) e o reconhecimento de que os tercis funcionam como marcador de centralidade.
- **Simplicidade adequada.** Spearman, ρ parcial com uma covariável, tercis e quociente locacional são explicáveis numa banca de graduação, sem modelagem opaca.

## Limitações desta avaliação

- Não foram reexecutados a extração SSP, a coleta Strava nem `build_explorer`. Avaliei os artefatos já gerados (parquet, CSV, JSONs) e o código lido.
- O bootstrap em blocos de 5 km e os centros policêntricos são escolhas do avaliador. Blocos de outros tamanhos ou outro conjunto de centros mudariam um pouco os intervalos.
- Não verifiquei na documentação do Strava se segmentos novos recebem atividades anteriores à criação (I8). O indício empírico é indireto.
- A interface não foi aberta no navegador. Os problemas B2–B4 e M5 vêm da leitura do código; os efeitos de B4 e M5 foram recalculados em Python.
- A conferência das contagens contra as estatísticas oficiais da SSP (latrocínio 2024, estupro 2026) não foi refeita.
- A identificação das células sobre as represas usou coordenadas aproximadas. A conclusão de que a área não exclui água se apoia também na soma das áreas, igual à área IBGE.
