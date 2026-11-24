/* Explorador Strava × SSP — lê agregados gerados por scripts/build_explorer.py.
   Nenhum dado individual: só contagens por célula/distrito, mês e hora.
   Supressão: contagens 1–2 não são mostradas DEPOIS de aplicados os filtros. */
"use strict";

const SUPPRESS = 3;            // contagens < 3 (e > 0) são suprimidas
const MIN_AREA_KM2 = 0.05;     // células de borda muito pequenas não recebem cor de densidade
const SCATTER_MIN_AREA = 0.25; // áreas usadas na relação Strava × crime
const LQ_MIN = 20;             // mínimo de BOs para mostrar quociente locacional
const YEAR_WEIGHT = { 2026: 0.75 }; // 2026 vai até 30/09 → 9/12 de ano
const DOW = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"];
const PERIOD_LABEL = { madrugada: "Madrugada (0–5h)", manha: "Manhã (6–11h)", tarde: "Tarde (12–17h)", noite: "Noite (18–23h)", incerto: "Hora incerta" };
const SEQ_CRIME = ["#5a2e17", "#8a3d1c", "#bd5223", "#e57a3f", "#f7b27c"];
const SEQ_STRAVA = ["#173a66", "#1f5799", "#2f78cf", "#5d9fea", "#a3c8f5"];
// Bivariado 3×3 (Joshua Stevens): linha = crime (baixo→alto), coluna = Strava (baixo→alto).
const BIVAR = ["#e8e8e8", "#ace4e4", "#5ac8c8", "#dfb0d6", "#a5add3", "#5698b9", "#be64ac", "#8c62aa", "#3b4994"];
const LQ_BINS = [0.67, 0.9, 1.1, 1.5];
const LQ_COLORS = ["#2a78d6", "#86b6ef", "#a8a69c", "#f08a6c", "#e34948"];
const fmt = new Intl.NumberFormat("pt-BR");
// Contagem exibível: 1–2 viram "1–2" em QUALQUER lugar da interface (mapa, KPIs, barras, tooltips).
const isSmall = (n) => n > 0 && n < SUPPRESS;
const showN = (n) => (isSmall(n) ? "1–2" : fmt.format(n));
// Área selecionada com poucos BOs: arredonda a múltiplos de 5 para que subtrações entre totais
// e partes (ex.: total − anos visíveis) não revelem uma contagem suprimida.
// Regra única para números de UMA área (painel, tooltip, ranking, dispersão): 1–2 suprimidos e o
// resto arredondado a múltiplos de 5. Assim, subtrair partes de um total não revela 1 ou 2 BOs.
// Totais do município inteiro (milhares de BOs) seguem exatos.
let roundPanel = false;
const r5 = (n) => (n > 2 ? Math.max(5, Math.round(n / 5) * 5) : n);
const rv = (n) => (roundPanel ? r5(n) : n); // valor usado na geometria das barras
const panelN = (n) => (isSmall(n) ? "1–2" : roundPanel && n > 0 ? "≈" + fmt.format(r5(n)) : fmt.format(n));
const areaN = (n) => (isSmall(n) ? "1–2" : n > 0 ? "≈" + fmt.format(r5(n)) : "0");
// densidade exibida de uma área calculada sobre a contagem arredondada
const areaDens = (n, area) => (isSmall(n) ? null : r5(n) / area / yearsEff());
const fmt1 = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 1 });
const fmt2 = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 2 });

const state = {
  unit: "1000", layer: "crime", group: "crime", via: "1", measure: "dens", sport: "ride",
  years: new Set([2022, 2023, 2024, 2025]), periods: new Set(["madrugada", "manha", "tarde", "noite", "incerto"]),
  tracks: false, selected: null,
};
const data = { units: {} };
let map, gridLayer, trackLayer, view = null;

// ---------- carga ----------
const getJSON = (f) => fetch("data/" + f).then((r) => { if (!r.ok) throw new Error(f); return r.json(); });

const pending = {};
async function loadUnit(key) {
  if (data.units[key]) return data.units[key];
  if (pending[key]) return pending[key]; // evita baixar o mesmo arquivo duas vezes durante a carga
  pending[key] = loadUnitNow(key);
  return pending[key];
}
async function loadUnitNow(key) {
  let u;
  if (key === "dist") {
    const d = await getJSON("distritos.json");
    u = { geo: d, info: d.unidades.map((x) => ({ id: x.id, nome: x.nome, area: x.area / 1e6, s: x.s })), cube: Int32Array.from(d.cubo) };
  } else {
    const [geo, c] = await Promise.all([getJSON(`grade_${key}.json`), getJSON(`celulas_${key}.json`)]);
    u = { geo, info: c.celulas.map((x) => ({ id: x.id, nome: x.d ? `${x.d} · célula ${x.id}` : `célula ${x.id}`, dist: x.d, area: x.area / 1e6, s: x.s })), cube: Int32Array.from(c.cubo) };
  }
  data.units[key] = u;
  return u;
}

// ---------- filtros ----------
const groupIdx = (id) => data.meta.grupos.findIndex((g) => g.id === id);
function groupMatch() {
  // devolve um conjunto de índices de grupo aceitos pelo filtro "Tipo de crime"
  if (state.group === "crime") return new Set(data.meta.grupos.map((g, i) => (g.crime ? i : -1)).filter((i) => i >= 0));
  return new Set([groupIdx(state.group)]);
}
const yearOk = (yi) => state.years.has(data.meta.anos[yi]);
const viaOk = (v) => state.via === "all" || String(v) === state.via;
const periodOk = (pi) => state.periods.has(data.meta.faixas[pi]);
const yearsEff = () => [...state.years].reduce((s, y) => s + (YEAR_WEIGHT[y] || 1), 0);

function compute(u) {
  const n = u.info.length, groups = groupMatch(), ng = data.meta.grupos.length;
  const count = new Float64Array(n), allBO = new Float64Array(n), allCrime = new Float64Array(n);
  const crimes = new Set(data.meta.grupos.map((g, i) => (g.crime ? i : -1)).filter((i) => i >= 0));
  const byGroup = new Float64Array(ng), byYear = new Float64Array(data.meta.anos.length);
  const selGroup = new Float64Array(ng), selYear = new Float64Array(data.meta.anos.length);
  const sel = state.selected, cube = u.cube;
  for (let k = 0; k < cube.length; k += 6) {
    const unit = cube[k], yi = cube[k + 1], gi = cube[k + 2], via = cube[k + 3], pi = cube[k + 4], c = cube[k + 5];
    if (!viaOk(via) || !periodOk(pi)) continue;
    const isSel = unit === sel;
    if (groups.has(gi)) { // série por ano ignora o filtro de anos (mostra todos para comparação)
      byYear[yi] += c;
      if (isSel) selYear[yi] += c;
    }
    if (!yearOk(yi)) continue;
    byGroup[gi] += c;
    if (isSel) selGroup[gi] += c;
    allBO[unit] += c;
    if (crimes.has(gi)) allCrime[unit] += c;
    if (groups.has(gi)) count[unit] += c;
  }
  const ye = yearsEff();
  const value = new Array(n), stravaV = new Array(n), status = new Array(n);
  // Denominador do QL: um tipo de crime é comparado ao total de crimes; "Todos os crimes",
  // trânsito e atividade policial são comparados a todos os BOs (senão o QL seria sempre 1).
  const lqBase = state.group !== "crime" && [...groups].every((g) => crimes.has(g)) ? allCrime : allBO;
  let totalAll = 0, totalGroup = 0;
  for (let i = 0; i < n; i++) {
    const info = u.info[i], c = count[i];
    totalGroup += c; totalAll += lqBase[i];
    const sup = c > 0 && c < SUPPRESS;
    status[i] = c === 0 ? "zero" : sup ? "sup" : "ok";
    if (state.measure === "count") value[i] = sup ? null : c;
    else value[i] = sup || info.area < MIN_AREA_KM2 ? null : c / info.area / ye;
    stravaV[i] = stravaValue(info);
  }
  const lq = new Array(n);
  const share = totalAll ? totalGroup / totalAll : 0;
  // QL omitido em áreas suprimidas (1–2 BOs): o quociente permitiria recuperar a contagem
  for (let i = 0; i < n; i++) lq[i] = lqBase[i] >= LQ_MIN && share && status[i] !== "sup" ? (count[i] / lqBase[i]) / share : null;
  return { unit: u, count, allBO, value, stravaV, status, lq, byGroup, byYear, selGroup, selYear, totalGroup };
}

function stravaValue(info) {
  const s = info.s || [0, 0, 0, 0];
  // Corrida e ciclismo têm escalas muito diferentes (ciclismo ~2x maior): nunca misturar.
  return state.sport === "run" ? s[3] : s[2];
}

// ---------- escalas ----------
function quantileBreaks(values, k) {
  const v = values.filter((x) => x != null && x > 0).sort((a, b) => a - b);
  if (!v.length) return [];
  const b = [];
  for (let i = 1; i < k; i++) b.push(v[Math.min(v.length - 1, Math.floor((i * v.length) / k))]);
  return [...new Set(b)];
}
const classOf = (x, breaks) => { let i = 0; while (i < breaks.length && x >= breaks[i]) i++; return i; };
function tercile(values) { return quantileBreaks(values, 3); }

const u0 = (i) => data.units[state.unit].info[i].area >= MIN_AREA_KM2;
function styleFor(i) {
  const v = view;
  const base = { weight: state.unit === "dist" ? 0.8 : 0.25, color: "#000", opacity: 0.35, fillOpacity: 0.78 };
  if (i === state.selected) Object.assign(base, { weight: 2.5, color: "#f0efec", opacity: 1 });
  if (state.layer === "crime") {
    if (v.status[i] === "sup") return { ...base, fillColor: "#6b6b66", fillOpacity: 0.35 };
    const x = v.value[i];
    if (!x) return { ...base, fillOpacity: 0, opacity: i === state.selected ? 1 : 0.08 };
    return { ...base, fillColor: SEQ_CRIME[classOf(x, v.breaks)] };
  }
  if (state.layer === "strava") {
    const x = v.stravaV[i];
    if (!x) return { ...base, fillOpacity: 0, opacity: i === state.selected ? 1 : 0.08 };
    return { ...base, fillColor: SEQ_STRAVA[classOf(x, v.sbreaks)] };
  }
  if (state.layer === "bivar") {
    const c = v.value[i], s = v.stravaV[i];
    // zero BO é um valor real (classe "crime baixo"); só áreas suprimidas ou sem segmento ficam sem cor
    if (s && v.status[i] === "zero" && u0(i)) return { ...base, fillColor: BIVAR[classOf(s, v.st)], fillOpacity: 0.85 };
    if (c == null || !s || !c) return { ...base, fillOpacity: 0, opacity: i === state.selected ? 1 : 0.08 };
    return { ...base, fillColor: BIVAR[classOf(c, v.ct) * 3 + classOf(s, v.st)], fillOpacity: 0.85 };
  }
  const q = v.lq[i];
  if (q == null) return { ...base, fillOpacity: 0, opacity: i === state.selected ? 1 : 0.08 };
  return { ...base, fillColor: LQ_COLORS[classOf(q, LQ_BINS)] };
}

// ---------- mapa ----------
function initMap() {
  map = L.map("map", { zoomControl: true, preferCanvas: true }).setView([-23.62, -46.63], 11);
  const esri = (s) => `https://server.arcgisonline.com/ArcGIS/rest/services/${s}/MapServer/tile/{z}/{y}/{x}`;
  const dark = L.tileLayer(esri("Canvas/World_Dark_Gray_Base"), { attribution: "Tiles © Esri — Esri, HERE, Garmin, © OpenStreetMap", maxZoom: 16 });
  const sat = L.tileLayer(esri("World_Imagery"), { attribution: "Tiles © Esri", maxZoom: 18 });
  const labels = L.tileLayer(esri("Canvas/World_Dark_Gray_Reference"), { maxZoom: 16, pane: "shadowPane" });
  dark.addTo(map); labels.addTo(map);
  L.control.layers({ "Mapa escuro": dark, "Satélite": sat }, { "Nomes": labels }, { position: "topleft" }).addTo(map);
  map.createPane("tracks"); map.getPane("tracks").style.zIndex = 450;
}

function drawGrid(u) {
  if (gridLayer) map.removeLayer(gridLayer);
  gridLayer = L.geoJSON(u.geo, {
    style: (f) => styleFor(f.properties.i),
    onEachFeature: (f, layer) => {
      layer.on("mouseover", (e) => showTip(e.originalEvent, tipFor(f.properties.i)));
      layer.on("mousemove", (e) => moveTip(e.originalEvent));
      layer.on("mouseout", hideTip);
      layer.on("click", () => select(f.properties.i === state.selected ? null : f.properties.i));
    },
  }).addTo(map);
}

function restyle() { if (gridLayer) gridLayer.eachLayer((l) => l.setStyle(styleFor(l.feature.properties.i))); }

async function toggleTracks() {
  if (trackLayer) { map.removeLayer(trackLayer); trackLayer = null; }
  if (!state.tracks) return;
  if (!data.tracks) data.tracks = await getJSON("segmentos.json"); // [nome, modalidade, tent./ano, km, [polilinhas]]
  const want = state.sport === "run" ? "Run" : "Ride";
  const renderer = L.canvas({ pane: "tracks" });
  trackLayer = L.layerGroup();
  for (const [nome, mod, t, km, parts] of data.tracks) {
    if (want && mod !== want) continue;
    const line = L.polyline(parts.map(decodePolyline), {
      renderer, color: mod === "Run" ? "#5ac8c8" : "#a3c8f5", weight: 0.4 + Math.min(2.5, Math.log10(1 + t) / 1.6), opacity: 0.45,
    });
    line.bindTooltip(`${escapeHtml(nome)}<br>${mod === "Run" ? "Corrida" : "Ciclismo"} · ${fmt.format(t)} tentativas/ano · ${fmt1.format(km)} km`, { sticky: true });
    trackLayer.addLayer(line);
  }
  trackLayer.addTo(map);
}
function decodePolyline(s) {
  const pts = []; let i = 0, lat = 0, lon = 0;
  while (i < s.length) {
    for (const k of [0, 1]) {
      let v = 0, shift = 0, b;
      do { b = s.charCodeAt(i++) - 63; v |= (b & 31) << shift; shift += 5; } while (b >= 32);
      const d = v & 1 ? ~(v >> 1) : v >> 1;
      if (k === 0) lat += d; else lon += d;
    }
    pts.push([lat / 1e5, lon / 1e5]);
  }
  return pts;
}

// ---------- tooltip ----------
const tip = document.getElementById("tooltip");
function escapeHtml(s) { return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }
function showTip(ev, html) { tip.innerHTML = html; tip.hidden = false; moveTip(ev); }
function moveTip(ev) { const x = Math.min(ev.clientX + 14, innerWidth - 290); tip.style.left = x + "px"; tip.style.top = ev.clientY + 14 + "px"; }
function hideTip() { tip.hidden = true; }

function tipFor(i) {
  if (!view || view.unit !== data.units[state.unit]) return "carregando…";
  const u = data.units[state.unit], info = u.info[i], v = view;
  const c = v.count[i];
  const crimeTxt = v.status[i] === "sup" ? "1 ou 2 (suprimido)" : areaN(c);
  let html = `<div>${escapeHtml(info.nome)}</div>`;
  if (state.layer === "lq") html += `<b>${v.lq[i] == null ? "—" : fmt2.format(v.lq[i])}</b> quociente locacional<br>`;
  else if (state.layer === "strava") html += `<b>${fmt.format(Math.round(v.stravaV[i]))}</b> tentativas/ano no trecho mais usado<br>`;
  else html += `<b>${v.value[i] == null ? "—" : state.measure === "count" ? areaN(c) : fmt1.format(areaDens(c, info.area))}</b> ${state.measure === "count" ? "BOs" : "BOs/km²/ano"}<br>`;
  html += `${crimeTxt} BOs · ${groupLabel()}<br>Área ${fmt2.format(info.area)} km²`;
  const s = info.s || [0, 0, 0, 0];
  html += `<br>Strava: ${s[0]} seg. ciclismo, ${s[1]} corrida`;
  return html;
}

// ---------- interações ----------
function select(i) {
  if (!view || view.unit !== data.units[state.unit]) return; // unidade ainda carregando
  state.selected = i; refresh(false);
}
function groupLabel() { return state.group === "crime" ? "todos os crimes" : data.meta.grupos[groupIdx(state.group)].rotulo.toLowerCase(); }

function bindControls() {
  document.querySelectorAll(".seg").forEach((seg) => seg.addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    seg.querySelectorAll("button").forEach((x) => x.classList.toggle("on", x === b));
    const name = seg.dataset.name;
    state[name] = b.dataset.v;
    if (name === "unit") { state.selected = null; refresh(true); } else refresh(false);
  }));
  for (const id of ["group", "via", "measure", "sport"]) document.getElementById(id).addEventListener("change", (e) => { state[id] = e.target.value; refresh(false); if (id === "sport" && state.tracks) toggleTracks(); });
  document.getElementById("tracks").addEventListener("change", (e) => { state.tracks = e.target.checked; toggleTracks(); });
  document.querySelectorAll(".tabs button").forEach((b) => b.addEventListener("click", () => {
    document.querySelectorAll(".tabs button").forEach((x) => x.classList.toggle("on", x === b));
    document.querySelectorAll(".tab").forEach((t) => t.classList.toggle("on", t.id === "tab-" + b.dataset.tab));
    renderPanel();
  }));
}

function chips(el, items, set, label) {
  el.innerHTML = "";
  for (const it of items) {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = label(it); b.classList.toggle("on", set.has(it));
    b.setAttribute("aria-pressed", set.has(it));
    b.addEventListener("click", () => {
      if (set.has(it) && set.size === 1) return; // ao menos um selecionado
      set.has(it) ? set.delete(it) : set.add(it);
      b.classList.toggle("on", set.has(it)); b.setAttribute("aria-pressed", set.has(it));
      refresh(false);
    });
    el.appendChild(b);
  }
}

// ---------- ciclo de atualização ----------
let refreshSeq = 0, drawnUnit = null;
async function refresh(redraw) {
  // Trocas rápidas de unidade: só a chamada mais recente desenha (evita pintar distritos
  // com o cubo da grade que terminou de carregar depois).
  const seq = ++refreshSeq, key = state.unit;
  const hint = document.getElementById("hint");
  if (!data.units[key]) hint.textContent = "Carregando dados…";
  const u = await loadUnit(key);
  hint.textContent = "Clique numa área para detalhar.";
  if (seq !== refreshSeq || key !== state.unit) return;
  view = compute(u);
  view.breaks = quantileBreaks(view.value, 5);
  view.sbreaks = quantileBreaks(view.stravaV, 5);
  const both = view.value.map((x, i) => (x && view.stravaV[i] ? i : -1)).filter((i) => i >= 0);
  view.ct = tercile(both.map((i) => view.value[i]));
  view.st = tercile(both.map((i) => view.stravaV[i]));
  if (redraw || !gridLayer || drawnUnit !== key) { drawGrid(u); drawnUnit = key; } else restyle();
  renderLegend();
  renderPanel();
}

// ---------- legenda ----------
function renderLegend() {
  const el = document.getElementById("legend"), v = view;
  const rows = (colors, breaks, f) => colors.slice(0, breaks.length + 1).map((c, i) => {
    const lo = i === 0 ? null : breaks[i - 1], hi = breaks[i];
    const txt = lo == null ? `< ${f(hi)}` : hi == null ? `≥ ${f(lo)}` : `${f(lo)} – ${f(hi)}`;
    return `<div class="row"><span class="sw" style="background:${c}"></span>${txt}</div>`;
  }).join("");
  const fv = state.measure === "count" ? (x) => fmt.format(Math.round(x)) : (x) => fmt1.format(x);
  if (state.layer === "crime") {
    el.innerHTML = `<div class="ttl">${escapeHtml(cap(groupLabel()))} — ${state.measure === "count" ? "BOs" : "BOs/km²/ano"}</div>` +
      (v.breaks.length ? rows(SEQ_CRIME, v.breaks, fv) : "<div class='row'>sem dados</div>") +
      `<div class="row"><span class="sw" style="background:#6b6b66;opacity:.5"></span>1–2 BOs (suprimido)</div><div class="row muted">Classes por quintis das áreas com registro.</div>`;
  } else if (state.layer === "strava") {
    el.innerHTML = `<div class="ttl">Tentativas/ano no trecho mais usado (${sportLabel()})</div>` +
      (v.sbreaks.length ? rows(SEQ_STRAVA, v.sbreaks, (x) => fmt.format(Math.round(x))) : "") +
      `<div class="row muted">Sem cor: nenhum segmento coletado. Não é contagem de pessoas.</div>`;
  } else if (state.layer === "bivar") {
    const cells = [2, 1, 0].map((r) => [0, 1, 2].map((c) => `<div style="background:${BIVAR[r * 3 + c]}"></div>`).join("")).join("");
    el.innerHTML = `<div class="ttl">Crime × Strava (tercis)</div><div style="display:flex;gap:10px;align-items:center"><div><div class="muted">↑ crime</div><div class="bv">${cells}</div><div class="muted">Strava →</div></div>
      <div class="muted" style="max-width:160px">Só áreas com segmento Strava e crime não suprimido. Rosa: muito crime, pouco Strava. Turquesa: muito Strava, pouco crime. Roxo-escuro: ambos altos. Cinza-claro: ambos baixos.</div></div>`;
  } else {
    el.innerHTML = `<div class="ttl">Quociente locacional — ${escapeHtml(groupLabel())}</div>` +
      LQ_COLORS.map((c, i) => `<div class="row"><span class="sw" style="background:${c}"></span>${["< 0,67 (sub-representado)", "0,67 – 0,9", "0,9 – 1,1 (igual à cidade)", "1,1 – 1,5", "> 1,5 (sobre-representado)"][i]}</div>`).join("") +
      `<div class="row muted">Fatia do tipo entre os crimes da área (ou entre todos os BOs, para "Todos os crimes", trânsito e atividade policial) ÷ a mesma fatia na cidade. Mostra perfil, não volume. Mín. ${LQ_MIN} BOs.</div>`;
  }
}
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const sportLabel = () => (state.sport === "run" ? "corrida" : "ciclismo");

// ---------- painel ----------
function renderPanel() {
  if (!view || view.unit !== data.units[state.unit]) return;
  const active = document.querySelector(".tabs button.on").dataset.tab;
  renderScope();
  if (active === "resumo") renderSummary();
  if (active === "tempo") { renderMonthly(); renderHeatmap(); }
  if (active === "relacao") renderScatter();
  if (active === "ranking") renderRanking();
  if (active === "qualidade") renderCoverage();
  if (active === "metodo") renderMethod();
}

function renderScope() {
  const el = document.getElementById("scope"), u = data.units[state.unit];
  const yrs = [...state.years].sort().join(", ");
  const where = state.selected == null ? "<b>Município inteiro</b> (BOs com coordenada)" : `<b>${escapeHtml(u.info[state.selected].nome)}</b><button type="button" id="clear">limpar</button>`;
  el.innerHTML = `${where}<br>${escapeHtml(cap(groupLabel()))} · ${state.via === "all" ? "todos os locais" : state.via === "1" ? "via pública" : "fora da via pública"} · ${yrs}`;
  const b = document.getElementById("clear"); if (b) b.onclick = () => select(null);
}

function renderSummary() {
  const v = view, u = data.units[state.unit], sel = state.selected;
  const groups = groupMatch();
  const total = sel == null ? v.totalGroup : v.count[sel];
  const cards = [];
  const ye = yearsEff();
  roundPanel = sel != null; // qualquer área selecionada
  cards.push([panelN(total), "BOs no recorte"]);
  cards.push([isSmall(total) || roundPanel ? "—" : fmt1.format(total / ye), "média por ano"]);
  if (sel == null) {
    const withS = u.info.map((x, i) => i).filter((i) => v.stravaV[i] > 0);
    const inS = withS.reduce((s, i) => s + v.count[i], 0);
    const areaS = withS.reduce((s, i) => s + u.info[i].area, 0), areaT = u.info.reduce((s, x) => s + x.area, 0);
    cards.push([fmt1.format((100 * inS) / (v.totalGroup || 1)) + "%", `dos BOs em áreas com segmento Strava (${fmt1.format((100 * areaS) / areaT)}% da área)`]);
    const top = [...v.count].sort((a, b) => b - a), n10 = Math.ceil(top.length * 0.05);
    cards.push([fmt1.format((100 * top.slice(0, n10).reduce((s, x) => s + x, 0)) / (v.totalGroup || 1)) + "%", `dos BOs nos 5% de áreas com mais registros`]);
  } else {
    const info = u.info[sel];
    cards.push([fmt2.format(info.area), "km² de área"]);
    cards.push([fmt.format(Math.round(v.stravaV[sel])), `tentativas/ano no trecho Strava mais usado (${sportLabel()})`]);
  }
  document.getElementById("kpis").innerHTML = cards.map(([a, b]) => `<div class="kpi"><div class="v">${a}</div><div class="l">${escapeHtml(b)}</div></div>`).join("");

  const src = sel == null ? v.byGroup : v.selGroup;
  const rows = data.meta.grupos.map((g, i) => ({ label: g.rotulo, value: src[i], crime: g.crime, on: groups.has(i) }));
  barsH("#composition", rows.filter((r) => r.crime).sort((a, b) => b.value - a.value).concat(rows.filter((r) => !r.crime).sort((a, b) => b.value - a.value)));
  const ys = sel == null ? v.byYear : v.selYear;
  barsYear("#yearbars", data.meta.anos.map((y, i) => ({ label: String(y), value: ys[i], partial: y === 2026, on: state.years.has(y) })));
  document.getElementById("year-note").textContent = "2026 vai até " + fmtDate(data.meta.ultimo_dia_2026) + " (parcial). Barras ignoram o filtro de anos; anos fora do filtro ficam esmaecidos. Variações entre anos também refletem mudanças de geocodificação (aba Qualidade)." + (roundPanel ? " Valores de uma área são arredondados a múltiplos de 5 (≈) e 1–2 BOs são suprimidos." : "");
}
const fmtDate = (s) => s ? s.split("-").reverse().join("/") : "?";

function barsH(sel, rows) {
  const el = document.querySelector(sel), W = 400, rowH = 22, H = rows.length * rowH + 8;
  const max = d3.max(rows, (r) => rv(r.value)) || 1, x = d3.scaleLinear([0, max], [0, 112]);
  const svg = d3.create("svg").attr("viewBox", `0 0 ${W} ${H}`);
  const g = svg.selectAll("g").data(rows).join("g").attr("transform", (d, i) => `translate(0,${i * rowH + 4})`);
  g.append("text").attr("x", 0).attr("y", 13).text((d) => d.label + (d.crime ? "" : " *")).attr("fill", (d) => (d.on ? "var(--text-primary)" : "var(--text-muted)"));
  g.append("rect").attr("x", 230).attr("y", 4).attr("height", 12).attr("rx", 2).attr("width", (d) => (isSmall(d.value) ? 2 : Math.max(d.value ? 2 : 0, x(rv(d.value)))))
    .attr("fill", (d) => (!d.crime ? "#5a5a55" : d.on ? "var(--crime)" : "#7a4a33"));
  g.append("text").attr("x", (d) => 236 + (isSmall(d.value) ? 2 : x(rv(d.value)))).attr("y", 14).text((d) => panelN(d.value));
  g.append("rect").attr("width", W).attr("height", rowH).attr("fill", "transparent")
    .on("pointermove", (e, d) => showTip(e, `<b>${panelN(d.value)}</b> BOs<br>${escapeHtml(d.label)}`)).on("pointerleave", hideTip);
  el.replaceChildren(svg.node());
  const n = document.createElement("p"); n.className = "note"; n.textContent = "* fora do total de crimes: trânsito culposo e apreensões medem outra coisa (sinistros e atividade policial)."; el.appendChild(n);
}

function barsYear(sel, rows) {
  const el = document.querySelector(sel), W = 400, H = 150, m = { t: 14, r: 8, b: 22, l: 44 };
  const x = d3.scaleBand(rows.map((r) => r.label), [m.l, W - m.r]).padding(0.35);
  // eixo com teto mínimo de 10: um eixo de 0 a 2 revelaria contagens suprimidas
  const y = d3.scaleLinear([0, Math.max(10, (d3.max(rows, (r) => r.value) || 1) * 1.12)], [H - m.b, m.t]).nice();
  const svg = d3.create("svg").attr("viewBox", `0 0 ${W} ${H}`);
  svg.append("g").attr("class", "grid").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(4).tickSize(-(W - m.l - m.r)).tickFormat("")).call((g) => g.select(".domain").remove());
  svg.append("g").attr("class", "axis").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(4).tickFormat((d) => fmt.format(d))).call((g) => g.select(".domain").remove());
  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${H - m.b})`).call(d3.axisBottom(x).tickSize(0)).call((g) => g.select(".domain").remove());
  const b = svg.selectAll("g.b").data(rows).join("g").attr("class", "b");
  const yv = (d) => (isSmall(d.value) ? 0 : rv(d.value)); // 1–2 não ganham altura exata
  b.append("path").attr("d", (d) => roundTop(x(d.label), y(yv(d)), x.bandwidth(), H - m.b - y(yv(d))))
    .attr("fill", (d) => (d.on ? "var(--crime)" : "#5a3a2a")).attr("opacity", (d) => (d.partial ? 0.6 : 1));
  b.append("text").attr("x", (d) => x(d.label) + x.bandwidth() / 2).attr("y", (d) => y(yv(d)) - 4).attr("text-anchor", "middle").text((d) => (d.value ? panelN(d.value) + (d.partial ? "*" : "") : ""));
  b.append("rect").attr("x", (d) => x(d.label) - 6).attr("width", x.bandwidth() + 12).attr("y", m.t).attr("height", H - m.t - m.b).attr("fill", "transparent")
    .on("pointermove", (e, d) => showTip(e, `<b>${panelN(d.value)}</b> BOs<br>${d.label}${d.partial ? " (jan–set)" : ""}`)).on("pointerleave", hideTip);
  el.replaceChildren(svg.node());
}
function roundTop(x, y, w, h) { const r = Math.min(4, h, w / 2); if (h <= 0) return ""; return `M${x},${y + h}V${y + r}Q${x},${y} ${x + r},${y}H${x + w - r}Q${x + w},${y} ${x + w},${y + r}V${y + h}Z`; }

// Série mensal: município inteiro, com e sem coordenada (2 séries).
function renderMonthly() {
  const groups = groupMatch(), months = [];
  const all = new Map(), mapped = new Map();
  for (const [yi, mi, gi, via, c, n] of data.mensal) {
    if (!groups.has(gi) || !viaOk(via)) continue;
    const key = yi * 12 + mi;
    all.set(key, (all.get(key) || 0) + n);
    if (c) mapped.set(key, (mapped.get(key) || 0) + n);
  }
  const last = data.meta.anos.length * 12 - 3; // até set/2026
  for (let k = 0; k < last; k++) months.push({ date: new Date(data.meta.anos[0] + Math.floor(k / 12), k % 12, 1), all: all.get(k) || 0, mapped: mapped.get(k) || 0 });
  const el = document.getElementById("monthly"), W = 400, H = 190, m = { t: 16, r: 70, b: 22, l: 46 };
  const x = d3.scaleTime(d3.extent(months, (d) => d.date), [m.l, W - m.r]);
  const y = d3.scaleLinear([0, d3.max(months, (d) => d.all) * 1.08 || 1], [H - m.b, m.t]).nice();
  const svg = d3.create("svg").attr("viewBox", `0 0 ${W} ${H}`);
  svg.append("g").attr("class", "grid").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(4).tickSize(-(W - m.l - m.r)).tickFormat("")).call((g) => g.select(".domain").remove());
  svg.append("g").attr("class", "axis").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(4).tickFormat((d) => fmt.format(d))).call((g) => g.select(".domain").remove());
  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${H - m.b})`).call(d3.axisBottom(x).ticks(d3.timeYear.every(1)).tickFormat(d3.timeFormat("%Y")));
  const series = [{ k: "all", label: "Todos os BOs", color: "#3987e5" }, { k: "mapped", label: "Com coordenada", color: "#d95926" }];
  const end = months[months.length - 1];
  // rótulos diretos no fim das linhas, afastados ao menos 13 px para não colidir
  const yAll = y(end.all), yMap = Math.max(y(end.mapped), yAll + 13);
  for (const s of series) {
    svg.append("path").datum(months).attr("fill", "none").attr("stroke", s.color).attr("stroke-width", 2).attr("d", d3.line((d) => x(d.date), (d) => y(d[s.k])));
    svg.append("text").attr("x", W - m.r + 6).attr("y", (s.k === "all" ? yAll - 2 : yMap + 4)).text(s.label).attr("fill", "var(--text-secondary)");
  }
  const cross = svg.append("line").attr("stroke", "#8f8e86").attr("y1", m.t).attr("y2", H - m.b).attr("opacity", 0);
  svg.append("rect").attr("x", m.l).attr("y", m.t).attr("width", W - m.l - m.r).attr("height", H - m.t - m.b).attr("fill", "transparent")
    .on("pointermove", (e) => {
      const [px] = d3.pointer(e), d = months[Math.max(0, Math.min(months.length - 1, d3.bisectCenter(months.map((q) => +q.date), +x.invert(px))))];
      cross.attr("x1", x(d.date)).attr("x2", x(d.date)).attr("opacity", 1);
      showTip(e, `${d3.timeFormat("%m/%Y")(d.date)}<br>${series.map((s) => `<span class="k" style="background:${s.color}"></span><b>${showN(d[s.k])}</b> ${s.label.toLowerCase()}`).join("<br>")}<br>${d.all && !isSmall(d.all) && !isSmall(d.mapped) ? fmt1.format((100 * d.mapped) / d.all) + "% no mapa" : ""}`);
    }).on("pointerleave", () => { cross.attr("opacity", 0); hideTip(); });
  el.replaceChildren(svg.node());
}

function renderHeatmap() {
  const groups = groupMatch(), grid = Array.from({ length: 7 }, () => new Array(24).fill(0));
  let tot = 0;
  for (const [yi, gi, via, d, h, n] of data.hora) {
    if (!groups.has(gi) || !viaOk(via) || !yearOk(yi)) continue;
    grid[d][h] += n; tot += n;
  }
  document.getElementById("heat-note").textContent = `Município inteiro, ${fmt.format(tot)} BOs com hora informada (${fmt1.format(100 * data.meta.hora_disponivel)}% de todos os BOs têm hora). Cada linha é um dia da semana. O filtro de faixa horária não se aplica aqui.`;
  const el = document.getElementById("heatmap"), W = 400, cw = 14.5, ch = 20, m = { t: 6, l: 34, b: 30 };
  const H = m.t + 7 * ch + m.b, max = d3.max(grid.flat()) || 1;
  const color = d3.scaleQuantize([0, max], ["#2a221d", ...SEQ_CRIME]);
  const svg = d3.create("svg").attr("viewBox", `0 0 ${W} ${H}`);
  for (let d = 0; d < 7; d++) {
    svg.append("text").attr("x", 0).attr("y", m.t + d * ch + 14).text(DOW[d]);
    for (let h = 0; h < 24; h++) {
      svg.append("rect").attr("x", m.l + h * (cw + 1)).attr("y", m.t + d * ch).attr("width", cw).attr("height", ch - 2).attr("rx", 2).attr("fill", color(grid[d][h]))
        .on("pointermove", (e) => showTip(e, `<b>${showN(grid[d][h])}</b> BOs<br>${DOW[d]}, ${h}h–${h}h59${isSmall(grid[d][h]) ? "" : ` (${fmt1.format((100 * grid[d][h]) / (tot || 1))}%)`}`)).on("pointerleave", hideTip);
    }
  }
  for (let h = 0; h < 24; h += 3) svg.append("text").attr("x", m.l + h * (cw + 1)).attr("y", m.t + 7 * ch + 12).text(h + "h");
  el.replaceChildren(svg.node());
}

// Relação Strava × crime por área (dispersão log–log + Spearman + quadrantes).
function renderScatter() {
  const u = data.units[state.unit], v = view;
  const pts = u.info.map((info, i) => ({ i, info, s: v.stravaV[i], c: state.measure === "count" ? v.count[i] : v.count[i] / info.area / yearsEff() }))
    .filter((p) => p.s > 0 && p.info.area >= SCATTER_MIN_AREA);
  // ρ e quadrantes usam TODAS as áreas com segmento (inclusive 0, 1 ou 2 BOs: são estatísticas
  // agregadas). O gráfico desenha só áreas com ≥ 3 BOs, para não exibir contagens pequenas.
  const shown = pts.filter((p) => v.count[p.i] >= SUPPRESS);
  const without = u.info.map((info, i) => i).filter((i) => !(v.stravaV[i] > 0) && u.info[i].area >= SCATTER_MIN_AREA);
  const dens = (i) => v.count[i] / u.info[i].area / yearsEff();
  const rho = spearman(pts.map((p) => p.s), pts.map((p) => p.c));
  document.getElementById("scatter-note").textContent =
    `${fmt.format(pts.length)} áreas com segmento de ${sportLabel()} e área ≥ ${fmt2.format(SCATTER_MIN_AREA)} km² (${fmt.format(pts.length - shown.length)} com 0–2 BOs entram no ρ mas não são desenhadas). Eixos em escala log. Spearman ρ = ${isNaN(rho) ? "—" : fmt2.format(rho)}: associação de postos, sem valor-p (a autocorrelação espacial o tornaria otimista; intervalos por bootstrap espacial estão em docs/analises_exploratorias.md). Atenção: o máximo de tentativas/ano cresce com o número de segmentos encontrados na área (ρ ≈ 0,8), e a busca de segmentos foi textual — "sem segmento" significa "não encontrado".`;
  const el = document.getElementById("scatter"), W = 400, H = 300, m = { t: 10, r: 12, b: 38, l: 50 };
  const sx = d3.scaleLog([Math.max(1, d3.min(pts, (p) => p.s) || 1), d3.max(pts, (p) => p.s) || 10], [m.l, W - m.r]).nice();
  const cs = shown.map((p) => p.c);
  const sy = d3.scaleLog([d3.min(cs) || 0.1, d3.max(cs) || 1], [H - m.b, m.t]).nice().clamp(true);
  const svg = d3.create("svg").attr("viewBox", `0 0 ${W} ${H}`);
  const logTick = (d) => (Math.log10(d) % 1 === 0 ? (d >= 1 ? fmt.format(d) : fmt2.format(d)) : "");
  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${H - m.b})`).call(d3.axisBottom(sx).ticks(5).tickFormat(logTick));
  svg.append("g").attr("class", "axis").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(sy).ticks(5).tickFormat(logTick));
  svg.append("text").attr("x", W - m.r).attr("y", H - 4).attr("text-anchor", "end").text(`Strava: tentativas/ano no trecho mais usado →`);
  svg.append("text").attr("x", m.l + 4).attr("y", m.t + 8).text(`↑ ${state.measure === "count" ? "BOs" : "BOs/km²/ano"} (${groupLabel()})`);
  const medS = d3.median(pts, (p) => p.s), medC = d3.median(pts, (p) => p.c);
  if (medS && medC > 0) {
    svg.append("line").attr("x1", sx(medS)).attr("x2", sx(medS)).attr("y1", m.t).attr("y2", H - m.b).attr("stroke", "#4a4a45");
    svg.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", sy(medC)).attr("y2", sy(medC)).attr("stroke", "#4a4a45");
  }
  svg.append("g").selectAll("circle").data(shown).join("circle")
    .attr("cx", (p) => sx(p.s)).attr("cy", (p) => sy(p.c)).attr("r", (p) => (p.i === state.selected ? 6 : 3))
    .attr("fill", (p) => (p.i === state.selected ? "#f0efec" : "#3987e5")).attr("fill-opacity", (p) => (p.i === state.selected ? 1 : 0.45))
    .attr("stroke", "#1a1a19").attr("stroke-width", 0.5);
  // camada de "ponto mais próximo" para o hover
  const delaunay = d3.Delaunay.from(shown, (p) => sx(p.s), (p) => sy(p.c));
  svg.append("rect").attr("x", m.l).attr("y", m.t).attr("width", W - m.l - m.r).attr("height", H - m.t - m.b).attr("fill", "transparent")
    .on("pointermove", (e) => { const [px, py] = d3.pointer(e); const k = delaunay.find(px, py); const p = shown[k]; if (p) showTip(e, `${escapeHtml(p.info.nome)}<br><b>${state.measure === "count" ? areaN(v.count[p.i]) : fmt1.format(areaDens(v.count[p.i], p.info.area))}</b> ${state.measure === "count" ? "BOs" : "BOs/km²/ano"}<br>${fmt.format(Math.round(p.s))} tentativas/ano`); })
    .on("pointerleave", hideTip)
    .on("click", (e) => { const [px, py] = d3.pointer(e); const p = shown[delaunay.find(px, py)]; if (p) select(p.i); });
  el.replaceChildren(svg.node());
  const q = { hh: 0, hl: 0, lh: 0, ll: 0 };
  for (const p of pts) q[(p.c >= medC ? "h" : "l") + (p.s >= medS ? "h" : "l")]++;
  const medWith = d3.median(pts, (p) => dens(p.i)), medWithout = d3.median(without, dens);
  document.getElementById("quadrants").innerHTML = `<div class="q">
    <div><b>${q.hh}</b>muito crime · muito Strava</div><div><b>${q.hl}</b>muito crime · pouco Strava</div>
    <div><b>${q.lh}</b>pouco crime · muito Strava</div><div><b>${q.ll}</b>pouco crime · pouco Strava</div></div>
    <p class="note">Cortes pelas medianas das áreas com segmento. Mediana de densidade (BOs/km²/ano): ${fmt1.format(medWith || 0)} em áreas com segmento × ${fmt1.format(medWithout || 0)} nas ${fmt.format(without.length)} áreas sem segmento coletado. Segmentos se concentram em áreas centrais, de renda alta e com comércio — fatores que também atraem registros; a associação não isola o efeito do esporte.</p>`;
}
function spearman(a, b) {
  if (a.length < 3) return NaN;
  const rank = (arr) => { const idx = arr.map((v, i) => [v, i]).sort((x, y) => x[0] - y[0]); const r = new Array(arr.length); let i = 0; while (i < idx.length) { let j = i; while (j + 1 < idx.length && idx[j + 1][0] === idx[i][0]) j++; for (let k = i; k <= j; k++) r[idx[k][1]] = (i + j) / 2 + 1; i = j + 1; } return r; };
  const ra = rank(a), rb = rank(b), ma = d3.mean(ra), mb = d3.mean(rb);
  let num = 0, da = 0, db = 0;
  for (let i = 0; i < ra.length; i++) { num += (ra[i] - ma) * (rb[i] - mb); da += (ra[i] - ma) ** 2; db += (rb[i] - mb) ** 2; }
  return num / Math.sqrt(da * db);
}

function renderRanking() {
  const u = data.units[state.unit], v = view;
  const key = state.layer === "strava" ? "s" : state.layer === "lq" ? "lq" : "v";
  const val = (i) => (key === "s" ? v.stravaV[i] : key === "lq" ? v.lq[i] : v.value[i]);
  const rows = u.info.map((info, i) => ({ i, info, x: val(i) })).filter((r) => r.x != null && r.x > 0).sort((a, b) => b.x - a.x).slice(0, 25);
  const unitName = state.layer === "strava" ? "tentativas/ano" : state.layer === "lq" ? "QL" : state.measure === "count" ? "BOs" : "BOs/km²/ano";
  document.getElementById("rank-title").textContent = `25 ${state.unit === "dist" ? "distritos" : "células"} com maior valor — ${unitName}`;
  const max = rows.length ? rows[0].x : 1;
  const f = key === "lq" ? fmt2 : key === "s" ? fmt : state.measure === "count" ? fmt : fmt1;
  document.getElementById("ranking").innerHTML = `<table class="rank"><thead><tr><th>#</th><th>Área</th><th style="text-align:right">${unitName}</th><th style="width:90px"></th></tr></thead><tbody>${rows.map((r, k) => `<tr data-i="${r.i}"><td>${k + 1}</td><td>${escapeHtml(r.info.nome)}</td><td style="text-align:right">${key === "v" ? (state.measure === "count" ? areaN(v.count[r.i]) : fmt1.format(areaDens(v.count[r.i], r.info.area))) : f.format(r.x)}</td><td><div class="bar" style="width:${(85 * r.x) / max}px;background:${key === "s" ? "#3987e5" : "var(--crime)"}"></div></td></tr>`).join("")}</tbody></table>
  <p class="note">Densidade em áreas pequenas é instável; o QL exige ≥ ${LQ_MIN} BOs. Clique numa linha para localizar no mapa.</p>`;
  document.querySelectorAll("#ranking tr[data-i]").forEach((tr) => tr.addEventListener("click", () => {
    const i = +tr.dataset.i; select(i);
    gridLayer.eachLayer((l) => { if (l.feature.properties.i === i) map.fitBounds(l.getBounds(), { maxZoom: 14 }); });
  }));
}

function renderCoverage() {
  const ng = data.meta.grupos.length, ny = data.meta.anos.length;
  const all = Array.from({ length: ng }, () => new Array(ny).fill(0)), ok = Array.from({ length: ng }, () => new Array(ny).fill(0));
  // todos os locais (ignora o filtro de via): BOs com endereço vedado raramente têm subtipo "Via Pública"
  for (const [yi, , gi, , c, n] of data.mensal) { all[gi][yi] += n; if (c) ok[gi][yi] += n; }
  const cell = (p) => `<td style="text-align:right;background:rgba(57,135,229,${(p * 0.55).toFixed(2)})">${fmt.format(Math.round(100 * p))}%</td>`;
  document.getElementById("coverage").innerHTML = `<table class="rank"><thead><tr><th>Tipo</th>${data.meta.anos.map((y) => `<th style="text-align:right">${y}</th>`).join("")}</tr></thead><tbody>${data.meta.grupos.map((g, gi) => `<tr><td>${escapeHtml(g.rotulo)}${g.crime ? "" : " *"}</td>${all[gi].map((t, yi) => (t ? cell(ok[gi][yi] / t) : "<td></td>")).join("")}</tr>`).join("")}</tbody></table>`;
  const s = data.meta.strava;
  document.getElementById("quality-notes").innerHTML = `<h3>Strava</h3><p class="note">${fmt.format(s.ids)} IDs coletados; ${s.http_nao_200} sem resposta; ${s.contagem_invalida} com contagem impossível (negativa ou tentativas &lt; atletas); ${fmt.format(s.fora_municipio)} com menos de 90% do traçado no município; ${s.polyline_invalida} sem traçado. Restaram <b>${fmt.format(s.segmentos_validos)}</b> (${Object.entries(s.por_modalidade).map(([k, n]) => `${fmt.format(n)} ${k === "Ride" ? "ciclismo" : "corrida"}`).join(", ")}).</p>
  <h3>SSP</h3><p class="note">Os arquivos são organizados pelo ano de registro; aqui o ano é o do fato, juntando os cinco arquivos. A cobertura de coordenadas melhora de 2022 para 2026 (troca de sistema RDO→SPJ em 2022), então parte da variação entre anos no mapa é técnica. Drogas/armas quase não aparecem em 2022.</p>`;
}

function renderMethod() {
  document.getElementById("method").innerHTML = `
  <h4>O que é cada número</h4>
  <p><b>BO</b>: chave candidata delegacia + número + ano do boletim. Um BO com várias naturezas conta uma vez, no grupo mais grave (violência grave &gt; estupro &gt; roubo de veículo &gt; roubo &gt; carga/banco &gt; lesão dolosa &gt; furto de veículo &gt; furto).</p>
  <p><b>Todos os crimes</b> exclui sinistros de trânsito culposos e apreensões de drogas/porte de arma: estes medem acidentes e atividade policial, não vitimização.</p>
  <p><b>Via pública</b>: subtipo de local "Via Pública" (único campo de local presente em 2022–2026).</p>
  <p><b>BOs/km²/ano</b>: contagem ÷ área da célula recortada pelo limite municipal ÷ anos selecionados (2026 pesa 0,75). Densidade corrige células de borda menores; não é risco por pessoa.</p>
  <p><b>Strava</b>: para cada segmento, tentativas acumuladas ÷ anos desde a criação (corrige o viés de segmentos antigos). Na célula, vale o <i>máximo</i> entre os segmentos que a cruzam — a soma contaria várias vezes a mesma passagem em trechos com segmentos sobrepostos. É um indicador relativo de uso esportivo registrado por usuários do Strava, não uma contagem de pessoas. Corrida e ciclismo nunca são misturados (escalas diferentes). Cuidado: os segmentos vieram de uma busca textual no site; "sem segmento" significa "não encontrado", e áreas com mais segmentos encontrados tendem a ter máximo maior (ρ ≈ 0,8).</p>
  <p><b>Quociente locacional</b>: (BOs do tipo ÷ todos os crimes mapeados da área) ÷ (mesma razão na cidade); para "Todos os crimes", trânsito e atividade policial o denominador é o total de BOs mapeados. Acima de 1 = o tipo pesa mais ali do que na cidade.</p>
  <h4>Por que não há conclusão causal</h4>
  <ul><li>Os contadores do Strava não têm data por tentativa: não dá para dizer quem veio primeiro.</li>
  <li>Usuários do Strava são majoritariamente homens, de renda mais alta e com perfil esportivo; os segmentos concentram-se no centro expandido e na zona oeste.</li>
  <li>Áreas com muito movimento (comércio, transporte, empregos) têm mais alvos e mais testemunhas ao mesmo tempo; mais registros não significam mais risco por pessoa.</li>
  <li>Furto e roubo são subnotificados (vítimas de renda menor registram menos), o que enviesa o mapa.</li></ul>
  <h4>Onde estão os números do artigo</h4>
  <p>Correlações com intervalo por bootstrap espacial, controle de centralidade e de número de segmentos, concentração e tendências por tercil estão em <code>docs/analises_exploratorias.md</code> (gerado por <code>scripts.analyze_explorer</code>). A aba Relação recalcula o ρ para o recorte escolhido, sem intervalo.</p>
  <h4>Privacidade</h4>
  <p>Nenhum ponto ou BO individual é carregado: só contagens agregadas por área, mês ou hora. Na tela, valores de 1–2 BOs são suprimidos depois dos filtros (inclusive no QL, nas barras e nos eixos), e todo número de uma área individual (painel, tooltip, ranking, dispersão) é arredondado a múltiplos de 5, de modo que subtrair partes de um total na mesma tela não revela 1 ou 2 BOs. É uma proteção simples, não anonimização formal: comparar muitas combinações de filtros ainda pode estreitar valores, e as cores do mapa usam as contagens exatas. Os arquivos agregados em <code>data/</code> guardam as contagens exatas para que os filtros somem corretamente; por isso ficam locais e não devem ser publicados. Violência sexual não tem coordenada publicada.</p>`;
}

// ---------- início ----------
async function start() {
  initMap();
  [data.meta, data.mensal, data.hora] = await Promise.all([getJSON("meta.json"), getJSON("mensal.json"), getJSON("hora_semana.json")]);
  const sel = document.getElementById("group");
  sel.innerHTML = `<option value="crime">Todos os crimes</option>` + data.meta.grupos.map((g) => `<option value="${g.id}">${escapeHtml(g.rotulo)}${g.crime ? "" : " *"}</option>`).join("");
  state.group = "roubo"; sel.value = "roubo";
  chips(document.getElementById("years"), data.meta.anos, state.years, (y) => (y === 2026 ? "2026*" : String(y)));
  chips(document.getElementById("periods"), data.meta.faixas, state.periods, (p) => PERIOD_LABEL[p].split(" (")[0]);
  document.getElementById("stamp").textContent = `Dados gerados em ${fmtDate(data.meta.gerado_em_utc.slice(0, 10))}\n*2026 até ${fmtDate(data.meta.ultimo_dia_2026)}`;
  bindControls();
  await refresh(true);
}
start().catch((e) => { document.getElementById("stamp").textContent = "Falha ao carregar dados: " + e.message + ". Abra pelo servidor local."; console.error(e); });
