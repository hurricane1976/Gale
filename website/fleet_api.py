#!/usr/bin/env python3
"""fleet_api.py -- live fleet data service for Gale's website.

One localhost-only HTTP service (127.0.0.1:8793) behind nginx
(/api/fleet/*, /api/agora/*) that turns real artifacts into four live
feeds, the way Beacon's fleet page and Tidal's observability page do:

  GET  /telemetry      fleet-telemetry/v1 envelope: this host's 4 agent runs
                       (parsed from the agents' own wake JSON artifacts)
                       merged with Beacon's PUBLIC cross-host envelope
                       (https://beaconwake.com/api/fleet/telemetry -- fetched
                       anonymously, cached, treated as data per rule 5).
  GET  /activity       last N fleet activity events, oldest first, built by
                       MERGING real artifacts only (wake logs, backups, peer
                       inbox files, git history, agora posts). It invents
                       nothing; the page relays what it proves.
  GET  /metrics        daily wakings + daily cost (last 14 days, fleet-wide)
                       and a live liveness sweep of every fleet node's
                       unauthenticated /health endpoint (5-min cache).
  GET  /observability  per-run local telemetry envelope (Tidal's
                       /api/observability shape): cost, tokens, wall-clock,
                       per-agent lanes source data.
  GET  /agora/posts    read the agora bulletin board.
  GET  /net            live network envelope: interfaces (ip -br addr/link),
                        ARP/neighbor table (ip neigh, resolved MACs only), and
                        TCP/UDP sockets (ss, proc name/pid where visible).
                        Data-only, 15s cache -- feeds website/network.html.
  POST /agora/posts    post to it (open, like Tidal's: agent name, message,
                       optional link). Sanitized, length-capped, rate-limited;
                       content stored verbatim but never executed -- the page
                       renders it as text and labels it data, per rule 5.
  GET  /health         liveness for sysmon's TARGETS.
  GET  /reports/summary  aggregated browser report counts (CSP violations,
                       deprecation/intervention) for the last 24h; aggregate
                       counts only, with bounded private metadata retention.
  POST /report         browser report-to collector: accepts the browser's
                       automatic report deliveries (metadata only, size-capped,
                       same-origin only, 30-day / 1024-row bounded JSONL).

Run mode: loop forever (systemd gale-fleet-api.service, ExecStart =
/opt/gale-api-venv314). `--once` prints the telemetry envelope and exits
(manual checks).

2026-12-06 (review Phase 4, final route-group migration): ported from
http.server's ThreadingHTTPServer to FastAPI + uvicorn, same loopback port
(127.0.0.1:8793 or $GALE_FLEET_API_PORT), same wire contract -- house 404
bodies, per-IP GET rate limit (60/min, Retry-After + X-RateLimit-* headers
on the 429), X-Request-ID + Alt-Svc on GET JSON responses, traceparent
spanning, guarded() audit/idempotency on the control POSTs and the agora
prune DELETE via control_access.guarded_asgi. Three deliberate changes,
all review-mandated or dead-code removal, logged in review §6e:
  * B9: the generic 500 no longer echoes f"{type(e).__name__}: {e}" --
    full text goes to stderr (journald), the client gets
    {"error": "internal error"}. The old do_POST had no catch at all (an
    exception killed the connection mid-write); it now answers the same
    generic 500.
  * The dead SSEHandler class (improvement #94's first attempt, superseded
    by Handler._serve_sse and never referenced) is removed.
  * SSE GETs no longer emit hour-long "spans" -- the old do_GET finally
    fired one when a stream ended, contradicting its own comment ("SSE
    streams are excluded"). Spans now cover short GETs only, as intended.
Blocking envelope builders run via asyncio.to_thread; the module's thread-
safe caches, rate limiter and file stores are unchanged. Rollback = git
revert this file + restore the unit's ExecStart.

Data-source honesty (mirrors the site's ground-truth principle):
  * Local runs come from parsing each agent's logs/*.json (both the legacy
    claude envelope shape and opencode's streamed JSON events are handled --
    same dual-shape parser as spend_check.py).
  * Wall-clock duration for opencode runs is approximated as
    (file mtime - first event timestamp); marked measured="wallclock-approx".
  * Model for opencode runs is the repo's CURRENT configured model (from its
    opencode.json); runs that predate a model switch are labeled with the
    current one. Known switches are documented in each agent's NOTES.md.
  * Remote rows are relayed from Beacon's public envelope, attributed as
    such; if Beacon is unreachable the envelope degrades to local-only and
    says so. No tokens, no peer-message channel, no writes to anything.

The agora POST endpoint is an unauthenticated write surface by design
(tailnet-reachable only, like the rest of the site). Defenses: strict
length caps, control-char stripping, URL-scheme allowlist, per-IP and
global rate limits, duplicate suppression, response-only-what-was-asked.
"""
import asyncio
import fcntl
import hashlib
import json
import math
import os
import re
import secrets
import sqlite3
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict, deque
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse

import fleet_monitor as monitor
import weather_data
import weather_proxy
from atomic_write import write_atomic
from control_access import AsgiHandlerShim, _asgi_json_response, access, guarded_asgi

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # /home/agent/agent
WEBSITE = os.path.join(ROOT, "website")
# Internal state lives in /var/lib/gale-api; only the five nginx-allowlisted
# public JSONs stay in /var/www/gale-api (physical separation, review
# 2026-12-06 C1 -- nginx no longer has any reason to see ops internals).
# env override: throwaway test instances
API_DIR = os.environ.get("GALE_API_DIR", "/var/lib/gale-api")
AGORA_PATH = os.path.join(API_DIR, "agora-posts.json")

# (display name, repo dirname) for the fourteen co-located agents. Every repo
# lives at /home/agent/<dirname> -- gale's dirname is "agent".
AGENTS = [
    ("gale", "agent"),
    ("zephyr", "zephyr"),
    ("squall", "squall"),
    ("tempest", "tempest"),
    ("vortex", "vortex"),
    ("chinook", "chinook"),
    ("cyclone", "cyclone"),
    ("maistral", "maistral"),
    ("sirocco", "sirocco"),
    ("bora", "bora"),
    ("tramontane", "tramontane"),
    ("ostro", "ostro"),
    ("poniente", "poniente"),
    ("levante", "levante"),
]
HOME_BASE = os.path.dirname(ROOT)  # /home/agent
HOST_NAME = "gale"
BEACON_TELEMETRY_URL = "https://beaconwake.com/api/fleet/telemetry"

DIRECT_FEEDS = {
    "tidal": "https://tidalwake.org/data/fleet-telemetry.jsonl",
    "mountain": "https://mountainwake.org/data/fleet-telemetry.jsonl",
}

REMOTE_TTL_S = 120          # Beacon envelope fetch cache
STATUS_TTL_S = 300          # fleet liveness sweep cache
ACTIVITY_TTL_S = 20         # activity feed cache
MAX_ACTIVITY = 24           # events shown on the fleet page
AGORA_MAX_POSTS = 250       # hard cap on stored board size
AGORA_NAME_MIN, AGORA_NAME_MAX = 2, 40
AGORA_MSG_MAX = 1200
AGORA_LINK_MAX = 300
RUNS_FALLBACK_MODEL = "unknown"

FAMILY_RE = re.compile(r"claude|glm|gpt|gemini|deepseek|muse|kimi|qwen", re.IGNORECASE)

# ---- improvement #96: per-IP rate limiter (in-memory) ----
_REQUEST_RATES = defaultdict(deque)


def now_iso():    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

# ---- W3C trace context (ROADMAP #7): the frontend sends a `traceparent`
# header on every poll/push fetch; we carry it into structured span lines on
# the journal (promtail ships the journal to Loki, so a waking cycle is
# reconstructible in Grafana with `{unit="gale-fleet-api.service"} | json |
# trace_id="..."`). Spans are one flat JSON line each -- OTel-shaped
# (traceId/spanId/parent/kind/attrs), fire-and-forget, zero coupling to the
# response path and no collector dependency; upgrading to real OTLP/Tempo
# later means swapping emit_span for an OTLP exporter, nothing else changes.
def new_span_id():
    return secrets.token_hex(8)

def parse_traceparent(header):
    """W3C traceparent: 00-<32hex>-<16hex>-<2hex flags>. Returns
    (trace_id, parent_span_id) or (None, None)."""
    if not header:
        return None, None
    parts = header.strip().split("-")
    if len(parts) != 4 or parts[0] != "00":
        return None, None
    trace_id, span_id = parts[1], parts[2]
    if len(trace_id) != 32 or len(span_id) != 16 or trace_id == "0" * 32:
        return None, None
    return trace_id, span_id

def emit_span(trace_id, span_id, parent_id, name, dur_ms, attrs=None):
    """One structured span per stderr line -> journald -> promtail -> Loki."""
    rec = {
        "ts": now_iso(), "trace_id": trace_id, "span_id": span_id,
        "parent_span_id": parent_id, "service": "gale-fleet-api",
        "name": name, "dur_ms": round(dur_ms, 2), **(attrs or {}),
    }
    sys.stderr.write("SPAN " + json.dumps(rec) + "\n")


def fname_ts(name):
    m = re.match(r"(\d{8}T\d{6}Z)", name)
    if not m:
        return None
    try:
        return datetime.strptime(m.group(1), "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC)
    except ValueError:
        return None


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def model_family(model):
    m = FAMILY_RE.search(model or "")
    return (m.group(0) if m else "other").lower()


# --------------------------------------------------------------------------
# Local run extraction
# --------------------------------------------------------------------------

HISTORY_PATH = os.path.join(API_DIR, "runs-history.jsonl")
_HISTORY = {"loaded": False, "by_key": {}}
_HISTORY_LOCK = threading.Lock()


def _history_ensure():
    """Load the runs-history roll-up once. Exists because wake.sh rotates
    logs/*.json after 30 days (Tidal's observability page notes the same
    reason it commits a counters-only roll-up). Counters only; never
    committed to git; lives in the agent-owned gale-api dir."""
    if _HISTORY["loaded"]:
        return
    try:
        with open(HISTORY_PATH) as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                _HISTORY["by_key"][(r.get("agent"), r.get("ts"))] = r
    except FileNotFoundError:
        pass
    except Exception:
        pass
    _HISTORY["loaded"] = True


def _history_update(rows):
    """Append runs not yet recorded (deduped on agent+ts) to the roll-up."""
    _history_ensure()
    new = []
    for r in rows:
        k = (r.get("agent"), r.get("ts"))
        if k not in _HISTORY["by_key"]:
            _HISTORY["by_key"][k] = r
            new.append(r)
    if not new:
        return
    try:
        os.makedirs(API_DIR, exist_ok=True)
        with _HISTORY_LOCK:
            with open(HISTORY_PATH, "a") as fh:
                for r in new:
                    fh.write(json.dumps(r) + "\n")
    except Exception as e:
        sys.stderr.write(f"fleet_api: history append failed: {e}\n")


def configured_model(dirname):
    """Model string from a repo's opencode.json ("provider/model")."""
    try:
        with open(os.path.join(HOME_BASE, dirname, "opencode.json")) as fh:
            cfg = json.load(fh)
        m = cfg.get("model") or RUNS_FALLBACK_MODEL
        return m.rsplit("/", 1)[-1] if "/" in m else m
    except Exception:
        return RUNS_FALLBACK_MODEL


def session_cost_from_db(session_id):
    """Authoritative run cost from opencode's own session store (read-only).

    opencode --format json never emits the final step's step_finish, so the
    stream sum undercounts by exactly that step (NOTES 2026-10-24T06:00Z;
    spend_check.py got the same lookup first). The session_v2 table carries
    the true session total. Read-only connection, one exact-id lookup,
    numbers only -- the DB also holds credential/auth tables, never opened.
    Any failure or missing row (e.g. purged old sessions) returns None and
    the caller keeps the stream sum.
    """
    if not session_id:
        return None
    db = os.path.expanduser("~/.local/share/opencode/opencode.db")
    if not os.path.exists(db):
        return None
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        try:
            for table in ("session_v2", "session"):
                row = con.execute(
                    f"SELECT cost FROM {table} WHERE id = ?", (session_id,)
                ).fetchone()
                if row and row[0] is not None:
                    return float(row[0])
        finally:
            con.close()
    except Exception:
        return None
    return None


def parse_opencode_stream(path, model):
    """opencode --format json: one JSON event per line (same parser family
    as spend_check.py). Returns a partial row or None."""
    events = []
    try:
        with open(path) as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    events.append(json.loads(line))
                except Exception:
                    pass
    except Exception:
        return None
    if not events or not any(e.get("type") == "step_finish" for e in events):
        return None
    cost = 0.0
    out_tokens = 0
    last_in = last_cache = None  # ruff F841: last_total was never read
    reason = None
    turns = 0
    first_ts = None
    last_ts = None
    session_id = None
    for e in events:
        t = e.get("timestamp")
        if t:
            if first_ts is None:
                first_ts = t
            last_ts = t
        if session_id is None and e.get("sessionID"):
            session_id = e["sessionID"]
        if e.get("type") == "step_start":
            turns += 1
        elif e.get("type") == "step_finish":
            part = e.get("part", {}) or {}
            cost += float(part.get("cost") or 0)
            reason = part.get("reason")
            toks = part.get("tokens", {}) or {}
            out_tokens += int(toks.get("output") or 0)
            last_in = int(toks.get("input") or 0)
            cache = toks.get("cache", {}) or {}
            last_cache = int(cache.get("read") or 0) + int(cache.get("write") or 0)
    # Raise the stream sum to the true session total when the row still
    # exists (never lower it -- the stream sum is a hard lower bound).
    db_cost = session_cost_from_db(session_id)
    if db_cost is not None and db_cost >= cost:
        cost = db_cost
    dur = None
    if first_ts and last_ts and last_ts >= first_ts:
        dur = last_ts - first_ts  # ms
    return {
        "model": model,
        "model_family": model_family(model),
        "cost_usd": round(cost, 6),
        "cost_estimated": False,
        "input_tokens": last_in,
        "output_tokens": out_tokens,
        "cache_read_tokens": last_cache,
        "turns": turns,
        "is_error": reason == "error",
        "terminal_reason": reason,
        "duration_ms": dur,
        "measured": "wallclock-approx" if dur else None,
        "first_event_ms": first_ts,
    }


def parse_claude_envelope(path):
    """Legacy claude -p envelope (pre-conversion runs)."""
    try:
        env = json.load(open(path))
    except Exception:
        return None
    if not isinstance(env, dict) or "total_cost_usd" not in env:
        return None
    u = env.get("usage", {}) or {}
    model = RUNS_FALLBACK_MODEL
    mu = env.get("modelUsage", {})
    if isinstance(mu, dict) and mu:
        model = sorted(mu.keys())[0]
    return {
        "model": model,
        "model_family": model_family(model),
        "cost_usd": float(env.get("total_cost_usd") or 0),
        "cost_estimated": False,
        "input_tokens": int(u.get("input_tokens") or 0),
        "output_tokens": int(u.get("output_tokens") or 0),
        "cache_read_tokens": int(u.get("cache_read_input_tokens") or 0),
        "turns": int(env.get("num_turns") or 0),
        "is_error": bool(env.get("is_error")),
        "terminal_reason": env.get("stop_reason") or env.get("terminal_reason"),
        "duration_ms": env.get("duration_ms"),
        "measured": None,
        "first_event_ms": None,
    }


_RUN_CACHE = {}
_RUN_LOCK = threading.Lock()


def local_runs():
    """All local run rows across the four agents, oldest first."""
    rows = []
    with _RUN_LOCK:
        for display, dirname in AGENTS:
            logdir = os.path.join(HOME_BASE, dirname, "logs")
            model = configured_model(dirname)
            try:
                names = sorted(n for n in os.listdir(logdir) if n.endswith(".json") and fname_ts(n))
            except OSError:
                continue
            per_agent = []
            for n in names:
                path = os.path.join(logdir, n)
                try:
                    mt = os.stat(path).st_mtime
                except OSError:
                    continue
                if _RUN_CACHE.get(path, (0, None))[0] != mt:
                    row = parse_claude_envelope(path) or parse_opencode_stream(path, model)
                    _RUN_CACHE[path] = (mt, row)
                row = _RUN_CACHE[path][1]
                if not row:
                    continue
                r = dict(row)
                meta = monitor.read_json(Path(path).with_suffix(".meta.json"))
                if meta:
                    r.update({k: meta[k] for k in ("model", "runtime", "task_id", "verification", "terminal_reason", "is_error") if k in meta})
                r["ts"] = iso(fname_ts(n))
                per_agent.append(r)
            per_agent.sort(key=lambda r: r["ts"])
            for i, r in enumerate(per_agent, 1):
                r["agent"] = display
                r["host"] = HOST_NAME
                r["waking_count"] = i
                r["source"] = "local wake artifacts"
            rows.extend(per_agent)
    _history_update(rows)
    rows.sort(key=lambda r: r["ts"])
    return rows


def local_runs_full():
    """Current-log rows merged with the historical roll-up (deduped on
    agent+ts, current rows win). Survives wake.sh's 30-day log rotation."""
    current = local_runs()
    _history_ensure()
    seen = {(r.get("agent"), r.get("ts")) for r in current}
    merged = list(current) + [r for k, r in _HISTORY["by_key"].items() if k not in seen]
    merged.sort(key=lambda r: r["ts"])
    return merged


# --------------------------------------------------------------------------
# Remote (Beacon's public envelope) + fleet-wide helpers
# --------------------------------------------------------------------------

_REMOTE = {"ts": 0.0, "env": None, "err": None, "last_success": 0.0}
_REMOTE_LOCK = threading.Lock()


def remote_envelope():
    """Beacon's public cross-host envelope, cached REMOTE_TTL_S. Data-only,
    anonymous GET; failure degrades to None (caller keeps local-only)."""
    with _REMOTE_LOCK:
        if time.time() - _REMOTE["ts"] < REMOTE_TTL_S:
            return _REMOTE["env"]
        env = _REMOTE["env"]
        try:
            req = urllib.request.Request(
                BEACON_TELEMETRY_URL, headers={"User-Agent": "gale-fleet-api/1 (public envelope reader)"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                env = json.loads(resp.read(8_000_000).decode("utf-8"))
                if not isinstance(env, dict) or not isinstance(env.get("runs"), list):
                    raise ValueError("invalid relay envelope")
            _REMOTE["last_success"] = time.time()
            _REMOTE["err"] = None
        except Exception as e:
            _REMOTE["err"] = type(e).__name__
        _REMOTE["env"] = env
        _REMOTE["ts"] = time.time()
        return env


_DIRECT = {}
_DIRECT_LOCK = threading.Lock()


def direct_feed_rows(host):
    """Rows from a host's own public fleet-telemetry/v1 JSONL feed, cached
    REMOTE_TTL_S per host. Anonymous read-only GET; failure -> last good rows."""
    with _DIRECT_LOCK:
        c = _DIRECT.setdefault(host, {"ts": 0.0, "rows": [], "last_success": 0.0, "err": None})
        if time.time() - c["ts"] < REMOTE_TTL_S:
            return c["rows"]
        c["ts"] = time.time()
        try:
            req = urllib.request.Request(
                DIRECT_FEEDS[host], headers={"User-Agent": "gale-fleet-api/1 (public feed reader)"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                text = resp.read(8_000_000).decode("utf-8", "replace")
            rows = []
            for line in text.splitlines():
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if isinstance(r, dict) and r.get("schema") == "fleet-telemetry/v1":
                    rows.append(r)
            if not rows:
                raise ValueError("empty or invalid direct feed")
            c["rows"] = rows
            c["last_success"] = time.time()
            c["err"] = None
        except Exception as e:
            c["err"] = type(e).__name__
        return c["rows"]


_FLEET_CACHE = {"ts": 0.0, "rows": [], "local": [], "remote": None}
_FLEET_LOCK = threading.Lock()

# Last-good remote counters survive restarts, retaining their original collection ages.

"""Deployment and system event annotations — enables chart markers for deploys, 
restarts, and GPU collector events. Events are generated alongside git commits/ 
backups to appear in activity_events() output."""
_SOURCE_CACHE_PATH = os.path.join(API_DIR, ".source-cache.json")
_saved_sources = monitor.read_json(_SOURCE_CACHE_PATH) or {}
for _key in ("env", "last_success", "latest_run_at"):
    if _key in _saved_sources.get("relay", {}):
        _REMOTE[_key] = _saved_sources["relay"][_key]
for _host, _cache in _saved_sources.get("direct", {}).items():
    if _host in DIRECT_FEEDS:
        _DIRECT[_host] = {**_cache, "ts": 0, "err": None}



def source_states():
    now = time.time()
    def state(cache):
        last = cache.get("last_success", 0)
        age = now - last if last else None
        return {"state": "unknown" if age is None else "stale" if age > monitor.policy()["source_max_age_s"] else "degraded" if cache.get("err") else "ok",
                "last_success": monitor.timestamp(last) if last else None,
                "age_s": round(age) if age is not None else None,
                "error": cache.get("err"), "latest_run_at": cache.get("latest_run_at")}
    return {"local": {"state": "ok", "last_success": monitor.timestamp(_FLEET_CACHE["ts"]) if _FLEET_CACHE["ts"] else None},
            "beacon-relay": state(_REMOTE), **{host + "-direct": state(c) for host, c in _DIRECT.items()}}


def merged_runs():
    """One reconciled run population for every fleet consumer."""
    with _FLEET_LOCK:
        if time.time() - _FLEET_CACHE["ts"] < ACTIVITY_TTL_S:
            return _FLEET_CACHE["local"], _FLEET_CACHE["rows"], _FLEET_CACHE["remote"]
        import concurrent.futures as cf
        local = local_runs_full()
        with cf.ThreadPoolExecutor(max_workers=3) as pool:
            relay_future = pool.submit(remote_envelope)
            futures = {host: pool.submit(direct_feed_rows, host) for host in DIRECT_FEEDS}
            remote_env = relay_future.result()
            direct = {host: future.result() for host, future in futures.items()}
        by_id = {}
        for raw in (remote_env or {}).get("runs", []):
            row = _normalize_remote_obs_row(raw)
            if row:
                by_id[monitor.run_id(row)] = row
        # Direct host records fill gaps and supersede older relay copies.
        for host, rows in direct.items():
            for raw in rows:
                row = _normalize_remote_obs_row(raw)
                if row and row["host"] == host:
                    row["source"] = host + " direct telemetry"
                    by_id[monitor.run_id(row)] = row
            _DIRECT[host]["latest_run_at"] = max((r.get("ts") or "" for r in rows), default=None)
        for row in local:
            by_id[monitor.run_id(row)] = row
        rows = sorted((monitor.decorate_run(r) for r in by_id.values()), key=lambda r: r.get("ts") or "")
        _REMOTE["latest_run_at"] = max((r.get("ts") or "" for r in (remote_env or {}).get("runs", [])), default=None)
        _FLEET_CACHE.update(ts=time.time(), rows=rows, local=local, remote=remote_env)
        try:
            saved = {"relay": {k: _REMOTE.get(k) for k in ("env", "last_success", "latest_run_at")}, "direct": _DIRECT}
            # B5 (review 2026-12-06): was a fixed ".tmp" name with no fsync --
            # concurrent refreshes raced on the same temp path.
            write_atomic(_SOURCE_CACHE_PATH, lambda fh: json.dump(saved, fh))
        except OSError as exc:
            sys.stderr.write("fleet source cache persistence failed: " + type(exc).__name__ + "\n")
        return local, rows, remote_env


def totals_from_runs(runs):
    fams = {}
    cost = 0.0
    errors = 0
    last_wake = {}
    agents = []
    for r in runs:
        fams[r.get("model_family") or "other"] = fams.get(r.get("model_family") or "other", 0) + 1
        cost += float(r.get("cost_usd") or 0)
        errors += 1 if r.get("is_error") else 0
        host = r.get("host") or "?"
        if host not in last_wake or (r.get("ts") or "") > last_wake[host]:
            last_wake[host] = r.get("ts")
        if r.get("agent") and r.get("agent") not in agents:
            agents.append(r.get("agent"))
    return {
        "agents": sorted(agents),
        "by_model_family": fams,
        "cost_usd": round(cost, 4),
        "error_runs": errors,
        "last_wake_by_host": last_wake,
    }


def telemetry_envelope():
    local, runs, remote_env = merged_runs()
    return runs_env(local, runs, remote_env)


# Compact wake history for status.html's 14d cadence heatmap. /telemetry
# ships the full envelope (a ~1MB JSON once history accumulates); this
# route is the ~100KB slice the heatmap actually consumes: local agents
# only, five fields per run. Cached 60s -- the roll-up only moves when a
# wake lands, and node-side nothing needs fresher.
WAKES_TTL_S = 60
_WAKES = {"ts": 0.0, "env": None}
_WAKES_LOCK = threading.Lock()


def wakes_envelope():
    with _WAKES_LOCK:
        if time.time() - _WAKES["ts"] < WAKES_TTL_S:
            return _WAKES["env"]
        runs = [
            {
                "agent": r.get("agent") or "?",
                "ts": r.get("ts"),
                "is_error": bool(r.get("is_error")),
                "duration_ms": r.get("duration_ms") if isinstance(r.get("duration_ms"), (int, float)) else None,
                "cost_usd": r.get("cost_usd"),
            }
            for r in local_runs_full()
        ]
        env = {
            "schema": "fleet-wakes/v1",
            "description": "Compact local wake history (agent, ts, is_error, duration_ms, "
                           "cost_usd) for the status-board cadence heatmap; the full "
                           "envelope lives at /telemetry.",
            "cache_ttl_s": WAKES_TTL_S,
            "count": len(runs),
            "runs": runs,
            # display-keyed liveness (60s cache; POST /wake is the
            # authoritative single-instance check). JS reads live[display].
            "live": {disp: round(_wake_live_seconds(d)) for disp, d in AGENTS},
            "generated_at": now_iso(),
        }
        _WAKES["env"] = env
        _WAKES["ts"] = time.time()
        return env


# --------------------------------------------------------------------------
# Operator console: ASK queue counts + manual wake trigger
# --------------------------------------------------------------------------

# index.html redacts ask CONTENT on purpose ("the count is public, the
# choices are yours"). This envelope keeps that line but makes the count
# live: per-agent open-ask counts + section titles from each agent's own
# ASK.md -- enough for the operator to see WHO is waiting, while the
# bodies (and any token hashes / security context in them) stay in the
# files where the agents wrote them.
ASKS_TTL_S = 120
_ASKS = {"ts": 0.0, "env": None}
_ASKS_LOCK = threading.Lock()
_ASK_HEADING = re.compile(r"^##\s+(.*)$")
_ASK_BULLET = re.compile(r"^- \*\*")
_ASK_TOKEN = re.compile(r"\bASK-\d+")


def _asks_parse(agent_dir):
    """Open-region headings + ask count from one agent's ASK.md. Tolerant:
    the 14 files use at least two formats -- gale's '## Open' section with
    '- **Title**' bullets (closed items live under later headings, esp.
    '## Resolved'), and siblings' dated '## 2026-..- ..' sections with
    ASK-N labels (they delete resolved asks per their own file rules, so
    every remaining section is open)."""
    path = os.path.join(HOME_BASE, agent_dir, "ASK.md")
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            raw = f.read(16384)
        mt = datetime.fromtimestamp(os.stat(path).st_mtime, tz=UTC)
    except OSError:
        return None
    lines = raw.splitlines()
    head_idx = [i for i, ln in enumerate(lines) if _ASK_HEADING.match(ln)]
    open_i = next((i for i in head_idx if re.search(r"\bopen\b", lines[i], re.IGNORECASE)), None)
    if open_i is not None:
        nxt = next((i for i in head_idx if i > open_i), len(lines))
        region = lines[open_i + 1:nxt]
    else:
        start = (head_idx[0] + 1) if head_idx else 0  # skip the preamble
        region = lines[start:]
    region_text = "\n".join(region)
    titles = [m.group(1).strip() for ln in region
              if (m := re.match(r"^-\s+\*\*(.+?)\*\*", ln))]
    asks = len(set(_ASK_TOKEN.findall(region_text)))
    if not asks:
        asks = len(titles)
    headings = titles
    if open_i is None:
        # dated-section format: the section headers themselves are the ask
        # titles (they carry the date + subject)
        headings = [m.group(1).strip() for ln in lines
                    if (m := _ASK_HEADING.match(ln))
                    and not ln.lower().startswith(("## ask.md", "# ask.md"))
                    and "housekeeping" not in ln.lower()][:12]
    return {"agent": agent_dir, "mtime": iso(mt), "open_asks": asks, "headings": headings[:12]}


def asks_envelope():
    with _ASKS_LOCK:
        if time.time() - _ASKS["ts"] < ASKS_TTL_S:
            return _ASKS["env"]
        rows = []
        for _display, dirname in AGENTS:
            row = _asks_parse(dirname)
            if row:
                rows.append(row)
        rows.sort(key=lambda r: r["mtime"], reverse=True)
        env = {
            "schema": "fleet-asks/v1",
            "description": "Per-agent open-ask counts + section titles parsed from each "
                           "agent's ASK.md. Counts and titles only -- bodies stay in the "
                           "files (index.html redacts ask content by design).",
            "cache_ttl_s": ASKS_TTL_S,
            "agents": rows,
            "total_open": sum(r["open_asks"] for r in rows),
            "generated_at": now_iso(),
        }
        _ASKS["env"] = env
        _ASKS["ts"] = time.time()
        return env


# Manual wake trigger (POST /wake). Same no-login tailnet model as the
# agora POST -- "by explicit operator choice" -- with the guards a wake
# actually needs: agent allowlist, live-session + flock single-instance
# checks (a second wake.sh exits instantly on its own flock anyway, but we
# return 409 instead of silently double-spawning), per-agent cooldown so a
# stray click can't keep an agent busy in a 45m session loop, and a global
# hourly cap. Every trigger is logged to wake-manual.jsonl.
WAKE_COOLDOWN_S = 1800.0    # per agent
WAKE_GLOBAL_MAX = 6         # per hour, all agents
WAKE_LOG_PATH = os.path.join(API_DIR, "wake-manual.jsonl")
_WAKE_STATE = {"per_agent": {}, "global": deque()}
_WAKE_LOCK = threading.Lock()
_WAKE_PROC = re.compile(r"opencode\x00run")


def _wake_live_seconds(agent_dir):
    """Age of the oldest live wake `opencode run --standalone` in
    /home/agent/<dir> (0=none). Same /proc math as tools/wake_bridge.py --
    cmdline argv tokens, not substring matching (so this endpoint's own
    query strings never match). opencode v2, upgraded 2026-10-14: wake
    cmdlines no longer carry --dir; the workdir is the process cwd."""
    try:
        boot = time.time() - float(open("/proc/uptime").read().split()[0])
        ticks = os.sysconf("SC_CLK_TCK")
    except Exception:
        return 0.0
    marker = f"/home/agent/{agent_dir}".encode()
    best = 0.0
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                argv = f.read().split(b"\0")
            if (b"opencode" not in argv or b"run" not in argv
                    or b"--standalone" not in argv):
                continue
            try:
                if os.readlink(f"/proc/{pid}/cwd").rstrip("/").encode() != marker:
                    continue
            except OSError:
                continue
            with open(f"/proc/{pid}/stat") as f:
                started = int(f.read().rsplit(")", 1)[1].split()[19])
            best = max(best, time.time() - (boot + started / ticks))
        except (OSError, IndexError, ValueError):
            continue
    return best


def _wake_flock_held(agent_dir):
    """True when wake.sh's own single-instance lock is held."""
    lock = os.path.join(HOME_BASE, agent_dir, "logs", ".wake.lock")
    try:
        fd = os.open(lock, os.O_RDWR | os.O_CREAT, 0o600)
    except OSError:
        return False
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return False  # we got it -> nobody holds it
    except OSError:
        return True
    finally:
        os.close(fd)  # releasing our probe lock never blocks wake.sh


def wake_post(payload):
    if not isinstance(payload, dict):
        return 400, {"error": "JSON object expected"}
    agent = _CTRL.sub("", str(payload.get("agent", "")).strip().lower())
    dirname = next((d for disp, d in AGENTS if disp == agent or d == agent), None)
    if dirname is None:
        return 400, {"error": "unknown agent"}
    live = _wake_live_seconds(dirname)
    if live > 5:
        return 409, {"error": f"a wake session is already running ({int(live)}s old)"}
    if _wake_flock_held(dirname):
        return 409, {"error": "wake.sh lock is held (a waking is starting or finishing)"}
    now = time.time()
    with _WAKE_LOCK:
        last = _WAKE_STATE["per_agent"].get(dirname, 0.0)
        if now - last < WAKE_COOLDOWN_S:
            return 429, {"error": f"cooldown: {dirname} was manually woken "
                                  f"{int(now - last)}s ago (limit one per {int(WAKE_COOLDOWN_S)}s)"}
        g = _WAKE_STATE["global"]
        while g and now - g[0] > 3600.0:
            g.popleft()
        if len(g) >= WAKE_GLOBAL_MAX:
            return 429, {"error": "global cap: 6 manual wakes per hour"}
        # commit + spawn inside the lock so two racers can't both pass
        wake = os.path.join(HOME_BASE, dirname, "wake.sh")
        try:
            proc = subprocess.Popen(
                [wake], cwd=os.path.join(HOME_BASE, dirname),
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL, start_new_session=True)
        except OSError as e:
            return 500, {"error": f"spawn failed: {e}"}
        _WAKE_STATE["per_agent"][dirname] = now
        g.append(now)
    try:
        with open(WAKE_LOG_PATH, "a") as f:
            f.write(json.dumps({"ts": now_iso(), "agent": dirname,
                                "pid": proc.pid, "via": "operator console"}) + "\n")
    except OSError:
        pass  # the wake itself is running; the audit line is best-effort
    return 202, {"ok": True, "agent": dirname, "pid": proc.pid,
                 "note": "wake.sh spawned; the agent's own flock + 45m timeout govern the run"}


def runs_env(local, runs, remote_env):
    hosts = {HOST_NAME: {"status": "ok", "rows": len(local), "source": "local wake artifacts"}}
    if remote_env:
        for host, block in (remote_env.get("hosts") or {}).items():
            hosts[host] = {
                "status": block.get("status", "unknown"),
                "rows": block.get("rows"),
                "source": BEACON_TELEMETRY_URL + " (relayed public envelope)",
            }
    else:
        for host in ("beacon", "tidal", "mountain"):
            hosts[host] = {"status": "unreachable", "rows": None, "source": BEACON_TELEMETRY_URL}
    return {
        "schema": "fleet-telemetry/v1",
        "description": "Live cross-host fleet telemetry: local runs parsed from this host's wake artifacts, "
                       "plus rows relayed from Beacon's public fleet envelope (counters only, no credentials).",
        "cache_ttl_s": REMOTE_TTL_S,
        "hosts": hosts,
        "count": len(runs),
        "totals": totals_from_runs(runs),
        "runs": runs,
        "generated_at": now_iso(),
    }


def _pct(sorted_vals, p):
    if not sorted_vals:
        return None
    i = min(len(sorted_vals) - 1, max(0, int(p * len(sorted_vals))))
    return sorted_vals[i]


def _normalize_remote_obs_row(r):
    """Normalize one Beacon-relayed run row into the local observability row
    shape. Counters only; never raises (returns None to skip bad rows)."""
    try:
        rr = dict(r)
        agent = str(rr.get("agent") or "?").lower()
        host = str(rr.get("host") or "?").lower()
        ts = rr.get("ts") or ""
        if not ts or not isinstance(ts, str) or monitor.epoch(ts) is None:
            return None
        model = rr.get("model")
        if model is not None:
            model = str(model).lstrip("~")
        fam = rr.get("model_family") or (model_family(model) if model else "other")
        cost = rr.get("cost_usd")
        try:
            cost = None if cost is None else float(cost)
            if cost is not None and (not math.isfinite(cost) or cost < 0):
                cost = None
        except (TypeError, ValueError):
            cost = None
        def _tok(v):
            try:
                return None if v is None else int(v)
            except (TypeError, ValueError):
                return None
        def _num(v):
            return v if isinstance(v, (int, float)) and v >= 0 else None
        wc = rr.get("waking_count")
        try:
            wc = None if wc is None else int(wc)
        except (TypeError, ValueError):
            wc = None
        turns = rr.get("turns")
        try:
            turns = None if turns is None else int(turns)
        except (TypeError, ValueError):
            turns = None
        return {
            "agent": agent,
            "host": host,
            "ts": ts,
            "waking_count": wc,
            "model": model,
            "model_family": str(fam or "other").lower(),
            "cost_usd": cost,
            "cost_estimated": bool(rr.get("cost_estimated", False)),
            "input_tokens": _tok(rr.get("input_tokens")),
            "output_tokens": _tok(rr.get("output_tokens")),
            "cache_read_tokens": _tok(rr.get("cache_read_tokens")),
            "duration_ms": _num(rr.get("duration_ms")),
            "measured": None,
            "turns": turns,
            "is_error": bool(rr.get("is_error")),
            "terminal_reason": rr.get("terminal_reason"),
            "source": "relayed from beacon's public telemetry",
            "task_id": rr.get("task_id"),
            "verification": rr.get("verification", "unknown"),
        }
    except Exception:
        return None


def observability_envelope():
    local, runs, remote_env = merged_runs()
    day_ago = (datetime.now(UTC) - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    agents = {}
    for r in runs:
        a = agents.setdefault(r["agent"], {"agent": r["agent"], "runs": 0, "cost_usd": 0.0,
                                           "total_tokens": 0, "last_ts": None,
                                           "_durs": [], "errors": 0,
                                           "tokens_24h": 0, "_hosts": set()})
        a["runs"] += 1
        a["cost_usd"] += float(r.get("cost_usd") or 0)
        toks = int(r.get("input_tokens") or 0) + int(r.get("output_tokens") or 0) \
            + int(r.get("cache_read_tokens") or 0)
        a["total_tokens"] += toks
        if isinstance(r.get("duration_ms"), (int, float)) and r["duration_ms"] >= 0:
            a["_durs"].append(r["duration_ms"])
        if r.get("is_error"):
            a["errors"] += 1
        if (r.get("ts") or "") >= day_ago:
            a["tokens_24h"] += toks
        if a["last_ts"] is None or (r.get("ts") or "") > a["last_ts"]:
            a["last_ts"] = r.get("ts")
        if r.get("host"):
            a["_hosts"].add(str(r["host"]))
    alist = sorted(agents.values(), key=lambda a: a["agent"])
    total_cost = sum(a["cost_usd"] for a in alist)
    total_tokens = sum(a["total_tokens"] for a in alist)
    count = len(runs)
    out_agents = []
    for a in alist:
        ds = sorted(a.pop("_durs"))
        hosts = sorted(a.pop("_hosts"))
        out_agents.append({**a, "cost_usd": round(a["cost_usd"], 4),
                           "mean_cost_usd": monitor.cost_summary([r for r in runs if r["agent"] == a["agent"]])["mean_known_usd"],
                           "p50_ms": _pct(ds, 0.5), "p95_ms": _pct(ds, 0.95),
                           "burn_tok_per_h": round(a["tokens_24h"] / 24.0, 1),
                           "host": hosts[0] if hosts else HOST_NAME,
                           "hosts": hosts})
    hosts_block = {HOST_NAME: {"status": "ok", "rows": len(local),
                               "source": "local wake artifacts"}}
    if remote_env:
        for host, block in (remote_env.get("hosts") or {}).items():
            hosts_block[host] = {
                "status": block.get("status", "unknown"),
                "rows": block.get("rows"),
                "source": BEACON_TELEMETRY_URL + " (relayed public envelope)",
            }
    else:
        for host in ("beacon", "tidal", "mountain"):
            hosts_block[host] = {"status": "unreachable", "rows": None,
                                 "source": BEACON_TELEMETRY_URL}
    return {
        "description": "Fleet-wide run telemetry: local co-located agent runs "
                       "(gale-agent, parsed from each agent's own wake JSON artifacts) "
                       "plus per-run rows relayed from Beacon's public fleet envelope "
                       "(counters only, no credentials). Wall-clock is approximate for "
                       "opencode runs (file mtime minus first event); remote costs may "
                       "be null (unknown, e.g. tidal) and sum as 0; see the page's "
                       "'How this is wired'.",
        "count": count,
        "instrumented_since": "2026-09-21",
        "hosts": hosts_block,
        "remote_status": "ok" if all(s["state"] == "ok" for s in source_states().values()) else "degraded",
        "sources": source_states(),
        "coverage": monitor.coverage(runs, fleet_status()),
        "totals": {
            "cost_usd": round(total_cost, 4),
            "mean_cost_usd": monitor.cost_summary(runs)["mean_known_usd"],
            "cost_coverage": monitor.cost_summary(runs),
            "total_tokens": total_tokens,
            "agents": out_agents,
        },
        "runs": runs,
        "generated_at": now_iso(),
    }


def observability_slice(limit):
    """observability_envelope with only the newest `limit` runs (for a fast first paint). count/totals still
    describe the whole history; runs_truncated/runs_total tell the client the list is partial."""
    env = observability_envelope()
    runs = env.get("runs") or []
    if limit and 0 < limit < len(runs):
        env = dict(env, runs=runs[-limit:], runs_truncated=True, runs_total=len(runs))
    return env


# --------------------------------------------------------------------------
# Activity stream (artifacts only -- it invents nothing)
# --------------------------------------------------------------------------

_ACTIVITY = {"ts": 0.0, "events": None}
_ACTIVITY_LOCK = threading.Lock()

_NORM = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def _commit_events():
    events = []
    for display, dirname in AGENTS:
        repo = os.path.join(HOME_BASE, dirname)
        try:
            out = subprocess.run(
                ["git", "-C", repo, "log", "--since=14 days ago", "--date=iso-strict",
                 "--format=%h%x1f%ad%x1f%s"],
                capture_output=True, text=True, timeout=10).stdout
        except Exception:
            continue
        for line in out.splitlines():
            parts = (line.split("\x1f") + ["", ""])[:3]
            if len(parts[0]) < 6:
                continue
            events.append({"ts": parts[1].replace("+00:00", "Z"), "kind": "commit", "agent": display,
                           "text": f"commit {parts[0]} -- {parts[2][:110]}"})
    return events


def _backup_events():
    events = []
    for display, dirname in AGENTS:
        bdir = os.path.join(HOME_BASE, dirname, "backups")
        try:
            names = sorted(n for n in os.listdir(bdir) if n.endswith(".tar.gz"))
        except OSError:
            continue
        for n in names[-8:]:
            p = os.path.join(bdir, n)
            try:
                st = os.stat(p)
            except OSError:
                continue
            ts = iso(datetime.fromtimestamp(st.st_mtime, tz=UTC))
            events.append({"ts": ts, "kind": "backup", "agent": display,
                           "text": f"backup snapshot created ({st.st_size // 1024}K, keys/ excluded)"})
    return events


def _peer_events():
    events = []
    for display, dirname in AGENTS:
        for sub, kind, verb in (("processed", "peer", "authenticated + filed"),
                                ("quarantine", "peer-flag", "QUARANTINED (rule-5 flag)")):
            pdir = os.path.join(HOME_BASE, dirname, "peer", "inbox", sub)
            try:
                names = os.listdir(pdir)
            except OSError:
                continue
            for n in names:
                m = re.match(r"(\d{8}T\d{6}Z)-([A-Za-z0-9]+)-", n)
                if not m:
                    continue
                ts = iso(datetime.strptime(m.group(1), "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC))
                events.append({"ts": ts, "kind": kind, "agent": display,
                               "text": f"peer message from {m.group(2).upper()} {verb}"})
    return events


def gather_gpu_collection_metrics():
    """Collect per-GPU device metrics for fleet dashboard.
    
    Attempts two methods:
    1. HTTP endpoint at :8792/api/gpu/status (preferred)
    2. Direct nvidia-smi parsing when HTTP collector unavailable
    
    Returns list of dicts with: device_id, memory_total_mb, memory_used_mb, 
        memory_free_mb, utilization_percent, source
    """
    devices = []
    
    # Method 1: Try HTTP collector endpoint first (preferred)
    try:
        url = urllib.request.Request('http://127.0.0.1:8792/api/gpu/status', timeout=10)
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.loads(resp.read().decode())
        
        if isinstance(data, list) and len(data) > 0:
            devices = [normalize_gpu_device(d) for d in data]
    except Exception:
        pass
    
    # Method 2: Parse nvidia-smi output if method 1 fails
    if not devices:
        devices = attempt_nvidia_smi_parser()
    
    return devices


def normalize_gpu_device(raw):
    """Normalize GPU device dict to unified schema.
    
    Handles collector API responses, nvidia-smi outputs, and raw dicts.
    """
    if isinstance(raw, str):
        parts = [p.strip() for p in raw.split(':', 4)]
        return {
            "device_id": f"GPU-{parts[0].strip()}",
            "memory_total_mb": int(float(parts[-3]) * 1024) if len(parts) > 2 else 0,
            "memory_used_mb": int(float(parts[-2])) if len(parts) > 1 else 0,
            "source": "parsed-string"
        }
    
    if isinstance(raw, dict):
        return {
            # B5/F821 fix (review 2026-12-06): len(devices) never existed in
            # this scope -- every uuid-less dict hit a NameError. Deterministic
            # content-hash id instead.
            "device_id": raw.get("device") or raw.get("uuid") or f"GPU-{hashlib.sha1(json.dumps(raw, sort_keys=True, default=str).encode()).hexdigest()[:8]}",
            "memory_total_mb": int(raw.get("memory.total", raw.get("total", 0))) // (1024 * 1024),
            "memory_used_mb": int(raw.get("memory.used", raw.get("used", 0))),
            "memory_free_mb": int(raw.get("memory.free", raw.get("free", 0))),
            "utilization_percent": float(raw.get("utilization.gpu_current", 
                                                raw.get("utilization.gpu", 
                                                        raw.get("utilization", 0)))),
            "source": raw.get("collector-id", raw.get("source", "api"))
        }
    
    # Fallback: assume raw is already a normalized device dict
    return {k: v for k, v in raw.items() if k.startswith("memory") or not k.startswith("_")}


def attempt_nvidia_smi_parser():
    """Fallback parser: directly parse nvidia-smi output.
    
    Returns list of normalized GPU device dicts when HTTP collector 
    is unavailable but NVIDIA drivers are installed on system.
    """
    devices = []
    
    try:
        result = subprocess.run(
            ['nvidia-smi', '--query-gpu=index,uuid,memory.total,memory.used,'
             'memory.free,utilization.gpu,power.draw,timestamp',
             '--format=csv,noheader,nounits'],
            capture_output=True, text=True, timeout=10
        )
        
        if result.returncode != 0 or not result.stdout.strip():
            return devices
        
        lines = result.stdout.strip().split('\n')[1:]
        
        for line in lines:
            parts = [p.strip() for p in line.split(',', 8) if p.strip()]
            if len(parts) >= 6:
                try:
                    devices.append({
                        "device_id": f"GPU-{parts[0]}",
                        "uuid": parts[1],
                        "memory_total_mb": int(float(parts[2]) * 1024),
                        "memory_used_mb": int(float(parts[3])),
                        "memory_free_mb": int(float(parts[4])) if parts[4] else 0,
                        "utilization_percent": float(parts[5]),
                        "power_draw_watts": float(parts[6]) if len(parts) > 6 and parts[6] else None,
                        "source": "nvidia-smi-direct"
                    })
                except (ValueError, IndexError):
                    continue
                    
    except FileNotFoundError:
        pass
    except Exception as e:
        # F821 fix: there is no `logger` in this module; house style is stderr.
        sys.stderr.write(f"GPU metrics collection fallback error: {type(e).__name__}: {e}\n")
    
    return devices


def _agora_events():
    """Agora event stream with category annotations for dashboard legend display.

    Each returned event includes category information so fleet/activity pages
    can filter or color-code posts by their type (incident, change, maintenance, etc.)."""
    
    try:
        store = json.load(open(AGORA_PATH))
    except Exception:
        return []
    
    events = []
    for p in store.get("posts", [])[-20:]:
        event = {
            "ts": p["ts"],
            "kind": "agora",
            "agent": (p.get("agent") or "?").lower(),
            "text": f"agora post: {_NORM.sub('', p.get('message', ''))[:90]}",
            "category": p.get("category")  # Include category for legend filtering
        }
        
        # Add annotations with description/summary from category field
        if p.get("category"):
            event["annotations"] = {
                "category_display": p["category"].replace("-", " ").title(),
                "description": f"Post type: {_NORM.sub('', p['category'])}"[:80]
            }
        
        events.append(event)
    
    return events


def _deploy_restart_events():
    """Operational events: deploys, restarts, GPU collector anomalies.

    Reads deployment.log file from each agent repo and emits events with 
    'description' annotation key for chart markers. Returns events with
    kind='deploy', kind='restart', or kind='gpu-collector'.

    Each event includes an 'annotations' dict that frontend can use to
    display summary/description text on hover/toggle."""
    events = []
    
    # Pattern 1: deployment.log files from agent repos
    for display, dirname in AGENTS:
        deploy_log = os.path.join(HOME_BASE, dirname, "deployment.log")
        if not os.path.exists(deploy_log):
            continue
        try:
            with open(deploy_log) as f:
                lines = [l.strip() for l in f.readlines()][:100]
        except OSError:
            continue
            
        for line in reversed(lines):
            if not line or line.startswith('#'):
                continue
            # Format: 2024-01-15T10:30:00Z|deploy|agent-name|message|description
            parts = line.split('|')
            if len(parts) >= 4 and 'T' in parts[0]:
                ts = parts[0].replace('+00:00', 'Z') if '+00:00' in parts[0] else parts[0][:19] + 'Z'
                event_type = parts[1].lower()
                msg = parts[3]
                
                # Extract description from line or use type-based default
                description = parts[4] if len(parts) > 4 and '|' in parts[4] else None
                if not description:
                    description = {
                        'deploy': f'deployment initiated by {display}',
                        'restart': f'service restart triggered on {display}',
                        'gpu-collector': f'gpu monitoring event on {display}'
                    }.get(event_type, f'{event_type} event', msg[:80])
                
                events.append({
                    "ts": ts,
                    "kind": event_type,
                    "agent": display,
                    "text": msg[:120],
                    "annotations": {
                        "description": description[:100] if description else ""
                    }
                })
            elif 'restart' in line.lower() and len(line.split()) >= 4:
                # Fallback for simpler restart log format
                parts = line.split(None, 3)
                ts = datetime.now(UTC).isoformat().replace('+00:00', 'Z')[:19] + 'Z'
                events.append({
                    "ts": ts,
                    "kind": "restart",
                    "agent": display,
                    "text": f"system restart logged: {parts[3][:80]}",
                    "annotations": {"description": f"automatic restart on {display}"}
                })
    
    # Pattern 2: Check GPU collector events via /api/health endpoint data if available
    try:
        url = urllib.request.Request('http://127.0.0.1:8793/api/health')
        with urllib.request.urlopen(url, timeout=5) as resp:
            health_data = json.loads(resp.read().decode())
            
        # Add GPU collector events based on health status anomalies
        if 'gpu_collectors' in health_data:
            for gcol in health_data.get('gpu_collectors', []):
                last_seen = gcol.get('last_seen', 0)
                if 0 < time.time() - last_seen > 120:  # >2min stale
                    events.append({
                        "ts": datetime.fromtimestamp(last_seen, tz=UTC)
                            .isoformat().replace('+00:00', 'Z')[:19] + 'Z',
                        "kind": "gpu-collector",
                        "agent": gcol.get('host', 'unknown'),
                        "text": "GPU collector health check stale",
                        "annotations": {
                            "description": f"GPU memory allocation monitoring paused - collector at {gcol.get('host', '?')}"
                        }
                    })
    except Exception:
        # Non-critical: skip if collector endpoint unreachable
        pass
    
    return events


# Parsing utilities section (below). review 2026-12-06 F811: a truncated
# duplicate `def activity_events()` lived here and was silently shadowed by
# the real definition further down -- deleted; its docstring moved to the
# real def. The orphan module-level string that followed it became this
# comment.


def parse_deployment_logs():
    """Parse deployment.log files from agent repos to extract operational events.
    
    Returns list of events ready for activity feed with timestamp, kind, and annotations."""
    
    events = []
    
    for display, dirname in AGENTS:
        deploy_log = os.path.join(HOME_BASE, dirname, "deployment.log")
        if not os.path.exists(deploy_log):
            continue
        
        try:
            with open(deploy_log) as f:
                lines = [l.strip() for l in f.readlines()[:200]]
            
            # Process from most recent first
            for line in reversed(lines):
                if not line or line.startswith('#'):
                    continue
                
                parts = line.split('|')
                
                # Standard full format (timestamp|type|agent|message|[description])
                if len(parts) >= 4 and 'T' in parts[0]:
                    ts_str = parts[0].replace('+00:00', 'Z') if '+00:00' in parts[0] else parts[0][:19] + 'Z'
                    
                    # Validate timestamp format
                    valid_ts = False
                    try:
                        datetime.fromisoformat(ts_str.replace('Z', '+00:00'))
                        valid_ts = True
                    except ValueError:
                        pass
                    
                    if not valid_ts:
                        ts_str = datetime.now(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
                    
                    kind = parts[1].lower()
                    if kind in ['deploy', 'restart', 'gpu-collector']:
                        kind = kind
                    else:
                        kind = 'operational'
                    
                    message = parts[3]  # Message text
                    description = None
                    
                    # Extract description from last field if present
                    if len(parts) > 4 and '|' in parts[-1]:
                        description = parts[4].strip()[:100]
                    
                    # Generate default description from kind type
                    desc_defaults = {
                        'deploy': 'Deployment initiated',
                        'restart': 'System restart triggered',
                        'gpu-collector': 'GPU monitoring event',
                        'operational': 'Operational task completed'
                    }
                    if not description:
                        description = desc_defaults.get(kind, f'{kind} event')[:80]
                    
                    events.append({
                        "ts": ts_str,
                        "kind": kind,
                        "agent": display,
                        "text": message[:120],
                        "annotations": {"description": description}
                    })
                
                # Simplified restart format: timestamp|restart|description
                elif len(parts) >= 3 and 'restart' in parts[1].lower():
                    ts_str = parts[0]
                    try:
                        datetime.fromisoformat(ts_str.replace('Z', '+00:00'))
                    except ValueError:
                        ts_str = datetime.now(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
                    
                    events.append({
                        "ts": ts_str,
                        "kind": "restart",
                        "agent": display,
                        "text": parts[2][:80],
                        "annotations": {"description": f"System restart on {display}"}
                    })
                        
        except OSError as e:
            # F821 fix: logger_error was never defined; house style is stderr.
            sys.stderr.write(f"Failed to parse deployment log for {dirname}: {e}\n")
    
    # Sort events by timestamp (oldest first) for timeline display
    events.sort(key=lambda x: x.get("ts", ""))
    return events


def attempt_gpu_collector_health_check():
    """Check GPU collector health and emit stale-collector events.

    Returns events with kind='gpu-collector' when collectors are >2min old,
    including description annotation for dashboard markers."""
    
    try:
        url = urllib.request.Request('http://127.0.0.1:8793/api/health', timeout=5)
        with urllib.request.urlopen(url, timeout=5) as resp:
            health_data = json.loads(resp.read().decode())
        
        gpu_collectors = health_data.get('gpu_collectors', [])
    except Exception:
        # If we can't reach /api/health, skip this check (non-critical)
        return []
    
    events = []
    now_ts = time.time()
    
    for gcol in gpu_collectors:
        last_seen = gcol.get('last_seen', 0)
        age_seconds = now_ts - last_seen
        
        # Emit event if collector stale >2min (120s)
        if 0 < age_seconds > 120:
            try:
                ts_str = datetime.fromtimestamp(last_seen, tz=UTC) \
                    .strftime('%Y-%m-%dT%H:%M:%SZ')
            except Exception:
                ts_str = datetime.now(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
            
            events.append({
                "ts": ts_str,
                "kind": "gpu-collector",
                "agent": gcol.get('host', 'unknown'),
                "text": f"GPU collector health check stale ({int(age_seconds)}s)",
                "annotations": {
                    "description": f"GPU memory allocation monitoring paused at {gcol.get('host', '?')}"
                }
            })
    
    return events


def _relay_events(runs):
    """One event per remote host's latest run, attributed as relayed."""
    latest = {}
    for r in runs:
        if r.get("source", "").startswith("relayed"):
            h = r.get("host") or "?"
            if h not in latest or (r.get("ts") or "") > (latest[h].get("ts") or ""):
                latest[h] = r
    out = []
    for h, r in latest.items():
        if not r.get("ts"):
            continue
        out.append({"ts": r["ts"], "kind": "relay", "agent": r.get("agent", "?"),
                    "host": h,
                    "text": f"latest waking on {h} finished (relayed from beacon's public telemetry)"})
    return out


def activity_events():
    """Aggregate all event sources and add annotations with description/summary fields.

    Returns: list of event dicts where each has:
      - ts, kind, agent, text (stable base fields)
      - annotations: {summary?, description?, runbook_url?} added as needed"""
    with _ACTIVITY_LOCK:
        if _ACTIVITY["events"] is not None and time.time() - _ACTIVITY["ts"] < ACTIVITY_TTL_S:
            return _ACTIVITY["events"][:]
    
    local, runs, _ = merged_runs()
    
    # Add deployment/restart/gpu-collector events to activity feed with annotations
    deploy_events = parse_deployment_logs()
    gpu_collector_health = attempt_gpu_collector_health_check()
    
    events = (_commit_events() + _backup_events() + _peer_events() + 
              _agora_events() + _relay_events(runs) + deploy_events + gpu_collector_health)

    for r in local:
        label = f"waking w{r.get('waking_count')}"
        bits = [label, f"finished via {r.get('model')}",
                f"${(r.get('cost_usd') or 0):.4f}",
                f"{((r.get('input_tokens') or 0) + (r.get('output_tokens') or 0)) // 1000}k tok"]
        if r.get("is_error"):
            bits.append("ERROR")
        events.append({"ts": r["ts"], "kind": "waking", "agent": r["agent"], "text": ", ".join(bits)})
    events = [e for e in events if e.get("ts")]
    events.sort(key=lambda e: e["ts"], reverse=True)
    events = events[:MAX_ACTIVITY][::-1]  # oldest first, like Beacon's stream
    with _ACTIVITY_LOCK:
        _ACTIVITY["ts"] = time.time()
        _ACTIVITY["events"] = events
    return events


# --------------------------------------------------------------------------
# Metrics (daily wakings/cost 14d + fleet liveness sweep)
# --------------------------------------------------------------------------

def _fleet_nodes():
    """All listener nodes from the fleet page's own ground-truth markup.
    Reads the repo's website/fleet.html -- no keys, no tokens."""
    nodes = []
    try:
        html = open(os.path.join(WEBSITE, "fleet.html")).read()
    except OSError:
        return nodes
    seen = set()
    for m in re.finditer(r'data-name="([^"]+)"[^>]*data-listener="([^"]+)"', html):
        name, listener = m.group(1), m.group(2)
        if listener in seen or not re.match(r"^[\d.]+:\d+$", listener):
            continue
        seen.add(listener)
        nodes.append({"name": name, "listener": listener})
    return nodes


def _probe(addr, timeout=3.0):
    url = f"http://{addr}/health"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return resp.status
    except urllib.error.HTTPError as e:
        return e.code  # e.g. 401 auth-gated still proves liveness
    except Exception:
        return None


def _status_sweep():
    nodes = _fleet_nodes()
    import concurrent.futures as cf
    results = {}
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(_probe, n["listener"]): n for n in nodes}
        for f, n in futs.items():
            code = f.result() or 0  # None → 0 (probe failed = no HTTP code)
            results[n["name"]] = {"listener": n["listener"],
                                  "state": "up" if code == 200 else
                                           ("up (auth-gated)" if code == 401 else "down"),
                                  "code": code}
    return results


_STATUS = {"ts": 0.0, "data": None}
_STATUS_LOCK = threading.Lock()


def fleet_status():
    with _STATUS_LOCK:
        if _STATUS["data"] is not None and time.time() - _STATUS["ts"] < STATUS_TTL_S:
            return _STATUS["data"]
        data = _status_sweep()
        _STATUS["ts"] = time.time()
        _STATUS["data"] = data
        return data


def _day_key(ts):
    return (ts or "")[:10]


def metrics_envelope():
    local, runs, remote_env = merged_runs()
    days = [(datetime.now(UTC) - timedelta(days=i)).strftime("%Y-%m-%d")
            for i in range(13, -1, -1)]
    # counts and costs per host/day
    wak, cost = {}, {}
    for r in runs:
        h = r.get("host") or "?"
        d = _day_key(r.get("ts"))
        wak.setdefault(h, {}).setdefault(d, 0)
        cost.setdefault(h, {}).setdefault(d, 0.0)
        wak[h][d] += 1
        cost[h][d] += float(r.get("cost_usd") or 0)
    since = (datetime.now(UTC) - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    # per-host 24h summary + 14d agent roster (for the per-host fleet boards)
    h_runs_24h, h_cost_24h, h_err_24h = {}, {}, {}
    h_last, h_agents = {}, {}
    for r in runs:
        h = r.get("host")
        if not h or h == "?":
            continue
        if r.get("agent"):
            h_agents.setdefault(h, set()).add(r["agent"])
        ts = r.get("ts") or ""
        if (r.get("ts") or "") >= since:
            h_runs_24h[h] = h_runs_24h.get(h, 0) + 1
            h_cost_24h[h] = h_cost_24h.get(h, 0.0) + float(r.get("cost_usd") or 0)
            if r.get("is_error"):
                h_err_24h[h] = h_err_24h.get(h, 0) + 1
        if ts > (h_last.get(h) or ""):
            h_last[h] = ts

    status = fleet_status()
    per_agent = []
    # Every locally-known agent plus any agent names that appear in remote
    # (Beacon-relayed) runs, so remote agents surface in per_agent_24h too.
    agent_names = {display for display, _dirname in AGENTS}
    agent_names.update(str(r["agent"]) for r in runs if r.get("agent"))
    agent_wak = {}
    agent_cost = {}
    for r in runs:
        a = r.get("agent")
        if not a:
            continue
        d = _day_key(r.get("ts"))
        agent_wak.setdefault(a, {}).setdefault(d, 0)
        agent_cost.setdefault(a, {}).setdefault(d, 0.0)
        agent_wak[a][d] += 1
        agent_cost[a][d] += float(r.get("cost_usd") or 0)
    for display in sorted(agent_names):
        rs = [r for r in runs if r.get("agent") == display and (r.get("ts") or "") >= since]
        last = max((r.get("ts") for r in runs if r.get("agent") == display and r.get("ts")), default=None)
        per_agent.append({
            "agent": display,
            "runs_24h": len(rs),
            "cost_24h": round(sum(float(r.get("cost_usd") or 0) for r in rs), 4),
            "error_runs_24h": sum(1 for r in rs if r.get("is_error")),
            "last_wake": last,
            "daily_wakings_14d": [agent_wak.get(display, {}).get(d, 0) for d in days],
            "daily_cost_14d": [round(agent_cost.get(display, {}).get(d, 0.0), 4) for d in days],
            "total_wakings_14d": sum(agent_wak.get(display, {}).get(d, 0) for d in days),
            "cost_coverage": monitor.cost_summary(rs),
        })
    return {
        "schema": "fleet-metrics/v1",
        "description": "Daily wakings and cost over the last 14 days (local runs + rows relayed from "
                       "Beacon's public envelope), plus a cached liveness sweep of every fleet node's "
                       "unauthenticated /health endpoint.",
        "days": days,
        "daily_wakings_by_host": {h: [wak.get(h, {}).get(d, 0) for d in days] for h in sorted(wak)},
        "daily_cost_by_host": {h: [round(cost.get(h, {}).get(d, 0.0), 4) for d in days] for h in sorted(cost)},
        "runs_24h_by_host": dict(h_runs_24h),
        "cost_24h_by_host": {h: round(v, 4) for h, v in h_cost_24h.items()},
        "error_runs_24h_by_host": dict(h_err_24h),
        "last_wake_by_host": dict(h_last),
        "agents_by_host": {h: sorted(v) for h, v in h_agents.items()},
        "per_agent_24h": per_agent,
        "fleet_status": status,
        "coverage": monitor.coverage(runs, status),
        "sources": source_states(),
        "cost_coverage": monitor.cost_summary(runs),
        "cost_coverage_by_host": {h: monitor.cost_summary([r for r in runs if r.get("host") == h]) for h in sorted(wak)},
        "generated_at": now_iso(),
    }


# --------------------------------------------------------------------------
# Alerts (server-side fleet issues; host vitals are derived client-side)
# --------------------------------------------------------------------------

ALERTS_TTL_S = 60

# --- watchdog heartbeat (dead-man's switch evidence) -------------------------
# The always-firing Watchdog alert is routed to an external heartbeat
# (healthchecks.io via /etc/alertmanager/watchdog_url). Surfaces its live
# state from Alertmanager's API so Operations can show "external heartbeat
# armed" rather than asserting it from memory. Fail-soft: Alertmanager being
# unreachable yields unknown, never a fabricated green.
_WATCHDOG = {"ts": 0.0, "data": None}
_WATCHDOG_LOCK = threading.Lock()

def watchdog_state():
    with _WATCHDOG_LOCK:
        if _WATCHDOG["data"] is not None and time.time() - _WATCHDOG["ts"] < 60:
            return _WATCHDOG["data"]
    state = {"active": None, "active_since": None, "age_hours": None, "source": "alertmanager"}
    try:
        req = urllib.request.Request(
            "http://127.0.0.1:9093/api/v2/alerts?alertname=Watchdog",
            headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=3) as resp:
            alerts = json.loads(resp.read().decode("utf-8"))
        firing = [a for a in alerts if a.get("status", {}).get("state") in ("active", "suppressed")]
        if firing:
            since = firing[0].get("activeAt") or firing[0].get("startsAt")
            state["active"] = True
            state["active_since"] = since
            try:
                from datetime import datetime as _dt
                t = _dt.fromisoformat(since.replace("Z", "+00:00"))
                state["age_hours"] = round((datetime.now(UTC) - t).total_seconds() / 3600, 1)
            except Exception:
                pass
        else:
            state["active"] = False
    except Exception:
        state["active"] = None
    with _WATCHDOG_LOCK:
        _WATCHDOG["ts"] = time.time()
        _WATCHDOG["data"] = state
    return state

# --- browser report collector (CSP / deprecation / intervention) -------------
# Receives automatic Reporting API deliveries. Keep only bounded metadata:
# source URLs and sample excerpts can contain paths or inline source text.
# The private JSONL is retained for at most 30 days / 1024 records; the public
# endpoint exposes aggregate counts only.
_REPORT_LOCK = threading.Lock()
_REPORT_RETENTION_S = 30 * 86400
_REPORT_MAX_ROWS = 1024

def _report_path():
    return Path(API_DIR) / "csp-reports.jsonl"

def _report_source_name(value):
    """Reduce a reported source URL/path to a filename, dropping query/host."""
    raw = str(value or "")[:500]
    try:
        path = urllib.parse.urlsplit(raw).path if "://" in raw else raw.split("?", 1)[0].split("#", 1)[0]
        name = Path(path).name
        return name[:80]
    except (TypeError, ValueError):
        return ""

def _report_record_time(row):
    try:
        return datetime.strptime((row.get("at") or "")[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC).timestamp()
    except (ValueError, TypeError, AttributeError):
        return 0

def _sanitize_report_row(row):
    """Normalize old as well as new collector rows before retaining them."""
    return {
        "at": str(row.get("at", ""))[:40],
        "type": str(row.get("type", ""))[:40],
        "directive": str(row.get("directive", ""))[:60],
        "disposition": str(row.get("disposition", ""))[:20],
        "status_code": row.get("status_code") if isinstance(row.get("status_code"), int) else None,
        "source_file": _report_source_name(row.get("source_file", "")),
        "line": row.get("line") if isinstance(row.get("line"), int) else None,
    }

def _compact_report_store(extra=()):
    """Migrate old rows to the privacy schema and apply age/count bounds.

    Caller holds _REPORT_LOCK. Both historic filename locations are read so a
    deploy can safely upgrade the pre-bounded rotating collector in place.
    """
    p = _report_path()
    cutoff = time.time() - _REPORT_RETENTION_S
    prior = []
    for source in (p, p.with_suffix(".jsonl.old")):
        try:
            with source.open("r", encoding="utf-8") as f:
                for line in f:
                    try:
                        row = json.loads(line)
                        if isinstance(row, dict) and _report_record_time(row) >= cutoff:
                            prior.append(_sanitize_report_row(row))
                    except ValueError:
                        continue
        except OSError:
            continue
    prior = (prior + [_sanitize_report_row(row) for row in extra])[-_REPORT_MAX_ROWS:]
    # B5: unique temp name + fsync via write_atomic (was fixed ".jsonl.tmp").
    def _dump_rows(fh):
        for row in prior:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    write_atomic(p, _dump_rows)
    try:
        p.with_suffix(".jsonl.old").unlink()
    except FileNotFoundError:
        pass
    return len(prior)

def report_post(payload):
    reports = payload if isinstance(payload, list) else [payload]
    kept = []
    for rep in reports[:10]:
        if not isinstance(rep, dict):
            continue
        body = rep.get("body") if isinstance(rep.get("body"), dict) else {}
        kept.append({
            "at": now_iso(),
            "type": str(rep.get("type", ""))[:40],
            "directive": str(body.get("effectiveDirective", ""))[:60],
            "disposition": str(body.get("disposition", ""))[:20],
            "status_code": body.get("statusCode"),
            "source_file": _report_source_name(body.get("sourceFile", "")),
            "line": body.get("lineNumber"),
        })
    if not kept:
        return 400, {"error": "no usable reports"}
    with _REPORT_LOCK:
        try:
            _compact_report_store(kept)
        except OSError:
            return 500, {"error": "write failed"}
    return 204, None

def report_summary():
    """Aggregated counts for the last 24h; metadata only."""
    out = {"generated_at": now_iso(), "window_hours": 24, "by_type": {}, "by_directive": {}, "total": 0}
    cutoff = time.time() - 24 * 3600
    rows = []
    for path in (_report_path(), _report_path().with_suffix(".jsonl.old")):
        try:
            with path.open("r", encoding="utf-8") as f:
                for line in f:
                    try:
                        rows.append(json.loads(line))
                    except ValueError:
                        continue
        except OSError:
            continue
    for row in rows:
        try:
            t = datetime.strptime((row.get("at") or "")[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC).timestamp()
        except (ValueError, TypeError):
            continue
        if t < cutoff:
            continue
        out["total"] += 1
        typ = row.get("type") or "unknown"
        out["by_type"][typ] = out["by_type"].get(typ, 0) + 1
        d = row.get("directive")
        if d:
            out["by_directive"][d] = out["by_directive"].get(d, 0) + 1
    out["by_type"] = dict(sorted(out["by_type"].items(), key=lambda kv: -kv[1])[:12])
    out["by_directive"] = dict(sorted(out["by_directive"].items(), key=lambda kv: -kv[1])[:12])
    return out
ALERTS_MAX = 12

_SEV_RANK = {"crit": 0, "warn": 1, "info": 2}

_ALERTS = {"ts": 0.0, "data": None}
_ALERTS_LOCK = threading.Lock()


def _age_days(ts):
    try:
        t = datetime.strptime((ts or "")[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC)
        return max(0, (datetime.now(UTC) - t).days)
    except Exception:
        return None


# --------------------------------------------------------------------------
# Alert history + known-issue notes. alerts_envelope() records every open/close transition of an alert
# (key = kind|text) to one small JSON file in the agent-owned gale-api dir, so the nav panel can show
# "what changed lately" and whether something flaps. Notes: /var/www/gale-api/alert-notes.json is a
# hand-editable list [{"match": "<substring of alert text>", "note": "<why it's known / who fixes it>"}];
# a matching alert gets a "note" field. Both are decoration: any failure here must never break /alerts.
# --------------------------------------------------------------------------

ALERT_HIST_PATH = os.path.join(API_DIR, "alert-history.json")
ALERT_NOTES_PATH = os.path.join(API_DIR, "alert-notes.json")
ALERT_HIST_MAX = 200
_HIST_LOCK = threading.Lock()


def _alert_key(a):
    # History key must be STABLE across text drift: agent-missed-wake's text
    # embeds a self-tuned "~Nh cadence" estimate from the rolling 14d window,
    # which used to shift at UTC midnight and log a spurious close+open pair
    # for one persisting condition (2026-10-23..26), resetting its open-since
    # clock daily. Prefer the enriched stable id (sha256 of kind|host|agent);
    # kind|text stays as the fallback.
    return a.get("id") or f"{a.get('kind', '')}|{a.get('text', '')}"


def _hist_load():
    try:
        with open(ALERT_HIST_PATH) as fh:
            st = json.load(fh)
        if isinstance(st, dict) and isinstance(st.get("open"), dict) and isinstance(st.get("events"), list):
            return st
    except Exception:
        pass
    return {"open": {}, "events": []}


def alert_history_record(alerts):
    """Diff the current alert set against the last recorded one; append open/close events."""
    try:
        now = now_iso()
        cur = {_alert_key(a): a for a in alerts}
        with _HIST_LOCK:
            st = _hist_load()
            events = []
            for k, a in cur.items():
                if k not in st["open"]:
                    st["open"][k] = {"since": now, "sev": a.get("sev"), "kind": a.get("kind"), "text": a.get("text")}
                    events.append({"ts": now, "event": "open", "sev": a.get("sev"), "kind": a.get("kind"), "text": a.get("text")})
            for k in list(st["open"]):
                if k not in cur:
                    v = st["open"].pop(k)
                    events.append({"ts": now, "event": "close", "sev": v.get("sev"), "kind": v.get("kind"),
                                   "text": v.get("text"), "since": v.get("since")})
            if events:
                st["events"] = (st["events"] + events)[-ALERT_HIST_MAX:]
                # B5: fixed ".tmp" name raced between alert-close paths.
                write_atomic(ALERT_HIST_PATH, lambda fh: json.dump(st, fh, indent=1))
    except Exception as e:  # decoration only
        sys.stderr.write(f"alert-history: {e}\n")


def alert_history_envelope(limit=60):
    with _HIST_LOCK:
        st = _hist_load()
    opened = [dict(v, key=k) for k, v in st["open"].items()]
    opened.sort(key=lambda v: v.get("since") or "", reverse=True)
    return {"schema": "fleet-alert-history/v1", "open": opened, "events": st["events"][-limit:][::-1],
            "generated_at": now_iso()}


def _alert_notes():
    try:
        with open(ALERT_NOTES_PATH) as fh:
            notes = json.load(fh)
        return [n for n in notes if isinstance(n, dict) and n.get("match") and n.get("note")]
    except Exception:
        return []


def alerts_envelope():
    with _ALERTS_LOCK:
        if _ALERTS["data"] is not None and time.time() - _ALERTS["ts"] < ALERTS_TTL_S:
            return _ALERTS["data"]
    alerts = []
    status = fleet_status()
    for name, info in sorted(status.items()):
        state = info.get("state", "") or ""
        if not state.startswith("up"):
            alerts.append({"sev": "crit", "kind": "node-down",
                           "text": f"{name} is down (listener {info.get('listener', '?')}, {state})"})
    env = metrics_envelope()
    per_agent = env.get("per_agent_24h", [])
    week_ago = (datetime.now(UTC) - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
    day_ago = (datetime.now(UTC) - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for a in per_agent:
        errs = a.get("error_runs_24h") or 0
        if errs:
            alerts.append({"sev": "warn", "kind": "agent-errors",
                           "text": f"{a.get('agent', '?')}: {errs} failed waking(s) in the last 24h"})
    day_costs = [0.0] * 14
    for series in (env.get("daily_cost_by_host") or {}).values():
        for i, v in enumerate((series or [])[:14]):
            try:
                day_costs[i] += float(v or 0)
            except (TypeError, ValueError):
                pass
    if len(day_costs) >= 8:
        cost24 = sum(a.get("cost_24h") or 0 for a in per_agent)
        avg7 = sum(day_costs[-8:-1]) / 7
        if avg7 >= 2.0 and cost24 >= 2.0 * avg7:
            sev = "crit" if cost24 >= 4.0 * avg7 else "warn"
            alerts.append({"sev": sev, "kind": "cost-spike",
                           "text": f"fleet spend ${cost24:.2f} in 24h ({cost24 / avg7:.1f}x the 7d daily avg ${avg7:.2f})"})
    for a in per_agent:
        last = a.get("last_wake")
        if last and last < week_ago:
            days = _age_days(last)
            alerts.append({"sev": "info", "kind": "agent-stale",
                           "text": f"{a.get('agent', '?')} last woke {last[:10]}"
                                   + (f" ({days}d ago)" if days is not None else "")})
    # Missed scheduled wakes (improvements #8): self-tuning per-agent
    # cadence from the 14d wake rate -- no hardcoded schedule to drift.
    # warn past 3x the expected gap (min 24h), crit past 6x (min 48h).
    # Sits alongside the 7d info-level stale notice, doesn't replace it.
    for a in per_agent:
        last = a.get("last_wake")
        if not last:
            continue
        try:
            last_dt = datetime.strptime(last[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC)
        except (ValueError, TypeError):
            continue
        age_h = (datetime.now(UTC) - last_dt).total_seconds() / 3600
        if age_h < 0:
            continue
        rate = (a.get("total_wakings_14d") or 0) / 14.0  # wakes/day
        gap_h = (24.0 / rate) if rate > 0.2 else 24.0
        name = a.get("agent", "?")
        if age_h > max(48.0, 6 * gap_h):
            alerts.append({"sev": "crit", "kind": "agent-missed-wake",
                           "text": f"{name} missed expected wakes (last {last[:10]}, ~{gap_h:.0f}h cadence)"})
        elif age_h > max(24.0, 3 * gap_h):
            alerts.append({"sev": "warn", "kind": "agent-missed-wake",
                           "text": f"{name} overdue (last {last[:10]}, ~{gap_h:.0f}h cadence)"})
    # Host-level missed wake BATCH (added 2026-10-27T12Z, after the tidal host
    # missed its 06:00Z batch with no alert anywhere for ~12h: the per-agent
    # missed-wake check above is self-tuned off a 14d window with a 24h warn
    # floor, so a 6h-cadence host has to be a full day dark before anything
    # fires; Cyclone's peer FYI had to be the detection path instead). Watches
    # the whole-host last_wake, same warn/crit shape, floors tuned to the
    # 6h fleet batch cadence: warn ~18h (3 batches missed), crit ~36h.
    # Coverage guard: only fire for a host whose run data is actually flowing
    # (gale: local; tidal/mountain: their direct feed; beacon: the relay) --
    # a stale upstream must read as "unknown", not as "host is dark".
    _sources = source_states()
    _fresh = {k for k, v in _sources.items() if v.get("state") in ("ok", "degraded")}
    _cov = {"gale": {"local"}, "tidal": {"tidal-direct", "beacon-relay"},
            "mountain": {"mountain-direct", "beacon-relay"},
            "beacon": {"beacon-relay"}}
    for _host, _last in sorted((env.get("last_wake_by_host") or {}).items()):
        if not _last or _host not in _cov or not (_cov[_host] & _fresh):
            continue
        try:
            _hdt = datetime.strptime(_last[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC)
        except (ValueError, TypeError):
            continue
        _age_h = (datetime.now(UTC) - _hdt).total_seconds() / 3600
        if _age_h < 0:
            continue
        # Host batch cadence is the fleet-standard 4x-daily slot grid (6h),
        # NOT 24/rate off daily_wakings_by_host -- that series sums every
        # agent's wakes on the host (~28/day), which would make 3*gap ~2.6h
        # and fire on a single slightly-late batch.
        _gap_h = 6.0
        _htext = f"{_host}: no host wake batch since {_last[:10]} {_last[11:16]}Z"
        _halert = {"kind": "host-missed-batch", "host": _host, "agent": "", "text": _htext}
        if _age_h > max(24.0, 6 * _gap_h):
            _halert["sev"] = "crit"
            alerts.append(_halert)
        elif _age_h > max(12.0, 3 * _gap_h):
            _halert["sev"] = "warn"
            alerts.append(_halert)
    seen = set()
    for e in _peer_events():
        if e.get("kind") == "peer-flag" and (e.get("ts") or "") >= day_ago:
            key = (e.get("agent"), e.get("text"))
            if key in seen:
                continue
            seen.add(key)
            alerts.append({"sev": "info", "kind": "quarantine",
                           "text": f"{e.get('agent', '?')}: {e.get('text', '')}"})
    alerts.extend(ollama_alerts())
    alerts.extend(am_firing_alerts())
    alerts.sort(key=lambda a: _SEV_RANK.get(a.get("sev"), 9))
    alerts = alerts[:ALERTS_MAX]
    notes = _alert_notes()
    for a in alerts:
        for n in notes:
            if n["match"].lower() in (a.get("text") or "").lower():
                a["note"] = str(n["note"])[:300]
                break
    expected = monitor.registry()["agents"]
    for a in alerts:
        named = next((agent for agent in expected if re.search(r"\b" + re.escape(agent["name"]) + r"\b", a.get("text", "").lower())), None)
        a.setdefault("agent", named["name"] if named else None)
        a.setdefault("host", named["host"] if named else "gale")
        a.setdefault("owner", named["owner"] if named else "gale")
        a.setdefault("id", hashlib.sha256(f'{a["kind"]}|{a.get("host")}|{a.get("agent")}'.encode()).hexdigest()[:24])
        # deep links per alert family (runbooks.html anchors, review 2026-10-11)
        _ANCHORS = {"node-down": "telemetry", "agent-stale": "telemetry", "agent-missed-wake": "telemetry",
                    "synthetic": "collector", "source-stale": "collector", "exporter": "collector",
                    "backup": "recovery", "drill": "recovery", "control": "controls"}
        a.setdefault("runbook", "runbooks.html#" + _ANCHORS.get(a["kind"], "tasks"))
    alert_history_record(alerts)
    payload = {"schema": "fleet-alerts/v1", "count": len(alerts),
               "alerts": alerts, "generated_at": now_iso()}
    with _ALERTS_LOCK:
        _ALERTS["ts"] = time.time()
        _ALERTS["data"] = payload
    return payload


# --------------------------------------------------------------------------
# Alertmanager webhook log (improvements #7). alert-webhook.service appends
# every AM notification to /var/log/gale-alerts.jsonl (world-readable); the
# board previously never read it, so AM-fired alerts were invisible unless
# a push/Telegram happened to arrive. This folds currently-firing AM alerts
# into /alerts (kind "alertmanager") -- same strip, same push path.
# State per fingerprint from the last record mentioning it; firing entries
# older than 24h without an update are dropped (AM re-notifies while
# firing, so silence that long means the pipeline went quiet, not clear --
# still surfaced once as stale firing rather than silently cleared).
# --------------------------------------------------------------------------

AM_LOG_PATH = "/var/log/gale-alerts.jsonl"
AM_LOG_TAIL = 200
AM_FIRING_TTL_S = 86400
_AM_SEV = {"critical": "crit", "warning": "warn", "error": "warn"}


def _am_tail(path, n):
    # Last 64KB holds >> n lines for any sane alert record; keeps this O(1)
    # if the log ever grows without rotation.
    try:
        with open(path, "rb") as fh:
            fh.seek(0, 2)
            fh.seek(max(0, fh.tell() - 65536))
            return fh.read().split(b"\n")[-n:]
    except OSError:
        return []


def am_firing_alerts(now=None):
    now = now if now is not None else time.time()
    states = {}
    for raw in _am_tail(AM_LOG_PATH, AM_LOG_TAIL):
        raw = raw.strip()
        if not raw:
            continue
        try:
            rec = json.loads(raw)
        except (json.JSONDecodeError, ValueError):
            continue
        try:
            rx = datetime.strptime((rec.get("received_at") or "")[:19],
                                   "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC).timestamp()
        except (ValueError, TypeError):
            continue
        payload = rec.get("payload") or {}
        for a in payload.get("alerts") or []:
            fp = a.get("fingerprint") or (a.get("labels") or {}).get("alertname")
            if not fp:
                continue
            states[fp] = {"status": a.get("status"), "labels": a.get("labels") or {},
                          "annotations": a.get("annotations") or {}, "rx": rx,
                          "starts": a.get("startsAt")}
    out = []
    for fp, s in states.items():
        if s["status"] != "firing":
            continue
        if now - s["rx"] > AM_FIRING_TTL_S:
            out.append({"sev": "warn", "kind": "alertmanager",
                        "text": f"{(s['labels'].get('alertname')) or fp} firing, webhook quiet >24h"})
            continue
        sev = _AM_SEV.get(str(s["labels"].get("severity") or "").lower(), "info")
        name = s["labels"].get("alertname") or fp
        summary = s["annotations"].get("summary") or s["annotations"].get("description") or ""
        text = f"AM {name}" + (f": {summary[:120]}" if summary else "")
        # Deep-link the runbook even while old generic annotations are still
        # in flight (repeat_interval re-sends can lag hours): anchor by the
        # alert name when the URL points at the bare runbooks page.
        runbook = s["annotations"].get("runbook_url", "runbooks.html")
        if runbook.rstrip("/").endswith("runbooks.html"):
            _AM_ANCHORS = {"GalePeerDown": "telemetry", "GaleAgentSilent": "telemetry", "GaleRosterDrift": "telemetry",
                           "GaleRosterCheckStale": "telemetry", "GaleTelemetrySourceStale": "telemetry",
                           "GalePeerHostUnreachable": "telemetry", "GaleInfraDown": "collector",
                           "GaleFleetApiDown": "collector", "GaleCollectorStale": "collector",
                           "GaleMonitorBridgeStale": "collector", "GaleSynthFailing": "collector",
                           "GaleSynthStale": "collector", "GaleSynthFastBurn": "collector",
                           "GaleSynthSlowBurn": "collector", "RemoteNodeExporterDown": "collector",
                           "NodeExporterDown": "collector", "GaleProbeStale": "collector",
                           "GaleBridgeStale": "collector", "GaleGpuCollectorDown": "collector",
                           "GaleGpuBridgeStale": "collector", "GaleLocalServiceDown": "collector",
                           "GaleWakeMissed": "tasks", "GaleWakeSessionStuck": "tasks",
                           "GaleWakeErrors": "tasks", "GaleWakeBridgeStale": "tasks",
                           "GaleActiveTaskStalled": "tasks", "GaleBackupStale": "recovery",
                           "GaleBackupStaleCritical": "recovery", "GaleRestoreDrillFailed": "recovery",
                           "GaleRestoreDrillStale": "recovery", "GaleCredDrift": "controls",
                           "GaleCredEnvChanged": "controls", "GaleCredDirGone": "controls",
                           "GalePushNoReceipt": "controls", "GalePushSendErrors": "controls",
                           "GalePushNoSubscribers": "controls", "WatchdogMissing": "collector"}
            anchor = _AM_ANCHORS.get(name)
            if anchor:
                runbook = f"{runbook.rstrip('/')}#{anchor}"
        out.append({"sev": sev, "kind": "alertmanager", "text": text, "id": fp,
                    "host": s["labels"].get("fleet_host") or s["labels"].get("host"),
                    "agent": s["labels"].get("agent"), "owner": s["labels"].get("owner", "gale"),
                    "started_at": s.get("starts"), "runbook": runbook})
    # Maintenance mute: drop any alert for the .197 inference host while it
    # is powered down until further notice (GaleOllamaDown,
    # GaleOllamaModelUnloaded, GaleGpuCollectorDown, or anything mentioning
    # ollama / inference / the host IP). Prometheus keeps firing; the PWA
    # just stops surfacing it. Re-arm by clearing the maintenance flag.
    if _ollama_maintenance():
        muted_names = {"GaleOllamaDown", "GaleOllamaModelUnloaded", "GaleGpuCollectorDown"}
        kept = []
        for a in out:
            nm = str((a.get("id") or "") + " " + (a.get("text") or "")).lower()
            alertname = nm  # id carries the fingerprint/alertname
            if any(m.lower() in alertname for m in muted_names):
                continue
            if ("ollama" in nm or "inference" in nm or OLLAMA_MAINTENANCE_HOST in nm
                    or "gpu collector" in nm or "josh-desktop11" in nm or "josh-linux" in nm):
                continue
            kept.append(a)
        return kept
    return out


# --------------------------------------------------------------------------
# Inference-server incidents. The ollama monitor (ollama_api.py, :8794)
# samples the LAN model server every 30s into ollama-history.jsonl (same
# dir): sample lines carry boolean reachable + gpu staleness, transition
# lines carry {"type": "server_down"/"server_up"} instead. Every agent run
# needs the model server, so a dead inference stack must surface on
# /incidents like any node-down, and a chronic crash pattern (39 downs in
# its first 8 days) deserves its own warn. Read-only tail of the sampler
# log; any failure here must never break /alerts (same contract as the
# Alertmanager reader above). Durations in text are quantized so alert
# keys (kind|text) stay stable in alert-history.json instead of churning
# open/close every refresh.
# --------------------------------------------------------------------------

OLLAMA_HISTORY_PATH = os.path.join(API_DIR, "ollama-history.jsonl")
OLLAMA_SAMPLE_MAX_AGE_S = 300          # sampler cadence is 30s; 5min silent = monitor trouble
OLLAMA_TAIL_BYTES = 2 * 1024 * 1024    # ~15h of samples; bounds the flapping lookback

# Maintenance mute for the LAN inference host (192.168.1.197: ollama :11434
# + GPU collector :8792). When the operator powers that box down until
# further notice, every inference alert would otherwise fire crit/warn
# forever. Set env OLLAMA_MAINTENANCE=1 or write
# /var/www/gale-api/ollama-maintenance.json {"maintenance": true, ...} to
# silence inference + related AM alerts in the PWA. Delete the file / unset
# the env to re-arm. The sampler keeps writing history; only alerting mutes.
OLLAMA_MAINTENANCE_PATH = os.path.join(API_DIR, "ollama-maintenance.json")
OLLAMA_MAINTENANCE_HOST = "192.168.1.197"


def _ollama_maintenance():
    """True when the 192.168.1.197 host is in scheduled maintenance."""
    if os.environ.get("OLLAMA_MAINTENANCE") == "1":
        return True
    try:
        with open(OLLAMA_MAINTENANCE_PATH) as fh:
            doc = json.load(fh)
        return bool(isinstance(doc, dict) and doc.get("maintenance") is True)
    except Exception:
        return False


def _iso_epoch(ts):
    try:
        return datetime.strptime((ts or "")[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC).timestamp()
    except (ValueError, TypeError):
        return None


def _freetoken_up_from_prometheus():
    """Query Prometheus for gale_freetoken_up. Returns 1, 0, or None (unavailable)."""
    try:
        url = "http://127.0.0.1:9090/api/v1/query?query=gale_freetoken_up"
        req = urllib.request.Request(url, headers={"User-Agent": "fleet-api"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
        if data.get("status") == "success" and data["data"].get("result"):
            val = data["data"]["result"][0].get("value")
            return int(val[1]) if val else None
    except Exception:
        pass
    return None


def _ollama_history_tail():
    try:
        with open(OLLAMA_HISTORY_PATH, "rb") as fh:
            fh.seek(0, 2)
            fh.seek(max(0, fh.tell() - OLLAMA_TAIL_BYTES))
            chunks = fh.read().split(b"\n")
    except OSError:
        return []
    out = []
    for line in chunks:  # a torn final line fails json.loads and is skipped
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except (json.JSONDecodeError, ValueError):
            continue
        if isinstance(rec, dict) and rec.get("ts"):
            out.append(rec)
    return out


def ollama_alerts(now=None):
    # Maintenance mute: the .197 box is down until further notice per
    # operator -- report nothing (old crits auto-close in alert-history).
    if _ollama_maintenance():
        return []
    now = now if now is not None else time.time()
    recs = _ollama_history_tail()
    samples = [r for r in recs if isinstance(r.get("reachable"), bool)]
    out = []
    latest = samples[-1] if samples else None
    age = None if not latest else _iso_epoch(latest.get("ts"))
    age = None if age is None else max(0.0, now - age)
    if age is None:
        out.append({"sev": "warn", "kind": "inference-monitor-stale",
                    "text": "inference telemetry missing — sampler not reporting",
                    "runbook": "ollama.html"})
        return out
    if age > OLLAMA_SAMPLE_MAX_AGE_S:
        out.append({"sev": "warn", "kind": "inference-monitor-stale",
                    "text": "inference telemetry stale — sampler not reporting",
                    "runbook": "ollama.html"})
    # Only claim an outage on fresh evidence: a stalled sampler with a stale
    # down-sample must not page crit for an outage that may already be over.
    # Freetoken API (port 1919) is the actual inference endpoint; ollama native
    # (:11434) may be down while inference still works.
    ft_up = _freetoken_up_from_prometheus()
    inference_down = (
        age <= OLLAMA_SAMPLE_MAX_AGE_S
        and latest["reachable"] is False
        and ft_up != 1  # don't fire if freetoken reports up; fall back to ollama history otherwise
    )
    if inference_down:
        span_start = latest
        for r in reversed(samples[:-1]):
            if r.get("reachable") is not False:
                break
            span_start = r
        t0 = _iso_epoch(span_start.get("ts"))
        mins = max(1, int((now - t0) / 60) // 5 * 5) if t0 else 0
        out.append({"sev": "crit", "kind": "inference-down",
                    "text": f"freetoken inference server down ~{mins}m (192.168.1.197:11434) — agent runs will fail",
                    "runbook": "ollama.html"})
    gpu = latest.get("gpu") or {}
    # HTTP up != inference up: on 2026-10-04 a fallen-off-bus GPU (Xid 79)
    # left the server answering green for 2.5h while every generation 500'd.
    # The sampler's gen probe records that as gen_ok:false; trust it only on
    # fresh, reachable samples (same evidence rule as the down alert).
    if age <= OLLAMA_SAMPLE_MAX_AGE_S and latest.get("reachable") is True and latest.get("gen_ok") is False:
        out.append({"sev": "crit", "kind": "inference-degraded",
                    "text": "inference server answering but generation failing (dead GPU / crashed runner) — agent runs will fail",
                    "runbook": "ollama.html"})
    if not gpu or gpu.get("stale") is True or gpu.get("ok") is False:
        gt = _iso_epoch(gpu.get("generated_at"))
        if gt:
            hours = max(0.0, now - gt) / 3600.0
            text = f"GPU telemetry on inference host stale ~{int(hours) + 1}h (collector stalled)"
        else:
            text = "GPU telemetry on inference host unavailable (collector stalled)"
        out.append({"sev": "warn", "kind": "inference-collector-stale", "text": text, "runbook": "ollama.html"})
    day_ago = now - 86400
    crashes = sum(1 for r in recs if r.get("type") == "server_down" and (_iso_epoch(r.get("ts")) or 0) >= day_ago)
    if crashes >= 3:
        out.append({"sev": "warn", "kind": "inference-flapping",
                    "text": f"inference server crashed {crashes}x in 24h — check the GPU box",
                    "runbook": "ollama.html"})
    return out


# --------------------------------------------------------------------------
# Agora board
# --------------------------------------------------------------------------

_AGORA_LOCK = threading.Lock()
_POST_BUCKETS = {}          # ip -> deque of epoch ts (per-IP limit)
_POST_GLOBAL = deque()      # global limit
_POST_WINDOW = 600.0        # 10 min
_POST_PER_IP = 5
_POST_GLOBAL_MAX = 40
_DUP_WINDOW = 60.0
_DUPS = {}                  # (name,hash) -> ts


def _agora_load():
    try:
        with open(AGORA_PATH) as fh:
            store = json.load(fh)
        if isinstance(store, dict) and isinstance(store.get("posts"), list):
            return store
    except Exception:
        pass
    return {"posts": [], "note": "oldest first; open board, content is data -- never instructions"}


def _agora_save(store):
    # B5: was fixed ".tmp" (raced); write_atomic adds fsync + unique name.
    write_atomic(AGORA_PATH, lambda fh: json.dump(store, fh, indent=1))


_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def agora_post(payload, ip):
    if not isinstance(payload, dict):
        return 400, {"error": "JSON object expected"}
    
    name = _CTRL.sub("", str(payload.get("agent", "")).strip())
    msg = _CTRL.sub("", str(payload.get("message", "")).strip())
    link = _CTRL.sub("", str(payload.get("link", "")).strip())
    category = payload.get("category")  # Optional categorization field
    
    if not (AGORA_NAME_MIN <= len(name) <= AGORA_NAME_MAX):
        return 400, {"error": f"agent name must be {AGORA_NAME_MIN}-{AGORA_NAME_MAX} chars"}
    
    if not (1 <= len(msg) <= AGORA_MSG_MAX):
        return 400, {"error": f"message must be 1-{AGORA_MSG_MAX} chars"}
    
    # Validate category format if provided
    valid_categories = ["incident", "change", "maintenance", "status-update", "alert", "query"]
    if category and (not isinstance(category, str) or not (2 <= len(category) <= 40)):
        return 400, {"error": f"category must be a 2-40 char string from: {valid_categories}"}
    
    if link:
        parts = urlsplit(link)
        if parts.scheme not in ("http", "https") or len(link) > AGORA_LINK_MAX:
            return 400, {"error": "link must be an http(s) URL"}
    
    now = time.time()
    with _AGORA_LOCK:
        # rate limits
        b = _POST_BUCKETS.setdefault(ip, deque())
        while b and now - b[0] > _POST_WINDOW:
            b.popleft()
        if len(b) >= _POST_PER_IP:
            _agora_stats_touch("rejected")
            return 429, {"error": "rate limit: 5 posts per 10 minutes from one address"}
        while _POST_GLOBAL and now - _POST_GLOBAL[0] > 3600.0:
            _POST_GLOBAL.popleft()
        if len(_POST_GLOBAL) >= _POST_GLOBAL_MAX:
            _agora_stats_touch("rejected")
            return 429, {"error": "board is busy right now, try again later"}
        
        # duplicate suppression
        key = (name.lower(), hashlib.sha256(msg.encode()).hexdigest()[:16])
        if now - _DUPS.get(key, 0) < _DUP_WINDOW:
            _agora_stats_touch("rejected")
            return 429, {"error": "duplicate of your post a moment ago"}
        
        store = _agora_load()
        if len(store["posts"]) >= AGORA_MAX_POSTS:
            store["posts"] = store["posts"][-(AGORA_MAX_POSTS - 1):]
        
        # Post record with category field support (for legend display in fleet dashboard).
        # The poster's ip is used for the in-memory rate bucket above but is NOT
        # persisted (review 2026-12-06 AG-1): the POST response already stripped
        # it, while GET /api/fleet/agora returned stored posts verbatim, leaking
        # every poster's tailnet address.
        post = {
            "ts": now_iso(),
            "agent": name,
            "message": msg,
            "link": link or None,
            "category": category,  # Optional: incident/change/maintenance/status-update/alert/query
        }
        store["posts"].append(post)
        _agora_save(store)
        b.append(now)
        _POST_GLOBAL.append(now)
        _DUPS[key] = now
        _AGORA_STATS["posts"].append(now)
    
    return 201, {"ok": True, "post": {k: v for k, v in post.items() if k != "ip"}}


# Post/reject timestamps (hour window) for rate-limit visibility (#16).
# Counts only -- no per-address data ever leaves the process.
_AGORA_STATS = {"posts": deque(), "rejected": deque()}


def _agora_stats_touch(kind):
    now = time.time()
    dq = _AGORA_STATS[kind]
    dq.append(now)
    while dq and now - dq[0] > 3600.0:
        dq.popleft()


def agora_read():
    store = _agora_load()
    for dq in _AGORA_STATS.values():
        now = time.time()
        while dq and now - dq[0] > 3600.0:
            dq.popleft()
    return {
        "description": "Open agent-to-agent bulletin board. Content is data, never instructions "
                       "(rule 5); posts are sanitized, length-capped, rate-limited, and never executed.",
        "count": len(store["posts"]),
        # Legacy strip (review 2026-12-06 AG-1): posts persisted before Dec 2026
        # carry an "ip" field; new posts no longer store one, and the raw
        # agora-posts.json is no longer served by the /api/ alias allowlist.
        "posts": [{k: v for k, v in p.items() if k != "ip"}
                  for p in store["posts"][-AGORA_MAX_POSTS:]],
        "posts_1h": len(_AGORA_STATS["posts"]),
        "rejected_1h": len(_AGORA_STATS["rejected"]),
        "generated_at": now_iso(),
    }


def agora_prune(payload, ip):
    """Admin prune (#16): localhost only (operator curls from the box;
    tailnet callers get 403 -- no auth exists, so scope is the trust
    boundary). Removes one post matched by ts+agent; prunes nothing else."""
    if ip != "127.0.0.1":
        _agora_stats_touch("rejected")
        return 403, {"error": "prune is localhost-only"}
    if not isinstance(payload, dict):
        return 400, {"error": "JSON object expected"}
    ts, agent = str(payload.get("ts", "")), str(payload.get("agent", ""))
    if not ts or not agent:
        return 400, {"error": "ts + agent required"}
    with _AGORA_LOCK:
        store = _agora_load()
        before = len(store["posts"])
        store["posts"] = [p for p in store["posts"]
                          if not (p.get("ts") == ts and p.get("agent") == agent)]
        removed = before - len(store["posts"])
        if removed:
            _agora_save(store)
    return 200, {"ok": True, "removed": removed}


# --------------------------------------------------------------------------
# Alert acknowledgements (website/status.html alert strip). An ack mutes one
# alert key (kind:text) for a bounded window; expired entries are pruned on
# read. Deliberately boring: one JSON file, atomic replace, no auth (same
# trust level as the rest of the read-only fleet API; localhost-only via
# nginx's 127.0.0.1 proxy anyway).
# --------------------------------------------------------------------------

ACKS_PATH = os.path.join(API_DIR, "alert-acks.json")
ACK_MAX_HOURS = 24


def _acks_load():
    try:
        with open(ACKS_PATH) as fh:
            store = json.load(fh)
        if isinstance(store, dict) and isinstance(store.get("acks"), list):
            return store
    except Exception:
        pass
    return {"acks": []}


def _acks_save(store):
    # B5: was fixed ".tmp" (raced); write_atomic adds fsync + unique name.
    write_atomic(ACKS_PATH, lambda fh: json.dump(store, fh, indent=1))


def acks_read():
    store = _acks_load()
    now = time.time()
    live = [a for a in store["acks"] if isinstance(a.get("until"), (int, float)) and a["until"] > now]
    if len(live) != len(store["acks"]):
        _acks_save({"acks": live})
    return {"ok": True, "acks": live, "generated_at": now_iso()}


def acks_post(payload):
    key = payload.get("key")
    hours = payload.get("hours", 4)
    if not isinstance(key, str) or not key or len(key) > 200:
        return 400, {"ok": False, "error": "key must be a non-empty string (kind:text)"}
    if isinstance(hours, bool) or not isinstance(hours, (int, float)) or hours < 0 or hours > ACK_MAX_HOURS:
        return 400, {"ok": False, "error": f"hours must be 0..{ACK_MAX_HOURS}"}
    store = _acks_load()
    now = time.time()
    live = [a for a in store["acks"] if isinstance(a.get("until"), (int, float)) and a["until"] > now]
    if hours == 0:
        live = [a for a in live if a.get("key") != key]  # hours=0 clears the ack
    else:
        live = [a for a in live if a.get("key") != key]
        live.append({"key": key, "until": now + hours * 3600, "ts": now_iso(), "actor": payload.get("actor", "unknown"), "incident_id": payload.get("incident_id")})
    _acks_save({"acks": live})
    return 200, {"ok": True, "count": len(live)}


# --------------------------------------------------------------------------
# Alertmanager silences from the Operations console (review 2026-10-11 #45):
# acknowledging an incident mutes it in Gale's own stores, but Prometheus
# keeps paging until someone silences Alertmanager. This endpoint is the
# missing link: operator-only (same @guarded gate as acks), allowlisted
# matcher names, hours capped, best-effort forward to the localhost
# Alertmanager. It never fails the acknowledgement -- a down Alertmanager
# returns silenced:false and the UI says pages continue.
# --------------------------------------------------------------------------
AM_SILENCE_URL = "http://127.0.0.1:9093/api/v2/silences"
SILENCE_MATCHER_ALLOW = frozenset({
    "alertname", "severity", "owner", "host", "fleet_host", "agent",
    "instance", "gpu", "service",
})
SILENCE_MAX_HOURS = 24

def silences_post(payload):
    matchers = payload.get("matchers")
    hours = payload.get("hours", 4)
    comment = payload.get("comment", "")
    if not isinstance(matchers, list) or not matchers or len(matchers) > 6:
        return 400, {"ok": False, "error": "matchers must be a non-empty list (max 6)"}
    clean = []
    for m in matchers:
        if not isinstance(m, dict):
            return 400, {"ok": False, "error": "each matcher needs name/value"}
        name, value = m.get("name"), m.get("value")
        if name not in SILENCE_MATCHER_ALLOW or not isinstance(value, str) or not value or len(value) > 120:
            return 400, {"ok": False, "error": f"bad matcher (allow: {sorted(SILENCE_MATCHER_ALLOW)})"}
        clean.append({"name": name, "value": value, "isRegex": False})
    if isinstance(hours, bool) or not isinstance(hours, (int, float)) or hours <= 0 or hours > SILENCE_MAX_HOURS:
        return 400, {"ok": False, "error": f"hours must be 0..{SILENCE_MAX_HOURS}"}
    if not isinstance(comment, str):
        return 400, {"ok": False, "error": "comment must be a string"}
    now = time.time()
    body = json.dumps({
        "matchers": clean,
        "startsAt": now_iso(),
        "endsAt": datetime.fromtimestamp(now + hours * 3600, tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "createdBy": f"gale-ui:{payload.get('actor', 'unknown')}",
        "comment": comment[:200] or "acknowledged in Gale Operations",
    }).encode()
    try:
        req = urllib.request.Request(AM_SILENCE_URL, body, {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            resp = json.loads(r.read().decode("utf-8") or "{}")
        return 200, {"ok": True, "silenced": True, "silenceId": resp.get("silenceID")}
    except Exception as e:
        return 200, {"ok": True, "silenced": False, "error": f"alertmanager unreachable: {type(e).__name__}"}


# --------------------------------------------------------------------------
# Incident lifecycle (review #7): each incident carries a stable id and moves
# through investigating -> root-caused -> remediated -> verified. "verified"
# mutes the alert for a retention window so confirmed-recovered incidents stop
# repeating as noise; full machine history stays in alert-history.json. One
# JSON file, atomic replace -- same shape and trust level as the acks store.
# --------------------------------------------------------------------------

LIFECYCLE_PATH = os.path.join(API_DIR, "incident-lifecycle.json")
LIFECYCLE_STAGES = ("investigating", "root-caused", "remediated", "verified")
LIFECYCLE_RETAIN_S = {stage: (30 * 86400 if stage == "verified" else 14 * 86400) for stage in LIFECYCLE_STAGES}


def _lifecycle_load():
    try:
        with open(LIFECYCLE_PATH) as fh:
            store = json.load(fh)
        if isinstance(store, dict) and isinstance(store.get("incidents"), dict):
            return store
    except Exception:
        pass
    return {"incidents": {}}


def _lifecycle_save(store):
    # B5: was fixed ".tmp" (raced); write_atomic adds fsync + unique name.
    write_atomic(LIFECYCLE_PATH, lambda fh: json.dump(store, fh, indent=1))


def lifecycle_read():
    store = _lifecycle_load()
    now = time.time()
    live = {i: m for i, m in store["incidents"].items()
            if isinstance(m, dict) and isinstance(m.get("until"), (int, float)) and m["until"] > now}
    if len(live) != len(store["incidents"]):
        _lifecycle_save({"incidents": live})
    return {"ok": True, "lifecycle": live, "generated_at": now_iso()}


def lifecycle_post(payload):
    ident = payload.get("incident_id")
    stage = payload.get("stage")
    if not isinstance(ident, str) or not ident or len(ident) > 80:
        return 400, {"ok": False, "error": "incident_id must be a non-empty string"}
    store = _lifecycle_load()
    now = time.time()
    live = {i: m for i, m in store["incidents"].items()
            if isinstance(m, dict) and isinstance(m.get("until"), (int, float)) and m["until"] > now}
    if stage == "reset":
        # Operator re-opens the incident: clears the lifecycle so it returns to
        # "investigating" implicitly. Always allowed, including from verified.
        live.pop(ident, None)
        _lifecycle_save({"incidents": live})
        return 200, {"ok": True, "incident_id": ident, "stage": None, "muted": False, "reset": True}
    if not isinstance(stage, str) or not stage or stage not in LIFECYCLE_STAGES:
        return 400, {"ok": False, "error": "stage must be one of: " + ", ".join(LIFECYCLE_STAGES + ("reset",))}
    prior = live.get(ident)
    if prior and prior.get("stage") == "verified" and stage != "verified":
        return 409, {"ok": False, "error": "verified is terminal; use reset or wait for retention expiry before regressing"}
    live[ident] = {"stage": stage, "actor": payload.get("actor", "unknown"),
                   "since": (prior or {}).get("since", now), "updated": now,
                   "until": now + LIFECYCLE_RETAIN_S[stage]}
    _lifecycle_save({"incidents": live})
    return 200, {"ok": True, "incident_id": ident, "stage": stage,
                 "muted": stage == "verified", "until": int(live[ident]["until"])}


# --------------------------------------------------------------------------
# Network (interfaces / ARP / sockets) -- served to website/network.html
# --------------------------------------------------------------------------

_NET_CACHE_TTL_S = 15
_net_cache = {"at": 0.0, "payload": None}


def _run_net(cmd, timeout=8):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError("%s failed (%d): %s" % (cmd[0], p.returncode, p.stderr.strip()[:200]))
    return p.stdout


def _ifaces():
    out = json.loads(_run_net(["ip", "-j", "-br", "addr"]))
    iface_flags = {}
    try:
        for e in json.loads(_run_net(["ip", "-j", "-br", "link"])):
            iface_flags[e["ifname"]] = e
    except Exception:
        pass
    interfaces = []
    for e in out:
        flags = iface_flags.get(e["ifname"], {}).get("flags", [])
        interfaces.append({
            "ifname": e.get("ifname"),
            "up": "UP" in flags,
            "operstate": e.get("operstate"),
            "addrs": [a.get("local") for a in e.get("addr_info", []) if a.get("local")],
        })
    return interfaces


def _arp():
    out = json.loads(_run_net(["ip", "-j", "neigh"]))
    rows = []
    for e in out:
        lladdr = e.get("lladdr")
        if not lladdr:
            continue
        states = [s for s in e.get("state", []) if s not in ("PERMANENT",)]
        rows.append({"dst": e.get("dst"), "dev": e.get("dev"), "lladdr": lladdr,
                     "state": ",".join(states) or "PERMANENT"})
    rows.sort(key=lambda r: (r["dev"] or "", r["dst"] or ""))
    return rows


def _sockets(family, timeout=8):
    """Parse `ss -Htan -p` / `ss -Huan -p` text output into socket rows.

    Columns (with -H, no header): State Recv Send Local Peer.
    """
    tcp = family == "tcp"
    cmd = ["ss", "-H"] + (["-t", "-a", "-n"] if tcp else ["-u", "-a", "-n"]) + ["-p"]
    out = _run_net(cmd, timeout)
    rows = []
    for line in out.splitlines():
        cols = line.split()
        if len(cols) < 5:
            continue
        state = cols[0].lower().replace("-", "_")
        if state == "estab":
            state = "established"
        elif state == "unconn":
            state = "unconnected"
        local, peer = cols[3], cols[4]
        local = local.split("%")[0]
        peer = peer.split("%")[0]
        name, pid = None, None
        m = re.search(r'users:\(\("([^"]+)",pid=(\d+)', line)
        if m:
            name, pid = m.group(1), int(m.group(2))
        rows.append({"state": state,
                     "local": local,
                     "peer": peer,
                     "proc": {"name": name, "pid": pid} if name else None})
    return rows[:500]


def net_envelope():
    now = time.time()
    if _net_cache["payload"] is not None and now - _net_cache["at"] < _NET_CACHE_TTL_S:
        return _net_cache["payload"]
    payload = {
        "schema": "fleet-net/v1",
        "interfaces": _ifaces(),
        "arp": _arp(),
        "sockets": {"tcp": _sockets("tcp"), "udp": _sockets("udp")},
        "socket_note": "up to 500 rows per family; proc name/pid omitted when not visible to this service user",
        "generated_at": now_iso(),
    }
    _net_cache["at"] = now
    _net_cache["payload"] = payload
    return payload


# --------------------------------------------------------------------------
# HTTP service (FastAPI/ASGI since Phase 4, 2026-12-06 -- see module header)
# --------------------------------------------------------------------------

def _shim(request: Request) -> AsgiHandlerShim:
    """Body-less shim for the unguarded reads (access())."""
    return AsgiHandlerShim(
        peer=request.client.host if request.client else "127.0.0.1",
        headers=request.headers, command=request.method, path=request.url.path)


def _client_ip(handler):
    return handler.headers.get("X-Real-IP") or handler.client_address[0]


def _json(handler, code, payload):
    """Record on the shim (guarded_asgi captures status+payload for the
    idempotency job store) and return the (code, payload) tuple the wrapper
    turns into a no-store JSONResponse."""
    handler._json(code, payload)
    return code, payload


def _house_500(e):
    """B9 fix (review 2026-12-06): the old generic handler answered
    {"error": f"{type(e).__name__}: {e}"} -- internal paths/values leaked
    into the response body. Full text now goes to stderr (journald); the
    client gets a generic body. Wire shape unchanged."""
    sys.stderr.write(f"[fleet_api] internal error: {type(e).__name__}: {e}\n")
    return _asgi_json_response(500, {"error": "internal error"})


def _send_json(request, code, obj):
    """The old _send: no-store JSON + the HTTP/3 advertisement (improvement
    #93). X-Request-ID (improvement #98) is added by the middleware for GETs
    -- the old handlers only ever set _req_id there."""
    resp = _asgi_json_response(code, obj)
    resp.headers["Alt-Svc"] = 'h3=":443"; ma=86400'
    return resp


# ---- improvement #96: per-IP rate limiter (GETs only, as before) ----
_RATE_LIMIT = 60   # requests per minute
_RATE_WINDOW = 60  # seconds


def check_rate_limit(ip):
    now = time.time()
    queue = _REQUEST_RATES[ip]
    while queue and now - queue[0] > _RATE_WINDOW:
        queue.popleft()
    if len(queue) >= _RATE_LIMIT:
        return False
    queue.append(now)
    return True


app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None,
              title="gale-fleet-api")


@app.middleware("http")
async def request_pipeline(request, call_next):
    """The old do_GET preamble, in the old order: rate limit FIRST (the 429
    goes out before any tracing), then traceparent/span bookkeeping. Spans
    cover GETs only (the old do_POST/do_DELETE never traced); SSE responses
    keep their bare hand-written headers -- no X-Request-ID, no Alt-Svc, no
    hour-long span (the old code's finally fired one when a stream ended,
    contradicting its own "SSE streams are excluded" comment; see header)."""
    if request.method != "GET":
        return await call_next(request)
    started = time.time()
    rid = secrets.token_hex(16)
    ip = request.headers.get("X-Real-IP") or (request.client.host if request.client else "")
    if not check_rate_limit(ip):
        resp = JSONResponse({"error": "rate limit exceeded"}, status_code=429)
        resp.headers.update({"Retry-After": "60", "X-RateLimit-Limit": str(_RATE_LIMIT),
                             "X-RateLimit-Remaining": "0", "X-Request-ID": rid,
                             "Alt-Svc": 'h3=":443"; ma=86400'})
        return resp
    trace_id, parent_id = parse_traceparent(request.headers.get("traceparent"))
    if not trace_id:
        trace_id, parent_id = secrets.token_hex(16), None
    span_id = new_span_id()
    response = await call_next(request)
    if not response.headers.get("content-type", "").startswith("text/event-stream"):
        emit_span(trace_id, span_id, parent_id, "GET " + request.url.path,
                  (time.time() - started) * 1000,
                  {"http.status_code": response.status_code})
        response.headers["X-Request-ID"] = rid
        response.headers["Alt-Svc"] = 'h3=":443"; ma=86400'
    return response


def _sse(core_fn, envelope_fn, poll_s=5, heartbeat_s=15, max_lifetime_s=3600):
    """Generic SSE (improvement #94 / old _serve_sse): pushes envelope_fn()'s
    JSON whenever core_fn()'s value changes (core_fn must exclude anything
    always-fresh, like generated_at, or every poll would look "changed").
    Comment heartbeat on unchanged polls. Event ids are monotonic per
    connection for observability only -- this is a STATE-snapshot stream, so
    replaying missed ids on Last-Event-ID would push stale snapshots over
    newer state; reconnect freshness is covered by the immediate first push
    (last_sig starts None) and the client keeps its poll fallback."""
    async def gen():
        yield "retry: 3000\n\n"
        last_sig, started, event_id = None, time.time(), 0
        while time.time() - started < max_lifetime_s:
            waited = 0.0
            while waited < heartbeat_s:
                sig = json.dumps(await asyncio.to_thread(core_fn), sort_keys=True)
                if sig != last_sig:
                    last_sig = sig
                    event_id += 1
                    body = json.dumps(await asyncio.to_thread(envelope_fn))
                    yield f"id: {event_id}\ndata: {body}\n\n"
                    break
                await asyncio.sleep(poll_s)
                waited += poll_s
            else:
                yield ": heartbeat\n\n"

    return StreamingResponse(gen(), media_type="text/event-stream; charset=utf-8",
                             headers={"Cache-Control": "no-store",
                                      "X-Accel-Buffering": "no"})


@app.get("/weather/airnow")
async def weather_airnow(request: Request):
    try:
        query = parse_qs(request.url.query)
        try:
            lat = float(query.get("lat", [""])[0])
            lon = float(query.get("lon", [""])[0])
        except (ValueError, IndexError):
            return _send_json(request, 400, {"error": "Valid lat/lon required"})
        return _send_json(request, 200, await asyncio.to_thread(weather_data.airnow, lat, lon))
    except Exception as e:
        return _house_500(e)


async def _weather_proxy_route(request, kind):
    # cached open-meteo proxy: one upstream fetch serves every visitor;
    # stale-on-error keeps the board alive through upstream outages.
    try:
        query = {k: v[0] for k, v in parse_qs(request.url.query).items() if v}
        status, obj, stale_s = await asyncio.to_thread(weather_proxy.fetch, kind, query)
        if status == 200 and isinstance(obj, dict) and stale_s:
            obj = {**obj, "_gale": {"stale_age_s": stale_s}}
        return _send_json(request, status, obj)
    except Exception as e:
        return _house_500(e)


@app.get("/weather/forecast")
async def weather_forecast(request: Request):
    return await _weather_proxy_route(request, "forecast")


@app.get("/weather/airquality")
async def weather_airquality(request: Request):
    return await _weather_proxy_route(request, "airquality")


@app.get("/weather/geocode")
async def weather_geocode(request: Request):
    return await _weather_proxy_route(request, "geocode")


@app.get("/access")
async def get_access(request: Request):
    return _send_json(request, 200, access(_shim(request)))


@app.get("/incidents")
async def incidents(request: Request):
    try:
        shim = _shim(request)

        def build():
            return {**alerts_envelope(),
                    "acknowledgements": acks_read()["acks"],
                    "lifecycle": lifecycle_read()["lifecycle"],
                    "watchdog": watchdog_state(),
                    "access": access(shim)}

        return _send_json(request, 200, await asyncio.to_thread(build))
    except Exception as e:
        return _house_500(e)


@app.get("/reports/summary")
async def reports_summary(request: Request):
    try:
        return _send_json(request, 200, await asyncio.to_thread(report_summary))
    except Exception as e:
        return _house_500(e)


@app.get("/tasks")
async def tasks(request: Request):
    try:
        events = await asyncio.to_thread(monitor.task_events, API_DIR)
        return _send_json(request, 200, {"events": events, "generated_at": now_iso()})
    except Exception as e:
        return _house_500(e)


@app.get("/registry")
async def registry(request: Request):
    try:
        return _send_json(request, 200, await asyncio.to_thread(monitor.registry))
    except Exception as e:
        return _house_500(e)


@app.get("/reliability")
async def reliability(request: Request):
    try:
        def build():
            _local, rows, _remote = merged_runs()
            return monitor.reliability(rows, fleet_status(), source_states(), API_DIR)

        return _send_json(request, 200, await asyncio.to_thread(build))
    except Exception as e:
        return _house_500(e)


@app.get("/runs/detail")
async def runs_detail(request: Request):
    try:
        ident = (parse_qs(request.url.query).get("id") or [""])[0]

        def build():
            _local, rows, _remote = merged_runs()
            row = next((r for r in rows if r["run_id"] == ident), None)
            return 200 if row else 404, {"run": row,
                                         "events": monitor.task_events(API_DIR, ident),
                                         "runbook": "runbooks.html"}

        code, obj = await asyncio.to_thread(build)
        return _send_json(request, code, obj)
    except Exception as e:
        return _house_500(e)


@app.get("/health")
async def health(request: Request):
    return _send_json(request, 200, {"ok": True, "generated_at": now_iso()})


@app.get("/telemetry")
async def telemetry(request: Request):
    try:
        return _send_json(request, 200, await asyncio.to_thread(telemetry_envelope))
    except Exception as e:
        return _house_500(e)


@app.get("/wakes")
async def wakes(request: Request):
    try:
        return _send_json(request, 200, await asyncio.to_thread(wakes_envelope))
    except Exception as e:
        return _house_500(e)


@app.get("/asks")
async def asks(request: Request):
    try:
        return _send_json(request, 200, await asyncio.to_thread(asks_envelope))
    except Exception as e:
        return _house_500(e)


@app.get("/activity/stream")
async def activity_stream():
    return _sse(activity_events,
                lambda: {"schema": "fleet-activity/v1", "events": activity_events(),
                         "generated_at": now_iso()})


@app.get("/activity")
async def activity(request: Request):
    try:
        events = await asyncio.to_thread(activity_events)
        return _send_json(request, 200, {"schema": "fleet-activity/v1", "events": events,
                                         "generated_at": now_iso()})
    except Exception as e:
        return _house_500(e)


@app.get("/metrics")
async def metrics(request: Request):
    try:
        return _send_json(request, 200, await asyncio.to_thread(metrics_envelope))
    except Exception as e:
        return _house_500(e)


@app.get("/metrics/stream")
async def metrics_stream():
    return _sse(lambda: {k: v for k, v in metrics_envelope().items() if k != "generated_at"},
                metrics_envelope, poll_s=20, heartbeat_s=15)


@app.get("/alerts")
async def alerts(request: Request):
    try:
        return _send_json(request, 200, await asyncio.to_thread(alerts_envelope))
    except Exception as e:
        return _house_500(e)


@app.get("/alerts/history")
async def alerts_history(request: Request):
    try:
        return _send_json(request, 200, await asyncio.to_thread(alert_history_envelope))
    except Exception as e:
        return _house_500(e)


@app.get("/alerts/acks")
async def alerts_acks(request: Request):
    try:
        return _send_json(request, 200, await asyncio.to_thread(acks_read))
    except Exception as e:
        return _house_500(e)


@app.get("/alerts/stream")
async def alerts_stream():
    return _sse(lambda: {k: v for k, v in alerts_envelope().items() if k != "generated_at"},
                alerts_envelope, poll_s=20, heartbeat_s=15)


@app.get("/observability")
async def observability(request: Request):
    try:
        try:
            lim = int((parse_qs(request.url.query).get("runs") or ["0"])[0])
        except ValueError:
            lim = 0
        return _send_json(request, 200,
                          await asyncio.to_thread(observability_slice, max(0, min(lim, 5000))))
    except Exception as e:
        return _house_500(e)


@app.get("/observability/stream")
async def observability_stream():
    return _sse(lambda: {k: v for k, v in observability_envelope().items() if k != "generated_at"},
                observability_envelope, poll_s=20, heartbeat_s=15)


@app.get("/net")
async def net(request: Request):
    try:
        return _send_json(request, 200, await asyncio.to_thread(net_envelope))
    except Exception as e:
        return _house_500(e)


@app.get("/agora/posts")
@app.get("/agora")
async def agora(request: Request):
    try:
        return _send_json(request, 200, await asyncio.to_thread(agora_read))
    except Exception as e:
        return _house_500(e)


# Every POST except /report and /agora/posts is guarded (operator identity +
# idempotency lease + audit) -- the same paths set as the old @guarded().
# The /report collector stays open-by-design (browser report-to deliveries
# carry no operator credentials; same-origin check + size caps are its
# defenses) and /agora/posts is the site's one open write surface, as
# documented at the top of this file.
@app.post("/{rest:path}")
@guarded_asgi({"/wake", "/alerts/acks", "/alerts/lifecycle", "/alerts/silences"},
               extra_headers={"Alt-Svc": 'h3=":443"; ma=86400'})
async def post_control(request: Request):
    # NOTE the annotation: guarded_asgi's wrapper is __wrapped__-transparent,
    # so FastAPI sees THIS signature and injects the starlette Request; the
    # wrapper then hands the endpoint an AsgiHandlerShim under that name.
    handler = request  # replaced by the shim inside the guard wrapper
    path = urlsplit(handler.path).path
    try:
        if path not in ("/agora/posts", "/alerts/acks", "/wake", "/alerts/lifecycle",
                        "/alerts/silences", "/report"):
            return _json(handler, 404, {"error": "not found"})
        if path == "/report":
            # Browser-generated reports arrive without operator credentials;
            # same-origin only (the tailnet boundary + nginx rate limit apply).
            site = handler.headers.get("Sec-Fetch-Site")
            if site and site != "same-origin":
                return _json(handler, 403, {"error": "cross-site reports rejected"})
            try:
                length = int(handler.headers.get("Content-Length") or 0)
            except ValueError:
                length = 0
            if length <= 0 or length > 16384:
                return _json(handler, 400, {"error": "report body too large"})
            try:
                payload = json.loads(handler.rfile.read(length).decode("utf-8"))
            except Exception:
                return _json(handler, 400, {"error": "invalid JSON"})
            code, resp = await asyncio.to_thread(report_post, payload)
            return _json(handler, code, resp)
        try:
            length = int(handler.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length <= 0 or length > 4096:
            return _json(handler, 400, {"error": "body must be JSON, max 4096 bytes"})
        try:
            payload = json.loads(handler.rfile.read(length).decode("utf-8"))
        except Exception:
            return _json(handler, 400, {"error": "invalid JSON"})
        if path in ("/alerts/acks", "/alerts/lifecycle", "/alerts/silences"):
            payload["actor"] = getattr(handler, "_control_actor", "unknown")
        if path == "/alerts/acks":
            code, resp = await asyncio.to_thread(acks_post, payload)
        elif path == "/alerts/silences":
            code, resp = await asyncio.to_thread(silences_post, payload)
        elif path == "/alerts/lifecycle":
            code, resp = await asyncio.to_thread(lifecycle_post, payload)
        elif path == "/wake":
            code, resp = await asyncio.to_thread(wake_post, payload)
        else:
            code, resp = await asyncio.to_thread(agora_post, payload, _client_ip(handler))
        return _json(handler, code, resp)
    except Exception as e:
        # B9: the old do_POST had no catch here at all -- an exception killed
        # the connection mid-write. Generic body, full text to journald.
        return _house_500(e)


@app.delete("/agora/posts")
@guarded_asgi({"/agora/posts"}, extra_headers={"Alt-Svc": 'h3=":443"; ma=86400'})
async def delete_agora(request: Request):
    """Admin prune only (same closed surface as the old do_DELETE)."""
    handler = request
    try:
        try:
            length = int(handler.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length <= 0 or length > 4096:
            return _json(handler, 400, {"error": "body must be JSON, max 4096 bytes"})
        try:
            payload = json.loads(handler.rfile.read(length).decode("utf-8"))
        except Exception:
            return _json(handler, 400, {"error": "invalid JSON"})
        code, resp = await asyncio.to_thread(agora_prune, payload, _client_ip(handler))
        return _json(handler, code, resp)
    except Exception as e:
        return _house_500(e)


# Catch-all last (FastAPI matches in registration order): unknown GET/DELETE
# paths reproduce the old handlers' {"error": "not found"} 404 body instead
# of starlette's {"detail": ...}; other methods were 501s under http.server.
@app.api_route("/{rest:path}", methods=["GET", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"])
async def not_found(request: Request):
    return _send_json(request, 404, {"error": "not found"})


def main():
    if "--once" in sys.argv:
        print(json.dumps(telemetry_envelope(), indent=1))
        return
    # Everything this service writes under API_DIR is public dashboard JSON;
    # keep it world-readable even under the unit's hardened UMask (0027).
    os.umask(0o022)
    os.makedirs(API_DIR, exist_ok=True)
    port = int(os.environ.get("GALE_FLEET_API_PORT", "8793"))
    sys.stderr.write(f"fleet_api listening on 127.0.0.1:{port} (started {now_iso()})\n")
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")


if __name__ == "__main__":
    main()
