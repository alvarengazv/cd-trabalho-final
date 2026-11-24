# Avaliação independente (v2): reprodutibilidade, engenharia de dados e explorador web

Data: 23/11/2026. Avaliador: agente revisor independente, sem participação no desenvolvimento.
Base de comparação: `docs/avaliacoes/avaliacao_reprodutibilidade_app.md` (nota 6,5).
Escopo: `README.md`, `pyproject.toml`, `scripts/{build_ssp_table,build_bo_table,build_explorer,analyze_explorer}.py`, `src/ingest/ssp_table.py`, `src/analysis/*.py`, `tests/test_taxonomy.py`, `tests/test_analysis_stats_strava.py`, `src/viz/explorador/*` e a versão servida em `http://127.0.0.1:8770/` (`output/explorador`).

## Nota: 7,8 / 10

**Justificativa.** A rodada de correções resolveu os problemas mais graves da avaliação anterior. Verifiquei cada um no código, no navegador ou com script próprio:

- a supressão primária de 1–2 BOs agora vale em todos os elementos da interface: KPI, média anual, composição, barras anuais com eixo mínimo de 10, tooltips, QL, ranking, dispersão e mapa de calor;
- a "referência pré-calculada" divergente foi retirada;
- o ρ da aba Relação é **idêntico** ao de `analyze_explorer` (0,2493 para roubo × corrida a 1 km; 0,3254 para ciclismo; o mesmo vale para mais 10 combinações);
- a condição de corrida na troca de unidade foi eliminada;
- o QL tem agora denominador coerente;
- `analyze_explorer` funciona em console cp1252 e grava `analises.md`;
- o `meta.json` traz o SHA-256 das seis entradas;
- o README lista os insumos.

A nota não passa de 8 por quatro motivos:

1. **A supressão é só primária.** Na mesma tela, o KPI total menos as barras visíveis revela o valor exato de uma barra "1–2". Contei 474 células de 1 km e 1.863 de 500 m vulneráveis pela composição, e reproduzi o caso no navegador.
2. **Os erros transitórios durante a carga de uma unidade** quebram tooltip e painel, e não há indicador de carregamento.
3. **A cobertura de testes continua parcial** nos módulos de dados (`ssp_table`, `locate`, `load_segments`, `cube`) e na lógica JS.
4. **Restam pendências de documentação e proveniência:** o README tem dois `uv sync` incompatíveis; não há hashes de entrada em `build_bo_table` nem hashes de saída; o CSV Strava ainda retém dados de terceiros.

O código ainda não foi commitado. Isso depende de autorização do usuário e **não** entrou como defeito na nota. A organização está pronta para versionar: os arquivos novos estão em `src/` e `scripts/`, e o `.gitignore` cobre `data/**` e `output/explorador/`.

## Status dos problemas anteriores

| ID | Problema | Status | Evidência |
|---|---|---|---|
| A1 | Supressão vazava na interface | **Resolvido** (supressão primária) | `app.js:21-22` (`isSmall`/`showN`), `336` (média "—"), `366-370` (composição), `379-390` (eixo ≥ 10, altura 0, rótulo "1–2"), `212` (tooltip), `98` (QL omitido), `462` (dispersão). No navegador, célula 313_7408 com ano 2024: KPI "1–2", média "—", composição "1–2", barras "1–2", eixo 0–10. Resta o vazamento por diferença (ver R1). |
| A2 | Texto prometia supressão nos arquivos | **Resolvido** (opção a) | "Como ler" (`app.js:557`) e docstring (`build_explorer.py:8-11`) dizem que os arquivos guardam contagens exatas, ficam locais e não devem ser publicados. O cubo continua exato: 176.791 de 409.520 linhas com n = 1 a 500 m. |
| A3 | Referência pré-calculada inflava o ρ | **Resolvido** | A referência saiu de `build_explorer.py` e `app.js`. "Como ler" (`app.js:555`) remete a `docs/analises_exploratorias.md`. Os ρ da aba batem com `analises.json` em 12 combinações. |
| A4 | Código não versionado | **Pendente (autorização do usuário)** | `git status`: 4 arquivos `M` e todo o código novo `??`. Nenhum dado ou saída fica exposto (`git check-ignore`: `.gitignore:15` e `:26`). O commit da origem ainda não é gravado no `meta.json` (ver R6). |
| M1 | README não reconstrói do zero | **Parcial** | Há a tabela de insumos (`README.md:29-38`). Continuam: `uv sync` da linha 41 sem `scraper`/`reports` e da linha 56 **sem `analysis`**, que remove pandas/pyarrow e quebra `pytest` (`tests/test_taxonomy.py:1`); `analyze_explorer` fora do bloco de comandos (linhas 40-47); "XLSX originais de 2022–2025" na linha 94. |
| M2 | Sem hashes de entrada | **Parcial** | `build_explorer.py:266-276` grava o SHA-256 de 6 entradas. `build_bo_table.py:36-63` não registra o hash do Parquet de linhas, do limite nem dos distritos; não há hash das saídas (só tamanhos); `analises.json` não cita o `meta.json` de origem. |
| M3 | Condição de corrida na troca de unidade | **Resolvido** | `app.js:261-277` (`refreshSeq`, `drawnUnit`). Navegador com cache esvaziado: 500 m → distritos em 30 ms dá `unit=dist`, 96 feições, `view` 96; distritos → 500 m → 1 km dá 1.717/1.717. Ver R2 (estado intermediário). |
| M4 | Filtros que não se aplicam sem aviso | **Resolvido** | `index.html:84` (série mensal: "os filtros de ano e faixa horária não se aplicam aqui"); `app.js:439` (heatmap); `index.html:105` (qualidade: filtro de via). |
| M5 | Dispersão excluía 1–2 e mantinha zeros | **Resolvido** | `app.js:460-467`: o ρ usa todas as áreas; o gráfico desenha só ≥ 3; a nota informa "54 com 0–2 BOs entram no ρ mas não são desenhadas". |
| M6 | QL trivial ou mal definido | **Resolvido** | `app.js:80, 96-98`: denominador = todos os BOs mapeados (todos os grupos). "Todos os crimes" deixa de valer 1, e trânsito e atividade policial ficam contidos no denominador. |
| M7 | Hierarquia (carga/banco abaixo de furto) | **Parcial** | `taxonomy.py:16-31`: carga/banco passou para logo abaixo de roubo e acima de lesão; o rótulo de violência grave inclui sequestro. Furto de carga ficou acima de lesão dolosa, o que é discutível, e o grupo não foi separado. Não há teste para o caso. |
| M8 | `analyze_explorer` quebrava em cp1252 | **Resolvido** | `analyze_explorer.py:83` (`reconfigure`), `:322` (grava `analises.md`). Ver a execução abaixo. |
| M9 | Cobertura de testes | **Parcial** | Passou de 54 para 61 testes: Spearman, parcial, Gini, Moran, bootstrap, ida e volta da polilinha, exposição por máximo. Seguem sem teste: `ssp_table.build_table` (hash divergente), `bo.locate`, `strava.load_segments`, `build_explorer.cube`/`exposure_table` e toda a lógica JS de supressão e filtros. |
| M10 | CSV Strava com dados de terceiros | **Não resolvido** | O cabeçalho de `segmentos_busca_ampliada_api.csv` ainda tem `api.local_legend.athlete_id`, `profile`, `title` e `api.athlete_segment_stats.*`. Nada disso chega aos JSON servidos (verificado: nenhuma ocorrência de "athlete"). |
| B1 | `iter_records.last_sha256` como estado global | Não resolvido | `ssp_table.py:67-74`, sem conferência da contagem contra o manifesto. |
| B2 | `grouped.first()` contra o docstring | Não resolvido | `bo.py:32` contra a linha 5 do docstring ("da primeira linha"). |
| B3 | Constantes temporais fixas | Não resolvido | `app.js:10, 390, 405`; `analyze_explorer.py:38`. |
| B4 | Nomes de distrito sem acento | Não resolvido | `build_explorer.py:199`: "Sao Miguel", "Alto De Pinheiros", "Republica". |
| B5 | `sys.argv` em vez de `argparse` | Não resolvido | `build_explorer.py:286`. |
| B6 | CDN sem SRI e mapa de fundo online | Não resolvido | `index.html:7, 114-115`. |
| B7 | Acessibilidade | Não resolvido | Sem `aria-selected`, `role="radio"` nem `tabindex` no ranking. |
| B8 | Traçados sem legenda | Não resolvido | `app.js:181`. |
| B9 | Ranking bivariado e `n10` | Parcial | O texto do card está correto ("5%"), mas a variável ainda se chama `n10` (`app.js:342`). |
| B10 | `pyarrow>=17` sem teto | Não resolvido | `pyproject.toml:20`. |
| B11 | Nomes de segmentos na seção de privacidade | Não resolvido | Não há menção em "Como ler". |
| B12 | E501 | Parcial | Caiu de 9 para 7 (`ruff check`). |

## Comandos executados e resultados

| Comando | Resultado |
|---|---|
| `git status --short -uall`; `git check-ignore -v ...` | 4 arquivos modificados e o código novo não rastreado. `output/explorador/` (`.gitignore:26`) e `data/**` (`:15`) estão ignorados; `src/viz/explorador/app.js` não está ignorado (será versionável). |
| `.venv\Scripts\python.exe -m pytest -q` | **61 passed in 8.27s**. |
| `.venv\Scripts\python.exe -m scripts.analyze_explorer > out.txt 2> err.txt` (sem `PYTHONIOENCODING`; `sys.stdout.encoding` = cp1252) | **exit 0**, cerca de 30 s, stderr vazio, stdout UTF-8 correto ("Autocorrelação"). `analises.json` e `analises.md` saíram **byte a byte idênticos** aos anteriores (`cmp`), ou seja, o resultado é determinístico com `seed=7`. |
| `.venv\Scripts\python.exe -m scripts.build_explorer --app-only` | exit 0. `app.js` servido igual à fonte; `index.html` só muda o carimbo `?v=`. |
| `ruff check` nos arquivos do explorador | 7 erros E501; `ruff format --check`: tudo formatado. |
| Script próprio (scratchpad) que replica `renderScatter` sobre `celulas_{1000,500}.json` | ρ da app = ρ de `analises.json` nas 12 combinações testadas (roubo, todos os crimes e furto; 1 km e 500 m; ciclismo e corrida). ρ entre máximo de tentativas e nº de segmentos: 0,83 (ciclismo) e 0,82 (corrida), o que confirma o "ρ ≈ 0,8" do texto. |
| Script próprio de ataque por diferença | Via pública, 2022–2025: células com total ≥ 3 e **exatamente um** grupo de crime com 1–2 BOs (recuperável como total − demais): **474 (1 km), 1.863 (500 m)**, 0 em distritos. Pelos anos (total − demais anos visíveis), em roubo: 41 (1 km) e 303 (500 m); em violência grave: 55 (1 km) e 23 (distritos). |
| Navegador embutido em `http://127.0.0.1:8770/` | Carregamento sem erro. Célula suprimida: todos os elementos mostram "1–2" ou "—". Célula 5 (2022–2025): KPI "**5** BOs", barras "2022 **1–2** · 2024 **4**", logo 2022 = 1 (**vazamento por diferença confirmado**). Aba Relação: 934 áreas, ρ = 0,25 (corrida), 0,33 (ciclismo), 0,41 (todos os crimes × ciclismo), iguais ao Python; quadrantes 268/199/199/268. Troca rápida de unidade correta. Durante a carga de 500 m, `tipFor(0)` e `renderPanel()` lançam `TypeError: Cannot read properties of undefined (reading 'info')`, e os botões não ficam desabilitados. |

Não executei `export_ssp_json`, `build_ssp_table`, `build_bo_table` nem `build_explorer` completos, por instrução.

## Problemas remanescentes por gravidade

### Médios

**R1. A supressão é só primária e o valor exato sai por subtração dentro da mesma tela** (`app.js:332-355`).
- O KPI "BOs no recorte" mostra o total exato quando ele é ≥ 3. A composição e as barras anuais mostram os demais componentes exatos. Se só um componente é 1–2, ele é igual ao total menos os outros.
- Isso afeta 474 células de 1 km e 1.863 de 500 m (composição com "Todos os crimes") e dezenas de casos por ano, inclusive violência grave por distrito.
- O mesmo vale entre estados de filtro (com e sem uma faixa horária). O texto "suprimidos depois dos filtros (inclusive no QL e nas barras)" (`app.js:557`) promete mais do que entrega.
- **Correção:**
  - supressão secundária: quando exatamente um componente visível de uma unidade selecionada é 1–2, suprimir também o menor componente não suprimido ou arredondar o total ("≈ 5", em múltiplos de 5);
  - ou mostrar o total da unidade selecionada só em faixas;
  - no mínimo, dizer em "Como ler" que a supressão é primária e não impede a dedução por diferença.

**R2. Estado intermediário quebrado durante a carga de uma unidade** (`app.js:209-210`, `321-324`, `262-267`).
- Depois do clique, `state.unit` já aponta a unidade nova, mas `data.units[key]` só existe ao fim do `fetch`. Hover na grade antiga (`tipFor`) e troca de aba (`renderPanel` → `renderScope`) lançam `TypeError`.
- Um clique na grade antiga nesse intervalo chama `select(i)` com índice da unidade antiga e dispara um segundo `fetch` concorrente, porque `loadUnit` memoriza o resultado, não a promessa.
- Não há indicador de carregamento para os cerca de 8 MB da grade de 500 m.
- **Correção:**
  - memorizar a promessa em `loadUnit` (`data.units[key] ??= (async () => …)()`);
  - em `tipFor`, `renderScope` e `select`, usar a unidade efetivamente desenhada (`drawnUnit`);
  - desabilitar os controles ou mostrar "carregando…" até o desenho.

**R3. A cobertura de testes dos módulos de dados e do JS continua insuficiente** (`tests/`).
- Faltam, com fixtures sintéticas:
  - `build_table` levantando erro com hash divergente;
  - `locate` (fora do limite, conflito, sem distrito);
  - `load_segments` (recorte de 90%, anualização, contagem inválida);
  - `cube` e `exposure_table`;
  - o invariante de supressão (teste Python sobre o cubo ou `node --test` com `compute`/`showN` extraídos para um módulo).
- O caso "roubo de carga + furto" também não tem teste.

**R4. O README é inconsistente para reconstruir** (`README.md:41, 56, 40-47, 94`).
- O `uv sync` exato da linha 56 remove o extra `analysis`; quem segue "Ambiente e reconstrução" e roda `pytest` recebe `ModuleNotFoundError: pandas`, porque dois arquivos de teste importam pandas.
- O da linha 41 remove `scraper` e `reports`.
- `scripts.analyze_explorer`, que gera os números de `docs/analises_exploratorias.md`, não aparece na sequência de comandos.
- A linha 94 ainda diz "XLSX originais de 2022–2025".
- **Correção:** um único `uv sync --frozen --all-extras` (ou a lista completa), acrescentar `-m scripts.analyze_explorer` ao bloco e corrigir para 2022–2026.

**R5. Minimização de dados pessoais de terceiros** (`data/processed/strava/segmentos_busca_ampliada_api.csv`; `src/analysis/strava.py:31`).
- O CSV analítico retém o Local Legend (ID, nome, foto) e as estatísticas do dono do token. É o problema M10, sem mudança.
- **Correção:** derivar um CSV analítico só com as colunas usadas (`usecols` em `load_segments`) e manter o bruto em `data/raw/strava`.

### Baixos

- **R6. Proveniência incompleta** (`build_bo_table.py:36-63`; `build_explorer.py:266-277`).
  - A auditoria de BOs não tem os hashes de entrada.
  - O `meta.json` não traz o hash das saídas nem `git rev-parse HEAD` / `git status --porcelain`, o que é possível depois do commit.
  - As chaves de `entradas_sha256` usam separador `\` do Windows; `Path.as_posix()` deixaria o arquivo portátil.
  - `analises.json` não registra o `gerado_em_utc` nem os hashes do `meta.json` de que derivou.
- **R7. A série mensal permite deduzir valores pequenos** (`app.js:427`). Quando "com coordenada" é 1–2 e o total é ≥ 3, o tooltip mostra "x% no mapa", e o valor sai de x% × total. Quando o próprio total é 1–2, o percentual (50% ou 100%) revela o número. A posição da linha num eixo pequeno também o revela. Ocorre em poucos meses (atividade policial em 2022, de 1 a 5 casos), em escala municipal. Correção: omitir o percentual quando algum termo é 1–2.
- **R8. Rótulos de modalidade ausentes:**
  - o card "dos BOs em áreas com segmento Strava" (`app.js:341`) e o título da legenda bivariada (`app.js:298`) não dizem se é ciclismo ou corrida;
  - "áreas sem segmento coletado" (`app.js:500`) é, na verdade, "sem segmento da modalidade";
  - "≥ 0.25 km²" sai com ponto decimal (`app.js:467`; usar `fmt2`).
- **R9. Hierarquia M7 residual** (`taxonomy.py:23-25`). Furto de carga fica acima de lesão dolosa por estar no mesmo grupo que roubo de carga. Separar `furto_carga` ou documentar a escolha.
- **R10. Baixos herdados sem mudança:**
  - B1 (`ssp_table.py:67-74`), B2 (`bo.py:32`), B3 (`app.js:10, 390, 405`), B4 (`build_explorer.py:199`), B5 (`build_explorer.py:286`);
  - B6 (CDN sem SRI e internet obrigatória, não citada no README do explorador), B7 (acessibilidade), B8 (`app.js:181`);
  - B10 (`pyproject.toml:20`), B11 (nomes de segmentos), B12 (7 E501).

## Pontos fortes

- **Uma única definição estatística.** A aba Relação e `analyze_explorer` usam o mesmo filtro (modalidade > 0, área ≥ 0,25 km², inclusive células com zero) e dão o mesmo ρ até a quarta casa. Os IC por bootstrap de blocos e o ρ parcial ficam no Python, e a interface diz isso.
- **Supressão primária consistente e honesta sobre os arquivos.** Todos os elementos usam `showN`/`isSmall`; o eixo anual com teto mínimo de 10 evita ler 1 ou 2 pela altura; o QL é omitido em áreas suprimidas; a dispersão não desenha 0–2, mas os inclui no ρ e informa a contagem.
- **Troca de unidade robusta** com token de sequência e verificação de `drawnUnit`.
- **Avisos explícitos** de filtros que não se aplicam (série mensal, heatmap, qualidade) e alertas metodológicos na aba Relação: a busca textual ("não encontrado" não é "não existe") e o ρ ≈ 0,8 entre o máximo e o nº de segmentos, conferido por mim (0,83 e 0,82).
- **Corrida e ciclismo nunca misturados** (`stravaValue`, traçados, dispersão, `analyze_explorer`).
- **Determinismo e portabilidade de console.** `analyze_explorer` roda em cp1252, grava JSON e Markdown e reproduz byte a byte.
- **Proveniência melhorada:** SHA-256 de todas as entradas do explorador no `meta.json`; o README tem tabela de insumos com caminho e script de origem.
- **Privacidade do que é servido:** nenhum ID de BO, coordenada pontual, ID de segmento ou de atleta nos JSON; `.gitignore` cobre `data/**` e `output/explorador/`.
- **Texto "Como ler" claro e correto em relação ao código:** a hierarquia listada é a de `taxonomy.GROUPS`; a definição de QL, a anualização do Strava, o peso 0,75 de 2026 e os limites causais estão explicados.

## Limitações desta avaliação

- Não regenerei a cadeia longa (`export_ssp_json`, `build_ssp_table`, `build_bo_table`, `build_explorer` completo). A reprodutibilidade dessas etapas foi avaliada pelo código e pelos artefatos existentes.
- O teste no navegador foi feito no painel embutido, com inspeção e acionamento por JavaScript (cliques simulados em botões e `select`), sem leitor de tela nem dispositivo móvel. A medição de vazamento por diferença usou script próprio sobre os JSON locais, e um caso foi reproduzido na interface.
- Não avaliei a validade substantiva das conclusões de `docs/analises_exploratorias.md`, papel do revisor de método. Conferi só a coerência numérica entre interface, script e documento: roubo × corrida a 1 km = +0,25 nos três.
- O commit no Git não foi feito porque depende de autorização do usuário, e não entrou como defeito de engenharia.
