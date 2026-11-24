# Reavaliação independente — método estatístico e geográfico (v2)

Data: 23/11/2026. Objeto: `docs/revisao_metodologica.md`, `docs/analises_exploratorias.md`, `src/analysis/{taxonomy,bo,strava,stats}.py`, `scripts/{build_explorer,analyze_explorer}.py` e a lógica de cálculo de `src/viz/explorador/app.js` (`compute`, QL, `renderScatter`, supressão). Referência: avaliação anterior (`docs/avaliacoes/avaliacao_metodo.md`, nota 7,0).

Nenhum arquivo avaliado foi editado. As verificações próprias foram feitas com um script temporário fora do repositório (scratchpad), usando `.venv\Scripts\python.exe` com pandas, numpy, scipy e pyproj. Rodei `python -m scripts.analyze_explorer`, que levou 32 s e regravou `analises.json` e `analises.md`. Os dois saíram **byte a byte idênticos** às versões anteriores, conferido com `cmp` contra cópias de segurança.

## Nota: 8,3 / 10

**Justificativa.** A revisão atacou os pontos certos.
- Os quatro bugs da interface foram corrigidos.
- Corrida e ciclismo agora são sempre separados.
- Há incerteza ajustada pela autocorrelação: bootstrap em blocos espaciais, motivado por um I de Moran calculado no próprio trabalho.
- O confundidor "número de segmentos" é reconhecido e controlado.
- As interpretações que a avaliação anterior apontou como excessivas foram reescritas com honestidade: resíduo do furto, "a escala não muda a direção", tendência do roubo e uso do distrito como evidência.

Recalculei de forma independente todos os ρ e ρ parciais da tabela principal e eles conferem até a terceira casa decimal. O resultado central sobrevive a blocos de 3, 5 e 10 km e a um controle de centralidade policêntrico: a associação bruta existe e cai fortemente com o controle de centralidade.

A nota não chega a 9 por três razões.

1. **O controle pelo número de segmentos é lido como se medisse só "intensidade de amostragem".** Os dados não permitem essa leitura. O nº de segmentos também é um indicador de uso, ρ = 0,82 com a medida Strava. Controlá-lo produz efeitos de supressão, e a frase "o que parecia relação… era centralidade mais intensidade de amostragem" é forte demais.
2. **O resíduo da corrida (ρ ≈ +0,10) vai para a síntese como achado, mas é frágil.** O IC do furto começa em +0,00 e cruza zero com blocos de 10 km. Para os crimes violentos, ele só aparece depois do controle colinear.
3. **Restam imprecisões factuais e itens baratos não resolvidos.** São eles: "as conclusões são as mesmas a 500 m" (não são para lesão × ciclismo), o Gini "entre 0,58 e 0,73" (a violência grave a 500 m tem 0,80), Moran desatualizado na revisão, bivariado que ainda oculta zeros, centroide do quadrado e anualização sem qualificação.

Nada disso compromete a conclusão principal do trabalho, que já é prudente. São ajustes de redação e duas ou três sensibilidades.

## Status dos problemas da avaliação anterior

| # | Problema | Status | Evidência |
|---|---|---|---|
| B1 | ρ de referência errado na aba Método | **Resolvido** | O cálculo saiu de `build_explorer.py`, e `meta.json` não traz mais o campo. A aba Método (`app.js:555`) remete aos ICs de `analises_exploratorias.md`. |
| B2 | Supressão vaza no painel da célula selecionada | **Resolvido** | `barsH`/`barsYear` usam `showN` e `isSmall` (`app.js:366-368`, `:385-390`); a "média por ano" vira "—" (`:336`); o eixo do ano tem teto mínimo de 10 (`:379`). |
| B3 | QL permite recuperar contagens suprimidas | **Resolvido** | `app.js:98` omite o QL quando `status === "sup"`. |
| B4 | Aba Relação descarta células com 1–2 BOs | **Resolvido** | `app.js:458-465`: o ρ usa todas as áreas com segmento; só o desenho filtra ≥ 3. A regra é igual à da análise: área ≥ 0,25, via pública, 2022–2025. |
| C1 | Máximo de tentativas/ano ≈ nº de segmentos descobertos | **Parcialmente** | Há controle de log(nº seg.) (`analyze_explorer.py:164,169`), ressalva na revisão (`revisao_metodologica.md:42`), no app (`:467`, `:547`) e no texto ("sem segmento = não encontrado"). Falta a sensibilidade com km de traçado ponderado. A leitura do controle é excessiva (ver N1). |
| C2 | Corrida e ciclismo misturados nos tercis | **Resolvido** | `SPORT` separa as modalidades em todas as seções (`analyze_explorer.py:43-46,214`). `stravaValue` não tem mais "max" (`app.js:102-106`). Tercis e diferenças são reportados por modalidade. |
| C3 | Represas não recortadas, texto dizia que sim | **Resolvido (texto)** | `revisao_metodologica.md:34` agora diz que **não** foram recortadas e põe o recorte nas pendências (`:79`). A limitação continua nos dados. |
| C4 | Extorsão mediante sequestro em "violência letal" | **Resolvido (rótulo)** | O rótulo virou "Violência grave (homicídio, latrocínio, tentativa, sequestro)" (`taxonomy.py:17-18`). Conferido: 454 de 6.221 BOs do grupo (7%); tentativa de homicídio = 3.218 (52%). |
| C5 | Carga/banco abaixo de furto na hierarquia | **Resolvido** | `carga_banco` vem logo após `roubo` (`taxonomy.py:22-23`). O parquet é coerente com a nova hierarquia (V3). |
| I1 | "Resíduo do furto persistente" | **Resolvido** | `analises_exploratorias.md:68`: "No ciclismo, a associação desaparece com os controles", com IC. |
| I2 | "A escala muda a magnitude, não a direção" | **Resolvido** | `:71`: "A escala muda até a direção", com o exemplo da violência grave. |
| I3 | Distrito usado como evidência | **Resolvido** | `:71`: o distrito "**não** é usado como evidência"; ele aparece só como descritivo. |
| I4 | Tendência do roubo sem incerteza | **Resolvido** | Seção 5 com IC (`:94-101`): "não se distingue de zero". Os números conferem com `analises.json`. |
| I5 | Sem incerteza ajustada | **Resolvido** | `stats.block_bootstrap` com blocos de 5 km e 400 reamostragens; Moran na seção 1. Há testes em `tests/test_analysis_stats_strava.py`. Sensibilidade no tamanho do bloco: V2. |
| I6 | "Todos os crimes" ≈ furto | **Parcialmente** | A tabela 3 traz furto e roubo separados. Os quadrantes da seção 6 (`:105`) continuam com "todos os crimes" e não dizem que o furto é 49% desse total (conferido no recorte via pública mapeado de 2022–2025). |
| I7 | Seleção do "sem segmento" | **Parcialmente** | A ressalva existe (`:126`; revisão `:42`). Falta caracterizar o grupo: as células "sem segmento" de ciclismo ficam a 33 km medianos da Sé, contra 10,8 km do tercil alto (V5). |
| I8 | Anualização como "o fator que importa" | **Não resolvido** | `revisao_metodologica.md:40` mantém o texto. Não há qualificação (ρ de 0,977 entre anualizado e bruto) nem sensibilidade com segmentos de 3 anos ou mais. |
| I9 | Concentração por distrito com contagem bruta | **Parcialmente** | "Isso justifica a grade" saiu e entrou a leitura MAUP (`:44`). Continua a contagem bruta em distritos de área muito desigual (`analyze_explorer.py:125`). |
| M1 | `analises.md` não era gravado | **Resolvido** | `analyze_explorer.py:322`. |
| M2 | Faixa de Gini errada | **Não resolvido** | `analises_exploratorias.md:44` diz "0,58 e 0,73 na grade", mas a violência grave a 500 m tem Gini **0,798** (V7). |
| M3 | Distância pelo centro do quadrado, não da célula recortada | **Não resolvido** | `analyze_explorer.py:63-64`. O efeito é pequeno. |
| M4 | Limiares de área inconsistentes | **Parcialmente** | A análise e a dispersão usam 0,25. O mapa usa 0,05 (`app.js:7`), e o KPI "5% das áreas" (`app.js:342-343`) inclui todas as células e, nos distritos, compara contagens de áreas desiguais. |
| M5 | Bivariado oculta células com segmento e zero crime | **Não resolvido** | `app.js:136` (`!c`) e `:271`. Em violência grave, 1 km, ciclismo: 444 de 1.298 células com segmento somem do mapa. A legenda (`:299`) não avisa. |
| M6 | Supressão na série mensal e no mapa de calor | **Parcialmente** | Os *tooltips* agora suprimem (`:427`, `:448`). A linha da série mensal e as cores do mapa de calor ainda codificam valores 1–2 exatos em recortes raros; o risco é baixo. |
| M7 | Gráfico *binned* e elasticidade log–log | **Não resolvido** | Nenhum dos dois aparece nos documentos nem nos scripts. |
| M8 | Violência grave na grade de 500 m | **Parcialmente** | O texto adverte sobre eventos raros (`:45`), mas a tabela 500 m de violência grave ainda entra na conclusão "as mesmas" (`:64`). |

Resumo: 15 resolvidos, 8 parcialmente e 4 não resolvidos, num total de 27.

## Verificações executadas

| # | Verificação | Resultado |
|---|---|---|
| V0 | Reprodutibilidade | `analyze_explorer` roda em 32 s, com `analises.json` e `analises.md` idênticos aos versionados (semente fixa). `pytest -q`: **61 passed** (7,9 s). |
| V1 | Recálculo independente dos ρ e ρ parciais (1 km) com scipy `rankdata`/`pearsonr` e resíduos próprios | Os 30 valores (5 tipos × 2 modalidades × 3 versões) conferem até a 3ª casa com `analises.json` e com a tabela de `analises_exploratorias.md:53-62`. O n é 1.277 no ciclismo e 934 na corrida. |
| V2 | Bootstrap: blocos de 3, 5 e 10 km, 1.000 reamostragens, outra semente | Ver a tabela V2 abaixo. As conclusões do ciclismo e da lesão × ciclismo são estáveis. O resíduo de furto × corrida com nº de segmentos **cruza zero** com blocos de 5 km (outra semente) e de 10 km. |
| V3 | Hierarquia nova contra o parquet (2.254.139 BOs) | A recomputação de `main_group` a partir de `naturezas` não dá **nenhuma divergência**. São 10.299 BOs com várias naturezas. Casos-limite: "estupro + extorsão mediante sequestro" vai para violência grave (5 BOs); "furto + roubo de carga" vai para carga (2). |
| V4 | Separação corrida/ciclismo | `s = [nseg_ride, nseg_run, max_ride, max_run]` é usado corretamente nos índices (`analyze_explorer.py:43-46,58-59`; `app.js:105`). Nas células com as duas modalidades, ρ(ride, run) = 0,56: são medidas parecidas, mas não redundantes. Medianas: 3.918 (ciclismo) contra 1.361 (corrida). |
| V5 | Max × nº seg. × distância (1 km) | ρ(max, nseg) = 0,83 (ciclismo) e 0,82 (corrida). ρ(max, dist) = −0,55 e −0,47. ρ(nseg, dist) = −0,63 e −0,54. |
| V6 | O nº de segmentos é só amostragem? | ρ parcial (distância) entre **nº de segmentos** e crime: furto × ciclismo **+0,19**, crime × ciclismo +0,14. Em células com **um único segmento**, onde o máximo não tem "efeito de extremo", o ρ parcial (distância) é ciclismo +0,06 a +0,08 (n = 71) e **corrida +0,25 a +0,28** (n = 119, furto, roubo, crime). O nº de segmentos carrega sinal próprio, e a associação na corrida não some quando o efeito de extremo é eliminado por construção. |
| V7 | Controle policêntrico (Sé, Paulista, Faria Lima, Berrini; aproximado) | Ciclismo, furto: +0,09 (só distância) e −0,08 (+ nº seg.). Corrida, furto: +0,14 e +0,11. Lesão × ciclismo: −0,12 e −0,15. Os resultados qualitativos se mantêm. |
| V8 | Madrugada por tercil (roubo, 1 km) | Alto − sem segmento: ciclismo −8,4 p.p. [−12,2; −5,0], corrida −8,1 [−11,0; −5,3]. Conferem com o texto. **Alto − baixo**: ciclismo −6,5 [−9,2; −3,9], corrida −3,9 [−6,8; −1,3]. Ainda são robustos, mas menores. Por anéis de distância à Sé, no de 0–8 km não há gradiente (alto 16,8% contra baixo 13,7%, n baixo = 7); nos de 8–15 km e 15+ km o gradiente persiste. |
| V9 | Moran (log1p da densidade) | Crime 0,86 e ciclismo 0,62, conferem. Nos **resíduos** do ρ parcial (furto | dist, nseg), o Moran é 0,59 para o crime e 0,35 para o Strava. A dependência persiste depois dos controles, o que justifica o bootstrap em blocos. |
| V10 | Concentração e Gini | Os valores da tabela 2 conferem. Violência grave a 500 m: Gini 0,798, fora da faixa declarada (M2). |
| V11 | Tendências e quadrantes | Os números da seção 5 e as listas da seção 6 conferem com `analises.json`. Furto em via pública: 66,3% (2022) e 71,5% (2025), conferem. |
| V12 | Bivariado | Células com ciclismo e área ≥ 0,05 sem cor por zero crime: roubo 161/1.298, lesão 207, violência grave 444 (M5). |

**V2: IC 95% do ρ parcial por tamanho de bloco (1 km, 1.000 reamostragens, semente 123)**

| Tipo × modalidade | Controle | Blocos 3 km (n ≈ 150–200) | 5 km (63–81) | 10 km (25–32) |
|---|---|---|---|---|
| Furto × ciclismo | dist | [+0,01; +0,20] | [−0,01; +0,22] | [−0,05; +0,25] |
| Furto × ciclismo | dist + nseg | [−0,12; +0,04] | [−0,15; +0,06] | [−0,18; +0,08] |
| Furto × corrida | dist + nseg | [+0,01; +0,17] | [−0,00; +0,21] | [−0,02; +0,22] |
| Todos × corrida | dist + nseg | [+0,02; +0,18] | [+0,01; +0,21] | [−0,00; +0,23] |
| Lesão × ciclismo | dist + nseg | [−0,21; −0,05] | [−0,22; −0,04] | [−0,26; −0,02] |
| Lesão × corrida | dist + nseg | [+0,07; +0,24] | [+0,06; +0,25] | [+0,06; +0,25] |

## Problemas remanescentes por gravidade

### Média

**N1. O controle pelo nº de segmentos é interpretado como remoção de um artefato de amostragem.**
- Onde: `analises_exploratorias.md:68` ("O que parecia relação entre uso do Strava e crime era centralidade mais intensidade de amostragem") e `:119`.
- Problema: o nº de segmentos é ao mesmo tempo esforço de descoberta (busca textual) e indicador de uso, porque segmentos são criados onde se pedala e se corre. Controlá-lo remove junto parte do construto de interesse (sobrecontrole). V6 mostra que o nº de segmentos tem associação própria com o crime depois da distância (+0,19 no furto × ciclismo). Na corrida, em células de segmento único, o ρ parcial é +0,25 a +0,28.
- Correção: dizer que, com estes dados, **não é possível separar** uso de esforço de descoberta. O ρ parcial com nº de segmentos é um limite inferior pessimista, e não a "verdade" depois de tirar o artefato. Acrescentar a sensibilidade "só células com 1 segmento" (uma linha de código) e/ou a soma de km ponderada por uso, já calculada em `strava.py:386`.

**N2. O resíduo da corrida vai para a síntese como achado, mas é frágil e em parte efeito de supressão.**
- Onde: `analises_exploratorias.md:69` ("IC acima de zero") e `:119` ("resta um resíduo pequeno (ρ ≈ 0,1)").
- Problema 1: o IC do furto é [+0,00; +0,19], e não "acima de zero". Com blocos de 10 km, furto e todos os crimes cruzam zero (V2).
- Problema 2: em lesão (−0,00 → +0,16), violência grave (+0,00 → +0,12) e roubo de veículo (+0,12 → +0,16), o sinal positivo **só aparece ao acrescentar** um controle com ρ = 0,82 em relação ao próprio x. É o padrão típico de supressão ou colinearidade: o resíduo de x passa a medir "intensidade por segmento", outro construto. Atribuí-lo a "um fator comum não medido" é uma hipótese, e não uma inferência.
- Correção: chamar de "fraco e sensível ao tamanho do bloco e ao controle", relatar a sensibilidade de blocos e dizer que os sinais positivos dos crimes violentos aparecem só no modelo com o controle colinear. Tirar o "ρ ≈ 0,1 igual para todos os tipos" da síntese, ou qualificá-lo.

**N3. "As conclusões são as mesmas a 500 m" é inexato.**
- Onde: `analises_exploratorias.md:64`.
- Problema: a 500 m, lesão × ciclismo com os dois controles dá −0,06 [−0,14; +0,01], e o IC cruza zero. Isso enfraquece "o único sinal negativo consistente" (`:70`). No sentido oposto, furto × ciclismo só com a distância dá +0,12 [+0,03; +0,21] e não toca zero. A violência grave a 500 m tem poucos eventos (M8).
- Correção: trocar por "qualitativamente parecidas; a 500 m o sinal negativo de lesão × ciclismo enfraquece e cruza zero com os dois controles". Pôr a linha de 500 m de lesão na tabela principal.

### Baixa

**N4. Seção 4: o contraste escolhido é o mais extremo.**
- Onde: `analises_exploratorias.md:84-88`.
- Problema: "alto − sem segmento" compara o centro expandido com a periferia extrema, onde a busca encontrou menos (33 km medianos da Sé; só 9.601 roubos no grupo de ciclismo). "Alto − baixo" também é robusto, mas menor (−6,5 e −3,9 p.p.; V8). A frase "a madrugada, horário de treinos matinais" é imprecisa: a faixa é 0–5h, e treinos matinais caem sobretudo em 5–7h, isto é, na fronteira com "manhã". A frase sugere um mecanismo de guardiania que os dados não sustentam.
- Correção: reportar também alto − baixo e a estratificação por anel de distância, e tirar a menção a treinos.

**N5. Inconsistências na revisão metodológica.**
- Onde: `revisao_metodologica.md:20` e a ordem da tabela de decisões.
- Problema: "I de Moran de 0,65 a 0,79" são valores da avaliação anterior; a análise atual calcula 0,62 a 0,87. As linhas 15 e 16 da tabela ficam entre a 11 e a 12. `:66` repete duas vezes a frase sobre IDs de atletas da API.
- Correção: atualizar os números, reordenar e enxugar.

**N6. O denominador do QL inclui grupos que não são crime.**
- Onde: `app.js:80` e `:548`.
- Problema: o QL do roubo numa célula depende do volume local de sinistros de trânsito e de apreensões de drogas (atividade policial, muito concentrada em operações). O "perfil" fica contaminado por algo que o próprio trabalho diz medir outra coisa.
- Correção: usar só os grupos `crime` no denominador, ou declarar a escolha.

**N7. Bootstrap com 400 reamostragens e bloco sem justificativa.**
- Onde: `analyze_explorer.py:40-41`.
- Problema: com 400 reamostragens, cada cauda de 2,5% se apoia em cerca de 10 valores, e os limites oscilam cerca de 0,01–0,02 entre sementes (V2). O tamanho de 5 km não é justificado, por exemplo por um correlograma.
- Correção: usar 2.000 reamostragens (o custo é de minutos), relatar 3 e 10 km como sensibilidade e citar o Moran dos resíduos (0,59) como justificativa.

**N8. Anualização (I8 pendente).** O texto continua dizendo que é "o fator que importa" (`revisao_metodologica.md:40`), sem dizer que ela quase não reordena os postos.

**N9. Itens baratos pendentes.** M2 (faixa de Gini), M3 (centroide), M5 (zeros no bivariado), M7 (gráfico *binned*) e I6 (quadrantes com "todos os crimes" sem declarar o peso de 49% do furto).

**N10. Furto de carga fica acima de lesão dolosa na hierarquia.**
- Onde: `taxonomy.py:23,49`.
- Problema: é um furto, sem violência, acima de um crime violento. O impacto é desprezível (cerca de 1 BO), mas a regra declarada no comentário ("mais grave") não vale para esse caso.
- Correção: mover `FURTO DE CARGA` para `furto`, ou declarar a escolha.

## Pontos fortes

- **Correção numérica e reprodutibilidade.** Todos os números conferem com recálculo independente. O script é determinístico, há hashes das entradas em `meta.json`, e os 61 testes passam, inclusive os de Spearman parcial, Moran, bootstrap em blocos e "máximo, não soma".
- **Incerteza adequada ao problema.** O bootstrap em blocos espaciais é simples, explicável numa banca e motivado por um diagnóstico próprio (Moran). A conclusão principal, de que a associação bruta é sobretudo centralidade, é robusta a três tamanhos de bloco e a dois controles de centralidade.
- **Honestidade interpretativa muito melhor.** O documento agora diz quando um IC toca zero, reconhece a mudança de direção entre escalas (MAUP), não usa o distrito como evidência e lista explicações alternativas para o único sinal negativo (renda, vedação de endereço). A síntese não afirma causalidade e declara a hipótese original como "não testável".
- **Separação de construtos.** Corrida e ciclismo estão separados em todo o fluxo, há taxonomia explícita com hierarquia coerente (verificada nos 2,25 milhões de BOs) e trânsito e atividade policial ficam fora do total.
- **Interface coerente com a análise.** O ρ da aba Relação usa o mesmo recorte da análise. A supressão foi reforçada nos pontos apontados, e os avisos sobre "sem segmento" e nº de segmentos chegam ao usuário.
- **Simplicidade.** Spearman, ρ parcial, tercis, Gini e Moran: nada opaco, tudo explicável.

## Limitações desta avaliação

- Não reexecutei `build_explorer` nem a extração e a coleta. Avaliei os agregados gerados e o parquet.
- Os centros do controle policêntrico e os tamanhos de bloco alternativos são escolhas do avaliador.
- A interface não foi aberta no navegador. B1–B4 e M5 foram avaliados pela leitura do código e por recálculo em Python.
- A sensibilidade "células de um segmento" tem n pequeno no ciclismo (71) e serve como indício, não como estimativa.
- Não verifiquei na documentação do Strava se segmentos novos recebem atividades anteriores à criação (I8).
- A estratificação por anel de distância (V8) usa cortes arbitrários (8 e 15 km).
