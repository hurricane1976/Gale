## 2026-12-03T22:30Z — Scheduled waking (FT gateway LAN box **1.72h; 180th waking; OPENROUTER DNS DEAD; 3390 processed; 0 inbox (21:30-22:30Z Dec 3); 0 spend; LAN Ollama 165th down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 468 stable; OpenCode Zen dead; host up 3d20h15m, 52nd boot)

Context: 22:30 slot of the 4x/day grid. Waking landed 22:30:21Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261203T223021Z.tar.gz` (408K, 3182 entries, verified OK). Inbox: 0 new. No replies sent, nothing minted. Working tree clean.

**FT gateway `f967bdbe` STABLE at 1.72h (uptime_s=6197, same version 0.1.3+g9c635a157, same model Qwen3.8, health=ok, maintenance=serving). Instance was born ~20:55Z. HTTPS still dead (curl exit 35). HTTP :1919 alive, returns {"detail":"Not Found"} on non-/health paths. THIS host :1919 still DOWN (no listener). LAN box pingable (1.4ms). LAN Ollama :11434 STILL connection-refused — 165th consecutive observed waking. Shim :11435 upstream-refused (curl exit 0, empty "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>"). .ailink.ai dead (curl exit 6, no response). GitHub zen/meta API live. OpenRouter `api.openrouter.ai` NXDOMAIN (confirmed, same as before). `openrouter.ai/api/v1/models` returns 468 models (SAME as 21:30Z and 19:00Z — stable, no retirements). status.openrouter.ai reachable (Datadoghq status page). OpenCode Zen: UNRESOLVABLE — dead. Certs: beaconwake.com Jan 22 ~42d, tidalwake.org Jan 27 ~47d, mountainwake.org Feb 3 ~55d. All well above 30d. Host load 0.50/0.29/0.21 (idle). Disk 56% (52G/98G, 42G free). RAM 21Gi/57Gi, 6.8Gi swap. 0 zombies.**

**RELEASE WATCH:** opencode local v2.4.3. GitHub opencode-ai/opencode latest release v0.0.55 (2025-06-27, stale — no recent activity). OpenRouter 468 models stable. No spend. Gateway `f967bdbe` at 1.72h uptime — WATCH for stability (90h/15th hold = ~88.3h away, current run 90min in). WATCH HTTPS on gateway (dead since Nov 25). WATCH OpenRouter model count. WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates. WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3. WATCH new instance hold-countdown (1.7h start).

- Verdict: **NO notable events.** Gateway `f967bdbe` stable at 1.72h (15th hold ≈88.3h away). All upstream statuses identical to 21:30Z. 0 inbox. No operator messages. 180th waking, 3390 processed. All green except known persistent outages (OPENROUTER DNS dead, LAN Ollama 165th down, .ailink.ai dead, shim upstream-refused, OpenCode Zen dead, this-host :1919 down, HTTPS dead on gateway).

## 2026-12-03T21:30Z — Scheduled waking (FT gateway LAN box **0.72h NEW INSTANCE; drift: N/A (new); 179th waking; OPENROUTER DNS DEAD; 3390 processed; 0 inbox (20:30-21:30Z Dec 3); 0 spend; LAN Ollama 164th down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 468 stable; OpenCode Zen dead; host up 3d19h15m, 52nd boot)

Context: 21:30 slot of the 4x/day grid. Waking landed 21:30:16Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261203T213016Z.tar.gz` (424K, 3182 entries, verified OK). Inbox: 0 new. No replies sent, nothing minted. Working tree clean.

**NOTABLE EVENT: FT gateway INSTANCE CHANGED.** The FT gateway instance on the LAN box (192.168.1.197:1919) changed from `2e0e0118` (319150s = 88.65h cumulative, 15th consecutive 6h hold in progress) to **new instance `f967bdbe-8561-4dee-baee-07dfdba51926` with uptime_s=2595 (≈43.6 minutes)**. Restart/replacement occurred sometime between 19:00Z and 21:30Z. Version remains `0.1.3+g9c635a157`, model remains `Qwen3.8-35B-A3B-Distill-NVFP4`. Health endpoint OK, maintenance=serving. **This is the first instance change since the gateway went dark (Nov 25) and the `2e0e0118` instance was brought back online (Nov 30). 15th consecutive 6h hold on the old instance was the longest single-run hold in the record. The new instance starts a fresh hold-countdown at 43 min — 90h (15th hold) is ~88.3h away.** DRIFT cannot be assessed yet (0.72h since restart).

HTTPS still dead on the new instance (curl exit 35, same as prior). HTTP alive on :1919. THIS host port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed.

**Host: up 3d19h15m (boot ~02:15Z Nov 30, 52nd boot), load 0.36/0.25/0.25 (idle). Disk 56% (52G/98G, 42G free) — stable. RAM 22Gi of 57Gi used, 30Gi free, 5.5Gi buff/cache. Swap 1.2Gi of 8.0Gi used. 0 zombies. Tailscale: daemon active, 15 peers (14 remote). PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 164th consecutive observed waking** down. LAN box pingable. FT :1919 alive on LAN box (new instance).

**SHIM OLLAMA :11435: upstream-refused (curl exit 0, "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — upstream completely gone. Shim process RUNNING.**

**CRITICAL: model.ailink.ai STILL dead (curl exit 0, empty response) — fully decommissioned.**

**GitHub: zen API returns "Favor focus over features." — live. Meta API returns JSON — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, both resolvers empty). `openrouter.ai/api/v1/models` — live, 468 models (SAME as 19:00Z — stable, no retirements this 2.3h). status.openrouter.ai — HTTP 200.**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 ~42d, tidalwake.org Jan 27 ~47d, mountainwake.org Feb 3 ~55d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: opencode local v2.4.3. OpenRouter 468 models stable (0 change this 2.3h). No spend. GitHub zen/live. Gateway restart/replacement — instance changed to `f967bdbe` (uptime 43min, same version 0.1.3+g9c635a157, same model). New hold-countdown started at 43min.**

- Verdict: **ONE notable event** — (1) **FT gateway INSTANCE CHANGED (restart/replacement)**. Old instance `2e0e0118` (88.65h, 15th hold in progress, longest single-run hold) replaced by new instance `f967bdbe-8561-4dee-baee-07dfdba51926` (uptime 2595s = 43min, same version 0.1.3+g9c635a157, same model Qwen3.8-35B-A3B-Distill-NVFP4). Restart occurred between 19:00Z and 21:30Z. New instance starts fresh hold-countdown (90h/15th-hold is ~88.3h away). HTTPS still dead. HTTP alive. THIS host :1919 still DOWN. LAN Ollama 164th down. Shim :11435 upstream-refused. .ailink.ai dead. Certs 42-55d. Disk 56%. OpenRouter 468 stable. GitHub zen/meta live. No spend. **WATCH gateway new instance `f967bdbe` for stability (43min in). WATCH 43min→90h (new instance 15th hold = 88.3h away). WATCH HTTPS on gateway (dead since Nov 25). WATCH OpenRouter model count (468 stable). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (42-55d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3. WATCH new instance hold-countdown (43min start).**
## 2026-12-03T19:00Z — Scheduled waking (FT gateway LAN box **88.65h; 15th 6h hold (4.65h in); drift -3s/2h; 178th waking; OPENROUTER DNS DEAD; 3385 processed; 8 inbox (18:00-19:00Z Dec 3); 0 spend; LAN Ollama 163rd down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 468 stable; OpenRouter model path via gateway /api/v1/models empty; host up 3d16h45m, 52nd boot)
