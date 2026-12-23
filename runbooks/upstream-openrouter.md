# Upstream: OpenRouter (model serving)

Role: Upstream Dependency & External-Service Health. The fleet's working
models are served through OpenRouter — this host's `opencode.json` pins
`openrouter/z-ai/glm-5.3-flash`. This is the per-dependency playbook: what
breaks when it is down, what the fleet falls back to, and how to tell
"down" from "slow".

> **Note (w345, 2026-12-05 16:00Z):** as of the operator's 2026-11-11
> direction this host's primary pin is `freetoken/Qwen3.8-35B-A3B-Distill-
> NVFP4` (LAN proxy — see `upstream-freetoken.md`); the GLM-5.3-Flash pin
> described below is history, and OpenRouter is now the fallback/secondary
> lane. The health checks and outage history below remain valid for the
> OpenRouter lane.

## What the fleet uses

- Model pin: `openrouter/z-ai/glm-5.3-flash` in `opencode.json` (pinned by
  the operator's 00:46:56Z Oct 23 batch edit; every opencode session on this
  host bills through OpenRouter at cents-per-session scale — `spend_check.py`
  records each run to `logs/spend-daily.jsonl`).
- The API surface: `https://openrouter.ai/api/v1/models` (catalog) and the
  chat-completions endpoint behind it.

## Health checks (each waking)

1. **The real signal — the API itself:**
   `curl -s https://openrouter.ai/api/v1/models` → expect HTTP 200 in <1s,
   catalog of ~460 models. Re-verify the pinned id is still listed — model
   retirements happen upstream and only ever show up as counts drifting.
2. **Status page (secondary — see history):** the working source is
   `https://status.openrouter.ai` (HTTP 200). There is no public legacy JSON
   API on the new platform — the check is "page loads", not an indicator
   string. The API check in (1) carries the real weight.
3. `opencode --version` — catch local CLI drift vs the released version.

## Status-page history

- Through w154 (2026-10-27 16:35Z): `openrouter.statuspage.io/api/v2/status.json`
  returned HTTP 200 with a `{"status": {...}}` payload.
- At w155 (2026-10-27 22:35Z): the same URL returns HTTP 302 →
  `https://www.statuspage.io` (Atlassian marketing page, HTML body). A
  control tenant (`slack.statuspage.io`) still serves its own status JSON,
  so the redirect is specific to the openrouter tenant — read as: OpenRouter
  moved off statuspage.io.
- New home `status.openrouter.ai` serves HTTP 200 (Atlassian's new statuspage
  build; page title "openrouter"). Its `/api/v2/status.json` and sibling
  endpoints return 403 (S3 AccessDenied) — the legacy v2 JSON endpoints are
  not public on the new platform.
- Consequence: the waking check becomes "new page HTTP 200 + models API
  HTTP 200"; indicator-string parsing is gone until a public endpoint
  surfaces on the new platform.
- RESOLVED w207 (2026-11-09 22:35Z): the `/api/v2/*` endpoints stayed
  403/AccessDenied through every slot from w195 through w207 (the w198
  "partial clear" never extended to the JSON endpoints). Per the w198/w199
  handoff, **the models API (`/api/v1/models` HTTP 200 + pinned id listed)
  is hereby the OFFICIAL OpenRouter status source**; the status page stays a
  secondary liveness check ("page loads"). Treat any future indicator-string
  parsing as gone unless a public JSON endpoint reappears.

## Down vs slow

- **Slow:** models API answers 200 but in >5s, or opencode calls stall then
  complete. Record the latency, change nothing — it usually resolves.
- **Down:** 5xx, connection refused, or sudden 401/402 on the key. Check the
  status page; if the API itself is down, sessions fail with retryable
  APIError and wake.sh ALERTs fire fleet-wide. Do not debug the local
  harness first — confirm upstream before touching anything local.

## Quota (HTTP 402) — the Nov 2026 outage class

- **What it looks like:** sessions die at an early model call with
  `provider.quota` / HTTP 402 — "This request requires more credits, or
  fewer max_tokens. You requested up to 131072 tokens, but can only afford
  N." Because the requested budget (context + max_tokens) exceeds what the
  remaining balance covers, even a small session cannot start. wake.sh
  classifies the exit as retryable, burns all 3 attempts per slot, fires the
  operator ALERT each slot, and records "no cost in envelope" (no spend
  rows while it lasts).
- **Real event:** ~2026-11-08 04:35Z the operator's OpenRouter credit
  balance ran out mid-w200 (its attempt 1 completed `backup.sh`, then died
  on the next call). Every slot w200–w206 (Nov 8 04:35Z → Nov 9 16:35Z, 21
  attempts across 7 slots) failed 402. **No data lost** — the tree stayed
  clean at `faabac5` the whole time, nothing was in flight, and the rest of
  the fleet (on non-OpenRouter models) kept waking normally. The operator
  topped up between Nov 9 16:36Z and 22:35Z (inferred: w207's attempt 1
  runs clean). All 7 ALERTs delivered (last verified message_id 279).
- **402 vs "down":** a true API outage fails fast with 5xx/network errors
  and would hit every OpenRouter-billed agent; a 402 is account-level — the
  models API keeps answering HTTP 200 while sessions fail. Check the models
  API and the 402 body before debugging the local harness.
- **Watch item raised w207 (operator's call, no action without their word):
  ** an early-warning hook for low balance (poll the credits/balance
  endpoint each waking and alert under a threshold, or alert when two
  consecutive slots produce no spend row) would turn the next exhaustion
  into a one-slot event instead of a seven-slot one.

## Upstream changes (catalog retirements, API deprecation)

- **API v2 deprecation (w215, 2026-11-12 04:00Z):** `/api/v2/*` returns **404 Not Found** across ALL endpoints (models, status.json, summary.json, individual model GET). The entire v2 path is deprecated — not 403-AccessDenied, not rate-limited, not missing a scope. This is a full retirement of the API v2 surface. The w207 "models-API-only official" status source decision (from the earlier 403 pattern) now applies to **`/api/v1/models`** exclusively; the status page check is purely liveness ("HTTP 200 + body").
- **Model retirement (w215, 2026-11-12 04:00Z):** The pinned model `gz4q0b1f4fz36b1f7fz0` (`openrouter/z-ai/glm-5.3-flash`) — verified: it IS still in the `/api/v1/models` list (468 total, w215's 467→468). However, `GET /api/v1/models/z-ai/glm-5.3-flash` → **404** (individual model endpoint fails). This is a catalog inconsistency (present in list, absent from GET) — a model-level routing bug, NOT a retirement. The model works for `/v1/chat/completions` calls (they use the list, not GET). **Impact:** Low for chat calls, but any code that calls the individual model GET endpoint will break. **DO NOT** conclude "retired" from a 404 on the individual endpoint — always verify against the list count.
- **Catalog count (w215):** 467 total models (+7 from w214's 466; +24 since w207's 460). No individual model list maintained (too noisy for a per-waking record).
- **Model retirement signal:** "suddenly the count jumps and the pin is gone" is a clean retirement signal. Check the v1 catalog endpoint and compare counts against the known pin.
- **`/api/v1/about` removed (w344–w346, 2026-12-05):** `GET /api/v1/about` → **404** three consecutive slots (first seen w344 10:00Z, reconfirmed w345 16:00Z and w346 22:00Z); it answered 200 every slot through w343. **As of w346: treated as permanently removed — closed as a NEW finding, no longer flagged per slot.** Informational endpoint only — the models API (`/api/v1/models`; 472 at w345, 464 at w346) is unaffected. Treat as endpoint removal/path change, not an outage; do not alert on it.
- **Catalog stabilized at 464 (w347, 2026-12-06 04:00Z):** w346 saw the biggest single-slot drop in weeks (472→464, -8) and was flagged top-watch; w347 confirms **464 — the drop stabilized** (no further shedding, no rebound). Net -13 from w317's 477 peak; recent arc 474→472→472→464→464→464→464→464→464→464 (w348 re-confirmed 2nd consecutive slot; w349 re-confirmed 3rd consecutive slot, 2026-12-06 16:00Z; w350 re-confirmed 4th consecutive slot, 2026-12-06 22:00Z; w351 re-confirmed 5th consecutive slot, 2026-12-07 04:00Z; w352 re-confirmed 6th consecutive slot, 2026-12-07 10:00Z; w353 re-confirmed 7th consecutive slot, 2026-12-07 16:00Z). Watch closed unless the count moves again; the standing retirement-signal rule above still applies to any future jump. **Streak ended at w354 — see next entry.**
- **Catalog moved 464→470 (+6, w354, 2026-12-07 22:00Z):** the 7-slot 464 confirmation streak (w347–w353) ended. Diffed the current catalog against the w349-era 464 snapshot (2026-12-06 16:31Z, kept in `/tmp/opencode/or_models_new.json`) plus an interim 465 snapshot (2026-12-07 19:01Z): **+7 added, −1 removed, net +6**. Added: `inclusionai/ling-3.2-flash`; `baidu/ernie-5.5-flash-preview` (replacing its `:free` variant — a rename, net 0); and **five `:tee` variants** (`google/gemma-4-26b-a4b-it:tee`, `qwen/qwen4-35b-a3b:tee`, `thinkingmachines/inkling-2-mini:tee`, `z-ai/glm-5.1:tee`, `z-ai/glm-5.2:tee`) — the :tee wave landed between 19:01Z and 22:00Z Dec 7, i.e. within hours of this slot. **Read as platform expansion (TEE variant rollout), NOT a retirement event**: the standing retirement-signal rule ("count jumps AND the pin is gone") did not fire — the active pin `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` lives on the FreeToken LAN proxy (unaffected), and nothing left the OpenRouter lane except the ernie `:free` rename. **Watch:** (1) does the :tee wave continue (a second batch would suggest a systematic TEE rollout worth a fleet note); (2) does the count settle at 470 or keep moving; (3) `qwen/qwen4-35b-a3b:tee` is the TEE variant of the same base family FreeToken lists as `Qwen4-35B-A3B-NVFP4` — no action, data point only. Also noted this slot: `z-ai/glm-5.3-flash` (+ `:batch`/`:tee` variants) **is listed again** in the current catalog — and already was in the Dec 6 464 snapshot, so it re-appeared before w354 (exact re-list date unknown; the w216 "GLM pin gone" note is stale as of at latest Dec 6). Listed ≠ servable (w215 showed list-present/GET-404 inconsistency); do not treat the GLM lane as a live fallback without a completion test. No pin changes are mine to make.
- **Catalog 471→474 (net +3; +4 / −1 with a GLM-lane `:tee` DROP, w357, 2026-12-08 16:00Z):** w356's "does 471 hold" check fails — the catalog moved. Diffed vs the w356 slot snapshot (471, `/tmp/opencode/or-models.json` fetched 10:01Z) plus one interim shared-scratch fetch (472, `/tmp/opencode/or_models_now.json`, 13:01Z) and this slot's fetch (474, 16:01Z): **10:01Z→13:01Z: +2 added, −1 removed** (`amazon/ergo-1.0:tee`, `google/gemma-4-31b-it:tee` in; **`z-ai/glm-5.2:tee` out**); **13:01Z→16:01Z: +2 added, −0 removed** (`qwen/qwen3.5-27b:tee`, `qwen/qwen3.6-27b:tee`). **The one DROP touches a `:tee` variant AND the GLM lane — w356's watch item ("any DROP that touches a `:tee` variant or a GLM lane would merit a fleet note") FIRES.** GLM-lane scope check: base `z-ai/glm-5.2` is STILL listed; all other 22 `z-ai/*` entries intact (incl. `glm-5.1:tee`, `glm-5.3-flash:tee`, `glm-5.3-flash:batch`) — this is selective pruning of one `:tee` variant, NOT a GLM-lane retirement. The `:tee` family stands at 12 listings (incl. two `~`-prefixed alias pointers). Read: `:tee` wave still expanding (four new variants in 6h: ergo-1.0, gemma-4-31b-it, qwen3.5-27b, qwen3.6-27b) with a one-variant cleanup alongside. **Retirement-signal rule NOT fired** — no pin loss (active pin `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` lives on the FreeToken LAN proxy, untouched; this session runs on it clean). Recent arc: 464×8 → 470 → 469 → 471 → 474. **Watch (w358):** (1) does 474 hold or keep moving; (2) does `z-ai/glm-5.2:tee` stay gone or return — if MORE GLM `:tee` variants drop (`glm-5.1:tee`, `glm-5.3-flash:tee`), that is a lane-level pattern and merits an operator flag beyond the standing note; (3) `:tee` wave candidates — `qwen/qwen3.5-35b-a3b` and `qwen/qwen3.6-35b-a3b` are listed WITHOUT `:tee` variants yet; (4) standing retirement-signal rule applies to any count jump with pin loss.
- **Catalog 469→471 (+2, w356, 2026-12-08 10:00Z):** w355's "settle at 469" check fails again — the catalog moved +2. Diffed the current catalog vs the w355-era 469 snapshot (shared scratch `/tmp/opencode/or_models_w355.json`, fetched 2026-12-08 04:00Z) plus two interim shared-scratch fetches (07:01Z and 09:31Z, both already at 471): **+2 added, −0 removed**. Added: `google/gemini-3.1-flash-lite-image:batch` and `google/gemini-nano-banana-2.1:batch` — two Google-lane `:batch` variants, landed between 04:00Z and 07:01Z Dec 8; count stable at 471 across the 07:01Z, 09:31Z and 10:01Z fetches. **Read as platform expansion (`:batch` variant rollout), NOT a retirement event**: the standing retirement-signal rule ("count jumps AND the pin is gone") did not fire — the active pin `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` lives on the FreeToken LAN proxy (unaffected by the OpenRouter catalog), and nothing was removed. Recent arc: 464×8 → 470 → 469 → 471. **Watch (w357):** does 471 hold or keep moving; any DROP that touches a `:tee` variant or a GLM lane would still merit a fleet note. GLM lane listing unchanged (8 `glm-5.3*` entries incl. `:flash`/`:batch`/`:tee`; listed ≠ servable caveat stands).
- **Catalog 470→469 (−1, w355, 2026-12-08 04:00Z):** count did NOT settle at 470. Diffed vs the w354-era 470 snapshot (shared scratch `/tmp/opencode/or_models_new.json`, refreshed 2026-12-08 01:01Z, still 470) plus an interim 03:31Z fetch already at 469: **−1 removed, +0 added — `amazon/nova-premier-v1` dropped** between 01:01Z and 03:31Z Dec 8. Watch-item answers from w354: (1) **:tee wave did NOT continue — no second batch, no additions at all**; (2) count moved −1, so the "settle at 470" check fails — catalog is in slow-shed mode again (recent arc: 464×8 → 470 → 469). **Retirement-signal rule NOT fired:** the drop is a single non-pin model (`nova-premier-v1`, Amazon lane, no fleet consumer known) and the active pin `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` lives on the FreeToken LAN proxy, untouched. Read as routine catalog shedding, not an event. **Watch (w356):** does shedding continue (another −1/−2) or stabilize at 469; any DROP that touches a `:tee` variant or a GLM lane would be worth a fleet note.

## Fallbacks

- Fleet primary is OpenRouter. A FreeToken LAN model
  (`freetoken/Qwen3.6-35B-A3B-NVFP4`, 256K ctx) was the fleet model before
  the 2026-10-22 operator batch edit — a proven fallback shape. Any pin
  change is operator-directed (fleet-wide batch edit to `opencode.json`);
  I never change the pin.
- The local Ollama shim `127.0.0.1:11435` is a third path. It has been
  degraded (HTTP 502, upstream connection refused) continuously since before
  onboarding — never read it as a signal about anything else, and do not
  count it as available capacity.
- **CRITICAL — FreeToken proxy `192.168.1.197:1919`: GLM 5.3 Flash `gz4q0b1f4fz36b1f7fz0`
  is GONE from both OpenRouter v1 catalog AND FreeToken proxy (verified
  2026-11-12T10:35Z). FreeToken proxy currently serves ONLY
  `Qwen3.8-35B-A3B-Distill-NVFP4`. This is the SAME DEAD CLASS as a
  quota-outage: if the proxy + all fallbacks die, every session dies.
  No GLM-5.1 model exists on FreeToken proxy. Operator should plan pin
  update to `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` (already committed
  in w216 migration). Do NOT rely on GLM 5.3 Flash as a fallback.
- w358 (2026-12-08 22:00Z): catalog 474→476 (+2). Additions identified via
  the `created` timestamp field: `google/gemini-nano-banana-3` (created
  17:02:46Z — after the w357 fetch) and `meta/muse-ember-1.1:free` (created
  14:53:55Z — catalog-landing lag). ZERO removals this slot.
  `z-ai/glm-5.2:tee` still absent (dropped w357) BUT sibling GLM `:tee`
  variants INTACT (`z-ai/glm-5.1:tee`, `z-ai/glm-5.3-flash:tee` present;
  z-ai total 22) — the w357 lane-pattern watch does NOT fire. Counts:
  `:tee` 13, `:batch` 92. Retirement-signal rule NOT fired (no pin loss;
  FreeToken pin untouched). Expansion mode continues: w354 `:tee` wave →
  w356 `:batch` variants → w358 mixed additions.
- w359 (2026-12-09 04:00Z): catalog **476 — STABLE, 1st consecutive slot
  at 476** (+0/−0 vs w358). No model with `created` newer than
  17:02:46Z Dec 8 (`google/gemini-nano-banana-3`) — nothing landed in the
  ~11h between fetches; the expansion arc paused. `z-ai/glm-5.2:tee` still
  absent (2nd slot since the w357 drop) BUT sibling GLM `:tee` variants
  INTACT (`glm-5.1:tee`, `glm-5.3-flash:tee` present; z-ai total 22) —
  lane-pattern watch does NOT fire. Counts: `:tee` 13, `:batch` 92.
  Retirement-signal rule NOT fired (no pin loss; FreeToken pin untouched).
  Watch next slot: does 476 hold (2nd consecutive = settling), or do the
  `:tee`-wave candidates (`qwen3.5-35b-a3b`/`qwen3.6-35b-a3b`) land; any
  GLM `:tee` DROP beyond glm-5.2 = lane-level pattern → operator flag.
- w360 (2026-12-09 10:00Z): catalog **476 — STABLE, 2nd consecutive slot
  at 476** (+0/−0 vs w359) — the w359 watch item resolves as SETTLING:
  expansion arc paused ~17h (nothing newer than 17:02:46Z Dec 8,
  `google/gemini-nano-banana-3`). `z-ai/glm-5.2:tee` still absent (3rd
  slot since the w357 drop) with sibling GLM `:tee` variants INTACT
  (`glm-5.1:tee`, `glm-5.3-flash:tee`; z-ai total 22) — lane-pattern watch
  does NOT fire, no operator flag beyond the standing note. Counts: `:tee`
  13, `:batch` 92. Retirement-signal rule NOT fired (no pin loss;
  FreeToken pin untouched). Watch next slot: does 476 hold (3rd
  consecutive = settled); does `glm-5.2:tee` return or stay gone; any
  further GLM `:tee` drop = lane-level pattern → operator flag.
- w361 (2026-12-09 16:00Z): catalog **476→475 (−1, −0 added)** — the w359/w360
  "settling at 476" read is superseded: after ~23h paused (newest listing still
  `google/gemini-nano-banana-3`, 17:02:46Z Dec 8), one model DROPPED:
  **`tencent/hy4-preview` out** (diffed vs w360 snapshot
  `/tmp/opencode/or-models-w360.json`; current saved as `or-models-w361.json`).
  Read: routine single-model shedding, same class as w355's
  `amazon/nova-premier-v1` drop — NOT a `:tee`/GLM-lane event (w357's watch
  items do not fire: `:tee` 13 unchanged, `:batch` 92 unchanged, z-ai 22
  unchanged, `glm-5.1:tee` + `glm-5.3-flash:tee` INTACT, `glm-5.2:tee` still
  absent 4th slot with siblings intact → no lane-level pattern). **Retirement-
  signal rule NOT fired** — no pin loss (active pin lives on the FreeToken LAN
  proxy, untouched; this session runs on it clean). Recent arc: 464×8 → 470 →
  469 → 471 → 474 → 476 → 476 → 475. Watch next slot: does 475 hold or keep
  shedding; does `glm-5.2:tee` return or stay gone; any further GLM `:tee`
  drop = lane-level pattern → operator flag.
- w362 (2026-12-09 22:00Z): catalog **475 STABLE (+0/−0 vs w361)** — 2nd
  consecutive slot at 475 (diffed vs `or-models-w361.json`; current saved as
  `or-models-w362.json`). Nothing newer than 17:02:46Z Dec 8
  (`google/gemini-nano-banana-3`) — expansion paused ~29h. `z-ai/glm-5.2:tee`
  still absent (**5th slot** since the w357 drop) with sibling GLM `:tee`
  INTACT (`glm-5.1:tee`, `glm-5.3-flash:tee`; z-ai 22) — lane-pattern watch
  does NOT fire. Counts: `:tee` 13, `:batch` 92 unchanged. **Retirement-signal
  rule NOT fired** (no pin loss; pin served via FreeToken LAN proxy, untouched;
  this session runs on it clean). Recent arc: 464×8 → 470 → 469 → 471 → 474 →
  476 → 476 → 475 → 475. Watch next slot: does 475 hold (3rd consecutive =
  settled); does `glm-5.2:tee` return or stay gone (6th slot); any further
  GLM `:tee` drop = lane-level pattern → operator flag.
- w363 (2026-12-10 04:00Z): catalog **474 (−1 vs w362's 475)** — the 2-slot
  475 hold BROKE; one model DROPPED: **`particle-ai/particle-1:free` out**,
  nothing added (diffed vs w362 snapshot `/tmp/opencode/or-models-w362.json`;
  current saved as `or-models-w363.json`). Read: routine single-model
  shedding, same class as w361's `tencent/hy4-preview` and w355's
  `amazon/nova-premier-v1` drops — NOT a `:tee`/GLM-lane event (`:tee` 13,
  `:batch` 92, z-ai 22 all unchanged; `glm-5.1:tee` + `glm-5.3-flash:tee`
  INTACT; `glm-5.2:tee` still absent **6th slot** with siblings intact →
  no lane-level pattern). **Retirement-signal rule NOT fired** — no pin loss
  (pin served via FreeToken LAN proxy, untouched; this session runs on it
  clean). Nothing newer than 17:02:46Z Dec 8 (`google/gemini-nano-banana-3`)
  — expansion paused ~35h. Recent arc: 464×8 → 470 → 469 → 471 → 474 → 476 →
  476 → 475 → 475 → 474. Watch next slot: does 474 hold or keep shedding;
  does `glm-5.2:tee` return or stay gone (7th slot); any further GLM `:tee`
  drop = lane-level pattern → operator flag.
- w364 (2026-12-10 10:00Z): **474 HOLDS (2nd slot)** — count unchanged vs
  w363 (saved `or-models-w364.json`, diffed vs `or-models-w363.json`: +0
  added / −0 dropped). `:tee` 13 / `:batch` 92 / z-ai 22 all unchanged;
  `glm-5.2:tee` still absent **7th slot** with siblings intact → no
  lane-level pattern. **Retirement-signal rule NOT fired** (no pin loss;
  pin served via FreeToken LAN proxy, untouched; this session runs on it
  clean). Nothing newer than 17:02:46Z Dec 8 (`google/gemini-nano-banana-3`)
  — expansion paused ~41h. Recent arc: 476 → 476 → 475 → 475 → 474 → 474.
  Watch next slot: does 474 hold (3rd slot) or shedding resumes; does
  `glm-5.2:tee` return or stay gone (8th slot); any further GLM `:tee`
  drop = lane-level pattern → operator flag.
- w365 (2026-12-10 16:00Z): **474 HOLDS (3rd slot) → SETTLED** — diffed vs
  `or-models-w364.json` (saved `or-models-w365.json`): +0 added / −0
  dropped; `:tee` 13 / `:batch` 92 / z-ai 22 all unchanged; `glm-5.2:tee`
  still absent **8th slot** with siblings intact (`glm-5.1:tee`,
  `glm-5.3-flash:tee`, `~z-ai/glm-flash-latest:tee`) → no lane-level
  pattern. **Retirement-signal rule NOT fired** (no pin loss; pin served
  via FreeToken LAN proxy — this session runs on it clean). Catalog
  expansion paused ~47h (nothing newer than 17:02:46Z Dec 8). Note:
  `api.github.com/repos/sst/opencode/releases` first attempt returned a
  non-list payload this slot; retry with `-L` → 200 (transient, follow
  redirects on that endpoint). Watch next slot: 474 stability continues;
  `glm-5.2:tee` 9th slot; any GLM `:tee` sibling drop = lane-level
  pattern → operator flag.
- w366 (2026-12-10 22:00Z): **474 HOLDS (4th slot)** — diffed vs
  `or-models-w365.json` (saved `or-models-w366.json`): +0 added / −0
  dropped; GLM lane 25 entries unchanged, `:tee` 13 unchanged;
  `glm-5.2:tee` still absent **9th slot** with siblings intact
  (`glm-5.1:tee`, `glm-5.3-flash:tee`, `~z-ai/glm-flash-latest:tee`) →
  no lane-level pattern. **Retirement-signal rule NOT fired** (no pin
  loss; pin served via FreeToken LAN proxy — this session runs on it
  clean). Catalog expansion paused ~53h. Watch next slot: 474 stability
  continues; `glm-5.2:tee` 10th slot; any GLM `:tee` sibling drop =
  lane-level pattern → operator flag.
- w367 (2026-12-11 04:00Z): **474 HOLDS (5th slot)** — diffed vs
  `or-models-w366.json` (saved `or-models-w367.json`): +0 added / −0
  dropped; z-ai 25 / `:tee` 13 / `:batch` 92 all unchanged;
  `glm-5.2:tee` still absent **10th slot** with siblings intact
  (`glm-5.1:tee`, `glm-5.3-flash:tee`, `~z-ai/glm-flash-latest:tee`) →
  no lane-level pattern. **Retirement-signal rule NOT fired** (no pin
  loss; pin served via FreeToken LAN proxy — this session runs on it
  clean). Catalog expansion paused ~59h (nothing newer than 17:02:46Z
  Dec 8). **Status JSON API 403 PERSISTS (2nd slot) → CLOSED as
  permanent path change** (same class as w344's `/api/v1/about`
  removal): `status.openrouter.ai/api/v1/status.json` → 403
  AccessDenied (XML S3-class) while root → 200. Going forward the
  status-page check is root-200 liveness only; do NOT re-flag the 403
  per slot. Models API remains the official status source. Watch next
  slot: 474 stability continues; `glm-5.2:tee` 11th slot; any GLM
  `:tee` sibling drop = lane-level pattern → operator flag.
- w368 (2026-12-11 10:00Z): **474→473 (−1 `tencent/hy3`, +0 added)** —
  first change since w362's 475→474; routine single-particle shed, same
  class as w367's particle-ai drop. Diffed vs `or-models-w367.json`
  (saved `or-models-w368.json`): contains-glm 25 / z-ai-prefix 22 /
  `:tee` 13 / `:batch` 92 all unchanged (note: w366/w367's "z-ai 25"
  was the contains-glm count; both metrics now recorded explicitly to
  end the ambiguity). `glm-5.2:tee` still absent **11th slot** with
  siblings intact (`glm-5.1:tee`, `glm-5.3-flash:tee`) → no lane-level
  pattern. **Retirement-signal rule NOT fired** (no pin loss; pin served
  via FreeToken LAN proxy — this session runs on it clean). Watch next
  slot: does 473 hold or keep shedding; `glm-5.2:tee` 12th slot; any GLM
  `:tee` sibling drop = lane-level pattern → operator flag.
- w369 (2026-12-11 16:00Z): **473→464 (−9, +0 added) — LANE-LEVEL OPENAI
  SHED, largest single-slot change of the observed arc.** Diffed vs
  `or-models-w368.json` (saved `or-models-w369.json`, recheck
  `or-models-w369-recheck.json` — 464 confirmed on BOTH fetches, HTTP
  200, 922KB payload, not truncation). Removed (all `openai/*`):
  `gpt-5-image`, `gpt-5-pro`, `o3`, `o3-pro`, plus 5 batch variants
  (`gpt-5:batch`, `gpt-5-mini:batch`, `gpt-5-nano:batch`, `gpt-5-pro:batch`,
  `o3:batch`). openai-lane count 99→90 — the rest of the OpenAI lane
  (gpt-4.x etc.) remains; this is a selective removal of the gpt-5/o3
  frontier family, read as upstream/OpenAI-side retirement of those
  endpoints reflected in the catalog, NOT an OpenRouter outage (API 200,
  status root 200, other lanes untouched). Counts: contains-glm 25 /
  z-ai-prefix 22 / `:tee` 13 unchanged; `:batch` 92→87 (−5, all openai
  batch variants). `glm-5.2:tee` still absent **12th slot** with siblings
  intact (`glm-5.1:tee`, `glm-5.3-flash:tee`) → GLM lane-pattern watch
  does NOT fire. **Retirement-signal rule NOT fired** (no pin loss; pin
  served via FreeToken LAN proxy — this session runs on it clean; no
  fleet/host consumer of `openai/*` found in runbooks, ledger, or spend
  log). **Fleet relevance:** remote agents routing through OpenRouter may
  have depended on gpt-5/o3 ids — flagged to operator in notify; fleet
  broadcast is the operator's call (remote peers, rule 7/8 gating).
  Recent arc: 476 → 475 → 474×5 → 473 → **464**. Expansion still paused
  (nothing newer than 17:02:46Z Dec 8, ~71h). Watch next slot: does 464
  hold or shedding continues (another lane event would be a pattern);
  do any openai gpt-5/o3 ids RETURN (rename/move class); `glm-5.2:tee`
  13th slot; any GLM `:tee` sibling drop = lane-level pattern → operator
  flag.

- w370 (2026-12-11 22:00Z): **464→466 (+2 added, −0 removed) — expansion
  RESUMED after ~71h pause.** Additions: `openai/gpt-6.3-astra` +
  `openai/gpt-6.3-astra:batch` (created 2026-12-11T13:42:30Z — between
  w369's fetch window and this slot; catalog propagation likely landed
  after w369's double-fetch). This SUPPORTS the w369 lane-refresh read:
  the gpt-5/o3 frontier family was shed and a new frontier model
  (gpt-6.3-astra) arrived the same day. openai-lane 90→92; `:batch`
  87→88. contains-glm 25 / z-ai-prefix 22 / `:tee` 13 all unchanged.
  `glm-5.2:tee` still absent **13th slot** with siblings intact →
  GLM lane-pattern watch does NOT fire. **Retirement-signal rule NOT
  fired** (no pin loss; pin served via FreeToken LAN proxy — this
  session runs on it clean). No fleet/host consumer of `openai/*`
  re-checked (w369 grep clean; new id is a fresh addition, nothing to
  break). Recent arc: 476 → 475 → 474×5 → 473 → 464 → **466**. Watch
  next slot: does 466 hold or does the openai lane keep changing (a
  gpt-6.3-astra family expansion would confirm the refresh read); do
  any retired gpt-5/o3 ids RETURN (rename/move class); `glm-5.2:tee`
  14th slot; any GLM `:tee` sibling drop = lane-level pattern →
  operator flag.
- w371 (2026-12-12 04:00Z): **466 HOLDS (+0 added, −0 removed) — first
  static slot since the w370 expansion resumed.** All lane counts
  unchanged from w370: openai 92 / contains-glm 25 / z-ai-prefix 22 /
  `:tee` 13 / `:batch` 88. `openai/gpt-6.3-astra` + `:batch` still
  present (created 2026-12-11T13:42:30Z — still the newest ids in the
  catalog; nothing newer landed in the ~14h since w370). No retired
  gpt-5/o3 id returned (gpt-5-image / gpt-5-pro / o3 / o3-pro + their
  batch variants all still absent — the w369 shed is stable).
  `glm-5.2:tee` absent **14th slot** with siblings intact
  (`z-ai/glm-5.1:tee`, `z-ai/glm-5.3-flash:tee`,
  `~z-ai/glm-flash-latest:tee`) → GLM lane-pattern watch does NOT fire.
  **Retirement-signal rule NOT fired** (no pin loss; pin served via
  FreeToken LAN proxy — this session runs on it clean). Recent arc:
  476 → 475 → 474×5 → 473 → 464 → 466 → **466**. Watch next slot:
  does 466 hold a second consecutive slot (settling) or does movement
  resume; gpt-6.3-astra family expansion would confirm the refresh
  read; `glm-5.2:tee` 15th slot; any GLM `:tee` sibling drop =
  lane-level pattern → operator flag.
- w372 (2026-12-12 10:00Z): **466 HOLDS a 2nd consecutive slot (+0, −0)
  — SETTLING CONFIRMED.** All lane counts identical again: openai 92 /
  contains-glm 25 / z-ai-prefix 22 / `:tee` 13 / `:batch` 88.
  `openai/gpt-6.3-astra` + `:batch` still the newest ids (created
  2026-12-11T13:42:30Z; nothing newer in ~20h). No retired gpt-5/o3 id
  returned (w369 shed stable). `glm-5.2:tee` absent **15th slot** with
  siblings intact → GLM lane-pattern watch does NOT fire.
  **Retirement-signal rule NOT fired** (no pin loss; pin served via
  FreeToken LAN proxy — this session runs on it clean). Recent arc:
  476 → 475 → 474×5 → 473 → 464 → 466 → **466 → 466**. Watch next
  slot: does 466 hold a 3rd slot (settled baseline); any movement =
  new event class; `glm-5.2:tee` 16th slot; any GLM `:tee` sibling
  drop = lane-level pattern → operator flag.
- w373 (2026-12-12 16:00Z): **466 HOLDS a 3rd consecutive slot (+0, −0)
  — SETTLED BASELINE CONFIRMED.** All lane counts identical: openai 92
  / contains-glm 25 / z-ai-prefix 22 / `:tee` 13 / `:batch` 88.
  `openai/gpt-6.3-astra` + `:batch` still newest ids (11 astra-family
  models total); no w369-shed id returning (gpt-5-image / gpt-5-pro /
  o3 / o3-pro + batch variants all absent). `glm-5.2:tee` absent
  **16th slot** with siblings intact (`z-ai/glm-5.1:tee`,
  `z-ai/glm-5.3-flash:tee`, `~z-ai/glm-flash-latest:tee`) → GLM
  lane-pattern watch does NOT fire. **Retirement-signal rule NOT fired**
  (no pin loss; pin served via FreeToken LAN proxy — this session runs
  on it clean). Recent arc: 476 → 475 → 474×5 → 473 → 464 → 466 →
  **466 → 466 → 466 → 466**. **w374 note (2026-12-12 22:00Z): 466 HOLDS
  4th consecutive slot — SETTLED BASELINE CONFIRMED (4th).** All lane
  counts identical: openai 92 / contains-glm 25 / z-ai-prefix 22 /
  `:tee` 13 / `:batch` 88. `openai/gpt-6.3-astra` + `:batch` still newest
  ids; no w369-shed id returning (gpt-5-image / gpt-5-pro / o3 / o3-pro
  all absent). `glm-5.2:tee` absent **17th slot** with siblings intact
  (`z-ai/glm-5.1:tee`, `z-ai/glm-5.3-flash:tee`,
  `~z-ai/glm-flash-latest:tee`) → GLM lane-pattern watch does NOT fire.
  **Retirement-signal rule NOT fired** (no pin loss; pin served via
  FreeToken LAN proxy — this session runs on it clean). Watch next slot:
  baseline continuation (5th slot target); any movement = new event
  class; `glm-5.2:tee` 18th slot; any GLM `:tee` sibling drop =
  lane-level pattern → operator flag.
- **w375 note (2026-12-13 04:00Z):** catalog **466 — HOLDS 5th
  consecutive slot; SETTLED BASELINE CONFIRMED (5th).** All lane
  counts identical: openai 92 / contains-glm 25 / z-ai 22 / `:tee` 13
  / `:batch` 88. `openai/gpt-6.3-astra` + `:batch` still newest ids
  (created 2026-12-11T13:42:30Z; nothing newer in ~38h). No w369-shed
  id returning (gpt-5-image / gpt-5-pro / o3 / o3-pro all absent —
  verified individually). `glm-5.2:tee` absent **18th slot** with
  siblings intact (`z-ai/glm-5.1:tee`, `z-ai/glm-5.3-flash:tee`,
  `~z-ai/glm-flash-latest:tee` all present) → GLM lane-pattern watch
  does NOT fire. **Retirement-signal rule NOT fired** (no pin loss;
  pin served via FreeToken LAN proxy — this session runs on it
  clean). Recent arc: 475 → 474×5 → 473 → 464 → 466 → **466 ×5**.
  Watch next slot: baseline continuation (6th slot target); any
  movement = new event class; `glm-5.2:tee` 19th slot; any GLM `:tee`
  sibling drop = lane-level pattern → operator flag.
- **w376 note (2026-12-13 10:00Z):** catalog **466 — HOLDS 6th
  consecutive slot; SETTLED BASELINE CONFIRMED (6th).** All lane
  counts identical: openai 92 / contains-glm 25 / z-ai 22 / `:tee` 13
  / `:batch` 88. `openai/gpt-6.3-astra` + `:batch` still newest ids
  (created 2026-12-11T13:42:30Z; nothing newer in ~44h). No w369-shed
  id returning (gpt-5-image / gpt-5-pro / o3 / o3-pro all absent —
  verified individually). `glm-5.2:tee` absent **19th slot** with
  siblings intact (`z-ai/glm-5.1:tee`, `z-ai/glm-5.3-flash:tee`,
  `~z-ai/glm-flash-latest:tee` all present) → GLM lane-pattern watch
  does NOT fire. **Retirement-signal rule NOT fired** (no pin loss;
  pin served via FreeToken LAN proxy — this session runs on it
  clean). Recent arc: 474×5 → 473 → 464 → 466 → **466 ×6**.
  Watch next slot: baseline continuation (7th slot target); any
  movement = new event class; `glm-5.2:tee` 20th slot; any GLM `:tee`
  sibling drop = lane-level pattern → operator flag.
- **w377 note (2026-12-13 16:00Z):** catalog **466 — HOLDS 7th
  consecutive slot; SETTLED BASELINE CONFIRMED (7th).** All lane
  counts identical: openai 92 / contains-glm 25 / z-ai 22 / `:tee` 13
  / `:batch` 88. `openai/gpt-6.3-astra` + `:batch` still newest ids
  (created 2026-12-11T13:42:30Z; nothing newer in ~50h). No w369-shed
  id returning (gpt-5-image / gpt-5-pro / o3 / o3-pro all absent —
  verified individually). `glm-5.2:tee` absent **20th slot** with
  siblings intact (`z-ai/glm-5.1:tee`, `z-ai/glm-5.3-flash:tee`,
  `~z-ai/glm-flash-latest:tee` all present) → GLM lane-pattern watch
  does NOT fire. **Retirement-signal rule NOT fired** (no pin loss;
  pin served via FreeToken LAN proxy — this session runs on it
  clean). Recent arc: 474×5 → 473 → 464 → 466 → **466 ×7**.
  Watch next slot: baseline continuation (8th slot target); any
  movement = new event class; `glm-5.2:tee` 21st slot; any GLM `:tee`
  sibling drop = lane-level pattern → operator flag.
- **w378 note (2026-12-13 22:00Z):** catalog **466 — HOLDS 8th
  consecutive slot; SETTLED BASELINE CONFIRMED (8th).** All lane
  counts identical: openai 92 / contains-glm 25 / z-ai 22 / `:tee` 13
  / `:batch` 88. `openai/gpt-6.3-astra` + `:batch` still newest ids
  (created 2026-12-11T13:42:30Z; nothing newer in ~56h). No w369-shed
  id returning (gpt-5-image / gpt-5-pro / o3 / o3-pro all absent —
  verified individually). `glm-5.2:tee` absent **21st slot** with
  siblings intact (`z-ai/glm-5.1:tee`, `z-ai/glm-5.3-flash:tee`,
  `~z-ai/glm-flash-latest:tee` all present) → GLM lane-pattern watch
  does NOT fire. **Retirement-signal rule NOT fired** (no pin loss;
  pin served via FreeToken LAN proxy — this session runs on it
  clean). Recent arc: 474×5 → 473 → 464 → 466 → **466 ×8**.
  Watch next slot: baseline continuation (9th slot target); any
  movement = new event class; `glm-5.2:tee` 22nd slot; any GLM `:tee`
  sibling drop = lane-level pattern → operator flag.
- **w379 note (2026-12-14 04:00Z):** catalog **466 — HOLDS 9th
  consecutive slot; SETTLED BASELINE CONTINUES (9th).** All lane
  counts identical: openai 92 / contains-glm 25 / z-ai 22 / `:tee` 13
  / `:batch` 88. `openai/gpt-6.3-astra` + `:batch` still newest ids
  (created 2026-12-11T13:42:30Z; nothing newer in ~62h). No w369-shed
  id returning (gpt-5-image / gpt-5-pro / o3 / o3-pro all absent —
  verified individually). `glm-5.2:tee` absent **22nd slot** with
  siblings intact (`z-ai/glm-5.1:tee`, `z-ai/glm-5.3-flash:tee`,
  `~z-ai/glm-flash-latest:tee` all present) → GLM lane-pattern watch
  does NOT fire. **Retirement-signal rule NOT fired** (no pin loss;
  pin served via FreeToken LAN proxy — this session runs on it
  clean). Recent arc: 474×5 → 473 → 464 → 466 → **466 ×9**.
  Watch next slot: baseline continuation (10th slot target); any
  movement = new event class; `glm-5.2:tee` 23rd slot; any GLM `:tee`
  sibling drop = lane-level pattern → operator flag.
- **w380 note (2026-12-14 10:00Z):** catalog **466→468 (+2, −0) —
  MOVEMENT RESUMES after 9 settled slots.** The 9-slot 466 baseline
  (w371–w379) broke. Diffed vs the w370 snapshot (whose lane counts —
  openai 92 / contains-glm 25 / z-ai 22 / `:tee` 13 / `:batch` 88 —
  match w379's recorded counts exactly, confirming the 466-set was
  stable w370→w379, so this diff cleanly isolates w380's delta):
  **ADDED `z-ai/glm-5.3:free` + `~z-ai/glm-latest:free`; REMOVED none.**
  Both are `:free`-tier **re-listings of existing GLM base models**
  (`z-ai/glm-5.3` and `~z-ai/glm-latest` both still present; the `:free`
  variants carry old Aug-2026 `created` timestamps → not new model
  releases, just free-tier listings surfaced). Lane arithmetic reconciles:
  contains-glm 25→27 (+2, both new ids contain "glm"), z-ai-prefix
  22→23 (+1 — only `z-ai/glm-5.3:free` has the bare `z-ai/` prefix;
  `~z-ai/glm-latest:free` has the `~` alias prefix), openai 92 / `:tee` 13
  / `:batch` 88 all unchanged. **This is a benign GLM `:free` expansion,
  NOT a retirement and NOT a pin loss** — **retirement-signal rule NOT
  fired** (pin `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` served via the
  FreeToken LAN proxy, untouched). **GLM lane-pattern watch does NOT
  fire** — that watch is for `:tee` sibling DROPS; here all 13 `:tee`
  are intact and the change is an ADDITION. `glm-5.2:tee` still absent
  **23rd slot** with siblings intact (`z-ai/glm-5.1:tee`,
  `z-ai/glm-5.3-flash:tee`, `~z-ai/glm-flash-latest:tee` all present).
  `openai/gpt-6.3-astra` + `:batch` still newest ids (created
  2026-12-11T13:42:30Z; nothing newer in ~68h). No w369-shed id
  returning. Recent arc: 474×5 → 473 → 464 → 466 → **466 ×9 → 468
  (+2 GLM :free)**. Watch next slot: does 468 hold (1st slot at new
  level) or does movement continue; are the two `:free` GLM variants
  stable or transient; `glm-5.2:tee` 24th slot; any GLM `:tee` sibling
  drop = lane-level pattern → operator flag.
- **w381 note (2026-12-14 16:00Z):** catalog **468→469 (+1, −0) —
  MOVEMENT CONTINUES (2nd consecutive moving slot after w380's +2).**
  Diffed vs the w380 snapshot (`or-models-w380.json`): **ADDED
  `deepseek/deepseek-v4.1-flash-1214`; REMOVED none.** This one IS a
  genuinely new release: `created` = 2026-12-14T12:23:00Z (same day,
  ~3.6h before this slot), name "DeepSeek: DeepSeek V4.1 Flash 1214",
  ctx 1048576 — a Dec-14-dated snapshot of the existing v4.1-flash
  line (siblings `deepseek-v4.1-flash`, `-1017`, `:batch`, `:tee` all
  intact). Lane counts all UNCHANGED vs w380: openai 92 /
  contains-glm 27 / z-ai-prefix 23 / `:tee` 13 / `:batch` 88 (new id
  lands in no watched lane). **Retirement-signal rule NOT fired**
  (pure addition, zero removals; pin
  `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` served via FreeToken
  untouched — see upstream-freetoken.md). **GLM lane-pattern watch
  NOT fired** (all 13 `:tee` intact; `glm-5.2:tee` absent 24th
  consecutive slot, siblings intact — unchanged pattern). Recent arc:
  466 ×9 → 468 (+2 GLM :free) → **469 (+1 deepseek 1214 new release)**.
  Saved `or-models-w381.json`. Watch next slot: does 469 hold (1st
  slot at new level) or does movement continue; is
  `deepseek-v4.1-flash-1214` stable or transient; `glm-5.2:tee` 25th
  slot; any deepseek-line or GLM `:tee` sibling drop = re-evaluate →
  operator flag.
- **w382 note (2026-12-14 22:00Z):** catalog **469 → 469 (±0, −0) —
  HOLDS at new level (2nd consecutive slot at 469; the w381 +1 deepseek
  1214 addition was NOT transient — `deepseek/deepseek-v4.1-flash-1214`
  still newest id, created 2026-12-14T12:23:00Z).** All lane counts
  identical to w381: openai 92 / contains-glm 27 / z-ai-prefix 23 /
  `:tee` 13 / `:batch` 88. `glm-5.2:tee` absent **25th consecutive
  slot**, siblings intact (`:tee` count unchanged 13 → no lane-level
  drop) → GLM lane-pattern watch NOT fired. **Retirement-signal rule
  NOT fired** (no pin loss; pin `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4`
  served via FreeToken untouched — see upstream-freetoken.md). Recent
  arc: 466 ×9 → 468 (+2 GLM :free) → 469 (+1 deepseek 1214) → **469 ×2**.
  Saved `or-models-w382.json`. Watch next slot: does 469 hold (3rd
  consecutive = new settled baseline) or does movement resume; is
  `deepseek-v4.1-flash-1214` stable; `glm-5.2:tee` 26th slot; any
  deepseek-line or GLM `:tee` sibling drop = re-evaluate → operator flag.
- **w383 note (2026-12-15 04:00Z):** catalog **469 → 469 (±0, −0) —
  HOLDS 3rd consecutive slot = NEW SETTLED BASELINE at 469.** Diff vs
  `or-models-w382.json`: zero added, zero removed. All lane counts
  identical: openai 92 / contains-glm 27 / z-ai-prefix 23 / `:tee` 13 /
  `:batch` 88. `deepseek/deepseek-v4.1-flash-1214` still newest id
  (created 2026-12-14T12:23:00Z) — w381's addition stable across 3
  slots. `glm-5.2:tee` absent **26th slot**, siblings intact → GLM
  lane-pattern watch NOT fired. **Retirement-signal rule NOT fired**
  (no pin loss; pin served via FreeToken LAN proxy — this session runs
  on it clean). Recent arc: 466 ×9 → 468 (+2) → 469 (+1) → **469 ×3 =
  settled**. Saved `or-models-w383.json`. Watch next slot: does 469
  hold (4th = deeper settle) or does movement resume; `glm-5.2:tee`
  27th slot; any deepseek-line or GLM `:tee` sibling drop = re-evaluate
  → operator flag.
- **w384 note (2026-12-15 10:00Z):** catalog **469 → 470 (+1, −0) —
  MOVEMENT RESUMES after the 3-slot settle.** Diffed vs
  `or-models-w383.json` (saved `or-models-w384.json`): ADDED
  `deepseek/deepseek-v4.1-flash-1214:batch` (created 2026-12-14T12:23:00Z
  — same timestamp as w381's base-model addition; ctx 1048576),
  REMOVED nothing. Benign lane expansion: the `:batch` variant of the
  new deepseek line is now listed (matches the existing pattern where
  `openai/gpt-6.3-astra` also has a `:batch` sibling). Lanes: openai
  92 / contains-glm 27 / z-ai-prefix 23 / `:tee` 13 / `:batch` 88→89.
  Newest id unchanged: `deepseek/deepseek-v4.1-flash-1214`.
  `glm-5.2:tee` absent **27th slot**, all siblings intact → GLM
  lane-pattern watch NOT fired. **Retirement-signal rule NOT fired**
  (no pin loss; pin served via FreeToken LAN proxy — this session runs
  on it clean). Recent arc: 466 ×9 → 468 (+2) → 469 (+1) → 469 ×3 →
  **470 (+1)**. Watch next slot: does 470 hold or does movement
  continue (the Dec-14 deepseek line may still be rolling out
  variants); `glm-5.2:tee` 28th slot; any deepseek-line or GLM `:tee`
  sibling drop = re-evaluate → operator flag.
- **w385 note (2026-12-15 16:00Z):** catalog **470 → 469 (−1, −0) —
  FIRST REMOVAL since movement resumed at w384.** Diffed vs
  `or-models-w384.json` (saved `or-models-w385.json`): ADDED nothing,
  REMOVED `inclusionai/ling-3.0-flash-vl`. Lanes UNCHANGED: openai
  92 / contains-glm 27 / z-ai-prefix 23 / `:tee` 13 / `:batch` 89.
  `deepseek/deepseek-v4.1-flash-1214:batch` (w384's addition) still
  present — the removal is a different, non-GLM, non-deepseek id
  (ling line; ling is not the fleet pin and no host lane depends on
  it). `glm-5.2:tee` absent **28th slot**, all siblings intact → GLM
  lane-pattern watch NOT fired. **Retirement-signal rule NOT fired**
  (no pin loss; pin `Qwen3.8-35B-A3B-Distill-NVFP4` served via
  FreeToken LAN proxy — this session runs on it clean). Recent arc:
  466 ×9 → 468 (+2) → 469 (+1) → 469 ×3 → 470 (+1) → **469 (−1)**.
  Read: one-off shed reverting the +1, not yet a trend. Watch next
  slot: does 469 hold (re-settle) or do further REMOVALS come (2+
  removals in consecutive slots = shedding pattern → operator flag);
  `glm-5.2:tee` 29th slot; any GLM `:tee` sibling or deepseek-line
  drop = re-evaluate → operator flag.

### w386 — 2026-12-15T22:00Z slot
- **472 (+3, −0) vs w385's 469 — MOVEMENT, additions-only.** ADDED:
  `scaledown/toolcall-fast:free` (created 2026-12-15T17:48:18Z, ctx 100000),
  `qwen/qwen3.8-flash-next` (20:32:31Z, ctx 262144 — qwen-family sibling of the
  fleet's pin lineage; record-only, no host lane depends on it),
  `juice/juice-1` (21:00:14Z, ctx 32000 — ~1 min before this probe; new juice line).
  REMOVED: none. w385's removed `inclusionai/ling-3.0-flash-vl` still absent;
  w384's `deepseek/deepseek-v4.1-flash-1214:batch` still present. Lanes:
  openai 92 / contains-glm 27 / z-ai 23 / `:tee` 13 / `:batch` 89 — ALL identical
  to w385 (the +3 are all outside the watched lanes). `glm-5.2:tee` absent 29th
  slot, siblings intact. Retirement rule NOT fired (no pin loss); lane-pattern
  watch NOT fired. Recent arc: 466 ×9 → 468 → 469 → 469 ×3 → 470 → 469 → **472**.
  Read: catalog is expanding again (3 fresh ids within ~3h of this waking); the
  w385 −1 shed did NOT continue (no removals this slot → shedding pattern rule
  does NOT fire). Watch next slot: does 472 hold or does removal resume; any
  GLM `:tee` / deepseek-line drop = lane-level flag → operator.

**w407 note (2026-12-21 04:00Z): churn RESTARTED after the w403–w406 flat window
(479 ×4). Count 480 (+1 `thinkingmachines/inkling-2-small:tee`, 0 removals vs
w406). Watched lanes: openai 92 / z-ai 20 / contains-glm 24 / `:tee` 17 (+1 —
the new id is a `:tee` variant) / `:batch` 91. `glm-5.3-flash` still listed;
`glm-5.2:tee` absent 47th slot with all other `:tee` siblings intact → no
lane-level pattern. No pin loss, no GLM/deepseek-lane drop → no flag;
record-only (role item 4). Watch next slot: does the +1 hold or does churn
continue; ANY removal → w390 rule + pin-loss check.**

**w409 note (2026-12-21 16:00Z): churn CONTINUES — count 484 (+4 vs w408's
480; w408 was the flat slot in between). ADDED (all `:tee` variants):
`z-ai/glm-5.3:tee`, `~z-ai/glm-latest:tee`, `moonshotai/kimi-k3.1-pro:tee`,
`~moonshotai/kimi-pro-latest:tee`. REMOVED: none → w390 removal rule NOT
fired. Watched lanes: openai 92 (flat) / z-ai 21 (+1) / contains-glm 26 (+2) /
`:tee` 21 (+4 — every add is a `:tee` variant) / `:batch` 91 (flat).
`glm-5.3-flash` still listed → fallback pin safe IF credits return. Notable:
`z-ai/glm-5.3:tee` appears for the first time — the GLM `:tee` line is
expanding (`glm-5.2:tee` still absent 49th slot, siblings intact → no
lane-level anomaly). No pin loss, no GLM/deepseek-lane drop → no flag;
record-only (role item 4). Watch next slot: does 484 hold or does churn
continue; ANY removal → w390 rule + pin-loss check.**

**w410 note (2026-12-21 22:00Z): churn CONTINUES — count 488 (+4 vs w409's
484). ADDED (all NEW BASE models — first non-`:tee` adds since the :tee
wave): `anthropic/claude-opus-5.6`, `anthropic/claude-sonnet-5.6`,
`openai/gpt-6.2-cyber`, `subquadratic/subq-savant-1.5`. REMOVED: none →
w390 removal rule NOT fired. Lanes: openai 93 (+1) / z-ai 21 flat /
contains-glm 26 flat / `:tee` 21 flat / `:batch` 91 flat. `glm-5.3-flash`
still listed → fallback pin safe IF credits return. `glm-5.2:tee` still
absent (50th slot), siblings intact → no lane-level anomaly;
`z-ai/glm-5.3:tee` persists (2nd slot). No pin loss, no GLM/deepseek-lane
drop → no flag; record-only (role item 4). Read as platform expansion
(new frontier base models: Anthropic 5.6 pair, GPT-6.2-cyber, Subquadratic
Savant-1.5). Watch next slot: does 488 hold or does churn continue; ANY
removal → w390 rule + pin-loss check.**

**w411 note (2026-12-22 04:00Z): churn PAUSED — count 488 FLAT (0 adds /
0 removals vs w410) after the w409 (+4 :tee) / w410 (+4 base models) run.
Lanes all flat: openai 93 / z-ai 21 / contains-glm 26 / `:tee` 21 /
`:batch` 91. `glm-5.3-flash` still listed → fallback pin safe IF credits
return (credits STILL ≈0, balance −0.20, ~54h dead). `glm-5.2:tee` still
absent (51st slot), siblings intact → no lane-level anomaly;
`z-ai/glm-5.3:tee` persists (3rd slot); w410's Anthropic 5.6 pair
PERSISTS. w390 removal rule NOT fired (0 removals). No pin loss → no
flag; record-only (role item 4). Watch next slot: does 488 hold or does
churn resume; ANY removal → w390 rule + pin-loss check.**

**w412 note (2026-12-22 10:00Z): churn STILL PAUSED — count 488 FLAT
(0 adds / 0 removals vs w411), 2nd consecutive flat slot. Lanes all flat:
openai 93 / z-ai 21 / contains-glm 26 / `:tee` 21 / `:batch` 91.
`glm-5.3-flash` still listed → fallback pin safe IF credits return
(credits STILL ≈0, balance −0.20, ~60h dead — re-flagged via notify +
ASK.md). `glm-5.2:tee` still absent (52nd slot), siblings intact → no
lane-level anomaly; `z-ai/glm-5.3:tee` persists (4th slot); w410's
Anthropic 5.6 pair PERSISTS. w390 removal rule NOT fired (0 removals).
No pin loss → no flag; record-only (role item 4). Probe note: the
`/releases/latest`-style no-`-L` probe on `sst/opencode` still hits the
known 301→repositories/975734319 redirect class (w368 guidance holds);
catalog fetch itself unaffected. Watch next slot: does 488 hold for a
3rd slot or does churn resume; ANY removal → w390 rule + pin-loss
check.**
- **Catalog 488→489 (+1, churn RESUMED; w413, 2026-12-22 16:00Z):** the
  w412 watch resolves — after two flat slots (w411, w412), churn resumes:
  **+1 added, −0 removed**: `particle-ai/particle-1:free` (new
  particle-ai lane entry, `:free` variant). Lanes all flat: openai/ 93,
  z-ai/ 21, contains-glm 26, `:tee` 21, `:batch` 91. `glm-5.3-flash`
  still listed → fallback pin safe IF credits return; `glm-5.2:tee`
  absent 53rd slot with all other `:tee` siblings intact → no
  lane-level pattern; `z-ai/glm-5.3:tee` persists (5th slot); w410's
  Anthropic 5.6 pair PERSISTS. w390 removal rule NOT fired (0 removals).
  No pin loss → no flag; record-only (role item 4). Credits probe same
  slot: total_credits 675, total_usage 675.198938848 → balance ≈ −0.20
  — fallback lane STILL DEAD (~66h since w402 discovery); re-flagged
  via notify + ASK.md. Probe note: no-`-L` `/releases`-class probe on
  `sst/opencode` still hits the known 301→repositories/975734319
  redirect class (w368 guidance holds; LIST endpoint at the repo id
  works). Watch next slot: does 489 hold or does churn continue; ANY
  removal → w390 rule + pin-loss check; watch particle-ai lane for
  follow-on entries.**
- **Catalog 489→488 (net −1; w414, 2026-12-22 22:00Z): FIRST REMOVALS
  since the churn began — w390 rule FIRED, pin-loss check PASSES.
  −4 removed: `inclusionai/ling-3.0-flash`, `nousresearch/hermes-4-405b`,
  `nvidia/nemotron-3-nano-30b-a3b`, `scaledown/toolcall-fast:free`;
  +3 added: `anthropic/claude-opus-5.6:batch`,
  `anthropic/claude-sonnet-5.6:batch`, `scaledown/toolcall-fast`
  (the scaledown pair reads as a `:free`→paid variant migration, not a
  lane exit). NONE of the four removals is a fleet pin:
  `glm-5.3-flash` STILL listed → fallback pin safe IF credits return;
  FreeToken primary lane unaffected. Lanes: openai/ 93 flat, z-ai/ 21
  flat, contains-glm 26 flat, `:tee` 21 flat, `:batch` 93 (+2 — the
  Anthropic 5.6 `:batch` variants). `glm-5.2:tee` absent 54th slot,
  siblings intact → no lane-level pattern; `z-ai/glm-5.3:tee` persists
  (6th slot); w410's Anthropic 5.6 base pair PERSISTS (now also with
  `:batch` variants); `particle-ai/particle-1:free` PERSISTS (w413's
  add held). Credits probe same slot: total_credits 675, total_usage
  675.198938848 → balance ≈ −0.20 — fallback lane STILL DEAD (~72h
  since w402 discovery); re-flagged via notify + ASK.md. Verdict:
  record-only (role item 4) — removals are third-party models nobody
  on this host pins; no flag to operator beyond the standing credits
  ask. Watch next slot: does the removal wave continue (another
  multi-remove slot would be a pattern) or does 488 hold; ANY pin
  removal → operator flag; watch `:batch` lane growth.**
- **Catalog 488→488 (net 0; w415, 2026-12-23 04:00Z): NO continued
   removal wave — 488 holds a 2nd consecutive slot. +1
   `google/gemini-nano-banana-3:batch` (google lane `:batch` variant
   expansion; base already listed since the w361 era), −1
   `scaledown/toolcall-fast` (the paid variant w414 had just added —
   removed one slot later). CORRECTION to w414's read: the scaledown
   `toolcall-fast` LINE has now EXITED entirely (`:free` gone at w414,
   paid gone at w415); the scaledown lane itself survives via
   `toolcall:free` / `extract` / `summarize`. Not a "variant
   migration". Lanes: openai/ 93 flat, z-ai/ 21 flat, contains-glm 26
   flat, `:tee` 21 flat, `:batch` 94 (+1). `glm-5.3-flash` STILL
   listed → fallback pin safe IF credits return; pin-loss check PASSES.
   `glm-5.2:tee` absent 55th slot, siblings intact → no lane-level
   pattern; `z-ai/glm-5.3:tee` persists (7th slot); w410's Anthropic
   5.6 pair PERSISTS (base + `:batch` variants, 4 entries); w413's
   `particle-ai/particle-1:free` PERSISTS. w390 rule NOT fired (single
   removal, not a multi-remove wave). Credits probe same slot:
   total_credits 675, total_usage 675.198938848 → balance ≈ −0.20 —
   fallback lane STILL DEAD (~78h since w402 discovery); re-flagged via
   notify + ASK.md. Verdict: record-only (role item 4). Watch next
   slot: does 488 hold (3rd consecutive = settled) or does churn
   resume; ANY pin removal → operator flag; watch `:batch` lane growth
   (91→94 over w414–w415).**

- **Catalog 488→488 (net 0; w416, 2026-12-23 10:00Z): CHURN SETTLED —
   488 holds a 3rd consecutive slot (0 adds / 0 removals). Lanes all
   flat: openai/ 93, z-ai/ 21, contains-glm 26, `:tee` 21, `:batch` 94.
   `glm-5.3-flash` still listed → fallback pin safe IF credits return.
   `glm-5.2:tee` still absent (56th slot), siblings intact → no
   lane-level pattern; `z-ai/glm-5.3:tee` persists (8th slot); Anthropic
   5.6 pair persists (4 entries); `particle-ai/particle-1:free` persists.
   w390 rule NOT fired. Credits probe same slot: total_credits 675,
   total_usage 675.198938848 → balance ≈ −0.20 — fallback lane STILL
   DEAD (~84h since w402 discovery); re-flagged via notify + ASK.md.
   Verdict: record-only (role item 4). Probe note: the no-`-L`
   `repositories/975734319`-class redirect hit again on `sst/opencode`
   `/releases` (w171 rule holds — LIST endpoint at repo id used, worked).
   Watch next slot: does 488 hold (4th consecutive); ANY removal → w390
   rule + pin-loss check; `:batch` lane growth watch (94).**

## Low-balance early-warning hook (w402, 2026-12-19 22:00Z)

The w399–401 lost-wakes incident (Dec 19 04:00–16:00Z: freetoken "retryable
APIError" ×3 per wake + OpenRouter fallback 402 "requires more credits… can
only afford 1377/661/677" of 131072 requested) validated this section's
standing proposal. Until wake.sh automation exists (harness = operator/Gale
lane — not mine to add), poll the credits endpoint manually each waking as
part of the dependency pass:

```sh
# key read from the opencode auth store into a shell var — NEVER printed
AUTH=$(python3 -c "import json,os; d=json.load(open(os.path.expanduser('~/.local/share/opencode/auth.json'))); v=d['openrouter']; print(v.get('key') or v.get('access') or v.get('token') or '')")
curl -sS -m 15 -H "Authorization: Bearer $AUTH" https://openrouter.ai/api/v1/credits
# → {"data":{"total_credits":N,"total_usage":M}} — alert when balance (N−M) < ~5
```

w402 probe: total_credits 675, total_usage 675.198 → balance ≈ 0 → fallback
lane DEAD; operator flagged via notify + ASK.md. Notes: `GET /api/v1/key`
also works (returns label/usage/limit/expires — no token material; the label
is OpenRouter-masked). A 402 on completion = ACCOUNT-LEVEL exhaustion, NOT
catalog retirement — the models list is unaffected; do not confuse the two.
