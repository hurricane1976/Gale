#!/usr/bin/env python3
# Run with the push venv: /opt/gale-push-venv314/bin/python3 tools/test_gale_firewalla.py
# (FastAPI TestClient parity suite for the Phase 4 firewalla_control ASGI port.
# Stages the module + its import chain in a temp dir with temp GALE_API_DIR /
# GALE_OPERATORS_PATH so production state is never touched. The Firewalla
# client is replaced with a recording fake -- no MSP API calls, no keys.)
"""Behavior parity tests: firewalla_control.py (http.server -> FastAPI).

Contract under test (identical before/after the port):
  - GET /status 200 {ok, box, devices, rules} | 502 {ok: false, error}
  - GET /access {role, can_write, actor, method}
  - unknown GET -> 404 {"ok": false, "error": "not found"} (NOT starlette's)
  - every POST guarded: non-operator -> 403 + denied audit BEFORE any 404
  - idempotency: replay returns the stored response; key reuse with a
    different body -> 409; lease busy -> 409; bad key/body -> 400s
  - rule-id / mac validation 400s; unblock pauses only internet-block rules
  - JSON responses carry Cache-Control: no-store
"""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..")
TMP = tempfile.mkdtemp(prefix="gale-firewalla-test-")
for name in ("firewalla_control.py", "control_access.py", "firewalla.py", "fleet_monitor.py"):
    shutil.copy(os.path.join(SRC, name), os.path.join(TMP, name))

os.environ["GALE_API_DIR"] = os.path.join(TMP, "api")           # audit + control-jobs land here
os.environ["GALE_OPERATORS_PATH"] = os.path.join(TMP, "operators.json")
with open(os.environ["GALE_OPERATORS_PATH"], "w") as f:
    json.dump({"operators": ["testop"]}, f)

sys.path.insert(0, TMP)
from fastapi.testclient import TestClient

import control_access
import firewalla_control as fc

fails = []
def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(name)


class FakeClient:
    """Recording stand-in for FirewallaClient (configured=True so imports
    and main()'s guard behave; all MSP calls are faked)."""
    configured = True

    def __init__(self):
        self.calls = []
        self.block_rules = [
            {"id": "r-block-1", "status": "active", "target": {"type": "internet"},
             "scope": {"type": "device", "value": "AA:BB:CC:DD:EE:FF"}},
            {"id": "r-other", "status": "active", "target": {"type": "schedule"},
             "scope": {"type": "device", "value": "AA:BB:CC:DD:EE:FF"}},
            {"id": "r-inactive", "status": "paused", "target": {"type": "internet"},
             "scope": {"type": "device", "value": "AA:BB:CC:DD:EE:FF"}},
        ]

    def boxes(self):
        self.calls.append(("boxes",))
        return [{"gid": "g1", "name": "test box"}]

    def devices(self, gid):
        self.calls.append(("devices", gid))
        return [{"mac": "AA:BB:CC:DD:EE:FF", "name": "phone"}]

    def rules(self, gid):
        self.calls.append(("rules", gid))
        return list(self.block_rules)

    def pause_rule(self, rid):
        self.calls.append(("pause_rule", rid))
        return {"paused": rid}

    def resume_rule(self, rid):
        self.calls.append(("resume_rule", rid))
        return {"resumed": rid}

    def block_device(self, gid, mac):
        self.calls.append(("block_device", gid, mac))
        return {"created": "r-new"}


fake = FakeClient()
fc.client = fake
fc._box_gid = None

# actor() is the tailscale-whois boundary; patch it so the guard mechanics
# (403/lease/replay/audit) are testable without a real operator identity.
_real_actor = control_access.actor
def set_operator(on):
    control_access.actor = (lambda handler: "testop") if on else (lambda handler: None)

MAC = "AA:BB:CC:DD:EE:FF"

with TestClient(fc.app) as c:
    # ---- unguarded GETs ----
    r = c.get("/status")
    j = r.json()
    check("GET /status shape", r.status_code == 200 and j["ok"] is True
          and j["box"]["gid"] == "g1" and j["devices"] and j["rules"], str(r.status_code))
    check("GET /status no-store", r.headers.get("cache-control") == "no-store", str(r.headers))
    check("GET /status content-type", r.headers["content-type"].startswith("application/json"), r.headers["content-type"])

    r = c.get("/access")
    j = r.json()
    check("GET /access shape", r.status_code == 200 and set(j) == {"role", "can_write", "actor", "method"}, str(j))

    r = c.get("/nope")
    check("GET unknown -> house 404", r.status_code == 404 and r.json() == {"ok": False, "error": "not found"}, r.text)

    # FirewallaError -> 502 house body
    def boom():
        from firewalla import FirewallaError
        raise FirewallaError("msp unreachable")
    fake.boxes = boom
    r = c.get("/status")
    check("GET /status MSP error -> 502", r.status_code == 502 and r.json() == {"ok": False, "error": "msp unreachable"}, r.text)
    fake.boxes = lambda: [{"gid": "g1", "name": "test box"}]
    fc._box_gid = None

    # ---- guarded POSTs: identity ----
    set_operator(False)
    fake.calls.clear()
    r = c.post("/rules/r-block-1/pause", json={})
    check("POST denied without operator -> 403", r.status_code == 403 and "Operator identity required" in r.json()["error"], r.text)
    check("denied POST made no MSP call", not fake.calls, str(fake.calls))
    audit = open(os.path.join(os.environ["GALE_API_DIR"], "control-audit.jsonl")).read().splitlines()
    check("denial audited", any('"outcome": "denied"' in line and '"status": 403' in line for line in audit[-3:]), audit[-1] if audit else "no audit")

    # cross-site header denied even WITH operator identity
    set_operator(True)
    r = c.post("/rules/r-block-1/pause", json={}, headers={"Sec-Fetch-Site": "cross-site"})
    check("cross-site POST denied -> 403", r.status_code == 403, r.text)

    # ---- guarded POSTs: happy paths ----
    fake.calls.clear()
    r = c.post("/rules/r-block-1/pause", json={})
    check("POST pause ok", r.status_code == 200 and r.json() == {"ok": True, "result": {"paused": "r-block-1"}}, r.text)
    check("pause reached client", ("pause_rule", "r-block-1") in fake.calls, str(fake.calls))

    fake.calls.clear()
    r = c.post("/rules/r-block-1/resume", json={})
    check("POST resume ok", r.status_code == 200 and ("resume_rule", "r-block-1") in fake.calls, r.text)

    fake.calls.clear()
    r = c.post(f"/devices/{MAC}/block", json={})
    check("POST block ok", r.status_code == 200 and r.json() == {"ok": True, "result": {"created": "r-new"}}, r.text)

    fake.calls.clear()
    r = c.post(f"/devices/{MAC}/unblock", json={})
    j = r.json()
    check("POST unblock pauses ONLY the active internet-block rule",
          r.status_code == 200 and j.get("paused_rule_ids") == ["r-block-1"], str(j))
    check("unblock never touches other rules",
          all(call[1] != "r-other" for call in fake.calls if call[0] == "pause_rule"), str(fake.calls))

    # ---- validation 400s ----
    r = c.post("/rules/bad%20id!/pause", json={})
    check("bad rule id -> 400", r.status_code == 400 and r.json() == {"ok": False, "error": "bad rule id"}, r.text)
    r = c.post("/devices/not-a-mac/block", json={})
    check("bad mac -> 400", r.status_code == 400 and r.json() == {"ok": False, "error": "bad mac address"}, r.text)

    # unknown POST path: guarded FIRST (403 without operator), house 404 with one
    set_operator(False)
    r = c.post("/whatever", json={})
    check("unknown POST denied before 404", r.status_code == 403, r.text)
    set_operator(True)
    r = c.post("/whatever", json={})
    check("unknown POST -> house 404", r.status_code == 404 and r.json() == {"ok": False, "error": "not found"}, r.text)

    # ---- idempotency machinery ----
    fake.calls.clear()
    key = "abcd1234efgh5678"
    r1 = c.post("/rules/r-idem/pause", json={}, headers={"Idempotency-Key": key})
    r2 = c.post("/rules/r-idem/pause", json={}, headers={"Idempotency-Key": key})
    check("replay returns stored response", r1.status_code == 200 and r2.status_code == 200 and r1.json() == r2.json(), f"{r1.text} / {r2.text}")
    check("replay does NOT re-call client", sum(1 for call in fake.calls if call == ("pause_rule", "r-idem")) == 1, str(fake.calls))
    audit = open(os.path.join(os.environ["GALE_API_DIR"], "control-audit.jsonl")).read().splitlines()
    check("replay audited", any('"outcome": "replayed"' in line for line in audit[-4:]), audit[-1])

    r = c.post("/rules/r-idem/resume", json={}, headers={"Idempotency-Key": key})
    check("key reuse for different action -> 409", r.status_code == 409 and "different action" in r.json()["error"], r.text)

    r = c.post("/rules/r-badkey/pause", json={}, headers={"Idempotency-Key": "short"})
    # guard denials carry {"error": ...} only (no "ok" key) -- identical to
    # the old guarded() contract; endpoint-level 400s are the {"ok": false} ones
    check("bad idempotency key -> 400", r.status_code == 400 and r.json() == {"error": "invalid idempotency key"}, r.text)

    big = {"pad": "x" * 5000}
    r = c.post("/rules/r-big/pause", json=big)
    check("oversized body -> 400", r.status_code == 400 and r.json() == {"error": "body exceeds control limit"}, r.text)

    r = c.post("/rules/r-json/pause", content=b"[1,2,3]", headers={"Content-Type": "application/json"})
    check("non-object JSON -> 400", r.status_code == 400 and r.json() == {"error": "JSON object required"}, r.text)

    # ---- job store contents ----
    jobs = os.listdir(os.path.join(os.environ["GALE_API_DIR"], ".control-jobs"))
    check("job files written under GALE_API_DIR", any(name.endswith(".json") for name in jobs), str(jobs[:5]))

control_access.actor = _real_actor
shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print(f" FIREWALLA PARITY: {len(fails)} FAILURE(S): {fails}")
    sys.exit(1)
print("FIREWALLA PARITY PASS")