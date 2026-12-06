#!/usr/bin/env python3
"""gale_push.py -- Web Push (VAPID) bridge for the site's PWA.

Subscriptions live in a small JSON file; a push is sent whenever the
fleet's alert envelope grows a NEW crit alert (deduped so a persisting
condition doesn't re-buzz every poll). Payload carries an alert count so
sw.js can badge the app icon (Badging API).

Endpoints (binds 127.0.0.1:8795, proxied at /api/push/ like every other
live backend):
  GET  /vapid-key   -> {"public": ...}    (page fetches before subscribing)
  POST /subscribe   {endpoint, keys{p256dh, auth}}   (from sw registration)
  POST /unsubscribe {endpoint}
  POST /receipt     sw-side delivery receipt (best-effort)
  POST /diag        device-side sw diagnostic (best-effort)
  POST /test        operator self-service test push (30s throttle)
  GET  /health

Push crypto: the reference pywebpush library (venv at /opt/gale-push-venv314)
is the ground truth -- a hand-rolled RFC 8291/8292 impl produced records
Apple queued with 201 but Safari couldn't decrypt.

Run mode: loop forever (systemd gale-push.service, uvicorn/ASGI).
--once prints status after a single poll cycle.

2026-12-06 (review Track 4 pilot): ported from http.server's
ThreadingHTTPServer to FastAPI + uvicorn, same loopback port, same wire
contract, same metrics files. Removes the platform faults the review
flagged on http.server (no socket timeouts, malformed-response hazards)
and the two dead code paths the old file carried: an unused VAPID header
builder (pywebpush signs its own claims) and an unused broken script
string. Behavior is otherwise byte-identical; rollback = git revert.
"""
import asyncio
import json
import os
import sys
import threading
import time
import urllib.request
from contextlib import asynccontextmanager
from urllib.parse import urlsplit

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from atomic_write import write_atomic

VAPID_PATH = os.environ.get("GALE_VAPID", "/etc/gale-push/vapid.json")
SUBS_PATH = os.environ.get("GALE_PUSH_SUBS", "/etc/gale-push/subscriptions.json")
FLEET_API = os.environ.get("GALE_FLEET_API", "http://127.0.0.1:8793")
PORT = int(os.environ.get("GALE_PUSH_PORT", "8795"))
POLL_S = 30
PUSH_TTL = 3600
MAX_SUBS = 50
MAX_BODY = 4096  # parity with the old _read_json cap

_subs_lock = threading.Lock()
_last_sent = set()          # fingerprints of crit alerts already pushed
_last_test = 0.0            # manual-test throttle


def load_vapid():
    with open(VAPID_PATH) as f:
        d = json.load(f)
    return d["public"], d["private"], d.get("subject", "mailto:gale@localhost")


def load_subs():
    try:
        with open(SUBS_PATH) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_subs(subs):
    # B8 (review 2026-12-06): fixed-name ".tmp" race -- the Phase 1 B5 sweep
    # predated the FastAPI port; this site kept the old pattern. Shared helper.
    write_atomic(SUBS_PATH, lambda f: json.dump(subs[:MAX_SUBS], f, indent=1))


def log(msg):
    sys.stderr.write(f"[{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}] {msg}\n")


def safe_payload(payload):
    """B8 (review 2026-12-06): caller-controlled dicts used to go straight
    into journald -- embedded newlines forge log lines and huge values flood
    the journal. One-line, length-capped, JSON-rendered."""
    try:
        s = json.dumps(payload, ensure_ascii=False)
    except (TypeError, ValueError):
        s = repr(payload)
    return s.replace("\n", " ").replace("\r", " ")[:400]


# ---- delivery metrics (textfile -> node-exporter -> Prometheus) -------------
# "sent" = push service returned a code; "receipt" = the device's service worker
# actually ran the push event and beaconed /receipt. sent - receipts over a
# window is the real delivery-loss signal (iOS accepts with 201 then may drop).
# Counters persist across restarts in a small JSON file.
PUSH_PROM = os.environ.get("PUSH_TEXTFILE", "/var/snap/node-exporter/common/gale_push.prom")
PUSH_STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".push_metrics.json")
_mlock = threading.Lock()
try:
    _m = json.load(open(PUSH_STATE))
except Exception:
    _m = {}
_m.setdefault("sent", {}); _m.setdefault("receipts", 0)
_m.setdefault("last_send", 0); _m.setdefault("last_receipt", 0)
_m.setdefault("lat_sum", 0.0); _m.setdefault("lat_n", 0)


def metrics_flush():
    try:
        subs = len(load_subs())
    except Exception:
        subs = 0
    L = ["# TYPE gale_push_sent_total counter"]
    L += [f'gale_push_sent_total{{code="{c}"}} {n}' for c, n in sorted(_m["sent"].items())]
    L += ["# TYPE gale_push_receipts_total counter", f'gale_push_receipts_total {_m["receipts"]}',
          "# TYPE gale_push_last_send_unixtime gauge", f'gale_push_last_send_unixtime {_m["last_send"]}',
          "# TYPE gale_push_last_receipt_unixtime gauge", f'gale_push_last_receipt_unixtime {_m["last_receipt"]}',
          "# TYPE gale_push_receipt_latency_seconds_sum counter", f'gale_push_receipt_latency_seconds_sum {_m["lat_sum"]:.3f}',
          "# TYPE gale_push_receipt_latency_seconds_count counter", f'gale_push_receipt_latency_seconds_count {_m["lat_n"]}',
          "# TYPE gale_push_subscriptions gauge", f"gale_push_subscriptions {subs}"]
    try:
        tmp = PUSH_PROM + ".tmp"
        with open(tmp, "w") as f:
            f.write("\n".join(L) + "\n")
        os.replace(tmp, PUSH_PROM)
        json.dump(_m, open(PUSH_STATE, "w"))
    except OSError as e:
        sys.stderr.write(f"push metrics write failed: {e}\n")


def metrics_sent(code):
    with _mlock:
        _m["sent"][str(code)] = _m["sent"].get(str(code), 0) + 1
        _m["last_send"] = int(time.time())
        metrics_flush()


def metrics_receipt():
    with _mlock:
        now = time.time()
        _m["receipts"] += 1
        if _m["last_send"] and 0 <= now - _m["last_send"] < 3600:   # latency vs most recent send
            _m["lat_sum"] += now - _m["last_send"]; _m["lat_n"] += 1
        _m["last_receipt"] = int(now)
        metrics_flush()


def push_one(sub, payload, vapid):
    """Encrypt+send one JSON payload via the reference pywebpush library.
    (A hand-rolled RFC 8291/8292 impl produced records Apple queued with
    201 but Safari couldn't decrypt -- push event never fired. The library
    is the ground truth.)"""
    endpoint = sub["endpoint"]
    try:
        from pywebpush import webpush as _wp
    except ImportError as e:
        log(f"pywebpush unavailable: {e}")
        return 0
    try:
        resp = _wp(
            subscription_info={"endpoint": endpoint, "keys": sub["keys"]},
            data=payload,
            vapid_private_key=vapid[1],
            vapid_claims={"sub": vapid[2], "aud": "/".join(endpoint.split("/")[:3]),
                          "exp": int(time.time()) + 12 * 3600},
            headers={"TTL": str(PUSH_TTL), "Urgency": "high"},
        )
        metrics_sent(resp.status_code)
        return resp.status_code
    except Exception as e:
        code = getattr(getattr(e, "response", None), "status_code", 0)
        metrics_sent(code or "err")
        log(f"push to {endpoint[:60]}… failed: {type(e).__name__}: {str(e)[:150]}")
        return code


def alert_fingerprint(a):
    # Dedup key must be STABLE across text drift. Synthesized alerts can embed
    # time-varying values in text (agent-missed-wake's "~Nh cadence" comes from
    # a rolling 14d wake-rate estimate that shifts at UTC midnight), which made
    # one persistent condition look "new" and re-buzz daily (2026-10-23..26,
    # one push per midnight). The envelope's id (sha256 of kind|host|agent)
    # does not drift; keep sev in the key so warn->crit escalations re-buzz.
    # Legacy text hash only as a fallback for id-less alerts.
    if a.get("id"):
        return f'{a.get("sev")}|{a["id"]}'
    return f'{a.get("sev")}|{a.get("kind")}|{a.get("text", "")[:120]}'


def poll_and_push(vapid):
    global _last_sent
    try:
        with urllib.request.urlopen(FLEET_API + "/alerts", timeout=20) as r:
            env = json.load(r)
    except Exception as e:
        log(f"alerts poll failed: {type(e).__name__}: {e}")
        return
    crits = [a for a in (env.get("alerts") or []) if a.get("sev") == "crit"]
    fps = {alert_fingerprint(a) for a in crits}
    fresh = fps - _last_sent
    _last_sent = fps
    if not fresh:
        return
    with _subs_lock:
        subs = load_subs()
    if not subs:
        log(f"{len(fresh)} new crit alert(s), but no subscriptions yet")
        return
    count = len(env.get("alerts") or [])
    def _local_agent(a):
        # the wake action only makes sense for agents that live on this host
        # (fleet_api's wake allowlist rejects the rest anyway)
        if a.get("kind") != "agent-missed-wake":
            return None
        w = (a.get("text") or "").split(" ", 1)[0].lower()
        return w if w.isalpha() and os.path.isdir(f"/home/agent/{w}") else None
    worst = next(a for a in crits if alert_fingerprint(a) in fresh)
    body = json.dumps({
        "title": "GALE — fleet alert",
        "body": worst.get("text", "")[:200],
        "sev": "crit",
        "count": count,
        "url": "/status.html",
        # optional extras the service worker turns into action buttons
        **({"agent": _local_agent(worst)} if _local_agent(worst) else {}),
        **({"runbook": worst["runbook"]} if isinstance(worst.get("runbook"), str)
           and worst["runbook"].startswith("/") else {}),
    }).encode()
    dead = []
    for sub in subs:
        code = push_one(sub, body, vapid)
        if code in (404, 410):
            dead.append(sub["endpoint"])
        log(f"push {code} -> {sub['endpoint'][:60]}…")
    if dead:
        with _subs_lock:
            save_subs([s for s in load_subs() if s["endpoint"] not in dead])
        log(f"pruned {len(dead)} dead subscription(s)")


# ---- ASGI surface -----------------------------------------------------------
# Wire contract is intentionally identical to the old http.server handler:
# same paths, same status codes, same JSON bodies (including the legacy 400
# message and the /test throttle), Cache-Control: no-store everywhere.

async def _poll_loop(vapid):
    """The old main()'s daemon thread: poll + push forever, off the event
    loop (pywebpush/urllib are blocking)."""
    while True:
        await asyncio.to_thread(poll_and_push, vapid)
        await asyncio.sleep(POLL_S)


@asynccontextmanager
async def lifespan(application):
    vapid = load_vapid()          # fail fast at boot if the keys are gone
    task = asyncio.create_task(_poll_loop(vapid))
    log(f"gale-push listening on 127.0.0.1:{PORT} ({len(load_subs())} subscriptions)")
    try:
        yield
    finally:
        task.cancel()


app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None,
              title="gale-push", lifespan=lifespan)


@app.middleware("http")
async def no_store(request: Request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


def _json_error(code, obj):
    return JSONResponse(obj, status_code=code)


async def _read_json(request: Request):
    """Parity with the old _read_json: reject missing/oversized/invalid bodies
    with None instead of raising (callers decide the status)."""
    try:
        n = int(request.headers.get("content-length") or 0)
    except ValueError:
        return None
    if n <= 0 or n > MAX_BODY:
        return None
    try:
        return json.loads((await request.body()).decode("utf-8"))
    except Exception:
        return None


@app.get("/vapid-key")
def vapid_key():
    pub, _, _ = load_vapid()
    return {"public": pub}


@app.get("/health")
def health():
    return {"ok": True, "subscriptions": len(load_subs()), "watching": sorted(_last_sent)}


@app.post("/receipt")
async def receipt(request: Request):
    # sw-side push receipt: did the device's service worker even see
    # the push event? Separates "delivery to device" from "SW ran".
    payload = await _read_json(request)
    if payload:
        log(f"PUSH RECEIPT: {safe_payload(payload)}")
        if payload.get("seen"):
            metrics_receipt()
    return {"ok": True}


@app.post("/diag")
async def diag(request: Request):
    # device-side sw diagnostic from the page (best-effort, no auth
    # beyond tailnet locality): version + push-handler flag.
    payload = await _read_json(request)
    if payload:
        log(f"device diag: {safe_payload(payload)}")
    return {"ok": True}


@app.post("/test")
def test_push():
    # operator self-service: push a test notification to every
    # subscription. Global 30s throttle -- tailnet-only anyway.
    # Sync def: FastAPI runs it in the threadpool so the blocking
    # pywebpush network I/O never stalls the event loop.
    global _last_test
    now = time.time()
    if now - _last_test < 30:
        return _json_error(429, {"ok": False,
                                 "error": f"wait {int(30 - (now - _last_test))}s between tests"})
    _last_test = now
    payload = json.dumps({
        "title": "GALE — test alert",
        "body": "Test of the fleet push channel at "
                + time.strftime("%H:%M:%SZ", time.gmtime()),
        "sev": "crit", "count": 1, "url": "/status.html",
    }).encode()
    vapid = load_vapid()
    results = [(s["endpoint"][:60], push_one(s, payload, vapid))
               for s in load_subs()]
    log(f"manual test push: {results}")
    ok = any(code == 201 for _, code in results)
    return _json_error(200 if ok else 502, {"ok": ok, "results": results})


_SUBS_ERROR = {"ok": False, "error": "need {endpoint: https-only, keys: {p256dh, auth}}"}


@app.post("/subscribe")
@app.post("/unsubscribe")
async def subscribe_or_unsubscribe(request: Request):
    path = urlsplit(request.url.path).path
    if path not in ("/subscribe", "/unsubscribe"):
        return _json_error(404, {"error": "not found"})
    payload = await _read_json(request)
    if not payload or not isinstance(payload.get("endpoint"), str) \
            or not payload["endpoint"].startswith("https://") \
            or not isinstance(payload.get("keys"), dict) \
            or not payload["keys"].get("p256dh") or not payload["keys"].get("auth"):
        return _json_error(400, _SUBS_ERROR)
    with _subs_lock:
        subs = load_subs()
        if path == "/subscribe":
            if not any(s["endpoint"] == payload["endpoint"] for s in subs):
                subs.append({"endpoint": payload["endpoint"], "keys": payload["keys"],
                             "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
            save_subs(subs)
            return {"ok": True, "subscribed": len(subs)}
        subs2 = [s for s in subs if s["endpoint"] != payload["endpoint"]]
        save_subs(subs2)
        return {"ok": True, "subscribed": len(subs2)}


# 404 parity: the old handler answered unknown paths with {"error": "not found"}
@app.exception_handler(404)
async def not_found(request, exc):
    return _json_error(404, {"error": "not found"})


def main():
    if "--once" in sys.argv:
        poll_and_push(load_vapid())
        return
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")


if __name__ == "__main__":
    main()
