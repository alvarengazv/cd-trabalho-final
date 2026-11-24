# Avaliação independente (v3): reprodutibilidade, engenharia de dados e explorador web

Data: 23/11/2026. Avaliador: agente revisor independente, sem participação no desenvolvimento.
Bases de comparação: `docs/avaliacoes/avaliacao_reprodutibilidade_app.md` (nota 6,5) e `docs/avaliacoes/avaliacao_reprodutibilidade_app_v2.md` (nota 7,8).
Escopo: `README.md`, `pyproject.toml`, `.gitignore`, `scripts/{build_ssp_table,build_bo_table,build_explorer,analyze_explorer}.py`, `src/ingest/ssp_table.py`, `src/analysis/*.py`, `tests/test_data_pipeline.py`, `tests/test_analysis_stats_strava.py`, `src/viz/explorador/*` e a versão servida em `http://127.0.0.1:8770/` (`output/explorador`).

## Nota: 7,9 / 10

**Justificativa.** Esta rodada resolveu de fato três dos cinco problemas médios da v2:

- **R2 (carga de unidade):** há guarda em `tipFor`, `select` e `renderPanel` e um aviso "Carregando dados…". Testei no navegador: durante a carga de 500 m, o tooltip mostra "carregando…", `renderPanel()` não lança erro e `select(3)` é ignorado.
- **R3 (testes):** há 4 testes novos de dados com fixtures sintéticas (`build_table` com hash adulterado e vedação, `cube`, `locate`, `load_segments`). Agora são **65 testes passando**.
- **R4 (README):** a sequência de comandos está completa, inclui `analyze_explorer`, usa um `uv sync` com o extra `analysis` e corrige o período para 2022–2026.

A correção do principal problema de privacidade (**R1**, vazamento por subtração) **não funciona na prática**, e o texto "Como ler" passou a prometer uma proteção que a interface não entrega:

1. O arredondamento a múltiplos de 5 só vale para áreas com **menos de 100 BOs**. Das 474 células de 1 km vulneráveis pela composição (um único grupo de crime com 1–2 BOs e total ≥ 3), **407 (86%) têm ≥ 100 BOs** e continuam vazando dentro do próprio painel. Na grade de 500 m são 1.458 de 1.863.
2. Reproduzi no navegador: a célula 316_7405 (Anhanguera), em "Todos os crimes", via pública, 2022–2025, mostra KPI **289**, e as partes visíveis somam 129 + 78 + 41 + 18 + 14 + 8 = 288. Logo, "Violência grave: 1–2" = **1** (um homicídio, latrocínio, tentativa ou sequestro).
3. Mesmo nas áreas arredondadas, o **tooltip do mapa mostra a contagem exata** do mesmo recorte. A célula 313_7408 aparece no painel como "≈5" e no tooltip como "6 BOs". O ranking (medida "Contagem") e o tooltip da dispersão também mostram valores exatos. Combinando estados de filtro (tipo, ano, faixa), continuam recuperáveis 474 / 1.863 grupos e 175 / 1.048 anos de roubo de 1–2 BOs (1 km / 500 m).

A nota sobe pouco, porque três problemas médios foram resolvidos. Não chega a 8 por três motivos:

- R1 segue aberto e o texto de privacidade ficou mais enganoso que na v2;
- a minimização do CSV Strava (R5) não mudou;
- a proveniência continua incompleta: o audit de BOs existente não traz hashes e as chaves usam `\`.

Atenuante: a fonte SSP publica os microdados com coordenadas. O dano real do vazamento é limitado, e o defeito é sobretudo de **coerência entre promessa e implementação**.

O código ainda não foi commitado. Isso depende de autorização do usuário e **não** entrou como defeito. O conteúdo está pronto para versionar:

- `git status`: 4 arquivos `M`; o código novo está em `src/`, `scripts/`, `tests/` e `docs/`;
- `git check-ignore` confirma que `data/**` (`.gitignore:15`) e `output/explorador/` (`.gitignore:26`) ficam fora;
- em `data/`, só `README.md` e `.gitkeep` estão rastreados.

## Status dos problemas da v2

| ID | Problema | Status | Evidência |
|---|---|---|---|
| R1 | Supressão só primária; dedução por subtração | **Não resolvido** (correção ineficaz) | `app.js:356`: `roundPanel` só vale quando `count[sel] < 100 \|\| sum(selGroup) < 100`. Script próprio: 407 de 474 células de 1 km (1.458 de 1.863 a 500 m) vulneráveis ficam **fora** do arredondamento. No navegador, a célula 316_7405 dá 289 − 288 = 1 em violência grave. `app.js:226,231` (tooltip com `fmt.format(c)` exato), `:512` (dispersão) e `:542` (ranking) anulam o arredondamento: 313_7408 aparece como "≈5" no painel e "6 BOs" no tooltip. `app.js:579` afirma que o arredondamento serve "para que subtrações (total − partes) não revelem contagens pequenas". |
| R2 | Estado quebrado durante a carga de unidade | **Resolvido** (resta detalhe) | `app.js:223` (`tipFor` → "carregando…"), `:239` (`select` ignora), `:331` (`renderPanel` sai cedo), `:284` (hint "Carregando dados…"). Testado no navegador. Resta: `loadUnit` (`:42-53`) memoriza o resultado, e não a promessa, então mudar um filtro durante a carga de 500 m dispara um segundo `fetch` de cerca de 8 MB; o hint volta a "Clique numa área" (`:286`) antes da verificação de sequência (`:287`). |
| R3 | Testes dos módulos de dados e JS | **Majoritariamente resolvido** | `tests/test_data_pipeline.py`: `build_table` (hash divergente gera `ValueError`, vedação), `cube` (unidade desconhecida descartada), `locate` (conflito, fora do limite), `load_segments` (contagens impossíveis, recorte de 90%, HTTP ≠ 200, anualização). Faltam: teste do invariante de supressão (Python sobre o cubo ou `node --test`), `exposure_table`, `grid_exposure`/`polygon_exposure` reais e o caso "roubo de carga + furto". |
| R4 | README inconsistente | **Resolvido** | `README.md:41` (`--extra dev --extra analysis`), `:46` (`analyze_explorer` no bloco), `:57` (todos os extras), `:95` (2022–2026). Os scripts citados na tabela de insumos existem (`build_crime_grid`, `build_district_layer`, `collect_strava_segments --export-only`). Detalhe: rodar a linha 41 depois da 57 desinstala `playwright`/`pypdf` (`uv sync` exato). Não há menção de que o explorador exige internet (CDN e mapa Esri). |
| R5 | Dados de terceiros no CSV Strava | **Não resolvido** | `src/analysis/strava.py:31`: `pd.read_csv(csv_path)` sem `usecols`. Não existe CSV analítico minimizado. Nada disso chega aos JSON servidos. |
| R6 | Proveniência | **Parcial** | O código de `build_bo_table.py:38-41` agora grava `entradas_sha256`, mas o `ssp_bo_2022_2026.audit.json` existente (gerado em 23/11 às 23:47 UTC) **não tem** essa chave, porque o pipeline não foi rodado depois. `meta.json` tem as 6 entradas, com chaves `data\\interim\\...` (`build_explorer.py:267`; usar `as_posix()`). Seguem sem hash das saídas, `git rev-parse` e vínculo de `analises.json` ao `meta.json` (`parametros` só traz `bloco_m`, `n_boot` e `area_min_km2`). |
| R7 | Percentual na série mensal | **Resolvido** | `app.js:449`: o percentual é omitido quando `all` ou `mapped` está entre 1 e 2. Resta a posição da linha num eixo pequeno, em escala municipal, o que é irrelevante na prática. |
| R8 | Rótulos de modalidade | **Parcial** | O KPI da área diz a modalidade (`:369`). Continuam sem ela: o card municipal (`:363`), o título da legenda bivariada (`:318`) e "áreas sem segmento coletado" (`:522`). Também continua "≥ 0.25 km²" com ponto (`:489`, interpolação de `SCATTER_MIN_AREA` sem `fmt2`). |
| R9 | Furto de carga acima de lesão | **Resolvido por documentação** | `taxonomy.py:22` justifica a escolha ("roubo de carga é ~94% do grupo"). Ainda sem teste. |
| R10/B1 | `iter_records.last_sha256` global | Não resolvido | `ssp_table.py:72`. A contagem não é conferida contra o manifesto. Com hash divergente, o `.parquet.partial` fica no disco (`:80-97`). |
| B2 | `first()` contra o docstring | Não resolvido | `bo.py:5` contra `:31`. |
| B3 | Constantes temporais fixas | Não resolvido | `app.js:10`, `:377` (`y === 2026`), `:427` (`- 3`). |
| B4 | Distritos sem acento | Não resolvido | `build_explorer.py:199` (`.title()`). |
| B5 | `sys.argv` | Não resolvido | `build_explorer.py:286`. |
| B6 | CDN sem SRI; internet obrigatória | Não resolvido | `index.html:7,113-114`; o README não menciona a dependência de internet. |
| B7 | Acessibilidade | Parcial | Os chips têm `aria-pressed` (`app.js:266`). As abas não têm `aria-selected`, os botões de `role="radiogroup"` não têm `role="radio"` e as linhas do ranking não são focáveis. |
| B8 | Traçados sem legenda | Não resolvido | `app.js:194`. |
| B9 | Variável `n10` com 5% | Não resolvido | `app.js:364`. |
| B10 | `pyarrow>=17` sem teto | Não resolvido | `pyproject.toml:21`. |
| B11 | Nomes de segmentos na seção de privacidade | Não resolvido | `segmentos.json` tem os nomes, mostrados no tooltip dos traçados; "Como ler" não fala disso. |
| B12 | Lint | Parcial | `ruff check` dá 9 E501 e 1 I001. O I001 está em `tests/test_data_pipeline.py:3-13`: import duplicado de `scripts.build_explorer`, fora de ordem. |

## Comandos executados e resultados

| Comando | Resultado |
|---|---|
| `.venv\Scripts\python.exe -m pytest -q` | **65 passed in 12.88s** (eram 61 na v2). |
| `.venv\Scripts\python.exe -m scripts.analyze_explorer > saida.txt` (stdout em pasta temporária, stderr separado) | **exit 0**, cerca de 121 s, stderr vazio, 9.914 bytes. `saida.txt` é idêntico linha a linha ao `analises.md` gravado (`Compare-Object` = 0 diferenças). Roubo × corrida a 1 km: ρ = +0,25 [+0,10; +0,38], igual a `docs/analises_exploratorias.md:63`. Observação: o script regrava `output/explorador/data/analises.{json,md}`. |
| `.venv\Scripts\python.exe -m scripts.build_explorer --app-only` | exit 0. |
| `ruff check` (scripts, `src/analysis`, `ssp_table`, testes novos) | 10 erros: 9 E501 e 1 I001. |
| `git status --short`; `git check-ignore -v`; `git ls-files data` | 4 arquivos `M`, o código novo não rastreado e os dados e saídas ignorados. |
| Leitura de `meta.json` e do `.audit.json` | O `meta.json` tem `entradas_sha256` (6 entradas, chaves com `\`). O audit de BOs **não** tem `entradas_sha256`. |
| Script próprio de ataque por diferença (via pública, 2022–2025, todas as faixas) | **1 km:** 474 células com um único grupo de crime 1–2 recuperável (tooltip ou painel), 407 delas dentro do painel (≥ 100 BOs, sem arredondamento), 175 anos de roubo 1–2 recuperáveis pelo tooltip e 268 células arredondadas no painel com total exato no tooltip. **500 m:** 1.863, 1.458, 1.048 e 1.181. **Distritos:** 0 em todos os casos. Anos 1–2 no painel sem arredondamento: 0, porque o KPI e as barras usam a mesma regra. |
| Navegador embutido em `http://127.0.0.1:8770/` (servidor iniciado por mim) | Célula 316_7405, "Todos os crimes": KPI 289, partes 129/78/41/18/14/8 e "1–2" em violência grave, sem nota de arredondamento, ou seja, **vazamento exato = 1**. Célula 313_7408: painel "≈5", média "—", composição "1–2" ×4, mas o tooltip diz "6 BOs" e "9 BOs/km²/ano" com área 0,17 km². Troca para 500 m durante a carga: tooltip "carregando…", painel sem erro, `select` ignorado; ao final, `unit=500`, 6.482 áreas e `drawnUnit=500`. |

Não executei `export_ssp_json`, `build_ssp_table`, `build_bo_table` nem `build_explorer` completos, por instrução.

## Verificação dos itens pedidos

- **Supressão 1–2:** consistente em todos os elementos (`showN`/`isSmall`, eixo anual com teto mínimo de 10, QL omitido, dispersão sem 0–2).
- **Arredondamento a múltiplos de 5 abaixo de 100 BOs:** implementado no painel (`app.js:23-27`, `356-358`, `388-412`), mas não impede a recuperação: acima de 100 não há proteção, e abaixo de 100 o tooltip, o ranking e a dispersão expõem o total exato. Por subtração, sim, é possível recuperar contagens pequenas.
- **Guarda durante a carga:** funciona (ver R2).
- **QL:** o denominador está coerente (`app.js:94`). Para um tipo de crime, usa o total de crimes da área; para "Todos os crimes", trânsito e atividade policial, usa todos os BOs. O QL é omitido em áreas suprimidas e quando o denominador é < 20. A legenda e o "Como ler" descrevem isso corretamente.
- **Bivariado com zeros:** zero BO entra como "crime baixo" (`app.js:148`). Os tercis de crime são calculados só sobre áreas com crime > 0 (`:291-293`), então a classe baixa reúne os zeros e o terço inferior, e as classes deixam de ser tercis. A legenda (`:318-319`) não diz que zeros entram nem cita a modalidade. É um problema baixo.
- **Relação:** ρ com todas as áreas (inclusive 0–2), gráfico só com ≥ 3, nota explicativa e alerta de busca textual e de ρ ≈ 0,8. Está coerente com o Python.
- **Avisos:** a série mensal, o heatmap e a qualidade avisam quais filtros não se aplicam. A nota anual avisa sobre o arredondamento quando ele está ativo.
- **"Como ler":** é correto quanto a QL, Strava e hierarquia. A seção de privacidade (`app.js:579`) é **incorreta** quanto ao efeito do arredondamento.
- **README:** os insumos, a sequência de comandos (com `analyze_explorer`) e o `uv sync` com o extra `analysis` estão corretos.
- **Hashes:** estão no `meta.json`. No `build_bo_table`, só existem no código, porque o artefato atual é anterior à mudança.
- **Privacidade servida e `.gitignore`:** corretos. Os JSON não têm IDs de BO, coordenadas pontuais nem dados de atleta.
- **Testes novos:** são pertinentes e independentes de dados reais.

## Problemas remanescentes por gravidade

### Médios

**R1. Vazamento por subtração e promessa incorreta de proteção** (`src/viz/explorador/app.js:226,231,356,512,542,579`).

**Correção mínima e honesta:**
- remover de `app.js:579` a frase "para que subtrações (total − partes) não revelem contagens pequenas";
- declarar que a supressão é primária e que cruzar filtros ou subtrair partes pode revelar 1–2;
- mencionar que a fonte SSP já publica os pontos.

**Correção efetiva:**
- aplicar supressão secundária na unidade selecionada, independentemente do total: quando exatamente um componente visível (grupo ou ano) for 1–2, suprimir também o menor componente não suprimido, ou mostrar o KPI em faixa e arredondar;
- usar a mesma função (`panelN`) no tooltip do mapa, no ranking por contagem e no tooltip da dispersão, para que a área selecionada não mostre dois valores diferentes;
- acrescentar um teste Python que replique `compute` sobre o cubo e verifique o invariante "nenhuma contagem 1–2 é igual a total menos componentes exibidos".

**R5. Minimização do CSV Strava** (`src/analysis/strava.py:31`).
- Ler com `usecols` (as colunas usadas: `segment_id`, `http_status`, `api.name`, `api.activity_type`, `api.effort_count`, `api.athlete_count`, `api.created_at`, `api.map.polyline`, `collected_at_utc`).
- Gerar um CSV analítico sem `api.local_legend.*` e `api.athlete_segment_stats.*`, mantendo o bruto em `data/raw/strava`.

### Baixos

- **R6. Proveniência:**
  - regenerar `ssp_bo_2022_2026.audit.json` para gravar os hashes já previstos no código;
  - usar `path.relative_to(ROOT).as_posix()` (`build_bo_table.py:39`, `build_explorer.py:267`);
  - registrar em `analises.json` o `gerado_em_utc` e os `entradas_sha256` do `meta.json` lido;
  - gravar os hashes das saídas.
- **R2 residual:** memorizar a promessa em `loadUnit` (`app.js:42-53`) e mover a atualização do hint para depois da verificação de sequência (`:286-287`).
- **R3 residual:** testes do invariante de supressão, de `exposure_table` e do caso "carga + furto". Remover o `.parquet.partial` quando `build_table` falhar (`ssp_table.py:80-97`) e conferir a contagem contra o manifesto.
- **R8:** colocar a modalidade em `app.js:318,363,522` e usar `fmt2` em `:489`.
- **Bivariado:** dizer na legenda que zero BO conta como "crime baixo" e que os cortes são tercis das áreas com crime > 0 (`app.js:291-293,318-319`).
- **README:** dizer que o explorador precisa de internet (Leaflet e d3 via CDN, mapa Esri) e evitar que a linha 41 desfaça a 57 (indicar que uma substitui a outra).
- **Herdados sem mudança:** B1 (`ssp_table.py:72`), B2 (`bo.py:5` contra `:31`), B3 (`app.js:10,377,427`), B4 (`build_explorer.py:199`), B5 (`:286`), B6 (`index.html:7,113-114`), B7 (abas e ranking), B8 (`app.js:194`), B9 (`:364`), B10 (`pyproject.toml:21`), B11 (nomes de segmentos), B12 (10 erros de ruff; `tests/test_data_pipeline.py:3-13`).

## Pontos fortes

- **Uma única definição estatística entre interface e script.** O ρ da aba Relação coincide com `analyze_explorer` e com `docs/analises_exploratorias.md` (roubo × corrida a 1 km = +0,25 nos três). `analyze_explorer` roda em console cp1252 sem erro e produz Markdown idêntico ao gravado.
- **Robustez da interface:** troca de unidade com token de sequência, guarda completa durante a carga e aviso "Carregando dados…".
- **Testes de dados com fixtures sintéticas** que exercitam as falhas relevantes: hash adulterado, conflito de BO, fora do limite, contagem impossível e recorte de 90%. São 65 testes passando.
- **README reproduzível:** tabela de insumos com caminho e script de origem, sequência completa com `analyze_explorer` e ambiente com os extras corretos.
- **Supressão primária consistente** em todos os elementos, QL com denominador coerente e omitido em áreas suprimidas, dispersão que mantém zeros no ρ e informa quantas áreas não desenha.
- **Escrita atômica do Parquet** (`.partial` e `replace`) com conferência do SHA-256 contra o manifesto de extração.
- **Higiene de versionamento:** dados e saídas fora do Git e código organizado em `src/`, `scripts/` e `tests/`. Está pronto para o commit, quando o usuário autorizar.

## Limitações desta avaliação

- Não regenerei a cadeia longa (`export_ssp_json`, `build_ssp_table`, `build_bo_table`, `build_explorer` completo). Avaliei essas etapas pelo código, pelos testes e pelos artefatos existentes. Por isso, os hashes no audit de BOs foram verificados só no código.
- O teste no navegador foi feito no painel embutido, com acionamento por JavaScript (`state`, `refresh`, `select`, clique programático), sem leitor de tela nem dispositivo móvel. O servidor em 8770 não estava ativo e eu o iniciei com `python -m http.server`.
- A medição do vazamento usou script próprio sobre os JSON locais, num único recorte (via pública, 2022–2025, todas as faixas). Outros recortes tendem a aumentar os números.
- Rodar `analyze_explorer` regravou `output/explorador/data/analises.{json,md}`, arquivos ignorados pelo Git. Não tenho a versão anterior para comparar byte a byte nesta rodada. A comparação foi entre o stdout e o arquivo gravado e com `docs/analises_exploratorias.md`.
- Não avaliei a validade substantiva das conclusões, papel do revisor de método.
