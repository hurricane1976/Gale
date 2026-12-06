import { visibleAlerts, isHiddenAlert } from "./alert-filter.js";
import { boot, esc, setHTML, setText, setVitals, tracedFetch, activeInterval, TRACED_FETCH_TIMEOUT_MS } from "./shared.js";
boot();
const $ = (id) => document.getElementById(id);
let busy = false;
let opsNextRefreshAt = 0, opsGeneratedAt = "", opsProblem = "";
let opsLastSuccessAt = 0, opsObservedIntervalS = null;
let severityFilter = "";
let knownIncidentIds = null;
const LIFECYCLE_STAGES = ["investigating","root-caused","remediated","verified"];
const STALE_KINDS = new Set(["agent-stale","agent-missed-wake","inference-collector-stale","inference-monitor-stale"]);
let agentFilter = ""; // "" = all
function paintOpsFreshness() {
  paintRefreshMonitor();
  if (!opsGeneratedAt || !$("ops-freshness")) return;
  const remaining = Math.max(0, Math.ceil((opsNextRefreshAt - Date.now()) / 1000));
  setText($("ops-freshness"), opsProblem
    ? `Monitoring unavailable: ${opsProblem}; last collected ${opsGeneratedAt} · retry in ${remaining}s.`
    : `Collected ${opsGeneratedAt} · next refresh in ${remaining}s`);
}
function paintRefreshMonitor() {
  const el = $("ops-refresh-monitor");
  if (!el) return;
  if (!opsLastSuccessAt) { el.textContent = "Waiting for successful reads…"; return; }
  const age = Math.max(0, Math.floor((Date.now() - opsLastSuccessAt) / 1000));
  const level = opsObservedIntervalS == null ? "unknown" : opsObservedIntervalS <= 40 ? "ok" : opsObservedIntervalS <= 65 ? "warn" : "crit";
  const observed = opsObservedIntervalS == null ? "collecting baseline" : `${opsObservedIntervalS.toFixed(1)}s observed`;
  el.dataset.level = level;
  el.innerHTML = `<div class="refresh-interval-label"><strong>Expected 30s</strong><span>${observed} · last success ${age}s ago · request budget ${Math.round(TRACED_FETCH_TIMEOUT_MS/1000)}s${opsProblem ? " · latest request failed" : ""}</span></div><div class="refresh-interval-track" role="img" aria-label="Expected refresh 30 seconds; observed ${esc(observed)}"><i style="width:${Math.min(100, (opsObservedIntervalS || 0) / 90 * 100)}%"></i><b aria-hidden="true"></b></div>`;
}
function renderIncident(shown, incidents, freshIds) {
  const lifemap = incidents.lifecycle || {};
  return shown.map(a=>{
    const ack=incidents.acknowledgements.find(x=>x.incident_id===a.id);
    const st=(lifemap[a.id]||{}).stage;
    const stale=STALE_KINDS.has(a.kind);
    const idx=st?LIFECYCLE_STAGES.indexOf(st):-1;
    const next=idx>=0 && idx<LIFECYCLE_STAGES.length-1?LIFECYCLE_STAGES[idx+1]:null;
    const canWrite=!!incidents.access.can_write;
    return `<article class="target-card${freshIds && freshIds.has(a.id) ? " incident-arrival" : ""}" data-level="${esc(a.sev)}" data-id="${esc(a.id)}">
      <div class="inc-head"><strong>${esc(a.text)}</strong><span class="inc-sev sev-${esc(a.sev)}">${esc(a.sev).toUpperCase()}</span></div>
      <p class="inc-meta">Owner ${esc(a.owner)} · ${esc(a.host||"fleet")} · agent ${esc(a.agent||"fleet")} · <code title="stable id">${esc(a.id)}</code></p>
      <p class="inc-kind ${stale?"inc-kind--stale":"inc-kind--fail"}">${stale?"Telemetry gap / stale — not necessarily a failure.":"Active failure signal."}${a.note?` ${esc(a.note)}`:""}</p>
      <ol class="lc-track" data-stage="${st||""}">
        ${LIFECYCLE_STAGES.map(s=>{
          const done=idx>=0 && LIFECYCLE_STAGES.indexOf(s)<idx;
          const cur=st===s;
          return `<li class="lc-step${done?" is-done":""}${cur?" is-current":""}"><span class="lc-dot" aria-hidden="true">${done?"✓":""}</span><span class="lc-label">${s}</span></li>`;
        }).join("")}
      </ol>
      ${ack?`<p class="inc-ack">Acknowledged until ${new Date(ack.until*1000).toISOString()}</p>`:""}
      ${canWrite?`<div class="inc-acts"><button type="button" data-ack-key="${esc((`${a.kind}:${a.text}`).slice(0,200))}" data-incident="${esc(a.id)}" data-kind="${esc(a.kind||"")}" data-owner="${esc(a.owner||"gale")}" data-host="${esc(a.host||"")}" data-agent="${esc(a.agent||"")}" data-text="${esc(a.text||"")}" class="btn btn-sm">Acknowledge 4h</button>${next?`<button type="button" data-stage-btn="${esc(next)}" data-id="${esc(a.id)}" class="btn btn-sm primary">Mark ${esc(next)}</button>`:""}${st==="verified"?`<button type="button" data-stage-btn="reset" data-id="${esc(a.id)}" class="btn btn-sm">Reset stage</button>`:""}</div>`:""}
      <p class="inc-links"><a href="${esc(a.runbook||"runbooks.html")}">Runbook</a> · <a href="observability.html?agent=${encodeURIComponent(a.agent||"")}&failed=1">Failed runs</a> · <a href="status.html#alert-strip" data-incident="${esc(a.id)}">Alert strip</a></p>
    </article>`;
  }).join("");
}
function renderSeverityHistogram(alerts = []) {
  const groups = [["", "All"], ["crit", "Critical"], ["warn", "Warning"], ["info", "Info"], ["unknown", "Unknown"]];
  const counts = new Map(groups.map(([key]) => [key, key ? 0 : alerts.length]));
  for (const alert of alerts) { const key = groups.some(([k]) => k === alert.sev) ? alert.sev : "unknown"; counts.set(key, (counts.get(key) || 0) + 1); }
  const max = Math.max(1, ...counts.values());
  setHTML($("ops-severity-hist"), groups.map(([key, label]) => {
    const count = counts.get(key) || 0;
    return `<button type="button" class="ops-severity-filter" data-severity="${key}" aria-pressed="${String(severityFilter === key)}"><span>${label}</span><span class="ops-severity-track" aria-hidden="true"><i style="width:${Math.round(count / max * 100)}%"></i></span><strong>${count}</strong></button>`;
  }).join(""));
}
function renderExporterCoverage(snapshot) {
  const root = $("ops-exporters");
  if (!root) return;
  const nodes = Array.isArray(snapshot?.nodes) ? snapshot.nodes : null;
  if (!nodes) { setHTML(root, '<p>Exporter coverage unknown.</p>'); return; }
  const machines = new Map();
  for (const node of nodes) {
    const key = node.machine || `${node.host || "unknown"}:${node.address || "unknown"}`;
    const group = machines.get(key) || { machine: node.machine || "Machine identity unknown", hosts: new Set(), rows: [] };
    if (node.host) group.hosts.add(node.host);
    group.rows.push(node);
    machines.set(key, group);
  }
  const counts = { up: 0, down: 0, unknown: 0 };
  for (const group of machines.values()) {
    const states = group.rows.map((row) => row.scrape_up);
    const checked = group.rows.map((row) => Date.parse(row.scrape_checked_at || "")).filter(Number.isFinite).sort((a, b) => b - a)[0] || 0;
    group.scrapeAgeMs = checked ? Math.max(0, Date.now() - checked) : Infinity;
    group.scrapeFresh = group.scrapeAgeMs <= 15 * 60 * 1000;
    group.state = !group.scrapeFresh ? "unknown" : states.includes(1) || states.includes(true) ? "up" : states.includes(0) || states.includes(false) ? "down" : "unknown";
    counts[group.state]++;
  }
  const addressCount = nodes.length;
  const summary = `<p class="mini-note">${machines.size} unique machine${machines.size === 1 ? "" : "s"} · ${counts.up} scrape up · ${counts.down} down · ${counts.unknown} unknown · ${addressCount} discovered address${addressCount === 1 ? "" : "es"}</p>`;
  const rows = [...machines.values()].sort((a, b) => a.machine.localeCompare(b.machine)).map((group) => {
    const aliases = group.rows.map((row) => row.address).filter(Boolean);
    const discovered = group.rows.some((row) => row.instrumented);
    const state = group.state;
    const label = state === "up" ? "scrape up" : state === "down" ? "scrape down" : !group.scrapeFresh ? "scrape status stale" : discovered ? "exporter found · scrape unknown" : "exporter not found";
    const detail = aliases.length > 1 ? `${aliases.length} addresses: ${aliases.join(", ")}` : `address ${aliases[0] || "unknown"}`;
    const check = group.rows.map((row) => row.scrape_checked_at).filter(Boolean).sort().at(-1);
    const ageText = Number.isFinite(group.scrapeAgeMs) ? ` · checked ${Math.floor(group.scrapeAgeMs / 60000)}m ago` : " · check time unknown";
    return `<p class="target-card" data-level="${state === "up" ? "ok" : state === "down" ? "crit" : "unknown"}"><strong>${esc([...group.hosts].join(" / ") || "Unknown host")}</strong> · ${esc(group.machine)} <span class="pill" data-level="${state === "up" ? "ok" : state === "down" ? "crit" : "unknown"}">${label}</span><br><span class="mono-dim">${esc(detail)}${check ? ` · scrape checked ${esc(check)}${ageText}` : " · live scrape state not provided"}</span></p>`;
  }).join("");
  setHTML(root, summary + (rows || '<p>No exporter inventory rows.</p>'));
}
// slow-moving feeds get a client TTL (#38): exporter inventory and alert
// history don't change on 30s cadences; refetching them every cycle wasted
// two requests per tick.
const SLOW_TTL = 300e3;
const slowCache = new Map();
async function getSlow(path, fn) {
  const hit = slowCache.get(path);
  if (hit && Date.now() - hit.at < SLOW_TTL) return hit.data;
  const data = await fn().catch(() => null);
  if (data !== null) slowCache.set(path, { at: Date.now(), data });
  return data;
}
async function get(path) {
  // actual timeout now matches the displayed request budget (#34)
  const r = await tracedFetch(path, {cache:"no-store", signal:AbortSignal.timeout(TRACED_FETCH_TIMEOUT_MS + 10000)});
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
}
async function refresh() {
  if (busy) return;
  busy = true;
  try {
    if ($("home-ops-summary") && !$("ops-summary")) {
      const d = await get("/api/fleet/metrics");
      setText($("home-ops-summary"), `${d.coverage.reachable}/${d.coverage.expected} reachable · ${d.coverage.reporting}/${d.coverage.expected} reporting${d.coverage.missing.length ? ` · missing: ${d.coverage.missing.map(a=>a.agent).join(", ")}` : ""} · collected ${d.generated_at}`);
      return;
    }
    const [data, incidents, tasks, exporters, history] = await Promise.all([get("/api/fleet/reliability"), get("/api/fleet/incidents"),get("/api/fleet/tasks"),getSlow("/api/exporter-coverage.json", () => get("/api/exporter-coverage.json")),getSlow("/api/fleet/alerts/history", () => get("/api/fleet/alerts/history"))]);
    // The alert feed proves the Alertmanager Watchdog rule is active. It cannot
    // prove that the remote receiver delivered a notification; keep that
    // distinction visible until a peer-side receipt is available.
    incidents.alerts = visibleAlerts(incidents.alerts); // roster drift is kept off the pages (alert-filter.js)
    if (incidents.count != null) incidents.count = incidents.alerts.length;
    const wd = incidents.watchdog || {};
    const wdEl = $("ops-watchdog");
    if (wdEl) {
      if (wd.active === true) {
        const age = Number.isFinite(wd.age_hours) ? ` · armed for ${wd.age_hours < 1 ? `${Math.round(wd.age_hours * 60)}m` : `${wd.age_hours}h`}` : "";
        setText(wdEl, `Alertmanager Watchdog is firing${age} · external receiver is configured; delivery receipt is not available here.`);
        wdEl.dataset.state = "ok";
      } else if (wd.active === false) {
        setText(wdEl, "External heartbeat NOT firing — the dead-man's switch is disarmed; check Prometheus rule evaluation.");
        wdEl.dataset.state = "crit";
      } else {
        setText(wdEl, "External heartbeat state unknown — Alertmanager unreachable from the collector.");
        wdEl.dataset.state = "unknown";
      }
    }
    const c=data.coverage;
    opsGeneratedAt = data.generated_at;
    const successAt = Date.now();
    if (opsLastSuccessAt) opsObservedIntervalS = (successAt - opsLastSuccessAt) / 1000;
    opsLastSuccessAt = successAt;
    opsNextRefreshAt = Date.now() + 30000;
    opsProblem = "";
    paintOpsFreshness();
    setVitals($("ops-summary"), [["Reachable",`${c.reachable}/${c.expected}`],["Reporting",`${c.reporting}/${c.expected}`],["Incidents",String(incidents.count)],["Task verification",`${data.outcomes.verified_runs} verified`]].map(([name,value])=>`<div class="vital"><span class="vital-label">${esc(name)}</span><span class="vital-value">${esc(value)}</span></div>`).join(""));
    const timeline = (history?.events || []).filter((e) => !isHiddenAlert(e));
    const duration = (ms) => { const mins = Math.max(0, Math.floor(ms / 60000)); return mins < 60 ? `${mins}m` : mins < 1440 ? `${Math.floor(mins / 60)}h ${mins % 60}m` : `${Math.floor(mins / 1440)}d ${Math.floor(mins % 1440 / 60)}h`; };
    // cap the timeline (#39): history grows forever; show the newest 50
    const timelineShown = timeline.slice(-50);
    const timelineOlder = timeline.length - timelineShown.length;
    setHTML($("ops-incident-timeline"), timeline.length ? (timelineOlder > 0 ? `<p class="mini-note">${timelineOlder} older event${timelineOlder === 1 ? "" : "s"} not shown.</p>` : "") + timelineShown.map((event) => {
      const start = Date.parse(event.since || event.ts), end = Date.parse(event.ts);
      const span = event.event === "close" && Number.isFinite(start) && Number.isFinite(end) ? ` · open ${duration(end - start)}` : "";
      const when = Number.isFinite(end) ? new Date(end).toLocaleString() : "time unknown";
      const sev = event.sev || "unknown";
      return `<div class="target-card" data-level="${esc(sev)}"><div class="target-top"><span class="target-name">${esc(event.event || "change")} · ${esc(event.kind || "alert")}</span><span class="pill" data-level="${esc(sev)}">${esc(sev)}</span></div><span class="mono-dim">${esc(when)}${span} · ${esc(event.text || "alert text unavailable")}</span></div>`;
    }).join("") : '<p class="mini-note">No alert changes in the retained history, or the history feed is unavailable.</p>');
    setText($("ops-access"),`${incidents.access.role} access · ${incidents.access.can_write?"acknowledgements enabled":"use an authorized Tailscale user device for controls"}`);
    renderSeverityHistogram(incidents.alerts);
    const lifemap = incidents.lifecycle || {};
    const agents = Array.from(new Set(incidents.alerts.map(a=>a.agent||"fleet")));
    if ($("ops-agent-filter")) {
      // rebuild the select only when the agent set changes (#36): an innerHTML
      // wipe every 30s closed the open dropdown mid-interaction
      const f = $("ops-agent-filter");
      const setKey = `${agents.filter(Boolean).join(",")  }|${incidents.alerts.length}`;
      if (f.dataset.setKey !== setKey) {
        f.dataset.setKey = setKey;
        const sel = f.value;
        f.innerHTML = `<option value="">All agents (${incidents.alerts.length})</option>${ 
          agents.filter(Boolean).map(n=>{
            const n_ = incidents.alerts.filter(a=>(a.agent||"fleet")===n).length;
            return `<option value="${esc(n)}" ${sel===n?"selected":""}>${esc(n)} (${n_})</option>`;
          }).join("") 
          }<option value="__stale" ${sel==="__stale"?"selected":""}>Stale telemetry only</option>` +
          `<option value="__fail" ${sel==="__fail"?"selected":""}>Failed signals only</option>`;
      }
    }
    const currentIncidentIds = new Set(incidents.alerts.map((alert) => alert.id));
    const freshIncidentIds = knownIncidentIds ? new Set([...currentIncidentIds].filter((id) => !knownIncidentIds.has(id))) : new Set();
    knownIncidentIds = currentIncidentIds;
    // partition so "verified" (terminal, muted) incidents don't masquerade as active
    lastIncidents = incidents;
    lastFreshIncidentIds = freshIncidentIds;
    applyFilters();
    setHTML($("ops-missing"),c.missing.length?c.missing.map(a=>`<p><strong>${esc(a.agent)}</strong> · ${esc(a.host)} · ${esc(a.listener_state)}</p>`).join(""):'<p>All active agents report runs.</p>');

    setHTML($("ops-sources"),Object.entries(data.sources).map(([name,s])=>{
      const level = s.state === "ok" ? "ok" : s.state === "degraded" ? "warn" : s.state === "stale" ? "crit" : "unknown";
      const health = s.state === "ok" ? "fresh" : s.state === "degraded" ? "delayed" : s.state === "stale" ? "stale" : "unavailable";
      return `<p class="target-card" data-level="${level}">${esc(name)} <span class="pill" data-level="${level}">${health}</span> · ${s.age_s ?? "unknown"}s since success${s.error ? ` · ${esc(s.error)}` : ""}</p>`;
    }).join(""));
    setText($("ops-cost"),`Known spend $${data.cost.known_daily_average_usd.toFixed(2)}/day · limit $${data.cost.daily_limit_usd} · priced coverage ${data.cost.coverage_pct??"unknown"}% · ${data.cost.unknown_runs} unpriced runs. Local compute/subscriptions excluded.`);
    const b=data.backup;
    setHTML($("ops-backup"),`<p>Archive ${b.backup_age_h??"unknown"}h old · ${esc(b.backup_name||"unknown")}</p><p>Restore ${b.drill_ok==null?"unknown":b.drill_ok?"passed":"failed"} · ${b.drill_age_h??"unknown"}h old · collector ${esc(b.collector.state)}</p>`);
    setHTML($("ops-tasks"),tasks.events.length?tasks.events.slice(-15).reverse().map(e=>`<p><a href="observability.html?run=${encodeURIComponent(e.run_id)}">${esc(e.agent)} ${esc(e.event)}</a> · ${esc(e.at)}${e.tool?` · tool ${esc(e.tool)}`:""}</p>`).join(""):'<p>No instrumented task events yet.</p>');
    renderExporterCoverage(exporters);
  } catch(e) {
    // keep last-good panels with a stale marker (#37): one failed fetch used
    // to blank every panel including the still-relevant incident list
    opsProblem = e.message;
    if (opsGeneratedAt) paintOpsFreshness();
    else setText($("ops-freshness")||$("home-ops-summary"),`Monitoring unavailable: ${e.message}; previous values are stale.`);
    const staleNote = (id, keep = false) => {
      const el = $(id);
      if (!el) return;
      if (keep) { el.dataset.level = "stale"; el.title = `Last refresh failed: ${e.message}`; }
      else { el.dataset.level = "unknown"; setText(el, "Unknown — monitoring feed unavailable."); }
    };
    // incidents are the operator's working state: never blank them
    staleNote("ops-incidents", true);
    for (const id of ["ops-missing","ops-sources","ops-cost","ops-backup","ops-tasks"]) {
      const el = $(id);
      if (el && !el.innerHTML.trim()) { el.dataset.level = "unknown"; setText(el, "Unknown — monitoring feed unavailable."); }
      else if (el) { el.dataset.level = "stale"; el.title = `Last refresh failed: ${e.message}`; }
    }
  } finally {busy=false;}
}
// filters act on the in-memory incident list (#35): the data is already
// here — a network refetch per filter click added ~1-2s latency per click
// and hammered five endpoints. Re-render from last data; mutations still
// refetch. Filter application + render is factored into applyFilters().
let lastIncidents = null, lastFreshIncidentIds = null;
function applyFilters() {
  if (!lastIncidents) return;
  const incidents = lastIncidents;
  renderSeverityHistogram(incidents.alerts);
  const summary = $("ops-filter-summary");
  if (summary) {
    const active = [];
    if (agentFilter) active.push(agentFilter === "__stale" ? "Stale telemetry only" : agentFilter === "__fail" ? "Failed signals only" : `Agent: ${agentFilter}`);
    if (severityFilter) active.push(`Severity: ${severityFilter}`);
    summary.hidden = active.length === 0;
    summary.innerHTML = active.length ? `<span>${active.map(esc).join(" · ")}</span><button type="button" class="btn btn-sm" id="ops-clear-filters">Clear filters</button>` : "";
  }
  const shownAll = incidents.alerts.filter(a=>{
    if (severityFilter && (a.sev || "unknown") !== severityFilter) return false;
    if (agentFilter==="__stale") return STALE_KINDS.has(a.kind);
    if (agentFilter==="__fail") return !STALE_KINDS.has(a.kind);
    if (agentFilter) return (a.agent||"fleet")===agentFilter;
    return true;
  });
  const lifemap = incidents.lifecycle || {};
  const shown = [], muted = [];
  for (const a of shownAll) { ((lifemap[a.id]||{}).stage==="verified" ? muted : shown).push(a); }
  const mutedEl = $("ops-muted-note");
  if (mutedEl) {
    if (muted.length) {
      mutedEl.hidden = false;
      setHTML(mutedEl, `${muted.length} verified (muted) incident${muted.length>1?"s":""} hidden from this list${agentFilter?" (matches the active filter)":""} — re-open for investigation: ${ 
        muted.map(a=>`<span class="inc-muted-pill">${esc(a.agent||a.id)} <button type="button" data-stage-btn="reset" data-id="${esc(a.id)}" class="btn btn-sm inc-unmute">re-open</button></span>`).join(" ")}`);
    } else mutedEl.hidden = true;
  }
  const listEl = $("ops-incidents");
  if (listEl) setHTML(listEl, shown.length?renderIncident(shown, incidents, lastFreshIncidentIds):`<p class="inc-none">No active incidents${agentFilter?" matching this filter":""}.<a href="#" id="inc-clear" class="inc-clear">Clear filter</a></p>`);
}
document.addEventListener("click",async e=>{
  if (e.target.closest("#ops-clear-filters")) { agentFilter=""; severityFilter=""; applyFilters(); return; }
  if (e.target.closest("#inc-clear")) { e.preventDefault(); agentFilter=""; severityFilter=""; applyFilters(); return; }
  const sev = e.target.closest("[data-severity]");
  if (sev) { severityFilter = sev.dataset.severity; applyFilters(); return; }
  const adv=e.target.closest("[data-stage-btn]");
  if (adv) {
    adv.disabled=true;
    try{
      const stage=adv.dataset.stageBtn==="reset"?"reset":adv.dataset.stageBtn;
      const body=stage==="reset"?{incident_id:adv.dataset.id}:{incident_id:adv.dataset.id, stage};
      const r=await tracedFetch("/api/fleet/alerts/lifecycle",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
      if(!r.ok){const j=await r.json().catch(()=>({}));throw new Error(j.error||`HTTP ${r.status}`);}
      await refresh();
    }catch(err){setText($("ops-access"),`Stage update failed: ${err.message}`);}finally{adv.disabled=false;}
    return;
  }
  const b=e.target.closest("[data-ack-key]");if(!b)return;
  b.disabled=true;
  try{
    const r=await tracedFetch("/api/fleet/alerts/acks",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({key:b.dataset.ackKey,incident_id:b.dataset.incident,hours:4})});
    if(!r.ok)throw new Error(`HTTP ${r.status}`);
    // Alertmanager keeps paging until silenced: for Alertmanager-sourced
    // incidents, mirror the ack into a 4h silence (best-effort; the ack
    // itself already saved). Matchers come from the incident's own labels;
    // the alert name is parsed from our own "AM <name>: ..." format.
    let silenceNote="";
    if(b.dataset.kind==="alertmanager"){
      try{
        const matchers=[{name:"owner",value:b.dataset.owner||"gale"}];
        const amName=(b.dataset.text||"").match(/^AM (\S+)/);
        if(amName)matchers.push({name:"alertname",value:amName[1]});
        if(b.dataset.host&&b.dataset.host!=="fleet")matchers.push({name:"host",value:b.dataset.host});
        if(b.dataset.agent&&b.dataset.agent!=="fleet")matchers.push({name:"agent",value:b.dataset.agent});
        const sr=await tracedFetch("/api/fleet/alerts/silences",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({matchers,hours:4,comment:`ack ${b.dataset.incident}`})});
        const sj=await sr.json().catch(()=>({}));
        silenceNote=sj.silenced?" · pager silenced 4h":" · pager NOT silenced (Alertmanager unreachable)";
      }catch{silenceNote=" · pager NOT silenced (silence request failed)";}
    }
    await refresh();
    if(silenceNote)setText($("ops-access"),`Acknowledged 4h${silenceNote}`);
  }catch(e){setText($("ops-access"),`Acknowledgement failed: ${e.message}`);}finally{b.disabled=false;}
});
if ($("ops-agent-filter")) $("ops-agent-filter").addEventListener("change", (e) => { agentFilter = e.target.value; applyFilters(); });
if ($("ops-summary") || $("home-ops-summary")) { refresh(); /* OPS-3 (review 2026-12-06): both timers paused in hidden tabs -- the ops page is the one operators leave open for hours */ activeInterval(refresh, 30000); activeInterval(paintOpsFreshness, 1000); }
