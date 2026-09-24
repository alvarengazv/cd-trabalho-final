/* Execute no console de uma aba Strava autenticada. Não lê nem exporta cookies.
 * Ao navegar/clicar no mapa, registra somente links de segmentos observados.
 * Depois: await stravaResearchCapture.exportAll()
 * Pode adicionar URLs obtidas em "Ver segmento": stravaResearchCapture.add(url)
 * Para parar novas requisições: stravaResearchCapture.stop()
 * O arquivo baixado contém microdados do ranking: manter apenas no projeto local.
 */
(() => {
  if (location.origin !== "https://www.strava.com") {
    throw new Error("Abra uma aba www.strava.com autenticada.");
  }
  if (window.stravaResearchCapture) {
    throw new Error("Captura já instalada nesta aba.");
  }
  const ids = new Set();
  const discoveries = new Map();
  const sourceMapUrl = location.href;
  let stopped = false;
  let running = false;
  const add = (url, method = "manual_url") => {
    let resolved;
    try { resolved = new URL(String(url), location.origin); } catch { return false; }
    const match = resolved.pathname.match(/^\/segments\/(\d+)\/?$/);
    if (resolved.origin !== location.origin || !match || !Number.isSafeInteger(Number(match[1])) || Number(match[1]) <= 0) return false;
    ids.add(match[1]);
    if (!discoveries.has(match[1])) discoveries.set(match[1], {segment_id: Number(match[1]), map_url: location.href, observed_at_utc: new Date().toISOString(), method, geographic_coverage: "observed_page_only_not_verified_municipal_coverage"});
    return true;
  };
  const scan = () => document.querySelectorAll('a[href*="/segments/"]').forEach(a => add(a.href, "rendered_link"));
  const observer = new MutationObserver(scan);
  observer.observe(document.documentElement, {childList: true, subtree: true, attributes: true, attributeFilter: ["href"]});
  scan();
  const pause = () => new Promise(resolve => setTimeout(resolve, 1100));
  async function get(url, json = false) {
    if (stopped) throw new Error("Interrompido pelo usuário");
    await pause();
    if (stopped) throw new Error("Interrompido pelo usuário");
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 40000);
    let response;
    let body;
    try {
      response = await fetch(url, {credentials: "same-origin", signal: controller.signal, headers: json ? {Accept: "application/json"} : {Accept: "text/html"}});
      body = await response.text();
    } catch (error) {
      stopped = true;
      throw new Error(`Falha de rede (${error.name}); captura parcial preservada`);
    } finally {
      clearTimeout(timeout);
    }
    if (!response.ok || new URL(response.url).pathname.startsWith("/login")) {
      stopped = true;
      throw new Error(`Acesso interrompido: HTTP ${response.status} ou login exigido`);
    }
    const htmlDoc = new DOMParser().parseFromString(body, "text/html");
    if (htmlDoc.querySelector('form input[type="password"]')) {
      stopped = true;
      throw new Error("Autenticação exigida: formulário de login recebido com HTTP 200");
    }
    if (!json) return body;
    try { return JSON.parse(body); }
    catch { stopped = true; throw new Error("Esperado JSON, recebido HTML ou outro formato"); }
  }
  function candidates(value, id, found) {
    if (!value || typeof value !== "object") return;
    if (String(value.id ?? value._id) === id && value.metadata?.name) found.push(value);
    for (const child of Object.values(value)) candidates(child, id, found);
  }
  function extractSegment(html, id) {
    const doc = new DOMParser().parseFromString(html, "text/html");
    const found = [];
    for (const script of doc.querySelectorAll("script")) {
      let value;
      try { value = JSON.parse(script.textContent); } catch { continue; }
      candidates(value, id, found);
    }
    const unique = [...new Map(found.map(x => [JSON.stringify(x), x])).values()];
    if (unique.length !== 1) throw new Error(`ID ${id}: esperado um objeto segment; encontrados ${unique.length}`);
    return unique[0];
  }
  function download(result) {
    const blob = new Blob([JSON.stringify(result)], {type: "application/json"});
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `strava_capture_${new Date().toISOString().replaceAll(":", "-")}.json`;
    anchor.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  async function exportAll() {
    if (running) throw new Error("Uma exportação já está em andamento");
    scan();
    if (!ids.size) throw new Error("Nenhum link observado. Clique em um segmento até aparecer Ver segmento.");
    running = true;
    stopped = false;
    const selected = [...ids].sort((a, b) => Number(a) - Number(b));
    const result = {schema_version: 1, captured_at_utc: new Date().toISOString(), source_map_url: sourceMapUrl, discovered_ids: selected, discovery_provenance: selected.map(id => discoveries.get(id)), coverage: "observed_links_only_not_city_census", segments: [], errors: []};
    try {
      for (const id of selected) {
        const item = {segment_id: Number(id), discovery_provenance: discoveries.get(id), collected_at_utc: new Date().toISOString(), segment: null, leaderboard_pages: [], requests: [], pagination_status: "pending"};
        result.segments.push(item);
        try {
          const segmentUrl = `/segments/${id}`;
          item.segment = extractSegment(await get(segmentUrl), id);
          item.requests.push({url: segmentUrl, received_at_utc: new Date().toISOString()});
          const pageUrl = page => `/frontend/segments/${id}/leaderboard?filter_type=all&gender=overall&page=${page}`;
          const first = await get(pageUrl(1), true);
          if (!first || typeof first !== "object" || !Number.isSafeInteger(first.totalCount) || first.totalCount < 0) throw new Error("totalCount ausente ou inválido");
          item.leaderboard_pages.push(first);
          item.requests.push({url: pageUrl(1), received_at_utc: new Date().toISOString()});
          const expectedPages = Math.max(1, Math.ceil(first.totalCount / 25));
          item.expected_pages = expectedPages;
          const pageFingerprints = new Set([JSON.stringify(first)]);
          for (let page = 2; page <= expectedPages; page++) {
            const payload = await get(pageUrl(page), true);
            item.leaderboard_pages.push(payload);
            item.requests.push({url: pageUrl(page), received_at_utc: new Date().toISOString()});
            if (!payload || payload.totalCount !== first.totalCount) throw new Error("totalCount mudou; snapshot inconsistente");
            const fingerprint = JSON.stringify(payload);
            if (pageFingerprints.has(fingerprint)) throw new Error("Página repetida; paginação possivelmente ignorada");
            pageFingerprints.add(fingerprint);
          }
          item.pagination_status = "pages_received_pending_python_validation";
          console.info(`Strava: segmento ${id}, ${item.leaderboard_pages.length} páginas recebidas`);
        } catch (error) {
          item.pagination_status = "incomplete";
          result.errors.push({segment_id: Number(id), error: String(error.message)});
          if (stopped) break;
        }
      }
    } finally {
      result.finished_at_utc = new Date().toISOString();
      result.status = result.errors.length ? "partial" : "captured_pending_validation";
      running = false;
      download(result);
    }
    return {segments: result.segments.length, errors: result.errors, status: result.status};
  }
  window.stravaResearchCapture = {add, exportAll, ids: () => [...ids], stop: () => { stopped = true; }, disconnect: () => observer.disconnect()};
  console.info("Captura pronta. Navegue no mapa e clique nos segmentos. Consulte stravaResearchCapture.ids(); depois await stravaResearchCapture.exportAll().");
})();
