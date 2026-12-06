#!/usr/bin/env python3
# Run with the push venv: /opt/gale-push-venv314/bin/python3 tools/test_gale_ollama.py
# (FastAPI TestClient parity suite for the Phase 4 ollama_api ASGI port.
# Stages a patched copy of the module in a temp dir -- API_DIR points there,
# so the history JSONL and control state never touch production. All upstream
# HTTP (Ollama, freetoken, GPU collector) is faked; nothing leaves the box.)
"""Behavior parity tests: ollama_api.py (http.server -> FastAPI).

Contract under test (identical before/after the port):
  - GET house bodies: 404 {"error": "not found"} (NO "ok" key), 500
    {"error": "Type: msg"}; every JSON response Cache-Control: no-store
  - /health /snapshot /history /show /gpu /pull/status /errors shapes
  - /snapshot/stream SSE emits immediately on first changed snapshot
  - POST /chat + /action guarded: 403 before anything else, cross-site
    denied, idempotency replay/409, rate limits (per-IP 8/min chat)
  - /chat validation: model installed check, upstream 502 + /errors ring
  - /action dispatch: allowlist, model regex, delete confirm, keep_alive
    parsing, pull 202 + single-slot 409, unload_all
  - /chat/stream SSE: content chunks, done chunk with stats, final
    {"done": true, "ok": true, "wall_ms": ...}; stream_closed audit row
    and the 409 "Streaming result cannot be replayed." job record
"""
import asyncio
import json
import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..")
TMP = tempfile.mkdtemp(prefix="gale-ollama-test-")
API_TMP = os.path.join(TMP, "api")

for name in ("control_access.py", "fleet_monitor.py"):
    shutil.copy(os.path.join(SRC, name), os.path.join(TMP, name))
# Patched copy: API_DIR -> temp dir (history JSONL + control state stay out
# of /var/lib/gale-api). Everything else imports byte-identical.
src = open(os.path.join(SRC, "ollama_api.py")).read()
patched = src.replace('API_DIR = "/var/lib/gale-api"',
                      'API_DIR = os.environ["GALE_TEST_API_DIR"]')
assert patched != src, "API_DIR line not found -- update the test patch"
open(os.path.join(TMP, "ollama_api.py"), "w").write(patched)

os.environ["GALE_TEST_API_DIR"] = API_TMP
os.environ["GALE_API_DIR"] = API_TMP
os.environ["GALE_OPERATORS_PATH"] = os.path.join(TMP, "operators.json")
with open(os.environ["GALE_OPERATORS_PATH"], "w") as f:
    json.dump({"operators": ["testop"]}, f)

sys.path.insert(0, TMP)
from fastapi.testclient import TestClient

import control_access
import ollama_api as oa

fails = []
def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(name)


# ---- upstream fakes ------------------------------------------------------
calls = []
UP = {
    "version": {"version": "0.14.5"},
    "tags": [{"name": "llama3:8b", "size": 1000, "modified_at": "2026-12-01T00:00:00Z",
              "digest": "sha256:" + "a" * 64,
              "details": {"family": "llama", "parameter_size": "8B"}}],
    "ps": [{"name": "llama3:8b", "size_vram": 500,
            "expires_at": "2999-01-01T00:00:00Z"}],
    "chat": (200, {"message": {"role": "assistant", "content": "hi", "thinking": "hmm"},
                   "done_reason": "stop", "eval_count": 10, "eval_duration": 2000000000,
                   "prompt_eval_count": 5, "prompt_eval_duration": 1000000000,
                   "total_duration": 3000000000, "load_duration": 0}),
    "generate": (200, {"done": True, "done_reason": "stop", "eval_count": 64,
                       "eval_duration": 4000000000}),
    "delete": (200, None),
}

def fake_fetch_json(path, method="GET", body=None, timeout=10):
    calls.append((path, method, json.dumps(body, sort_keys=True) if body else None))
    if path == "/api/version":
        return (200, dict(UP["version"])) if UP["version"] else (0, {"error": "connection refused"})
    if path == "/api/tags":
        return 200, {"models": UP["tags"]}
    if path == "/api/ps":
        return 200, {"models": UP["ps"]}
    if path == "/api/chat":
        return UP["chat"]
    if path == "/api/show":
        return 200, {"modelfile": "FROM x"}
    if path == "/api/delete":
        return UP["delete"]
    if path == "/api/generate":
        return UP["generate"]
    return 0, {"error": "unhandled " + path}

STREAM_RECORDS = [
    {"message": {"content": "Hel", "thinking": ""}},
    {"message": {"content": "lo", "thinking": "t"}, "done": True, "done_reason": "stop",
     "eval_count": 5, "eval_duration": 1000000000},
]

def fake_fetch_lines(path, body, timeout, on_line, stop_check=None):
    calls.append((path, "STREAM", json.dumps(body, sort_keys=True)))
    for rec in STREAM_RECORDS:
        if stop_check and stop_check():
            return False
        on_line(rec)
    return True

oa.fetch_json = fake_fetch_json
oa.fetch_lines = fake_fetch_lines
oa.fetch_gpu = lambda: (200, {"ok": True, "gpus": [{"name": "rtx"}, {"name": "rtx2"}],
                             "generated_at": oa.now_iso(), "stale": False})
oa.freetoken_probe = lambda timeout=6: (False, None, [])

_real_actor = control_access.actor
def set_operator(on):
    control_access.actor = (lambda handler: "testop") if on else (lambda handler: None)

def reset_snap():
    oa.SNAP.data = None
    oa.SNAP.at = 0.0

CHAT_OK = {"model": "llama3:8b", "messages": [{"role": "user", "content": "hey"}]}
MAC_KEY = "abcd1234efgh5678"

with TestClient(oa.app) as c:
    # ---- unguarded GETs ----
    r = c.get("/access")
    check("GET /access shape", r.status_code == 200
          and set(r.json()) == {"role", "can_write", "actor", "method"}, r.text)

    r = c.get("/health")
    check("GET /health reachable", r.status_code == 200
          and r.json()["ollama_reachable"] is True and r.json()["ok"] is True, r.text)
    UP["version"] = None
    r = c.get("/health")
    check("GET /health unreachable", r.status_code == 200
          and r.json()["ollama_reachable"] is False, r.text)
    UP["version"] = {"version": "0.14.5"}

    r = c.get("/snapshot")
    j = r.json()
    check("GET /snapshot shape", r.status_code == 200 and j["reachable"] is True
          and j["models"][0]["name"] == "llama3:8b" and j["vram_bytes"] == 500
          and j["resident"] == ["llama3:8b"], r.text)
    check("GET /snapshot no-store", r.headers.get("cache-control") == "no-store")
    reset_snap()
    UP["version"] = None
    r = c.get("/snapshot")
    check("GET /snapshot down -> error body", r.status_code == 200
          and r.json()["reachable"] is False and "error" in r.json(), r.text)
    UP["version"] = {"version": "0.14.5"}
    reset_snap()

    r = c.get("/history?hours=99999")
    check("GET /history clamps hours", r.status_code == 200
          and r.json()["schema"] == "ollama-history/v1" and r.json()["hours"] == 336, r.text)
    r = c.get("/history?hours=abc")
    check("GET /history bad hours -> 24", r.json()["hours"] == 24, r.text)

    r = c.get("/show?model=llama3:8b")
    check("GET /show ok", r.status_code == 200 and r.json()["ok"] is True
          and r.json()["show"]["modelfile"] == "FROM x", r.text)
    r = c.get("/show?model=bad!name")
    check("GET /show bad model -> 400", r.status_code == 400
          and r.json() == {"ok": False, "error": "invalid model name"}, r.text)

    r = c.get("/pull/status")
    check("GET /pull/status idle", r.status_code == 200
          and r.json()["state"] == "idle" and r.json()["model"] is None, r.text)

    r = c.get("/errors")
    check("GET /errors shape", r.status_code == 200 and r.json()["ok"] is True
          and isinstance(r.json()["errors"], list), r.text)

    r = c.get("/gpu")
    check("GET /gpu shape", r.status_code == 200 and len(r.json()["gpus"]) == 2, r.text)
    oa.fetch_gpu = lambda: (502, {"ok": False, "error": "collector: down"})
    r = c.get("/gpu")
    check("GET /gpu collector down -> 502", r.status_code == 502
          and r.json()["ok"] is False, r.text)
    oa.fetch_gpu = lambda: (200, {"ok": True, "gpus": [{"name": "rtx"}]})

    r = c.get("/nope")
    check("GET unknown -> house 404 (no ok key)", r.status_code == 404
          and r.json() == {"error": "not found"}, r.text)

    # /snapshot/stream: first event emits immediately (sig differs from None);
    # drive the generator directly -- the stream itself is unbounded.
    async def first_event():
        resp = await oa.snapshot_stream()
        agen = resp.body_iterator
        first = await asyncio.wait_for(agen.__anext__(), 5)
        await agen.aclose()
        return resp, first
    resp, evt = asyncio.run(first_event())
    check("GET /snapshot/stream first event", resp.headers["content-type"].startswith("text/event-stream")
          and evt.startswith("data: ")
          and json.loads(evt[6:])["reachable"] is True, evt[:80])

    # ---- guarded POSTs: identity ----
    set_operator(False)
    calls.clear()
    r = c.post("/chat", json=CHAT_OK)
    check("POST /chat denied without operator", r.status_code == 403
          and "Operator identity required" in r.json()["error"], r.text)
    check("denied /chat made no upstream call",
          not any(p == "/api/chat" for p, _, _ in calls), str(calls))
    r = c.post("/action", json={"action": "unload", "model": "llama3:8b"})
    check("POST /action denied without operator", r.status_code == 403, r.text)
    r = c.post("/whatever", json={})
    check("unknown POST denied before 404", r.status_code == 403, r.text)
    audit_path = os.path.join(API_TMP, "control-audit.jsonl")
    audit = open(audit_path).read().splitlines()
    check("denials audited", sum('"outcome": "denied"' in ln for ln in audit) >= 3, audit[-1] if audit else "none")

    set_operator(True)
    r = c.post("/chat", json=CHAT_OK, headers={"Sec-Fetch-Site": "cross-site"})
    check("cross-site POST denied", r.status_code == 403, r.text)
    r = c.post("/chat", content=b"not json", headers={"Content-Type": "application/json"})
    check("invalid JSON -> guard 400", r.status_code == 400
          and r.json() == {"error": "invalid JSON"}, r.text)
    r = c.post("/chat", json={"pad": "x" * 5000})
    check("oversized body -> guard 400", r.status_code == 400
          and "control limit" in r.json()["error"], r.text)

    # ---- /chat happy + validation ----
    calls.clear()
    r = c.post("/chat", json=CHAT_OK)
    j = r.json()
    check("POST /chat ok shape", r.status_code == 200 and j["ok"] is True
          and j["message"]["content"] == "hi" and j["message"]["thinking"] == "hmm"
          and j["done_reason"] == "stop" and j["stats"]["eval_tok_s"] == 5.0
          and j["stats"]["prompt_eval_tok_s"] == 5.0, r.text)
    check("POST /chat no-store", r.headers.get("cache-control") == "no-store")
    r = c.post("/chat", json={"model": "nope", "messages": [{"role": "user", "content": "x"}]})
    check("POST /chat model not installed -> 400", r.status_code == 400
          and r.json() == {"ok": False, "error": "model nope is not installed"}, r.text)
    r = c.post("/chat", json={"model": "llama3:8b", "messages": []})
    check("POST /chat empty messages -> 400", r.status_code == 400
          and "non-empty list" in r.json()["error"], r.text)
    r = c.post("/chat", json={"model": "llama3:8b", "messages": [{"role": "root", "content": "x"}]})
    check("POST /chat bad role -> 400", r.status_code == 400
          and "role must be" in r.json()["error"], r.text)
    UP["chat"] = (500, {"error": "cuda oom"})
    r = c.post("/chat", json=CHAT_OK)
    check("POST /chat upstream 500 -> 502", r.status_code == 502
          and r.json() == {"ok": False, "error": "cuda oom"}, r.text)
    r = c.get("/errors")
    check("chat failure in /errors ring", any(e["kind"] == "chat" for e in r.json()["errors"]), str(r.json())[:200])
    UP["chat"] = (200, {"message": {"role": "assistant", "content": "hi"}, "done_reason": "stop"})

    # ---- /chat/stream ----
    oa.RATES.hits.clear()
    with c.stream("POST", "/chat/stream", json=CHAT_OK) as r:
        check("POST /chat/stream SSE headers", r.status_code == 200
              and r.headers["content-type"].startswith("text/event-stream")
              and r.headers.get("x-accel-buffering") == "no", str(r.headers))
        events = [json.loads(ln[6:]) for ln in r.iter_lines()
                  if ln.startswith("data: ")]
    check("stream chunks: content + thinking", len(events) >= 3
          and events[0]["content"] == "Hel" and events[1]["thinking"] == "t", str(events)[:200])
    check("stream done chunk carries stats", events[1].get("done") is True
          and events[1]["stats"]["eval_tok_s"] == 5.0
          and events[1]["done_reason"] == "stop", str(events[1])[:200])
    final = events[-1]
    check("stream final frame", final.get("done") is True and final.get("ok") is True
          and isinstance(final.get("wall_ms"), int), str(final))
    audit = open(audit_path).read().splitlines()
    check("stream_closed audited", any('"outcome": "stream_closed"' in ln for ln in audit), audit[-1])
    jobs = [json.loads(open(os.path.join(API_TMP, ".control-jobs", n)).read())
            for n in os.listdir(os.path.join(API_TMP, ".control-jobs")) if n.endswith(".json")]
    check("stream job not replayable", any(j.get("response", {}).get("error", "").startswith("Streaming result")
          and j.get("status") == 409 for j in jobs), str(jobs[-1])[:160])

    # ---- /action dispatch ----
    oa.RATES.hits.clear()
    r = c.post("/action", json={"action": "explode", "model": "llama3:8b"})
    check("bad action -> 400", r.status_code == 400
          and r.json()["error"].startswith("action must be"), r.text)
    r = c.post("/action", json={"action": "unload", "model": "bad name!"})
    check("bad model -> 400", r.status_code == 400
          and r.json() == {"ok": False, "error": "invalid model name"}, r.text)
    calls.clear()
    UP["chat"] = (200, {"message": {"role": "assistant", "content": ""}})
    r = c.post("/action", json={"action": "unload", "model": "llama3:8b"})
    check("unload ok", r.status_code == 200
          and r.json() == {"ok": True, "action": "unload", "model": "llama3:8b"}, r.text)
    check("unload used keep_alive:0 chat", any(p == "/api/chat" and '"keep_alive": 0' in (b or "")
          for p, _, b in calls), str(calls))
    r = c.post("/action", json={"action": "delete", "model": "llama3:8b"})
    check("delete without confirm -> 400", r.status_code == 400
          and "confirm equal" in r.json()["error"], r.text)
    r = c.post("/action", json={"action": "delete", "model": "llama3:8b", "confirm": "llama3:8b"})
    check("delete confirmed -> 200", r.status_code == 200
          and r.json() == {"ok": True, "action": "delete", "model": "llama3:8b"}, r.text)
    r = c.post("/action", json={"action": "keep_alive", "model": "llama3:8b", "keep_alive": "abc"})
    check("keep_alive garbage -> 400", r.status_code == 400
          and "keep_alive must be" in r.json()["error"], r.text)
    r = c.post("/action", json={"action": "keep_alive", "model": "llama3:8b", "keep_alive": "2h"})
    check("keep_alive 2h -> 200", r.status_code == 200
          and r.json()["keep_alive"] == "2h", r.text)
    r = c.post("/action", json={"action": "benchmark", "model": "llama3:8b"})
    check("benchmark -> 200 with stats", r.status_code == 200
          and r.json()["stats"]["eval_tok_s"] == 16.0, r.text)
    r = c.post("/action", json={"action": "unload_all"})
    check("unload_all -> per-model results", r.status_code == 200
          and r.json()["action"] == "unload_all" and r.json()["unloaded"] == 1
          and r.json()["results"][0]["model"] == "llama3:8b", r.text)
    # single-slot pull
    oa.PULL.update({"state": "running", "model": "busy-model"})
    r = c.post("/action", json={"action": "pull", "model": "llama3:8b"})
    check("pull while running -> 409", r.status_code == 409
          and "already running" in r.json()["error"], r.text)
    oa.PULL.update({"state": "idle", "model": None})
    r = c.post("/action", json={"action": "pull", "model": "llama3:8b"})
    check("pull accepted -> 202", r.status_code == 202
          and r.json() == {"ok": True, "action": "pull", "model": "llama3:8b", "state": "running"}, r.text)
    for _ in range(20):  # worker thread finishes via the fake fetch_lines
        if oa.PULL["state"] in ("done", "failed"):
            break
        time.sleep(0.05)
    check("pull worker reached done", oa.PULL["state"] == "done", oa.PULL["state"])
    r = c.post("/whatever", json={})
    check("unknown POST -> house 404", r.status_code == 404
          and r.json() == {"error": "not found"}, r.text)

    # ---- rate limit (per-IP chat: 8/60s) ----
    oa.RATES.hits.clear()
    codes = [c.post("/chat", json=CHAT_OK).status_code for _ in range(9)]
    check("chat rate limit: 8 ok then 429", codes[:8] == [200] * 8 and codes[8] == 429, str(codes))
    r = c.post("/chat", json=CHAT_OK)
    check("429 body", r.status_code == 429 and r.json() == {"ok": False, "error": "rate limited"}, r.text)
    oa.RATES.hits.clear()

    # ---- idempotency ----
    calls.clear()
    r1 = c.post("/action", json={"action": "unload", "model": "llama3:8b"},
                headers={"Idempotency-Key": MAC_KEY})
    n_before = sum(1 for p, _, _ in calls if p == "/api/chat")
    r2 = c.post("/action", json={"action": "unload", "model": "llama3:8b"},
                headers={"Idempotency-Key": MAC_KEY})
    n_after = sum(1 for p, _, _ in calls if p == "/api/chat")
    check("replay returns stored response, no re-exec", r1.status_code == 200
          and r2.status_code == 200 and r1.json() == r2.json() and n_before == n_after == 1,
          f"{r1.text} / {r2.text} / calls={n_after}")
    r = c.post("/action", json={"action": "delete", "model": "llama3:8b", "confirm": "llama3:8b"},
               headers={"Idempotency-Key": MAC_KEY})
    check("key reuse different action -> 409", r.status_code == 409
          and "different action" in r.json()["error"], r.text)
    r = c.post("/action", json={"action": "unload", "model": "llama3:8b"},
               headers={"Idempotency-Key": "short"})
    check("bad idempotency key -> 400", r.status_code == 400
          and r.json() == {"error": "invalid idempotency key"}, r.text)
    audit = open(audit_path).read().splitlines()
    check("replay audited", any('"outcome": "replayed"' in ln for ln in audit), audit[-1])

    # chat results are never persisted (private paths): no job file may
    # contain a message-content payload
    job_dir = os.path.join(API_TMP, ".control-jobs")
    raw_jobs = "".join(open(os.path.join(job_dir, n)).read()
                       for n in os.listdir(job_dir) if n.endswith(".json"))
    check("no chat content persisted in job store", '"content"' not in raw_jobs,
          "found message content in a job file")

control_access.actor = _real_actor
shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print(f" OLLAMA PARITY: {len(fails)} FAILURE(S): {fails}")
    sys.exit(1)
print("OLLAMA PARITY PASS")
