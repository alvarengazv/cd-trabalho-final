# Avaliação independente: reprodutibilidade, engenharia de dados e explorador web

Data da avaliação: 23/11/2026. Avaliador: agente revisor independente, sem participação no desenvolvimento.
Escopo: README (seção "Explorador de dados"), `pyproject.toml`, `scripts/build_ssp_table.py`, `scripts/build_bo_table.py`, `scripts/build_explorer.py`, `scripts/analyze_explorer.py`, `src/ingest/ssp_table.py`, `src/analysis/*.py`, `tests/test_taxonomy.py`, `src/viz/explorador/{index.html,style.css,app.js}` e a versão servida em `output/explorador`.

## Nota: 6,5 / 10

**Justificativa.** O pipeline tem uma boa base. Ele separa as camadas raw → interim → processed → output, confere o SHA-256 das extrações JSON contra o manifesto, grava manifesto e auditoria com cada perda de BO e mantém dados e saídas derivadas fora do Git. As análises são determinísticas, e a aplicação é rica para análise exploratória. A nota fica abaixo de 7 por cinco problemas que um avaliador rigoroso não pode relevar:

1. **A supressão k<3 vaza na própria interface.** Verifiquei no navegador: com uma célula de 1 BO selecionada, o KPI mostra "1–2", mas "média por ano" mostra 1, e a composição e as barras anuais mostram os valores exatos. Nos JSON servidos, a supressão nem existe: são 176.791 linhas com n = 1 no cubo de 500 m.
2. **A "referência pré-calculada" da aba "Como ler" é enganosa.** O ρ de corrida = 0,51 inclui células sem segmento de corrida. Com os mesmos filtros, a aba Relação mostra 0,22 e o `analyze_explorer` mostra 0,25.
3. **Há uma condição de corrida reproduzida na troca de unidade.** O mapa de distritos passa a ser pintado com o estado da grade de 500 m.
4. **Todo o código do trabalho final ainda não está versionado.** Os arquivos aparecem como `??` no `git status`. O README também omite pré-requisitos necessários para reconstruir o explorador do zero (grades, distritos, limite municipal e a coleta Strava via API).
5. **A cobertura de testes do código novo é baixa.** Só taxonomia e `to_bo` têm testes; `ssp_table`, `locate`, `strava`, `build_explorer`, as estatísticas de `analyze_explorer` e toda a lógica JS de filtros e supressão estão sem teste.

## Comandos executados e resultados

| Comando | Resultado |
|---|---|
| `git status --short`; `git ls-files`; `git check-ignore -v ...` | Todo o código do explorador (`scripts/build_*`, `scripts/analyze_explorer.py`, `src/analysis/`, `src/ingest/ssp_table.py`, `src/viz/explorador/`, `tests/test_taxonomy.py`) está **não rastreado**. `output/explorador/` é ignorado por `.gitignore:26`; `data/**` é ignorado por `.gitignore:15`. Nenhum dado derivado aparece rastreado. |
| `.venv\Scripts\python.exe -m pytest -q` | **54 passed in 8.03s** (Python 3.12 do `.venv`). |
| `.venv\Scripts\python.exe -m scripts.analyze_explorer` (saída redirecionada, console cp1252) | **Falha**: `UnicodeEncodeError: 'charmap' codec can't encode character '≥'` em `print("\n".join(md))` (linha 243). O `analises.json` já estava gravado antes da falha. |
| `PYTHONIOENCODING=utf-8 ... -m scripts.analyze_explorer` | Executa em cerca de 4 s. O `analises.json` gerado é **byte a byte idêntico** ao anterior, ou seja, a análise é determinística. As tabelas batem com `docs/analises_exploratorias.md` (ex.: roubo 1 km corrida ρ +0,25; furto 1 km ciclismo +0,46). |
| `ruff check` nos arquivos novos | 9 erros, todos E501 (linhas longas), em `analyze_explorer.py`, `build_explorer.py:269` e `strava.py:100`. |
| Script próprio (scratchpad) que replica a lógica da aba Relação sobre `celulas_1000.json` | Roubo, via pública, 2022–2025, 1 km: ρ corrida na app = **0,221** (n = 914); sem excluir as suprimidas = 0,249 (n = 934); definição da referência do `meta.json` = **0,51**. Cubo de 500 m: 176.791 de 409.518 linhas com n = 1; violência letal, 3.737 de 3.935 linhas com n = 1. |
| `curl http://127.0.0.1:8770/` e navegador embutido | HTTP 200, sem erros no console. A versão servida difere da fonte só pelo carimbo `?v=` (`diff --strip-trailing-cr`). |
| Navegador: seleção de célula suprimida com o ano 2024 apenas | KPI "1–2 BOs no recorte", mas "**1** média por ano"; composição "Roubo de veículo 1, Roubo (outros) 1"; barras anuais com rótulos "1". **Vazamento confirmado.** |
| Navegador: cache esvaziado, clique em "Grade 500 m" e logo em "Distritos" | Estado final `state.unit = "dist"`, camada com 96 feições, mas `view.value.length = 6482` (grade de 500 m). **Condição de corrida confirmada.** |

Não executei `export_ssp_json`, `build_ssp_table`, `build_bo_table` nem `build_explorer` completos, por instrução.

## Problemas por gravidade

### Altos

**A1. A supressão de contagens 1–2 vaza na interface** (`src/viz/explorador/app.js:71-77, 329-330, 345-349`).
- `selGroup` e `selYear` acumulam contagens da unidade selecionada sem supressão, e são desenhados na composição (`barsH`) e nas barras anuais (`barsYear`) com o número exato.
- O KPI "média por ano" usa `total / ye` cru. Com um único ano selecionado, ele é igual ao total suprimido.
- **Correção:** criar uma função `suppress(n)` aplicada a todo valor exibido que venha de uma unidade espacial (KPIs, barras, tooltips, ranking). Para a unidade selecionada, mostrar "1–2" ou "<3" em cada barra.

**A2. A supressão existe só na tela; os dados servidos trazem as contagens exatas** (`scripts/build_explorer.py:50-66`, `celulas_500.json`, `distritos.json`).
- O cabeçalho do `app.js` e a aba "Como ler" dizem que "valores de 1–2 BOs são suprimidos". Isso vale para o desenho, não para os arquivos: qualquer pessoa com acesso ao `data/` vê, por exemplo, 1 homicídio numa célula de 500 m num dado ano e faixa horária.
- Combinar filtros também permite reconstruir valores pequenos por diferença: total menos uma faixa, ou QL × fração da cidade × total de crimes.
- O risco absoluto é moderado: a fonte SSP já publica coordenadas pontuais e a pasta é local e ignorada pelo Git. Mesmo assim, o texto promete mais do que entrega.
- **Correção:** (a) reescrever o texto como "supressão visual; os arquivos locais contêm contagens exatas e não devem ser redistribuídos"; ou (b) gerar uma versão publicável com cubo mais grosso (sem faixa horária na grade de 500 m, ou faixa só em 1 km/distrito) e supressão aplicada no Python às combinações expostas.

**A3. A "referência pré-calculada" usa definição diferente e infla o ρ de corrida** (`scripts/build_explorer.py:259-274`; exibida em `app.js:546`).
- `has = (np.maximum(ride, run) > 0) & (area > 0.5)` inclui no ρ de corrida as células com `run = 0`, só por terem ciclismo. Isso mede principalmente "tem ou não segmento de corrida".
- Resultado: 0,51 contra 0,22 na aba Relação e 0,25 no `analyze_explorer`, que filtra por modalidade com área ≥ 0,25 km². A aba diz "Use a aba Relação para outros recortes", e o usuário que reproduzir o recorte encontrará outro número.
- **Correção:** usar `ok = (sport > 0) & (area >= 0.25)` por modalidade, igual a `analyze_explorer.py:148`. O melhor é ler a referência de `analises.json`, para ter uma única definição.

**A4. O código do trabalho final não está sob controle de versão** (`git status`).
- Tudo o que gera o explorador e as análises aparece como `??`, e `README.md`, `pyproject.toml` e `uv.lock` estão modificados sem commit. Nenhum artefato registra a versão do código (commit) usada para gerar os agregados.
- **Correção:** fazer o commit e gravar `git rev-parse HEAD` (e `git status --porcelain`) em `meta.json`, nos manifestos e na auditoria.

### Médios

**M1. O README do explorador não permite reconstruir a partir de um clone** (`README.md:25-38`).
- Faltam como pré-requisitos:
  - `data/processed/grades_crimes/grade_{1000,500}m.geojson`, gerados por `scripts/build_crime_grid.py`;
  - `distritos.geojson`, gerado por `scripts/build_district_layer.py`;
  - o limite IBGE em `data/interim/geography/...`;
  - `data/processed/strava/segmentos_busca_ampliada_api.csv`, que exige `collect_strava_segments` com token e, a cerca de 1.000 leituras/dia, mais de 20 dias para cerca de 20 mil IDs.
- O README também fala em "XLSX originais de 2022–2025" (linha 83), mas o explorador usa 2026.
- `uv sync --frozen --extra dev --extra analysis` (linha 30) remove os extras `scraper` e `reports` instalados pela outra seção, porque o sync é exato.
- **Correção:** escrever uma lista ordenada de insumos, com o script que gera cada um e o tempo estimado, e um único `uv sync` com todos os extras.

**M2. Faltam hashes de entrada no `meta.json` do explorador e na auditoria de BOs** (`build_explorer.py:140-150`, `build_bo_table.py:70-92`).
- `build_ssp_table` confere os SHA-256 dos JSON (bom), mas `build_bo_table` não registra o hash do Parquet de linhas, do limite nem dos distritos.
- `build_explorer` não registra o hash do Parquet de BOs, do CSV Strava, das grades nem do limite. Grava apenas o tamanho dos arquivos de saída.
- **Correção:** criar um dicionário `entradas: {caminho: sha256}` e o hash de cada saída, reaproveitando o padrão de `ssp_table.iter_records`.

**M3. Condição de corrida na troca de unidade** (`app.js:260-271`, `154-166`).
- `refresh` captura `u` da unidade antiga e, depois do `await`, calcula `view` com ela, mas `drawGrid` carrega `state.unit` (a nova). A ordem de término decide qual estado vence.
- Reproduzido: distritos desenhados com o `view` da grade de 500 m. Cores, tooltips e ranking ficam errados até a próxima interação, e não há indicador de carregamento para os cerca de 8 MB da grade de 500 m.
- **Correção:** usar um token de geração (`const gen = ++refreshGen; ... if (gen !== refreshGen) return;`), calcular `view` com `data.units[state.unit]` depois de todos os `await` e desabilitar os botões ou mostrar "carregando" enquanto carrega.

**M4. Filtros que não se aplicam a um gráfico sem aviso** (`app.js:388-398`).
- A série mensal ignora o filtro de **faixa horária**, sem nenhum aviso; o heatmap avisa, corretamente. Ela também ignora o filtro de anos e a área selecionada (este último está dito: "município inteiro").
- **Correção:** aplicar `periodOk` exige incluir a faixa em `mensal.json`; se não for feito, escrever o aviso como no heatmap.

**M5. A dispersão exclui áreas com 1–2 BOs, mas mantém as áreas com zero** (`app.js:450-454`).
- Isso distorce o ρ (0,221 contra 0,249 sem a exclusão) e afasta a interface do `analyze_explorer`.
- Áreas com c = 0 entram no ρ e na contagem "N áreas", mas não aparecem no gráfico log (`pts.filter(p => p.c > 0)`), e isso não é avisado.
- **Correção:** calcular o ρ com todas as áreas e suprimir só o rótulo e o tooltip, ou dizer explicitamente que as áreas com 1–2 BOs foram excluídas. Informar quantas áreas com zero ficaram fora do desenho.

**M6. O quociente locacional é trivial ou mal definido em alguns grupos** (`app.js:93-95`).
- Com "Todos os crimes", o QL vale 1 em toda a parte: o mapa fica cinza, sem aviso.
- Para trânsito, atividade policial e culposos, o numerador não está contido no denominador (`allCrime` só soma grupos `crime: true`), então o valor não é um QL.
- **Correção:** desabilitar a camada QL ou mostrar um aviso nesses casos, ou usar como denominador o total de todos os grupos quando o grupo não é crime.

**M7. Hierarquia de gravidade discutível** (`src/analysis/taxonomy.py:16-31, 38`).
- `carga_banco`, que inclui **roubo** de carga e **roubo a banco**, fica abaixo de `furto`. Um BO com roubo a banco e furto é classificado como furto, o que contradiz a regra UCR citada no docstring (roubo > furto).
- "Extorsão mediante sequestro" entra em "Homicídio, latrocínio e tentativas" sem aparecer no rótulo.
- **Correção:** separar roubo de carga/banco (acima de lesão) de furto de carga (abaixo de furto de veículo), ajustar o rótulo e testar os dois casos.

**M8. `analyze_explorer` quebra em console Windows não UTF-8** (`scripts/analyze_explorer.py:243`).
- **Correção:** chamar `sys.stdout.reconfigure(encoding="utf-8")` ou gravar o Markdown em arquivo (`output/explorador/data/analises.md`). Gravar em arquivo também tornaria rastreável o texto colado em `docs/analises_exploratorias.md`.

**M9. Cobertura de testes insuficiente para o código novo** (`tests/test_taxonomy.py`).
- São 7 testes bons, mas não cobrem:
  - `ssp_table.build_table`: hash divergente levanta erro; esquema;
  - `bo.locate`: ponto fora do limite, conflito, sem distrito;
  - `strava.load_segments`: recorte de 90%, anualização, contagem inválida;
  - `grid_exposure`: máximo, não soma;
  - `build_explorer.cube`, `encode_polyline` (ida e volta com `decode_polyline`) e `exposure_table`;
  - `gini` e `partial_spearman`;
  - a lógica JS de supressão e filtros.
- **Correção:** testes com fixtures sintéticas pequenas; para o JS, extrair `compute` e `suppress` para um módulo testável (node --test) ou ao menos um teste Python que valide o invariante sobre o cubo.

**M10. Dados pessoais de terceiros retidos localmente sem minimização** (`data/processed/strava/segmentos_busca_ampliada_api.csv`).
- O CSV guarda `api.local_legend.athlete_id`, `athlete_id_str`, `title` e `profile` (o Local Legend de cada segmento, um terceiro) e `api.athlete_segment_stats.*` (PRs do dono do token).
- Nada disso chega ao explorador, verificado: `load_segments` usa apenas id, nome, modalidade, contagens, criação e polilinha, e não há "athlete" nos JSON servidos. Mesmo assim, a retenção contraria o princípio de minimização (LGPD art. 6º, III).
- **Correção:** derivar um CSV "analítico" sem essas colunas e restringir o bruto à pasta `data/raw/strava`, ou descartar as colunas na coleta.

### Baixos

- **B1.** `iter_records.last_sha256` usa um atributo de função como estado global (`src/ingest/ssp_table.py:167-176`). É frágil e não reentrante. O parser também depende de cada registro começar a linha com `{"id_linha"` e não confere a contagem de registros contra o manifesto da extração. Sugestão: uma classe ou um gerador que devolva `(registros, hash)` e uma asserção `n == manifesto["registros"]`, ou o campo equivalente.
- **B2.** `grouped.first()` em `src/analysis/bo.py:143` devolve o primeiro valor **não nulo** de cada coluna, não a "primeira linha" descrita no docstring (linha 116). Hora e período podem vir de linhas diferentes. Data e coordenada estão protegidas pela marca de conflito. Sugestão: `grouped.nth(0)` ou corrigir o docstring.
- **B3.** Constantes temporais estão fixas no JS e duplicam o `meta.json`: `YEAR_WEIGHT = {2026: 0.75}` (`app.js:10`), `last = anos*12 - 3` (`app.js:397`) e "(jan–set)" (`app.js:382`). `FULL_YEARS = [0,1,2,3]` também está fixo em `analyze_explorer.py:32`. Sugestão: derivar de `meta.ultimo_dia_2026` e `meta.anos`.
- **B4.** Nomes de distrito sem acento e com "De/Do" maiúsculo ("Republica", "Alto De Pinheiros", "Sao Mateus"), por causa do `.title()` em `build_explorer.py:193`. Para um leigo isso parece erro. Sugestão: tabela de nomes oficiais com acento, ou `.title()` corrigido para preposições.
- **B5.** O argumento `--app-only` é tratado com `sys.argv` e uma expressão condicional usada como comando (`build_explorer.py:281-284`). Sugestão: `argparse`.
- **B6.** Leaflet e d3 vêm de CDN sem `integrity` (SRI) e o mapa de fundo é da Esri: sem internet, a aplicação não funciona (`index.html:7, 115-116`). O README menciona a internet só para o piloto.
- **B7.** Acessibilidade:
  - `role="radiogroup"` com `<button>` sem `role="radio"` e `aria-checked` (`index.html:22, 29`);
  - abas sem `aria-selected`, `aria-controls` e navegação por setas (`index.html:64-70`);
  - linhas do ranking clicáveis só com mouse, sem `tabindex` nem tecla Enter (`app.js:510-515`);
  - polígonos em canvas (`preferCanvas`) inacessíveis por teclado;
  - SVGs sem `<title>` nem `role="img"`;
  - `#tooltip` com `role="status"` é atualizado a cada `pointermove`, o que pode inundar leitores de tela;
  - rótulos de 11 px.

  Os chips de ano e faixa têm `aria-pressed` (ponto positivo).
- **B8.** Os traçados Strava não têm legenda de cor e reutilizam cores da paleta bivariada e da sequencial Strava (`app.js:180`).
- **B9.** Com a camada bivariada ativa, o ranking mostra crime sem avisar (`app.js:503-506`). O card "dos BOs nos 5% de áreas" usa a variável `n10` (`app.js:336`), nome que sugere 10%.
- **B10.** `pyarrow>=17` sem limite superior, diferente da política de faixas do resto do `pyproject.toml`.
- **B11.** Os nomes de segmentos Strava exportados em `segmentos.json` são texto criado por usuários e podem conter nomes próprios. O risco é baixo porque são públicos no Strava, mas vale citar na seção de privacidade.
- **B12.** 9 violações E501 do próprio `ruff` configurado no projeto.

## Pontos fortes

- **Rastreabilidade da SSP:**
  - o manifesto da extração tem o SHA-256 do XLSX e da saída;
  - `build_table` verifica o hash do JSON antes de promover o arquivo `.partial`, uma escrita atômica;
  - `ssp_linhas_...manifest.json` traz linhas por arquivo e hashes;
  - `ssp_bo_...audit.json` contabiliza linhas sem chave, BOs com várias linhas ou naturezas, conflitos, status de coordenada, endereço vedado, BOs fora de distrito, cobertura por ano e por grupo, e disponibilidade de hora.
- **Validação defensiva:** `build_bo_table` aborta se aparecer uma natureza sem grupo definido (`build_bo_table.py:28-31`), o que impede a classificação silenciosa como "outros".
- **Decisões de método explícitas no código:** contagem única por BO pela hierarquia; trânsito e atividade policial fora do total de crimes; máximo, e não soma, de tentativas/ano por célula para não contar sobreposições; recorte municipal de 90% para segmentos; densidade por área recortada; peso 0,75 para 2026 parcial.
- **Determinismo:** `analyze_explorer` reproduz o `analises.json` byte a byte.
- **Privacidade do que é exportado:** apenas agregados por unidade, mês ou hora. Nenhum ID de BO, coordenada pontual ou ID de atleta nos JSON servidos (verificado). O `.gitignore` cobre `data/**` e `output/explorador/`.
- **Aplicação rica e cuidadosa para análise exploratória:**
  - três escalas (sensibilidade à MAUP);
  - quatro camadas: crime, Strava, bivariado 3×3 e QL;
  - filtros de tipo, local, medida, modalidade, ano e faixa;
  - série mensal com e sem coordenada, que mostra a perda de geocodificação;
  - hora × dia, dispersão log-log com ρ e quadrantes, ranking clicável, tabela de cobertura por tipo e ano, e uma aba "Como ler" que explica cada número e os limites causais;
  - sem valor-p, com justificativa (autocorrelação espacial);
  - `escapeHtml` aplicado a textos vindos dos dados.

## Limitações desta avaliação

- Não reexecutei a cadeia longa (`export_ssp_json`, `build_ssp_table`, `build_bo_table`, `build_explorer`). A reprodutibilidade dessas etapas foi avaliada pelo código, pelos manifestos e pelas auditorias existentes, não pela regeneração.
- Não verifiquei a correção da extração XLSX → JSON (`src/ingest/ssp.py`) nem de `build_crime_grid` e `build_district_layer`, fora do escopo pedido.
- O teste no navegador foi feito no painel embutido (cerca de 800 × 455 px), com inspeção por JavaScript; não houve teste com leitor de tela nem em dispositivo móvel real.
- Não avaliei a validade estatística das conclusões em `docs/analises_exploratorias.md`; esse é o papel do revisor de método. Os comentários M5–M7 se limitam à coerência entre código, interface e documentação.
