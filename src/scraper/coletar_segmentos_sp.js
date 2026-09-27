/* Execute no Console de uma aba autenticada em www.strava.com. */
(function () {
  "use strict";

  if (location.origin !== "https://www.strava.com") {
    throw new Error("Abra https://www.strava.com/segments/search antes de executar este script.");
  }
  if (window.stravaSegmentosSP?.running) {
    console.warn("A coleta já está em andamento nesta aba.");
    return;
  }

  const config = {
    keyword: "Sao Paulo",
    exactLocal: "São Paulo",
    sports: ["Run", "Ride"],
    delayMs: 2000,
    maxPagesPerSport: 10000,
  };
  const storageKey = "strava-segmentos-sao-paulo-busca-v1";
  const columns = ["id", "nome", "local", "esporte", "pagina", "url"];
  let cancelled = false;
  const normalize = (value) => String(value ?? "").normalize("NFC").replace(/\s+/g, " ").trim();
  const configId = JSON.stringify({
    keyword: config.keyword,
    exactLocal: config.exactLocal,
    sports: config.sports,
  });

  function readState() {
    const stored = localStorage.getItem(storageKey);
    if (!stored) return { configId, sportIndex: 0, page: 1, lastFingerprint: null, complete: false, segments: {} };
    const state = JSON.parse(stored);
    if (state.configId !== configId || !state.segments) {
      throw new Error("O progresso salvo pertence a outra pesquisa.");
    }
    return state;
  }
  const state = readState();
  const saveState = () => localStorage.setItem(storageKey, JSON.stringify(state));

  function searchUrl(sport, page) {
    const url = new URL("/segments/search", location.origin);
    url.search = new URLSearchParams({
      filter_type: sport,
      keywords: config.keyword,
      "max-cat": "5",
      "min-cat": "0",
      page: String(page),
      terrain: "all",
      utf8: "✓",
    }).toString();
    return url;
  }

  function idFromLink(link) {
    if (!link) return null;
    const match = new URL(link.getAttribute("href"), location.origin)
      .pathname.match(/^\/segments\/(\d+)(?:\/|$)/);
    return match ? Number(match[1]) : null;
  }

  function nextPageAvailable(document, currentPage) {
    const pagers = [...document.querySelectorAll(".pagination, nav[aria-label*='agination']")];
    if (!pagers.length) return null;
    let foundPageLink = false;
    for (const pager of pagers) {
      for (const link of pager.querySelectorAll("a[href]")) {
        const url = new URL(link.getAttribute("href"), location.origin);
        if (url.pathname !== "/segments/search") continue;
        const linkedPage = Number(url.searchParams.get("page"));
        if (Number.isInteger(linkedPage) && linkedPage > 0) foundPageLink = true;
        if (linkedPage === currentPage + 1) return true;
      }
    }
    if (foundPageLink) return false;
    for (const pager of pagers) {
      const current = pager.querySelector(".current");
      if (current && normalize(current.textContent) === String(currentPage)) return false;
    }
    return null;
  }

  function parseSearchPage(source, currentPage) {
    const document = new DOMParser().parseFromString(source, "text/html");
    for (const table of document.querySelectorAll("table")) {
      const rows = [...table.querySelectorAll("tr")];
      const headerPosition = rows.findIndex((row) =>
        [...row.children].some((cell) => normalize(cell.textContent).toLocaleLowerCase("pt-BR") === "local")
      );
      if (headerPosition === -1) continue;

      const headers = [...rows[headerPosition].children].map((cell) =>
        normalize(cell.textContent).toLocaleLowerCase("pt-BR")
      );
      const localColumn = headers.indexOf("local");
      const nameColumn = headers.indexOf("nome");
      const segments = [];
      for (const row of rows.slice(headerPosition + 1)) {
        const cells = [...row.children].filter((cell) => cell.tagName === "TD");
        if (cells.length <= localColumn) continue;
        const nameCell = nameColumn >= 0 ? cells[nameColumn] : row;
        const link = [...nameCell.querySelectorAll("a[href]")]
          .find((candidate) => idFromLink(candidate) !== null);
        if (!link) {
          throw new Error(`Página ${currentPage}: resultado sem link de segmento reconhecível.`);
        }
        segments.push({
          id: idFromLink(link),
          nome: normalize(link.textContent),
          local: normalize(cells[localColumn].textContent),
        });
      }
      return { segments, hasNext: nextPageAvailable(document, currentPage) };
    }
    const text = normalize(document.body?.textContent).toLocaleLowerCase("pt-BR");
    if (/nenhum segmento encontrado|no segments found|no results found/.test(text)) {
      return { segments: [], hasNext: false };
    }
    throw new Error(`Página ${currentPage}: tabela com a coluna Local não encontrada.`);
  }

  async function fetchSearchPage(sport, page) {
    const url = searchUrl(sport, page);
    const response = await fetch(url, {
      credentials: "same-origin",
      headers: { Accept: "text/html" },
      cache: "no-store",
    });
    if (!response.ok || new URL(response.url).pathname.includes("/login")) {
      throw new Error(`${sport}, página ${page}: HTTP ${response.status}. Confira se esta aba está conectada e se a pesquisa abre: ${url}`);
    }
    return parseSearchPage(await response.text(), page);
  }

  function csvCell(value) {
    let text = String(value ?? "");
    if (typeof value === "string" && /^[=+@-]/.test(text)) text = `'${text}`;
    return `"${text.replaceAll('"', '""')}"`;
  }

  function downloadCsv(complete = state.complete) {
    const rows = Object.values(state.segments).sort((a, b) => a.id - b.id);
    const content = "\ufeff" + [
      columns.join(","),
      ...rows.map((row) => columns.map((field) => csvCell(row[field])).join(",")),
    ].join("\r\n");
    const objectUrl = URL.createObjectURL(new Blob([content], { type: "text/csv;charset=utf-8" }));
    const anchor = document.createElement("a");
    anchor.href = objectUrl;
    anchor.download = complete ? "segmentos_sao_paulo.csv" : "segmentos_sao_paulo_parcial.csv";
    document.body.append(anchor);
    anchor.click();
    anchor.remove();
    setTimeout(() => URL.revokeObjectURL(objectUrl), 60000);
    console.info(`CSV ${complete ? "final" : "parcial"} baixado com ${rows.length} IDs únicos.`);
  }

  const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
  async function collect() {
    try {
      if (state.complete) {
        downloadCsv(true);
        return;
      }
      while (state.sportIndex < config.sports.length) {
        const sport = config.sports[state.sportIndex];
        if (state.page > config.maxPagesPerSport) {
          throw new Error(`Limite de páginas atingido em ${sport}; coleta não concluída.`);
        }
        if (cancelled) {
          console.warn("Coleta pausada. Execute o script novamente para retomar.");
          return;
        }

        const result = await fetchSearchPage(sport, state.page);
        const fingerprint = result.segments.map((segment) => segment.id).join(",");
        if (fingerprint && state.lastFingerprint === fingerprint) {
          throw new Error(`${sport}, página ${state.page}: IDs repetidos da página anterior.`);
        }

        let added = 0;
        for (const segment of result.segments) {
          if (segment.local !== config.exactLocal || state.segments[segment.id]) continue;
          state.segments[segment.id] = {
            ...segment,
            esporte: sport,
            pagina: state.page,
            url: `https://www.strava.com/segments/${segment.id}`,
          };
          added++;
        }
        console.info(`${sport} página ${state.page}: ${result.segments.length} resultados, ${added} IDs novos de São Paulo; total ${Object.keys(state.segments).length}.`);

        const finished = result.hasNext === false || (result.hasNext === null && result.segments.length < 25);
        if (finished) {
          state.sportIndex++;
          state.page = 1;
          state.lastFingerprint = null;
        } else {
          state.page++;
          state.lastFingerprint = fingerprint;
        }
        state.complete = state.sportIndex === config.sports.length;
        saveState();
        if (!state.complete) await sleep(config.delayMs);
      }
      downloadCsv(true);
    } catch (error) {
      console.error("A coleta parou sem concluir:", error);
      if (Object.keys(state.segments).length) downloadCsv(false);
      throw error;
    } finally {
      window.stravaSegmentosSP.running = false;
    }
  }

  window.stravaSegmentosSP = {
    running: true,
    pause: () => { cancelled = true; },
    downloadPartial: () => downloadCsv(false),
    done: null,
  };
  console.info("Iniciando busca automática. Mantenha esta aba aberta; progresso salvo a cada página.");
  window.stravaSegmentosSP.done = collect();
})();
