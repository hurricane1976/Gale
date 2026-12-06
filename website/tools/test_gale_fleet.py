#!/usr/bin/env python3
# Run with the push venv: /opt/gale-push-venv314/bin/python3 tools/test_gale_fleet.py
# (FastAPI TestClient parity suite for the Phase 4 fleet_api ASGI port.
# GALE_API_DIR points at a temp dir so the acks/lifecycle/reports/agora
# stores never touch production. Every blocking envelope builder and every
# write-surface function (wake, silences, agora post/prune, report) is
# faked -- no subprocesses, no Alertmanager, no log scanning.)
"""Behavior parity tests: fleet_api.py (http.server -> FastAPI).

Contract under test (identical before/after the port, except the three
review-mandated changes documented in the module header):
  - house bodies: 404 {"error": "not found"}, no-store JSON, Alt-Svc on
    GET/POST/DELETE JSON responses, X-Request-ID on GET JSON only
  - per-IP GET rate limit 60/min: 429 with Retry-After + X-RateLimit-*
  - traceparent -> one span per non-SSE GET (name "GET <path>", status attr)
  - SSE: retry:3000 first, id/data frames, bare headers (no X-Request-ID/
    Alt-Svc), core-change detection excludes generated_at
  - guarded POSTs (/wake /alerts/acks /alerts/lifecycle /alerts/silences):
    403 before anything, actor injection, idempotency replay/409
  - /report and /agora/posts stay OPEN (no guard, no audit rows)
  - DELETE /agora/posts guarded prune; unknown paths house-404
  - B9: generic 500 {"error": "internal error"}, full text to stderr only
"""
import asyncio
import io
import json
import os
import shutil
import sys
import tempfile
from contextlib import redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..")
TMP = tempfile.mkdtemp(prefix="gale-fleet-test-")
API_TMP = os.path.join(TMP, "api")

for name in ("fleet_api.py", "control_access.py", "fleet_monitor.py",
             "atomic_write.py", "weather_data.py", "weather_proxy.py"):
    shutil.copy(os.path.join(SRC, name), os.path.join(TMP, name))

os.environ["GALE_API_DIR"] = API_TMP
os.environ["GALE_OPERATORS_PATH"] = os.path.join(TMP, "operators.json")
with open(os.environ["GALE_OPERATORS_PATH"], "w") as f:
    json.dump({"operators": ["testop"]}, f)

sys.path.insert(0, TMP)
from fastapi.testclient import TestClient

import control_access
import fleet_api as fa

fails = []
def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(name)


# ---- fakes for every blocking builder / write surface -------------------
spans = []
fa.emit_span = lambda trace_id, span_id, parent_id, name, dur_ms, attrs=None: \
    spans.append({"trace_id": trace_id, "span_id": span_id, "parent_id": parent_id,
                  "name": name, "dur_ms": dur_ms, "attrs": attrs or {}})

fa.alerts_envelope = lambda: {"schema": "fleet-alerts/v1", "incidents": [{"id": "a1"}],
                              "generated_at": "2026-12-06T00:00:00Z"}
fa.alert_history_envelope = lambda limit=60: {"schema": "fleet-alert-history/v1", "alerts": []}
fa.watchdog_state = lambda: {"ok": True}
fa.fleet_status = lambda: {}
fa.source_states = lambda: {}
fa.merged_runs = lambda: (None, [{"run_id": "r1", "model": "m"}], None)
fa.metrics_envelope = lambda: {"schema": "fleet-metrics/v1", "cpu": 0.1,
                               "generated_at": "2026-12-06T00:00:00Z"}
fa.activity_events = lambda: [{"kind": "wake", "agent": "gale"}]
fa.net_envelope = lambda: {"schema": "fleet-net/v1", "interfaces": []}
fa.telemetry_envelope = lambda: {"schema": "fleet-telemetry/v1"}
fa.wakes_envelope = lambda: {"wakes": []}
fa.asks_envelope = lambda: {"asks": []}
fa.report_summary = lambda: {"counts": {}}
fa.agora_read = lambda: {"ok": True, "posts": []}
obs_limits = []
def fake_slice(limit):
    obs_limits.append(limit)
    return {"schema": "fleet-observability/v1", "runs": []}
fa.observability_slice = fake_slice
fa.observability_envelope = lambda: {"schema": "fleet-observability/v1", "runs": [],
                                     "generated_at": "2026-12-06T00:00:00Z"}
fa.monitor.task_events = lambda api_dir, ident=None: [{"event": "x", "id": ident}]
fa.monitor.registry = lambda: {"agents": []}
fa.monitor.reliability = lambda rows, status, states, api_dir: {"ok": True, "rows": len(rows)}
fa.weather_data.airnow = lambda lat, lon: {"ok": True, "lat": lat, "lon": lon}
wp_calls = []
def fake_wx_fetch(kind, query):
    wp_calls.append((kind, query))
    if kind == "forecast":
        return 200, {"latitude": 1.0, "daily": {}}, 42
    return 200, {"results": []}, None

fa.weather_proxy.fetch = fake_wx_fetch

writes = []
fa.wake_post = lambda payload: (writes.append(("wake", payload)) or (200, {"ok": True, "waking": ["gale"]}))
fa.silences_post = lambda payload: (writes.append(("silences", payload))
                                    or (200, {"ok": True, "silenced": True, "silenceId": "s1"}))
fa.agora_post = lambda payload, ip: (writes.append(("agora", payload, ip))
                                     or (201, {"ok": True, "post": {"id": "p1"}}))
fa.agora_prune = lambda payload, ip: (writes.append(("prune", payload, ip))
                                      or (200, {"ok": True, "removed": 3}))
fa.report_post = lambda payload: (writes.append(("report", payload)) or (200, {"ok": True, "stored": 1}))

_real_actor = control_access.actor
def set_operator(on):
    control_access.actor = (lambda handler: "testop") if on else (lambda handler: None)

audit_path = os.path.join(API_TMP, "control-audit.jsonl")
def audit_lines():
    try:
        return open(audit_path).read().splitlines()
    except FileNotFoundError:
        return []

TRACE = "00-" + "a" * 32 + "-" + "b" * 16 + "-01"

with TestClient(fa.app) as c:
    # ---- GET basics + tracing + headers ----
    spans.clear()
    r = c.get("/health", headers={"traceparent": TRACE})
    check("GET /health shape", r.status_code == 200 and r.json()["ok"] is True
          and "generated_at" in r.json(), r.text)
    check("GET no-store + Alt-Svc + X-Request-ID",
          r.headers.get("cache-control") == "no-store"
          and r.headers.get("alt-svc", "").startswith('h3=":443"')
          and len(r.headers.get("x-request-id", "")) == 32, str(dict(r.headers)))
    check("traceparent -> span", len(spans) == 1 and spans[0]["trace_id"] == "a" * 32
          and spans[0]["parent_id"] == "b" * 16 and spans[0]["name"] == "GET /health"
          and spans[0]["attrs"]["http.status_code"] == 200, str(spans))
    spans.clear()
    c.get("/health", headers={"traceparent": "garbage"})
    check("bad traceparent -> fresh trace, no parent", len(spans) == 1
          and len(spans[0]["trace_id"]) == 32 and spans[0]["parent_id"] is None, str(spans))
    spans.clear()
    c.get("/nope-404")
    check("404 still spans", len(spans) == 1 and spans[0]["attrs"]["http.status_code"] == 404, str(spans))

    r = c.get("/access")
    check("GET /access shape", r.status_code == 200
          and set(r.json()) == {"role", "can_write", "actor", "method"}, r.text)

    # ---- rate limit (per-IP GET 60/min) ----
    fa._REQUEST_RATES.clear()
    codes = [c.get("/health", headers={"X-Real-IP": "5.5.5.5"}).status_code for _ in range(61)]
    check("rate limit: 60 ok then 429", codes[:60] == [200] * 60 and codes[60] == 429,
          str(codes[58:]))
    r = c.get("/health", headers={"X-Real-IP": "5.5.5.5"})
    check("429 house headers", r.status_code == 429
          and r.json() == {"error": "rate limit exceeded"}
          and r.headers.get("retry-after") == "60"
          and r.headers.get("x-ratelimit-limit") == "60"
          and r.headers.get("x-ratelimit-remaining") == "0"
          and len(r.headers.get("x-request-id", "")) == 32, str(dict(r.headers)))
    fa._REQUEST_RATES.clear()

    # ---- weather proxies ----
    r = c.get("/weather/airnow")
    check("airnow missing params -> 400", r.status_code == 400
          and r.json() == {"error": "Valid lat/lon required"}, r.text)
    r = c.get("/weather/airnow?lat=40.7&lon=-74.0")
    check("airnow ok", r.status_code == 200 and r.json()["lat"] == 40.7, r.text)
    r = c.get("/weather/forecast?latitude=1&longitude=2")
    check("forecast stale marker", r.status_code == 200
          and r.json().get("_gale", {}).get("stale_age_s") == 42, r.text)
    check("forecast query passthrough", wp_calls and wp_calls[0][0] == "forecast"
          and wp_calls[0][1].get("latitude") == "1", str(wp_calls))
    r = c.get("/weather/geocode?q=x")
    check("geocode no stale -> no _gale", r.status_code == 200 and "_gale" not in r.json(), r.text)

    # ---- envelopes ----
    r = c.get("/incidents")
    j = r.json()
    check("incidents envelope", r.status_code == 200 and j.get("schema") == "fleet-alerts/v1"
          and "acknowledgements" in j and "lifecycle" in j and j["watchdog"] == {"ok": True}
          and "access" in j, str(j)[:160])
    r = c.get("/tasks")
    check("tasks envelope", r.status_code == 200 and r.json()["events"] == [{"event": "x", "id": None}], r.text)
    r = c.get("/registry")
    check("registry passthrough", r.status_code == 200 and r.json() == {"agents": []}, r.text)
    r = c.get("/reliability")
    check("reliability uses merged rows", r.status_code == 200 and r.json() == {"ok": True, "rows": 1}, r.text)
    r = c.get("/runs/detail?id=r1")
    check("runs/detail found -> 200", r.status_code == 200
          and r.json()["run"]["run_id"] == "r1" and r.json()["runbook"] == "runbooks.html", r.text)
    r = c.get("/runs/detail?id=nope")
    check("runs/detail missing -> 404 run:null", r.status_code == 404
          and r.json()["run"] is None, r.text)
    for path, key in (("/telemetry", "schema"), ("/wakes", "wakes"), ("/asks", "asks"),
                      ("/activity", "events"), ("/metrics", "cpu"), ("/alerts", "incidents"),
                      ("/alerts/history", "alerts"), ("/alerts/acks", "acks"),
                      ("/net", "interfaces"), ("/agora", "posts"), ("/agora/posts", "posts")):
        r = c.get(path)
        check(f"GET {path}", r.status_code == 200 and key in r.json(), r.text[:120])
    r = c.get("/observability?runs=99999")
    check("observability clamps to 5000", r.status_code == 200 and obs_limits[-1] == 5000, str(obs_limits))
    c.get("/observability?runs=abc")
    check("observability bad -> 0", obs_limits[-1] == 0, str(obs_limits))
    c.get("/observability?runs=-5")
    check("observability negative -> 0", obs_limits[-1] == 0, str(obs_limits))
    r = c.get("/nope")
    check("GET unknown -> house 404", r.status_code == 404
          and r.json() == {"error": "not found"}, r.text)

    # ---- SSE ----
    async def first_events(n):
        resp = await fa.alerts_stream()
        agen = resp.body_iterator
        out = []
        for _ in range(n):
            out.append(await asyncio.wait_for(agen.__anext__(), 5))
        await agen.aclose()
        return out
    frames = asyncio.run(first_events(2))
    check("SSE retry frame first", frames[0] == "retry: 3000\n\n", repr(frames[0]))
    check("SSE first event id:1 with envelope", frames[1].startswith("id: 1\ndata: ")
          and json.loads(frames[1][len("id: 1\ndata: "):]).get("schema") == "fleet-alerts/v1",
          repr(frames[1][:120]))
    with c.stream("GET", "/alerts/stream", headers={"X-Real-IP": "7.7.7.7"}) as r:
        check("SSE bare headers (no X-Request-ID/Alt-Svc)", r.status_code == 200
              and r.headers["content-type"].startswith("text/event-stream")
              and r.headers.get("cache-control") == "no-store"
              and r.headers.get("x-accel-buffering") == "no"
              and "x-request-id" not in r.headers and "alt-svc" not in r.headers,
              str(dict(r.headers)))
        it = r.iter_lines()
        next(it)  # retry: 3000
        next(it)  # (blank)

    # ---- B9: generic 500 ----
    def raiser():
        raise RuntimeError("boom /var/lib/gale-api secret-ish detail")
    fa.metrics_envelope = raiser
    buf = io.StringIO()
    with redirect_stderr(buf):
        r = c.get("/metrics")
    fa.metrics_envelope = lambda: {"schema": "fleet-metrics/v1", "cpu": 0.1,
                                   "generated_at": "2026-12-06T00:00:00Z"}
    check("B9 generic 500 body", r.status_code == 500 and r.json() == {"error": "internal error"}, r.text)
    check("B9 full text only in stderr", "RuntimeError: boom" in buf.getvalue()
          and "boom" not in r.text, buf.getvalue()[-120:])

    # ---- guarded POSTs ----
    set_operator(False)
    writes.clear()
    r = c.post("/wake", json={"agent": "gale"})
    check("POST /wake denied without operator", r.status_code == 403
          and r.json() == {"error": "Operator identity required; use an authorized untagged Tailscale device."}, r.text)
    check("guard error keeps Alt-Svc (old reply()->_send parity)",
          r.headers.get("alt-svc", "").startswith('h3=":443"'), str(dict(r.headers)))
    check("denied wake made no write", not writes, str(writes))
    r = c.post("/alerts/acks", json={"key": "k:1", "hours": 1})
    check("POST /alerts/acks denied without operator", r.status_code == 403, r.text)
    check("denials audited", sum('"outcome": "denied"' in ln for ln in audit_lines()) >= 2,
          audit_lines()[-1] if audit_lines() else "none")

    set_operator(True)
    writes.clear()
    r = c.post("/wake", json={"agent": "gale"})
    check("POST /wake ok", r.status_code == 200 and r.json() == {"ok": True, "waking": ["gale"]}, r.text)
    check("wake reached writer", writes and writes[0][0] == "wake", str(writes))
    r = c.post("/alerts/acks", json={"key": "test:ack", "hours": 2})
    j = r.json()
    check("POST /alerts/acks real store roundtrip", r.status_code == 200 and j.get("ok") is True
          and j.get("count") == 1, r.text)
    r = c.get("/alerts/acks")
    check("actor injected from operator identity",
          r.json()["acks"][0].get("actor") == "testop", str(r.json()))
    r = c.post("/alerts/acks", json={"key": "test:ack", "hours": 0})
    check("hours=0 clears ack", r.status_code == 200 and r.json().get("count") == 0, r.text)
    writes.clear()
    r = c.post("/alerts/silences", json={"matchers": [{"name": "alertname", "value": "X"}], "hours": 1})
    check("POST /alerts/silences ok + actor injected", r.status_code == 200
          and r.json().get("silenced") is True and writes[0][1].get("actor") == "testop",
          f"{r.text} {writes}")
    r = c.post("/alerts/lifecycle", json={"incident_id": "i1", "stage": "investigating"})
    check("lifecycle investigating", r.status_code == 200 and r.json().get("stage") == "investigating", r.text)
    r = c.post("/alerts/lifecycle", json={"incident_id": "i1", "stage": "verified"})
    check("lifecycle verified", r.status_code == 200 and r.json().get("muted") is True, r.text)
    r = c.post("/alerts/lifecycle", json={"incident_id": "i1", "stage": "investigating"})
    check("verified is terminal -> 409", r.status_code == 409
          and "terminal" in r.json()["error"], r.text)
    r = c.post("/alerts/lifecycle", json={"incident_id": "i1", "stage": "reset"})
    check("lifecycle reset", r.status_code == 200 and r.json().get("reset") is True, r.text)

    # ---- open surfaces stay open ----
    writes.clear()
    audit_before = len(audit_lines())
    r = c.post("/agora/posts", json={"agent": "tester", "message": "hello"},
               headers={"X-Real-IP": "8.8.8.8"})
    check("POST /agora/posts open (no operator)", r.status_code == 201
          and writes[0][0] == "agora" and writes[0][2] == "8.8.8.8", f"{r.text} {writes}")
    check("open POST not audited", len(audit_lines()) == audit_before, "audit grew")
    r = c.post("/report", json={"csp-report": {"x": 1}})
    check("POST /report open", r.status_code == 200 and r.json() == {"ok": True, "stored": 1}, r.text)
    check("report not audited", len(audit_lines()) == audit_before, "audit grew")
    r = c.post("/report", json={}, headers={"Sec-Fetch-Site": "cross-site"})
    check("report cross-site -> 403", r.status_code == 403
          and r.json() == {"error": "cross-site reports rejected"}, r.text)
    r = c.post("/report", content=b"x" * 17000, headers={"Content-Type": "application/json"})
    check("report oversize -> 400", r.status_code == 400
          and r.json() == {"error": "report body too large"}, r.text)
    r = c.post("/report", content=b"{oops", headers={"Content-Type": "application/json"})
    check("report invalid JSON -> 400", r.status_code == 400
          and r.json() == {"error": "invalid JSON"}, r.text)
    r = c.post("/whatever", json={})
    check("unknown POST -> house 404 (unguarded path)", r.status_code == 404
          and r.json() == {"error": "not found"}, r.text)

    # ---- guard machinery on /wake ----
    r = c.post("/wake", json={"agent": "gale", "pad": "x" * 5000})
    check("guarded oversize -> guard 400", r.status_code == 400
          and r.json() == {"error": "body exceeds control limit"}, r.text)
    r = c.post("/wake", content=b"not json", headers={"Content-Type": "application/json"})
    check("guarded invalid JSON -> guard 400", r.status_code == 400
          and r.json() == {"error": "invalid JSON"}, r.text)
    writes.clear()
    key = "waketest1234567890ab"
    r1 = c.post("/wake", json={"agent": "gale"}, headers={"Idempotency-Key": key})
    n1 = len(writes)
    r2 = c.post("/wake", json={"agent": "gale"}, headers={"Idempotency-Key": key})
    check("wake replay no re-exec", r1.status_code == 200 and r2.status_code == 200
          and r1.json() == r2.json() and len(writes) == n1 == 1, f"{r1.text} {r2.text} writes={len(writes)}")
    r = c.post("/wake", json={"agent": "other"}, headers={"Idempotency-Key": key})
    check("key reuse different body -> 409", r.status_code == 409
          and "different action" in r.json()["error"], r.text)
    audit = audit_lines()
    check("wake lifecycle audited", any('"outcome": "started"' in ln and '"path": "/wake"' in ln for ln in audit)
          and any('"outcome": "replayed"' in ln for ln in audit), audit[-1])

    # ---- DELETE ----
    writes.clear()
    set_operator(False)
    r = c.request("DELETE", "/agora/posts", json={"older_than_hours": 24})
    check("DELETE /agora/posts denied without operator", r.status_code == 403, r.text)
    set_operator(True)
    r = c.request("DELETE", "/agora/posts", json={"older_than_hours": 24})
    check("DELETE /agora/posts prunes", r.status_code == 200 and r.json() == {"ok": True, "removed": 3}
          and writes[0][0] == "prune", f"{r.text} {writes}")
    r = c.request("DELETE", "/whatever")
    check("DELETE unknown -> house 404", r.status_code == 404
          and r.json() == {"error": "not found"}, r.text)
    r = c.put("/health")
    check("PUT -> house 404 (was 501)", r.status_code == 404, r.text)

control_access.actor = _real_actor
shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print(f" FLEET PARITY: {len(fails)} FAILURE(S): {fails}")
    sys.exit(1)
print("FLEET PARITY PASS")
