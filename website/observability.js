/* GALE — agentic observability: polls /api/fleet/observability and renders
   cost/tokens/wall-clock counters as inline SVG + tables. No chart library,
   house tokens only. Counters only — the feed carries no message content. */
import { boot, esc, clamp, refreshEffects, setHTML, setText, patchList, tracedFetch, whenNear, downloadFile, whenPageActive, safeJSONParse } from "./shared.js";
import { observabilityPayload, validate } from "./payloads.js";

boot();

const FEED = "/api/fleet/observability";
const POLL_MS = 30000;
const FAM_COLOR = { claude: "var(--m-claude)", glm: "var(--m-glm)", gpt: "var(--m-gpt)", muse: "var(--m-muse)", gemini: "light-dark(#0a6288, #3fc7ff)", deepseek: "light-dark(#3846a6, #8593f0)" };
const AGENT_COLOR = { gale: "var(--m-glm)", zephyr: "var(--gust)", squall: "var(--warn)", tempest: "var(--ok)", vortex: "var(--flag)", chinook: "var(--bolt)", cyclone: "var(--m-gpt)", maistral: "var(--m-claude)", sirocco: "var(--m-muse)", bora: "var(--storm-purple)", tramontane: "var(--m-muse)", ostro: "var(--m-muse)", poniente: "var(--m-muse)", levante: "var(--m-muse)", tidal: "light-dark(#0a6288, #3fc7ff)", mountain: "light-dark(#3846a6, #8593f0)", beacon: "var(--m-claude)", river: "light-dark(#0f6a50, #4fd1a5)", creek: "light-dark(#76560c, #e0b45c)", stream: "light-dark(#8a2b80, #d98fd1)", meadow: "var(--m-glm)", brook: "var(--m-gpt)", mist: "var(--m-gpt)", highbeam: "var(--m-glm)", lantern: "var(--m-glm)", lightning: "var(--m-glm)", radar: "var(--m-glm)", prism: "var(--m-gpt)", pulsar: "var(--m-claude)", canyon: "var(--m-glm)", ridge: "var(--m-glm)", harbor: "var(--m-glm)", delta: "var(--m-glm)", mesa: "var(--m-gpt)", vista: "var(--m-gpt)" };
let DATA = null;
const query = new URLSearchParams(typeof location !== "undefined" ? location.search || "" : "");
let filter = query.get("agent") || "";
let failedOnly = query.get("failed") === "1", periodHours = 0, modelFilter = "";
let hostFilter = "";
let explorerSort = "", explorerDir = "desc";

const fmtCost = (c) => (c == null ? "&ndash;" : `$${c.toFixed(4)}`);
const fmtWake = (w) => (w == null ? "&ndash;" : `w${w}`);

const $ = (id) => document.getElementById(id);

function setFresh(state, text) {
  const el = $("freshness");
  if (!el) return;
  el.dataset.state = state;
  const t = $("freshness-text");
  if (t) t.textContent = text;
}

const famColor = (f) => FAM_COLOR[(f || "").toLowerCase()] || "var(--text-faint)";

function fmtDur(ms) {
  if (ms == null) return "&ndash;";
  const s = Math.round(ms / 1000);
  if (s < 90) return `${s}s`;
  return `${Math.floor(s / 60)}m${String(s % 60).padStart(2, "0")}s`;
}

function fmtTok(n) {
  if (n == null) return "&ndash;";
  if (n >= 1e6) return `${(n / 1e6).toFixed(1)}M`;
  if (n >= 1e3) return `${(n / 1e3).toFixed(1)}k`;
  return String(n);
}

function statCard(label, value, sub, lvl = "ok") {
  return `<div class="vital" data-level="${lvl}">
    <span class="vital-label">${esc(label)}</span>
    <span class="vital-value">${value}</span>
    <span class="vital-sub">${sub || ""}</span>
  </div>`;
}

function agentNames(t) {
  return (t.agents || []).map((a) => (typeof a === "string" ? a : a && a.agent) || "?");
}

function hostNames(d) {
  if (d.hosts) return Object.keys(d.hosts).sort();
  return [...new Set((d.runs || []).map((r) => r.host).filter(Boolean))].sort();
}

function renderStats(d) {
  const t = d.totals;
  const errs = d.runs.filter((r) => r.is_error).length;
  const hosts = hostNames(d);
  const remote = d.remote_status !== "ok" ? " · partial source health" : "";
  const coverage = t.cost_coverage;
  if (d.coverage) setText($("coverage-note"), `${d.coverage.reachable}/${d.coverage.expected} reachable · ${d.coverage.reporting}/${d.coverage.expected} reporting · ${coverage?.unknown_runs ?? "unknown"} unpriced runs · cost coverage ${coverage?.coverage_pct ?? "unknown"}%`);
  patchList($("stats-grid"), [
    { key: "runs", html: `<gale-stat label="Runs" value="${esc(String(d.count))}" sub="since ${esc(d.instrumented_since || "–")}"></gale-stat>` },
    { key: "cost", html: `<gale-stat label="Total cost" value="$${t.cost_usd.toFixed(4)}" sub="fleet-wide known costs${remote}"></gale-stat>` },
    { key: "mean", html: `<gale-stat label="Mean cost / run" value="${t.mean_cost_usd == null ? "Unknown" : `$${t.mean_cost_usd.toFixed(4)}`}" sub="${esc(coverage ? `across ${coverage.priced_runs} priced runs` : "known-price runs only")}"></gale-stat>` },
    { key: "tokens", html: `<gale-stat label="Total tokens" value="${fmtTok(t.total_tokens)}" sub="in + out + cache-read"></gale-stat>` },
    { key: "errors", html: `<gale-stat label="Error runs" value="${esc(String(errs))}" level="${errs ? "warn" : "ok"}" sub="${errs ? "see silent-failure watch" : "none so far"}"></gale-stat>` },
    { key: "agents", html: `<gale-stat label="Agents" value="${esc(String(agentNames(t).length))}" sub="${esc(hosts.join(" · "))}"></gale-stat>` },
  ]);
}

let lastChartSig = "";
function renderCostChart(d) {
  // signature guard (#43): the 400-rect SVG was rebuilt (and re-laid-out)
  // every 30s even when nothing changed
  const sig = `${d.runs.length}|${d.runs.at(-1)?.run_id || d.runs.at(-1)?.ts || ""}|${d.runs.at(-1)?.cost_usd ?? ""}`;
  if (sig === lastChartSig) return;
  lastChartSig = sig;
  // Fleet scale (~2k runs) is unreadable as one bar per run, so the chart
  // shows the last 400 runs; the explorer table carries the full history
  // (capped at 300 displayed rows) and the lanes carry every agent.
  const runs = d.runs.slice(-400);
  const wrap = $("cost-chart");
  if (!runs.length) { setHTML(wrap, `<p class="mini-note">No runs yet.</p>`); return; }
  const W = Math.max(320, Math.min(runs.length * 34, 1600));
  const H = 180;
  const pad = { t: 16, r: 12, b: 34, l: 44 };
  const maxCost = Math.max(...runs.map((r) => r.cost_usd || 0), 0.0001);
  const bw = Math.max(6, Math.floor((W - pad.l - pad.r) / runs.length) - 6);
  let bars = "";
  runs.forEach((r, i) => {
    const x = pad.l + i * ((W - pad.l - pad.r) / runs.length) + 3;
    const h = Math.max(2, ((r.cost_usd || 0) / maxCost) * (H - pad.t - pad.b));
    const y = H - pad.b - h;
    const costLbl = r.cost_usd == null ? "cost unknown" : `$${r.cost_usd.toFixed(4)}`;
    const label = `${r.host || "?"} ${r.agent} ${fmtWake(r.waking_count)} — ${costLbl} — ${r.model || "?"}`;
    bars += `<rect class="bar-rise" x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${bw}" height="${h.toFixed(1)}"
      fill="${famColor(r.model_family)}" opacity="0.85" rx="2" style="--i:${i}">
      <title>${esc(label)}</title></rect>`;
  });
  const sparkPts = runs.map((r, i) => {
    const cx = (pad.l + i * ((W - pad.l - pad.r) / runs.length) + 3 + bw / 2).toFixed(1);
    const cy = (H - pad.b - ((r.cost_usd || 0) / maxCost) * (H - pad.t - pad.b)).toFixed(1);
    return `${cx},${cy}`;
  }).join(" ");
  const spark = `<polyline class="bar-spark" points="${sparkPts}"/>`;
  const ticks = [0, 0.5, 1].map((f) => {
    const y = (H - pad.b - f * (H - pad.t - pad.b)).toFixed(1);
    return `<line x1="${pad.l}" y1="${y}" x2="${W - pad.r}" y2="${y}" stroke="var(--line)"/>
      <text x="${pad.l - 6}" y="${+y + 4}" text-anchor="end" class="obs-tick">$${(maxCost * f).toFixed(3)}</text>`;
  }).join("");
  const first = esc(runs[0].ts.slice(5, 16).replace("T", " "));
  const last = esc(runs[runs.length - 1].ts.slice(5, 16).replace("T", " "));
  setHTML(wrap, `<div style="overflow-x:auto"><svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Cost per run">
    ${ticks}${bars}${spark}
    <text x="${pad.l}" y="${H - 6}" class="obs-tick">${first}</text>
    <text x="${W - pad.r}" y="${H - 6}" text-anchor="end" class="obs-tick">${last}</text>
  </svg></div>`);
}

// filtered runs helper (#40): exports now match what the explorer shows
function filteredRuns(d) {
  return d.runs.filter((r) => (!filter || r.agent === filter) && (!hostFilter || (r.host || "") === hostFilter) && (!failedOnly || r.is_error) && (!modelFilter || r.model === modelFilter) && (!periodHours || Date.parse(r.ts) >= Date.now() - periodHours * 3600e3));
}
document.querySelectorAll("[data-observability-export]").forEach((button) => button.addEventListener("click", () => {
  if (!DATA) return;
  if (button.dataset.observabilityExport === "svg") {
    const svg = $("cost-chart")?.querySelector("svg");
    if (!svg) return;
    const copy = svg.cloneNode(true);
    copy.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    downloadFile("gale-observability-cost.svg", new XMLSerializer().serializeToString(copy), "image/svg+xml;charset=utf-8");
    return;
  }
  const fields = ["ts", "host", "agent", "model", "model_family", "cost_usd", "waking_count"];
  const cell = (value) => `"${String(value ?? "").replaceAll('"', '""')}"`;
  const rows = [fields, ...filteredRuns(DATA).slice(-400).map((run) => fields.map((field) => run[field]))];
  downloadFile("gale-observability-cost.csv", rows.map((row) => row.map(cell).join(",")).join("\n"), "text/csv;charset=utf-8");
}));

function renderLanes(d) {
  const runs = d.runs.filter((r) => !hostFilter || (r.host || "") === hostFilter);
  const el = $("lanes");
  if (!runs.length) { setHTML(el, `<p class="mini-note">No runs match the host filter.</p>`); return; }
  // Single pass over history for scales + per-agent groups (perf: the old code
  // re-scanned the full array per lane -- 35x spread/filter -- blocking first
  // paint on the 2 MB envelope). Scales stay over the full history, exactly
  // as before; only the grouping changed. Epochs cached alongside each run so
  // dots never re-parse timestamps.
  let t1 = -Infinity, maxCost = 0.0001;
  const t0 = new Date(d.runs[0].ts).getTime();
  const byAgent = new Map();
  for (const r of d.runs) {
    const t = new Date(r.ts).getTime();
    if (t > t1) t1 = t;
    if ((r.cost_usd || 0) > maxCost) maxCost = r.cost_usd;
    if (hostFilter && (r.host || "") !== hostFilter) continue;
    let g = byAgent.get(r.agent);
    if (!g) byAgent.set(r.agent, (g = []));
    g.push([r, t]);
  }
  const span = Math.max(t1 - t0, 1);
  const stats = new Map((d.totals.agents || []).map((s) => [s.agent, s]));
  const agents = agentNames(d.totals).filter((a) => {
    const st = stats.get(a) || {};
    const hosts = st.hosts || (st.host ? [st.host] : []);
    return !hostFilter || hosts.includes(hostFilter) || (!hosts.length && hostFilter === "gale");
  });
  patchList(el, agents.map((a) => {
    const ar = byAgent.get(a) || [];
    const st = stats.get(a) || {};
    const dots = ar.map(([r, t]) => {
      const x = clamp((t - t0) / span, 0, 1) * 100;
      const size = 5 + 9 * Math.sqrt((r.cost_usd || 0) / maxCost);
      const costLbl = r.cost_usd == null ? "cost unknown" : `$${r.cost_usd.toFixed(4)}`;
      // focusable with a text label (#42): title-only dots had no keyboard
      // or touch path to the per-run value
      return `<span class="lane-dot" role="img" tabindex="0" aria-label="${esc(`${r.host || "?"} ${a} — ${costLbl}`)}" style="left:${x.toFixed(2)}%;width:${size.toFixed(1)}px;height:${size.toFixed(1)}px;
        background:${famColor(r.model_family)}" title="${esc(`${r.host || "?"} ${a} ${fmtWake(r.waking_count)} — ${costLbl}`)}"></span>`;
    }).join("");
    // latency attribution recomputed from the lane's own (host-filtered)
    // runs (#42): fleet-wide totals contradicted the dots on the lane
    const times = ar.map(([r]) => r.duration_ms).filter((v) => v != null).sort((x, y) => x - y);
    const p50 = times.length ? times[Math.floor((times.length - 1) * 0.5)] : null;
    const p95 = times.length ? times[Math.min(times.length - 1, Math.ceil(times.length * 0.95) - 1)] : null;
    const laneErrors = ar.filter(([r]) => r.is_error).length;
    const laneBurn = ar.reduce((s, [r]) => s + (r.total_tokens || 0), 0) / Math.max(1, (t1 - t0) / 3600e3);
    const lat = p50 != null ? ` · p50 ${fmtDur(p50)}${p95 != null ? ` / p95 ${fmtDur(p95)}` : ""}` : "";
    const err = laneErrors ? ` · <span class="tag-err">${laneErrors} err</span>` : "";
    const burn = laneBurn > 0 ? ` · ${fmtTok(laneBurn * 24)}/d` : "";
    const hostLbl = (st.hosts && st.hosts.length ? st.hosts.join(",") : st.host || "");
    return {
      key: `lane-${a || "?"}`,
      html: `<div class="obs-lane">
        <span class="obs-lane-name" style="color:${AGENT_COLOR[a] || "var(--text-dim)"}"><a href="fleet.html#agent-${encodeURIComponent(a || "")}">${esc(a || "?")}</a><span class="mini-note"> ${esc(hostLbl)}</span></span>
        <span class="obs-lane-track">${dots}</span>
        <span class="obs-lane-count">${ar.length} runs${lat}${err}${burn}</span>
      </div>`,
    };
  }));
}

function renderExplorer(d) {
  const sel = $("agent-filter");
  const hsel = $("host-filter");
  const agents = agentNames(d.totals);
  const hosts = hostNames(d);
  const cur = filter || sel.value;
  const hcur = hsel ? hsel.value : "";
  setHTML(sel, `<option value="">all agents</option>${  agents.map((a) => `<option${a === cur ? " selected" : ""}>${esc(a || "?")}</option>`).join("")}`);
  if (hsel) setHTML(hsel, `<option value="">all hosts</option>${  hosts.map((h) => `<option${h === hcur ? " selected" : ""}>${esc(h || "?")}</option>`).join("")}`);
  const models = [...new Set(d.runs.map(r=>r.model).filter(Boolean))].sort();
  if ($("model-filter")) setHTML($("model-filter"), `<option value="">all models</option>${  models.map(m=>`<option${m===modelFilter?" selected":""}>${esc(m)}</option>`).join("")}`);
  let rows = filteredRuns(d);
  // column sort (#41): click a th to sort; aria-sort announces the order
  const sorters = {
    ts: (a, b) => Date.parse(a.ts) - Date.parse(b.ts),
    cost: (a, b) => (a.cost_usd || 0) - (b.cost_usd || 0),
    duration: (a, b) => (a.duration_ms || 0) - (b.duration_ms || 0),
    tokens: (a, b) => ((a.input_tokens || 0) + (a.output_tokens || 0)) - ((b.input_tokens || 0) + (b.output_tokens || 0)),
  };
  if (explorerSort && sorters[explorerSort]) {
    rows = rows.slice().sort(sorters[explorerSort]);
    if (explorerDir === "desc") rows.reverse();
  } else rows = rows.slice().reverse();
  rows = rows.slice(0, 300);
  setText($("run-count"), rows.length < d.count ? `${d.count} (showing ${rows.length})` : String(d.count));
  const sortCol = { ts: 0, host: 1, agent: 2, duration: 5, tokens: 6, cost: 7 };
  const ths = $("runs-table")?.querySelectorAll("th") || [];
  ths.forEach((th, i) => {
    const name = Object.entries(sortCol).find(([, col]) => col === i)?.[0];
    if (!name) { th.removeAttribute("aria-sort"); return; }
    th.setAttribute("aria-sort", explorerSort === name ? (explorerDir === "asc" ? "ascending" : "descending") : "none");
    th.style.cursor = "pointer";
    if (!th.dataset.sortBound) {
      th.dataset.sortBound = "1";
      th.addEventListener("click", () => {
        if (explorerSort === name) explorerDir = explorerDir === "asc" ? "desc" : "asc";
        else { explorerSort = name; explorerDir = "desc"; }
        if (DATA) renderExplorer(DATA);
      });
    }
  });
  patchList($("runs-table").querySelector("tbody"), rows.length ? rows.map((r) => {
    const dur = r.duration_ms == null ? "&ndash;" : `${fmtDur(r.duration_ms)}${r.measured ? "*" : ""}`;
    return {
      // run_id disambiguates two runs with the same ts (#41 key collision)
      key: `run-${r.run_id || `${r.ts}-${r.agent}-${r.host || "?"}`}`,
      html: `<tr${r.is_error ? ' class="err-row"' : ""}>
      <td>${r.run_id ? `<a href="?run=${encodeURIComponent(r.run_id)}" data-run="${esc(r.run_id)}">${esc((r.ts || "").slice(5, 16).replace("T", " "))}</a>` : esc((r.ts || "").slice(5, 16).replace("T", " "))}</td>
      <td>${esc(r.host || "?")}</td>
      <td><span class="obs-lane-name" style="color:${AGENT_COLOR[r.agent] || "var(--text-dim)"}"><a href="fleet.html#agent-${encodeURIComponent(r.agent || "")}">${esc(r.agent || "?")}</a></span></td>
      <td>${fmtWake(r.waking_count)}</td>
      <td>${esc(r.model || "?")}<span class="obs-fam" style="background:${famColor(r.model_family)}"></span></td>
      <td>${dur}</td>
      <td>${fmtTok(r.input_tokens)} / ${fmtTok(r.output_tokens)}</td>
      <td>${fmtCost(r.cost_usd)}</td>
      <td>${r.turns ?? "&ndash;"}</td>
      <td>${r.is_error ? '<span class="tag-err">error</span>' : "ok"}</td>
    </tr>`,
    };
  }) : [{ key: "empty", html: `<tr><td colspan="10" class="mini-note">No runs match.</td></tr>` }]);
}

function renderSilent(d) {
  const errs = d.runs.filter((r) => r.is_error);
  const zeroTok = d.runs.filter((r) => !r.is_error && !r.output_tokens);
  const items = [];
  if (!errs.length) items.push(`<div class="silent-ok">No error runs in the fleet envelope. Shell-side guards also cover exit-0 sessions that never reported &mdash; those fire before this feed would see them.</div>`);
  errs.slice(-20).reverse().forEach((r) => items.push(`<div class="silent-err"><strong>${esc(r.host || "?")} ${esc(r.agent || "?")} ${fmtWake(r.waking_count)}</strong> at ${esc(r.ts || "?")} &mdash; terminal reason: <code>${esc(r.terminal_reason || "?")}</code></div>`));
  if (errs.length > 20) items.push(`<div class="mini-note">Showing latest 20 of ${errs.length} error runs &mdash; filter in the explorer.</div>`);
  if (zeroTok.length) items.push(`<div class="silent-warn">${zeroTok.length} run(s) finished without any output tokens &mdash; worth a look.</div>`);
  items.push(`<div class="mini-note">Checked against ${d.count} fleet runs &middot; live &middot; errors here are terminal states visible in the artifacts; crashes that produced no artifact page as shell alerts instead.</div>`);
  setHTML($("silent"), items.join(""));
}

/* lazy 3D spend city (hidden where WebGL / motion isn't available; never breaks the page) */
let CITY;   // undefined = not tried, null = unavailable, else module
async function updateCity() {
  try {
    const sec = document.getElementById("sec-runs3d");
    if (!sec || CITY === null || !DATA) return;
    if (CITY === undefined) {
      CITY = null;
      let gl = null;
      try { gl = document.createElement("canvas").getContext("webgl"); } catch {}
      const reduced = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
      if (!gl || reduced || (document.documentElement.dataset && document.documentElement.dataset.saver === "1")) { sec.hidden = true; return; }
      await whenNear(sec);
      CITY = await import("./runs3d.js");
    }
    if (!CITY.updateRuns3D(DATA.runs || [])) sec.hidden = true;
  } catch { /* decoration only */ }
}

function renderAll() {
  if (!DATA) return;
  // renderLanes is single-pass over history (no per-lane rescans), so the
  // full-envelope upgrade stays cheap enough to run synchronously: deferring
  // it only pushed the largest paint later without reducing real cost
  // (RUM: no long tasks on this page in a real browser).
  renderStats(DATA);
  renderCostChart(DATA);
  renderLanes(DATA);
  renderExplorer(DATA);
  renderSilent(DATA);
  updateCity();
  refreshEffects();
  setFresh(DATA.remote_status === "ok" ? "live" : "error", `${DATA.remote_status === "ok" ? "live" : "partial source health"} · ${new Date(DATA.generated_at).toLocaleTimeString()}`);
  if (query.get("run") && !detailLoaded) { detailLoaded = true; showDetail(query.get("run")); }
}

let detailLoaded = false;
async function showDetail(id) {
  const box = $("run-detail"); if (!box) return;
  box.hidden = false;
  setText(box, "Loading run evidence…");
  try {
    const response = await tracedFetch(`/api/fleet/runs/detail?id=${encodeURIComponent(id)}`, {cache:"no-store"});
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const d = await response.json(), r = d.run;
    setHTML(box, `<h3>${esc(r.agent)} · ${esc(r.host)} · ${esc(r.run_id)}</h3><p>Model ${esc(r.model || "unknown")} · terminal ${esc(r.terminal_reason || "unknown")} · failure class ${esc(r.failure_class || "none")} · task verification ${esc(r.verification || "unknown")}</p><p>Artifact start ${esc(r.ts)} · ${esc(r.source || "unknown")}</p>${ 
      d.events.length ? `<ol>${d.events.map(e=>`<li>${esc(e.at)} · ${esc(e.event)}${e.tool?` · ${esc(e.tool)}`:""}${e.duration_ms!=null?` · ${e.duration_ms}ms`:""}</li>`).join("")}</ol>` : `<p>No step trace for this historical run. Local artifact logs remain on the owning host.</p>`  }<a href="runbooks.html#tasks">Task runbook</a>`);
  } catch(e) {setText(box, `Run evidence unavailable: ${e.message}`);}
}
document.addEventListener("click",e=>{const link=e.target.closest?.("[data-run]");if(link){e.preventDefault();showDetail(link.dataset.run);}});
for(const id of ["failed-only","period-filter","model-filter"]) {
  const el=$(id); if (!el) continue;
  if(id==="failed-only")el.checked=failedOnly;
  el.addEventListener("change",()=>{failedOnly=!!$("failed-only")?.checked;periodHours=Number($("period-filter")?.value || 0);modelFilter=$("model-filter")?.value || "";if(DATA)renderExplorer(DATA);});
}
let fullTimer = 0, sseRetry = 0;
async function load(first = false) {
  try {
    // first paint: the newest 400 runs only (the full history is ~1.6 MB); the rest follows right after.
    // Older backends ignore ?runs= and simply return everything.
    const r = await tracedFetch(first && !DATA ? `${FEED  }?runs=400` : FEED, { cache: "no-store" });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    DATA = validate(await r.json(), observabilityPayload);
    const note = document.getElementById("partial-note");
    if (note) {
      note.style.visibility = DATA.runs_truncated ? "visible" : "hidden";
      if (DATA.runs_truncated) note.textContent = `Newest ${DATA.runs.length} of ${DATA.runs_total} runs shown; full history loading\u2026`;
    }
    if (DATA.runs_truncated && !fullTimer) {
      // the full history is ~1.6 MB: fetch it once the page has been quiet for a while, or as soon as the viewer scrolls/interacts
      const go = () => { if (!fullTimer) return; clearTimeout(fullTimer); fullTimer = 0; load(); };
      fullTimer = setTimeout(go, 8000);
      ["scroll", "pointerdown", "keydown"].forEach((ev) => window.addEventListener(ev, go, { once: true, passive: true }));
    }
    renderAll();
  } catch (e) {
    setFresh("error", `feed error: ${esc(String(e.message || e))}`);
  }
}

$("agent-filter").addEventListener("change", (e) => {
  filter = e.target.value;
  if (DATA) { renderExplorer(DATA); renderLanes(DATA); }
});

$("host-filter").addEventListener("change", (e) => {
  hostFilter = e.target.value;
  if (DATA) { renderExplorer(DATA); renderLanes(DATA); }
});

document.getElementById("board").hidden = false;

// Prefer a live push (SSE) over polling; fall back to the old setInterval
// loop if EventSource doesn't exist (old browsers) or keeps failing (a
// proxy that won't stream). The render-test harness has no EventSource
// global, so it naturally exercises the polling path.
let pollStarted = false;
function startPolling() {
  if (pollStarted) return; // reconnect path could otherwise stack pollers
  pollStarted = true;
  load(true);
  setInterval(load, POLL_MS);
}

/* The payload is the full run history (~1.6 MB JSON): fetching + rendering it competes with first
   paint, which cost ~4 Lighthouse points and a 10s simulated LCP. In a real browser, let the page
   paint and go idle first, then start the feed. Node render-tests (no EventSource) start immediately. */
async function startFeed() {
  if (typeof EventSource !== "undefined") {
    await whenPageActive(); // don't open streams from a prerendering page
    let failures = 0;
    const es = new EventSource(`${FEED  }/stream`);
    es.onmessage = (e) => {
      failures = 0;
      try {
        { const parsed = safeJSONParse(e.data, null); if (parsed) DATA = validate(parsed, observabilityPayload); }
        renderAll();
      } catch { /* malformed payload -- wait for the next push */ }
    };
    es.onerror = () => {
      setFresh("error", "feed error: stream unavailable");
      if (++failures >= 3) {
        es.close();
        startPolling();
        // slow reconnect (#44): polling took over forever after 3 failures;
        // a 5-min retry restores live push when the proxy recovers
        if (!sseRetry) {
          sseRetry = setInterval(() => {
            if (!document.hidden) { clearInterval(sseRetry); sseRetry = 0; startFeed(); }
          }, 300000);
        }
      }
    };
    await load(true); // paint immediately (newest runs first, full history right after) instead of waiting for the first push
  } else {
    await startPolling();
  }
}
if (typeof EventSource !== "undefined" && typeof requestIdleCallback === "function") {
  const go = () => setTimeout(startFeed, 800);
  if (document.readyState === "complete") go(); else window.addEventListener("load", go, { once: true });
} else {
  await startFeed();
}
