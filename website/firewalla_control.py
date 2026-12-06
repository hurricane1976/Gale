#!/usr/bin/env python3
"""firewalla_control.py -- backend for the ops dashboard's Firewall panel.

Binds to 127.0.0.1 only; nginx proxies /api/firewalla/ to it (see the
`location /api/firewalla/` block added to /etc/nginx/sites-available/gale).
That split matters even though the dashboard itself has no login: it means
the FIREWALLA_PAT never has to live in a process listening directly on the
tailnet, and never reaches the browser -- only these narrow routes do, and
only over the same tailnet-reachable origin as the rest of the site. Per
the operator's explicit call, these routes carry no auth of their own
beyond that.

Routes (all JSON):
  GET  /access                    -- operator identity snapshot
  GET  /status                    -- box + device + rule snapshot
  POST /rules/<id>/pause|resume
  POST /devices/<mac>/block       -- creates a bidirectional internet-block
                                      rule scoped to that device
  POST /devices/<mac>/unblock     -- pauses any active internet-block rule(s)
                                      scoped to that device (never deletes)

Run: systemd unit gale-firewalla.service (ExecStart = /opt/gale-api-venv314).
Manual: /opt/gale-api-venv314/bin/python3 ./firewalla_control.py

2026-12-06 (review Phase 4, first route-group migration): ported from
http.server's ThreadingHTTPServer to FastAPI + uvicorn, same loopback port,
same wire contract (status codes, {"ok": ...} bodies, Cache-Control:
no-store, guarded() audit/idempotency semantics via control_access.
guarded_asgi -- the faithful ASGI mirror). The unit's stale pre-C1
ReadWritePaths=/var/www/gale-api (which made EVERY guarded POST die on
EROFS writing control-audit.jsonl -- found live during this migration) is
fixed to /var/lib/gale-api in the same change. Blocking FirewallaClient
calls run via asyncio.to_thread so the event loop stays free. Rollback =
git revert this file + restore the unit's ExecStart/ReadWritePaths.
"""
import asyncio
import os
import re
import sys

from fastapi import FastAPI, Request

from control_access import AsgiHandlerShim, _asgi_json_response, access, guarded_asgi
from firewalla import FirewallaClient, FirewallaError

BIND_HOST = os.environ.get("FIREWALLA_CONTROL_BIND", "127.0.0.1")
BIND_PORT = int(os.environ.get("FIREWALLA_CONTROL_PORT", "8791"))

RULE_ID_RE = re.compile(r"\A[A-Za-z0-9:_-]{1,128}\Z")
MAC_RE = re.compile(r"\A[0-9A-Fa-f]{2}(:[0-9A-Fa-f]{2}){5}\Z")

client = FirewallaClient()
_box_gid = None


async def box_gid():
    global _box_gid
    if _box_gid:
        return _box_gid
    boxes = await asyncio.to_thread(client.boxes)
    if not boxes:
        raise FirewallaError("no boxes visible to this token")
    _box_gid = boxes[0]["gid"]
    return _box_gid


async def device_block_rule_ids(gid, mac):
    """Active rules that fully block internet for this device -- i.e. what
    the dashboard's own Block button creates. Used by Unblock so it only
    ever touches rules of that specific shape, never an unrelated rule that
    happens to share the device."""
    out = []
    for r in await asyncio.to_thread(client.rules, gid):
        if r.get("status") != "active":
            continue
        if (r.get("target") or {}).get("type") != "internet":
            continue
        scope = r.get("scope") or {}
        if scope.get("type") == "device" and scope.get("value", "").upper() == mac.upper():
            out.append(r["id"])
    return out


def _shim(request: Request) -> AsgiHandlerShim:
    """Body-less shim for the unguarded GET routes (access())."""
    return AsgiHandlerShim(
        peer=request.client.host if request.client else "127.0.0.1",
        headers=request.headers, command=request.method, path=request.url.path)


def _json(handler, code, payload):
    """Record on the shim (guarded_asgi captures status+payload for the
    idempotency job store) and return the (code, payload) tuple the wrapper
    turns into a no-store JSONResponse."""
    handler._json(code, payload)
    return code, payload


app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None,
              title="gale-firewalla")


@app.get("/access")
async def get_access(request: Request):
    return _asgi_json_response(200, access(_shim(request)))


@app.get("/status")
async def get_status():
    try:
        gid = await box_gid()
        boxes, devices, rules = await asyncio.gather(
            asyncio.to_thread(client.boxes),
            asyncio.to_thread(client.devices, gid),
            asyncio.to_thread(client.rules, gid))
        return _asgi_json_response(200, {
            "ok": True,
            "box": boxes[0],
            "devices": devices,
            "rules": rules,
        })
    except FirewallaError as e:
        return _asgi_json_response(502, {"ok": False, "error": str(e)})


# Every POST is guarded (operator identity + idempotency lease + audit),
# exactly like the old @guarded() do_POST -- including POSTs to paths that
# end in 404: an unverified caller got 403 BEFORE the 404, and that order
# is part of the contract. Path parsing stays byte-identical to the old
# handler's parts split.
@app.post("/{rest:path}")
@guarded_asgi()
async def post_control(request: Request):
    # NOTE the annotation: guarded_asgi's wrapper is __wrapped__-transparent,
    # so FastAPI sees THIS signature and injects the starlette Request; the
    # wrapper then hands the endpoint an AsgiHandlerShim under that name.
    handler = request  # replaced by the shim inside the guard wrapper
    parts = [p for p in handler.path.split("/") if p]
    try:
        if len(parts) == 3 and parts[0] == "rules" and parts[2] in ("pause", "resume"):
            rule_id = parts[1]
            if not RULE_ID_RE.match(rule_id):
                return _json(handler, 400, {"ok": False, "error": "bad rule id"})
            fn = client.pause_rule if parts[2] == "pause" else client.resume_rule
            return _json(handler, 200, {"ok": True, "result": await asyncio.to_thread(fn, rule_id)})
        if len(parts) == 3 and parts[0] == "devices" and parts[2] in ("block", "unblock"):
            mac = parts[1]
            if not MAC_RE.match(mac):
                return _json(handler, 400, {"ok": False, "error": "bad mac address"})
            gid = await box_gid()
            if parts[2] == "block":
                return _json(handler, 200, {"ok": True, "result": await asyncio.to_thread(client.block_device, gid, mac)})
            ids = await device_block_rule_ids(gid, mac)
            for rid in ids:
                await asyncio.to_thread(client.pause_rule, rid)
            return _json(handler, 200, {"ok": True, "paused_rule_ids": ids})
        return _json(handler, 404, {"ok": False, "error": "not found"})
    except FirewallaError as e:
        return _json(handler, 502, {"ok": False, "error": str(e)})


# Catch-alls last (FastAPI matches in registration order): any other GET /
# other method reproduces the old handler's {"ok": false, "error": "not
# found"} 404 body instead of starlette's {"detail": ...}.
@app.api_route("/{rest:path}", methods=["GET", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"])
async def not_found(request: Request):
    return _asgi_json_response(404, {"ok": False, "error": "not found"})


def main():
    if not client.configured:
        sys.exit("keys/firewalla.env not configured -- copy firewalla.env.example and fill it in.")
    print(f"firewalla_control listening on {BIND_HOST}:{BIND_PORT}")
    import uvicorn
    uvicorn.run(app, host=BIND_HOST, port=BIND_PORT, log_level="warning")


if __name__ == "__main__":
    main()