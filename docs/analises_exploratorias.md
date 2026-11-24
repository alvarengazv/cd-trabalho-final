# Análises exploratórias — crime registrado e uso do Strava

**Reprodução:** rode `python -m scripts.build_explorer` e depois `python -m scripts.analyze_explorer`. O segundo script grava as tabelas completas em `output/explorador/data/analises.md` e `analises.json`.

**Recorte padrão:**
- BOs em via pública, com fato entre 2022 e 2025 (anos completos).
- Áreas de grade com pelo menos 0,25 km² (células de borda menores são instáveis).
- Corrida e ciclismo **sempre separados**.

**Medida Strava:** tentativas por ano no trecho mais usado de cada área (ver [revisão metodológica](revisao_metodologica.md)).

**Incerteza:** intervalo de 95% (IC95) por **bootstrap de blocos espaciais de 5 km × 5 km**, com 1.000 reamostragens. Também há uma sensibilidade com blocos de 10 km. O bloco de 5 km cobre cerca de 25 células de 1 km e várias de 500 m, uma escala em que vizinhos ainda são parecidos (Moran alto) mas que deixa mais de 50 blocos para reamostrar; com blocos de 10 km, os intervalos alargam pouco. Crime e Strava têm autocorrelação espacial forte (seção 1), então reamostrar células isoladas daria intervalos falsamente estreitos.

Os distritos (n = 96) aparecem só como leitura descritiva. Tudo aqui é **associação espacial**, sem inferência causal. A base bibliográfica está em [`reports/Crime e mobilidade ativa em São Paulo.md`](../reports/Crime%20e%20mobilidade%20ativa%20em%20S%C3%A3o%20Paulo.md).

## 1. Áreas vizinhas se parecem muito

I de Moran na grade de 1 km, com 8 vizinhos, calculado sobre o log da densidade:

| Variável | I de Moran |
|---|---|
| Todos os crimes | 0,86 |
| Roubo (outros) | 0,86 |
| Furto (outros) | 0,87 |
| Lesão corporal dolosa | 0,83 |
| Strava ciclismo | 0,62 |
| Strava corrida | 0,72 |

**Leitura:** a autocorrelação é muito alta. Células vizinhas quase repetem a informação, então o número efetivo de observações independentes é muito menor que as ~1.300 células. Por isso não são mostrados valores-p clássicos (Clifford et al. 1989), e os intervalos vêm de reamostrar regiões inteiras.

## 2. O crime registrado é muito concentrado, e a escala muda o diagnóstico

| Tipo | 5% das células de 1 km concentram | 5% das células de 500 m | 5% dos distritos | Gini 1 km / distrito |
|---|---|---|---|---|
| Furto (outros) | 41,6% | 43,8% | 17,6% | 0,71 / 0,37 |
| Roubo (outros) | 31,2% | 33,0% | 16,0% | 0,65 / 0,34 |
| Furto de veículo | 29,9% | 32,4% | 14,4% | 0,68 / 0,36 |
| Violência grave (homicídio, latrocínio, tentativa, sequestro) | 27,7% | 38,1% | 16,4% | 0,66 / 0,35 |
| Roubo de veículo | 21,6% | 26,8% | 14,6% | 0,60 / 0,40 |
| Lesão corporal dolosa | 20,4% | 22,6% | 11,6% | 0,58 / 0,26 |

**Leitura:**
- **Concentração em escala intermediária:** o furto em via pública é o tipo mais concentrado. Quase 42% dos BOs caem em 5% das células de 1 km. A "lei de concentração" de Weisburd (2015) foi formulada para segmentos de rua, muito menores. Aqui o padrão é só compatível com ela numa escala mais grossa, e não a testa.
- **A unidade decide o resultado (MAUP):** o Gini fica entre 0,58 e 0,71 na grade de 1 km (0,61 a 0,80 na de 500 m) e cai para 0,26–0,40 nos distritos, que misturam quarteirões muito diferentes.
- **Eventos raros exigem cautela:** na violência grave, a concentração sobe de 27,7% para 38,1% ao passar para 500 m, mas são só 2.890 BOs. Com tão poucos eventos, parte da concentração em unidades pequenas pode ser artefato de baixa densidade (Chalfin, Kaplan & Cuellar 2021, *JRCD*, DOI 10.1177/0022427820984213). Em Belo Horizonte, Ramos, Silva, Clarke & Prates (2021, *JQC* 37:419–443, DOI 10.1007/s10940-020-09474-6; resumo conferido, texto integral não lido) encontram concentração menor que a prevista pela lei e uma escala de melhor desempenho entre o segmento de rua e o bairro. Isso é um contraponto à ideia de que a menor unidade é sempre a melhor.

## 3. Mais Strava aparece junto de mais crime patrimonial, mas a centralidade explica a maior parte

A tabela mostra o Spearman entre densidade de BOs e Strava, com IC95 (bootstrap de 1.000 reamostragens de blocos de 5 km), em três versões:
- **bruto**;
- **descontando a distância ao Marco Zero**;
- **descontando também o log do número de segmentos encontrados na área.** Esse controle entra porque o máximo de tentativas/ano e o nº de segmentos de ciclismo têm ρ = 0,83, e os segmentos vieram de uma busca textual no site.

Grade de 1 km:

| Tipo | Modalidade | n | ρ bruto | ρ parcial: distância | ρ parcial: distância + nº de segmentos |
|---|---|---|---|---|---|
| Todos os crimes | ciclismo | 1.277 | +0,41 [+0,26; +0,53] | +0,06 [−0,06; +0,18] | −0,06 [−0,16; +0,03] |
| Todos os crimes | corrida | 934 | +0,33 [+0,19; +0,45] | +0,15 [+0,03; +0,27] | +0,11 [+0,01; +0,21] |
| Furto (outros) | ciclismo | 1.277 | +0,46 [+0,32; +0,57] | +0,11 [−0,01; +0,23] | −0,04 [−0,15; +0,05] |
| Furto (outros) | corrida | 934 | +0,37 [+0,23; +0,48] | +0,16 [+0,04; +0,28] | +0,10 [+0,00; +0,20] |
| Roubo (outros) | ciclismo | 1.277 | +0,33 [+0,18; +0,46] | +0,03 [−0,09; +0,14] | −0,04 [−0,13; +0,05] |
| Roubo (outros) | corrida | 934 | +0,25 [+0,10; +0,38] | +0,14 [+0,04; +0,26] | +0,11 [+0,01; +0,21] |
| Lesão corporal dolosa | ciclismo | 1.277 | +0,18 [+0,03; +0,33] | −0,14 [−0,24; −0,03] | −0,13 [−0,23; −0,05] |
| Lesão corporal dolosa | corrida | 934 | +0,10 [−0,06; +0,24] | −0,00 [−0,13; +0,12] | +0,16 [+0,07; +0,25] |
| Violência grave | ciclismo | 1.277 | +0,17 [+0,06; +0,28] | −0,03 [−0,12; +0,06] | −0,01 [−0,09; +0,06] |
| Violência grave | corrida | 934 | +0,02 [−0,09; +0,12] | +0,00 [−0,10; +0,10] | +0,12 [+0,04; +0,20] |

**Sensibilidades (grade de 1 km, detalhes em `analises.md`, seção 3b):**
1. **Blocos de 10 km no bootstrap.** Os IC do resíduo da corrida (última coluna) passam a cruzar zero: todos os crimes [−0,01; +0,23], roubo [−0,01; +0,25], furto [−0,02; +0,23]. Os de lesão × ciclismo continuam negativos [−0,25; −0,01], assim como os de lesão × corrida, que continuam positivos [+0,06; +0,24].
2. **Células com um único segmento da modalidade.** Aqui o máximo é o próprio segmento, então não há efeito de quantidade de segmentos.
   - Ciclismo (71 células): ρ parcial por distância de +0,06 a +0,08, com IC largo cruzando zero.
   - Corrida (119 células): +0,25 a +0,27 (IC de +0,05 a +0,40) para crime, roubo e furto.
3. **O nº de segmentos também se associa ao crime.** Descontada a distância, o ρ entre o nº de segmentos e o crime vai de +0,07 a +0,19 (furto × ciclismo +0,19).

**Leitura:**
1. **A associação bruta é real, mas é sobretudo estrutura urbana.** Crime patrimonial e Strava crescem juntos (ρ de +0,25 a +0,46, IC longe de zero). Strava e crime registrado se concentram no centro expandido, onde há comércio, transporte, empregos e até 8 vezes mais viagens que moradores (Pesquisa OD 2023). É coerente com a ideia de **geradores de crime** (Brantingham & Brantingham 1995), e não evidência de que corredores ou ciclistas atraiam crime.
2. **No ciclismo, a associação cai a zero com a distância ao centro.** O furto vai de +0,46 a +0,11, com IC tocando zero.
   - O controle adicional pelo nº de segmentos leva o ρ a −0,04, mas **não separa uso de esforço de descoberta**: o nº de segmentos encontrados mede ao mesmo tempo onde há mais ciclistas (mais gente criando segmentos) e onde a busca textual alcançou mais trajetos.
   - Controlá-lo remove parte do que se queria medir. A conclusão defensável é mais fraca: com estes dados não há associação entre ciclismo e crime que sobreviva à centralidade, e não dá para atribuir o resíduo a uso ou a amostragem.
3. **Na corrida há um resíduo positivo pequeno (ρ ≈ 0,10–0,15), mas frágil e inespecífico.**
   - Ele perde significância com blocos de 10 km.
   - Aparece igual para crime, roubo e furto. Para lesão e violência grave só surge depois do controle pelo nº de segmentos, variável colinear com a medida Strava, o que sugere um efeito de supressão estatística e não um sinal real.
   - Nas 119 células com um único segmento de corrida o resíduo é maior (+0,25), mas são células pouco numerosas e não representativas.
   - É compatível com um fator comum não controlado (renda, comércio, estações). **Não sustenta** o mecanismo "mais alvos para furto" nem os "olhos na rua".
4. **O sinal negativo de lesão dolosa × ciclismo vale na grade de 1 km, mas não é robusto à escala.** Na grade de 1 km, o ρ parcial é −0,14 e −0,13, com IC abaixo de zero mesmo com blocos de 10 km. Na grade de 500 m, com os dois controles, fica em −0,06 [−0,14; +0,01] e cruza zero. É compatível com "menos violência interpessoal onde há mais gente pedalando", mas também com renda e com a vedação de endereço, que retira cerca de metade da lesão dolosa do mapa de forma não aleatória.
5. **A escala muda até a direção.** Na violência grave com ciclismo, o ρ bruto é +0,17 na grade de 1 km e −0,17 nos distritos. Com 96 unidades heterogêneas e sem IC, os distritos ilustram o MAUP e **não** são usados como evidência.

## 4. O roubo é mais noturno onde há Strava e mais de madrugada onde não há

Roubo em via pública por faixa horária, com as células de 1 km agrupadas por tercil de Strava, cada modalidade separada:

| Ciclismo | Células | Madrugada (0–5h) | Manhã | Tarde | Noite (18–23h) |
|---|---|---|---|---|---|
| Sem segmento encontrado | 315 | 25,1% | 20,4% | 20,2% | 33,4% |
| Tercil baixo | 426 | 23,2% | 19,4% | 18,6% | 37,9% |
| Tercil médio | 425 | 18,2% | 20,1% | 20,6% | 40,4% |
| Tercil alto | 426 | 16,8% | 18,6% | 21,1% | 42,7% |

Diferenças na fatia da madrugada (IC95, blocos de 5 km):

| Contraste | Ciclismo | Corrida |
|---|---|---|
| Tercil alto − sem segmento | −8,4 p.p. [−11,8; −4,4] | −8,1 p.p. [−11,0; −5,4] |
| Tercil alto − tercil baixo | −6,5 p.p. [−9,4; −3,9] | −3,9 p.p. [−7,0; −1,5] |

**Leitura:** é o resultado mais robusto desta seção. O gradiente é monotônico, aparece nas duas modalidades e tem IC longe de zero. Ele reproduz, por outro caminho, o achado externo de que na periferia o roubo tem pico às 5h, ligado ao deslocamento para o trabalho, e no centro expandido entre 18h e 24h. O tercil de Strava funciona aqui como **marcador de centro × periferia**, não como medida de presença de atletas no horário, porque os contadores não têm hora. O gradiente se mantém no contraste mais conservador (tercil alto − tercil baixo, entre áreas que têm segmento). As corridas e pedaladas de antes do amanhecer (4h–6h) caem em parte nesta faixa, e mesmo assim as áreas de mais Strava têm a **menor** fatia de roubos de madrugada.

## 5. A tendência 2022→2025 não difere de forma clara entre áreas com mais e menos Strava

| Tipo (ciclismo) | Sem segmento | Tercil baixo | Tercil médio | Tercil alto | Alto − baixo [IC95] |
|---|---|---|---|---|---|
| Roubo (outros) | −41,4% | −38,0% | −28,7% | −29,5% | +8,5 p.p. [−0,9; +20,9] |
| Furto (outros) | +20,9% | +17,2% | +19,5% | +14,3% | −2,9 p.p. [−17,5; +22,6] |

Para corrida, alto − baixo: roubo −1,7 p.p. [−10,5; +13,0]; furto −6,3 p.p. [−20,2; +20,5].

**Leitura:**
1. **O padrão geral é claro.** O roubo em via pública caiu em todos os grupos e o furto subiu em todos.
2. **A diferença entre áreas de muito e pouco Strava não se distingue de zero.** Os intervalos incluem zero nas duas modalidades. Não é possível afirmar que o roubo caiu menos onde há mais Strava.
3. **Parte da alta do furto pode ser de classificação.** No município, o furto total subiu 6,1% (234.391 → 248.794 BOs), enquanto o furto **em via pública** subiu 14,5%, porque a fatia "Via Pública" passou de 66% para 71%. Parte dessa alta pode ser mudança no preenchimento do subtipo de local após a migração para o SPJ.
4. **A substituição roubo → furto de celular não pode ser testada.** O padrão é compatível com ela, mas esta base não traz a natureza "celular".

## 6. Onde crime e Strava discordam (descritivo, distritos, ciclismo)

| Situação | Distritos |
|---|---|
| Muito crime e pouco Strava | República, Liberdade, Cambuci, Capão Redondo, Ipiranga, Campo Limpo, São Mateus, Mooca, Cidade Ademar, Itaim Paulista, Vila Prudente, São Miguel |
| Pouco crime e muito Strava | Butantã, Alto de Pinheiros, Morumbi, Campo Grande, Vila Sônia, Freguesia do Ó, Vila Andrade, São Domingos, Jaguara, Pirituba, Casa Verde, Jardim São Luís |

**Leitura:**
- **Primeiro grupo:** junta o centro comercial (República, Liberdade, Cambuci), onde o Strava encontrado é baixo apesar do grande fluxo a pé, e a periferia sul e leste.
- **Segundo grupo:** reúne a zona oeste de renda alta, áreas com parques, o campus da USP e vias de treino.
- **Distritos escondem heterogeneidade:** Jardim São Luís aparece com pouco crime por km², mas está entre os de maior violência grave em número absoluto. O mapa bivariado do explorador mostra esses quadrantes célula a célula.

## Síntese para o artigo

1. **Associação sem identificação causal.** Mapear Strava e crime registrado juntos mostra, antes de tudo, a estrutura centro × periferia da cidade. Descontada a distância ao centro, a associação com o ciclismo cai para ρ ≈ +0,1 (IC tocando zero a 1 km; +0,12 [+0,03; +0,21] para furto a 500 m), ou seja, fica pequena.
   - **Corrida:** resta um resíduo pequeno (ρ ≈ 0,10–0,15). É frágil, porque perde significância com blocos de 10 km, e inespecífico, porque aparece igual em vários tipos de crime. Deve ser apresentado como **não conclusivo**.
   - **Controle pelo nº de segmentos:** mostra que uso e esforço de descoberta não se separam com esta coleta.
2. **A hipótese original não pôde ser testada.** O teste seria "mais atividade, menos crime violento e mais crime patrimonial". O único sinal na direção esperada é a relação negativa entre lesão dolosa e ciclismo na grade de 1 km. Ele se mantém a 500 m quando só a distância é controlada (−0,12 [−0,20; −0,04]), mas cruza zero com o controle adicional pelo nº de segmentos. Renda, vedação de endereço e seleção de rotas o explicam igualmente bem.
3. **O resultado mais sólido é temporal.** Onde há mais Strava, o roubo é mais noturno e menos de madrugada: −8 p.p. contra áreas sem segmento e −4 a −6,5 p.p. contra o tercil baixo, IC longe de zero nas duas modalidades. Isso marca a diferença centro × periferia no horário do crime e combina com a literatura sobre deslocamento para o trabalho.
4. **O processamento reproduz a estatística oficial.** Pelo critério da estatística oficial (data de registro), o roubo de jan–set 2025 e 2026 bate exatamente (74.887 e 63.401), e o furto e o estupro ficam a menos de 1%. Pela data do fato, critério do projeto, as contagens anuais de roubo e furto ficam entre 99,5% e 99,8% da tabela oficial e o homicídio em ~98%. Os períodos mais recentes ficam mais baixos (furto jan–set 2026: 0,97; estupro: 0,83), porque fatos recentes ainda não foram registrados. As diferenças maiores vistas pela data do fato, como o estupro de 2026, vêm do critério de data, não de erro (ver `research_notes/.../ssp_oficial_capital.md`).
5. **Os limites do dado também são resultado:**
   - crimes sexuais não têm coordenada;
   - falta coordenada em cerca de metade da lesão dolosa e em 24% a 42% da violência grave (homicídio, latrocínio, tentativa, sequestro);
   - o Strava não tem data nem hora das tentativas;
   - "sem segmento" significa "não encontrado".

   Por isso o estudo não testa risco individual nem precedência temporal.
6. **Próximos passos que mais acrescentam:**
   - controle por renda (Censo 2022) e por viagens atraídas (OD 2023);
   - distância a estações de metrô;
   - recorte das represas;
   - Gi* com correção FDR;
   - dados datados do Strava Metro (programa acadêmico).
