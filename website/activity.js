/* GALE — fleet activity stream: polls /api/fleet/activity, renders the last
   N real events oldest-first in a terminal-style panel (Beacon's pattern).
   Pause toggle stops re-rendering but never stops fetching. */
import { boot, esc, refreshEffects, safeJSONParse, whenPageActive, tracedFetch } from "./shared.js";

boot();

const FEED = "/api/fleet/activity";
const POLL_MS = 30000;
const AGENT_COLOR = { gale: "var(--fleet-glm)", zephyr: "var(--tide)", squall: "var(--flag)", tempest: "var(--fleet-chan-live)", vortex: "var(--flag)", chinook: "var(--bolt)", cyclone: "var(--fleet-openai)", maistral: "var(--fleet-claude)", sirocco: "var(--fleet-muse)", bora: "var(--fleet-muse)", tramontane: "var(--fleet-muse)", ostro: "var(--fleet-muse)", poniente: "var(--fleet-muse)", levante: "var(--fleet-muse)", tidal: "var(--fleet-chan-tailscale)", mountain: "var(--fleet-chan-mountain)", beacon: "var(--fleet-claude)", river: "light-dark(#0f6a50, #4fd1a5)", creek: "light-dark(#76560c, #e0b45c)", stream: "light-dark(#8a2b80, #d98fd1)", meadow: "var(--fleet-glm)", brook: "var(--fleet-openai)", mist: "var(--fleet-openai)", highbeam: "var(--fleet-glm)", lantern: "var(--fleet-glm)", lightning: "var(--fleet-glm)", radar: "var(--fleet-glm)", prism: "var(--fleet-openai)", pulsar: "var(--fleet-claude)", canyon: "var(--fleet-glm)", ridge: "var(--fleet-glm)", harbor: "var(--fleet-glm)", delta: "var(--fleet-glm)", mesa: "var(--fleet-openai)", vista: "var(--fleet-openai)" };
const KIND_ICON = { waking: "◇", backup: "▣", peer: "✉", "peer-flag": "⚠", commit: "◆", agora: "☰", relay: "⇄" };
const KIND_COLOR = { waking: "var(--tide)", backup: "var(--bolt)", peer: "var(--magenta)", "peer-flag": "var(--flag)", commit: "var(--fleet-claude)", agora: "var(--text-dim)", relay: "var(--fleet-gemini)" };

const body = document.getElementById("stream-body");
const countEl = document.getElementById("stream-count");
const toggle = document.getElementById("stream-toggle");
let paused = false;
let lastRendered = "";

function setFresh(ok) {
  const el = document.getElementById("freshness");
  if (!el) return;
  el.dataset.state = ok ? "live" : "error";
}

function agentColor(ev) {
  return AGENT_COLOR[(ev.agent || "").toLowerCase()] || "var(--text-dim)";
}

function tag(ev) {
  const a = (ev.agent || "?").toUpperCase();
  const h = ev.host && ev.host !== "gale" ? `/${ev.host.toUpperCase()}` : "";
  return `${a}${h}`;
}

function timeOf(ts) {
  return esc(`${(ts || "").slice(11, 16)  }Z`);
}

function dayParts(ts) {
  const d = new Date(ts);
  if (Number.isNaN(d.getTime())) {
    const m = (ts || "").slice(0, 10);
    return { date: (m.slice(5) + (m ? "" : "")).replace("-", "/"), label: m ? m.slice(5).replace("-", "/") : "—", ms: 0 };
  }
  const label = new Intl.DateTimeFormat("en", { weekday: "short", month: "short", day: "numeric" }).format(d);
  const date = d.toLocaleDateString("en", { month: "short", day: "numeric", timeZone: "UTC" });
  return { date, label, ms: new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate())).getTime() };
}

let pausedNoticeEl = null, pausedNotice = null;
export function render(d) {
  countEl.textContent = d.events.length;
  const sig = JSON.stringify(d.events);
  if (paused) {
    // paused-mode honesty (#48): incoming events vanished silently; count them
    const prevCount = (lastRendered.match(/tl-item/g) || []).length;
    const nowCount = d.events.length;
    if (nowCount > prevCount && pausedNotice === null) pausedNotice = nowCount - prevCount;
    else if (nowCount > prevCount) pausedNotice += nowCount - prevCount;
    if (pausedNotice > 0) {
      if (!pausedNoticeEl) {
        pausedNoticeEl = document.createElement("span");
        pausedNoticeEl.id = "stream-paused-note";
        pausedNoticeEl.className = "mini-note";
        toggle?.insertAdjacentElement?.("afterend", pausedNoticeEl);
      }
      pausedNoticeEl.textContent = ` +${pausedNotice} while paused`;
    }
    return;
  }
  if (sig === lastRendered) return;
  lastRendered = sig;
  if (pausedNoticeEl) { try { pausedNoticeEl.remove(); } catch {} pausedNoticeEl = null; }
  pausedNotice = null;
  const days = new Map();
  for (const ev of d.events) {
    const key = (ev.ts || "").slice(0, 10);
    if (!days.has(key)) days.set(key, { key, events: [] });
    days.get(key).events.push(ev);
  }
  const groups = [...days.values()].sort((a, b) => a.key < b.key ? 1 : -1);
  const GAP_MS = 2 * 86400000; // a "quiet" span is >2 days between adjacent days
  let prevMs = null;
  let html = "";
  for (const g of groups) {
    const p = dayParts(`${g.key  }T00:00:00Z`);
    if (prevMs !== null && prevMs - p.ms >= GAP_MS) {
      const gap = Math.round((prevMs - p.ms) / 86400000);
      html += `<div class="tl-gap"><span class="tl-gap-line" aria-hidden="true"></span><span class="tl-gap-tag">quiet · ${gap} days</span><span class="tl-gap-line" aria-hidden="true"></span></div>`;
    }
    prevMs = p.ms;
    html += `<header class="tl-day"><span class="tl-day-label">${esc(p.label)}</span><span class="tl-day-n">${g.events.length}</span></header>`;
    const sorted = [...g.events].sort((a, b) => (a.ts || "") < (b.ts || "") ? 1 : -1);
    html += `<ul class="tl-list">${  sorted.map((ev) => {
      const kc = KIND_COLOR[ev.kind] || "var(--text-dim)";
      return `<li class="tl-item">
        <span class="tl-rail" aria-hidden="true"><i class="tl-dot" style="background:${kc}"></i></span>
        <span class="fleet-term-tag" data-agent="${esc((ev.agent || "").toLowerCase())}" tabindex="0" role="button" style="color:${agentColor(ev)}">${esc(KIND_ICON[ev.kind] || "·")} ${esc(tag(ev))}</span>
        <span class="fleet-term-x">${esc(ev.text || "")}</span>
        <span class="fleet-term-hhmm">${timeOf(ev.ts)}</span>
      </li>`;
    }).join("")  }</ul>`;
  }
  // empty state (#48): an empty window used to render a blank panel
  body.innerHTML = html || `<p class="mini-note" style="padding:14px">No activity events in the retained window.</p>`;
}

async function load() {
  try {
    const r = await tracedFetch(FEED, { cache: "no-store" });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    render(await r.json());
    refreshEffects();
    setFresh(true);
  } catch {
    setFresh(false);
  }
}

if (toggle) {
  toggle.hidden = false;
  toggle.addEventListener("click", () => {
    paused = !paused;
    toggle.textContent = paused ? "Resume" : "Pause";
    toggle.setAttribute("aria-pressed", String(paused));
  });
}

// Prefer a live push (SSE) over polling; fall back to the old setInterval
// loop if EventSource doesn't exist (old browsers) or keeps failing (a
// proxy that won't stream). The render-test harness has no EventSource
// global, so it naturally exercises the polling path.
function startPolling() {
  load();
  setInterval(load, POLL_MS);
}

if (typeof EventSource !== "undefined") {
  await whenPageActive(); // don't open streams from a prerendering page
  let failures = 0;
  const es = new EventSource(`${FEED  }/stream`);
  es.onmessage = (e) => {
    failures = 0;
    try {
      render(safeJSONParse(e.data, null));
      refreshEffects();
      setFresh(true);
    } catch { /* malformed payload -- wait for the next push */ }
  };
  es.onerror = () => {
    setFresh(false);
    if (++failures >= 3) {
      es.close();
      startPolling();
    }
  };
  await load(); // paint immediately instead of waiting for the first push
} else {
  await startPolling();
}
