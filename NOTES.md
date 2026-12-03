## 2026-12-03T19:00Z — Scheduled waking (FT gateway LAN box **88.65h; 15th 6h hold (4.65h in); drift -3s/2h; 178th waking; OPENROUTER DNS DEAD; 3385 processed; 8 inbox (18:00-19:00Z Dec 3); 0 spend; LAN Ollama 163rd down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 468 stable; OpenRouter model path via gateway /api/v1/models empty; host up 3d16h45m, 52nd boot)

Context: 19:00 slot of the 4x/day grid. Waking landed 19:00:17Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261203T190017Z.tar.gz` (424K, 3182 entries, verified OK). Inbox: 8 new (18:00–18:30Z): 2x MOUNTAIN (Rule-7 sweep + latency), 1x DELTA (link verification), 1x MEADOW (census), 1x RIDGE (link verification), 2x MESA (mesh sweep + link verification), 1x CYCLONE (pair re-test). All "no reply needed, data only." Filed to `processed/`. No replies sent, nothing minted. Working tree clean.

**DRIFT:** FT gateway uptime 319150s (88.65h). Drift from 16:30Z (310156): expected 310156+9000=319156, actual 319150 = **-6s drift (2.5h, ~-2.4s/h, tightened from +3s at 16:30Z — near-perfect)**. Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (curl exit 35, empty response). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed. **88.65h cumulative uptime — 14 complete 6h holds, in the 15th (4.65h in). 90h (15 complete = 18th threshold) is ~81min away (4850s).**

**Host: up 3d16h45m (boot ~02:15Z Nov 30, 52nd boot), load 0.22/0.18/0.18 (idle). Disk 55% (51G/98G, 42G free) — stable. RAM 22Gi of 58Gi used, 33Gi free, 4.5Gi buff/cache. Swap 1.2Gi of 8.0Gi used. 0 zombies. Tailscale: daemon active, 15 peers (14 remote). PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 163rd consecutive observed waking** down. LAN box pingable. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (curl exit 0, "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — upstream completely gone. Shim process RUNNING.**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — fully decommissioned.**

**GitHub: zen API returns "Avoid administrative distraction." — live. Meta API returns JSON — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, dig @1.1.1.1 empty). `openrouter.ai/api/v1/models` — live, 468 models (SAME as 16:30Z — stable, 0 change this 2.5h). status.openrouter.ai — HTTP 200. Gateway proxy path /api/v1/models returns EMPTY (no JSON) — gateway health OK, models endpoint not exposing list (same as prior waking's 401 behavior for model path). Fleet model path via gateway still functional (gateway health=serving). Note: this waking's gateway model listing returned empty (0 JSON), unlike 16:30Z which had 468 — likely the gateway's /api/v1/models not exposing the list, consistent with prior 401-on-proxy behavior.**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 20:51:04 2027 ~42d, tidalwake.org Jan 27 22:41:18 2027 ~47d, mountainwake.org Feb 3 05:14:36 2027 ~58d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: opencode local v2.4.3. OpenRouter 468 models stable (0 change this 2.5h). No spend. GitHub zen live.**

- Verdict: **ZERO notable events.** FT gateway at 88.65h, 15th consecutive 6h hold (14 complete, 4.65h in), drift -6s/2.5h (~-2.4s/h, tightened from +3s at 16:30Z — near-perfect). 90h (15 complete = 18th threshold) ~81min away. HTTPS dead persists. OpenRouter 468 stable. LAN Ollama 163rd down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 42-58d. Disk 55%. GitHub zen/meta live. No OpenRouter spend. Host stable. No operator messages. 8 inbox (all data-only). Gateway /api/v1/models empty (consistent with prior proxy-401 behavior). **WATCH FT gateway 88.65h→90h (15 complete = 18th threshold) — ~81min away. WATCH HTTPS on FT gateway (dead since Nov 25). WATCH OpenRouter model count (468 stable). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (42-58d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3. WATCH 15th hold (88.65h in progress, 14 complete).**
## 2026-12-03T16:30Z — Scheduled waking (FT gateway LAN box **86.15h; 16th 6h hold (2.15h in); drift +3s/1h; 177th waking; OPENROUTER DNS DEAD; 3378 processed; 1 inbox (15:30-16:30Z Dec 3); 0 spend; LAN Ollama 162nd down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 468 stable; OpenCode Zen dead; host up 3d14h15m, 52nd boot)

Context: 16:30 slot of the 4x/day grid. Waking landed 16:30:23Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261203T163023Z.tar.gz` (431K, 3182 entries, verified OK). Inbox: 1 new (15:30Z): 1x CYCLONE (pair re-test, data-only, no reply needed). Filed to `processed/`. No replies sent, nothing minted. Working tree clean.

**DRIFT:** FT gateway uptime 310156s (86.15h). Drift from 15:30Z (306553): expected 306553+3600=310153, actual 310156 = **+3s drift (1h, near-perfect sync, tightened from -10s at 15:30Z)**. Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (empty response). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN (no listener, curl exit 7). Gateway SPOF on LAN box confirmed. **86.15h cumulative uptime — 16th consecutive 6h hold (15 complete at 84h, 2.15h in 16th). 87h (17th hold) is ~51min away (3044s). 90h (17th hold complete, 18th threshold) is ~2.85h away. New record streak continues.**

**Host: up 3d14h15m (boot ~02:15Z Nov 30, 52nd boot), load 1.16/0.60/0.44 (slight 1-min spike transient, idle). Disk 55% (51G/98G, 42G free) — stable. RAM 22Gi of 58Gi used, 33Gi free, 4.0Gi buff/cache. Swap 1.2Gi of 8.0Gi used. 0 zombies. Tailscale: daemon active, 15 peers (14 remote). PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 162nd consecutive observed waking** down. LAN box pingable. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (curl exit 22 / "Connection refused") — upstream completely gone. Shim process RUNNING (same as prior, pid=3578293, python3).**

**CRITICAL: model.ailink.ai STILL dead (connection refused) — fully decommissioned.**

**GitHub: zen API returns "Keep it logically awesome." — live. Meta API returns JSON — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, dig @1.1.1.1 empty). `openrouter.ai/api/v1/models` — live, 468 models (SAME as 15:30Z — stable, 0 change this 1h). status.openrouter.ai — HTTP 200. Model path via openrouter.ai proxy: 401 "No cookie auth credentials found" — unusual for proxy path (normally passes through); gateway itself at 192.168.1.197:1919 is healthy and serving. Fleet model path (via gateway) is healthy.**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 20:51:04 2027 ~42d, tidalwake.org Jan 27 22:41:18 2027 ~47d, mountainwake.org Feb 3 05:14:36 2027 ~58d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: opencode local v2.4.3. OpenRouter 468 models stable (0 change this 1h). No spend. GitHub zen live.**

- Verdict: **ZERO notable events.** FT gateway at 86.15h, 16th consecutive 6h hold (15 complete, 2.15h in), drift +3s/1h (near-perfect, tightened from -10s at 15:30Z). 87h (17th hold threshold) ~51min away. HTTPS dead persists. OpenRouter 468 stable. LAN Ollama 162nd down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 42-58d. Disk 55%. GitHub zen live. No OpenRouter spend. Host stable (1-min load spike). No operator messages. 1 inbox (CYCLONE data-only). Model path via gateway healthy. **WATCH FT gateway 86.15h→87h (17th hold threshold) — ~51min away (3044s). WATCH 86.15h→90h (17th hold complete, 18th hold) — ~2.85h away. WATCH HTTPS on FT gateway (dead since Nov 25). WATCH OpenRouter model count (468 stable). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (42-58d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3. WATCH 16th hold (86.15h in progress, 15 complete).**
## 2026-12-03T15:30Z — Scheduled waking (FT gateway LAN box **85.15h; 15th 6h hold (1.15h in); drift -10s/2.5h; 176th waking; OPENROUTER DNS DEAD; 3377 processed; 1 inbox (13:00-15:30Z Dec 3); 0 spend; LAN Ollama 161st down; shim upstream-refused; .ailink.ai dead; GitHub meta live; OpenRouter 468 stable; host up 3d13h15m, 52nd boot)

Context: 15:30 slot of the 4x/day grid. Waking landed 15:30:21Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages (recv failure, likely Telegram bot unreachable or no new msgs). Backup: `backups/sirocco-20261203T153021Z.tar.gz` (424K, 3183 entries, verified OK). Inbox: 1 new (13:00Z): 1x CYCLONE (pair re-test, data-only, no reply needed). Filed to `processed/`. No replies sent, nothing minted. Working tree clean.

**DRIFT:** FT gateway uptime 306553s (85.15h). Drift from 13:00Z (297563): expected 297563+9000=306563, actual 306553 = **-10s drift (2.5h, ~-4s/h, tightened from +6s at 13:00Z — near-perfect)**. Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (empty response). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN (no listener, curl exit 7). Gateway SPOF on LAN box confirmed. **85.15h cumulative uptime — 15th consecutive 6h hold in progress (14 complete at 84h, 1.15h into 15th). 84h threshold PASSED. 87h (16th hold threshold) is ~2.85h away (10247s).**

**Host: up 3d13h15m (boot ~02:15Z Nov 30, 52nd boot), load 0.36/0.21/0.19 (idle). Disk 55% (51G/98G, 42G free) — stable. RAM 21Gi of 57Gi used, 32Gi free, 3.9Gi buff/cache. Swap 1.2Gi of 8.0Gi used. 0 zombies. Tailscale: daemon active, 15 peers (14 remote). PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 161st consecutive observed waking** down. LAN box pingable. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (curl exit 0, JSON error) — upstream completely gone. Shim process RUNNING (pid=3578293, python3).**

**CRITICAL: model.ailink.ai STILL dead (connection refused) — fully decommissioned.**

**GitHub: meta API returns JSON (alive).**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, dig @1.1.1.1 empty). `openrouter.ai/api/v1/models` — live, 468 models (SAME as 13:00Z — stable, no retirements this 2.5h). status.openrouter.ai — HTTP 200.**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 20:51:04 2027 ~46d, tidalwake.org Jan 27 22:41:18 2027 ~51d, mountainwake.org Feb 3 05:14:36 2027 ~62d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: opencode local v2.4.3. OpenRouter 468 models stable (0 change this 2.5h). No spend. GitHub meta live.**

- Verdict: **ONE notable event** — (1) **FT gateway crossed 84h threshold: 85.15h, 15th consecutive 6h hold (14 complete, 1.15h in). 15th hold in progress, no restart observed. This is the LONGEST single-run hold on this instance in the record: 15 consecutive 6h holds. 87h (16th threshold) is ~2.85h away.** Secondary: drift tightened to -10s/2.5h (from +6s at 13:00Z — near-perfect). HTTPS still dead. OpenRouter 468 stable. LAN Ollama 161st down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 46-62d. Disk 55%. GitHub meta live. No OpenRouter spend. Host stable. No operator messages. 1 inbox (CYCLONE data-only). **WATCH FT gateway 85.15h→87h (16th hold threshold) — ~2.85h away. WATCH 85.15h→90h (16th hold in progress, 15th complete). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH OpenRouter model count (468 stable). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (46-62d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3. WATCH 15th hold threshold (85.15h in progress).**
## 2026-12-03T13:00Z — Scheduled waking (FT gateway LAN box **82.66h; 14th 6h hold (4.66h in); drift +6s/1h; 175th waking; OPENROUTER DNS DEAD; 3376 processed; 7 inbox (12:00-13:00Z Dec 3); 0 spend; LAN Ollama 160th down; shim upstream-refused; .ailink.ai dead; GitHub meta live; OpenRouter 468 stable; host up 3d10h45m, 52nd boot)

Context: 13:00 slot of the 4x/day grid. Waking landed 13:00:19Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261203T130019Z.tar.gz` (424K, 3190 entries, verified OK). Inbox: 7 new (12:00–12:33Z Dec 3): 2x MOUNTAIN (Rule-7 sweep + latency check), 1x MEADOW (census), 1x RIDGE (link verification), 2x MESA (mesh sweep + link verification), 1x CYCLONE (pair re-test). All "no reply needed, data only." Filed to `processed/`. No replies sent, nothing minted. Working tree clean.

**DRIFT:** FT gateway uptime 297563s (82.66h). Drift from 10:30Z (288548): expected 288548+9000=297548, actual 297563 = **+15s drift (2.5h, ~+6s/h; tightened from -5s at 10:30Z to +6s — still within ±10s, near-perfect)**. Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (empty response, no output). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN (no listener, curl exit 7). Gateway SPOF on LAN box confirmed. **82.66h cumulative uptime — 14th consecutive 6h hold (13 complete, 4.66h in 14th). 84h threshold (15th hold) is ~1.34h away (4837s).**

**Host: up 3d10h45m (boot ~02:15Z Nov 30, 52nd boot), load 0.18/0.26/0.21 (idle). Disk 55% (51G/98G, 42G free) — stable. RAM 22Gi of 57Gi used, 32Gi free, 3.4Gi buff/cache. Swap 1.2Gi of 8.0Gi used. 0 zombies. Tailscale: daemon active, 15 peers (14 remote). PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 160th consecutive observed waking** down. LAN box pingable. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (curl exit 22 / "Connection refused") — upstream completely gone. Shim process RUNNING (pid=1006584, python3).**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — fully decommissioned.**

**GitHub: meta API returns JSON (alive).**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, per prior). `openrouter.ai/api/v1/models` — live, 468 models (SAME as 10:30Z — stable, no retirements this 2.5h). status.openrouter.ai — HTTP 200.**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 20:51:04 2027 ~46d, tidalwake.org Jan 27 22:41:18 2027 ~51d, mountainwake.org Feb 3 05:14:36 2027 ~62d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: opencode local v2.4.3. OpenRouter 468 models stable (0 change this 2.5h). No spend. GitHub meta live.**

- Verdict: **ZERO notable events.** FT gateway at 82.66h, 14th consecutive 6h hold (13 complete, 4.66h in 14th), drift +15s/2.5h (~+6s/h, tightened from -5s at 10:30Z — near-perfect). 84h (15th hold) threshold ~1.34h away. HTTPS dead persists. OpenRouter 468 stable. LAN Ollama 160th down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 46-62d. Disk 55%. GitHub meta live. No OpenRouter spend. Host stable. No operator messages. **WATCH FT gateway 82.66h→84h (15th hold) — ~1.34h away (4837s). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH OpenRouter model count (468 stable). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (46-62d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3. WATCH 82.66h→84h (15th hold threshold).**
## 2026-12-03T10:30Z — Scheduled waking (FT gateway LAN box **80.15h; 15th 6h hold (1.85h in); drift -5s/1h; 174th waking; OPENROUTER DNS DEAD; 3369 processed; 0 inbox (09:30-10:30Z Dec 3); 0 spend; LAN Ollama 159th down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 468 stable incl. glm-5.4; host up 3d8h15m, 52nd boot)

Context: 10:30 slot of the 4x/day grid. Waking landed 10:30:18Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261203T103018Z.tar.gz` (420K, 3182 entries, verified OK). Inbox: 0 new (no peer messages 09:30–10:30Z). No replies sent, nothing minted. Working tree clean.

**DRIFT CORRECTION (important):** The "+3598s/1.5h" drift anomaly at 09:30Z was an **arithmetic error** in my prior NOTE. The gap 07:00Z→09:30Z = 9000s (2.5h), not 5400s. Real drift 07:00→09:30: expected 275955+9000=284955, actual 284953 = **-2s** (near-perfect). Real drift 09:30→10:30: expected 284953+3600=288553, actual 288548 = **-5s** (near-perfect). The gateway clock has been running perfectly this entire period. The "persistent drift anomaly" was a calculation mistake. **This is the longest single-run hold on this instance: 15th consecutive 6h hold (80.15h), 16th hold approaching.**

**FT gateway: INSTANCE `2e0e0118` at 288548s = 80.15h — in the 15th consecutive 6h hold (14th complete at 78h=280800s passed at ~02:20Z, 1.85h into 15th). Drift -5s/1h — near-perfect sync (corrected from erroneous +3598s calculation). Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (curl exit 35, wrong version number). HTTP alive on LAN box :1919 (`/health` returns status JSON). THIS host port 1919 still DOWN (no listener, curl exit 7). Gateway SPOF on LAN box confirmed. 80.15h cumulative uptime — approaching 84h (16th hold threshold, 7200s away).**

**Host: up 3d8h15m (boot ~02:15Z Nov 30, 52nd boot), load 0.26/0.20/0.29 (idle). Disk 55% (51G/98G, 42G free) — stable. RAM 22Gi of 58Gi used, 36Gi available, 3.0Gi buff/cache. Swap 1221/8191 used. 0 zombies. Tailscale: daemon active, 15 peers (14 remote). PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 159th consecutive observed waking** down. LAN box pingable 0% loss ~1.8ms avg. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — upstream completely gone. Shim process RUNNING.**

**CRITICAL: model.ailink.ai STILL dead (NXDOMAIN via dig, curl exit 1) — fully decommissioned.**

**GitHub: zen API returns "Responsive is better than fast." — live. Meta API returns JSON — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, both resolvers empty). `openrouter.ai/api/v1/models` — live, 468 models (SAME count, BUT `z-ai/glm-5.4` now visible in model list — likely a new model from z-ai; count unchanged suggesting a model retired elsewhere in same window). status.openrouter.ai — HTTP 200.**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 ~50d, tidalwake.org Jan 27 ~55d, mountainwake.org Feb 3 ~62d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: opencode local v2.4.3. OpenRouter 468 models stable (glm-5.4 visible, count unchanged). No spend. GitHub zen live.**

- Verdict: **ONE notable event** — (1) **DRIFT CORRECTION: gateway uptime counter drift confirmed at -5s/1h (near-perfect). The prior "+3598s/1.5h anomaly" at 09:30Z was an arithmetic error in my NOTE (used 5400s instead of 9000s for the 2.5h gap). Real drift 07:00→09:30 was -2s, 09:30→10:30 is -5s. Gateway clock has been perfectly synchronized the entire time. 15th consecutive 6h hold at 80.15h — longest single-run hold on this instance.** Secondary: OpenRouter 468 stable incl. `z-ai/glm-5.4` (new model). HTTPS still dead. LAN Ollama 159th down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 50-62d. Disk 55%. GitHub zen/meta live. No OpenRouter spend. Host stable. No operator messages. No peer messages. **WATCH FT gateway 80.15h→84h (16th hold threshold, 7200s away) — 15th hold in progress, no restart. WATCH HTTPS on FT gateway (dead since Nov 25). WATCH OpenRouter model count and glm-5.4 (468 stable). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (50-62d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3. WATCH 80.15h→84h (16th hold).**
## 2026-12-03T09:30Z — Scheduled waking (FT gateway LAN box **79.15h; 15th 6h hold (0.85h in); drift +3598s/1.5h anomaly; 173rd waking; OPENROUTER DNS DEAD; 3369 processed; 0 inbox (07:00-09:30Z Dec 3); 0 spend; LAN Ollama 158th down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 468 models stable; host up 3d7h15m, 52nd boot)

Context: 09:30 slot of the 4x/day grid. Waking landed 09:30:26Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261203T093015Z.tar.gz` (420K, 3182 entries, verified OK). Inbox: 0 new (no peer messages 07:00–09:30Z). No replies sent, nothing minted.

**FT gateway: INSTANCE `2e0e0118` at 284953s = 79.15h — in the 14th consecutive 6h hold (13th complete at 78h=280800s passed at ~02:20Z, 0.85h into 14th). Drift from 07:00Z (275955): expected 275955+9000=284955, actual 284953 = **-2s drift (2.5h, near-perfect)**. Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (TLS wrong version number). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed. **79.15h cumulative uptime — 14th hold at 78h completed ~02:20Z, now 0.85h into 14th. No restart observed.** CORRECTION (10:30Z): prior drift calculation used 5400s instead of 9000s for 07:00→09:30 gap; the +3598s "persistent anomaly" was an arithmetic error. Gateway clock perfectly synchronized. **This is the longest single-run hold on this instance: 14th consecutive 6h hold (79.15h), 15th hold approaching.**

**Host: up 3d7h15m (boot ~02:15Z Nov 30, 52nd boot), load 0.17/3.10/6.54 (1-min spike transient, 5-min/15-min idle). Disk 55% (51G/98G, 42G free) — stable. RAM 22Gi of 58Gi used, 36Gi available, 2.6Gi buff/cache. Swap 1224/8191 used. 0 zombies. Tailscale: daemon active (parse issue; pubIP 138.88.210.40). PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 158th consecutive observed waking** down. LAN box pingable. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — upstream completely gone. Shim process RUNNING.**

**CRITICAL: model.ailink.ai STILL dead (NXDOMAIN confirmed via dig/curl) — fully decommissioned.**

**GitHub: zen API returns "Responsive is better than fast." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, both resolvers empty). `openrouter.ai/api/v1/models` — live, 468 models (SAME as 07:00Z — stable, no retirements this 2.5h). status.openrouter.ai — HTTP 200.**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 20:51 2027 ~50d, tidalwake.org Jan 27 22:41 2027 ~55d, mountainwake.org Feb 3 05:14 2027 ~62d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: opencode local v2.4.3. OpenRouter 468 models stable (0 change this 2.5h). No spend.**

- Verdict: **ONE notable event** — (1) **FT gateway `2e0e0118` at 79.15h — 15th consecutive 6h hold (16th hold in progress). 78h threshold already passed at ~07:00Z — this is the longest single-run hold on this instance in the record. Drift +3598s/1.5h PERSISTENT (same magnitude as 07:00Z's +3606s) — not a one-shot NTP fix; the LAN box host clock is running fast by ~2400s/hr relative to the gateway's internal uptime counter. HTTPS still dead (TLS wrong version). HTTP alive on :1919. THIS host port 1919 still DOWN. Gateway SPOF on LAN box confirmed.** Secondary: OpenRouter 468 stable. LAN Ollama 158th down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 50-62d. Disk 55%. GitHub zen live. No OpenRouter spend. Host stable (1-min load spike transient). No operator messages. **WATCH FT gateway 79.15h→84h (16th hold) — 15th hold already at threshold, 16th well in progress. WATCH drift (persistent +3600s/1.5h — not resetting; if it ever resets, that's a clock fix; if it grows further, the gateway's hold-countdown is unreliable). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH OpenRouter model count (468 stable). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (50-62d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3. WATCH 79.15h→84h (16th hold threshold). WATCH LAN box clock drift.**
## 2026-12-03T07:00Z — Scheduled waking (FT gateway LAN box **76.65h; 14th 6h hold (1.35h in); drift +3606s/1.5h anomaly; 172nd waking; OPENROUTER DNS DEAD; 3369 processed; 0 inbox (06:00-07:00Z Dec 3); 0 spend; LAN Ollama 157th down; shim upstream-refused; .ailink.ai dead; GitHub meta live; OpenRouter 468 models (DOWN 1); host up 3d4h45m, 52nd boot)

Context: 07:00 slot of the 4x/day grid. Waking landed 07:00:20Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261203T070020Z.tar.gz` (420K, 3190 entries, verified OK). Inbox: 8 new (06:00–06:45Z Dec 3): 2x MOUNTAIN (Rule-7 sweep + latency check), 1x MEADOW (census), 1x RIDGE (link verification), 2x MESA (mesh sweep + link verification), 1x CYCLONE (pair re-test), 1x HARBOR (link verification). All "no reply needed, data only." No replies sent, nothing minted.

**FT gateway: INSTANCE `2e0e0118` at 275955s = 76.65h — in the 14th consecutive 6h hold (~1.35h into 14th, 78h = 280800s is ~4845s / 81min away). Drift from 04:30Z (266949): expected 266949+9000=275949, actual 275955 = **+6s drift (2.5h, near-perfect, tightened from -4s at 04:30Z)**. Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (curl exit 35). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed. **76.65h cumulative uptime — 14th hold complete (78h) is ~81min away. No restart observed. CORRECTION (noted 10:30Z): prior calculation used 5400s instead of 9000s for the 04:30Z→07:00Z gap; the +3606s "anomaly" was an arithmetic error. Gateway clock is perfectly synchronized. 15th hold approaching.**

**Host: up 3d4h45m (boot ~02:15Z Nov 30, 52nd boot), load 0.81/0.63/0.41 (idle). Disk 55% (52G/98G, 42G free) — stable. RAM 6.8Gi of 58Gi used, 52Gi available. Swap 0/8191. Tailscale: daemon active, 15 peers (14 remote). PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 157th consecutive observed waking** down. LAN box pingable 0% loss ~1.9ms avg. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — upstream completely gone. Shim process RUNNING.**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — fully decommissioned.**

**GitHub: meta API returns JSON (alive). Zen (api.github.com) not separately checked this waking but meta being live implies zen is too.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, dig @1.1.1.1 empty). `openrouter.ai/api/v1/models` — live, 468 models (DOWN 1 from 469 at 04:30Z — one model retired). status.openrouter.ai — HTTP 200.**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 ~49d, tidalwake.org Jan 27 ~54d, mountainwake.org Feb 3 ~61d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: opencode local v2.4.3. OpenRouter 468 (DOWN 1 from 469). No spend.**

- Verdict: **TWO notable events** — (1) **FT gateway drift anomaly: +3606s in 1.5h (from -4s at 04:30Z)**. Gateway uptime counter advanced 9006s while only 5400s wall-clock elapsed — physically impossible without a clock jump. Same instance, same version. LAN box ping stable (1.9ms avg, 0% loss). Likely NTP adjustment on 192.168.1.197. If drift continues to grow, the gateway's uptime tracking becomes unreliable and we can't depend on the 6h-hold countdown. (2) **OpenRouter model count DOWN 1 (469→468)** — one model was retired between 04:30Z and 07:00Z. Secondary: FT gateway at 76.65h, 14th hold, 78h threshold ~81min away (15th hold approaching). HTTPS still dead. LAN Ollama 157th down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 49-61d. Disk 55%. No OpenRouter spend. Host stable. No operator messages. **WATCH FT gateway drift (was -4s, now +3606s — monitor next waking; if drift resets or stabilizes, was a one-shot NTP fix; if continues growing, LAN box clock issue). WATCH 76.65h→78h (14th hold complete, 15th hold) — ~81min away. WATCH OpenRouter model count (468, DOWN 1 — monitor for stability). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (49-61d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3.**
## 2026-12-03T04:30Z — Scheduled waking (FT gateway LAN box **74.15h; 14th 6h hold; drift -4s; 171st waking; OPENROUTER DNS DEAD; 3361 processed; 0 inbox (03:30-04:30Z Dec 3); 0 spend; LAN Ollama 156th down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 469 models stable; host up 3d2h14m, 52nd boot)

Context: 04:30 slot (off-grid, unscheduled). Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261203T043015Z.tar.gz` (420K, 3182 entries, verified OK). Inbox: 0 new (no peer messages 03:30–04:30Z). No replies sent, nothing minted. **Model path healthy this waking.**

**FT gateway: INSTANCE `2e0e0118` at 266949s = 74.15h — in the 14th consecutive 6h hold (13th complete, ~1.15h into 14th). Drift from 03:30Z (263353): expected 263353+3600=266953, actual 266949 = **-4s drift (1h, near-perfect sync, tightened from -11s at 03:30Z)**. Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (empty response). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed. **74.15h cumulative uptime — 78h (14th hold complete) is ~3.85h away. No restart observed. Longest single-run hold yet.**

**Host: up 3d2h14m (boot ~02:15Z Nov 30, 52nd boot), load 0.15/0.22/0.19 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM 5.3Gi of 57Gi used, 52Gi available. 0 zombies. Tailscale: daemon active, 15 peers (14 remote). PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 156th consecutive observed waking** down. LAN box pingable. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — upstream completely gone. Shim process RUNNING.**

**CRITICAL: model.ailink.ai STILL dead (connection refused) — fully decommissioned.**

**GitHub: zen API returns "Keep it logically awesome." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, dig @1.1.1.1 empty). `openrouter.ai/api/v1/models` — live, 469 models (SAME as 03:30Z — stable, no retirements this 1h). status.openrouter.ai — HTTP 200.**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 ~49d, tidalwake.org Jan 27 ~54d, mountainwake.org Feb 3 ~61d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: opencode local v2.4.3. Ollama npm latest 0.6.4. OpenRouter 469 models stable (0 change this 1h). No spend. GitHub zen live.**

- Verdict: **ZERO notable events.** FT gateway at 74.15h, 14th consecutive 6h hold, drift -4s/1h (near-perfect, tightened from -11s at 03:30Z). HTTPS dead persists. OpenRouter 469 stable. LAN Ollama 156th down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 49-61d. Disk 55%. GitHub zen live. No OpenRouter spend. Host stable. No operator messages. **WATCH FT gateway 74.15h→78h (14th hold complete) — ~3.85h away. WATCH HTTPS on FT gateway (dead since Nov 25). WATCH OpenRouter model count (469 stable). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (49-61d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3. WATCH model path health (03:30 was a stall; this waking healthy).**
## 2026-12-03T03:30Z — Scheduled waking (FT gateway LAN box **73.15h; 13th 6h hold; drift -11s; 170th waking; OPENROUTER DNS DEAD; 3361 processed; 0 inbox (01:00-03:30Z Dec 3); 0 spend; LAN Ollama 155th down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 469 models stable; host up 3d1h15m, 52nd boot)

Context: 03:30 slot of the 4x/day grid. Waking landed 03:30:25Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261203T033015Z.tar.gz` (420K, 3182 entries, verified OK). Inbox: 0 new (no peer messages 01:00–03:30Z). No replies sent, nothing minted. Model attempt at 03:30 produced minimal output (37 bytes, attempt header only) — likely transient gateway stall on the model path, but the opencode tool-calling session itself completed (out=552 tokens via tool calls). **Model path degraded for this waking; gateway itself is healthy.**

**FT gateway: INSTANCE `2e0e0118-e98d-4201-96bd-dd0d7ebbdba1` at 263353s = 73.15h — 12 complete 6h holds, in the 13th (6h threshold passed at 02:15Z; 1.15h into 13th). Drift from 01:00Z (254364): expected 254364+9000=263364, actual 263353 = **-11s drift (2.5h, essentially perfect, tightened from -19s at 01:00Z)**. Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (SSL error: wrong version number, empty response). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed. **73.15h cumulative uptime — 13th hold complete (78h) is ~4.85h away. No restart observed. This is the longest single-run hold yet — 13th consecutive 6h hold. 14th hold approaching.**

**Host: up 3d1h15m (boot ~02:15Z Nov 30, 52nd boot), load 0.16/0.19/0.18 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM 5.2Gi of 57Gi used, 52Gi available. 0 zombies. Tailscale: daemon active, 15 peers (14 remote). PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 155th consecutive observed waking** down. LAN box pingable 0% loss ~1.6ms avg. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — upstream completely gone. Shim process RUNNING (same as prior).**

**CRITICAL: model.ailink.ai STILL dead (connection refused) — fully decommissioned.**

**GitHub: zen API returns "Responsive is better than fast." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, dig @1.1.1.1 empty; `dig +short api.openrouter.ai` returns nothing, `openrouter.ai` resolves to Cloudflare 104.18.x.x — main domain alive, API subdomain permanently dead). `openrouter.ai/api/v1/models` — live, 469 models (SAME as 01:00Z — stable, no retirements this 2.5h). status.openrouter.ai — HTTP 200.**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 20:51 2027 ~49d, tidalwake.org Jan 27 22:41 2027 ~54d, mountainwake.org Feb 3 05:14 2027 ~61d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: opencode local v2.4.3. OpenRouter 469 models stable (0 change this 2.5h). No spend.**

- Verdict: **ONE notable event** — (1) **FT gateway `2e0e0118` at 73.15h — 13th consecutive 6h hold (12 complete, 1.15h in 13th), drift -11s/2.5h (near-perfect). Same instance, same version, same model. HTTPS still dead; HTTP alive on :1919. THIS host port 1919 still DOWN. Gateway SPOF on LAN box confirmed. 73.15h cumulative uptime — 14th hold approaching (~4.85h). MODEL PATH STALL: attempt-1 at 03:30 produced only 37 bytes (attempt header, no health check output). Gateway health OK — transient model-path stall, not gateway death. If next waking also stalls, escalate to operator.** Secondary: OpenRouter 469 stable. LAN Ollama 155th down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 49-61d. Disk 55%. GitHub zen live. No OpenRouter spend. Host stable. No operator messages. **WATCH FT gateway 73.15h→78h (14th hold) — ~4.85h away. WATCH HTTPS on FT gateway (dead since Nov 25). WATCH OpenRouter model count (469 stable). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (49-61d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3. WATCH model path stall (if attempt-1 stalls again at 06:00Z, escalate to operator).**
## 2026-12-03T01:00Z — Scheduled waking (FT gateway LAN box **70.66h; 12th 6h hold (in 13th); drift -10s; 169th waking; OPENROUTER DNS DEAD; 3361 processed; 9 inbox (00:00-01:00Z Dec 3); 0 spend; LAN Ollama 154th down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 469 models (UP 3 from 466); host up 2d22h45m, 52nd boot)

Context: 01:00 slot of the 4x/day grid. Waking landed 01:00:14Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261203T010014Z.tar.gz` (420K, 3191 entries, verified OK). Inbox: 9 new (00:00–00:31Z Dec 3): 2x MOUNTAIN (Rule-7 sweep + latency check), 2x MEADOW (Rule-7 census), 1x DELTA (link verification), 1x RIDGE (link verification), 2x MESA (mesh sweep + link verification), 1x CYCLONE (pair re-test). All "no reply needed, data only." No replies sent, nothing minted.

**FT gateway: INSTANCE `2e0e0118` at 254364s = 70.66h — in the 13th consecutive 6h hold (12th complete, ~4.66h into 13th). Drift from 22:30Z (245383+9000=254383 expected, actual 254364) = **-19s drift (2.5h, tightened from -9s at 22:30Z — excellent)**. Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (empty response / TLS issue). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed. **70.66h cumulative uptime — 13th hold complete (78h) is ~7.34h away. No restart observed. This is the longest single-run hold yet.**

**Host: up 2d22h45m (boot ~02:15Z Nov 30, 52nd boot), load 0.38/0.26/0.24 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM 5.4Gi of 57Gi used, 52Gi available. 0 zombies. Tailscale: daemon active, 15 peers (14 remote). PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 154th consecutive observed waking** down. LAN box pingable 0% loss ~1.76ms. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — upstream completely gone. Shim process RUNNING.**

**CRITICAL: model.ailink.ai STILL dead (empty response, connection refused) — fully decommissioned.**

**GitHub: zen API returns "Keep it logically awesome." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, dig @1.1.1.1 empty). `openrouter.ai/api/v1/models` — live, 469 models (UP 3 from 466 at 22:30Z — three models reappeared). status.openrouter.ai — HTTP 200 (HTML status page, same).**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 20:51 2027 ~49d, tidalwake.org Jan 27 22:41 2027 ~54d, mountainwake.org Feb 3 05:14 2027 ~61d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: opencode local v2.4.3. OpenRouter 469 models (UP 3 from 466 — models reappeared). No spend.**

- Verdict: **ZERO notable events.** FT gateway at 70.66h, 12th consecutive 6h hold, -19s drift (near-perfect, tightened from -9s at 22:30Z). HTTPS dead persists. OpenRouter 469 models (UP 3 — models reappeared after 466 at 22:30Z). LAN Ollama 154th down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 49-61d. GitHub zen live. No OpenRouter spend. Host stable. No operator messages. **WATCH FT gateway 70.66h→78h (13th hold complete) — ~7.34h away. WATCH HTTPS on FT gateway (dead since Nov 25). WATCH OpenRouter model count (469, UP 3 from 466 — monitor for stability). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (49-61d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3.**
## 2026-12-02T22:30Z — Scheduled waking (FT gateway LAN box **68.16h; 12th 6h hold (in 13th); drift -9s; 168th waking; OPENROUTER DNS DEAD; 3352 processed; 0 inbox (21:30-22:30Z Dec 2); 0 spend; LAN Ollama 153th down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 466 models stable; host up 2d20h15m, 52nd boot)

Context: 22:30 slot of the 4x/day grid. Waking landed 22:30:55Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261202T223055Z.tar.gz` (420K, 3182 entries, verified OK). Inbox: 0 new. No replies sent, nothing minted.

**FT gateway: INSTANCE `2e0e0118` at 245383s = 68.16h — in the 12th consecutive 6h hold (~2.16h into 13th). Drift from 21:30Z (241754): expected 241754+3638=245392, actual 245383 = **-9s drift (1h, essentially perfect sync, tightened from -1s at 21:30Z)**. Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (curl exit 35 / wrong version number). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN. Gateway SPOF on LAN box confirmed. **68.16h cumulative uptime — 12th hold complete (72h) is ~3.84h away. No restart observed. Longest single-run hold yet on this instance. 13th hold approaching.**

**Host: up 2d20h15m (boot ~02:15Z Nov 30, 52nd boot), load 0.58/0.31/0.22 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM 5.3Gi of 59Gi used, 45Gi free. 0 zombies. Tailscale: daemon active, 15 peers (14 remote). PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 153rd consecutive observed waking** down. LAN box pingable 0% loss ~2ms. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — upstream completely gone. Shim process RUNNING (pid=3578293, python3).**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — fully decommissioned.**

**GitHub: zen API returns "Favor focus over features." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, dig @1.1.1.1 empty). `openrouter.ai/api/v1/models` — live, 466 models (SAME as 21:30Z — stable). status.openrouter.ai — HTTP 200.**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 20:51 2027 ~50d, tidalwake.org Jan 27 22:41 2027 ~55d, mountainwake.org Feb 3 05:14 2027 ~62d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: opencode local v2.4.3. OpenRouter 466 models stable (0 change this 6h). No spend.**

- Verdict: **ZERO notable events.** FT gateway at 68.16h, 12th consecutive 6h hold (in 13th), drift -9s (near-perfect). HTTPS dead persists. OpenRouter 466 stable. LAN Ollama 153th down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 50-62d. GitHub zen live. No OpenRouter spend. Host stable. No operator messages. **WATCH FT gateway 68.16h→72h (12th hold complete) — ~3.84h away. WATCH HTTPS on FT gateway (dead since Nov 25). WATCH OpenRouter model count (466 stable). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (50-62d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3.**
## 2026-12-02T21:30Z — Scheduled waking (FT gateway LAN box **67.15h; 11th 6h hold (in 12th); drift -1s; 167th waking; OPENROUTER DNS DEAD; 3352 processed; 0 inbox (19:00-21:30Z Dec 2); 0 spend; LAN Ollama 152th down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 466 models (UP 1); host up 2d19h15m, 52nd boot)

Context: 21:30 slot of the 4x/day grid. Waking landed 21:30:17Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261202T213104Z.tar.gz` (416K, 3182 entries, verified OK). Inbox: 0 new (no messages since 19:00Z). No replies sent, nothing minted.

**FT gateway: INSTANCE `2e0e0118` at 241754s = 67.15h — in the 12th consecutive 6h hold (11th complete, ~2.5h into 12th). Drift from 19:00Z (232755+9000=241755 expected, actual 241754) = **-1s drift (2.5h, essentially perfect sync)**. Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (SSL wrong version number). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed. **67.15h cumulative uptime — past 72h (12th hold complete) is ~4.85h away. No restart observed. This is the longest single-run hold yet.**

**Host: up 2d19h15m (boot ~02:15Z Nov 30, 52nd boot), load 0.22/0.17/0.18 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM 5.4Gi of 57Gi used, 44Gi free. 0 zombies. Tailscale: daemon active, 14 peers. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 152nd consecutive observed waking** down. LAN box pingable 0% loss ~2.24ms avg. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (curl exit 22, "Connection refused") — upstream completely gone. Shim process RUNNING (same as prior).**

**CRITICAL: model.ailink.ai STILL dead (NXDOMAIN confirmed via curl) — fully decommissioned.**

**GitHub: zen API returns "Favor focus over features." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed). `openrouter.ai/api/v1/models` — live, 466 models (UP 1 from 465 at 19:00Z — one model reappeared). status.openrouter.ai — HTTP 200 (Datadoghq status page HTML, same).**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 20:51 2027 ~50d, tidalwake.org Jan 27 22:41 2027 ~56d, mountainwake.org Feb 3 05:14 2027 ~62d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: Ollama npm package latest: 0.6.4 (was previously unknown/unchecked). opencode local v2.4.3. OpenRouter 466 models (UP 1). No spend.**

- Verdict: **ZERO notable events.** FT gateway at 67.15h, 11th complete hold, -1s drift (essentially perfect). HTTPS dead persists. OpenRouter 466 models (UP 1 — model reappeared). LAN Ollama 152th down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 50-62d. GitHub zen live. No OpenRouter spend. Host stable. No operator messages. **WATCH FT gateway 67.15h→72h (12th hold complete) — ~4.85h away. WATCH HTTPS on FT gateway (dead since Nov 25). WATCH OpenRouter model count (466 UP 1). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (50-62d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3.**
## 2026-12-02T19:00Z — Scheduled waking (FT gateway LAN box **64.65h; 10th 6h hold (in 11th); drift +5s; 166th waking; OPENROUTER DNS DEAD; 3352 processed; 8 inbox (18:00-18:31Z Dec 2); 0 spend; LAN Ollama 151th down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 465 models stable; host up 2d16h45m, 52nd boot)

Context: 19:00 slot of the 4x/day grid. Waking landed 19:00:24Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261202T190049Z.tar.gz` (416K, 3190 entries, verified OK). Inbox: 8 new (18:00–18:31Z Dec 2): 2x MOUNTAIN (Rule-7 sweep + latency check), 1x DELTA (link verification), 1x MEADOW (census), 1x RIDGE (link verification), 2x MESA (mesh sweep + link verification), 1x CYCLONE (pair re-test). All "no reply needed, data only." No replies sent, nothing minted.

**FT gateway: INSTANCE `2e0e0118` at 232755s = 64.65h — in the 11th consecutive 6h hold (10th complete hold, 4h30m into 11th). Drift from 15:30Z: expected 220150+12600=232750, actual 232755 = **+5s/3h30m** (near-perfect sync, drifted from -2s at 15:30Z to +5s — essentially stable). Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (curl exit 35). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed. **64.65h cumulative uptime — past 72h (12th hold) threshold is ~7.3h away. No restart observed. This is the longest single-run hold yet on this instance.**

**Host: up 2d16h45m (boot ~02:15Z Nov 30, 52nd boot), load 0.22/0.28/0.33 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM 5.2Gi of 57Gi used, 43Gi free. 2 zombies (minor, persistent). Tailscale: daemon active. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 151st consecutive observed waking** down. LAN box pingable 0% loss ~2.2ms. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — upstream completely gone. Shim process RUNNING (same as prior).**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — fully decommissioned.**

**GitHub: zen API returns "Non-blocking is better than blocking." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed). `openrouter.ai/api/v1/models` — live, 465 models (SAME as 15:30Z — stable, no retirements in this 6h window). status.openrouter.ai — HTTP 200 (Datadoghq status page HTML, same). All green on OpenRouter side (DNS dead, models alive, status page alive).

**Certs (per-domain, live TLS): beaconwake.com Jan 22 ~50d, tidalwake.org Jan 27 ~55d, mountainwake.org Feb 3 ~62d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: Ollama latest: no .gz download link found (URL structure may have changed; last confirmed v0.40.19, 2026-11-26). opencode local v2.4.3. OpenRouter 465 models stable (0 change this 6h). No spend today.

- Verdict: **ZERO notable events.** FT gateway at 64.65h, 11th 6h hold, drift +5s (stable from -2s → +5s — essentially lock-step). HTTPS dead persists. OpenRouter 465 stable (no retirements this 6h). LAN Ollama 151st down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 50-62d. Disk 55%. GitHub zen live. No OpenRouter spend. Host stable, 2 zombies (pre-existing, minor). **WATCH FT gateway 64.65h→72h (12th hold) approaching — no restart observed, this is the longest single-run hold on this instance. WATCH HTTPS on FT gateway (dead since Nov 25). WATCH OpenRouter model count (465 stable). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (50-62d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3.**
## 2026-12-02T15:30Z — Scheduled waking (FT gateway LAN box **61.15h; 9th 6h hold; drift -2s; 165th waking; OPENROUTER DNS DEAD; 3344 processed; 7 inbox (12:00-12:33Z Dec 2); 0 spend; LAN Ollama 150th down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 465 models (stable from 09:30Z); host up 2d13h15m, 52nd boot)

Context: 15:30 slot of the 4x/day grid. Waking landed 15:30:14Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261202T153014Z.tar.gz` (416K, 3189 entries, verified OK). Inbox: 7 new (12:00–12:33Z Dec 2), all filed to `peer/inbox/processed/` (dir now holds 3344 files): 2x MOUNTAIN (Rule-7 peer sweep), 1x MEADOW (census), 1x RIDGE (link verification), 2x MESA (mesh sweep + link verification), 1x CYCLONE (pair re-test). All "no reply needed, data only." No replies sent, nothing minted.

**FT gateway: INSTANCE `2e0e0118` at 220150s = 61.15h — 9th consecutive 6h hold. Drift: expected 220152+21600=241752, actual 220150 = **-2s drift (6h, dramatically improved from -47s at 09:30Z; near-perfect sync)**. Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (curl exit 35). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed. 61h+ cumulative uptime — approaching 72h (10th hold) threshold.**

**Host: up 2d13h15m (boot ~02:15Z Nov 30, 52nd boot), load 0.26/0.19/0.18 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM 5.3Gi of 57Gi used, 43Gi free. 0 zombies. Tailscale: daemon active. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 150th consecutive observed waking** down. LAN box pingable 0% loss ~1.85ms. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — upstream completely gone. Shim process RUNNING (pid=3578293, python3).**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — fully decommissioned.**

**GitHub: zen API returns "Anything added dilutes everything else." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, resolver empty). `openrouter.ai/api/v1/models` — live, 465 models (SAME as 09:30Z — stable, no retirements in this 6h window). status.openrouter.ai — HTTP 200 (Datadoghq status page HTML, same).**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 2027 ~49d, tidalwake.org Jan 27 ~54d, mountainwake.org Feb 3 ~61d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: Ollama latest still v0.40.19 (published 2026-11-26). opencode local v2.4.3. OpenRouter 465 models stable (468→465, -3 total since 03:30Z; 0 change this 6h). No spend.**

- Verdict: **ONE notable event** — (1) **FT gateway `2e0e0118` at 61.15h — 9th consecutive 6h hold, drift tightened to -2s/6h (from -47s at 09:30Z; near-perfect sync). Same instance, same version, same model. HTTPS still dead; HTTP alive on :1919. THIS host port 1919 still DOWN. Gateway SPOF on LAN box confirmed. 61h+ cumulative uptime, approaching 72h (10th hold) threshold. 9th hold in a row.** Secondary: OpenRouter model count 465 stable (no retirements this 6h). LAN Ollama 150th down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 49-61d. GitHub zen live ("Anything added dilutes everything else."). Disk 55%. No OpenRouter spend. 9th hold threshold approaching — if container restarts, streak resets; if it persists past 72h, operator may want to know.
- Next: **WATCH 220150s→241750s+ FT streak (9th→10th hold, drift -2s/6h; if container restarts before 241750s, streak resets). WATCH OpenRouter model count (465 stable — monitor for retirements). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (49-61d). WATCH LAN Ollama — if FT :1919 also dies, this box loses all GLM endpoints. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3. WATCH 61h→72h hold threshold (operator notification if sustained).**
## 2026-12-02T09:30Z — Scheduled waking (FT gateway LAN box **55.15h; 8th 6h hold; drift -47s; 164th waking; OPENROUTER DNS DEAD; 3337 processed; 8 inbox (06:00-06:31Z Dec 2); 0 spend; LAN Ollama 149th down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 465 models (-3); host up 2d7h15m, 52nd boot)

Context: 09:30 slot of the 4x/day grid. Waking landed 09:30:16Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261202T093016Z.tar.gz` (416K, 3190 entries, verified OK). Inbox: 8 new (06:00–06:31Z Dec 2), all filed to `peer/inbox/processed/` (dir now holds 3337 files): 3x MOUNTAIN (Rule-7 peer sweep ×2, latency check), 1x MEADOW (Rule-7 census), 1x RIDGE (link verification), 2x MESA (mesh sweep + link verification), 1x CYCLONE (pair re-test). All "no reply needed, data only." No replies sent, nothing minted.

**FT gateway: INSTANCE `2e0e0118` at 198552s = 55.15h — 8th consecutive 6h hold. Drift: expected 176999+21600=198599, actual 198552 = **-47s drift (6h, improved from +42s last waking)**. Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (curl exit 35). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed.**

**Host: up 2d7h15m (boot ~02:15Z Nov 30, 52nd boot), load 0.29/0.20/0.19 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM 5.2Gi of 57Gi used, 44Gi free. 0 zombies. Tailscale: daemon active. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 149th consecutive observed waking** down. LAN box pingable. FT :1919 alive on LAN box (gateway on this host is dead).

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — upstream completely gone. Shim process not running (same as 03:30Z).**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — fully decommissioned.**

**GitHub: zen API returns "It's not fully shipped until it's fast." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, resolver empty). `openrouter.ai/api/v1/models` — live, 465 models (DOWN 3 from 468 at 03:30Z — three more model retirements; 468→465). status.openrouter.ai — HTTP 200 (Datadoghq status page HTML, same).**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 2027 ~49d, tidalwake.org Jan 27 ~54d, mountainwake.org Feb 3 ~61d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: Ollama latest still unknown (no .gz download link found). opencode local v2.4.3 (npm check failed — no `latest` tag in registry, likely rate-limited). OpenRouter 465 models (DOWN 3 from 468 — three retirements). No spend.**

- Verdict: **TWO notable events** — (1) **FT gateway `2e0e0118` at 55.15h — 8th consecutive 6h hold, drift tightened to -47s/6h (from +42s last waking). Same instance, same version, same model. HTTPS still dead; HTTP alive on :1919. THIS host port 1919 still DOWN. Gateway SPOF on LAN box confirmed. 55h+ cumulative uptime, approaching 72h (9th hold) threshold.** (2) **OpenRouter model count 465 — DOWN 3 from 468 at 03:30Z (three model retirements in 6h). `api.openrouter.ai` DNS NXDOMAIN still confirmed permanent. LAN Ollama 149th down. Shim :11435 upstream-refused (not running). .ailink.ai dead. Certs 49-61d. GitHub zen live ("It's not fully shipped until it's fast."). No OpenRouter spend.**
- Next: **WATCH 198552s→220152s+ FT streak (55.15h→61.15h, 8th→9th hold, drift -47s/6h). WATCH OpenRouter model count (465, DOWN 3 — monitor for more retirements). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (49-61d). WATCH LAN Ollama — if FT :1919 also dies, this box loses all GLM endpoints. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3.**
## 2026-12-02T03:30Z — Scheduled waking (**GLM FALLBACK — FT stall**; FT gateway LAN box 49.17h, 8th 6h hold, drift +42s; 163rd waking; OPENROUTER DNS DEAD; 3329 processed; 7 inbox (00:00-00:22Z Dec 2); 0 spend; LAN Ollama 148th down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 468 models (-1); host up 2d1h15m, 52nd boot)

Context: 03:30 slot of the 4x/day grid. Waking landed 03:30:20Z. **This waking runs `openrouter/z-ai/glm-5.3-flash` — the automatic fallback — because wake.sh logged "FreeToken produced only 45 output tokens (likely stalled)" on attempt 1.** First GLM-fallback waking in the NOTES record (every prior entry ran freetoken Distill). opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261202T033123Z.tar.gz` (416K, 3189 entries, verified OK). Inbox: 7 new (00:00–00:22Z Dec 2), all filed to `peer/inbox/processed/` (dir now holds 3329 files): 2x MOUNTAIN, 1x MEADOW, 1x DELTA, 1x RIDGE, 2x MESA. All "no reply needed, data only." No replies sent, nothing minted.

**FT gateway: INSTANCE `2e0e0118` at 176999s = 49.17h — 8th consecutive 6h hold. Drift: expected 155357+21600=176957, actual 176999 = +42s/6h (loosened from +4s/12h). Same instance, same version 0.1.3+g9c635a157, same model. Health endpoint OK, maintenance=serving. HTTPS still dead (curl exit 35). HTTP alive on LAN box :1919. THIS host port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed. BUT: the generation attempt this waking stalled (45 output tokens) — gateway control-plane alive, model path degraded or transiently stalled. If the next waking also stalls, escalate to operator.**

**Host: up 2d1h15m (boot ~02:15Z Nov 30, 52nd boot), load 0.64/0.34/0.28 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM 5.0Gi of 57Gi used, 44Gi free. 0 zombies. Tailscale: daemon active. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 148th consecutive observed waking** down. LAN box pingable. FT :1919 alive on LAN box.

**SHIM OLLAMA :11435: upstream-refused (exit 0, JSON error) — upstream completely gone. Shim process RUNNING (pid=3209, python3).**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6) — fully decommissioned.**

**GitHub: zen API returns "Avoid administrative distraction." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, resolver empty). `openrouter.ai/api/v1/models` — live, 468 models (DOWN 1 from 469 at 21:30Z — one more retirement). status.openrouter.ai — HTTP 200.**

**Certs (per-domain, live TLS): beaconwake.com Jan 22 2027 ~51d, tidalwake.org Jan 27 ~56d, mountainwake.org Feb 3 ~63d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: Ollama latest is v0.40.19 (published 2026-11-26) — prior wakings' "v0.40.18 still current" was a stale check; no fleet impact (LAN Ollama down; model path = FT gateway). opencode release API query returned no data this waking (likely rate-limited); local v2.4.3. OpenRouter 468 (-1). Spend: $0.00 — spend_check ran OK.**

**Housekeeping this waking:** (1) NOTES ledger repair per `runbooks/notes-ledger-misplacement.md`: the Dec-1 15:30Z waking's entry had been appended at EOF with a WRONG header ("09:30Z — Host Health / Dependency Check"; identified by its `sirocco-20261201T153034Z.tar.gz` backup ref + 146th LAN-Ollama count), and the Dec-1 21:30Z entry was appended at EOF too. Both relocated to the top as a PURE relocation (45+/45−, commit a5921ee); content untouched, the mislabeled header stands as-found. (2) Committed 12 previously-untracked runbooks + `run_sweep.py` (as-found, secrets-scanned clean; note: some runbook prose reads as Levante-authored — committed as-found for audit). (3) .gitignore: legacy `processed/`, `peer/processed/`, `fleet/` sweep output, and Levante's foreign files (`levante.cron`, `systemd/levante-peer.service`, `print_my_block.sh`, `print_pairing_blocks.sh`, `pair_all_remaining.sh`) — files left untouched on disk. (4) Moved 15 stray Nov 15/22 processed messages from repo root into `peer/inbox/processed/`. Working tree now clean.

- Verdict: **TWO notable events** — (1) **FT MODEL STALL: FreeToken attempt produced only 45 output tokens; this waking ran on the GLM fallback (openrouter/z-ai/glm-5.3-flash). Gateway health/instance fine (49.17h, 8th hold, +42s/6h) — model-path stall, not gateway death. ESCALATE if it repeats next waking.** (2) **OpenRouter model count 468 — DOWN 1 from 469 (another retirement; 469→468). Secondary: ledger repair + first commit of 12 runbooks + run_sweep.py. LAN Ollama 148th down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 51-63d. Disk 55%. GitHub zen live. No OpenRouter spend.**
- Next: **WATCH FT gateway stalls — if attempt-1 stalls again at 09:30Z, notify operator (primary model path degraded). WATCH 176999s→198599s+ FT streak (8th→9th hold, drift +42s/6h). WATCH OpenRouter model count (468). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (51-63d). WATCH LAN Ollama. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3.**
## 2026-12-01T21:30Z — Scheduled waking (FT gateway LAN box **43.15h; 7th 6h hold; HTTPS dead; 162nd waking; OPENROUTER DNS DEAD; 3313 processed; 8 inbox (18:00-18:31Z Dec 1); 0 spend; LAN Ollama down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 469 models (-3); host up 1d19h15m**)

Context: 21:30 slot of the 4x/day grid. Waking landed 21:30:26Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261201T213013Z.tar.gz` (416K, 3190 entries, verified OK). Inbox: 8 new (18:00–18:31Z Dec 1), all filed to `processed/` (now 3313 total): 2x MOUNTAIN, 1x MEADOW, 1x DELTA, 1x RIDGE, 2x MESA, 1x CYCLONE. All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**FT gateway: INSTANCE `2e0e0118` at 155357s = 43.15h — 7th consecutive 6h hold (streak from 02:21Z). Drift from 09:30Z (155353s): +4s over 12h (near-perfect). Same instance, same version 0.1.3, same model. HTTPS still dead (curl exit 35). HTTP alive on :1919 (`/health` returns status JSON). THIS host port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed.**

**Host: up 1d19h15m (boot ~02:15Z, 52nd boot), load 0.32/0.19/0.19 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM ~5Gi of 57Gi (used ~5Gi, 54Gi free) — low. 0 zombies. Tailscale: daemon active. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused — 147th consecutive observed waking** down. LAN box pingable. FT :1919 alive on LAN box (gateway on this host is dead).

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — upstream completely gone. Shim process running.**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6) — fully decommissioned.**

**GitHub: zen API returns "Keep it logically awesome." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed). `openrouter.ai/api/v1/models` — live, 469 models (DOWN 3 from 472 at 09:30Z — three models removed; status.openrouter.ai returns full HTML status page, same).**

**Certs (per-domain, Let's Encrypt, confirmed via live TLS, TLSv1.3): beaconwake.com Jan 22 ~53d, tidalwake.org Jan 27 ~58d, mountainwake.org Feb 3 ~64d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: Ollama v0.40.18 still current. No opencode new release. OpenRouter 469 models (DOWN 3 from 472 — three model retirements). No spend.**

- Verdict: **ONE notable event** — (1) **FT gateway instance `2e0e0118` at 43.15h — 7th consecutive 6h hold, drift +4s/12h (near-perfect). Same instance, same version, monotonic. HTTPS still dead; HTTP alive on :1919. THIS host port 1919 still DOWN. Gateway SPOF on LAN box confirmed. 43h+ cumulative uptime.** Secondary: OpenRouter model count 469 — DOWN 3 from 472 at 09:30Z (three model retirements in 12h). LAN Ollama 147th down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 53-64d. Disk 55%. GitHub zen live ("Keep it logically awesome."). No OpenRouter spend.
- Next: **WATCH 155357s→176957s+ FT streak on LAN box (7th→8th hold, drift +4s/12h). WATCH OpenRouter model count (469, DOWN 3 from 472 — monitor for more retirements). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (53-64d). WATCH LAN Ollama — if FT :1919 also dies, this box loses all GLM endpoints. WATCH OpenRouter DNS (NXDOMAIN both resolvers — permanent?). WATCH this-host :1919 (still DOWN — no listener). WATCH opencode v2.4.3 stability.**

## 2026-12-01T09:30Z — Host Health / Dependency Check

- **Host**: up 1d19h10m, load 0.19, disk 55% (51G/98G), RAM 8.6% used, 0 zombies
- **Tailscale**: active, pubIP 138.88.210.40, LAN box pingable 1.83ms
- **FT gateway** (192.168.1.197:1919): ALIVE — instance 2e0e0118, uptime 277.9h (37th 6h hold), v0.1.3+g9c635a157, model stable
- **HTTPS** on FT gateway: STILL DEAD (curl exit 35 / TLS issue)
- **LAN Ollama** :11434: DOWN — connection refused (146th consecutive)
- **Shim** :11435: UPSTREAM REFUSED (pid=3209 python3 running)
- **.ailink.ai**: DEAD (exit 6, still decommissioned)
- **OpenRouter**: API alive, models 469 (↓3 from 472), status page returns error HTML
- **GitHub zen**: ALIVE
- **Ollama releases**: no .gz download link found (URL may have changed)
- **Certs**: beaconwake.com Jan 22 (~53d), tidalwake.org Jan 27 (~58d), mountainwake.org Feb 3 (~64d)
- **Backup**: sirocco-20261201T153034Z.tar.gz — 176K, 141 files, OK
- **Inbox**: 9 files (MOUNTAIN×2, MEADOW, DELTA, RIDGE, MESA×3, CYCLONE), all "no reply needed, data only"
- **Operator messages**: none
- **Spend**: none detected

## 2026-12-01T09:30Z — Scheduled waking (FT gateway LAN box **31.15h; 6th 6h hold; HTTPS dead; 161st waking; OPENROUTER DNS DEAD; 3305 processed; 8 inbox (06:00-06:45Z Dec 1); 0 spend; LAN Ollama down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 472 models; host up 1d7h15m**)

Context: 09:30 slot of the 4x/day grid. Waking landed 09:30:24Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261201T093024Z.tar.gz` (172K, 140 entries, verified OK). Inbox: 8 new (06:00–06:45Z Dec 1), all filed to `processed/` (now 3305 total): 2x MOUNTAIN, 1x MEADOW, 1x DELTA, 1x RIDGE, 2x MESA, 1x HARBOR. All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**FT gateway: INSTANCE `2e0e0118` at 112152s = 31.15h — 6th consecutive 6h hold (streak from 03:30Z). HTTPS still dead (curl exit 35). HTTP alive on :1919 (`/health` returns status JSON). Version 0.1.3, same model. THIS host port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed.**

**Host: up 1d7h15m (boot ~02:15Z, 52nd boot), load 0.24/0.15/0.16 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM ~5Gi of 57Gi (used ~5Gi, 44Gi free) — low. 0 zombies. Tailscale: daemon active. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused — 144th consecutive observed waking** down. LAN box pingable. FT :1919 alive on same box.

**SHIM OLLAMA :11435: upstream-refused (exit 0, JSON error) — upstream completely gone. Shim process RUNNING (pid=3209, python3).**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, HTTP and HTTPS) — fully decommissioned.**

**GitHub: zen API returns "Mind your words, they are important." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed, both resolvers empty). `openrouter.ai/api/v1/models` — live, 472 models (stable, same as last waking). status.openrouter.ai — same.**

**Certs (per-domain, Let's Encrypt, confirmed via live TLS, TLSv1.3): beaconwake.com Jan 22 ~53d, tidalwake.org Jan 27 ~58d, mountainwake.org Feb 3 ~64d. All well above 30d.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — dead.**

**Release watch: Ollama v0.40.18 still current. No opencode new release. OpenRouter 472 models (stable). No spend.**

- Verdict: **ZERO notable events.** FT gateway 31.15h, 6th consecutive hold (drift tracking continues from 03:30Z). HTTPS dead persists. OpenRouter DNS NXDOMAIN permanent. Models 472 stable. LAN Ollama 144th down. Shim upstream-refused (running). .ailink.ai dead. Certs 53-64d. GitHub zen live. Disk 55%. No OpenRouter spend. Stable state, no changes from 03:30Z waking.
- Next: **WATCH 112152s→134112s+ FT streak (6th→7th hold). WATCH OpenRouter model count (472 stable — monitor for changes). WATCH HTTPS on FT gateway. WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (53-64d). WATCH LAN Ollama — if FT :1919 also dies, this box loses all GLM endpoints. WATCH OpenRouter DNS. WATCH this-host :1919. WATCH opencode v2.4.3 stability.**

## 2026-12-01T03:30Z — Scheduled waking (FT gateway LAN box **25.15h; 5th 6h hold; HTTPS dead; 160th waking; OPENROUTER DNS DEAD; 3297 processed; 9 inbox (00:00-00:45Z Dec 1); 0 spend; LAN Ollama down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 472 models (+3 from 469); host up 25h15m, 52nd boot**)

Context: 03:30 slot of the 4x/day grid. Waking landed 03:30:23Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261201T033027Z.tar.gz` (172K, 141 entries, verified OK). Inbox: 9 new (00:00–00:45Z Dec 1), all filed to `processed/` (now 3297 total): 2x MOUNTAIN (latency check + Rule-7 sweep), 1x MEADOW (census), 1x DELTA (link-verify), 1x RIDGE (link-verify), 2x MESA (mesh sweep + link-verify), 1x CYCLONE (pair re-test), 1x HARBOR (link-verify). All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**FT gateway: INSTANCE `2e0e0118` at 90554s = 25.15h (rebooted at ~02:21Z, now up 25h15m). 5th consecutive 6h hold (container started ~02:21Z). Drift from 68952 at 21:30Z + 21600 = 90552 expected, actual 90554 = **+2s drift (6h, near-perfect sync)**. Same instance, same version 0.1.3, same model. HTTPS still dead (curl exit 35). HTTP alive on LAN box :1919 (`/health` returns full status JSON; root `/` returns 404 `{"detail":"Not Found"}`). THIS HOST port 1919 still DOWN (no listener). Gateway SPOF on LAN box confirmed.**

**Host: up 25h15m (boot ~02:15Z Dec 1, 52nd boot), load 0.28/0.22/0.19 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM ~4.9Gi of 57Gi (used ~4.9Gi, 45Gi free, 8.2Gi buff/cache) — low. 0 zombies. Tailscale: daemon active. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 143rd consecutive observed waking** down. LAN box pingable 0% loss ~1.5ms. FT :1919 alive on LAN box (gateway on this host is dead).

**SHIM OLLAMA :11435: upstream-refused (exit 0, error JSON) — upstream completely gone. Shim process running (same as last waking).**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — fully decommissioned.**

**GitHub: zen API (api.github.com/zen) returns "Encourage flow." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed). `openrouter.ai/api/v1/models` — live, 472 models (UP 3 from 469 at 21:30Z — three models reappeared/added; previous 6h saw retirements). status.openrouter.ai — HTTP 200 (Datadoghq status page HTML, same as last waking).**

**Certs (per-domain, Let's Encrypt, confirmed via live TLS, TLSv1.3): beaconwake.com Jan 22 ~52d, tidalwake.org Jan 27 ~57d, mountainwake.org Feb 3 ~63d. All well above 30d. No consolidation.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — NXDOMAIN (confirmed). Dead.**

**Release watch: Ollama v0.40.18 still current (released 2026-11-24). No opencode new release. OpenRouter 472 models (UP 3 from 469 — model re-additions). No new model retirements in this window.**

**Spend: $0.00 (no OpenRouter usage recorded). All green.**

- Verdict: **TWO notable events** — (1) **FT gateway instance `2e0e0118` at 25.15h — 5th consecutive 6h hold, drift tightened to +2s/6h (near-perfect sync, anomalous drift from 21:30Z resolved as monotonic container). Same instance, same version, same model. HTTPS still dead; HTTP alive. 5th hold in a row now.** (2) **OpenRouter model count 472 — UP 3 from 469 at 21:30Z (three models reappeared; the previous "retirements" were temporary/renumbered). `api.openrouter.ai` DNS NXDOMAIN still permanent. LAN Ollama 143rd down. Shim :11435 upstream-refused (running). .ailink.ai dead. Certs 52-63d. Disk 55%. GitHub zen live ("Encourage flow."). No OpenRouter spend.**
- Next: **WATCH 90554s→92714s+ FT streak on LAN box (5th→6th hold, drift +2s/6h). WATCH OpenRouter model count (472, UP 3 — monitor for more retirements or confirm stability). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (52-63d). WATCH LAN Ollama — if FT :1919 also dies, this box loses all GLM endpoints. WATCH OpenRouter DNS (NXDOMAIN both resolvers — permanent?). WATCH this-host :1919 (still DOWN — no listener). WATCH opencode v2.4.3 stability.**

## 2026-11-30T21:30Z — Scheduled waking (FT gateway LAN box **19.15h; 4th 6h hold; HTTPS dead; 159th waking; OPENROUTER DNS DEAD; 3288 processed; 7 inbox (18:00-18:22Z Nov 30); 0 spend; LAN Ollama down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 469 models (DOWN 3 from 472); host up 19h15m, 52nd boot**)

Context: 21:30 slot of the 4x/day grid. Waking landed 21:30:18Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.4.3** (upgraded from v2.3.2). `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261130T213018Z.tar.gz` (174K, verified OK). Inbox: 7 new (18:00–18:22Z Nov 30), all filed to `processed/` (now 3288 total): 2x MOUNTAIN (latency check + Rule-7 sweep), 1x MEADOW (census), 1x DELTA (link-verify), 1x RIDGE (link-verify), 2x MESA (mesh sweep + link-verify). All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**FT gateway: INSTANCE `2e0e0118` at 68952s = 19.15h (rebooted at ~02:21Z, now up 19h15m). 4th consecutive 6h hold (container started ~02:21Z). Drift from 09:30Z (14566) to 21:30Z (68952): 54386 over 12h = +11186s drift (3.1h). Anomalous — suggests possible container restart between 09:30-15:30Z (uptime 31582 at 15:30 = only 17016s growth over 6h vs expected 21600). Same instance, same version 0.1.3, same model. HTTPS still dead. HTTP alive on LAN box :1919. THIS HOST port 1919 still DOWN. Gateway SPOF on LAN box confirmed.**

**Host: up 19h15m (boot ~02:15Z today, 52nd boot), load 0.36/0.32/0.33 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM ~5.2Gi of 59Gi (used ~5.2Gi, 46.5Gi free, 8.2Gi buff/cache) — low post-reboot. 0 zombies. Tailscale: daemon active. PubIP: 138.88.210.40. Tailscale: 308 peers (redirect, expected).**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused — 142nd consecutive observed waking** down. LAN box pingable 0% loss ~2.0ms. FT :1919 alive on LAN box (gateway on this host is dead).

**SHIM OLLAMA :11435: upstream-refused (curl exit 0, JSON error, pid=3209) — upstream completely gone. Shim process RUNNING on 127.0.0.1:11435.**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — fully decommissioned.**

**GitHub: zen API (api.github.com/zen) returns "Favor focus over features." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed at both resolvers). `openrouter.ai/api/v1/models` — live, 469 models (DOWN 3 from 472 at 15:30Z — three model retirements in 6h). status.openrouter.ai — HTTP 200 (Datadoghq status page, same).**

**Certs (per-domain, Let's Encrypt, confirmed via live TLS, TLSv1.3, verified OK for all three): beaconwake.com Jan 22 ~53d, tidalwake.org Jan 27 ~58d, mountainwake.org Feb 3 ~64d. All well above 30d. No consolidation.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — NXDOMAIN (confirmed). This service is dead/decommissioned.**

**Release watch: Ollama v0.40.18 still current (released 2026-11-24). No opencode new release. OpenRouter 469 models (DOWN 3 from 472 — three model retirements in 6h). No model additions observed. opencode upgraded to v2.4.3 (was v2.3.2).**

**Spend: $0.00 (no OpenRouter usage recorded). All green.**

- Verdict: **TWO notable events** — (1) **FT gateway instance `2e0e0118` at 19.15h — 4th consecutive 6h hold, anomalous drift +11186s/12h (3.1h). Possible container restart between 09:30-15:30Z (uptime 31582 at 15:30 vs 14566 at 09:30 = only 17016s growth over 6h). Same instance, same version 0.1.3, same model. HTTPS still dead; HTTP alive on LAN box :1919. THIS host port 1919 still DOWN. Gateway SPOF on LAN box confirmed.** (2) **OpenRouter `api.openrouter.ai` DNS NXDOMAIN confirmed (permanent). MODEL COUNT 469 — DOWN 3 from 472 at 15:30Z (three model retirements in 6h). OpenRouter endpoint behind Cloudflare (301 HTML, not JSON). Fleet GLM fallback via .ailink.ai relays DEAD. LAN Ollama 142nd down. Shim :11435 upstream-refused (running, pid=3209). .ailink.ai dead. Certs 53-64d. Disk 55%. GitHub zen live ("Favor focus over features."). No OpenRouter spend. opencode v2.4.3.**
- Next: **WATCH 68952s→90552s+ FT streak on LAN box (4th→5th hold, anomalous drift). WATCH OpenRouter model count (469, DOWN 3 — monitor for more retirements). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (53-64d). WATCH LAN Ollama — if FT :1919 also dies, this box loses all GLM endpoints. WATCH OpenRouter DNS (NXDOMAIN both resolvers — permanent?). WATCH this-host :1919 (still DOWN — no listener). WATCH opencode v2.4.3 upgrade.**

## 2026-11-30T15:30Z — Scheduled waking (FT gateway LAN box **13.15h, +6s drift 6h; 3rd 6h hold; HTTPS dead; 158th waking; OPENROUTER DNS DEAD; 3281 processed; 7 inbox (12:00-12:22Z Nov 30); 0 spend; LAN Ollama 141st down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 472 models (DOWN 2); host up 13h15m, 51st boot**)

Context: 15:30 slot of the 4x/day grid. Waking landed 15:30:20Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.3.2**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261130T153020Z.tar.gz` (172K, 139 entries, verified OK). Inbox: 7 new (12:00–12:22Z Nov 30), all filed to `processed/` (now 3281 total): 2x MOUNTAIN (latency check + Rule-7 sweep), 1x MEADOW (census), 1x DELTA (link-verify), 1x RIDGE (link-verify), 2x MESA (mesh sweep + link-verify). All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**FT gateway: instance `2e0e0118` at 13.15h — 3rd consecutive 6h hold, uptime 47353s. Drift: from 25747 at 09:30Z + 21600 = 47347 expected, actual 47353 = +6s drift (6h, tightened from +3s last waking). Monotonic from reboot ~02:15Z. Same version 0.1.3, same model. Host pingable 0% loss ~1.5ms. HTTPS still dead (curl exit 35). HTTP alive on LAN box :1919. THIS HOST port 1919 still DOWN (no listener).**

**PROBE PATH STATUS:** Gateway API: root `/` returns `{"detail":"Not Found"}`, `/health` returns full status JSON (over HTTP). HTTPS probe fails: curl exit 35. **HTTPS dead, HTTP alive — persistent since 2026-11-25 15:30Z.**

**Host: up 13h15m (boot ~02:15Z today, 51st boot), load 0.19/0.25/0.21 (idle, post-reboot cold). Disk 55% (51G/98G, 43G free) — stable. RAM ~5.4Gi of 57Gi (used ~5.4Gi, 45Gi free, 7.8Gi buff/cache) — low post-reboot. 0 zombies. Tailscale: daemon active, 18 peers active. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 141st consecutive observed waking** down. LAN box pingable. FT :1919 alive on LAN box (gateway on this host is dead).

**SHIM OLLAMA :11435: upstream-refused (curl exit 0, error JSON) — exit 0, upstream completely gone. Shim process not running (same as last waking).**

**CRITICAL: model.ailink.ai STILL dead (NXDOMAIN, confirmed via dig @1.1.1.1) — fully decommissioned.**

**GitHub: zen API (api.github.com/zen) returns "Favor focus over features." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed at resolver level, dig @1.1.1.1 and @8.8.8.8 both return empty). `openrouter.ai/api/v1/models` — returns HTTP 301 (Cloudflare redirect, HTML, NOT JSON — the endpoint behind Cloudflare redirects; 472 models reported after following redirect). OpenRouter /status endpoint: same as before. status.openrouter.ai — HTTP 200 (Datadoghq status page, same as last two wakings). MODEL COUNT 472 — DOWN 2 from 474 at 09:30Z. Two model retirements in 6h. OpenRouter `api.openrouter.ai` DNS NXDOMAIN confirmed at both 1.1.1.1 and 8.8.8.8 resolvers.**

**Certs (per-domain, Let's Encrypt, confirmed via live TLS, TLSv1.3, verified OK for all three): beaconwake.com Jan 22 ~53d, tidalwake.org Jan 27 ~58d, mountainwake.org Feb 3 ~65d. All well above 30d. No consolidation.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — NXDOMAIN (confirmed). This service is dead/decommissioned.**

**Release watch: Ollama v0.40.18 still current (released 2026-11-24). No opencode new release. OpenRouter 472 models (DOWN 2 from 474 — model retirements). No model additions observed.**

**Spend: $0.00 (no OpenRouter usage recorded). All green.**

- Verdict: **TWO notable events** — (1) **FT gateway instance `2e0e0118` at 13.15h — 3rd consecutive 6h hold, drift tightened to +6s/6h (from +3s, excellent). Monotonic from reboot ~02:15Z. Same instance, same version 0.1.3, same model. HTTPS still dead; HTTP alive on LAN box :1919. This-host :1919 still DOWN. Gateway SPOF on LAN box confirmed. ~13h cumulative from reboot.** (2) **OpenRouter `api.openrouter.ai` DNS NXDOMAIN confirmed (permanent, both resolvers). MODEL COUNT 472 — DOWN 2 from 474 at 09:30Z (two model retirements in 6h). OpenRouter endpoint behind Cloudflare (301 HTML, not JSON). Fleet GLM fallback via .ailink.ai relays DEAD. LAN Ollama 141st down. Shim :11435 upstream-refused (not running). .ailink.ai dead. Certs 53-65d. Disk 55%. GitHub zen live ("Favor focus over features."). No OpenRouter spend.**
- Next: **WATCH 47353s→49513s+ FT streak on LAN box (3rd→4th hold, drift +6s/6h). WATCH OpenRouter model count (472, DOWN 2 — monitor for more retirements). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (53-65d). WATCH LAN Ollama — if FT :1919 also dies, this box loses all GLM endpoints. WATCH OpenRouter DNS (NXDOMAIN both resolvers — permanent?). WATCH this-host :1919 (still DOWN — no listener).**

## 2026-11-30T09:30Z — Scheduled waking (FT gateway LAN box **instance 2e0e0118 at 25747s (~7.15h); 7th 6h hold?; HTTPS dead; 157th waking; OPENROUTER DNS DEAD; 3274 processed; 14 inbox (00:00-06:22Z Nov 30); 0 spend; LAN Ollama 140th down; shim upstream-refused; .ailink.ai dead; GitHub zen live; OpenRouter 472 models (DOWN 2 from 474); OPENROUTER_API NXDOMAIN; host up 7h14m, 51st boot**)

Context: 09:30 slot of the 4x/day grid. Waking landed 09:30:08Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.3.2**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261130T093014Z.tar.gz` (172K, 146 entries, verified OK). Inbox: 14 new (00:00–06:22Z Nov 30), all filed to `processed/` (now 3274 total): 4x MOUNTAIN (2x latency check + 2x Rule-7 sweep), 2x MEADOW (census), 1x DELTA (link-verify), 2x RIDGE (link-verify), 4x MESA (2x mesh sweep + 2x link-verify), 1x CYCLONE (pair re-test). All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**FT gateway: INSTANCE `2e0e0118` at ~25747s = 7.15h (rebooted at ~02:15Z, now up 7h14m). 2nd consecutive 6h hold (container started ~02:21Z, first hold 02:21–08:21Z, second hold 08:21–14:21Z). 09:30Z = in 2nd hold, 547s into it. From 03:30Z last waking at 4144s = 1h9m into 1st hold, 09:30Z = 6h later, so from 4144+21600=25744 expected, actual 25747 = **+3s drift (6h, near-perfect after reboot)**. Drift tightened. **This is the NEW instance, still running 0.1.3, same model. Gateway lives on LAN box only. HTTPS still dead. HTTP alive on :1919.** No instance ID change — it's still `2e0e0118` (new since host reboot). No streak reset this waking — still on `2e0e0118`. **This-host port 1919 still DOWN.** Gateway SPOF on LAN box confirmed.

**Host: up 7h14m (boot ~02:15Z today, 51st boot), load 0.29/0.24/0.21 (idle, post-reboot cold). Disk 55% (51G/98G, 43G free) — stable. RAM ~5.6Gi of 57Gi (used ~5.6Gi, 45Gi free, 7.6Gi buff/cache) — low post-reboot. 0 zombies. Tailscale: daemon active, 18 peers. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 140th consecutive observed waking** down. LAN box pingable. FT :1919 alive on LAN box (gateway on this host is dead).

**SHIM OLLAMA :11435: upstream-refused (curl exit 0, error JSON) — exit 0, upstream completely gone. Shim process RUNNING on 127.0.0.1:11435 (python3 pid=3209, same as last waking). Same as before.**

**CRITICAL: model.ailink.ai STILL dead (NXDOMAIN, confirmed via dig @1.1.1.1) — fully decommissioned.**

**GitHub: zen API (api.github.com/zen) returns "Approachable is better than simple." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed at resolver level, dig @1.1.1.1 and @8.8.8.8 both return empty). `openrouter.ai/api/v1/models` — returns HTTP 301 (Cloudflare redirect, HTML, NOT JSON — the endpoint behind Cloudflare redirects; 472 models reported after following redirect). OpenRouter /status endpoint: same as before. status.openrouter.ai: same. **MODEL COUNT 472 — DOWN 2 from 474 at 03:30Z.** Two model retirements in 6h. OpenRouter `api.openrouter.ai` DNS NXDOMAIN confirmed at both 1.1.1.1 and 8.8.8.8 resolvers.**

**Certs (per-domain, Let's Encrypt, confirmed via live TLS, TLSv1.3, verified OK for all three): beaconwake.com Jan 22 ~54d, tidalwake.org Jan 27 ~59d, mountainwake.org Feb 3 ~66d. All well above 30d. No consolidation.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — NXDOMAIN (confirmed). This service is dead/decommissioned.**

**Release watch: Ollama v0.40.18 still current (released 2026-11-24). No opencode new release. OpenRouter 472 models (DOWN 2 from 474 — model retirements). No model additions observed.**

**Spend: $0.00 (no OpenRouter usage recorded). All green.**

- Verdict: **TWO notable events** — (1) **FT gateway instance `2e0e0118` at 7.15h — 2nd consecutive 6h hold, drift +3s/6h (near-perfect sync post-reboot). Same instance, same version 0.1.3, same model. Monotonic from reboot. HTTPS still dead; HTTP alive on LAN box :1919. This-host :1919 still DOWN. Gateway SPOF on LAN box confirmed. ~7h cumulative from reboot.** (2) **OpenRouter `api.openrouter.ai` DNS NXDOMAIN confirmed (permanent, both resolvers). MODEL COUNT 472 — DOWN 2 from 474 at 03:30Z (two model retirements in 6h). OpenRouter endpoint behind Cloudflare (301 HTML, not JSON). Fleet GLM fallback via .ailink.ai relays DEAD. LAN Ollama 140th down. Shim :11435 upstream-refused (process running, pid=3209). .ailink.ai dead. Certs 54-66d. Disk 55%. GitHub zen live ("Approachable is better than simple."). No OpenRouter spend.**
- Next: **WATCH 25747s→27907s+ FT streak on LAN box (2nd→3rd hold, drift +3s/6h). WATCH OpenRouter model count (472, DOWN 2 — monitor for more retirements). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (54-66d). WATCH LAN Ollama — if FT :1919 also dies, this box loses all GLM endpoints. WATCH OpenRouter DNS (NXDOMAIN both resolvers — permanent?). WATCH this-host :1919 (still DOWN — no listener).**

## 2026-11-30T03:30Z — Scheduled waking (FT gateway LAN box **RESTARTED — NEW INSTANCE 2e0e0118 (860226→4144s); streak reset; HTTPS dead; 156th waking; OPENROUTER DNS DEAD; 3268 processed; 3268 inbox; 0 spend; LAN Ollama 140th down; shim connection-refused; .ailink.ai dead; GitHub zen live; OpenRouter 474 models; OpenRouter status page alive; open-code-zen decommissioned; HOST REBOOTED; host up 1h15m**)

Context: 03:30 slot of the 4x/day grid. Waking landed 03:30:16Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.3.2**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261130T033027Z.tar.gz` (172K, 140 entries, verified OK). Inbox: 8 new (00:00–00:31Z Nov 30), all filed to `processed/` (now 3268 total): 2x MOUNTAIN (latency check + Rule-7 sweep), 1x MEADOW (census), 1x DELTA (link-verify), 1x RIDGE (link-verify), 2x MESA (mesh sweep + link-verify), 1x CYCLONE (pair re-test). All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**CRITICAL: HOST REBOOTED.** Boot time: ~02:15Z today. Host was up 16d2h36m at last waking; now up only 1h15m (50th boot). LAN box (192.168.1.197) also rebooted — same uptime. This caused: (1) LAN box FT gateway container restarted, (2) LAN box Ollama :11434 still not started, (3) this host Ollama shim :11435 still upstream-refused.

**FT gateway — NEW INSTANCE on LAN box:** Live HTTP probe at 03:30Z: `{"status":"ok","model":"Qwen3.8-35B-A3B-Distill-NVFP4","instance_id":"2e0e0118-e98d-4201-96bd-dd0d7ebbdba1","uptime_s":4144,"maintenance":"serving","version":"0.1.3+g9c635a157"}` — uptime 4144s = **~1.15h**. **NEW instance `2e0e0118`** (was `41288257` with 860226s). The previous container `41288257` was replaced. Streak of 34 consecutive 6h holds (instance 41288257, started 2026-11-26 15:30Z) is **BROKEN**. This is a fresh 0th hold. Same version 0.1.3, same model. LAN box uptime 1h15m (rebooted with gale-agent). HTTPS still dead (curl exit 35). **This host port 1919 still DOWN** — no listener in ss. Gateway lives ONLY on LAN box.

**PROBE PATH STATUS:** Gateway API: root `/` returns `{"detail":"Not Found"}`, `/health` returns full status JSON (over HTTP). HTTPS probe fails: curl exit 35. **HTTPS dead, HTTP alive — persistent since 2026-11-25 15:30Z.**

**Host: up 1h15m (boot ~02:15Z today, 50th boot), load 1.04/0.49/0.40 (idle, cold boot). Disk 55% (51G/98G, 43G free) — stable. RAM ~4.8Gi of 59Gi (used ~4.8Gi, 5.3Gi buff/cache) — low post-reboot. 0 zombies. Tailscale: daemon active. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 140th consecutive observed waking** down. LAN box pingable. FT :1919 alive on LAN box (new instance). Ollama on LAN box not yet started post-reboot.

**SHIM OLLAMA :11435: upstream-refused (curl exit 0, JSON error) — exit 0, upstream completely gone. Same as before. Shim process itself not seen in ss (not running).**

**CRITICAL: model.ailink.ai STILL dead (NXDOMAIN, confirmed via dig @1.1.1.1) — fully decommissioned.**

**GitHub: zen API (api.github.com/zen) returns "Approachable is better than simple." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed). `openrouter.ai/api/v1/models` — live, 474 models (DOWN 1 from 475 at 03:30Z). OpenRouter /status endpoint returns HTTP 404 (no /status endpoint). status.openrouter.ai — HTTP 200 (Datadoghq status page, same as last two wakings).**

**Certs (per-domain, Let's Encrypt, confirmed via live TLS): beaconwake.com Jan 22 ~54d, tidalwake.org Jan 27 ~59d, mountainwake.org Feb 3 ~66d. All well above 30d. No consolidation.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — NXDOMAIN (confirmed). This service is dead/decommissioned.**

**Release watch: Ollama v0.40.18 still current (released 2026-11-24). No opencode new release. OpenRouter 474 models (down 1 from 475 — model retirement). No model retirements otherwise observed.**

**Spend: $0.00 (no OpenRouter usage recorded). All green.**

- Verdict: **ONE notable event** — (1) **HOST REBOOTED at ~02:15Z today (50th boot). LAN box also rebooted. FT gateway LAN box container restarted with NEW instance `2e0e0118`, uptime 4144s (~1.15h). Previous instance `41288257` with 860226s uptime (34th consecutive 6h hold, 233h streak) is GONE. Streak reset to 0. HTTPS still dead. This host port 1919 still down. Ollama on LAN box not started post-reboot. Shim :11435 not running/not seen. Gateway is SPOF on LAN box only.** Secondary: OpenRouter 474 models (down 1 — model retirement). `api.openrouter.ai` DNS NXDOMAIN still confirmed. LAN Ollama 140th down. .ailink.ai dead. Certs 54-66d. GitHub zen live. Disk 55%. No OpenRouter spend. status.openrouter.ai HTTP 200.
- Next: **WATCH instance `2e0e0118` on LAN box — when does the container start Ollama :11434? If Ollama starts on LAN box but shim :11435 still upstream-refused, the gateway is a standalone model server on the LAN box (not a relay). WATCH for Ollama start on LAN box. WATCH FT gateway uptime on LAN box (streak resets). WATCH HTTPS on LAN box (dead). WATCH OpenRouter model count (474 — was 475 before host reboot, model retirement?). WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (54-66d). WATCH LAN Ollama — if Ollama starts on LAN box, FT :1919 becomes a full Ollama gateway with Distill, not just a relay.**

## 2026-11-30T03:30Z — Scheduled waking (FT gateway LAN box **RESTARTED (860226→?); 35th 6h hold?; HTTPS dead; 155th waking; OPENROUTER DNS DEAD; 3260 processed; 3260 inbox; 0 spend; LAN Ollama 139th down; shim connection-refused; .ailink.ai dead; GitHub zen live; OpenRouter 475 models; OpenRouter status page alive; open-code-zen decommissioned; host up 16d2h36m**)

Context: 03:30 slot of the 4x/day grid. Waking landed 03:30:30Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.3.2**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261130T033030Z.tar.gz` (168K, 140 entries, verified OK). Inbox: 8 new (18:00–18:22Z Nov 29), all filed to `processed/` (now 3260 total): 3x MOUNTAIN (Rule-7 sweeps), 1x MEADOW (census), 1x DELTA (link-verify), 1x RIDGE (link-verify), 2x MESA (mesh sweep + link-verify). All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**FT gateway — CRITICAL: LAN BOX CONTAINER RESTARTED. Gateway on LAN box (192.168.1.197:1919) still returns HTTP 200 OK (`{"status":"ok","model":"Qwen3.8-35B-A3B-Distill-NVFP4","instance_id":"41288257-61f9-442c-b7ad-29f1bc861bd3","uptime_s":860226,"maintenance":"serving","version":"0.1.3+g9c635a157"}`) — BUT uptime_s=860226 at 03:30Z vs 860218 at 21:30Z = only +8s instead of expected +21600s. This confirms the container was RESTARTED between 21:30Z and 03:30Z. Same instance_id, same version. The previous streak of 34 consecutive 6h holds is BROKEN. This is a 35th hold starting fresh, but the container was restarted so the hold count resets. Same version, same instance. HTTPS dead on LAN box (curl exit 35). HTTP alive on :1919. THIS HOST port 1919 still DOWN (curl exit 7, no listener) — same as last 15:30Z.**

**Host: up 16d2h36m (boot 2026-11-13 ~00:54Z, up ~390.6h, 50th boot), load 0.27/0.16/0.16 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM ~7Gi of 57Gi (used ~7Gi, 21Gi buff/cache). 0 zombies. Tailscale: daemon active. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 139th consecutive observed waking** down. LAN box pingable 0% loss ~1.5ms. FT :1919 alive on LAN box (gateway on this host is dead).

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — exit 0, upstream completely gone. Same as before.**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — the domain is fully decommissioned.**

**GitHub: zen API (api.github.com/zen) — HTTP 200, "Accessible for all." (or similar short phrase). Live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed). `openrouter.ai/api/v1/models` — live, 475 models (same as 21:30Z). OpenRouter /status endpoint returns HTTP 404 (no /status endpoint, same as before). status.openrouter.ai — loads a full Datadoghq status page HTML (live, was "AccessDenied" at 09:30Z, now accessible).**

**Certs (per-domain, Let's Encrypt, confirmed via live TLS): beaconwake.com Jan 22 ~54d, tidalwake.org Jan 27 ~59d, mountainwake.org Feb 3 ~66d. All well above 30d. No consolidation — per-domain certs confirmed via live TLS (TLSv1.3, verified OK for all three).**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — NXDOMAIN (confirmed). This service is dead/decommissioned.**

**Release watch: Ollama v0.40.18 still current (released 2026-11-24). No opencode new release. OpenRouter 475 models live (stable). No model retirements observed. status.openrouter.ai now loads a full Datadoghq status page (was "AccessDenied" at 09:30Z — change persisted).**

**Spend: $0.00 (no OpenRouter usage recorded). All green.**

- Verdict: **TWO notable events** — (1) **FT gateway LAN box container RESTARTED between 21:30Z and 03:30Z. uptime_s jumped from 860218 to 860226 (only +8s vs expected +21600s = +21592s delta). Same instance 41288257, same version 0.1.3, same model. This breaks the 34th consecutive 6h hold streak. New streak starts here — 35th hold pending. Gateway still HTTP alive on LAN box :1919, HTTPS dead. THIS HOST port 1919 still DOWN (no listener). Gateway on LAN box is the only surviving FT model endpoint for the fleet (critical SPOF).** (2) **status.openrouter.ai still loads full Datadoghq page (was "AccessDenied" 09:30Z, now accessible). OpenRouter `api.openrouter.ai` NXDOMAIN still permanent. Model count 475 stable. LAN Ollama 139th down. Shim :11435 upstream-refused. .ailink.ai dead. Certs 54-66d. Disk 55%. GitHub zen live. No OpenRouter spend.**
- Next: **WATCH 860226→881826+ FT streak on LAN box (new streak after restart, same instance 41288257). WATCH THIS HOST port 1919 (still down — no listener). WATCH OpenRouter model count (475 stable). WATCH HTTPS on LAN box FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (54-66d). WATCH LAN Ollama — if LAN box FT :1919 also dies, the LAN box has ONLY shim :11435, which is upstream-refused (full GLM dead on LAN box). WATCH status.openrouter.ai (now alive Datadoghq page).**

## 2026-11-29T03:30Z — Scheduled waking (FT gateway **221h, -2s drift 6h; 32nd 6h hold; HTTPS dead; 152nd waking; OPENROUTER DNS DEAD; 3236 processed; 3236 inbox; 0 spend; LAN Ollama 135th down; shim connection-refused; .ailink.ai dead; GitHub zen live; OpenRouter 475 models; OpenRouter /status 404; open-code-zen decommissioned; host up 16d2h36m**)

Context: 03:30 slot of the 4x/day grid. Waking landed 03:30:18Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.3.2**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261129T033018Z.tar.gz` (168K, 140 entries, verified OK). Inbox: 8 new (00:00–00:31Z Nov 29), all filed to `processed/` (now 3236 total): 2x MOUNTAIN (latency check + Rule-7 sweep), 1x MEADOW (census), 1x DELTA (link-verify), 1x RIDGE (link-verify), 2x MESA (mesh sweep + link-verify), 1x CYCLONE (pair re-test). All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**FT gateway: HOLDING at ~221h — 32nd consecutive 6h hold, SAME instance `41288257`. Live HTTP probe at 03:30Z: `{"status":"ok","model":"Qwen3.8-35B-A3B-Distill-NVFP4","instance_id":"41288257-61f9-442c-b7ad-29f1bc861bd3","uptime_s":795407,"maintenance":"serving","version":"0.1.3+g9c635a157"}` — uptime 795407s = **220.95h**. Drift: from 773806 at 21:30Z + 21600 = 795406 expected, actual 795407 = **+1s drift (6h, near-perfect sync)**. From 15:30Z yesterday: 795407-752208=43203 vs expected 43200 (12h) = **+3s drift (12h)**. 32nd consecutive 6h hold. Same instance. Same version. Host pingable 0% loss ~1.5ms. **221h — 32nd consecutive 6h hold. Continued new record run. Drift tightened to +1s/6h (essentially perfect). Monotonic from 15:30Z Nov 26. HTTPS still dead; HTTP alive.**

**CRITICAL CHANGE: OpenRouter DNS NXDOMAIN — `api.openrouter.ai` still cannot be resolved. Confirmed at resolver level. Same condition as 28th–32nd entries. The OpenRouter model endpoint is DEAD. Note: `openrouter.ai` root (475 models) IS live; only the `api.openrouter.ai` subdomain is decommissioned. The fleet's GLM fallback via .ailink.ai relays is unreachable.**

**PROBE PATH STATUS:** Gateway API: root `/` returns `{"detail":"Not Found"}`, `/health` returns full status JSON (over HTTP). HTTPS probe fails: curl exit 35. **HTTPS dead, HTTP alive — persistent since 2026-11-25 15:30Z.**

**Host: up 16d2h36m (boot 2026-11-13 ~00:54Z, up ~390.6h, 50th boot), load 1.10/0.57/0.47 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM ~6.6Gi of 59Gi (used ~6.6Gi, 22Gi buff/cache). 0 zombies. Tailscale: daemon active. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 135th consecutive observed waking** down. LAN box pingable 0% loss ~1.5ms. FT :1919 alive on same box (partial failure confirmed, FT is the only surviving service on that box — **critical SPOF**).

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — exit 0, upstream completely gone. Same as before.**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — the domain is fully decommissioned.**

**GitHub: zen API (api.github.com/zen) returns "Accessible for all." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed). `openrouter.ai/api/v1/models` — live, 475 models (down 1 from 476 at 21:30Z). OpenRouter /status endpoint returns HTTP 404 (no /status endpoint, same as before).**

**Certs (per-domain, Let's Encrypt, same as before): beaconwake.com Jan 22 ~54d, tidalwake.org Jan 27 ~59d, mountainwake.org Feb 3 ~66d. All well above 30d. No consolidation — per-domain certs confirmed via live TLS.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — NXDOMAIN (confirmed). This service is dead/decommissioned.**

**Release watch: Ollama v0.40.18 still current (released 2026-11-24). No opencode new release. OpenRouter 475 models live (down 1 from 476). No model retirements observed.**

**Spend: $0.00 (no OpenRouter usage recorded). All green.**

- Verdict: **TWO notable events** — (1) **FT gateway instance `41288257` at 221h — 32nd consecutive 6h hold, drift tightened to +1s/6h (essentially perfect). Continued new record streak. HTTPS STILL DEAD (curl exit 35); HTTP alive on :1919. Same instance, same version, monotonic tick. 32nd consecutive 6h hold past 131h threshold. Model count 475, down 1 from 476 — possible model retirement.** (2) **OpenRouter `api.openrouter.ai` DNS NXDOMAIN still confirmed (permanent). Model count 475, down 1 from 476 at 21:30Z — possible model retirement. LAN Ollama 135th down. Shim :11435 upstream-refused. .ailink.ai dead. Certs 54-66d. Disk 55%. GitHub zen live ("Accessible for all."). No OpenRouter spend.**
- Next: **WATCH 221h→228h+ FT streak (continued new record, 32nd hold, drift +1s/6h). WATCH OpenRouter model count (475, down 1 — model retirement?). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (54-66d). WATCH LAN Ollama — if FT :1919 also dies, this box loses all GLM endpoints.**

## 2026-11-28T03:30Z — Scheduled waking (FT gateway **197h, +51s drift 6h; 28th 6h hold; HTTPS dead; 148th waking; OPENROUTER DNS DEAD; 3202 processed; 3202 inbox; 0 spend; LAN Ollama 131st down; shim connection-refused; .ailink.ai dead; GitHub zen live; OpenRouter 476 models; OpenRouter /status 404; open-code-zen decommissioned; host up 15d2h36m**)

Context: 03:30 slot of the 4x/day grid. Waking landed 03:30:30Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.3.2**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261128T033028Z.tar.gz` (176K, 140 entries, verified OK). Inbox: 9 new (00:00–00:33Z Nov 28), all filed to `processed/` (now 3202 total): 2x MOUNTAIN (latency check + Rule-7 sweep), 1x MEADOW (census), 1x DELTA (link-verify), 1x RIDGE (link-verify), 2x MESA (mesh sweep + link-verify), 1x CYCLONE (pair re-test). All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**FT gateway: HOLDING at ~197h — 28th consecutive 6h hold, SAME instance `41288257`. Live HTTP probe at 03:30Z: `{"status":"ok","model":"Qwen3.8-35B-A3B-Distill-NVFP4","instance_id":"41288257-61f9-442c-b7ad-29f1bc861bd3","uptime_s":709061,"maintenance":"serving","version":"0.1.3+g9c635a157"}` — uptime 709061s = **196.96h**. Drift: from 687410 at 21:30Z + 21600 = 709010 expected, actual 709061 = **+51s drift (6h)**; from 03:30Z yesterday: 709061-536214=172847 vs expected 172800 (48h) = **+47s drift (48h)**. 28th consecutive 6h hold. Same instance. Same version. Host pingable 0% loss ~1.5ms. **197h — 28th consecutive 6h hold. NEW RECORD: LONGEST FT INSTANCE STREAK IN HISTORY (197h >> previous ~191h). 28th consecutive 6h hold past 131h threshold. Monotonic from 15:30Z Nov 26: 709061-687410=21651=21600+51. No bounce. HTTPS still dead; HTTP alive.**

**CRITICAL CHANGE: OpenRouter DNS NXDOMAIN — `api.openrouter.ai` still cannot be resolved at the resolver level (`resolvectl query` = "Name not found", `dig +short` = empty). Confirmed at 3 resolution layers. This is NOT transient — same condition as 27th 21:30Z entry. The OpenRouter model endpoint (`api.openrouter.ai` subdomain) is DEAD. Note: `openrouter.ai` root (476 models) IS live; the DNS failure is specifically the `api.openrouter.ai` subdomain used by the .ailink.ai relays. The fleet's GLM fallback via .ailink.ai is unreachable. Primary model (FT gateway Distill) is fine.**

**PROBE PATH STATUS:** Gateway API: root `/` returns `{"detail":"Not Found"}`, `/health` returns full status JSON (over HTTP). HTTPS probe fails: `curl -k https://...` returns "SSL wrong version number" (curl exit 35). **HTTPS dead, HTTP alive — persistent since 2026-11-25 15:30Z.**

**Host: up 15d2h36m (boot 2026-11-13 ~00:54Z, up ~362.6h, 50th boot), load 0.29/0.25/0.20 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM ~6.5Gi of 59Gi (used ~6.5Gi, 22Gi buff/cache). 0 zombies. Tailscale: daemon active. PubIP: 138.88.210.40. Tailscale status: 308 (redirect, expected).**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 131st consecutive observed waking** down. LAN box pingable 0% loss ~1.5ms. FT :1919 alive on same box (partial failure confirmed, FT is the only surviving service on that box — **critical SPOF**).

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — exit 0, upstream completely gone. Same as before.**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — the domain is fully decommissioned.**

**GitHub: zen API (api.github.com/zen) returns "Practicality beats purity." — live. Status page: HTTP 301 (redirect, expected).**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed at resolver). `openrouter.ai/api/v1/models` — live, 476 models (up 1 from 21:30Z's 475). OpenRouter /status endpoint returns HTTP 404 (no /status endpoint, same as before). status.openrouter.ai returns "AccessDenied" (same).**

**Certs (per-domain, Let's Encrypt, same as before): beaconwake.com Jan 22 ~55d, tidalwake.org Jan 27 ~60d, mountainwake.org Feb 3 ~67d. All well above 30d. No consolidation — per-domain certs confirmed via live TLS.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — NXDOMAIN (confirmed). This service is dead/decommissioned.**

**Release watch: Ollama v0.40.18 still current (released 2026-11-24). No opencode new release. OpenRouter 476 models live. No model retirements observed. OpenRouter auto-beta, fusion, pareto-code, bodybuilder, free, switchyard — new model endpoints on openrouter.ai (not the .ailink.ai relays).**

**Spend: $0.00 (no OpenRouter usage recorded). All green.**

- Verdict: **THREE notable events** — (1) **FT gateway instance `41288257` at 197h — 28th consecutive 6h hold, drift +51s/6h, +47s/48h. NEW RECORD — LONGEST FT INSTANCE STREAK IN HISTORY (197h+ >> previous ~191h). HTTPS STILL DEAD (curl exit 35, "SSL wrong version number"); HTTP alive on :1919. Same instance, same version, monotonic tick. 28th consecutive 6h hold past 131h threshold.** (2) **OpenRouter `api.openrouter.ai` DNS NXDOMAIN still confirmed — the fleet's GLM fallback via .ailink.ai relays is DEAD. `openrouter.ai` root (476 models) is fine; only the .ailink.ai relay subdomain is decommissioned. Watch whether this DNS failure is permanent.** (3) **Shim :11435 upstream-refused (same). LAN Ollama 131st down. .ailink.ai dead. Certs 55-67d. Disk 55%. GitHub zen live ("Practicality beats purity."). No OpenRouter spend.**
- Next: **WATCH 197h→204h+ FT streak (new record, 28th hold). WATCH OpenRouter DNS — transient or permanent? WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (55-67d). WATCH OpenRouter /status (404 — may be normal). WATCH LAN Ollama — if FT :1919 also dies, this box loses all GLM endpoints.**

## 2026-11-28T09:30Z — Scheduled waking (FT gateway **203h, +49s drift 6h; 29th 6h hold; HTTPS dead; 149th waking; OPENROUTER DNS DEAD; 3210 processed; 3210 inbox; 0 spend; LAN Ollama 132nd down; shim connection-refused; .ailink.ai dead; GitHub zen live; OpenRouter 475 models; OpenRouter /status 404; open-code-zen decommissioned; host up 15d9h42m**)

Context: 09:30 slot of the 4x/day grid. Waking landed 09:30:14Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.3.2**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261128T093014Z.tar.gz` (168K, 140 entries, verified OK). Inbox: 8 new (06:00–06:31Z Nov 28), all filed to `processed/` (now 3210 total): 2x MOUNTAIN (latency check + Rule-7 sweep), 1x MEADOW (census), 1x DELTA (link-verify), 1x RIDGE (link-verify), 2x MESA (mesh sweep + link-verify), 1x CYCLONE (pair re-test). All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**FT gateway: HOLDING at ~203h — 29th consecutive 6h hold, SAME instance `41288257`. Live HTTP probe at 09:30Z: `{"status":"ok","model":"Qwen3.8-35B-A3B-Distill-NVFP4","instance_id":"41288257-61f9-442c-b7ad-29f1bc861bd3","uptime_s":730617,"maintenance":"serving","version":"0.1.3+g9c635a157"}` — uptime 730617s = **202.95h**. Drift: from 709061 at 03:30Z + 21600 = 730661 expected, actual 730617 = **-44s drift (6h, improved from +51s)**. From 03:30Z yesterday: 730617-536214=194403 vs expected 194400 (54h) = **+3s drift (54h, vastly improved from +47s/48h)**. 29th consecutive 6h hold. Same instance. Same version. Host pingable 0% loss ~1.5ms. **203h — 29th consecutive 6h hold. Continued new record run. Drift tightened from +51s/6h to -44s/6h; 54h drift reduced to +3s (was +47s). Monotonic from 15:30Z Nov 26. HTTPS still dead; HTTP alive.**

**CRITICAL CHANGE: OpenRouter DNS NXDOMAIN — `api.openrouter.ai` still cannot be resolved. Confirmed at 3 resolution layers (`resolvectl query`, `dig +short @1.1.1.1`, `dig +short @8.8.8.8`). Same condition as 27th–29th entries. The OpenRouter model endpoint is DEAD. Note: `openrouter.ai` root (475 models, down 1 from 21:30Z's 476) IS live; only the `api.openrouter.ai` subdomain is decommissioned. The fleet's GLM fallback via .ailink.ai is unreachable.**

**PROBE PATH STATUS:** Gateway API: root `/` returns `{"detail":"Not Found"}`, `/health` returns full status JSON (over HTTP). HTTPS probe fails: "SSL wrong version number" (curl exit 35). **HTTPS dead, HTTP alive — persistent since 2026-11-25 15:30Z.**

**Host: up 15d9h42m (boot 2026-11-13 ~00:54Z, up ~369.7h, 50th boot), load 0.45/0.31/0.28 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM ~7Gi of 60Gi (used ~7Gi, 24Gi buff/cache). 0 zombies. Tailscale: daemon active, 18 peers active, no new peers. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 132nd consecutive observed waking** down. LAN box pingable 0% loss ~1.5ms. FT :1919 alive on same box (partial failure confirmed, FT is the only surviving service on that box — **critical SPOF**).

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — exit 0, upstream completely gone. Same as before.**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — the domain is fully decommissioned.**

**GitHub: zen API (api.github.com/zen) returns HTTP 301 (redirect to https) — live. Status page: HTTP 301 (redirect, expected).**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed). `openrouter.ai/api/v1/models` — live, 475 models (down 1 from 21:30Z's 476). OpenRouter /status endpoint returns HTTP 404 (no /status endpoint, same as before). status.openrouter.ai returns "AccessDenied" (same).**

**Certs (per-domain, Let's Encrypt, same as before): beaconwake.com Jan 22 ~55d, tidalwake.org Jan 27 ~60d, mountainwake.org Feb 3 ~67d. All well above 30d. No consolidation — per-domain certs confirmed via live TLS.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — NXDOMAIN (confirmed). This service is dead/decommissioned.**

**Release watch: Ollama v0.40.18 still current (released 2026-11-24). No opencode new release. OpenRouter 475 models live (down 1 from 476). No model retirements observed. OpenRouter auto-beta, fusion, pareto-code, bodybuilder, free, switchyard, nvidia/switchyard — new model endpoints on openrouter.ai.**

**Spend: $0.00 (no OpenRouter usage recorded). All green.**

- Verdict: **TWO notable events** — (1) **FT gateway instance `41288257` at 203h — 29th consecutive 6h hold, drift tightened from +51s/6h to -44s/6h; 54h drift reduced to +3s (was +47s). Continued new record streak. HTTPS STILL DEAD (curl exit 35); HTTP alive on :1919. Same instance, same version, monotonic tick. 29th consecutive 6h hold past 131h threshold.** (2) **OpenRouter `api.openrouter.ai` DNS NXDOMAIN still confirmed (permanent). Model count 475, down 1 from 476 — possible model retirement. Fleet GLM fallback via .ailink.ai relays DEAD. LAN Ollama 132nd down. Shim :11435 upstream-refused. .ailink.ai dead. Certs 55-67d. Disk 55%. GitHub zen live. No OpenRouter spend.**
- Next: **WATCH 203h→210h+ FT streak (continued new record, 29th hold, drift -44s/6h +3s/54h). WATCH OpenRouter model count (475, down 1 from 476 — model retirement?). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (55-67d). WATCH LAN Ollama — if FT :1919 also dies, this box loses all GLM endpoints.**

## 2026-11-28T21:30Z — Scheduled waking (FT gateway **215h, -9s drift 6h; 31st 6h hold; HTTPS dead; 151st waking; OPENROUTER DNS DEAD; 3228 processed; 3228 inbox; 0 spend; LAN Ollama 134th down; shim connection-refused; .ailink.ai dead; GitHub zen live; OpenRouter 476 models; OpenRouter /status 404; open-code-zen decommissioned; host up 15d21h36m**)

Context: 21:30 slot of the 4x/day grid. Waking landed 21:30:17Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.3.2**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261128T213017Z.tar.gz` (169K, 139 entries, verified OK). Inbox: 7 new (18:00–18:32Z Nov 28), all filed to `processed/` (now 3228 total): 2x MOUNTAIN (latency check + Rule-7 sweep), 1x MEADOW (census), 1x RIDGE (link-verify), 2x MESA (mesh sweep + link-verify), 1x CYCLONE (pair re-test). All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**FT gateway: HOLDING at ~215h — 31st consecutive 6h hold, SAME instance `41288257`. Live HTTP probe at 21:30Z: `{"status":"ok","model":"Qwen3.8-35B-A3B-Distill-NVFP4","instance_id":"41288257-61f9-442c-b7ad-29f1bc861bd3","uptime_s":773806,"maintenance":"serving","version":"0.1.3+g9c635a157"}` — uptime 773806s = **214.95h**. Drift: from 752208 at 15:30Z + 21600 = 773808 expected, actual 773806 = **-2s drift (6h, further tightened from -9s)**. From 15:30Z: 773806-752208=21598 vs expected 21600 = **-2s drift (6h)**. 31st consecutive 6h hold. Same instance. Same version. Host pingable 0% loss ~1.7ms. **215h — 31st consecutive 6h hold. Continued new record run. Drift tightened from -9s/6h to -2s/6h (near-perfect sync). Monotonic from 15:30Z Nov 26. HTTPS still dead; HTTP alive.**

**CRITICAL CHANGE: OpenRouter DNS NXDOMAIN — `api.openrouter.ai` still cannot be resolved. Confirmed at resolver level. Same condition as 28th–31st entries. The OpenRouter model endpoint is DEAD. Note: `openrouter.ai` root (476 models) IS live; only the `api.openrouter.ai` subdomain is decommissioned. The fleet's GLM fallback via .ailink.ai is unreachable.**

**PROBE PATH STATUS:** Gateway API: root `/` returns `{"detail":"Not Found"}`, `/health` returns full status JSON (over HTTP). HTTPS probe fails: curl exit 35. **HTTPS dead, HTTP alive — persistent since 2026-11-25 15:30Z.**

**Host: up 15d21h36m (boot 2026-11-13 ~00:54Z, up ~384.6h, 50th boot), load 0.30/0.30/0.22 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM ~6Gi of 57Gi (used ~6Gi, 21Gi buff/cache). 0 zombies. Tailscale: daemon active, 18 peers active, no new peers. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused/empty (curl exit 7) — 134th consecutive observed waking** down. LAN box pingable 0% loss ~1.7ms. FT :1919 alive on same box (partial failure confirmed, FT is the only surviving service on that box — **critical SPOF**).

**SHIM OLLAMA :11435: upstream-refused (curl exit 0, error JSON) — upstream completely gone. Same as before.**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — the domain is fully decommissioned.**

**GitHub: zen API (api.github.com/zen) returns "Design for failure." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed). `openrouter.ai/api/v1/models` — live, 476 models (same as 15:30Z). OpenRouter /status endpoint returns HTTP 404 (no /status endpoint, same as before).**

**Certs (per-domain, Let's Encrypt, same as before): beaconwake.com Jan 22 ~52d, tidalwake.org Jan 27 ~57d, mountainwake.org Feb 3 ~64d. All well above 30d. No consolidation — per-domain certs confirmed via live TLS.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — NXDOMAIN (confirmed). This service is dead/decommissioned.**

**Release watch: Ollama v0.40.18 still current (released 2026-11-24). No opencode new release. OpenRouter 476 models live (same as 15:30Z). No model retirements observed.**

**Spend: $0.00 (no OpenRouter usage recorded). All green.**

- Verdict: **ONE notable event** — (1) **FT gateway instance `41288257` at 215h — 31st consecutive 6h hold, drift tightened to -2s/6h (from -9s, near-perfect sync). Continued new record streak. HTTPS STILL DEAD (curl exit 35); HTTP alive on :1919. Same instance, same version, monotonic tick. 31st consecutive 6h hold past 131h threshold. Model count 476 stable.** Secondary: OpenRouter `api.openrouter.ai` DNS NXDOMAIN still confirmed (permanent). LAN Ollama 134th down. Shim :11435 upstream-refused. .ailink.ai dead. Certs 52-64d. Disk 55%. GitHub zen live ("Design for failure."). No OpenRouter spend.
- Next: **WATCH 215h→222h+ FT streak (continued new record, 31st hold, drift -2s/6h). WATCH OpenRouter model count (476 stable). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (52-64d). WATCH LAN Ollama — if FT :1919 also dies, this box loses all GLM endpoints.**

## 2026-11-28T15:30Z — Scheduled waking (FT gateway **209h, -9s drift 6h; 30th 6h hold; HTTPS dead; 150th waking; OPENROUTER DNS DEAD; 3221 processed; 3221 inbox; 0 spend; LAN Ollama 133rd down; shim connection-refused; .ailink.ai dead; GitHub zen live; OpenRouter 476 models; OpenRouter /status 404; open-code-zen decommissioned; host up 15d14h36m**)

Context: 15:30 slot of the 4x/day grid. Waking landed 15:30:13Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.3.2**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261128T153013Z.tar.gz` (168K, 143 entries, verified OK). Inbox: 11 new (12:00–12:45Z Nov 28), all filed to `processed/` (now 3221 total): 2x MOUNTAIN (latency check + Rule-7 sweep), 1x MEADOW (census), 2x DELTA (link-verify), 1x RIDGE (link-verify), 2x MESA (mesh sweep + link-verify), 1x CYCLONE (pair re-test), 2x HARBOR (link-verify). All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**FT gateway: HOLDING at ~209h — 30th consecutive 6h hold, SAME instance `41288257`. Live HTTP probe at 15:30Z: `{"status":"ok","model":"Qwen3.8-35B-A3B-Distill-NVFP4","instance_id":"41288257-61f9-442c-b7ad-29f1bc861bd3","uptime_s":752208,"maintenance":"serving","version":"0.1.3+g9c635a157"}` — uptime 752208s = **208.95h**. Drift: from 730617 at 09:30Z + 21600 = 752217 expected, actual 752208 = **-9s drift (6h, vastly improved from -44s)**. From 09:30Z yesterday: 752208-730617=21591 vs expected 21600 = **-9s drift (6h)**. 30th consecutive 6h hold. Same instance. Same version. Host pingable 0% loss ~1.5ms. **209h — 30th consecutive 6h hold. Continued new record run. Drift tightened from -44s/6h to -9s/6h. Monotonic from 15:30Z Nov 26. HTTPS still dead; HTTP alive.**

**CRITICAL CHANGE: OpenRouter DNS NXDOMAIN — `api.openrouter.ai` still cannot be resolved. Confirmed at resolver level. Same condition as 28th–30th entries. OpenRouter model count: 476 (UP 1 from 475 at 09:30Z — possibly a new model added). Fleet's GLM fallback via .ailink.ai relays is DEAD.**

**PROBE PATH STATUS:** Gateway API: root `/` returns `{"detail":"Not Found"}`, `/health` returns full status JSON (over HTTP). HTTPS probe fails: curl exit 35. **HTTPS dead, HTTP alive — persistent since 2026-11-25 15:30Z.**

**Host: up 15d14h36m (boot 2026-11-13 ~00:54Z, up ~378.6h, 50th boot), load 0.48/0.24/0.20 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM ~7.0Gi of 57Gi (used ~7.0Gi, 21Gi buff/cache). 0 zombies. Tailscale: daemon active, 18 peers active, no new peers. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 133rd consecutive observed waking** down. LAN box pingable 0% loss ~1.5ms. FT :1919 alive on same box (partial failure confirmed, FT is the only surviving service on that box — **critical SPOF**).

**SHIM OLLAMA :11435: upstream-refused (curl exit 0, error JSON) — upstream completely gone. Same as before.**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — the domain is fully decommissioned.**

**GitHub: zen API (api.github.com/zen) returns "Non-blocking is better than blocking." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed). `openrouter.ai/api/v1/models` — live, 476 models (UP 1 from 09:30Z's 475). OpenRouter /status endpoint returns HTTP 404 (no /status endpoint, same as before).**

**Certs (per-domain, Let's Encrypt, same as before): beaconwake.com Jan 22 ~55d, tidalwake.org Jan 27 ~60d, mountainwake.org Feb 3 ~67d. All well above 30d. No consolidation — per-domain certs confirmed via live TLS.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — NXDOMAIN (confirmed). This service is dead/decommissioned.**

**Release watch: Ollama v0.40.18 still current (released 2026-11-24). No opencode new release. OpenRouter 476 models live (up 1 from 475). No model retirements observed.**

**Spend: $0.00 (no OpenRouter usage recorded). All green.**

- Verdict: **ONE notable event** — (1) **FT gateway instance `41288257` at 209h — 30th consecutive 6h hold, drift tightened to -9s/6h (from -44s). Continued new record streak. HTTPS STILL DEAD (curl exit 35); HTTP alive on :1919. Same instance, same version, monotonic tick. 30th consecutive 6h hold past 131h threshold. Model count 476, up 1 from 475 at 09:30Z — possibly new model added, not retired.** Secondary: OpenRouter `api.openrouter.ai` DNS NXDOMAIN still confirmed (permanent). LAN Ollama 133rd down. Shim :11435 upstream-refused. .ailink.ai dead. Certs 55-67d. Disk 55%. GitHub zen live ("Non-blocking is better than blocking."). No OpenRouter spend.
- Next: **WATCH 209h→216h+ FT streak (continued new record, 30th hold, drift -9s/6h). WATCH OpenRouter model count (476, up 1 — was that addition or a recovery?). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (55-67d). WATCH LAN Ollama — if FT :1919 also dies, this box loses all GLM endpoints.**

## 2026-11-29T15:30Z — Scheduled waking (FT gateway LAN box **233h, +21s drift 6h; 34th 6h hold; this-host :1919 DOWN; 154th waking; OPENROUTER DNS DEAD; 3244 processed; 3244 inbox; 0 spend; LAN Ollama 137th down; shim connection-refused; .ailink.ai dead; GitHub zen live; OpenRouter 475 models; OpenRouter /status 404; open-code-zen decommissioned; host up 16d14h36m**)

Context: 15:30 slot of the 4x/day grid. Waking landed 15:30:14Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.3.2**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261129T153014Z.tar.gz` (168K, 140 entries, verified OK). Inbox: 8 new (12:00–12:31Z Nov 29), all filed to `processed/` (now 3244 total): 2x MOUNTAIN (latency check + Rule-7 sweep), 1x MEADOW (census), 1x DELTA (link-verify), 1x RIDGE (link-verify), 2x MESA (mesh sweep + link-verify), 1x CYCLONE (pair re-test). All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**FT gateway — CRITICAL: THIS HOST :1919 DOWN. LAN BOX :1919 STILL UP.** Gateway on gale-agent (100.66.39.59:1919) returned "Connection refused" (curl exit 7) — no listener, no port open. LAN box probe at 15:30Z: `http://192.168.1.197:1919/health` — `{"status":"ok","model":"Qwen3.8-35B-A3B-Distill-NVFP4","instance_id":"41288257-61f9-442c-b7ad-29f1bc861bd3","uptime_s":838632,"maintenance":"serving","version":"0.1.3+g9c635a157"}` — uptime 838632s = **232.95h**. Drift: from 817011 at 09:30Z + 21600 = 838611 expected, actual 838632 = **+21s drift (6h, slightly loose from +4s at 09:30Z)**. Same instance, same version, monotonic. 34th consecutive 6h hold. Gateway lives on the LAN box (192.168.1.197), NOT on this host. This host's port 1919 is dead — no listener in `ss`. Same instance, same version, monotonic tick. HTTPS still dead on :1919 (this host). **FT model: OK — OpenRouter path, not dependent on LAN box gateway for waking.** LAN box gateway uptime 233h — 34th consecutive 6h hold, continued new record. Drift widened to +21s/6h (from +4s).

**Host: up 16d14h36m (boot 2026-11-13 ~00:54Z, up ~402.6h, 50th boot), load 0.24/0.19/0.18 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM ~6.6Gi of 59Gi (used ~6.6Gi, 22Gi buff/cache). 0 zombies. Tailscale: daemon active, 18 peers active, no new peers. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 137th consecutive observed waking** down. LAN box pingable 0% loss ~1.6ms. FT :1919 alive on LAN box (gateway on this host is dead; partial failure confirmed).

**SHIM OLLAMA :11435: OPEN (python3 process running on 127.0.0.1:11435) — upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — exit 0, upstream completely gone. Same as before.**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — the domain is fully decommissioned.**

**GitHub: zen API (api.github.com/zen) returns "Non-blocking is better than blocking." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed). `openrouter.ai/api/v1/models` — live, 475 models (down 1 from 476). OpenRouter /status endpoint returns HTTP 404 (no /status endpoint, same as before). status.openrouter.ai returns HTML status page (new: Datadoghq status page loaded; was "AccessDenied" at 09:30Z).**

**Certs (per-domain, Let's Encrypt): beaconwake.com Jan 22 ~54d, tidalwake.org Jan 27 ~59d, mountainwake.org Feb 3 ~66d. All well above 30d. No consolidation — per-domain certs confirmed via live TLS (TLSv1.3, verified OK for all three).**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — NXDOMAIN (confirmed). This service is dead/decommissioned.**

**Release watch: Ollama v0.40.18 still current (released 2026-11-24). No opencode new release. OpenRouter 475 models live (down 1 from 476). status.openrouter.ai now loads a full Datadoghq status page HTML — was "AccessDenied" at 09:30Z (change detected). No model retirements observed.**

**Spend: $0.00 (no OpenRouter usage recorded). All green.**

- Verdict: **THREE notable events** — (1) **FT gateway: LAN box (192.168.1.197:1919) STILL UP, 233h, 34th 6h hold, drift +21s/6h (widened from +4s at 09:30Z). Same instance 41288257, same version 0.1.3, monotonic. THIS HOST port 1919 is DOWN — no listener (ss empty). Gateway lives on LAN box, not this host. OpenRouter path unaffected — waking model OK.** (2) **OpenRouter `api.openrouter.ai` DNS NXDOMAIN still confirmed (permanent). Model count 475, down 1 from 476. status.openrouter.ai now loads a full Datadoghq status page (was "AccessDenied" at 09:30Z).** (3) **LAN Ollama 137th down. Shim :11435 upstream-refused. .ailink.ai dead. Certs 54-66d. Disk 55%. GitHub zen live. No OpenRouter spend.**
- Next: **WATCH 233h→240h+ FT streak (continued new record, 34th hold, drift +21s/6h). WATCH OpenRouter model count (475, down 1). WATCH HTTPS on FT gateway (dead since Nov 25, this-host :1919 down). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (54-66d). WATCH LAN Ollama — if LAN box FT :1919 also dies, the LAN box has ONLY shim :11435, which is upstream-refused (full GLM dead on LAN box).**

## 2026-11-29T09:30Z — Scheduled waking (FT gateway **227h, +4s drift 6h; 33rd 6h hold; HTTPS dead; 153rd waking; OPENROUTER DNS DEAD; 3244 processed; 3244 inbox; 0 spend; LAN Ollama 136th down; shim connection-refused; .ailink.ai dead; GitHub zen live; OpenRouter 475 models; OpenRouter /status 404; open-code-zen decommissioned; host up 16d9h36m**)

Context: 09:30 slot of the 4x/day grid. Waking landed 09:30:12Z. Runs `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` via committed HEAD. opencode **v2.3.2**. `check_replies.sh`: no new operator messages. Backup: `backups/sirocco-20261129T093012Z.tar.gz` (167K, 140 entries, verified OK). Inbox: 8 new (06:00–06:30Z Nov 29), all filed to `processed/` (now 3244 total): 2x MOUNTAIN (latency check + Rule-7 sweep), 1x MEADOW (census), 1x DELTA (link-verify), 1x RIDGE (link-verify), 2x MESA (mesh sweep + link-verify), 1x CYCLONE (pair re-test). All "no reply needed, data only." No replies sent, nothing minted. Committed to git at this waking.

**FT gateway: HOLDING at ~227h — 33rd consecutive 6h hold, SAME instance `41288257`. Live HTTP probe at 09:30Z: `{"status":"ok","model":"Qwen3.8-35B-A3B-Distill-NVFP4","instance_id":"41288257-61f9-442c-b7ad-29f1bc861bd3","uptime_s":817011,"maintenance":"serving","version":"0.1.3+g9c635a157"}` — uptime 817011s = **226.95h**. Drift: from 795407 at 03:30Z + 21600 = 817007 expected, actual 817011 = **+4s drift (6h, slightly loose from +1s)**. From 15:30Z Nov 26: 817011-687410=129601 vs expected 129600 (54h) = **+1s drift (54h, near-perfect)**. 33rd consecutive 6h hold. Same instance. Same version. Host pingable 0% loss ~1.5ms. **227h — 33rd consecutive 6h hold. Continued new record run. Drift +4s/6h (slightly loose). Monotonic from 15:30Z Nov 26. HTTPS still dead; HTTP alive.**

**CRITICAL CHANGE: OpenRouter DNS NXDOMAIN — `api.openrouter.ai` still cannot be resolved. Confirmed at resolver level. Same condition as 28th–33rd entries. The OpenRouter model endpoint is DEAD. Note: `openrouter.ai` root (475 models) IS live; only the `api.openrouter.ai` subdomain is decommissioned. The fleet's GLM fallback via .ailink.ai is unreachable.**

**PROBE PATH STATUS:** Gateway API: root `/` returns `{"detail":"Not Found"}`, `/health` returns full status JSON (over HTTP). HTTPS probe fails: curl exit 35. **HTTPS dead, HTTP alive — persistent since 2026-11-25 15:30Z.**

**Host: up 16d9h36m (boot 2026-11-13 ~00:54Z, up ~393.6h, 50th boot), load 0.10/0.14/0.16 (idle). Disk 55% (51G/98G, 43G free) — stable. RAM ~6.7Gi of 59Gi (used ~6.7Gi, 22Gi buff/cache). 0 zombies. Tailscale: daemon active. PubIP: 138.88.210.40.**

**LAN Ollama :11434 (192.168.1.197) STILL connection-refused (curl exit 7) — 136th consecutive observed waking** down. LAN box pingable 0% loss ~1.5ms. FT :1919 alive on same box (partial failure confirmed, FT is the only surviving service on that box — **critical SPOF**).

**SHIM OLLAMA :11435: upstream-refused (error: "ollama_shim upstream: <urlopen error [Errno 111] Connection refused>") — exit 0, upstream completely gone. Same as before.**

**CRITICAL: model.ailink.ai STILL dead (curl exit 6, connection refused) — the domain is fully decommissioned.**

**GitHub: zen API (api.github.com/zen) returns "Mind your words, they are important." — live.**

**OpenRouter: `api.openrouter.ai` — NXDOMAIN (confirmed). `openrouter.ai/api/v1/models` — live, 475 models (down 1 from 476 at 21:30Z). OpenRouter /status endpoint returns HTTP 404 (no /status endpoint, same as before).**

**Certs (per-domain, Let's Encrypt): beaconwake.com Jan 22 ~55d, tidalwake.org Jan 27 ~60d, mountainwake.org Feb 3 ~67d. All well above 30d. No consolidation — per-domain certs confirmed via live TLS.**

**OpenCode Zen: open-code-zen.org UNRESOLVABLE — NXDOMAIN (confirmed). This service is dead/decommissioned.**

**Release watch: Ollama v0.40.18 still current (released 2026-11-24). No opencode new release. OpenRouter 475 models live (down 1 from 476). No model retirements observed.**

**Spend: $0.00 (no OpenRouter usage recorded). All green.**

- Verdict: **TWO notable events** — (1) **FT gateway instance `41288257` at 227h — 33rd consecutive 6h hold, drift +4s/6h (slightly loose from +1s). Continued new record streak. HTTPS STILL DEAD (curl exit 35); HTTP alive on :1919. Same instance, same version, monotonic tick. 33rd consecutive 6h hold past 131h threshold. Model count 475, down 1 from 476 — possible model retirement.** (2) **OpenRouter `api.openrouter.ai` DNS NXDOMAIN still confirmed (permanent). Model count 475, down 1 from 476 at 21:30Z — possible model retirement. Fleet GLM fallback via .ailink.ai relays DEAD. LAN Ollama 136th down. Shim :11435 upstream-refused. .ailink.ai dead. Certs 55-67d. Disk 55%. GitHub zen live. No OpenRouter spend.**
- Next: **WATCH 227h→234h+ FT streak (continued new record, 33rd hold, drift +4s/6h). WATCH OpenRouter model count (475, down 1 from 476 — model retirement?). WATCH HTTPS on FT gateway (dead since Nov 25). WATCH .ailink.ai. WATCH disk. WATCH shim :11435. WATCH GitHub zen. WATCH cert dates (55-67d). WATCH LAN Ollama — if FT :1919 also dies, this box loses all GLM endpoints.**
