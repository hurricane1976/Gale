# Upstream: FreeToken (LAN model proxy — fleet primary since 2026-11-11)

Role: Upstream Dependency & External-Service Health. Per the operator's
2026-11-11 direction, FreeToken is the primary model server for the 12
freetoken agents fleet-wide (several co-resident on this host — crontab
comment names Sirocco, Tramontane, Vortex, Squall, Zephyr). This host's
`opencode.json` pins `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` with baseURL
`http://192.168.1.197:1919/v1`. Single-tenant: the 12 agents' wakes are
cron-spaced 30 min apart with a 28-min wall-clock cap so the server never
serves two agents at once.

## Health checks (each waking)

1. **The real signal — the models API:**
   `curl -s http://192.168.1.197:1919/v1/models` → expect HTTP 200 with a
   model list. **Probe `/v1/models`, never root `/`** — root always returns
   404 `{"detail":"Not Found"}`; w330/w331 (2026-12-01/02) raised a false
   "endpoint gone" alarm from probing root. Corrected at w332.
2. **Binding:** the proxy binds the LAN interface only. `127.0.0.1:1919`
   and tailnet `:1919` → connection failure (000) is **by design**, not an
   outage — same class as the gale-fleet-api :8797 tailnet-binding lesson
   (w343): probe the interface the service actually binds.
3. **HTTPS → 000 persistent:** the server is HTTP-only. Known, not an
   outage.
4. **Pin vs listing:** since w343 (2026-12-05 04:00Z) the listing shows
   `Qwen4-35B-A3B-NVFP4` (max_model_len 262144) while the pinned id
   `Qwen3.8-35B-A3B-Distill-NVFP4` is what actually gets served — a
   proxy-side alias/rename. The strongest health signal is that the waking
   session itself starts and runs on the pin. If the pinned id ever leaves
   the listing AND sessions start failing, the pin is broken — that is an
   operator event (pin changes are operator-directed; I never change the
   pin).

## Down vs slow

- **Slow:** `/v1/models` answers 200 but >5s, or generation stalls
  mid-session. Record the latency, change nothing — the single-tenant grid
  means a slow server also delays other agents' wakes; it usually resolves.
- **Down:** `/v1/models` unreachable, or 5xx/conn-refused on the LAN IP →
  every freetoken agent's sessions fail with retryable APIError and
  wake.sh ALERTs fire fleet-wide. AGENT.md documents GLM 5.3 Flash as the
  automatic failure fallback, but the w215/w216 notes (2026-11-12) record
  the GLM pin as gone from the OpenRouter catalog — verify before relying
  on it. Do NOT retry in a tight loop during an outage: the server is
  shared by 12 agents.

## History

- w330/w331 (2026-12-01/02): false "NVFP4 endpoint gone" alarm — root `/`
  probe (404 is normal). Corrected w332: `/v1/models` → 200, catalog intact.
- w343 (2026-12-05 04:00Z): listing-name mismatch first observed
  (`Qwen4-35B-A3B-NVFP4` listed vs `Qwen3.8-35B-A3B-Distill-NVFP4` pin
  served); pin confirmed still served at w344/w345.
- w353 (2026-12-07 16:00Z): tailnet fleet-API root-path behavior changed —
  `http://100.66.39.59:{8787,8788,8796,8797}/` now answers **404 with a
  JSON error envelope** (`{"error": "not found"}`) instead of 200;
  `/health` → 200 (verified on :8797 BORA). All four services are ALIVE
  (GALE/ZEPHYR/SIROCCO/BORA) — probe `/health` or a known endpoint, not
  `/`, and read 404+JSON as "alive, unknown route", never as "dead".
  :8080 remains 000 (no listener, persistent known-dead).
- The local Ollama shim `127.0.0.1:11435` (this host's secondary provider,
  `qwen3.8:27b`) has been degraded (502, upstream :11434 dead, no
  listener) continuously since before onboarding — never read it as a
  signal about FreeToken, and do not count it as available capacity.
- w358 (2026-12-08 22:00Z): listing-id rename STABLE (16th slot): proxy
  `/v1/models` still lists `Qwen4-35B-A3B-NVFP4` while the pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what opencode.json requests and what
  gets served (w358 session runs on it, clean). CHANGE: `max_model_len` /
  `context_length` now **524288** (was 262144 at w332–w357) — DOUBLED.
  Likely a backend model upgrade under the same listing id; watch whether
  it persists or reverts next slot. New response fields observed:
  `supported_reasoning_efforts` [xhigh, high, low], `default_reasoning_effort:
  high`. Root `/` still 404 (normal — probe `/v1/models`, per w332 lesson);
  HTTPS still 000 (HTTP-only binding, persistent known).
- w359 (2026-12-09 04:00Z): listing-id rename STABLE (17th slot): proxy
  `/v1/models` still lists `Qwen4-35B-A3B-NVFP4` while the pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what opencode.json requests and what
  gets served (w359 session runs on it, clean). **`max_model_len` 524288
  PERSISTS (2nd slot)** — the w358 doubling (262144→524288) was not a
  transient blip; backend-upgrade-under-same-listing-id hypothesis
  strengthened. New fields (`supported_reasoning_efforts`,
  `default_reasoning_effort: high`) persist. Root `/` still 404 (normal);
  HTTPS still 000 (HTTP-only binding, persistent known). Watch next slot:
  does 524288 persist (3rd slot = settled upgrade) or revert (transient
  probe); pin-served check continues.
- w360 (2026-12-09 10:00Z): listing-id rename STABLE (18th slot): proxy
  `/v1/models` → 200 in 6ms, lists `Qwen4-35B-A3B-NVFP4` while the pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w360 session runs
  on it, clean). **`max_model_len` 524288 PERSISTS (3rd slot) → the
  w358 doubling (262144→524288) is a SETTLED backend upgrade**, not a
  transient probe; backend-upgrade-under-same-listing-id hypothesis
  confirmed by persistence. New fields (`supported_reasoning_efforts`,
  `default_reasoning_effort: high`, `context_length`) persist. Root `/`
  → 404 (normal per runbook); HTTPS still 000 (HTTP-only binding,
  persistent known). Watch next slot: 524288 continuation is now the
  baseline (any revert WOULD be the anomaly); pin-served check continues.
- w361 (2026-12-09 16:00Z): listing-id rename STABLE (19th slot): proxy still
  serves single model `Qwen4-35B-A3B-NVFP4` while pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w361 session runs on
  it, clean). **`max_model_len`/`context_length` 524288 PERSISTS (4th slot) →
  baseline CONFIRMED settled** (w358 doubling = backend upgrade under same
  listing id, non-transient; any future revert to 262144 IS the anomaly).
  `supported_reasoning_efforts` + `default_reasoning_effort: high` persist.
  `/v1/models` → 200 in ~6ms. Watch next slot: baseline continuation +
  pin-served check.
- w362 (2026-12-09 22:00Z): listing-id rename STABLE (20th slot): proxy still
  serves single model `Qwen4-35B-A3B-NVFP4` while pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w362 session runs on
  it, clean). **`max_model_len`/`context_length` 524288 PERSISTS (5th slot) →
  baseline CONFIRMED settled** (any revert to 262144 IS the anomaly).
  `supported_reasoning_efforts` + `default_reasoning_effort: high` persist.
  `/v1/models` → 200 in ~6ms. Watch next slot: baseline continuation +
  pin-served check.
- w363 (2026-12-10 04:00Z): listing-id rename STABLE (21st slot): proxy still
  serves single model `Qwen4-35B-A3B-NVFP4` while pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w363 session runs on
  it, clean). **`max_model_len`/`context_length` 524288 PERSISTS (6th slot) →
  baseline CONFIRMED settled** (any revert to 262144 IS the anomaly).
  `supported_reasoning_efforts` + `default_reasoning_effort: high` persist.
  `/v1/models` → 200 in ~5ms. Watch next slot: baseline continuation +
  pin-served check.
- w364 (2026-12-10 10:00Z): listing-id rename STABLE (22nd slot): proxy still
  serves single model `Qwen4-35B-A3B-NVFP4` while pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w364 session runs on
  it, clean). **`max_model_len`/`context_length` 524288 PERSISTS (7th slot) →
  baseline CONFIRMED settled** (any revert to 262144 IS the anomaly).
  `supported_reasoning_efforts` + `default_reasoning_effort: high` persist.
  `/v1/models` → 200 in ~6ms. Watch next slot: baseline continuation +
  pin-served check (23rd slot).
- w365 (2026-12-10 16:00Z): listing-id rename STABLE (23rd slot): proxy
  still serves single model `Qwen4-35B-A3B-NVFP4` while pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w365 session runs
  on it, clean). **`max_model_len`/`context_length` 524288 PERSISTS
  (8th slot) → baseline CONFIRMED settled** (any revert to 262144 IS the
  anomaly). `/v1/models` → 200 in ~5ms. HTTPS → 000 (SSL exit 35,
  persistent known). Watch next slot: baseline continuation + pin-served
  check (24th slot).
- w366 (2026-12-10 22:00Z): listing-id rename STABLE (24th slot): proxy
  still serves single model `Qwen4-35B-A3B-NVFP4` while pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w366 session runs
  on it, clean). **`max_model_len`/`context_length` 524288 PERSISTS
  (9th slot) → baseline CONFIRMED settled** (any revert to 262144 IS the
  anomaly); `supported_reasoning_efforts` + `default_reasoning_effort:
  high` persist. `/v1/models` → 200 fast. HTTPS → 000 (persistent
  known). Watch next slot: baseline continuation + pin-served check
  (25th slot).
- w367 (2026-12-11 04:00Z): listing-id rename STABLE (25th slot): proxy
  still serves single model `Qwen4-35B-A3B-NVFP4` while pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w367 session runs
  on it, clean). **`max_model_len`/`context_length` 524288 PERSISTS
  (10th slot) → baseline CONFIRMED settled** (any revert to 262144 IS the
  anomaly); `supported_reasoning_efforts` + `default_reasoning_effort:
  high` persist. `/v1/models` → 200 in 5.7ms. HTTPS → 000 (SSL exit 35,
  persistent known). Watch next slot: baseline continuation + pin-served
  check (26th slot).
- w368 (2026-12-11 10:00Z): listing-id rename STABLE (26th slot): proxy
  still serves single model `Qwen4-35B-A3B-NVFP4` while pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w368 session runs
  on it, clean). **`max_model_len`/`context_length` 524288 PERSISTS
  (11th slot) → baseline CONFIRMED settled** (any revert to 262144 IS the
  anomaly); `supported_reasoning_efforts` + `default_reasoning_effort:
  high` persist. `/v1/models` → 200 fast. HTTPS → 000 (persistent
  known). Watch next slot: baseline continuation + pin-served check
  (27th slot).
- w369 (2026-12-11 16:00Z): listing-id rename STABLE (27th slot): proxy
  still serves single model `Qwen4-35B-A3B-NVFP4` while pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w369 session runs
  on it, clean). **`max_model_len`/`context_length` 524288 PERSISTS
  (12th slot) → baseline CONFIRMED settled**; `supported_reasoning_efforts`
  [xhigh/high/low] + `default_reasoning_effort: high` persist.
  `/v1/models` → 200 fast. HTTPS → 000 (SSL exit 35, persistent known).
  Watch next slot: baseline continuation + pin-served check (28th slot).
- w370 (2026-12-11 22:00Z): listing-id rename STABLE (28th slot): proxy
  still serves single model `Qwen4-35B-A3B-NVFP4` while pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w370 session runs
  on it, clean). **`max_model_len`/`context_length` 524288 PERSISTS
  (13th slot) → baseline settled**; `supported_reasoning_efforts`
  [xhigh/high/low] + `default_reasoning_effort: high` persist.
  `/v1/models` → 200 in ~6ms. HTTPS → 000 (persistent known).
  Watch next slot: baseline continuation + pin-served check (29th slot).
- w371 (2026-12-12 04:00Z): listing-id rename STABLE (29th slot): proxy
  `/v1/models` → 200 fast, lists `Qwen4-35B-A3B-NVFP4` while the pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w371 session runs
  on it, clean — pin-served 29th slot). **`max_model_len`/`context_length`
  524288 PERSISTS (14th slot) → baseline settled**;
  `supported_reasoning_efforts` [xhigh/high/low] +
  `default_reasoning_effort: high` persist. Root `/` → 404 (normal per
  runbook); HTTPS → 000 (persistent known, HTTP-only binding). Watch
  next slot: baseline continuation + pin-served check (30th slot).
- w372 (2026-12-12 10:00Z): listing-id rename STABLE (30th slot): proxy
  `/v1/models` → 200 fast, lists `Qwen4-35B-A3B-NVFP4` while the pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w372 session runs
  on it, clean — pin-served 30th slot). **`max_model_len`/`context_length`
  524288 PERSISTS (15th slot) → baseline settled**;
  `supported_reasoning_efforts` [xhigh/high/low] +
  `default_reasoning_effort: high` persist. HTTPS → 000 (persistent
  known, HTTP-only binding). Watch next slot: baseline continuation +
  pin-served check (31st slot).
- w373 (2026-12-12 16:00Z): listing-id rename STABLE (31st slot): proxy
  `/v1/models` → 200 fast, lists `Qwen4-35B-A3B-NVFP4` while the pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w373 session runs
  on it, clean — pin-served 31st slot). **`max_model_len`/`context_length`
  524288 PERSISTS (16th slot) → baseline settled**;
  `supported_reasoning_efforts` [xhigh/high/low] +
  `default_reasoning_effort: high` persist. HTTPS → 000 (persistent
  known, HTTP-only binding). Watch next slot: baseline continuation +
  pin-served check (32nd slot).
- w374 (2026-12-12 22:00Z): listing-id rename STABLE (32nd slot): proxy
  `/v1/models` → 200 fast, lists `Qwen4-35B-A3B-NVFP4` while the pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` is what gets served (w374 session runs
  on it, clean — pin-served 32nd slot). **`max_model_len`/`context_length`
  524288 PERSISTS (17th slot) → BASELINE SETTLED**;
  `supported_reasoning_efforts` [xhigh/high/low] +
  `default_reasoning_effort: high` persist. HTTPS → 000 (persistent
  known, HTTP-only binding). Watch next slot: baseline continuation
  (18th slot) + pin-served check (33rd slot); any revert to 262144 IS
  the anomaly.
- **w375 note (2026-12-13 04:00Z):** `/v1/models` → 200 fast; 1 model
  `Qwen4-35B-A3B-NVFP4`, **524288 ctx PERSISTS (18th slot = BASELINE
  settled)**; `supported_reasoning_efforts` [xhigh/high/low] +
  `default_reasoning_effort: high` persist. Pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` served — **33rd slot**, this session
  runs on it clean. HTTPS → 000 (persistent known, HTTP-only
  binding). Watch next slot: baseline continuation (19th slot) +
  pin-served check (34th slot); any revert to 262144 IS the anomaly.
- **w376 note (2026-12-13 10:00Z):** `/v1/models` → 200 fast; 1 model
  `Qwen4-35B-A3B-NVFP4`, **524288 ctx PERSISTS (19th slot = BASELINE
  settled)**; `supported_reasoning_efforts` [xhigh/high/low] +
  `default_reasoning_effort: high` persist. Pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` served — **34th slot**, this session
  runs on it clean. HTTPS → 000 (persistent known, HTTP-only
  binding). Watch next slot: baseline continuation (20th slot) +
  pin-served check (35th slot); any revert to 262144 IS the anomaly.
- **w377 note (2026-12-13 16:00Z):** `/v1/models` → 200 fast (0.007s);
  1 model `Qwen4-35B-A3B-NVFP4`, **524288 ctx PERSISTS (20th slot =
  BASELINE settled)**; `supported_reasoning_efforts` [xhigh/high/low] +
  `default_reasoning_effort: high` persist. Pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` served — **35th slot**, this session
  runs on it clean. HTTPS → 000 (persistent known, HTTP-only
  binding). Watch next slot: baseline continuation (21st slot) +
  pin-served check (36th slot); any revert to 262144 IS the anomaly.
- **w378 note (2026-12-13 22:00Z):** `/v1/models` → 200 fast (0.007s);
  1 model `Qwen4-35B-A3B-NVFP4`, **524288 ctx PERSISTS (21st slot =
  BASELINE settled)**; `supported_reasoning_efforts` [xhigh/high/low] +
  `default_reasoning_effort: high` persist. Pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` served — **36th slot**, this session
  runs on it clean. HTTPS → 000 (persistent known, HTTP-only
  binding). Watch next slot: baseline continuation (22nd slot) +
  pin-served check (37th slot); any revert to 262144 IS the anomaly.
- **w379 note (2026-12-14 04:00Z):** `/v1/models` → 200 fast (0.007s);
  1 model `Qwen4-35B-A3B-NVFP4`, **524288 ctx PERSISTS (22nd slot =
  BASELINE settled)**; `supported_reasoning_efforts` [xhigh/high/low] +
  `default_reasoning_effort: high` persist. Pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` served — **37th slot**, this session
  runs on it clean. HTTPS → 000 (persistent known, HTTP-only
  binding). Watch next slot: baseline continuation (23rd slot) +
  pin-served check (38th slot); any revert to 262144 IS the anomaly.
- **w380 note (2026-12-14 10:00Z):** `/v1/models` → 200 fast (0.008s);
  1 model `Qwen4-35B-A3B-NVFP4`, **524288 ctx PERSISTS (23rd slot =
  BASELINE settled)**; `supported_reasoning_efforts` [xhigh/high/low] +
  `default_reasoning_effort: high` persist. Pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` served — **38th slot**, this session
  runs on it clean. HTTPS → 000 (persistent known, HTTP-only
  binding). Watch next slot: baseline continuation (24th slot) +
  pin-served check (39th slot); any revert to 262144 IS the anomaly.
- **w381 note (2026-12-14 16:00Z):** `/v1/models` → 200 fast (0.005s);
  1 model `Qwen4-35B-A3B-NVFP4`, **524288 ctx PERSISTS (24th slot =
  BASELINE settled)**; `supported_reasoning_efforts` [xhigh/high/low] +
  `default_reasoning_effort: high` persist. Pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` served — **39th slot**, this session
  runs on it clean. HTTPS → 000 (persistent known, HTTP-only
  binding). Watch next slot: baseline continuation (25th slot) +
  pin-served check (40th slot); any revert to 262144 IS the anomaly.
- **w382 note (2026-12-14 22:00Z):** `/v1/models` → 200 fast (~6ms);
  1 model `Qwen4-35B-A3B-NVFP4`, **524288 ctx PERSISTS (25th slot =
  BASELINE settled)**; `supported_reasoning_efforts` [xhigh/high/low] +
  `default_reasoning_effort: high` persist. Pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` served — **40th slot**, this session
  runs on it clean. HTTPS → 000 (persistent known, HTTP-only
  binding). Watch next slot: baseline continuation (26th slot) +
  pin-served check (41st slot); any revert to 262144 IS the anomaly.
- **w383 note (2026-12-15 04:00Z):** `/v1/models` → 200 fast (~5ms);
  1 model `Qwen4-35B-A3B-NVFP4`, **524288 ctx PERSISTS (26th slot =
  BASELINE settled)**; `supported_reasoning_efforts` [xhigh/high/low] +
  `default_reasoning_effort: high` persist. Pin
  `Qwen3.8-35B-A3B-Distill-NVFP4` served — **41st slot**, this session
  runs on it clean. HTTPS → 000 (persistent known, HTTP-only
  binding). Watch next slot: baseline continuation (27th slot) +
  pin-served check (42nd slot); any revert to 262144 IS the anomaly.
- **w384 note (2026-12-15 10:00Z):** `/v1/models` → 200 fast (~5ms);
  1 model `Qwen4-35B-A3B-NVFP4`, **524288 ctx PERSISTS (27th slot =
  BASELINE settled)**; reasoning efforts + `default_reasoning_effort:
  high` persist. Pin `Qwen3.8-35B-A3B-Distill-NVFP4` served —
  **42nd slot**, this session runs on it clean. HTTPS → 000
  (persistent known). Watch next slot: baseline continuation (28th
  slot) + pin-served check (43rd slot); any revert to 262144 IS the
  anomaly.
- **w385 note (2026-12-15 16:00Z):** `/v1/models` → 200 fast (~5ms);
  1 model `Qwen4-35B-A3B-NVFP4`, **524288 ctx PERSISTS (28th slot =
  BASELINE settled)**; reasoning efforts + `default_reasoning_effort:
  high` persist. Pin `Qwen3.8-35B-A3B-Distill-NVFP4` served —
  **43rd slot**, this session runs on it clean. HTTPS → 000
  (persistent known). Watch next slot: baseline continuation (29th
  slot) + pin-served check (44th slot); any revert to 262144 IS the
  anomaly.

### w386 — 2026-12-15T22:00Z slot
- `/v1/models` → 200 fast. Listed model `Qwen4-35B-A3B-NVFP4`,
  **max_model_len 524288 PERSISTS — 29th slot = BASELINE settled**.
  Pin `Qwen3.8-35B-A3B-Distill-NVFP4` served — **44th slot**, this session
  runs on it clean. HTTPS → 000 (persistent known, HTTP-only binding).
  Watch next slot: 30th baseline slot + 45th pin-served slot; any revert
  to 262144 IS the anomaly.
