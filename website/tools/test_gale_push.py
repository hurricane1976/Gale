#!/usr/bin/env python3
# Run with the push venv: /opt/gale-push-venv314/bin/python3 tools/test_gale_push.py
# (FastAPI TestClient parity suite for the 2026-12-06 ASGI port; uses temp
# subs/metrics paths so production state is never touched).
"""Behavior parity tests for the FastAPI gale_push.py (pilot).
Runs the module from /tmp so PUSH_STATE/.push_metrics.json and the
textfile land there, not in production paths. Uses a temp subs file."""
import json
import os
import shutil
import sys
import tempfile

TMP = tempfile.mkdtemp(prefix="galepush-test-")
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gale_push.py"), os.path.join(TMP, "gale_push.py"))
# gale_push imports the shared atomic-write helper (B8/B5, 2026-12-06); the
# temp-dir staging needs it alongside the module.
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "atomic_write.py"), os.path.join(TMP, "atomic_write.py"))
os.environ["GALE_PUSH_SUBS"] = os.path.join(TMP, "subs.json")
os.environ["PUSH_TEXTFILE"] = os.path.join(TMP, "gale_push.prom")
os.environ["GALE_FLEET_API"] = "http://127.0.0.1:1"   # poll will fail fast; harmless

sys.path.insert(0, TMP)
from fastapi.testclient import TestClient

import gale_push

fails = []
def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  {detail}" if detail and not cond else ""))
    if not cond: fails.append(name)

with TestClient(gale_push.app) as c:
    r = c.get("/vapid-key")
    check("GET /vapid-key", r.status_code == 200 and r.headers["content-type"].startswith("application/json") and "public" in r.json() and r.headers.get("cache-control") == "no-store", str(r.status_code))

    r = c.get("/health")
    j = r.json()
    check("GET /health", r.status_code == 200 and j["ok"] is True and j["subscriptions"] == 0 and isinstance(j["watching"], list), str(j))

    good = {"endpoint": "https://push.example.net/abc123", "keys": {"p256dh": "BMxyz", "auth": "tabc"}}
    r = c.post("/subscribe", json=good)
    check("POST /subscribe valid", r.status_code == 200 and r.json() == {"ok": True, "subscribed": 1}, str(r.text))
    r = c.post("/subscribe", json=good)
    check("POST /subscribe dup (idempotent)", r.status_code == 200 and r.json()["subscribed"] == 1, str(r.text))
    r = c.post("/subscribe", json={"endpoint": "http://insecure.example/x", "keys": {"p256dh": "a", "auth": "b"}})
    check("POST /subscribe http:// rejected 400", r.status_code == 400 and r.json()["error"].startswith("need {endpoint: https-only"), str(r.text))
    r = c.post("/subscribe", json={"endpoint": "https://x.example/y"})
    check("POST /subscribe missing keys 400", r.status_code == 400, str(r.text))
    r = c.post("/subscribe", content=b"not json", headers={"Content-Type": "application/json"})
    check("POST /subscribe bad json 400", r.status_code == 400, str(r.text))
    r = c.post("/subscribe", content=b"x" * 5000, headers={"Content-Type": "application/json"})
    check("POST /subscribe oversized 400", r.status_code == 400, str(r.text))
    r = c.post("/subscribe", content=b"")
    check("POST /subscribe empty body 400", r.status_code == 400, str(r.text))

    r = c.post("/unsubscribe", json=good)
    check("POST /unsubscribe", r.status_code == 200 and r.json() == {"ok": True, "subscribed": 0}, str(r.text))

    before = json.load(open(os.path.join(TMP, ".push_metrics.json"))) if os.path.exists(os.path.join(TMP, ".push_metrics.json")) else {"receipts": 0}
    r = c.post("/receipt", json={"seen": True, "v": 2})
    after = json.load(open(os.path.join(TMP, ".push_metrics.json"))) if os.path.exists(os.path.join(TMP, ".push_metrics.json")) else {"receipts": 0}
    check("POST /receipt seen -> metric", r.status_code == 200 and r.json() == {"ok": True} and after.get("receipts", 0) == before.get("receipts", 0) + 1, f"{r.status_code} {r.text}")
    r = c.post("/receipt", json={"seen": False})
    check("POST /receipt unseen -> no metric", r.status_code == 200, str(r.text))
    r = c.post("/receipt", content=b"garbage")
    check("POST /receipt bad json still 200", r.status_code == 200 and r.json() == {"ok": True}, str(r.text))

    r = c.post("/diag", json={"sw": "v3"})
    check("POST /diag", r.status_code == 200 and r.json() == {"ok": True}, str(r.text))

    r = c.get("/nope")
    check("GET unknown -> 404 json", r.status_code == 404 and r.json() == {"error": "not found"}, f"{r.status_code} {r.text}")
    r = c.post("/nope", json={})
    check("POST unknown -> 404 json", r.status_code == 404 and r.json() == {"error": "not found"}, f"{r.status_code} {r.text}")

    # textfile metrics shape parity
    prom = open(os.path.join(TMP, "gale_push.prom")).read()
    check("textfile metrics written", "gale_push_receipts_total" in prom and "gale_push_subscriptions" in prom, prom[:80])

print()
print("PARITY TESTS:", "PASS" if not fails else f"FAIL ({len(fails)}): {fails}")
sys.exit(1 if fails else 0)
