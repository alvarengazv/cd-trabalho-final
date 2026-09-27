/* Execute como Snippet em uma aba autenticada de https://www.strava.com/.
 * A interface pede o CSV e a pasta data/ do projeto. Não lê/exporta cookies.
 * Respostas e rankings individuais permanecem na pasta escolhida. */
(() => {
  "use strict";

  function parseCsv(source) {
    const text = String(source).replace(/^\uFEFF/, "");
    const lines = [];
    let row = [], field = "", quoted = false, closedQuote = false;
    for (let i = 0; i < text.length; i++) {
      const char = text[i];
      if (quoted) {
        if (char === '"' && text[i + 1] === '"') { field += '"'; i++; }
        else if (char === '"') { quoted = false; closedQuote = true; }
        else field += char;
      } else if (char === '"' && !field && !closedQuote) {
        quoted = true;
      } else if (char === "," || char === "\n" || char === "\r") {
        row.push(field); field = ""; closedQuote = false;
        if (char !== ",") {
          if (row.some(x => x !== "")) lines.push(row);
          row = [];
          if (char === "\r" && text[i + 1] === "\n") i++;
        }
      } else if (closedQuote && (char === " " || char === "\t")) {
        // Espaço depois de aspas finais, antes da vírgula.
      } else if (closedQuote || char === '"') {
        throw new Error(`CSV inválido próximo ao caractere ${i + 1}`);
      } else {
        field += char;
      }
    }
    if (quoted) throw new Error("CSV terminou dentro de um campo entre aspas");
    if (field || row.length) { row.push(field); if (row.some(x => x !== "")) lines.push(row); }
    if (!lines.length) throw new Error("CSV vazio");
    const names = lines.shift().map(x => x.trim());
    if (!names.includes("id") || !names.includes("esporte")) {
      throw new Error("CSV precisa de id e esporte");
    }
    return lines.map((values, index) => {
      if (values.length !== names.length) throw new Error(`CSV linha ${index + 2}: colunas incompatíveis`);
      return Object.fromEntries(names.map((name, i) => [name, values[i]]));
    });
  }

  function selectRows(rows, allSports = false) {
    const unique = new Map();
    for (const source of rows) {
      const row = {...source, id: String(source.id ?? "").trim(), esporte: String(source.esporte ?? "").trim()};
      if (!/^[1-9]\d*$/.test(row.id) || !Number.isSafeInteger(Number(row.id))) {
        throw new Error(`ID inválido no CSV: ${row.id}`);
      }
      if (row.url) {
        const url = new URL(row.url);
        if (url.origin !== "https://www.strava.com" || url.pathname !== `/segments/${row.id}`) {
          throw new Error(`URL diverge do ID ${row.id}`);
        }
      }
      if (unique.has(row.id) && JSON.stringify(unique.get(row.id)) !== JSON.stringify(row)) {
        throw new Error(`ID ${row.id} tem linhas conflitantes`);
      }
      unique.set(row.id, row);
    }
    const selected = [...unique.values()].filter(row => allSports || ["Run", "TrailRun", "Walk", "Hike"].includes(row.esporte));
    if (!selected.length) throw new Error("Nenhum segmento selecionado");
    return {rows: selected, csvRows: rows.length, uniqueIds: unique.size,
            sports: Object.fromEntries([...new Set([...unique.values()].map(x => x.esporte))]
                    .map(sport => [sport, [...unique.values()].filter(x => x.esporte === sport).length]))};
  }

  function extractSegment(html, id) {
    const scripts = [...new DOMParser().parseFromString(html, "text/html").querySelectorAll("script")];
    const matches = [];
    function visit(value) {
      if (!value || typeof value !== "object") return;
      if (String(value.id ?? value._id ?? value.segmentId) === String(id) && value.metadata?.name) {
        if (value.segmentId != null && value.streams?.location != null) {
          matches.push({id: value.segmentId, metadata: value.metadata,
            measurements: value.measurements, location: value.streams.location,
            totalAthletes: value.totalAthletes, totalEfforts: value.totalEfforts,
            source_shape: "next_page_props"});
        } else {
          matches.push(value);
        }
      }
      for (const child of Object.values(value)) visit(child);
    }
    for (const script of scripts) {
      try { visit(JSON.parse(script.textContent)); } catch (error) {
        if (!(error instanceof SyntaxError)) throw error;
      }
    }
    const distinct = [...new Map(matches.map(x => [JSON.stringify(x), x])).values()];
    if (distinct.length !== 1) throw new Error(`Segmento ${id}: objeto JSON ambíguo/ausente (${distinct.length})`);
    return distinct[0];
  }

  function requestedFields(raw, id, allSports) {
    if (String(raw.id ?? raw._id) !== String(id)) throw new Error("ID do JSON diverge do CSV");
    const meta = raw.metadata, measures = raw.measurements;
    if (!meta || typeof meta !== "object" || !measures || typeof measures !== "object") {
      throw new Error("metadata/measurements ausentes");
    }
    for (const key of ["name", "displayLocation"]) {
      if (typeof meta[key] !== "string" || !meta[key].trim()) throw new Error(`metadata.${key} ausente`);
    }
    for (const [label, n, integer] of [
      ["totalAthletes", raw.totalAthletes, true], ["totalEfforts", raw.totalEfforts, true],
      ["measurements.distance", measures.distance, false]
    ]) {
      if (typeof n !== "number" || !Number.isFinite(n) || n < 0 || (integer && !Number.isSafeInteger(n))) {
        throw new Error(`${label} ausente/inválido`);
      }
    }
    const points = raw.location?.coordinates ?? raw.location;
    if (!Array.isArray(points) || points.length < 2) throw new Error("location ausente/inválida");
    const sport = meta.activityType ?? raw.activityType;
    if (!allSports && !["Run", "TrailRun", "Walk", "Hike"].includes(sport)) {
      throw new Error(`Esporte a pé não confirmado pelo JSON: ${sport}`);
    }
    return {location: raw.location, totalAthletes: raw.totalAthletes,
      totalEfforts: raw.totalEfforts, metadata: {name: meta.name, displayLocation: meta.displayLocation},
      measurements: {distance: measures.distance}};
  }

  function leaderboardPage(value) {
    if (!value || typeof value !== "object" || Array.isArray(value) ||
        !Number.isSafeInteger(value.totalCount) || value.totalCount < 0) {
      throw new Error("totalCount ausente/inválido");
    }
    const keys = ["leaderboard", "entries", "results", "efforts", "data", "topResults"]
      .filter(key => Array.isArray(value[key]));
    if (keys.length !== 1 || !value[keys[0]].every(x => x && typeof x === "object" && !Array.isArray(x))) {
      throw new Error("Array de atletas ausente/ambíguo; inspecione a resposta salva");
    }
    return {total: value.totalCount, entries: value[keys[0]], key: keys[0]};
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {parseCsv, selectRows, extractSegment, requestedFields, leaderboardPage};
    return;
  }
  if (location.origin !== "https://www.strava.com") throw new Error("Abra www.strava.com com sua conta antes da snippet");
  if (!window.showOpenFilePicker || !window.showDirectoryPicker) {
    throw new Error("Este Chrome não permite escolher arquivo/pasta nesta página");
  }
  if (window.stravaCsvCapture) throw new Error("Captura já instalada nesta aba");

  let csvFile = null, csvHash = null, folder = null, running = false, stopped = false, lastRequest = 0;
  const pause = ms => new Promise(resolve => setTimeout(resolve, ms));
  const bytes = value => new TextEncoder().encode(value);
  async function sha(value) {
    const data = value instanceof Uint8Array ? value : bytes(value);
    return [...new Uint8Array(await crypto.subtle.digest("SHA-256", data))]
      .map(x => x.toString(16).padStart(2, "0")).join("");
  }
  async function write(dir, name, content) {
    const handle = await dir.getFileHandle(name, {create: true});
    const stream = await handle.createWritable();
    await stream.write(content);
    await stream.close();
  }
  async function read(dir, name) {
    try { return await (await (await dir.getFileHandle(name)).getFile()).text(); }
    catch (error) { if (error.name === "NotFoundError") return null; throw error; }
  }
  async function child(parent, name) { return parent.getDirectoryHandle(name, {create: true}); }

  const panel = document.createElement("div");
  panel.id = "strava-csv-capture-panel";
  Object.assign(panel.style, {position: "fixed", top: "70px", right: "15px", width: "300px",
    background: "white", color: "#222", padding: "14px", zIndex: "2147483647",
    border: "2px solid #fc4c02", borderRadius: "8px", boxShadow: "0 4px 15px #0005",
    fontFamily: "Arial, sans-serif", fontSize: "13px"});
  const heading = document.createElement("strong");
  heading.textContent = "Coleta Strava pelo CSV";
  panel.append(heading, document.createElement("br"));
  const status = document.createElement("div");
  status.style.whiteSpace = "pre-wrap";
  status.style.padding = "8px 0";
  status.textContent = "Escolha o CSV e a pasta data/ do projeto.";
  panel.append(status);
  function say(message) { status.textContent = message; console.info("Strava CSV:", message); }
  function button(label, callback) {
    const element = document.createElement("button");
    element.textContent = label;
    element.style.margin = "3px";
    element.addEventListener("click", () => Promise.resolve(callback()).catch(error => {
      say(`Falha: ${error.message}`); console.error("Strava CSV:", error);
    }));
    panel.append(element);
    return element;
  }
  button("1. Selecionar CSV", async () => {
    // Picker é chamado diretamente no clique, com ativação do usuário.
    const [handle] = await showOpenFilePicker({types: [{description: "CSV", accept: {"text/csv": [".csv"]}}]});
    const file = await handle.getFile();
    const data = new Uint8Array(await file.arrayBuffer());
    const rows = parseCsv(new TextDecoder("utf-8", {fatal: true}).decode(data));
    selectRows(rows);
    csvFile = {name: file.name, rows, data};
    csvHash = await sha(data);
    say(`CSV: ${rows.length} linhas; SHA-256 ${csvHash.slice(0, 12)}…`);
  });
  button("2. Selecionar pasta data", async () => {
    const picked = await showDirectoryPicker({mode: "readwrite"});
    folder = picked;
    say(`Pasta: ${picked.name}. Escolha Testar 1 ou Continuar todos.`);
  });
  panel.append(document.createElement("br"));
  const ride = document.createElement("input");
  ride.type = "checkbox"; ride.id = "strava-csv-include-ride";
  const rideLabel = document.createElement("label");
  rideLabel.htmlFor = ride.id; rideLabel.textContent = " Incluir ciclismo (Ride)";
  panel.append(ride, rideLabel, document.createElement("br"));
  button("3. Testar 1", () => start(1));
  button("4. Continuar todos", () => start(Infinity));
  button("Pausar", () => { stopped = true; say("Pausa solicitada; aguardando requisição atual."); });
  document.body.append(panel);

  async function get(url, attempt, filename, wantJson = false) {
    if (stopped) throw new Error("Pausa solicitada");
    const wait = 2000 - (performance.now() - lastRequest);
    if (wait > 0) await pause(wait);
    if (stopped) throw new Error("Pausa solicitada");
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 45000);
    let response, text;
    try {
      response = await fetch(url, {credentials: "same-origin", cache: "no-store",
        headers: wantJson ? {Accept: "application/json", "X-Requested-With": "XMLHttpRequest"} : {Accept: "text/html"},
        signal: controller.signal});
      text = await response.text();
    } catch (error) {
      throw new Error(`Falha de rede (${error.name}); resposta anterior preservada`);
    } finally { clearTimeout(timeout); lastRequest = performance.now(); }
    await write(attempt, filename, text);
    await write(attempt, `${filename}.provenance.json`, JSON.stringify({
      source_url: new URL(url, location.origin).href, final_url: response.url,
      accessed_at_utc: new Date().toISOString(), status_code: response.status,
      retry_after: response.headers.get("retry-after"),
      content_type: response.headers.get("content-type"), sha256: await sha(text),
      bytes_utf8: bytes(text).length, representation: "browser_response_text_utf8",
      license_or_terms: "Strava; redistribution license not verified"
    }, null, 2));
    const final = new URL(response.url);
    const login = /^\/(login|signin|sign_in)(\/|$)/i.test(final.pathname);
    const password = /<input\b[^>]*type\s*=\s*['"]?password\b/i.test(text);
    if (final.origin !== location.origin || login || password || [401, 403, 429].includes(response.status)) {
      throw new Error(`Acesso interrompido: HTTP ${response.status}, login ou restrição`);
    }
    if (!response.ok) {
      const error = new Error(`HTTP ${response.status}; resposta salva`);
      error.httpStatus = response.status;
      throw error;
    }
    if (!wantJson) return text;
    try { return JSON.parse(text); }
    catch { throw new Error("Leaderboard não retornou JSON; resposta salva"); }
  }

  async function savedResponse(attempt, filename, expectedUrl) {
    const body = await read(attempt, filename);
    const provenanceText = await read(attempt, `${filename}.provenance.json`);
    if (body === null || provenanceText === null) return null;
    let provenance;
    try { provenance = JSON.parse(provenanceText); }
    catch { throw new Error(`Proveniência inválida: ${attempt.name}/${filename}`); }
    if (provenance.source_url !== new URL(expectedUrl, location.origin).href ||
        provenance.status_code !== 200 ||
        new URL(provenance.final_url).origin !== location.origin ||
        provenance.bytes_utf8 !== bytes(body).length ||
        provenance.sha256 !== await sha(body)) {
      // Respostas 429/403/400 foram preservadas, mas nunca servem como checkpoint.
      if (provenance.status_code !== 200) return null;
      throw new Error(`Resposta salva não confere com sua proveniência: ${attempt.name}/${filename}`);
    }
    return body;
  }

  async function resumeSource(idDir, id, sourceHash) {
    const candidates = [];
    for await (const [name, handle] of idDir.entries()) {
      if (handle.kind === "directory" && /^\d{4}-\d\d-\d\dT/.test(name)) candidates.push(name);
    }
    candidates.sort().reverse();
    for (const latestName of candidates) {
      const chain = [], visited = new Set();
      let currentName = latestName;
      while (currentName) {
        if (visited.has(currentName) || !candidates.includes(currentName)) {
          throw new Error(`Cadeia de retomada inválida em ${currentName}`);
        }
        visited.add(currentName);
        const dir = await idDir.getDirectoryHandle(currentName);
        chain.unshift(dir);
        const linkText = await read(dir, "resume_from.json");
        if (linkText === null) break;
        let link;
        try { link = JSON.parse(linkText); }
        catch { throw new Error(`Marcador de retomada inválido em ${currentName}`); }
        if (String(link.segment_id) !== id || link.csv_sha256 !== sourceHash ||
            typeof link.parent_attempt !== "string") {
          throw new Error(`Marcador de retomada incompatível em ${currentName}`);
        }
        currentName = link.parent_attempt;
      }
      const base = chain[0];
      const html = await savedResponse(base, "segment.html", `/segments/${id}`);
      if (html === null) continue; // Tentativa sem HTML válido; procure uma anterior.
      const segment = extractSegment(html, id);
      const cached = new Map();
      for (const dir of chain) {
        for await (const [name, handle] of dir.entries()) {
          if (handle.kind !== "file" || !/^leaderboard_\d{6}\.json$/.test(name)) continue;
          const page = Number(name.slice(12, 18));
          const url = `/frontend/segments/${id}/leaderboard?filter_type=all&gender=overall&page=${page}`;
          const body = await savedResponse(dir, name, url);
          if (body === null) continue;
          let payload;
          try { payload = JSON.parse(body); }
          catch { throw new Error(`JSON salvo inválido: ${dir.name}/${name}`); }
          leaderboardPage(payload);
          cached.set(page, {payload, attempt: dir.name});
        }
      }
      const largest = Math.max(0, ...cached.keys());
      for (let page = 1; page <= largest; page++) {
        if (!cached.has(page)) throw new Error(`Checkpoint do segmento ${id} sem página ${page}`);
      }
      return {chain, segment, cached};
    }
    return null;
  }

  async function collect(row, rawFolder, processedFolder, allSports, sourceHash) {
    const id = row.id;
    const idDir = await child(rawFolder, id);
    const previous = await resumeSource(idDir, id, sourceHash);
    const attempt = await child(idDir,
      `${new Date().toISOString().replace(/[:.]/g, "-")}-${crypto.randomUUID()}`);
    const began = new Date().toISOString();
    let segment;
    if (previous) {
      segment = previous.segment;
      await write(attempt, "resume_from.json", JSON.stringify({schema_version: 1,
        segment_id: Number(id), csv_sha256: sourceHash,
        parent_attempt: previous.chain.at(-1).name, created_at_utc: began}, null, 2));
      say(`Segmento ${id}: ${previous.cached.size} páginas salvas; retomando na ${previous.cached.size + 1}`);
    } else {
      const html = await get(`/segments/${id}`, attempt, "segment.html");
      segment = extractSegment(html, id);
      await write(attempt, "segment_extracted.json", JSON.stringify(segment));
    }
    const fields = requestedFields(segment, id, allSports);
    const pages = [], entries = [], shortPages = [], totalChanges = [];
    const fingerprints = new Set(), identities = new Set();
    let total = null, maxTotal = null, pagesExpected = null;
    let exhaustedEarly = false, sourceLimitReason = null, duplicateKnownAthletes = 0;
    const checkpointName = `checkpoint_${id}.json`;
    async function saveCheckpoint(page) {
      await write(processedFolder, checkpointName, JSON.stringify({schema_version: 1,
        segment_id: Number(id), csv_sha256: sourceHash, last_successful_page: page,
        next_page: page + 1, raw_attempts: [...(previous?.chain.map(dir => dir.name) || []), attempt.name],
        updated_at_utc: new Date().toISOString()}, null, 2));
    }
    if (previous) await saveCheckpoint(previous.cached.size);
    for (let page = 1;; page++) {
      const url = `/frontend/segments/${id}/leaderboard?filter_type=all&gender=overall&page=${page}`;
      let payload;
      const saved = previous?.cached.get(page);
      if (saved) {
        payload = saved.payload;
      } else {
        say(`Segmento ${id}: leaderboard página ${page}`);
        try {
          payload = await get(url, attempt, `leaderboard_${String(page).padStart(6, "0")}.json`, true);
        } catch (error) {
          if (page > 1 && [400, 404, 416].includes(error.httpStatus)) {
            exhaustedEarly = true;
            sourceLimitReason = `http_${error.httpStatus}_on_later_page_${page}`;
            break; // A resposta de erro e sua proveniência ficaram na pasta da tentativa.
          }
          throw error;
        }
      }
      const parsed = leaderboardPage(payload);
      if (total === null) {
        total = parsed.total;
        maxTotal = parsed.total;
        pagesExpected = Math.max(1, Math.ceil(total / 25));
      }
      if (!totalChanges.length || parsed.total !== totalChanges.at(-1).totalCount) {
        totalChanges.push({page, totalCount: parsed.total});
      }
      maxTotal = Math.max(maxTotal, parsed.total);
      pagesExpected = Math.max(pagesExpected, Math.max(1, Math.ceil(maxTotal / 25)));
      const expected = Math.min(25, Math.max(0, maxTotal - (page - 1) * 25));
      if (parsed.entries.length > expected) {
        throw new Error(`Página ${page}: ${parsed.entries.length} linhas excedem ${expected}`);
      }
      if (parsed.entries.length < expected) {
        shortPages.push({page, expected, returned: parsed.entries.length});
      }
      const fingerprint = JSON.stringify(parsed.entries);
      if (fingerprints.has(fingerprint) && parsed.entries.length) {
        exhaustedEarly = true;
        sourceLimitReason = "repeated_page_before_declared_end";
        pages.push({page, url, payload});
        break; // A página repetida é preservada, sem duplicar pessoas.
      }
      fingerprints.add(fingerprint);
      for (const entry of parsed.entries) {
        const athlete = entry.athleteId ?? entry.athlete_id ?? entry.athlete?.id;
        if (athlete != null) {
          if (identities.has(String(athlete))) duplicateKnownAthletes++;
          identities.add(String(athlete));
        }
      }
      pages.push({page, url, payload});
      entries.push(...parsed.entries);
      if (!saved) await saveCheckpoint(page);
      if (page < pagesExpected && parsed.entries.length === 0) {
        exhaustedEarly = true;
        sourceLimitReason = "empty_page_before_declared_end";
        break;
      }
      if (page >= pagesExpected) break;
    }
    return {schema_version: 1, segment_id: Number(id),
      status: exhaustedEarly ? "source_window_exhausted" : "complete_visible_pagination",
      started_at_utc: began, finished_at_utc: new Date().toISOString(),
      csv_sha256: sourceHash, csv_row: row, requested_fields: fields, segment_raw: segment,
      leaderboard: {total_count_declared: total, max_total_count_observed: maxTotal,
        total_count_changes: totalChanges, count_stable_during_collection: totalChanges.length === 1,
        pages_expected: pagesExpected, pages_obtained: pages.length,
        rows_obtained: entries.length, pagination_complete: !exhaustedEarly,
        row_count_matches_declared: entries.length === total,
        short_pages: shortPages, source_limit_reason: sourceLimitReason,
        duplicate_known_athletes: duplicateKnownAthletes,
        unique_known_athletes: identities.size,
        athlete_identity_verified: identities.size === entries.length,
        population: "visible_leaderboard_entries_not_all_efforts_or_all_pedestrians",
        entries, pages}, raw_attempt: attempt.name,
      raw_attempts: [...(previous?.chain.map(dir => dir.name) || []), attempt.name],
      coordinate_order: "unverified_raw_source_order",
      counts_scope: "all_time_at_collection_not_historical_exposure"};
  }

  async function start(limit) {
    if (running) throw new Error("Coleta já está em andamento");
    if (!csvFile || !folder) throw new Error("Selecione o CSV e a pasta data primeiro");
    if (location.origin !== "https://www.strava.com") throw new Error("Aba saiu do Strava");
    running = true; stopped = false;
    const allSports = ride.checked;
    try {
      const selection = selectRows(csvFile.rows, allSports);
      const batch = `csv_${csvHash.slice(0, 16)}_${allSports ? "todos" : "ape"}`;
      const rawRoot = await child(await child(folder, "raw"), "strava_chrome");
      const rawFolder = await child(rawRoot, batch);
      const processed = await child(await child(folder, "processed"), "strava_chrome");
      const processedFolder = await child(processed, batch);
      const savedInputHandle = await rawFolder.getFileHandle("input.csv").catch(error => {
        if (error.name === "NotFoundError") return null;
        throw error;
      });
      const savedInput = savedInputHandle
        ? new Uint8Array(await (await savedInputHandle.getFile()).arrayBuffer()) : null;
      if (savedInput !== null && await sha(savedInput) !== csvHash) {
        throw new Error("CSV salvo diverge do CSV escolhido; selecione outra pasta/lote");
      }
      if (savedInput === null) await write(rawFolder, "input.csv", csvFile.data);
      const completed = {}, limited = {};
      for await (const [name, handle] of processedFolder.entries()) {
        if (handle.kind !== "file" || !/^segment_[1-9]\d*\.json$/.test(name)) continue;
        const value = JSON.parse(await (await handle.getFile()).text());
        if (value.csv_sha256 !== csvHash || name !== `segment_${value.segment_id}.json`) {
          throw new Error(`Saída ${name} incompatível; não sobrescrita`);
        }
        if (value.status === "complete_visible_pagination" && value.leaderboard?.pagination_complete) {
          completed[String(value.segment_id)] = {rows: value.leaderboard.rows_obtained,
            declared: value.leaderboard.total_count_declared,
            short_pages: value.leaderboard.short_pages || [],
            total_count_changes: value.leaderboard.total_count_changes || [],
            duplicate_known_athletes: value.leaderboard.duplicate_known_athletes || 0,
            finished_at_utc: value.finished_at_utc};
        } else if (value.status === "source_window_exhausted" &&
                   value.leaderboard?.pagination_complete === false) {
          limited[String(value.segment_id)] = {rows: value.leaderboard.rows_obtained,
            declared: value.leaderboard.total_count_declared,
            pages_obtained: value.leaderboard.pages_obtained,
            pages_expected: value.leaderboard.pages_expected,
            reason: value.leaderboard.source_limit_reason,
            finished_at_utc: value.finished_at_utc};
        } else {
          throw new Error(`Saída ${name} com estado desconhecido; não sobrescrita`);
        }
      }
      const selectedSet = new Set(selection.rows.map(row => row.id));
      for (const id of [...Object.keys(completed), ...Object.keys(limited)]) {
        if (!selectedSet.has(id)) throw new Error(`Saída ${id} não pertence à seleção atual`);
      }
      const progress = {schema_version: 2, csv_file: csvFile.name, csv_sha256: csvHash,
        coverage: "csv_search_results_not_verified_city_census", selected_ids: selection.rows.length,
        all_sports: allSports, completed, limited, in_progress: {}, errors: {},
        updated_at_utc: new Date().toISOString()};
      const saveProgress = async () => {
        progress.remaining = selection.rows.length - Object.keys(completed).length
          - Object.keys(limited).length;
        progress.updated_at_utc = new Date().toISOString();
        const hasUnstableRows = Object.values(completed).some(item =>
          item.rows !== item.declared || item.total_count_changes?.length > 1 ||
          item.duplicate_known_athletes > 0);
        progress.status = progress.remaining === 0
          ? Object.keys(limited).length ? "partial_due_to_source_window"
            : hasUnstableRows ? "pages_fetched_with_inconsistencies" : "complete_for_selected_ids"
          : "partial";
        await write(processedFolder, "collection_report.json", JSON.stringify(progress, null, 2));
      };
      await saveProgress();
      let attempted = 0;
      for (const row of selection.rows) {
        if (completed[row.id] || limited[row.id]) continue;
        if (stopped || attempted >= limit) break;
        attempted++;
        say(`${Object.keys(completed).length + 1}/${selection.rows.length}: segmento ${row.id}`);
        try {
          const value = await collect(row, rawFolder, processedFolder, allSports, csvHash);
          await write(processedFolder, `segment_${row.id}.json`, JSON.stringify(value));
          if (value.status === "source_window_exhausted") {
            limited[row.id] = {rows: value.leaderboard.rows_obtained,
              declared: value.leaderboard.total_count_declared,
              pages_obtained: value.leaderboard.pages_obtained,
              pages_expected: value.leaderboard.pages_expected,
              reason: value.leaderboard.source_limit_reason,
              finished_at_utc: value.finished_at_utc};
          } else {
            completed[row.id] = {rows: value.leaderboard.rows_obtained,
              declared: value.leaderboard.total_count_declared,
              short_pages: value.leaderboard.short_pages,
              total_count_changes: value.leaderboard.total_count_changes,
              duplicate_known_athletes: value.leaderboard.duplicate_known_athletes,
              finished_at_utc: value.finished_at_utc};
          }
          delete progress.errors[row.id];
          delete progress.in_progress[row.id];
          await saveProgress();
        } catch (error) {
          progress.errors[row.id] = {message: error.message, at_utc: new Date().toISOString()};
          const checkpointText = await read(processedFolder, `checkpoint_${row.id}.json`);
          if (checkpointText !== null) {
            const checkpoint = JSON.parse(checkpointText);
            if (checkpoint.csv_sha256 === csvHash && String(checkpoint.segment_id) === row.id) {
              progress.in_progress[row.id] = {last_successful_page: checkpoint.last_successful_page,
                next_page: checkpoint.next_page,
                checkpoint: `data/processed/strava_chrome/${batch}/checkpoint_${row.id}.json`};
            }
          }
          await saveProgress();
          stopped = true;
          say(`Parado no segmento ${row.id}: ${error.message}. ` +
            (progress.in_progress[row.id]
              ? `Páginas 1–${progress.in_progress[row.id].last_successful_page} salvas; próxima ${progress.in_progress[row.id].next_page}.`
              : "Respostas já recebidas foram salvas."));
          break;
        }
      }
      await saveProgress();
      const error = Object.entries(progress.errors).at(-1);
      say(`${Object.keys(completed).length} concluídos; ${Object.keys(limited).length} limitados pela fonte; ${progress.remaining} pendentes.` +
        (error ? ` Parado em ${error[0]}: ${error[1].message}.` : "") +
        ` Relatório: data/processed/strava_chrome/${batch}/collection_report.json`);
      return {status: progress.status, completed: Object.keys(completed).length,
        limited: Object.keys(limited).length, remaining: progress.remaining,
        errors: progress.errors};
    } finally { running = false; }
  }

  window.stravaCsvCapture = {start, pause: () => { stopped = true; },
    status: () => ({running, stopped, csv: csvFile?.name, folder: folder?.name}), panel};
  console.info("Coleta instalada. Use os botões no canto superior direito.");
})();
