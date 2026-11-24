# Terceira avaliação independente — método estatístico e geográfico (v3)

Data: 23/11/2026. Objeto: `docs/revisao_metodologica.md`, `docs/analises_exploratorias.md` (seções 3 e 4 reescritas), seção 3b de `output/explorador/data/analises.md`, `src/analysis/*.py`, `scripts/{analyze_explorer,build_explorer}.py`, a lógica de cálculo de `src/viz/explorador/app.js` (`compute`, QL, bivariado, `renderScatter`) e `research_notes/Crime e mobilidade ativa em São Paulo/ssp_oficial_capital.md`. Referências: avaliações anteriores, com nota 7,0 (`avaliacao_metodo.md`) e 8,3 (`avaliacao_metodo_v2.md`).

Não editei nenhum arquivo avaliado. As verificações usaram `.venv\Scripts\python.exe` e scripts temporários fora do repositório. `analyze_explorer` foi executado e regravou `analises.json`/`analises.md`. Antes disso, fiz cópias de segurança: os arquivos novos são **byte a byte idênticos** aos anteriores.

## Nota: 8,7 / 10

**Justificativa.** As três críticas centrais da v2 foram tratadas no corpo do texto.
- **N1:** o controle pelo nº de segmentos agora é lido como "não separa uso de esforço de descoberta" (`analises_exploratorias.md:79-80`). A sensibilidade de células com um único segmento foi implementada.
- **N2:** o resíduo da corrida virou "frágil e inespecífico", "não conclusivo". O texto reconhece a possível supressão estatística e relata os IC com blocos de 10 km.
- **N3:** a frase "as conclusões são as mesmas a 500 m" saiu, e o enfraquecimento de lesão × ciclismo a 500 m está descrito corretamente em `:86`.

Também foram corrigidos:
- a faixa de Gini;
- o Moran na revisão;
- o bivariado com zeros;
- o denominador do QL;
- o número de reamostragens (1.000);
- o contraste alto − baixo na seção 4.

A validação contra a estatística oficial é um acréscimo forte e, nos números centrais, correto: reproduzi exatamente 74.887 e 63.401 para roubo jan–set pela data de registro.

A nota não chega a 9 por três motivos.
1. **A síntese e os títulos ainda dizem mais que as tabelas.** Três frases da síntese, que é o texto que vai para o artigo, são inexatas:
   - "a associação com o ciclismo vai a zero": o ρ parcial é +0,11, e a 500 m é +0,12 [+0,03; +0,21];
   - lesão × ciclismo "some na grade de 500 m": só com os dois controles; só com a distância continua −0,12 [−0,20; −0,04];
   - "entre 98% e 99,8%" da tabela oficial: pela data do fato, o furto jan–set 2026 fica em 0,97 e o estupro em 0,83.

   O título da seção 3 ainda atribui o resultado a "amostragem", o que contradiz a correção de N1.
2. **Há uma inconsistência nova entre documentos.** `revisao_metodologica.md:60` diz que o projeto fica "2–3% abaixo" da SSP no roubo. A nota de validação mostra 0,5%.
3. **Itens baratos seguem pendentes desde a v1/v2:**
   - anualização apresentada como "o fator que importa";
   - distância pelo centro do quadrado;
   - KPI de concentração sem filtro de área;
   - quadrantes "todos os crimes" sem dizer que o furto é 49% do total;
   - nenhum gráfico *binned*;
   - estratificação por anel na seção 4 não reportada. Ela mostra que o gradiente da madrugada desaparece no anel central.

Nenhum desses problemas muda a conclusão principal, que é prudente e está correta. São de redação e de consistência. Mas o usuário pediu um trabalho "bem fundamentado", e frases de síntese mais fortes que os IC são exatamente o tipo de falha que uma banca encontra.

## Status dos problemas da v2

| # | Problema (v2) | Status | Evidência |
|---|---|---|---|
| N1 | Controle por nº de segmentos lido como remoção de artefato de amostragem | **Resolvido no corpo, resíduo no título** | `analises_exploratorias.md:79-80` ("não separa uso de esforço de descoberta… remove parte do que se queria medir"); `revisao_metodologica.md:24,44`; sensibilidade "1 segmento" e ρ(nº seg., crime) em `analyze_explorer.py:211-246` e `analises.md` 3b. Falta corrigir o título `:47` ("centralidade **e amostragem** explicam quase tudo"). |
| N2 | Resíduo da corrida tratado como achado | **Resolvido** | `:81-85` e `:139` falam em "frágil", "inespecífico", "supressão estatística", "não conclusivo"; IC de 10 km em `:70`. Conferi: com 10 km, o ρ parcial só pela distância (furto × corrida) também cruza zero, [−0,00; +0,27]. |
| N3 | "As mesmas a 500 m" | **Parcialmente** | A frase saiu, e `:86` está correto. Mas a síntese `:141` diz "some na grade de 500 m", o que só vale com os dois controles. A 500 m, só com a distância, o ρ é −0,12 [−0,20; −0,04], e com blocos de 10 km é [−0,20; −0,02] (V5). Furto × ciclismo a 500 m (+0,12 [+0,03; +0,21]) contradiz "vai a zero" (`:78`, `:138`). |
| N4 | Seção 4 com só o contraste extremo; "treinos matinais" | **Parcialmente** | O contraste alto − baixo foi acrescentado (`:105`) e confere. A menção a treinos virou "corridas e pedaladas de antes do amanhecer (4h–6h)… e mesmo assim" (`:107`), que ainda sugere um mecanismo de horário que os contadores sem hora não medem. A estratificação por anel não foi reportada (V6). |
| N5 | Inconsistências da revisão | **Parcialmente** | Moran atualizado (`revisao_metodologica.md:23`, 0,62–0,87) e tabela reordenada. A frase sobre IDs de atletas continua duplicada (`:68`). **Inconsistência nova:** `:60`, "2–3% abaixo das da SSP para roubo" (ver R2). |
| N6 | Denominador do QL inclui não crimes | **Resolvido** | `app.js:94`: um tipo de crime usa `allCrime`; "Todos os crimes" e os grupos fora do total usam `allBO`. Declarado em `:323`, `:570` e em `revisao_metodologica.md:26`. |
| N7 | 400 reamostragens; bloco sem justificativa | **Resolvido (quase todo)** | `N_BOOT = 1000` (`analyze_explorer.py:41`); IC de 10 km por linha em 3b. A justificativa está em `analises_exploratorias.md:12`: mais de 50 blocos, conferido com 81 (ciclismo) e 63 (corrida) blocos de 5 km, e 32/25 de 10 km. Falta citar o Moran dos resíduos (0,59 na v2), que é o argumento mais direto. |
| N8 | Anualização como "o fator que importa" | **Não resolvido** | `revisao_metodologica.md:42` não mudou. Não diz que a anualização quase não reordena as células (ρ ≈ 0,98 entre anualizado e bruto, v2). Também não discute que `max(anos, 1)` e o `created_at` não dizem quando as tentativas ocorreram. |
| N9 | Itens baratos | **Parcialmente** | M2 (Gini): **resolvido**, `:44` traz 0,61–0,80 a 500 m. M5 (zeros no bivariado): **resolvido**, `app.js:147-148` pinta zero BO como "crime baixo". M3 (centroide do quadrado): **não**, `analyze_explorer.py:63`. M7 (gráfico *binned*/elasticidade): **não**. I6 (quadrantes sem o peso de 49% do furto): **não**, `analises_exploratorias.md:124-134`; conferi 0,490 em V7. |
| N10 | Furto de carga acima de lesão | **Declarado** | O comentário em `taxonomy.py:22` justifica o grupo pelo peso do roubo de carga (~94%). O mapeamento `:49` continua. O impacto é desprezível. |

Itens antigos ainda parciais:
- **M4:** o KPI "5% das áreas" (`app.js:364-365`) usa todas as células, sem limiar de área, e nos distritos compara áreas desiguais.
- **M6:** a linha mensal e as cores do mapa de calor ainda codificam valores 1–2 em recortes raros; o risco é baixo.
- **I9:** concentração por distrito com contagem bruta (`analyze_explorer.py:128-129`).

Resumo: 3 resolvidos (N2, N6, N7), 1 declarado (N10), 5 parciais (N1, N3, N4, N5, N9) e 1 não resolvido (N8).

## Verificações executadas

| # | Verificação | Resultado |
|---|---|---|
| V0 | Reprodutibilidade | `python -m scripts.analyze_explorer` levou 1 min 55 s; `analises.json` e `analises.md` saíram idênticos às cópias (`cmp`). `pytest -q`: **65 passed** (8,5 s). |
| V1 | Consistência entre texto e saída | Todas as linhas da tabela de `analises_exploratorias.md:56-67`, da seção 3b (`:70-74`), da seção 4 (`:93-105`) e da seção 5 conferem com `analises.md`. Os valores de 1 km já tinham sido recalculados de forma independente na v2. |
| V2 | Tabela oficial: `data/raw/ssp_oficial/*.json` contra a nota | Os 13 indicadores × 6 colunas da nota (`ssp_oficial_capital.md:10-24`) conferem com os JSON, inclusive 98.358 = "TOTAL DE ROUBO – OUTROS (1)", que inclui carga e banco, e os 31 latrocínios de jan–jul/2024. |
| V3 | Teste do critério de data, recalculado de `ssp_linhas` (chaves únicas por natureza e mês de registro) | Roubo jan–set 2025/2026: **74.887 / 63.401, exato**. Ano completo de 2024/2025 também exato (112.914 / 96.638). Em 2022/2023 não é exato (139.986 contra 139.853; 130.315 contra 130.499; ±0,1%). Furto jan–set 2025: 188.907, confere; 2026: 177.929 contra 177.926 na nota (diferença de 3, irrelevante). Estupro: 2.191 / 2.436, confere. **A validação está correta.** |
| V4 | Razões pela data do fato (não mostradas na tabela da nota) | Furto jan–set 2026: 173.027 / 178.022 = **0,972**. Lesão 2026: 0,979. Estupro jan–set 2026: 2.051 / 2.458 = **0,83**. Homicídio e latrocínio de 2022 **não têm `data_registro`** no arquivo de 2022 (620 linhas nulas), então o teste por registro não se aplica a crimes violentos de 2022. |
| V5 | Lesão × ciclismo a 500 m, só distância, blocos de 10 km | −0,117 [−0,203; −0,016]: o sinal negativo **não some** a 500 m sem o controle de nº de segmentos. |
| V6 | Madrugada (roubo) por anel de distância à Sé, ciclismo | 0–8 km: baixo 13,7% (n = 7), médio 12,7%, alto 16,8%, **sem gradiente** (invertido). 8–15 km: sem segmento 25,8%, baixo 19,5%, alto 14,5%. 15+ km: 25,1 / 25,2 / 23,2 / 21,0%. Corrida: 0–8 km plano (14,1–16,6%), gradiente nos anéis externos. Medianas de distância: sem segmento 33,1 km, alto 10,8 km. O gradiente é, em boa parte, entre anéis, o que reforça a leitura "marcador de centro × periferia" (`:107`). |
| V7 | Peso do furto no "todos os crimes" (via pública, 2022–2025, áreas ≥ 0,25 km²) | 49,0% (I6). |
| V8 | Cobertura de coordenadas por grupo | Violência grave: 76,2% (2022) → 57,6% (2026), ou seja, falta 24–42%, como no texto. Lesão: 46–55%, "cerca de metade", confere. Violência sexual: 0%. |
| V9 | Células com um único segmento | Corrida: n = 119, mediana de 18,3 km da Sé (todas as células de corrida: 12,9 km). Ciclismo: n = 71, 24,6 km (todas: 15,9). O ρ de +0,25 da corrida vem de células **periféricas**, e não do centro expandido. O texto só diz "não representativas" (`:84`). |
| V10 | `app.js`: QL, bivariado e dispersão | QL com o denominador declarado e omitido em células suprimidas (`:94`, `:108`). O bivariado inclui zeros na linha de crime baixo (`:148`); os tercis `ct`/`st` (`:291-293`) são calculados só sobre células com crime > 0, então a classe baixa fica com mais de 1/3 das células e os cortes de Strava são condicionais a haver crime. Isso é aceitável, mas a legenda (`:319`) não avisa. `renderScatter` usa no ρ todas as áreas ≥ 0,25 km² com segmento, inclusive as de 0–2 BOs, e só desenha as com ≥ 3: é a mesma regra da análise. |

## Problemas remanescentes

### Média

**R1. A síntese e os títulos afirmam mais que os IC.**
- `analises_exploratorias.md:47`: "centralidade **e amostragem** explicam quase tudo". Contradiz `:79-80`.
  - Correção: "a centralidade explica a maior parte".
- `:78` e `:138`: "a associação com o ciclismo **cai/vai a zero**". O ρ parcial é +0,11 [−0,01; +0,23] a 1 km e +0,12 [+0,03; +0,21] a 500 m.
  - Correção: "cai de ~0,4 para ~0,1; a 1 km o IC inclui zero, a 500 m fica ligeiramente positivo".
- `:141`: lesão × ciclismo "**some** na grade de 500 m". Só some com os dois controles. Só com a distância é −0,12 [−0,20; −0,04], mesmo com blocos de 10 km (V5).
  - Correção: "a 500 m enfraquece e cruza zero quando se controla também o nº de segmentos".

**R2. A validação oficial é apresentada de forma seletiva e há números desatualizados.**
- `analises_exploratorias.md:143` e `ssp_oficial_capital.md:46` dizem "entre 98% e 99,8% … **em todos os indicadores**". Pela data do fato, o furto jan–set 2026 dá 0,97 (a própria nota cita "0,970" em `:62`, mas esse valor não está na tabela) e o estupro dá 0,83 (V4).
- `revisao_metodologica.md:60` ainda diz "2–3% abaixo das da SSP para roubo". A nota mostra 0,995–0,998 por fato e coincidência exata por registro.
- O teste por registro não se aplica a homicídio e latrocínio de 2022, que não têm `data_registro` (V4). A coincidência exata do roubo vale para 2024–2026, não para 2022–2023 (V3).
- Correção:
  - acrescentar à tabela as linhas por data do fato que faltam (furto 2026, lesão);
  - trocar "em todos os indicadores" por "nos anos completos e pela data de registro";
  - atualizar `revisao_metodologica.md:60`;
  - registrar a lacuna de `data_registro` em 2022.

### Baixa

**R3. Anualização (N8, pendente desde a v1).** `revisao_metodologica.md:42`.
- Correção: dizer que, no nível da célula, a anualização quase não muda a ordenação (ρ ≈ 0,98) e que ela corrige a idade, mas não data as tentativas.

**R4. Seção 4 sem estratificação por anel.** `analises_exploratorias.md:107`.
- Problema: dentro do anel de 0–8 km não há gradiente (V6).
- Correção: uma frase ou uma tabela de 3 linhas, e tirar o "e mesmo assim" sobre as atividades de 4h–6h. Os contadores não têm hora, então o argumento não se apoia nos dados.

**R5. Células de um segmento (corrida) sem caracterização.** `:84`.
- Correção: dizer que são periféricas (mediana de 18 km, V9). Isso enfraquece a explicação "efeito do nº de segmentos" para o resíduo da corrida e deveria ser dito, em vez de só "não representativas".

**R6. Pendências pequenas acumuladas.**
- I6: quadrantes "todos os crimes" sem o peso de 49% do furto (`:124-134`).
- M3: centro do quadrado (`analyze_explorer.py:63-64`).
- M4: KPI de 5% sem filtro de área (`app.js:364-365`).
- M7: falta o gráfico *binned*.
- Rótulo "violência letal" ainda usado em `revisao_metodologica.md:56` e `analises_exploratorias.md:146`; o grupo agora se chama "violência grave".
- Frase de IDs duplicada (`revisao_metodologica.md:68`).
- *Docstring* "(ciclismo)" desatualizada em `analyze_explorer.py:17`.
- Legenda do bivariado sem dizer que os tercis são condicionais a crime > 0 (`app.js:319`).
- Expressão "perde significância" (`:82`, `:139`) num texto que, corretamente, não usa valor-p. Melhor: "o IC passa a incluir zero".

## Pontos fortes

- **Reprodutibilidade exemplar.** A saída é determinística e idêntica byte a byte, há 65 testes passando e os números do texto conferem integralmente com a saída do script.
- **Validação contra a fonte oficial.** É bem desenhada: usa a API primária arquivada com hash e testa o critério de data, o que explica a divergência do estupro de forma convincente. Também reconhece que coincidência não é validação independente (`ssp_oficial_capital.md:48`). É raro em trabalhos de graduação.
- **Incerteza adequada e sensibilidades honestas.** Há bootstrap em blocos com 1.000 reamostragens, sensibilidade de 10 km reportada linha a linha, subconjunto de um segmento e associação própria do nº de segmentos. O corpo do texto agora interpreta o controle colinear corretamente (sobrecontrole, supressão).
- **Conclusão principal prudente e correta.** A associação bruta é estrutura urbana. Não há causalidade. A hipótese original é declarada não testável. O "resultado mais sólido" é lido como marcador centro × periferia, e não como efeito de atletas.
- **Interface coerente com a análise.** QL com denominador declarado, bivariado sem esconder zeros e ρ da aba Relação com o mesmo recorte da análise.
- **Simplicidade.** Spearman, ρ parcial, tercis, Gini, Moran e bootstrap em blocos: tudo explicável numa banca.

## Limitações desta avaliação

- Não reexecutei `build_explorer`, a extração nem a coleta. Avaliei os agregados e os parquets.
- A interface não foi aberta no navegador. O app foi avaliado pela leitura do código.
- Os cortes de anel (8 e 15 km) e a contagem por `data_registro` (chave única por natureza, sem hierarquia) são escolhas do avaliador. A diferença de 3 BOs no furto 2026 provavelmente vem disso.
- Não conferi o recálculo da v2 para a grade de 500 m de forma independente. Conferi só a consistência com `analises.md` e uma linha (V5).
