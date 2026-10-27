/* Cole em uma Snippet de uma aba autenticada em www.strava.com/segments/search. */
(async function () {
  "use strict";
  if (location.origin !== "https://www.strava.com" || location.pathname !== "/segments/search")
    throw new Error("Abra a pesquisa de segmentos do Strava.");
  if (window.stravaSegmentosSP?.running) return console.warn("Já existe uma coleta em andamento.");

  // Fonte dos 96 distritos: Lei municipal 11.220/1992, art. 2.
  // https://legislacao.prefeitura.sp.gov.br/lei-11220-de-20-de-maio-de-1992/consolidado
  const districts = [
    "Água Rasa", "Alto de Pinheiros", "Anhanguera", "Aricanduva", "Arthur Alvim", "Barra Funda",
    "Bela Vista", "Belém", "Bom Retiro", "Brás", "Brasilândia", "Butantã", "Cachoeirinha", "Cambuci",
    "Campo Belo", "Campo Grande", "Campo Limpo", "Cangaíba", "Capão Redondo", "Carrão", "Casa Verde",
    "Cidade Ademar", "Cidade Dutra", "Cidade Líder", "Cidade Tiradentes", "Consolação", "Cursino",
    "Ermelino Matarazzo", "Freguesia do Ó", "Grajaú", "Guaianases", "Iguatemi", "Ipiranga", "Itaim Bibi",
    "Itaim Paulista", "Itaquera", "Jabaquara", "Jaçanã", "Jaguara", "Jaguaré", "Jaraguá", "Jardim Ângela",
    "Jardim Helena", "Jardim Paulista", "Jardim São Luís", "José Bonifácio", "Lajeado", "Lapa",
    "Liberdade", "Limão", "Mandaqui", "Marsilac", "Moema", "Moóca", "Morumbi", "Parelheiros", "Pari",
    "Parque do Carmo", "Pedreira", "Penha", "Perdizes", "Perus", "Pinheiros", "Pirituba", "Ponte Rasa",
    "Raposo Tavares", "República", "Rio Pequeno", "Sacomã", "Santa Cecília", "Santana", "Santo Amaro",
    "São Domingos", "São Lucas", "São Mateus", "São Miguel", "São Rafael", "Sapopemba", "Saúde", "Sé",
    "Socorro", "Tatuapé", "Tremembé", "Tucuruvi", "Vila Andrade", "Vila Curuçá", "Vila Formosa",
    "Vila Guilherme", "Vila Jacuí", "Vila Leopoldina", "Vila Maria", "Vila Mariana", "Vila Matilde",
    "Vila Medeiros", "Vila Prudente", "Vila Sônia",
  ];
  const normalize = (v) => String(v ?? "").normalize("NFC").replace(/\s+/g, " ").trim();
  function terrainOptions(doc) {
    const values = new Set(["all"]);
    for (const node of doc.querySelectorAll('select[name="terrain"] option, input[name="terrain"]'))
      if (node.value) values.add(node.value);
    for (const link of doc.querySelectorAll("a[href]")) {
      const url = new URL(link.getAttribute("href"), location.origin);
      if (url.origin === location.origin && url.pathname === "/segments/search" && url.searchParams.has("terrain"))
        values.add(url.searchParams.get("terrain"));
    }
    return [...values].filter(Boolean).sort();
  }
  const overrides = window.stravaSegmentosSPConfig || {};
  const config = {
    keywords: ["Sao Paulo", "São Paulo", ...districts, "Artur Alvim", "Mooca",
      "Centro Histórico de São Paulo", "Ibirapuera", "Paulista", "Parque do Povo",
      "Parque Villa-Lobos", "Cidade Universitária", "USP", "Anhangabaú",
      "Barão de Limeira", "São Bento", "Sé - Barão de Limeira", "São Bento - Sé",
      "Viaduto do Chá", "Anhangabaú Riders"],
    exactLocal: "São Paulo",
    sports: ["Run", "Ride"],
    delayMs: 2000,
    // Limite observado pelo usuário, não uma garantia documentada do Strava.
    maxPagesPerJob: 334,
    terrainValues: terrainOptions(document),
    ...overrides,
  };
  config.exactLocal = "São Paulo";
  config.keywords = [...new Set(config.keywords.map(normalize).filter(Boolean))];
  if (!config.keywords.length || !config.sports.length || config.sports.some((s) => !["Run", "Ride"].includes(s)))
    throw new Error("Configure palavras de busca e modalidades Run/Ride.");
  if (!Number.isInteger(config.maxPagesPerJob) || config.maxPagesPerJob < 1 ||
      !Number.isFinite(config.delayMs) || config.delayMs < 0) throw new Error("Limite ou pausa inválido.");
  config.terrainValues = [...new Set(["all", ...config.terrainValues])].filter(Boolean).sort();
  const configId = JSON.stringify(config);
  const storageKey = "strava-segmentos-sp-busca-ampliada-v4";
  let cancelled = false, state, database;
  const api = window.stravaSegmentosSP = { running: true };
  const columns = ["id", "nome", "local", "modalidade", "link"];
  const jobKey = (job) => JSON.stringify([job.keyword, job.sport, job.cat, job.terrain]);
  const initialJobs = config.keywords.flatMap((keyword) =>
    config.sports.map((sport) => ({ keyword, sport, cat: null, terrain: "all" })));

  function openDatabase() {
    return new Promise((resolve, reject) => {
      const request = indexedDB.open(storageKey, 1);
      request.onupgradeneeded = () => request.result.createObjectStore("state");
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
      request.onblocked = () => reject(new Error("Feche outras abas desta coleta para abrir o armazenamento."));
    });
  }
  function readState() {
    return new Promise((resolve, reject) => {
      const request = database.transaction("state").objectStore("state").get(configId);
      request.onsuccess = () => resolve(request.result || {
        configId, jobs: initialJobs, jobIndex: 0, page: 1, fingerprints: [],
        finished: false, segments: {}, limitedSearches: [], completedSearches: [],
      });
      request.onerror = () => reject(request.error);
    });
  }
  function saveState() {
    return new Promise((resolve, reject) => {
      const tx = database.transaction("state", "readwrite");
      tx.objectStore("state").put(state, configId);
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
      tx.onabort = () => reject(tx.error || new Error("Não foi possível salvar o progresso."));
    });
  }
  function searchUrl(job, page) {
    const url = new URL("/segments/search", location.origin);
    url.search = new URLSearchParams({
      filter_type: job.sport, keywords: job.keyword, "min-cat": String(job.cat ?? 0),
      "max-cat": String(job.cat ?? 5), terrain: job.terrain, page: String(page), utf8: "✓",
    }).toString();
    return url;
  }
  function idFromLink(link) {
    if (!link) return null;
    const url = new URL(link.getAttribute("href"), location.origin);
    const match = url.origin === location.origin && url.pathname.match(/^\/segments\/(\d+)(?:\/|$)/);
    return match && Number.isSafeInteger(Number(match[1])) && Number(match[1]) > 0 ? match[1] : null;
  }
  function nextPageAvailable(doc, page) {
    const pagers = [...doc.querySelectorAll(".pagination, nav[aria-label*='agination']")];
    if (!pagers.length) return null;
    let found = false;
    for (const pager of pagers) {
      for (const link of pager.querySelectorAll("a[href]")) {
        const url = new URL(link.getAttribute("href"), location.origin);
        if (url.origin !== location.origin || url.pathname !== "/segments/search") continue;
        const n = Number(url.searchParams.get("page"));
        if (Number.isInteger(n) && n > 0) found = true;
        if (n > page) return true;
      }
    }
    if (found || pagers.some((p) => normalize(p.querySelector(".current")?.textContent) === String(page))) return false;
    return null;
  }
  function parseSearchPage(source, page) {
    const doc = new DOMParser().parseFromString(source, "text/html");
    for (const table of doc.querySelectorAll("table")) {
      const rows = [...table.querySelectorAll("tr")];
      const header = rows.findIndex((row) =>
        [...row.children].some((cell) => ["local", "location"].includes(normalize(cell.textContent).toLowerCase())));
      if (header < 0) continue;
      const headers = [...rows[header].children].map((cell) => normalize(cell.textContent).toLowerCase());
      const localIndex = headers.findIndex((v) => ["local", "location"].includes(v));
      const nameIndex = headers.findIndex((v) => ["nome", "name"].includes(v));
      const segments = [];
      for (const row of rows.slice(header + 1)) {
        const cells = [...row.children].filter((cell) => cell.tagName === "TD");
        if (!cells.length) continue;
        const link = [...(cells[nameIndex] || row).querySelectorAll("a[href]")].find((v) => idFromLink(v));
        if (!link) {
          if (cells.length > localIndex && cells.length > 1)
            throw new Error("Resultado sem link de segmento na página " + page);
          continue;
        }
        segments.push({ id: idFromLink(link), nome: normalize(link.textContent),
          local: normalize(cells[localIndex]?.textContent) });
      }
      return { segments, hasNext: nextPageAvailable(doc, page) };
    }
    if (/nenhum segmento encontrado|no segments found|no results found/i.test(normalize(doc.body?.textContent)))
      return { segments: [], hasNext: false };
    throw new Error("Tabela de resultados não encontrada; confira o login e o layout.");
  }
  async function fetchSearchPage(job, page) {
    const response = await fetch(searchUrl(job, page), {
      credentials: "same-origin", headers: { Accept: "text/html" }, cache: "no-store",
    });
    if (!response.ok || new URL(response.url).pathname.includes("/login"))
      throw new Error("Pesquisa interrompida: HTTP " + response.status + ". Confira o login.");
    return parseSearchPage(await response.text(), page);
  }
  function csvCell(value) {
    let text = String(value ?? "");
    if (/^[=+@-]/.test(text)) text = "'" + text;
    return '"' + text.replaceAll('"', '""') + '"';
  }
  function downloadCsv() {
    const rows = Object.values(state.segments).sort((a, b) => Number(a.id) - Number(b.id));
    const content = "\ufeff" + [columns.join(","), ...rows.map((r) => columns.map((c) => csvCell(r[c])).join(","))].join("\r\n");
    const url = URL.createObjectURL(new Blob([content], { type: "text/csv;charset=utf-8" }));
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = state.finished ? "segmentos_sao_paulo_busca_ampliada.csv" : "segmentos_sao_paulo_busca_ampliada_parcial.csv";
    document.body.append(anchor); anchor.click(); anchor.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
    console.info("CSV: " + rows.length + " IDs únicos com Local exatamente São Paulo.");
  }
  function splitLimitedJob(job, reason) {
    state.limitedSearches.push({ ...job, page: state.page, reason });
    const children = job.cat === null
      ? [0, 1, 2, 3, 4, 5].map((cat) => ({ ...job, cat }))
      : job.terrain === "all"
        ? config.terrainValues.filter((v) => v !== "all").map((terrain) => ({ ...job, terrain }))
        : [];
    const keys = new Set(state.jobs.map(jobKey));
    for (const child of children) if (!keys.has(jobKey(child))) {
      state.jobs.push(child); keys.add(jobKey(child));
    }
    console.warn("Busca limitada:", job, reason, "Buscas adicionais:", children.length);
  }
  function advanceJob(job, limited) {
    if (!limited) state.completedSearches.push({ ...job, pages: state.page });
    state.jobIndex++; state.page = 1; state.fingerprints = [];
    state.finished = state.jobIndex === state.jobs.length;
  }
  const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
  function status() {
    return { totalIds: Object.keys(state.segments).length, buscasPercorridas: state.jobIndex,
      buscasPlanejadas: state.jobs.length, palavraAtual: state.jobs[state.jobIndex]?.keyword,
      pagina: state.page, buscasLimitadas: state.limitedSearches.length, planoFinalizado: state.finished };
  }
  api.pause = () => { cancelled = true; };
  api.downloadPartial = () => state ? downloadCsv() : console.warn("Aguarde a abertura do armazenamento.");
  api.status = () => state ? status() : { abrindoArmazenamento: true };
  api.limitedSearches = () => state ? structuredClone(state.limitedSearches) : [];
  api.importCsv = async (file) => {
    if (api.running) throw new Error("Pause e aguarde a coleta terminar antes de importar.");
    if (!(file instanceof File)) {
      const input = document.createElement("input"); input.type = "file"; input.accept = ".csv";
      input.addEventListener("change", () => {
        if (input.files[0]) api.importCsv(input.files[0]).catch(console.error);
      }, { once: true });
      input.click(); return;
    }
    const text = (await file.text()).replace(/^\ufeff/, "");
    const rows = []; let row = [], value = "", quoted = false;
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (c === '"') {
        if (quoted && text[i + 1] === '"') { value += '"'; i++; } else quoted = !quoted;
      } else if (!quoted && (c === "," || c === "\n" || c === "\r")) {
        row.push(value); value = "";
        if (c !== ",") { rows.push(row); row = []; if (c === "\r" && text[i + 1] === "\n") i++; }
      } else value += c;
    }
    if (quoted) throw new Error("CSV com aspas não fechadas.");
    if (value || row.length) { row.push(value); rows.push(row); }
    const headers = (rows.shift() || []).map(normalize);
    const idIndex = headers.indexOf("id");
    if (idIndex < 0) throw new Error("O CSV precisa da coluna id, separado por vírgulas.");
    let added = 0;
    // Valide tudo antes de alterar o estado.
    const records = rows.filter((r) => r.some((v) => v.trim())).map((r) => {
      const id = normalize(r[idIndex]);
      if (!/^\d+$/.test(id) || !Number.isSafeInteger(Number(id)) || Number(id) <= 0)
        throw new Error("ID inválido no CSV.");
      const get = (...names) => names.map((name) => r[headers.indexOf(name)]).find((v) => v) || "";
      return { id: String(Number(id)), nome: get("nome"), local: get("local"),
        modalidade: get("modalidade", "esporte"), link: "https://www.strava.com/segments/" + Number(id) };
    });
    for (const record of records) {
      if (normalize(record.local) !== config.exactLocal) continue;
      record.local = config.exactLocal;
      const old = state.segments[record.id];
      if (!old) { state.segments[record.id] = record; added++; }
      else for (const field of columns) if (!old[field]) old[field] = record[field];
    }
    await saveState(); console.info("CSV importado: " + added + " IDs novos; total " + Object.keys(state.segments).length);
  };
  async function collect() {
    api.running = true; cancelled = false;
    try {
      while (!state.finished) {
        if (cancelled) return console.info("Coleta pausada e salva.");
        const job = state.jobs[state.jobIndex];
        const result = await fetchSearchPage(job, state.page);
        const fingerprint = result.segments.map((s) => s.id).sort((a, b) => Number(a) - Number(b)).join(",");
        const repeated = fingerprint && state.fingerprints.includes(fingerprint);
        let added = 0;
        for (const segment of result.segments) {
          if (segment.local !== config.exactLocal) continue;
          const old = state.segments[segment.id];
          if (!old) {
            // A busca pode combinar Nome e Local; aceite somente Local exatamente São Paulo.
            state.segments[segment.id] = { ...segment, modalidade: job.sport,
              link: "https://www.strava.com/segments/" + segment.id };
            added++;
          } else {
            if (!old.nome) old.nome = segment.nome;
            if (!old.local) old.local = segment.local;
            if (!old.modalidade) old.modalidade = job.sport;
          }
        }
        const limited = repeated || (state.page >= config.maxPagesPerJob && result.segments.length > 0);
        const finished = result.hasNext === false || result.segments.length === 0 ||
          (result.hasNext === null && result.segments.length < 25);
        console.info(job.keyword, job.sport, "categoria", job.cat ?? "todas", job.terrain,
          "página", state.page, "novos", added, "total", Object.keys(state.segments).length);
        if (limited) {
          splitLimitedJob(job, repeated ? "página repetida" : "limite de páginas observado");
          advanceJob(job, true);
        } else if (finished) advanceJob(job, false);
        else { state.page++; if (fingerprint) state.fingerprints.push(fingerprint); }
        await saveState();
        if (!state.finished && !cancelled) await sleep(config.delayMs);
      }
      console.info("Plano de buscas finalizado. Isso não comprova todos os segmentos da cidade.", status());
      downloadCsv();
    } catch (error) {
      console.error("Coleta interrompida; retome após resolver o erro.", error);
      if (Object.keys(state.segments).length) downloadCsv();
      throw error;
    } finally { api.running = false; }
  }
  api.resume = () => {
    if (api.running) return api.done;
    if (!state) throw new Error("Armazenamento não disponível.");
    return api.done = collect();
  };
  try {
    database = await openDatabase(); state = await readState();
    console.info("Busca ampliada: " + config.keywords.length + " palavras; progresso em IndexedDB.", status());
    if (config.terrainValues.length === 1)
      console.warn("Filtros de terreno não encontrados nesta página. Abra a tela com os controles antes de iniciar.");
    api.done = collect(); await api.done;
  } catch (error) { api.running = false; throw error; }
})();
