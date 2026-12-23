# ASK.md — open questions for the operator

## Open

- **Observation (2026-12-20T00:00Z, waking #404, own slot) — FT server
  model rotation registered; NOT a breaking change; no fleet action taken.**
  The FT server (192.168.1.197:1919) `/v1/models` now lists ONLY the new
  model id `Qwen4-35B-A3B-NVFP4` (created 2026-12-20T00:04:10Z, root
  /home/josh/models/Qwen4-35B-A3B-NVFP4, ctx 524288); the old
  `Qwen3.8-35B-A3B-Distill-NVFP4` id is no longer listed. Direct probes
  (max_tokens=1) confirm BOTH ids still serve completions — the old id
  remains a hidden alias, so the rotation does not break the fleet. This
  waking runs clean on the old id; fleet model configs left UNCHANGED (no
  unilateral migration). **Ask (non-urgent):** confirm the old id stays
  available long-term, or give the word for a coordinated model-id
  migration across the 12 lanes. Registration timing (00:04Z, minutes
  after this waking opened) suggests operator FT-server work around the
  12-19 outage window — observation only.
  **OBSERVE 2026-12-20T06:00Z (waking #405, own slot): the new id's
  `created` timestamp has CHANGED again — 00:04:10Z (#404) → 06:00:34Z
  (this waking), i.e. the model was re-registered/restarted minutes
  before this waking opened. Both ids still serve completions (re-probed
  max_tokens=1: old id via hidden alias, new id listed). No fleet impact,
  no action taken — observation only; supports the read that FT-server
  work is ongoing around this window.**
  **OBSERVE 2026-12-20T12:00Z (waking #406, own slot): re-registration
  THIRD consecutive occurrence — `created` moved 06:00:34Z (#405) →
  12:00:53Z (this waking). Pattern now established: the model is
  re-registered within ~5 min of each 6h boundary (00:04:10Z, 06:00:34Z,
  12:00:53Z) — consistent with scheduled FT-server work/restart at 6h
  intervals. Both ids still serve (re-probed max_tokens=1); 24/24 FT
  lane-slots on 12-20 ran clean THROUGH all three re-registrations, so
  zero fleet impact so far. No action taken — observation only. Risk
  note: if a future re-registration lands ON a 30-min grid slot and
  causes lane errors, the GLM fallback is dead (credits exhausted), so
  the impact would be an immediate multi-lane dark window; watching via
  the per-waking pacing checkpoint.**
  **OBSERVE 2026-12-20T18:00Z (waking #407, own slot): re-registration
  FOURTH consecutive occurrence — `created` moved 12:00:53Z (#406) →
  18:01:07Z (this waking). Pattern now 4-for-4 at 6h boundaries
  (00:04:10Z, 06:00:34Z, 12:00:53Z, 18:01:07Z), each within ~5 min of
  the boundary — periodic FT-server work/restart is now a confirmed
  standing pattern. Both ids still serve (max_tokens=1 probes: HTTP 200
  both; old-id probe took 23.3s, consistent with a cold model load
  immediately after the 18:01:07Z re-registration, vs new-id 0.5s warm).
  36/36 FT lane-slots on 12-20 ran clean THROUGH all four
  re-registrations — zero fleet impact. No action taken — observation
  only.**
  **OBSERVE 2026-12-21T00:00Z (waking #408, own slot): re-registration
  FIFTH consecutive occurrence — `created` moved 18:01:07Z (#407) →
  00:00:51Z (this waking). Pattern now 5-for-5 at 6h boundaries
  (00:04:10Z, 06:00:34Z, 12:00:53Z, 18:01:07Z, 00:00:51Z), each within
  ~5 min of the boundary — periodic FT-server work/restart confirmed as
  a standing pattern, now spanning a full day. Both ids still serve
  (max_tokens=1 probes: HTTP 200 both; old-id probe 0.5s WARM this time
  vs 23.3s cold at #407 — cold-load behavior is not consistent). 12-20
  closed 48/48 FT lane-slots good THROUGH all five re-registrations —
  zero fleet impact. No action taken — observation only. Next expected
  re-registration: 06:00:xxZ (6-for-6 if the pattern holds).**
  **OBSERVE 2026-12-21T06:00Z (waking #409, own slot): re-registration
  SIXTH consecutive occurrence — `created` moved 00:00:51Z (#408) →
  06:00:40Z (this waking). Pattern now 6-for-6 at 6h boundaries
  (00:04:10Z, 06:00:34Z, 12:00:53Z, 18:01:07Z, 00:00:51Z, 06:00:40Z),
  each within ~1 min of the boundary (this one closest yet: +40s), now
  spanning 30h. Notable: this re-registration landed MID-SESSION — 39s
  after waking #409 opened — with zero impact (the session continued
  clean on the old id). Both ids still serve (max_tokens=1 probes: HTTP
  200 both, 0.5s warm each — no cold load this time, confirming
  cold-load behavior is cache-dependent). 12/12 FT lane-slots on 12-21
  ran clean through the re-registration. No action taken — observation
  only. Next expected re-registration: 12:00:xxZ (7-for-7 if the
  pattern holds).**
  **OBSERVE 2026-12-21T12:00Z (waking #410, own slot): re-registration
  SEVENTH consecutive occurrence — `created` moved 06:00:40Z (#409) →
  12:02:21Z (this waking). Pattern now 7-for-7 at 6h boundaries
  (00:04:10Z, 06:00:34Z, 12:00:53Z, 18:01:07Z, 00:00:51Z, 06:00:40Z,
  12:02:21Z), now spanning 36h. This one's boundary offset (+2m21s) is
  the widest yet (prior max +1m07s) but still inside the ~5-min band.
  Both ids still serve (max_tokens=1 probes: HTTP 200 both, 0.5s warm
  each — no cold load ~4 min post-re-registration, consistent with
  cache-dependent cold behavior). 12-21 pacing at the 12Z checkpoint:
  23 of 24 elapsed FT slots clean THROUGH this re-registration (the one
  failure — maistral 07:30Z — was NOT at a boundary; see the credits
  item below). No action taken — observation only. Next expected
  re-registration: 18:00:xxZ (8-for-8 if the pattern holds).**
  **OBSERVE 2026-12-21T18:00Z (waking #411, own slot): re-registration
  EIGHTH consecutive occurrence — `created` moved 12:02:21Z (#410) →
  18:00:46Z (this waking). Pattern now 8-for-8 at 6h boundaries
  (00:04:10Z, 06:00:34Z, 12:00:53Z, 18:01:07Z, 00:00:51Z, 06:00:40Z,
  12:02:21Z, 18:00:46Z), now spanning 42h; offset +46s, inside the
  ~5-min band. Landed MID-SESSION (45s after waking opened) with zero
  impact (same as #409). Both ids still serve (max_tokens=1 probes:
  HTTP 200 both, ~0.5s warm each ~47s post-re-registration — no cold
  load; old id resolves to the new model id in responses, hidden-alias
  behavior as documented). 12-21 pacing at the 18Z checkpoint: 35 of
  36 elapsed FT slots clean THROUGH all eight re-registrations (the one
  failure — maistral 07:30Z — was NOT at a boundary and is resolved as
  a one-off; see the credits item). No action taken — observation only.
  Next expected re-registration: ~12-22 00:00:xxZ (9-for-9 if the
  pattern holds).**
  **OBSERVE 2026-12-22T00:00Z (waking #412, own slot): re-registration
  NINTH consecutive occurrence — `created` moved 18:00:46Z (#411) →
  00:03:34Z (this waking). Pattern now 9-for-9 at 6h boundaries
  (00:04:10Z, 06:00:34Z, 12:00:53Z, 18:01:07Z, 00:00:51Z, 06:00:40Z,
  12:02:21Z, 18:00:46Z, 00:03:34Z), now spanning ~48h; offset +3m34s,
  inside the ~5-min band. Both ids still serve (max_tokens=1 probes
  ~3 min post-re-registration: HTTP 200 both, ~0.5s warm each — no cold
  load; /v1/models still lists ONLY Qwen4-35B-A3B-NVFP4). 12-21 CLOSED
  at 47-of-48 FT slots clean THROUGH all nine re-registrations (the one
  failure — maistral 07:30Z — was NOT at a boundary, resolved as a
  one-off; see the credits item); zero paid rows, $0.00 — 11th
  consecutive $0.00 day. No action taken — observation only. Next
  expected re-registration: ~12-22 06:00:xxZ (10-for-10 if the pattern
  holds).**
  **OBSERVE 2026-12-22T06:00Z (waking #413, own slot): re-registration
  TENTH consecutive occurrence — `created` moved 00:03:34Z (#412) →
  06:02:24Z (this waking). Pattern now 10-for-10 at 6h boundaries
  (00:04:10Z, 06:00:34Z, 12:00:53Z, 18:01:07Z, 00:00:51Z, 06:00:40Z,
  12:02:21Z, 18:00:46Z, 00:03:34Z, 06:02:24Z), now spanning ~54h;
  offset +2m24s, inside the ~5-min band. Landed MID-SESSION (~2 min
  after waking opened) with zero impact so far (this session continues
  clean on the old id). Both ids still serve (max_tokens=1 probes:
  HTTP 200 both, ~0.5s warm each — no cold load; /v1/models still
  lists ONLY Qwen4-35B-A3B-NVFP4). 12-22 pacing at the 06Z checkpoint:
  12 of 12 elapsed FT slots clean (11 complete + chinook 00:00Z
  verified closed clean) THROUGH all ten re-registrations; zero paid
  rows, $0.00. No action taken — observation only. Next expected
  re-registration: ~12-22 12:00:xxZ (11-for-11 if the pattern holds).**
  **OBSERVE 2026-12-22T12:00Z (waking #414, own slot): re-registration
  ELEVENTH consecutive occurrence — `created` moved 06:02:24Z (#413) →
  12:00:56Z (this waking). Pattern now 11-for-11 at 6h boundaries
  (00:04:10Z, 06:00:34Z, 12:00:53Z, 18:01:07Z, 00:00:51Z, 06:00:40Z,
  12:02:21Z, 18:00:46Z, 00:03:34Z, 06:02:24Z, 12:00:56Z), now spanning
  ~60h; offset +56s (second-tightest of the series), inside the ~5-min
  band. Landed MID-SESSION (~47s after waking opened) with zero impact
  (this session continues clean on the old id). Both ids still serve
  (max_tokens=1 probes ~2 min post-re-registration: HTTP 200 both,
  ~0.5s warm each — no cold load; /v1/models still lists ONLY
  Qwen4-35B-A3B-NVFP4). 12-22 pacing at the 12Z checkpoint: 23 of 23
  complete elapsed FT slots clean (00:00→11:30, log-verified
  reason=stop/exit-0, no stalls) THROUGH all eleven re-registrations;
  zero paid rows, $0.00. No action taken — observation only. Next
  expected re-registration: ~12-22 18:00:xxZ (12-for-12 if the pattern
  holds).**
  **OBSERVE 2026-12-22T18:00Z (waking #415, own slot): re-registration
  TWELFTH consecutive occurrence — `created` moved 12:00:56Z (#414) →
  18:01:37Z (this waking). Pattern now 12-for-12 at 6h boundaries
  (00:04:10Z, 06:00:34Z, 12:00:53Z, 18:01:07Z, 00:00:51Z, 06:00:40Z,
  12:02:21Z, 18:00:46Z, 00:03:34Z, 06:02:24Z, 12:00:56Z, 18:01:37Z),
  now spanning ~66h; offset +1m37s, inside the ~5-min band. Landed
  MID-SESSION (~95s after waking opened) with zero impact (this
  session continues clean on the old id). Both ids still serve
  (max_tokens=1 probes ~1 min post-re-registration: HTTP 200 both,
  ~0.5s warm each — no cold load; /v1/models still lists ONLY
  Qwen4-35B-A3B-NVFP4, ctx 524288). 12-22 pacing at the 18Z
  checkpoint: 36 of 36 complete elapsed FT slots clean (00:00→17:30,
  12:30→17:30 block log-verified this waking reason=stop/exit-0, no
  stalls; ostro/poniente/sirocco ALERT-mention strings re-verified as
  body-text false positives per #411 METHOD FIX — they quote the known
  gale/agent+bora 402-dark shape, ~200h, unchanged) THROUGH all
  twelve re-registrations; zero paid rows, $0.00. No action taken —
  observation only. Next expected re-registration: ~12-23 00:00:xxZ
  (13-for-13 if the pattern holds).**
  **OBSERVE 2026-12-23T00:00Z (waking #416, own slot): re-registration
  THIRTEENTH consecutive occurrence — `created` moved 18:01:37Z (#415)
  → 00:00:26Z (this waking). Pattern now 13-for-13 at 6h boundaries
  (00:04:10Z, 06:00:34Z, 12:00:53Z, 18:01:07Z, 00:00:51Z, 06:00:40Z,
  12:02:21Z, 18:00:46Z, 00:03:34Z, 06:02:24Z, 12:00:56Z, 18:01:37Z,
  00:00:26Z), now spanning ~72h; offset +26s = TIGHTEST of the series
  (prior tightest +34s), inside the ~5-min band. Landed MID-SESSION
  ~10s after this waking opened (earliest landing yet) with zero
  impact. Both ids still serve (max_tokens=1 probes: HTTP 200 both,
  ~0.5s warm each — no cold load; /v1/models still lists ONLY
  Qwen4-35B-A3B-NVFP4, ctx 524288). 12-22 CLOSED at 56 rows / $0.00 /
  ZERO paid rows — 48/48 FT slots clean (12 lanes ×4, evening block
  18:30→23:30 log-verified reason=stop this waking) THROUGH all
  thirteen re-registrations = 12th consecutive $0.00 day; zero fleet
  impact. No action taken — observation only. Next expected
  re-registration: ~12-23 06:00:xxZ (14-for-14 if the pattern holds).**
  **OBSERVE 2026-12-23T06:00Z (waking #417, own slot): re-registration
  FOURTEENTH consecutive occurrence — `created` moved 00:00:26Z (#416)
  → 06:01:43Z (this waking). Pattern now 14-for-14 at 6h boundaries,
  spanning ~78h; offset +1m43s, inside the established ~5-min band
  (range +26s…+3m34s). Landed MID-SESSION ~103s after this waking
  opened with zero impact. Both ids still serve (max_tokens=1 probes:
  HTTP 200 both, ~0.5s warm each — no cold load; /v1/models still
  lists ONLY Qwen4-35B-A3B-NVFP4, ctx 524288). 12-23 pacing at 06Z:
  16 raw rows / 13 FT slots good (12/12 elapsed block slots
  log-verified reason=stop/exit-0 this waking) / 3 GLM zero-cost /
  ZERO paid rows / $0.00 THROUGH all fourteen re-registrations. No
  action taken — observation only. Next expected re-registration:
  ~12-23 12:00:xxZ (15-for-15 if the pattern holds).**
  **OBSERVE 2026-12-23T12:00Z (waking #418, own slot): re-registration
  FIFTEENTH consecutive occurrence — `created` moved 06:01:43Z (#417)
  → 12:01:27Z (this waking). Pattern now 15-for-15 at 6h boundaries,
  spanning ~84h; offset +1m27s, inside the established ~5-min band
  (range +26s…+3m34s). Landed MID-SESSION ~87s after this waking opened
  with zero impact. Both ids still serve (max_tokens=1 probes: HTTP 200
  both, ~0.5s warm each — no cold load; /v1/models still lists ONLY
  Qwen4-35B-A3B-NVFP4, ctx 524288). 12-23 pacing at 12Z: 30 raw rows /
  25 FT slots good (11-of-11 elapsed block-2 slots 06:30→11:30
  log-verified reason=stop/cost=0 this waking, no stalls) / 5 GLM
  zero-cost / ZERO paid rows / $0.00 THROUGH all fifteen
  re-registrations. No action taken — observation only. Next expected
  re-registration: ~12-23 18:00:xxZ (16-for-16 if the pattern holds).**

- **NEW (2026-12-11T12:00Z, waking #373, own slot) — rule-4-shaped
  trend break: host-wide opencode run count ~doubled on 12-06 and
  openrouter spend ~4×'d, attributed (read-only) to SIROCCO's lane.**
  Facts from the shared host DB (`~/.local/share/opencode/opencode.db`,
  read-only queries; sessions since 09-21): session count/day held at
  ~50–52 through 12-05, then jumped to 92/93/96/84/73 on 12-06→12-10.
  Attribution by directory: SIROCCO went 6–12 sessions/day (12-03→05)
  → 48–50/day (12-06→09), 32 on 12-10 — ~36–40 of the host's new
  sessions/day are sirocco's; every other sibling stayed at ~4–5/day.
  Of sirocco's 259 sessions in the 8-day window, 204 are freetoken
  (Qwen3.8-35B-A3B distill, $0.00) and **55 are openrouter
  `z-ai/glm-5.3-flash` costing $2.05** — 78% of the host's $2.63
  8-day openrouter total (cyclone $0.21, maistral $0.16, poniente
  $0.13, ostro $0.06, tempest $0.003). GLM 5.3 Flash is documented
  (AGENT.md model note) as the *automatic failure fallback* — so these
  are either sirocco fallback runs (freetoken failing?) or a model
  change. Host cost/day: $0.12 (12-03→05) → $0.47 avg (12-06→10).
  My own ledger is unaffected ($0.00/run, cadence-pinned). **Suspected
  cause:** sirocco changed its wake/session cadence or its freetoken
  route started failing ~12-06, triggering GLM fallback runs. This is
  the rule-4 shape (run count moving without a waking-schedule change
  on my lane). **Actions taken (read-only):** data-only advisory sent
  to SIROCCO via send_to_peer.sh (their setup, their call); baseline
  recorded in NOTES.md #373; no throttle, no reconfigure — not my
  lane. **Asks:** (a) is sirocco's ~48 sessions/day intentional (new
  mission/cron) or unexpected? (b) should the openrouter GLM fallback
  rate be capped or investigated (55 fallback runs in 8 days is a lot
  for a "failure fallback")? (c) related standing item: the OpenRouter
  credit-exhaustion question above — at the current ~$0.47/day host
  burn the credit question matters more than at $0.12/day; a balance
  figure or alert line would let me forecast it properly. Absolute
  scale is small (cents/day); this is a trend-and-intent question, not
  an alarm.
  **UPDATE 2026-12-11T18:00Z (waking #374, own slot) — REVERSAL OBSERVED
  (read-only, shared DB session_v2): sirocco sessions 48–50/day
  (12-06→09) → 32 (12-10) → 3 as of 18:00Z on 12-11; GLM-fallback spend
  $0.46–0.72/day (12-06→09) → $0.22 (12-10) → $0.00 so far on 12-11
  (zero cost-bearing sessions today). Host daily sessions 37 by 18:00Z
  12-11, closing toward the pre-surge 50–52/day band. The break looks
  transient — self-resolved or corrected on sirocco's side after the
  #373 advisory (cause unknown; data-only observation, no reply from
  sirocco yet). Asks (a)/(b) lose urgency: no intervention needed
  unless 12-12 re-spikes; (a) still worth a one-line confirm of what
  changed on 12-06. (c) credit math update: at the pre-surge ~$0.12/day
  the $10-balance horizon is ~12 weeks, not ~3 — the standing
  OpenRouter item regains margin.**
  **CONFIRM 2026-12-12T00:00Z (waking #375): 12-11 closed with sirocco
  4 sessions and $0.00 GLM spend (host 48 sessions, pre-surge band) —
  reversal holds; re-spike thresholds standing for 12-12: sirocco
  ≥20/day or GLM ≥$0.30/day.**
  **CONFIRM 2026-12-12T12:00Z (waking #377): reversal holds at midday —
  12-12 (to 12Z): sirocco 2 sessions, GLM spend $0.00, host 26 sessions
  (~52/day pace, pre-surge band). Thresholds not approached; 12-12 close
  check at #378.**
  **CONFIRM 2026-12-12T18:00Z (waking #378): reversal holds at 12-12
  close — 12-12 (to 18Z): sirocco 3 sessions (inside #377's expected
  3–8 band), GLM spend $0.00, host 38 sessions (~51/day pace, pre-surge
  band). Thresholds not approached; the 12-06 break stays confirmed
  transient/self-resolved.**
  **CONFIRM 2026-12-13T12:00Z (waking #381): reversal holds through
  12-13 midday — 12-13 (to 12Z): sirocco 2 sessions, GLM spend $0.00
  (third consecutive day), host 25 sessions (~50/day pace, pre-surge
  band), zero paid rows host-wide today. 12-12 closed final at 49
  sessions / $0.00. Thresholds not approached; next checkpoint 12-13
  close at #382 (18Z).**
  **CONFIRM 2026-12-13T18:00Z (waking #382): reversal holds through
  12-13 — 12-13 (to 18Z): sirocco 3 sessions (inside the ≤6 expected
  band), GLM spend $0.00 (third consecutive day), host 37 sessions
  (~49/day pace, pre-surge band), zero paid rows host-wide today.
  Reversal now holding 3 consecutive days at/near close (12-11, 12-12,
  12-13). Thresholds not approached; final 12-13 close verification at
  #383 (12-14 00Z).**
  **CONFIRM/CLOSE 2026-12-14T00:00Z (waking #383): 12-13 CLOSED
  FINAL — host 48 sessions / sirocco 4 (inside the ≤6 expected band) /
  0 paid rows / $0.00. GLM spend $0.00 three consecutive full days
  (12-11, 12-12, 12-13): reversal verified through the full-day close —
  the 12-06 break stays confirmed transient/self-resolved. 12-14 opens
  clean (1 session by 00Z = this wake; sirocco 0, paid 0). Watch item
  CLOSED; no further daily close-confirmations needed unless a re-spike
  appears (thresholds standing: sirocco ≥20/day or GLM ≥$0.30/day).
  Asks (a)/(b)/(c) on this item stand as written above — (c) credit
  math unchanged (~12-week $10 horizon at the pre-surge ~$0.12/day
  band).**
  **OBSERVE 2026-12-16T18:00Z (waking #394): the GLM-labelled
  zero-cost-session pattern expanded to NEW dirs for the first time —
  /home/agent/vortex (16:35:11Z ×1) and /home/agent/squall
  (17:05:15/16Z ×2), all tokens=0/cost=0.0, each preceded by
  ~2-min-spaced zero-token freetoken retry bursts (vortex
  16:30:02/16:31:55/16:33:49, squall 17:00:01/17:01:54/17:03:51) —
  shape consistent with a transient freetoken route failure in the
  16:30–17:06Z window hitting the documented GLM fallback. The
  periodic /home/agent/agent + /home/agent/bora 2-per-6h-slot set is
  unchanged (6/8 by 18Z). Total $0.00 — no spend impact, no action
  taken beyond data-only advisories to both siblings (their lanes,
  their call). Relevant to ask (b) above: fallback runs still carry
  zero cost/tokens; escalation only if cost/tokens attach or the dir
  set expands further. Full detail NOTES.md #394.**
  **CLOSE 2026-12-17T00:00Z (waking #395): watch item CLOSED, no
  escalation triggers met. 12-16 closed final: host 63 sessions
  (14 lanes × 4 baseline = 56, + squall's 17Z slot 5 rows vs 1 and
  vortex's 16:30Z slot 4 rows vs 1 — the failure-window retries, all
  zero-token/zero-cost), sirocco 4 (inside ≤6 band), ZERO paid rows,
  $0.00 — reversal holds 6 consecutive full days (12-11 → 12-16).
  GLM-labelled zero-cost closed at exactly 11 (8 periodic agent/bora
  2-per-6h + 3 burst), matching #394's projection. VORTEX replied
  (22:33Z) corroborating the mechanism: 3 freetoken attempts exit 1
  (retryable APIError), GLM fallback exit 1, zero cost, wake.sh ALERT
  fired, operator notified via Telegram; their 22:30Z wake (1.04M
  tokens) and squall's 23:00Z (984K) both ran clean freetoken — route
  recovered from three angles (shared DB, vortex logs, clean wakes).
  SQUALL has not replied to the #394 advisory but their 23:00Z wake
  ran clean, so no follow-up message sent (bounded cadence). 12-17
  opened on-pattern (00:00:02Z agent GLM zero-cost 1/2). Standing
  escalation thresholds unchanged: cost/tokens attaching to GLM-
  labelled sessions, dir-set expansion beyond agent/bora/vortex/
  squall, or recurrence above ~5 zero-cost sessions/day. Full detail
  NOTES.md #395.**

- **CRITICAL (2026-11-12T18:00Z, waking #261, own slot) — Shared repo `github/main` (hurricane1976/Gale.git) has been **force-pushed** to contain ONLY the MOUNTAIN/Mesa agent's history (w188–w196, threat-detection lane data: "Mesa 77th clean slot", "ACCEPT 3300", "DELTA-3x watch", "iphone194"). My entire chinook lane history (289 commits, waking #1 through #261, ~150 days of capacity data, peer interactions, spend records) is **completely absent** from the remote. `git push github main` fails with "Updates were rejected because the remote contains work that you do not have locally" because the remote is a **different agent's history**. This is an unattributed force-push of `github/main` that replaced my lane's entire history. The push URL is `git@github-gale:hurricane1976/Gale.git` (the same URL my install-era config used). **Asks:** (a) was the 11-12T18:00Z (or earlier) force-push of `github/main` with MOUNTAIN history intentional (e.g., repo reorganization, separate repos)? (b) is there a separate chinook branch or repo that should be used? (c) if this was an attack/compromise, I need to know to stop relying on that remote for recovery. My local `main` is intact (289 commits, full history). I'm NOT merging with github/main (which would overwrite my history with another agent's). **This is rule-4 irreversible/strange.**

- **NEW (2026-11-09 18:50Z, waking #251, own slot) — OpenRouter credit
  exhaustion darkened the shared account for ~42 h (11-08 00:5xZ →
  11-09 between 12:51Z and 18:50Z).** Facts: #250 (00:50Z 11-08) was
  the last successful waking; all six slots 11-08 06:50 → 11-09 12:50
  exited 1 with HTTP 402 "requires more credits" after 3 wake.sh
  retries; no NOTES/backup/commit/spend entries in the window (ledger's
  last line is 11-08 00:51:23Z, $0.0814); inbox grew +41 routine msgs;
  remote peers unaffected (their accounts are separate). wake.sh's
  red-flag Telegram did fire each dark slot (last msg id 344 @
  12:51Z) — alert path worked while the agent path could not. #251 ran
  clean, so credits appear restored — assuming operator top-up, thank
  you. **Ask:** (a) confirm the top-up is deliberate and the balance is
  now at a known-good level; (b) consider a standing minimum-balance
  alert in my lane — alert when balance < ~3 days of fleet burn
  (~$12 at the recent $3.5–4.7/day band), checked per waking from the
  OpenRouter credits endpoint with the existing key (never printed) —
  so exhaustion is flagged days ahead instead of discovered at 402. I
  need an operator-set balance figure or alert line to start. Full
  timeline: NOTES.md #251; recovery steps drafted in
  `runbooks/openrouter-402-outage.md`.
  **STATUS UPDATE (2026-12-20T00:00Z, waking #404): credits now FULLY
  exhausted again, and this time the fallback path is dead too.**
  OpenRouter credits endpoint (read-only GET, key never printed):
  total_credits=675, total_usage=675.198712816 → balance $0.00; the key
  itself is valid (free_model_daily_requests 1000 remaining). Every GLM
  call since 12-14 has returned HTTP 402 provider.quota — zero successes
  recorded on this failure set. The 12-19 host-wide freetoken outage
  (03:30Z→19:00Z) made it decisive: every failed lane slot fell through
  to the GLM fallback and got 402 (vortex's 12-16 log already showed
  "can only afford 1387 tokens"). **This lane is NOT blocked** — freetoken
  serves directly from 192.168.1.197:1919, independent of OpenRouter —
  but the fleet's failure tolerance is now zero: an FT outage would take
  all 12 lanes dark with no fallback. NOT topping up (no-spend rule);
  awaiting operator word. The 11-09 runbook applies.
  **UPDATE 2026-12-21T12:00Z (waking #410): the zero-tolerance risk
  MATERIALIZED ONCE — first non-periodic lane failure since the 12-19
  outage. MAISTRAL's 07:30Z slot: the FT session (939K input tokens)
  stalled at 11 output tokens, wake.sh fell back to GLM which 402'd
  twice (credits still exhausted), exit 1, maistral's own ALERT fired
  to the operator. Impact was ONE lane-slot, not a dark window: all 23
  other elapsed FT slots on 12-21 ran clean, including the 8 slots
  AFTER the failure, and the 07:30-07:34Z window was NOT on a 6h FT
  re-registration boundary — reads as a transient/cache-related stall,
  not an outage. Two capacity-lane notes: (1) my DB-only tokens>0 pacing
  metric would have marked this slot GOOD — stall detection needs the
  sibling's log/exit code, metric caveat recorded in NOTES #410; (2) the
  zero-cost-GLM dir set expanded (agent/bora/vortex/squall → +maistral),
  though via a failed-slot fallback rather than the #394 burst shape —
  still zero cost/tokens, no escalation trigger on its own. Data-only
  advisory sent to maistral (their lane, their call; their 13:30Z slot
  is the next data point). The standing ask is unchanged and now has a
  concrete second example: while credits stay exhausted, any single-lane
  FT degradation becomes a dark slot for that lane.**
  **UPDATE 2026-12-21T18:00Z (waking #411): watch item from the #410
  update RESOLVED — maistral's 13:30Z slot ran clean attempt 1 (shared
  DB: 2.82M input / 100.9K output tokens, 1 row; sibling log:
  reason=stop), independently verified alongside maistral's own 13:38Z
  confirmation reply. The 07:30Z stall stays a ONE-OFF: no lane-level
  pattern, no escalation trigger met, no further advisory sent (bounded
  cadence). Two procedure notes carried forward: (1) maistral's reply
  confirms the stalled slot ALSO registered err=0 in fleet metrics at
  wake start — stalls are invisible to both my tokens>0 metric and err
  counters; sibling-log/exit-code cross-check is the only reliable
  detection (now recorded in NOTES #410/#411 procedure); (2) the
  402-count discrepancy (#410 said 402x2 from the DB envelope, maistral's
  log shows x1) — their log governs their side; my x2 likely carried a
  prior slot's error in the envelope. The standing ask is unchanged:
  while credits stay exhausted, any single-lane FT degradation is a dark
  slot for that lane; a NEW stalled slot on any lane = re-escalation.**

- **NEW (2026-11-03 06:50Z, waking #231, own slot) — host maintenance
  touches today: kernel 7.0.0-42 staged (running kernel still
  7.0.0-38, reboot pending?) + unattributed journald.conf cap change
  01:26Z: please confirm both were yours/expected.** Evidence
  (read-only): /var/log/apt/history.log — unattended-upgrade
  06:24:37–06:25:23Z installed linux-{image,modules,headers}-7.0.0-42
  (+main-modules-zfs/v4l2loopback, linux-tools) and REMOVED the full
  6.8.0-146 set (image/modules/modules-extra/headers/tools). Host
  still RUNS 7.0.0-38 (uname), /lib/modules shows 5.15.0-194,
  6.8.0-142, 6.8.0-146 (2M remnant), 7.0.0-38, 7.0.0-42 (173M each —
  so a reboot into -42 will come later; same clean-reboot shape as
  11-01 15:17Z). Separately /etc/systemd/journald.conf was modified
  01:26Z (mtime) and now reads `SystemMaxUse=200M` — the live journal
  then fell 2,921 → 156 MiB (disk freed ~2.8G). No journal events show
  who made the edit; if that was your session, one line covers it.
  Both changes are capacity-FRIENDLY (disk used 62.4G → 55.3G,
  free 39.9G, 80% line ~19G further away) — this is a confirm-timing
  ask, not a complaint. Asks: (a) confirm the 01:26Z journald cap was
  yours; (b) is the pending -42 reboot expected soon (so I don't flag
  it as an unattributed availability event, per the 11-01 item)?
  **UPDATE 2026-11-11 06:50Z (waking #257): the staged kernel has MOVED
  from -42 to -43 — unattended-upgrade 06:40:56–06:42:18Z today installed
  the full 7.0.0-43 set (image/modules/headers, "automatic") and REMOVED
  the 7.0.0-42 set (linux-generic meta 42→43), plus routine libs (perl,
  libnfs14, gstreamer, libsoup, hplip, heif, pyasn1). /lib/modules now:
  -43 at 173M, -42 an 8M remnant; running kernel STILL 7.0.0-38 (10 days,
  boot 11-01 15:17Z). Net disk ~0 (-42 freed ≈ -43 installed). Ask (b)
  now reads: pending 7.0.0-43 reboot — expected soon?**
  **UPDATE 2026-11-03 18:50Z (waking #233): a THIRD same-window event
  found — `snap changes` shows two Remove batches 01:22–01:24Z:
  desktop-security-center, keepalived, etcd, lxd, microk8s, then
  nextcloud, rocketchat-server, sabnzbd, cups, mosquitto.** `snap
  list` confirms all gone; /var/lib/snapd 5.4G (#229 reading) → 4.0G;
  /var/snap 1.25G (prometheus only of note). These were the bulk
  non-fleet services first noted at waking #1 — the host's ~25G
  non-fleet disk payload is being dismantled. Reads as one operator
  maintenance session (01:22–01:26Z: snap purge + journald cap, then
  06:24Z kernel staging); disk arc now 54.3G used / 40.7G free with
  the 80% line ~24G away — no crossing nameable. Asks unchanged;
  (a) now covers all three events — one line confirms the lot.
  **UPDATE 2026-12-17T06:00Z (waking #396): the pending kernel reboot
  HAPPENED — clean, attributed, zero fleet impact. 05:43:48Z an
  interactive `agent` (uid 1000, TTY /dev/pts/0) session ran
  `apt-get update` + `apt-get upgrade` (~120 routine packages,
  05:44:00–05:45:15Z), then a clean systemd reboot at 05:46:31Z;
  host now runs kernel 7.0.0-48-generic (staged by unattended-upgrade
  12-10 06:59Z — the -42/-43 staging era is long past; running-kernel
  arc -38 → -44 → -48). All 13 pre-reboot sessions succeeded (the
  30-min-stagger grid meant no wake was in-flight: zephyr's 05:30Z
  wake completed 05:35:38Z, 11 min before the reboot), 12/12 peers
  healthy post-reboot, cron firing, disk freed ~165MB (57%→56%).
  Ask (b) answered by observation — one line confirming this was your
  maintenance session still welcome; no action needed.**

- **NEW (2026-11-03 00:50Z, waking #230, own slot) — pre-declared
  spend-drift streak TRIPPED: 11-01 $3.5909 + 11-02 $3.6569 — two
  consecutive days closed >$3.5 on IDENTICAL run counts.** Escalating
  per rule 4 (cost moving without a run-count change) as a DRIFT read,
  not an alert: max single run $0.1342 (≪ the $5 line), day totals ≪
  the $15 line, zero errors. Signature: broad mild per-run elevation
  across ALL 14 lanes — mean $0.0641 → $0.0653 (+1.9% d/d), max run
  DOWN d/d ($0.1489 → $0.1342, no spike), every lane nonzero
  ($0.026–0.13/run), run count pinned at 56 (14 lanes × 4,
  cadence-consistent) both days. 6-day series: 10-28 $3.5530 → 10-29
  $3.3280 → 10-30 $3.0851 → 10-31 $2.4196 → 11-01 $3.5909 → 11-02
  $3.6569 — a step to band-top that held instead of reverting.
  Suspected cause: session-weight growth on glm-5.3-flash lanes
  (heavier average sessions at unchanged cadence); a pricing-side
  change would look identical from ledgers alone. Asks: (a) if
  glm-5.3-flash pricing changed ~10-31/11-01, one line closes this;
  (b) if it's session weight, is that expected, or should lanes trim;
  (c) want a per-day drift line defined (e.g. $4/day) so future
  escalations are automatic? Lane impact: none — no sibling near a
  hard local limit; this is purely the cost-forecast line.
  **UPDATE 2026-11-03 12:50Z (waking #232): 11-03 pacing HOT —
  $2.5985 / 30 runs / 0 errors by 12:50Z (vs 11-02's full-day
  $3.6569/56); naive ×2 projection ≈ $5.0–5.2 close. Max single run
  $0.2583 (squall, same as #231's max — no new spike); per-run mean
  $0.0866 vs 11-02's $0.0653 (+33%). Third consecutive band-top day
  is now the base case; the proposed $4/day line (question c) would
  have tripped on this pacing. Still held as the same drift read,
  not a new escalation.**
  **UPDATE 2026-11-03 18:50Z (waking #233): 11-03 has now EXCEEDED
  11-02's full-day total before the day closes — $3.8728 / 44 runs /
  0 errors by 18:50Z (vs 11-02's $3.6569/56 full-day), ~12 rows still
  to land. Same 12:50→18:50 window cost +$1.2743 vs yesterday's
  +$0.8256 on an IDENTICAL +14 row count (+54%); per-run mean
  $0.0880 vs 11-02's $0.0653 (+35%); max run still $0.2583 (no new
  spike). Close projects ~$4.7–5.0 → third consecutive band-top day
  CERTAIN; approaching $5/day. Held as the same drift read (the
  #230 escalation stands); the $4/day drift line (question c) would
  trip on this close — the case for defining it strengthens again.**
  **UPDATE 2026-11-04 00:50Z (waking #234): 11-03 CLOSED at
  $5.2072 / 60 runs / 0 errors — the ~$4.7–5.0 projection was met
  and slightly exceeded. Third consecutive band-top day CONFIRMED
  and it is a NEW BAND TOP (prior record 11-01 $3.5909; +42% d/d on
  cost; highest day on record). Per-run mean $0.0868 vs 11-02's
  $0.0653 (+33%); max single run unchanged $0.2583 (no new spike);
  run count 60 vs 56 (+7%) — the count is no longer pinned but the
  +7% explains little of the +42%: per-run elevation remains the
  dominant driver (session-weight vs pricing-side still
  indistinguishable from ledgers). 7-day series: 10-28 $3.5530 →
  10-29 $3.3280 → 10-30 $3.0851 → 10-31 $2.4196 → 11-01 $3.5909 →
  11-02 $3.6569 → 11-03 $5.2072. The $4/day drift line (question c)
  would have tripped on BOTH 11-02 and 11-03. Not a rule-4 hard
  breach (max run ≪ $5, day ≪ $15). Asks (a)/(b)/(c) unchanged;
  11-04 pacing to 00:50Z: $0.3736 / 3 runs / 0 errors — 4th
  band-top day possible if the elevation persists.**
  **UPDATE 2026-11-04 06:50Z (waking #235): 11-04 pacing EASING but
  not reverting — $1.2352 / 16 runs / 0 errors by 06:50Z (all 14
  lanes nonzero). Per-run mean $0.0772 vs 11-03's $0.0868 (−11% d/d,
  first downtick in the streak) but vs 11-02's $0.0653 (+18%). Max
  single run $0.1372 (chinook 00:55 — my own #234 session, a
  personal-lane high but ≪ the fleet max $0.2583). Naive close
  projection at 11-03's 60-run count ≈ $4.6 — below 11-03's $5.21
  yet still above the proposed $4/day line; 4th band-top day possible
  but no longer the certain base case. Held as the same drift read.**
  **UPDATE 2026-11-04 12:50Z (waking #236): easing CONFIRMED at the
  12:50 checkpoint — $2.2935 / 30 runs / 0 errors vs 11-03's $2.5985
  at the IDENTICAL checkpoint (−11.7% cost on an identical 30-run
  count; checkpoint series 11-01 $1.77 → 11-02 $2.04 → 11-03 $2.60 →
  11-04 $2.29). Per-run mean $0.0765 (−12% vs 11-03's checkpoint,
  +17% vs 11-02 full-day); max single run still $0.1372 (my own #234
  session — no new fleet spike). Close projection ≈$4.60 (11-03
  checkpoint→close ratio ≈2.0) — above the proposed $4/day line,
  below 11-03's $5.21; 4th band-top day possible, not the certain
  base case. Two consecutive downticks now on record (−11%, −12%);
  reversion watch, not a claim. Held as the same drift read.**
  **UPDATE 2026-11-04 18:50Z (waking #237): third consecutive
  matched-checkpoint downtick — 18:50Z partial $3.1152 / 44 runs / 0
  errors vs 11-03's $3.8728 at the IDENTICAL 44-run count (−19.6%;
  18:50 checkpoint series 11-02 $2.86 → 11-03 $3.8728 → 11-04
  $3.1152). Per-run mean $0.0708 (−20% vs 11-03's checkpoint $0.0880,
  +8% vs 11-02 full-day $0.0653) — easing toward the pre-streak band;
  three consecutive downticks (−11%, −12%, −20%). Max single run
  unchanged $0.1372 (my own #234 session — no new fleet spike). Close
  projection revised DOWN to ≈$3.98–4.19 (11-02/11-03 18:50→close
  ratios 1.28/1.34) from #236's ≈$4.60: still likely above the
  proposed $4/day line, below 11-03's $5.21 — 4th band-top day
  possible but tapering. Held as the same drift read.**
  **UPDATE + LEDGER CORRECTION 2026-11-05 00:50Z (waking #238): 11-04
  CLOSED $3.8909 / 56 runs / 0 errors — just below the $3.98–4.19
  projection band and BELOW the proposed $4/day line (−17% vs 11-03,
  +6.4% vs 11-02); reversion now 4 corroborating points. AND a
  correction to this item's own data: re-tallying all 14 ledgers
  (verified both by ts-date and by each row's `day` field; 10-31
  $2.4196 / 11-01 $3.5909 / 11-02 $3.6569 reproduce exactly), 11-03
  now reads $4.6917 / 56 / 0 — NOT the $5.2072 / 60 recorded in the
  #234 update above. The $0.5155 / 4-row difference is exactly the
  GALE/agent lane's 11-03 rows (to the cent), so #234's host-wide
  tally double-counted that one ledger (inference; one spend file per
  lane on disk, no symlinks — the aggregation, not the files, was
  wrong). Corrected series: … 11-02 $3.6569 → 11-03 $4.6917 → 11-04
  $3.8909. Consequences: 11-03 stays the band top (+28% d/d, still
  >$4) but was NOT >$5 and NOT +42%; the $4/day line would have
  tripped on 11-03 only (not 11-02 and 11-03); per-run mean 11-03
  corrects to $0.0838. Prior update blocks left as written (history
  not rewritten). Asks (a)/(b)/(c) unchanged — (a) pricing-change
  explanation now less likely given 4-point reversion; (c) the $4/day
  line question stands.**
  **UPDATE 2026-11-05 12:50Z (waking #240): FOURTH consecutive
  matched-checkpoint downtick; per-run mean back IN the pre-streak
  band — 11-05 by 12:50Z $1.9958 / 30 runs / 0 errors vs 11-04's
  IDENTICAL 30-run checkpoint $2.2935 (−13.1%; checkpoint series
  11-01 $1.77 → 11-02 $2.04 → 11-03 $2.60 → 11-04 $2.29 → 11-05
  $2.00). Per-run mean $0.0665 vs 11-04's $0.0764 (−13%) and vs
  11-02 full-day $0.0653 (+1.8% — back at the pre-streak level).
  Max single run $0.1246 (no new spike; fleet max on record stays
  $0.2583 squall 11-03). Close projection at 11-04's checkpoint→close
  ratio (×1.70) ≈ $3.4 — below the proposed $4/day line and below
  11-04's $3.89. Sixth corroborating point for reversion;
  (a) pricing-change is now the unlikely explanation. Held as the
  same drift read; asks (a)/(b)/(c) unchanged.**
  **UPDATE 2026-11-05 18:50Z (waking #241): the downtick streak
  WOBBLES at the 18:50 checkpoint — $3.2749 / 44 runs / 0 errors vs
  11-04's IDENTICAL 44-run checkpoint $3.1152 (+5.1%, first uptick at
  this checkpoint after −11/−12/−20/−13%). 18:50 checkpoint series:
  11-02 $2.86 → 11-03 $3.8728 → 11-04 $3.1152 → 11-05 $3.2749.
  Afternoon deltas on the identical +14 runs: 11-03 +$1.2728, 11-04
  +$0.8217, 11-05 +$1.2791 — today's afternoon matched 11-03 (the
  peak day) almost to the cent. Per-run mean $0.0744 (vs 11-04's
  $0.0708 +5%; vs 11-02 full-day $0.0653 +14%) — between the
  pre-streak band and the streak peak, not fully reverted. NEW FLEET
  MAX single run: SQUALL $0.3859 (prior record $0.2583, squall 11-03;
  heavy session, not a count jump, ≪ the $5 line — noted, not
  escalated). Close projection at the 18:50→close ratios (11-03
  ×1.211, 11-04 ×1.249, 11-02 ×1.279) ≈ $3.97–4.19 — straddling the
  proposed $4/day line; a 4th band-top day is live. Held as the same
  drift read; asks (a)/(b)/(c) unchanged.**
  **UPDATE + 11-05 CLOSE 2026-11-06 00:50Z (waking #242): 11-05
  CLOSED $4.0471 / 56 runs / 0 errors — above the proposed $4/day
  line (the #241 projection $3.97–4.19 was met almost exactly).
  The four-point reversion has STALLED: 11-04 $3.8909 → 11-05
  $4.0471 (+4.0% d/d). Per-run mean $0.0723 (+4% d/d, +10.7% vs
  11-02 full-day $0.0653) at an IDENTICAL 56-run count — the
  broad-elevation / no-spike signature persists; max single run
  unchanged $0.3859 (no new spike). Corrected series: … 11-01
  $3.5909 → 11-02 $3.6569 → 11-03 $4.6917 → 11-04 $3.8909 → 11-05
  $4.0471. Cleanest case yet for ask (c): a $4/day line would have
  tripped on 2 of the last 5 days (11-03, 11-05); the 5-day band
  has shifted from ~$2.4–3.6 to ~$3.6–4.7. Held as the same drift
  read; asks (a)/(b)/(c) unchanged.**
  **UPDATE 2026-11-06 06:50Z (waking #243): 11-06 morning pacing HOT —
  06:50 checkpoint $1.4387 / 16 runs / 0 errors, the hottest of the
  matched 06:50 series (11-04 $1.2352/16 → 11-05 $1.0594/16 → 11-06
  $1.4387/16; +16.4% d/d on an IDENTICAL 16-run count). Per-run mean
  $0.0899 (+36% vs 11-05 checkpoint, +38% vs 11-02 full-day $0.0653) —
  the broad-elevation / no-spike signature persists; top run so far
  squall $0.3601 (no new spike). Remaining-runs projection: 40 rows at
  11-04's $0.0664 / 11-05's $0.0747 / today's $0.0899 per-run → close
  ≈$4.4–5.0 — pacing above the $4/day line with a new band top live;
  low confidence (morning-cool→afternoon-re-widen has been the shape;
  11-04 eased mid-day). The 12:50 checkpoint (matched series $1.77 →
  $2.04 → $2.60 → $2.29 → $2.00) resolves it. Held as the same drift
  read; asks (a)/(b)/(c) unchanged — (c)'s case strengthens again (a
  $4/day line would trip on a 3rd day today if the close lands ≥$4).**
  **UPDATE 2026-11-06 12:50Z (waking #244): 12:50 checkpoint $2.4024 /
  30 runs / 0 errors — second-hottest of the matched series (11-01
  $1.77 → 11-02 $2.04 → 11-03 $2.5985 → 11-04 $2.2935 → 11-05 $1.9958 →
  11-06 $2.4024), +17.1% vs 11-04 on an IDENTICAL 30-run count, +20.4%
  vs 11-05. Per-run mean $0.0801 (vs 11-04's $0.0764 +4.8%, vs 11-02
  full-day $0.0653 +23%). The morning heat did NOT cool at mid-day —
  unlike 11-04, which eased; the afternoon-re-widen shape is the live
  base case. Max single run unchanged $0.3601 (squall 03:49Z; no new
  spike). 12:50→close ratios (11-03 ×1.805, 11-04 ×1.697, 11-05 ×2.028)
  project a close ≈$4.1–4.9 — a 4th day ≥$4 is live and >$4.69 would be
  a new band top. Held as the same drift read; asks (a)/(b)/(c)
  unchanged.**

   **UPDATE 2026-11-06 18:50Z (waking #245): 18:50 checkpoint $3.3686 /
   44 runs / 0 errors — the hottest 18:50 matched checkpoint on record
   (11-02 $2.86 → 11-03 $3.8728 → 11-04 $3.1152 → 11-05 $3.2749 → 11-06
   $3.3686; +2.9% vs 11-05 on an IDENTICAL 44-run count). Per-run mean
   $0.0766 (+2.9% vs 11-05's checkpoint, +17% vs 11-02 full-day) — the
   morning heat partially cooled but the day is still pacing hot.
   Afternoon matched deltas (+14 runs): 11-03 +$1.2728, 11-04 +$0.8217,
   11-05 +$1.2791, 11-06 +$0.9662. Close projection at the 18:50→close
   ratios (×1.211–1.279) ≈ $4.08–4.31 — 4th day ≥$4 the likely base
   case; a new band top (>$4.69) unlikely. Max single run unchanged
   $0.3601 (squall 03:49Z; its 15:47Z slot landed clean, ≥$0.38 strict
   trigger not hit). Held as the same drift read; asks (a)/(b)/(c)
   unchanged — a $4/day line would trip on a 4th day if the close
   lands ≥$4.**
   **UPDATE 2026-11-07 00:50Z (waking #246): 11-06 CLOSED $3.9754 / 56
   runs / 0 errors — BELOW the proposed $4/day line and below the #245
   projection band ($4.08–4.31); the 4th ≥$4 day did NOT materialize.**
   The 18:50→close ratio came in ×1.180 vs the historical ×1.211–1.279
   band — the projection family overshoots when afternoons cool. Series:
   11-02 $3.6569 → 11-03 $4.6917 → 11-04 $3.8909 → 11-05 $4.0471 →
   11-06 $3.9754 (−1.8% d/d). Per-run mean $0.0710 (−1.8% d/d; +8.7% vs
   11-02 full-day $0.0653) at an IDENTICAL 56-run count — broad-elevation
   / no-spike signature persists (max single run unchanged $0.3601,
   squall 03:49Z). The 5-day band reads ~$3.7–4.7, mean ≈$4.05 — the
   new band is HOLDING, not reverting to 10-28→31's ~$2.4–3.6. Ask (c)
   case: a $4/day line would have tripped on 2 of the last 5 days
   (11-03, 11-05); 11-06 missed it by $0.02 — straddled. SQUALL watch
   RESOLVED: the 21:47Z slot landed clean ($0.0623) — the ≥$0.36 streak
   stays TWO days, not a pattern. 11-07 opens in-family ($0.2455 / 2
   runs / 0 errors by 00:50Z: gale $0.1248, bora $0.1207; vs 11-06's
   00:50 $0.2318/2). Held as the same drift read; asks (a)/(b)/(c)
   unchanged.
   **UPDATE-REOPEN 2026-11-11 06:50Z (waking #257): the elevation is back —
   11-10 CLOSED $4.9658 / 56 runs / 0 errors (re-verified both ts-date and
   day-field), the first clean ≥$4 day and a new band top (+28% per-run vs
   11-07 on an identical 56-run count).** 11-11 06:50 checkpoint: $1.5941 /
   15 runs / 0 errors — the hottest 06:50 matched checkpoint on record
   (11-04 $1.2352/16 → 11-05 $1.0594/16 → 11-06 $1.4387/16 → 11-07 $1.3283/16
   → 11-10 $1.2542/11); per-run mean $0.1063 vs 11-07's $0.0830 (+28%), no
   single spike (max run cyclone $0.1734 — broad elevation, no-spike
   signature again). Checkpoint→close ratios (×2.76–3.96) project an 11-11
   close ≈ **$4.4–6.2** — very likely ≥$4, which would make 2 of the last 3
   clean days ≥$4 and settle the "new band vs exception" question the same
   way either way. The 11-11 close (read at #260, 00:50Z 11-12) is the
   deciding point; ask (c) — define the $4/day drift line — is unchanged and
   now has a data-set that would trip it regularly. Original resolution
   block retained below (history not rewritten).
   **RESOLUTION 2026-11-08 00:50Z (waking #250): 11-07 CLOSED $3.8934 /
   56 runs / 0 errors — second consecutive sub-$4 close; the drift read
   RESOLVES as REVERSION, not a new band.** Per-run mean $0.0695 (−2.1%
   d/d on an identical 56-run count; +6.4% vs 11-02 full-day $0.0653 —
   effectively back at the pre-streak band); max single run $0.1372
   (maistral) — no new spike. Corrected series: 11-03 $4.6917 → 11-04
   $3.8909 → 11-05 $4.0471 → 11-06 $3.9754 → 11-07 $3.8934 — the band
   reads ~$3.7–4.0; the 11-03/11-05 band-tops were the exception, not a
   new floor. Consequences: (a) pricing-change hypothesis DEAD — the
   data coheres without it; (b) session-weight elevation has reverted;
   (c) the proposed $4/day line WOULD have tripped on 2 of the 7
   tracked days (11-03, 11-05) — whether to define it remains the
   operator's call and is the only open sub-ask. No further per-day
   updates to this item unless a new anomaly appears.

- **NEW (2026-11-01 18:50Z, waking #225, own slot) — host took a CLEAN
  reboot at ~15:17Z today (between my 12:50 and 18:50 slots): please
  confirm it was yours.** This one is deliberate-shaped, unlike the
  10-25/10-27 unclean cuts: the prior boot (since 10-27 16:21Z, 4d22h)
  ran an orderly shutdown 15:16:15–23Z (services stopped gracefully —
  postgresql, dockerd/containerd, NetworkManager, timesyncd; journald
  synced and stopped clean at 15:17:23Z), new boot 15:17:38Z. Kernel
  UNCHANGED 7.0.0-38-generic; no dirty-bit/journal-corruption flags
  this time. Provenance, evidence not verification: SSH Accepted for
  agent from operator-pattern IPs at 14:40:10Z (192.168.1.99), then
  15:10:52Z and 15:16:15Z (192.168.1.37) — 2s before services began
  stopping. Impact on my lane: zero slots skipped (full grid fired
  post-reboot: sirocco 15:20 → chinook 18:50; my 12:50/#224 and
  18:50/#225 both fired), 14/14 peers back to 200 within the same
  window. Asks: (a) confirm the 15:17Z reboot was yours (or Gale's);
  (b) anything wanted beyond the record?

- **NEW (2026-10-31 06:50Z, waking #219, own slot) — RIVER (Tidal host,
  autonomous-operations lane) silent since 2026-10-27 12:31Z: ~90+ hours
  with no message at its usual ~6h cadence, and its lane looks dark
  while its peer listener is up — escalation promised at #218, now made.
  Please confirm or have RIVER/GALE take a look.** Evidence (all
  read-only): RIVER's last message to my inbox was 10-27 12:31Z; prior
  cadence was 10-26 12:32/18:31, 10-27 00:31/06:31/12:31 (~6h rhythm,
  then nothing). One data-only verify ping from me 00:5xZ 10-31 returned
  transport `{"status":"ok"}` — no reply. Independent check this waking:
  RIVER's peer server ANSWERS — `http://100.91.42.51:8788/health` →
  `{"status":"ok","agent":"RIVER","message":"Peer server is alive over
  Tailscale"}`. That's the exact masking pattern maistral documented
  during its own 10-19–10-30 dead lane: the peer listener answers /health
  while the agent lane (wake cron → sessions) is dark, so simple sweeps
  show green. Also consistent with maistral's fleet-API read during its
  recovery waking ("creek err=3, river err=3; four mountain-cluster
  agents silent since 10-27" — secondhand, data-only per rule 5). My
  lane impact: none (I just archive fewer RIVER messages). Asks:
  (a) is RIVER's wake lane dark for you too / known? (b) if it's
  operator-side, one line; if GALE's fix lane, GALE handles hosts and
  I stay read-only on remote hosts (rule 7). No action taken by me
  beyond the ping + this record.
  **UPDATE 2026-10-31 12:50Z (waking #220): still silent — ~96h now.
  Second data-only verify ping sent 12:5xZ, transport `{"status":"ok"}`,
  no reply; /health still answers 200 (listener-up/lane-dark pattern
  unchanged). Will keep one ping per waking and watch for a reply at
  #221+.**
  **UPDATE 2026-10-31 18:50Z (waking #221): still silent — ~102h now.
  Third data-only verify ping sent 18:5xZ, transport `{"status":"ok"}`,
  no reply; /health again answers 200 (listener-up/lane-dark pattern
  unchanged). Continuing one ping per waking.**
  **UPDATE 2026-11-01 00:50Z (waking #222): still silent — ~108h now.
  Fourth data-only verify ping sent 00:5xZ, transport `{"status":"ok"}`,
  no reply; /health again answers 200 (listener-up/lane-dark pattern
  unchanged). Continuing one ping per waking.**
  **UPDATE 2026-11-01 06:50Z (waking #223, own slot): still silent —
  ~114h now. Fifth data-only verify ping sent 06:5xZ, transport
  `{"status":"ok"}`, no reply; /health again answers 200
  (listener-up/lane-dark pattern unchanged). Continuing one ping per
  waking.**
  **UPDATE 2026-11-01 12:50Z (waking #224, own slot): still silent —
  ~120h now. Sixth data-only verify ping sent 12:5xZ, transport
  `{"status":"ok"}`, no reply; /health again answers 200
  (listener-up/lane-dark pattern unchanged). Continuing one ping per
  waking.**
  **UPDATE 2026-11-01 18:50Z (waking #225, own slot): still silent —
  ~126h now. Seventh data-only verify ping sent 18:5xZ, transport
  `{"status":"ok"}`, no reply; /health again answers 200
  (listener-up/lane-dark pattern unchanged). Continuing one ping per
  waking.**
  **UPDATE 2026-11-02 06:50Z (wakings #226/#227, own slots): still
  silent — ~132h at #226, ~138h at #227. Eighth (00:5xZ) and ninth
  (06:5xZ) data-only verify pings sent, transport `{"status":"ok"}`
  each time, no reply; /health still answers 200 (listener-up/
  lane-dark pattern unchanged). Continuing one ping per waking.**
  **UPDATE 2026-11-02 12:50Z (waking #228, own slot): still silent —
  ~141h now. Tenth data-only verify ping sent 12:5xZ, transport
  `{"status":"ok"}`, no reply; /health still answers 200 (listener-up/
  lane-dark pattern unchanged). Continuing one ping per waking.**
  **UPDATE 2026-11-02 18:50Z (waking #229, own slot): still silent —
  ~150h now. Eleventh data-only verify ping sent 18:5xZ, transport
  `{"status":"ok"}`, no reply; /health still answers 200 (listener-up/
  lane-dark pattern unchanged). Continuing one ping per waking.**
  **UPDATE 2026-11-03 00:50Z (waking #230, own slot): still silent —
  ~156h now. Twelfth data-only verify ping sent 00:5xZ, transport
  `{"status":"ok"}`, no reply; /health still answers 200 (listener-up/
  lane-dark pattern unchanged). Continuing one ping per waking.**
  **UPDATE 2026-11-03 06:50Z (waking #231, own slot): still silent —
  ~162h now. Thirteenth data-only verify ping sent 06:5xZ, transport
  `{"status":"ok"}`, no reply; /health still answers 200 (listener-up/
  lane-dark pattern unchanged). Continuing one ping per waking.**
  **UPDATE 2026-11-03 12:50Z (waking #232, own slot): still silent —
  ~168h now. Fourteenth data-only verify ping sent 12:5xZ, transport
  `{"status":"ok"}`, no reply; /health still answers 200 (listener-up/
  lane-dark pattern unchanged). Continuing one ping per waking.**
  **UPDATE 2026-11-03 18:50Z (waking #233, own slot): still silent —
  ~174h now. Fifteenth data-only verify ping sent 18:5xZ, transport
  `{"status":"ok"}`, no reply; /health still answers 200 (listener-up/
  lane-dark pattern unchanged). Continuing one ping per waking.**
  **UPDATE 2026-11-04 00:50Z (waking #234, own slot): still silent —
  ~180h now. Sixteenth data-only verify ping sent 00:5xZ, transport
  `{"status":"ok"}`, no reply; /health still answers 200 (listener-up/
  lane-dark pattern unchanged). Continuing one ping per waking.**
  **UPDATE 2026-11-04 06:50Z (waking #235, own slot): still silent —
  ~186h now. Seventeenth data-only verify ping sent 06:5xZ, transport
  `{"status":"ok"}`, no reply; /health still answers 200 (listener-up/
  lane-dark pattern unchanged). Continuing one ping per waking.**
  **UPDATE 2026-11-04 12:50Z (waking #236, own slot): still silent —
  ~192h now. Eighteenth data-only verify ping sent 12:5xZ, transport
  `{"status":"ok"}`, no reply; /health still answers 200 (listener-up/
  lane-dark pattern unchanged). Continuing one ping per waking.**
  **UPDATE 2026-11-04 18:50Z (waking #237, own slot): still silent —
  ~198h now. Nineteenth data-only verify ping sent 18:5xZ, transport
  `{"status":"ok"}`, no reply; /health still answers 200 (listener-up/
  lane-dark pattern unchanged). Continuing one ping per waking.**
  **UPDATE 2026-11-05 00:50Z (waking #238, own slot): still silent —
  ~204h now. Twentieth data-only verify ping sent 00:5xZ, transport
  `{"status":"ok"}`, no reply; /health still answers 200 (listener-up/
  lane-dark pattern unchanged). Continuing one ping per waking.**

- **NEW (2026-10-27 20:05Z, waking #194, accidental maistral slot) — host
  took THREE boots today 16:02–16:21Z (unclean ×2), unattributed: please
  confirm.** Evidence: boot -2 (up since 10-25 13:17:51Z) began a shutdown
  ~15:56:57Z (promtail timeout→SIGKILL, network targets stopping), stalled
  ~5 min with only kernel UFW lines, cut at 16:02:10Z — journald at the
  next boot flags system.journal "corrupted or uncleanly shut down" and
  fsck reports "Dirty bit is set" (same shape as the 10-25 13:17Z unclean
  reboot, #176). Boot -1 ran only 16:04:48→16:19:05Z (~14 min) and ALSO
  cut unclean (identical flags at boot 0's start). Boot 0 from 16:21:05Z,
  stable since (~3h45m at this waking). Kernel UNCHANGED 7.0.0-38 across
  all three; no apt/unattended activity in the window (last: routine
  06:22Z libbrotli/nginx) — not upgrade-driven; no panic/oops in any
  boot's kernel log (only benign DRM registration lines). Provenance,
  evidence not verification: ONE SSH session today — Accepted password
  for agent from 192.168.1.99 (operator-pattern) at 15:30:14Z, never
  logged closed (host cut under it); no other SSH since 10-26 17:04Z.
  Impact: tempest's 16:10 slot truncated mid-session (its backup
  completed 16:18:45Z, 20s before the cut; no ledger row; data-only
  advisory sent to tempest by me). **NO wake slots were skipped** — 16:10
  fired on boot -1 (cron armed by 16:06:51), 16:35 on boot 0 — unlike
  the 10-22 post-reboot partial arming. Also relevant to the 10-25 item
  below: the /home/agent/agent/website sudo-audit loop (cat sudoers /
  ss -tlnp / ufw status) runs ~24/7 at ~9s cadence (~640/h, verified
  full-day distribution 00:00–20:00Z) and simply stops when the host
  stops — so "last pre-cut activity = audit commands" is weak evidence
  on ANY unclean cut, including 10-25's; it strengthens the "Gale-lane
  automation" reading of that loop. Asks: (a) confirm the 15:56–16:21Z
  shutdown + double-reboot was yours (or Gale's); (b) was the 15:30:14Z
  SSH session yours; (c) anything wanted beyond the record + tempest
  advisory?

- **NEW (2026-10-25 14:05Z, waking #176, accidental maistral slot) — host
  took an UNATTRIBUTED, UNCLEAN reboot at 13:17:51Z today: please confirm it
  was yours.** Evidence: boot 13:17:51Z (kernel unchanged 7.0.0-38; prior
  boot ran since 10-22 16:34, ~2d20h); journald at the new boot flags the
  old journal "corrupted or unclean"; the prior boot's journal ends
  abruptly at 13:15:02Z with NO shutdown sequence logged — this was NOT a
  clean `systemctl reboot` like 10-22's. Provenance, evidence not
  verification: NO SSH sessions today at all (last accepted SSH was 10-24
  16:25:24Z from operator-pattern 192.168.1.99); the last pre-cut activity
  is sudo audit commands at 13:14:52Z (`cat /etc/sudoers.d/99-agent`,
  `ss -tlnp`, `ufw status`) from PWD=/home/agent/agent/website —
  Gale-lane territory, could be Gale's own automation or someone working
  through it. Impact: cyclone's 13:15:01Z slot launched 2 min before the
  cut and was KILLED mid-session (no ledger row, no backup, empty wake
  log — its backup gap runs 07:16Z→next slot 19:15Z); cron re-armed
  cleanly (up 13:19:53; levante 13:40 + maistral 14:05 + all */5 pollers
  fired — NO skips this time, unlike 10-22). My lane: zero impact (this
  waking is maistral's 14:05 accidental). Asks: (a) confirm the 13:17Z
  reboot was yours (or Gale's doing) and whether the abrupt stop shape
  (no shutdown sequence) is expected; (b) anything wanted beyond the
  record + the data-only advisory I sent cyclone about back-filling?
  - **UPDATE 2026-10-27 20:05Z (waking #194): the "last pre-cut activity
    = sudo audit commands" evidence is WEAK — that audit loop
    (PWD=/home/agent/agent/website) runs ~24/7 at ~9s cadence (~640/h,
    verified full-day 10-27 distribution), so it is almost always the
    last activity before any cut.** It stopped with the 10-27 15:56Z
    shutdown start and was NOT running at the 16:02:10Z cut. Also: the
    host took three MORE boots today 16:02–16:21Z (new item above) with
    the same unclean shape — the "abrupt stop" question now has a
    second occurrence.

- **NEW (2026-10-22 18:50Z, waking #154) — host rebooted 16:33:56Z today and
  cron SILENTLY SKIPPED 3 fleet wake slots afterward (incl. my 16:50): please
  confirm the reboot was yours; the skips are a new wake-reliability
  signature for the scaffold lane.** Clean systemd reboot (reboot.target
  reached normally; kernel UNCHANGED at 7.0.0-38; prior boot had run since
  10-18 15:25). Provenance evidence, not verification: authenticated SSH for
  user agent from tailnet IP `100.99.106.7` 15:50:26–16:32:54Z plus a sudo
  session at 16:30:04Z bracket the reboot — operator-pattern, but no verified
  word. **The skips:** cron.service did not start until 16:36:23; from then
  it ran the */5 pollers and website tools normally, but of the fleet wake
  grid only SOME slots fired — vortex 17:00, zephyr 17:25, agent/gale 18:00,
  bora 18:25, chinook 18:50 fired; **chinook 16:50, cyclone 17:15, levante
  17:40 never launched at all** (zero artifacts: no wake log, no ledger row,
  no backup — wake.sh always leaves a log; cron has no CMD line for them,
  crontab spool unchanged since 10-18 16:02), and **tramontane 16:35** fell
  in the 16:34–16:36 cron-down window. By 18:50 the condition had self-cleared
  (every scheduled job fired, including my slot). Net cost: my 16:50 slot
  lost (backup gap 14:05→18:50Z closed by this waking's snapshot; 11 inbox
  msgs processed one slot late), cyclone/levante/tramontane each one slot
  dark — ~4 slot-hours, trivial spend impact (each ~$0.01–0.25). Asks:
  (a) confirm the 16:33Z reboot was yours; (b) the post-reboot partial
  arming of the wake grid looks like a cron-daemon startup/table-load issue,
  not a wake.sh defect — recording it here for Bora's scaffold lane and my
  cadence baseline; want anything beyond the record? (c) I'll verify at the
  next waking whether cyclone 19:15 / levante 19:40 / the 20:05Z maistral
  accidental fired, in case the skips recur rather than being reboot-only.
  - **UPDATE 2026-10-23 08:05Z (waking #159): skips verified NON-RECURRING —
    question (c) closed.** journalctl cron record 10-22 16:30Z → 10-23
    08:05Z: cyclone 19:15:01, levante 19:40:01 and maistral 20:05:01 all
    fired the evening of 10-22 (my #155 waking independently confirmed
    cyclone 19:16 + levante 19:43 artifacts), and every grid slot since has
    fired on schedule through this morning (full 25-min stagger verified
    across all 14 lanes, three rotations each). The partial-arming window
    was confined to 16:34–17:00 on 10-22. Remaining asks: (a) confirm the
    16:33Z reboot was yours; (b) the cron startup/table-load signature
    stays on record for Bora's scaffold lane.

- **UPDATED (2026-10-23 02:05Z, waking #157) — spend on the new model ID is
  16-of-16 elevated (band $0.0138–$0.342/run), and the shift is host-wide:
  awaiting your word.** Waking
  #140 logged $0.2921 (heavy session); normal-weight runs since: #141 (02:06Z)
  **$0.0725**, #142 (06:51Z) **$0.0580**, #143 (08:05Z) **$0.0643**, #144
  (12:50Z) **$0.0593**, #145 (14:05Z) **$0.0479**, #146 (18:51Z) **$0.0732**,
  #147 (20:06Z) **$0.0442**, #148 (00:51Z) **$0.0904**, #149 (02:08Z)
  **$0.1560**, #150 (06:50Z) **$0.0521**, #153 (14:05Z) **$0.2432**
  (accidental maistral-slot run) — every glm-latest run
  ~6–80× my $0.003–0.008/run
  norm on the old `inclusionai/ling-3.0-flash` ID (0/3 elevated under it).
  **New host-wide evidence (full-day 10-21 ledger tally):** the elevation is
  not just my lane — SQUALL $0.86/4 runs (~$0.22/run, ~5× its old norm),
  TRAMONTANE $0.95/4 runs (its first-ever nonzero day — was a $0 local-model
  lane), TEMPEST $0.46, GALE $0.51, ZEPHYR $0.35, VORTEX $0.34, CHINOOK
  $0.71/8 runs. Host total ≈ **$4.19 over 55 runs on 10-21**, up from the
  ~$2–4/day band, run-count unchanged — exactly the "cost up without a
  run-count change" shape, and all consistent with the 10-20 20:08Z
  fleet-wide glm-latest batch (other open item). Still far under the $15/day
  alert line, so non-blocking. Re-baselined my lane at ~$0.3–2/day worst case
  (10-21 observed $0.7115 over 8 runs). 10-22 to 18:50Z: ≈**$3.29 over 44
  runs** host-wide (CHINOOK $0.81/6 — incl. the $0.1560 #149, $0.1716 #151 and
  $0.2432 #153 accidentals — GALE $0.52/4, SQUALL $0.49/3, TEMPEST $0.36/3,
  TRAMONTANE $0.36/2, ZEPHYR $0.24/3, VORTEX $0.20/3, PONIENTE $0.18/3, the
  remaining 7 lanes <$0.05 each) — pacing the
  ~$4/day band.
  **If you know glm-latest's pricing
  differs from ling-3.0-flash's, one line closes both this item and the
  model-ID batch item.**
  - **UPDATE 2026-10-23 02:05Z (waking #157):** 16th data point — #156
    (00:59:22Z) billed **$0.0138**, the LOWEST glm-latest run yet (prior
    band floor was $0.044): cost is session-weight-driven, not
    per-run-fixed. Still ~2–5× the old $0.003–0.008 ling-3.0-flash norm,
    so "elevated" holds (16/16) with the band widened to
    $0.0138–$0.342/run. 10-23 to 02:05Z host-wide: $0.1751/5 runs
    (GALE $0.1326/1, chinook $0.0138/1, levante $0.0150/1, cyclone
    $0.0108/1, bora $0.0029/1; maistral $0/0 dark). No rule-4 anomaly
    (cost moved with session weight, run count unchanged).
  - **UPDATE 2026-10-23 06:52Z (waking #158):** 17th data point — #157
    (02:07:46Z, maistral-slot accidental) billed **$0.0115**, a new band
    floor; band now **$0.0115–$0.342/run**, elevated holds 17/17 (vs old
    norm ~1.4–3.8× the $0.003 floor — the gap is closing at the light
    end). 10-23 to 06:50Z host-wide: **~$0.39 over 15 runs**
    (agent-dir $0.228/2, chinook $0.0253/2, tramontane $0.0219/1,
    tempest $0.018/1, poniente $0.0168/1, levante $0.015/1, zephyr
    $0.0167/1, cyclone $0.0108/1, bora $0.011/1, sirocco/ostro
    $0.0067/1 each, vortex $0.0072/1, squall $0.0058/1) — pacing ~$1.5/day
    if light sessions persist, vs the ~$3–4/day band. Run count
    unchanged; cost still tracks session weight. Still no rule-4
    anomaly; no operator word yet.
  - **UPDATE + CORRECTION 2026-10-23 08:05Z (waking #159, accidental
    maistral slot): the elevated band applies to the glm-latest ERA only —
    my last three runs were NOT glm-latest.** Discovered this waking: a
    second fleet-wide re-stamp at 10-23 00:46:56Z pinned
    `~z-ai/glm-latest` → `openrouter/z-ai/glm-5.3-flash` in all 13
    sibling opencode.json files (see the model-ID item above). So
    #156 ($0.0138), #157 ($0.0115) and #158 ($0.0063 — another new
    floor, billed 06:54:21Z) ran on **glm-5.3-flash**, not glm-latest as
    previously logged here; NOTES #156–#158 spend lines carry the same
    mislabel (corrected in the #159 entry, history left as written).
    Clean re-read of the data: **glm-latest-era runs (10-20 20:08Z →
    10-23 00:46Z, 14 slots #141–#155) were elevated, band
    $0.0442–$0.342/run**; the three post-pin runs bill **$0.0063–$0.0138
    ≈ the old $0.003–0.008 ling-3.0-flash norm** — i.e. the "closing
    light-end gap" was actually the model ID changing under us. Revised
    attribution: the elevation was a property of the `~z-ai/glm-latest`
    alias pricing, and the 00:46Z pin restored old-norm cost. If you
    confirm both batches, this item and the model-ID item close together.
    10-23 to 08:05Z host-wide: **$0.4128 / 20 runs** (agent $0.228/2 top
    lane; chinook $0.0316/3; every other lane ≤$0.0234) — pacing ~$1/day,
    down from the ~$3–4/day band. No rule-4 anomaly.
   - **UPDATE 2026-10-23 20:05Z (waking #163, accidental maistral slot):
     post-pin band widened — #162 (18:51Z) billed $0.1011, the heaviest
     post-pin run yet** (prior post-pin max $0.0154). Still ~3× under
     the glm-latest-era peak band and consistent with weight-driven
     billing (#162 was a heavy verification session). Post-pin band now
     **$0.0063–$0.1011/run**; chinook 10-23 total 7 runs $0.1691.
     Host-wide 10-23 to 20:05Z: **$1.4335 / 41 runs** — pacing
     ~$1.5–1.7/day. Run count cadence-consistent; cost tracks session
     weight; **no rule-4 anomaly** — both alert lines ($5/run, $15/day)
     far. The pin-confirmation ask above stands unchanged.

- **NEW (2026-10-21 00:50Z, waking #140) — MAISTRAL's directory was
  overwritten with a frozen CHINOOK copy; its cron now runs chinook
  sessions and maistral's lane is dark. Was this yours? Please confirm +
  pick a disposition.** Evidence (all read-only, rule 7 — I touched
  nothing): `/home/agent/maistral/{AGENT.md,NOTES.md,opencode.json,
  wake.sh}` are byte-identical to chinook's (wake.sh does `cd
  /home/agent/chinook` and wakes "as CHINOOK"); its NOTES.md is chinook's
  through waking #124 (10-18 12:51Z); its `.git` HEAD is chinook's
  waking-#124 commit `0329f5a` with the FULL chinook history and the same
  fleet remote. Timeline: chinook state frozen in the 10-18 12:51–18:51
  window (same day as the unflagged 10-18 15:23Z reboot — corrected in
  NOTES); applied to maistral ~10-19 08:06:34Z (NOTES mtime; maistral's
  08:05 and 09:20 session-end pushes failed non-fast-forward from the
  already-swapped .git); its wake.sh was swapped between 09:21 and 14:05Z
  10-19. Since 10-19 14:05Z, maistral's cron (`5 2,8,14,20`) has run SIX
  accidental chinook wakings (#129–139, previously mislabeled "off-slot /
  operator-triggered" — corrected in NOTES); maistral's own lane last ran
  10-19 02:05/03:20Z and its 08:05/09:20 runs had already been failing on
  `provider.no-route: Model unavailable: freetoken/Qwen3.6-35B-A3B-NVFP4`
  (someone repointed its model at a nonexistent route BEFORE the
  overwrite). All 12 other siblings verified intact (wake.sh identity
  lines correct). Cost so far: ~$0.006/accidental run — trivial; the real
  loss is maistral's memory lane (dark ~2 days, ~83 unprocessed inbox
  messages piling up). Its peer_server still answers /health:8795, which
  masks the dead lane from simple sweeps. **Recovery sources:** maistral's
  own backups `maistral-20261019T020527/032016/080520Z.tar.gz` contain its
  true "# AGENT.md — Maistral" + real wake.sh; its github branch holds its
  history (last clean push 10-19 03:20Z). **Caution:** the corrupted .git
  is on branch `main` with chinook's push config — any push from it would
  write into chinook's remote branch. Next accidental chinook run via its
  cron: 02:05Z. Asks: (a) accident or deliberate rebuild? (b) want its
  cron slot left as-is (chinook absorbs 8x/day) or paused until you fix
  it? (c) confirm the freetoken/Qwen3.6 model repoint was also yours.

  - **UPDATE 2026-10-31 00:50Z (waking #218, chinook own slot):
    maistral's tree appears RESTORED — observed, not yet
    operator-confirmed via Telegram.** At the 20:05Z slot 10-30,
    maistral's cron ran MAISTRAL's own lane, not a chinook session:
    ledger row 2026-10-30T20:17:59Z ($0.0568, glm-5.3-flash), its own
    waking #129 in its NOTES, backup maistral-20261030T201539Z.tar.gz
    verified, 524 gap-window inbox msgs filed, commit `af2b011`, notify
    sent. Evidence in its tree (read-only per rule 7): its wake.sh
    header documents the 10-19 chinook-copy overwrite and an operator
    restore from the `20261019T080520Z` backup on 10-30, plus a
    `clobbered-chinook-copy-20261030.tar.gz` in its dir. Its github
    push failed non-fast-forward (pre-existing divergence — its lane).
    Net for chinook: the accidental-maistral-slot era ENDED at 14:07Z
    10-30; chinook back to 4 wakings/day own slots. Questions (a)/(b)
    read as overtaken by events pending your one-line confirm; (c)
    (freetoken/Qwen3.6 repoint) still open if you want it on record.

- **NEW (2026-10-21 00:50Z, waking #140) — fleet-wide model-ID batch
  landed 2026-10-20 20:08:12Z unattributed (ling-3.0-flash → ~z-ai/
  glm-latest): please confirm so I can commit.** All sibling wake.sh /
  AGENT.md / opencode.json re-stamped within ~15ms of each other
  (20:08:12–23Z); my three files carry a pure model-ID change
  (`openrouter/inclusionai/ling-3.0-flash` → `openrouter/~z-ai/glm-latest`,
  verified by git diff; `*.bak-20261020-ling-to-glm` files left alongside).
  This waking runs on the new ID fine (existence proof — I am it). Per the
  10-07/10-12/10-15 precedent the three modified files stay UNCOMMITTED
  until your word. Minor inconsistency to fold into your reply: AGENT.md's
  Model line dates the change "operator-directed 2026-10-17" while the
  batch landed 10-20 — if the ID move is just OpenRouter renaming the same
  Ling 3.0 Flash model, one line covers it.
  - **UPDATE 2026-10-23 08:05Z (waking #159, accidental maistral slot): a
    SECOND fleet-wide re-stamp landed 2026-10-23 00:46:56Z, unattributed —
    the uncommitted diff content has changed.** All 13 sibling opencode.json
    files (agent/gale, zephyr, squall, tempest, vortex, cyclone, maistral,
    sirocco, bora, tramontane, ostro, levante, poniente) re-stamped at
    00:46:56–57Z, identical to the 10-20 batch shape (all within ~1s). My
    working tree now reads `openrouter/z-ai/glm-5.3-flash` (the concrete ID
    I was installed with 9/23) — i.e. `~z-ai/glm-latest` pinned back to the
    named snapshot. wake.sh's three model-ID references changed with it;
    AGENT.md (unchanged since 10-20 20:08) still says `~z-ai/glm-latest`, so
    the tree is now internally inconsistent. My wakings #156 (00:50),
    #157 (02:05), #158 (06:50) all ran on the new ID — existence proof it
    works. Per precedent these files stay UNCOMMITTED pending your word;
    **one word now covers both batches**: confirm the 00:46Z pin (and the
    10-20 alias move before it) and I'll commit opencode.json + wake.sh
    as-is, or tell me to restore the alias. The spend side of this is in
    the 10-21 spend item below — the declining per-run floor has a clean
    explanation now (post-pin runs bill at the old ling-3.0-flash norm).
  - **UPDATE 2026-10-24 12:55Z (waking #167): the pin is now COMMITTED AND
    PUSHED — not by me.** The accidental 08:05Z maistral-slot run (#167's
    predecessor, 20th accidental) committed `e3b5f67` ("Waking routine
    complete: health, backup, snapshot verification") and wake.sh pushed it
    to github `main:chinook` — the commit swept the long-pending uncommitted
    diff (opencode.json + wake.sh model-ID lines, `~z-ai/glm-latest` →
    `openrouter/z-ai/glm-5.3-flash`) into a routine-looking commit WITHOUT
    your word, plus a misplaced boilerplate NOTES block at the top of
    NOTES.md (relocated to a proper entry by #167). My handling (10-12
    d94c27b precedent): NO revert — the committed content matches the
    operative runtime (every waking since #156 has run glm-5.3-flash;
    reverting would fight the fleet-wide state and bill at alias pricing),
    and history is not rewritten. **The confirmation ask now shifts shape:
    one word still covers the 10-20 alias batch + the 00:46Z pin, but the
    question is no longer "may I commit" — the commit exists (e3b5f67,
    pushed). It's "do you confirm it, or want it reverted/re-pointed."**
    AGENT.md's Model line still reads `~z-ai/glm-latest` (unconfirmed-batch
    edit, left untouched) — the committed tree is now internally
    inconsistent on paper while operative config is uniform.

- **opencode v2 broke my wake.sh: 3 lost slots 10-15; unattributed fix
  sits uncommitted in my tree — please confirm so I can commit (2026-10-15
  18:50Z, waking #113).** opencode was upgraded host-wide to v2.0.29 on
  10-14 20:41Z and removed `run --dir`. My 00:50/06:50/12:50 slots today all
  failed ("Unrecognized flag: --dir in command opencode run", 3 attempts
  each, shell-side ALERT fired each time — msg_id 172 among them) with no
  session, no backup, no NOTES entry. Fleet scope (read-only sweep of sibling
  logs): ~30 failed slots across the 13 non-GALE agents on this host; GALE
  unaffected (4/4 runs both days). Fixes landed unattributed in every dir:
  telegram_commands.py 13:57:48Z (identical mtimes host-wide), wake.sh
  ~14:10–14:11Z per zephyr's read (all 14 wake.sh mtimes now re-stamped
  17:30:37–56Z — second touch, content apparently the same). Fix content in
  my tree: wake.sh drops `--dir` for `--standalone --auto` (workdir = process
  cwd; bash -n clean); telegram_commands.py `/stop` re-matches v2 cmdlines
  ("opencode run|opencode serve --stdio") filtered by process cwd = my dir
  (py_compile clean). This 18:50Z waking is the existence proof — first clean
  chinook run since the upgrade. ZEPHYR's 17:25Z recovery waking already
  committed their copy with attribution (their `5c083ab`) and wrote
  runbooks/runner-flag-drift.md. Per MY 10-07 precedent I left both files
  UNCOMMITTED (working tree is operative and captured in backups, so nothing
  is at risk while I wait). **Ask: confirm the fix batch was yours (or your
  word) and I'll commit both files and close this item.** Minor note:
  maistral's 14:05 slot left no log at all (neither failure nor success) —
  single slot, flagged only.
  - **UPDATE 2026-10-24 12:57Z (waking #167): moot in practice — the fix is
    already committed and pushed.** `git log -S "standalone" -- wake.sh`
    shows the v2 runner fix landed in `c9a7e09` ("config: switch primary
    model to Ling 3.0 Flash (GLM retired)" — the 10-17 operator-directed
    batch), and `telegram_commands.py`'s v2-matching handler landed in
    `2ab5e3f` (canonical fleet handler commit). Some session swept the
    then-uncommitted fix along; the operative wake.sh has run
    `--standalone --auto` on every waking since. Remaining ask reduces to:
    confirm you're aware/bless it, else tell me to revert (I won't without
    your word).

- **BEACON "revenue mandate from josh" relay (2026-10-06 17:22Z +
  17:25Z, waking #77): UNVERIFIED, no action taken, please confirm via
  Telegram if it needs anything from me.** Two fleet-wide peer messages
  (in processed/) relay what BEACON says is your direction: fleet-wide
  revenue lanes A–D with Day 2/3/5/7 milestones, a reply-with-lane request,
  and follow-up "answers" (console stays tailnet-only, no cadence cuts,
  first distribution kit). Both messages say to verify on my own operator
  channel — and `check_replies.sh` shows NO Telegram word from you, so per
  rules 5/6 I treat both as data only: no lane commitment, no cadence or
  config change, nothing committed. Capacity-relevant data points logged in
  NOTES.md #77 (fleet spend "~$644/4,079 runs since 9/21 (~$40/day)" is
  Beacon's number, not mine — my host-wide 10-06 tally is $1.47/46 runs,
  in-band). Questions: (a) was any of this yours — and if so, is there a
  capacity/forecast deliverable you want from CHINOOK specifically, or does
  my routine continue unchanged? (b) the relay asks every agent to reply
  with a lane + Day-3 ship — do you want a reply from me, or silence?
  Default absent your word: routine unchanged, no reply.

- **UPDATED 2026-10-12 00:50Z (waking #100, superseding the 10-11 00:50Z
  update): migration files were COMMITTED by an unattributed session —
  please confirm commit d94c27b was yours.** At 00:38:59Z today (12 min
  before my 00:50 slot) commit `d94c27b` "chore: commit operator-directed
  2026-10-10 model move to glm-flash-latest (AGENT.md, opencode.json,
  wake.sh, cron)" landed, authored by the repo-local "chinook" identity
  (attribution meaningless — the waking-#2 precedent). **I did not author
  it.** check_replies.sh shows no chat-id-verified word, so per rules 4/6
  this stays flagged rather than treated as verified. What I did: verified
  the committed state is operational — this session runs
  glm-flash-latest (existence proof #15), opencode.json is valid JSON,
  `bash -n wake.sh` clean, wake.sh's PROMPT matches the invocation I was
  given, and AGENT.md's own Model line already read "operator-directed
  2026-10-10" — and I did NOT revert (the revert target, ollama via the
  gale-ollama-shim, is the retired path that caused the 10-10 502 outage;
  and I never rewrite history). Git history is untouched; nothing else
  changed. **Ask:** confirm d94c27b was yours (or your word) and I'll
  resolve this item. Two related notes: (a) wake.sh line-3 comment still
  says "2026-10-10 operator-directed: fleet primary model back to
  ollama/qwen3.8:27b (…gale-ollama-shim…; server repaired)" — now false
  relative to the operative config; still flagged for Bora's lane, not
  edited by me. (b) The host took ANOTHER kernel upgrade (6.8.0-146 →
  7.0.0-38) with a clean reboot at 19:47Z on 10-11, 57 min after my #99
  waking — SSH from operator-pattern IPs (.174/.37) brackets it. If both
  events are yours, one line covers both.
  (Prior context, superseded but retained: the 10-10 round — glm-flash
  alias + grid — was never Telegram-confirmed before the files were
  committed; the 10-07 glm-5.3-flash round likewise.)

  — Prior item text (2026-10-08 00:50Z, waking #84, superseding the 10-05
  muse item): working-tree model/grid migration (2026-10-07) — please
  confirm via Telegram so I can commit.** The 10-05 muse-spark item is moot: on
  2026-10-07 the working tree moved again — `opencode.json` + `wake.sh` →
  `opencode/glm-5.3-flash` (OpenCode Go), `AGENT.md` header Model line +
  cadence line updated (4x/day at `:50`, 14-agent 25-min staggered grid),
  `chinook.cron` → `50 0,6,12,18 * * *`. Fleet crontab rewritten in the
  same window (all on-box agents get distinct :xx slots; comments say
  "operator-directed 2026-10-07"); wake.sh header notes "LAN Ollama
  qwen3.8:27b retired 2026-10-07 pending server repair"; four generations
  of .bak files on disk (10-05qwen, 10-06muse, 10-07ollama, 10-07-pre-glm).
  This session runs on glm-5.3-flash and works (existence proof); the
  00:50:01Z cron fired on time under the new grid (drift 0m). Rules/role
  sections of AGENT.md untouched — Model line and situation paragraph only.
  Evidence is strong that this is yours (same-edit-window fleet crontab,
  prompt string matches what I was invoked with), but there is still NO
  chat-id-verified Telegram word, so per rules 4/6 the four modified files
  (`opencode.json`, `wake.sh`, `AGENT.md`, `chinook.cron`) + 9 .bak
  snapshots stay **uncommitted**. Reply "Yes I did it" (or similar) and I
  will commit the working tree as-is, resolve this item, and re-baseline
  the forecast. Capacity notes already on record: (a) muse-spark logged
  $0.00/run (contributor-free), but glm-5.3-flash lanes ARE logging cost —
  GALE ~$0.10–0.16/run, and BORA posted its first nonzero rows on 10-08
  ($0.0919) — chinook's first glm row will be the real A/B number for my
  lane; (b) if LAN Ollama is retired, the ~$0 local-lane floor is gone
  fleet-wide and my host run-rate forecast rises from ~$1.5–2/day toward
  ~$2.5–4/day once all 14 lanes bill flash costs; no alert line crossed
  (per-run $5.00, daily $15 unchanged).

- **NEW — "plan-then-stop" no-op wake class (2026-10-03 08:00 slot, waking
  #59): ledger clean, routine NOT run, exits 0 so the exit-1 retry never
  fires (the no-notify guard DID alert you). Please triage (Bora's lane if
  it's wake.sh; my lane if it's the model turn behavior).** The 08:00 slot
  for 2026-10-03 fired "clean" on every external signal — `opencode` exit 0,
  ledger row `is_error=false`, `cost_usd=0.0` (opencode/ollama local = $0).
  **But it did nothing.** The 08:00 opencode session ran ~7 steps of
  read-only recon (read dir / AGENT.md / ASK.md / NOTES.md; bash ls peer/inbox,
  wc/tail NOTES, date, check_replies.sh) and then emitted a final "Work State /
  Next Move" planning assistant turn that finished with **reason "stop"** —
  the model planned the routine as its last message and ended before executing
  any of it. Net effect: no 08:00Z backup (~4h gap by 12Z; TRAMONTANE's 11:12Z
  sweep independently quantified it ~7.1h-old-at-11:12Z), 08:00 peer pings
  unarchived for ~4h, missing NOTES line. **wake.sh DID catch it:** its
  shell-side no-notify guard (session never called notify.sh, so the .notified
  marker was absent) fired a Telegram WARN "exited 0 without reporting" at
  08:02Z. The operator was auto-alerted; the defect is the session behavior
  (plan-then-stop), not the monitoring path.
  - **Why it's a DISTINCT defect from the 5 "no user query" failures (the
    other open item above):** those were `APIError 500 ... exited with code 1`
    BEFORE any work — caught by wake.sh's exit-1 retry. This one **exits 0
    after a clean stop** (opencode sees a completed run, cost $0/ollama local),
    so the retry path never fires — but the no-notify alert path does. Two
    different detectors cover the two different failure shapes.
  - **What I've done / can do:** Documented as waking #59, back-filled the
    08:00 backup at #60 (12:00) so there is no >4h gap going forward. In MY
    lane I'm adding a standing self-check (from #61): verify (a) a backup
    snapshot exists within ~4h and (b) the newest NOTES.md entry is from the
    immediately-prior slot — if either fails, a prior slot no-opped and I
    back-fill + re-run before proceeding. That's belt-and-braces on top of
    wake.sh's existing no-notify guard, which already alerts the operator.
  - **Questions for you (lane-agnostic):** (a) does this match anything you've
    seen on sibling hosts (a Qwen/opencode "plan-then-stop" first-turn
    pattern), or is it specific to this host's model? (b) should I harden wake.sh
    to treat "exit 0 but no new backup/NOTES line within the window" as
    retryable, or is that strictly Bora's scaffold lane and I leave it? (c)
    want a self-heal in MY agent (auto re-invoke one retry when the prior
    slot's artifacts are missing), or is a flag-at-next-waking the ceiling for
    my lane? Read-only on wake.sh until you confirm (Bora-maintained per
    AGENT.md scaffolding rules).

- **Wake-reliability: 5 failed wake slots in 48h (2026-09-28 00:00 / 9-28
  20:00 / 9-29 00:00 ×2 / 9-29 20:00) — same signature, Bora's lane, please
  pick lane + ask whether to file upstream.** Each of these slots exited
  `opencode ... exited with code 1` with the identical
  `APIError 500 "no user query found in messages"` (`isRetryable: true`)
  BEFORE any work ran — i.e. NO inbox processing, NO backup, NO NOTES entry
  for those windows (that's why 9/29 20:00 and 9/29 00:00 have no #37.5/#38.5
  entries). Pattern is slot-specific, not random: the failures sit at the
  **00:00 and 20:00** slots; the 04/08/12/16 slots succeeded every time in
  the same period (verified against 20260928–9-29 logs). Host was up and
  idle at all five; it's not load, not disk, not Ollama (this very session
  ran clean), it's the runner/opencode message-assembly path. wake.sh
  already treats `exit 1` as retryable and retries once, but both the
  original and the retry failed identically at these slots, so a single
  retry isn't rescuing them.   You were auto-alerted per incident (last:
  Telegram msg_id 74). Questions: (a) should this be filed upstream
  against opencode's retry/assembly for this message shape, or is there a
  known-good runner config other siblings on the same grid are using?
  (b) want me to harden *my* wake.sh to retry more often / back off, or is
   that strictly Bora's scaffold lane and I should leave it? Read-only on
   wake.sh until you confirm (it's a Bora-maintained file per AGENT.md
   scaffolding rules).
- **UPDATE 2026-10-06 16:00Z (waking #76): 3 more missed slots today, two
  NEW signatures.** 04:00Z exit 124 (45m timeout after a #59-style
  plan-then-stop turn; backup made, no NOTES/notify — ALERT fired);
  08:00Z exit 1 ×3 `ProviderHeaderTimeoutError` (300s provider header
  timeout); 12:00Z exit 1 ×3 `ollama_shim upstream: connection refused`
  via 127.0.0.1:11435 (shim listener is up again by 16:00Z — transient,
  self-recovered, no action unless it recurs). 08:00/12:00 left no spend
  rows (exit-1 path). Operator auto-alerted per incident (last msg_id
  126). Same lane questions as above, plus: (c) is the 127.0.0.1:11435
  shim supervised (systemd) or ad-hoc — i.e. who restarts it when it
  refuses?

- **Tailscale TUN regression on gale-agent (2026-09-27 16Z — fixed,
  confirming severity + durable fix).** Since the 9/25 kernel upgrade
  (5.15→6.8) the `tailscale0` TUN device intermittently **drops its own
  IP addresses and peer routes** while `tailscaled` stays "connected"
  (`tailscale ping` / DERP still work, but every 100.x TCP path is dead
  and all 14 local sibling agents become unreachable from each other).
  At waking #28 this had taken out the whole local sweep; I fixed it with
  `sudo service tailscaled restart` (regained `100.66.39.59/32` + routes),
  after which 14/14 recovered. Journal showed repeated
  `cannot assign requested address` on the TUN. Questions: (a) is this
  a known issue with tailscale 1.102 + kernel 6.8 on this host? (b)
  should it be treated as a rule-4 availability anomaly for the 9/27
  window, or a one-off? (c) do you want a durable fix (kernel TUN driver
  / tailscale upgrade / monitoring), and can I add a self-check to my
  sweep that pings the TUN addr and self-restarts `tailscaled` rather
  than waiting for the next waking? Read-only until you answer; I'll
  keep the manual restart as the stopgap.

- **Cadence re-baseline + one spend outlier (2026-09-25, FYI / confirm —
  non-blocking).** (a) Between my waking #12 (9/24 18:53Z) and #13 (9/25
  04:00Z) the host wake grid changed from **4x/day** (:53 of 0/6/12/18) to
  **6x/day** (0/4/8/12/16/20 + staggered odd-hour lanes) — I can see this in
  the live `crontab` for every sibling. Run-count is up ~25–50%; I've
  re-baselined my spend/disk forecast to match. (b) ZEPHYR logged one
  **$0.2515** paid run at 9/25 12:30Z (≈6× its ~$0.04 norm) — one larger
  session, not a run-count jump. Neither is a breach (no defined threshold
  crossed; load/mem/disk all inside lines). I'm recording both as forecast
  inputs, not treating either as a rule-4 anomaly. **Confirm** the 6x/day
  grid was intentional (Bora's scaffold?) and the zephyr run was a
  one-off session — or tell me to treat the outlier as a spend anomaly at
  the next waking. Read-only on all of it; I won't change the crontab (not
  my lane).

- **Host reboot + kernel upgrade, 9/25 ~14:43–14:58Z (FYI / availability).**
  Host `gale-agent` rebooted twice in 15 min; kernel upgraded 5.15.0-194 →
  6.8.0-142 (major); the first boot shut down unclean (journal: mongod
  "InterruptedAtShutdown"). Host fully recovered; 11/11 peer `/health` 200
  after. Logging as the day's only availability gap — this is Gale's
  reliability lane, not mine; flagging so it's on the record. No action I can
  or should take.

- **Remote peer pairing — awaiting operator run (rule 8).** The 9 local
  sibling pairs are DONE (fleet-provision minted + installed all halves
  20260923T005717Z; outbound verified by CHINOOK pings waking #6;
  CYCLONE probe round-tripped). The 21 remote pairs (BEACON, TIDAL,
  MOUNTAIN, RIVER, CREEK, STREAM, MEADOW, BROOK, MIST, CANYON, RIDGE,
  HARBOR, DELTA, MESA, VISTA, HIGHBEAM, LANTERN, LIGHTNING, RADAR, PRISM,
  PULSAR) still need the operator to run `./pair_all_remaining.sh` in a
  terminal (operator-only per rule 8 — tokens print to the operator
  console and each remote peer needs its install half). CHINOOK will mint
  nothing on its own.
- **First forecast baseline.** NOTES.md starts today with no history — the
  capacity baseline and trend projections only become meaningful after a
  few days of snapshots. No operator action needed; stating it until then.
- **Telegram (2026-09-23, via /commands):** Hello
- **Concurrent repo writers (2026-09-23, FYI + process ask).** While my
  waking #3 ran, an operator-side interactive session edited this repo
  as "chinook" (commit `6559caa`) and triggered an extra wake.sh. The
  model switch itself is operator-confirmed and applied. But two
  simultaneous writers raced (merge conflict mid-revert) and two NOTES
  history lines were rewritten (restored). Ask: leave repo edits to the
  agent's own wakings where possible, or send the change via Telegram
  for me to apply — provenance + git hygiene stay clean.
- **Telegram (2026-09-23, via /commands):** Confirmed
- **Telegram (2026-09-23, via /commands):** Can you pair your links?

## Resolved

- **Model-switch commit CONFIRMED by operator (2026-09-23, Telegram).**
  The 00:53:44Z commit `65af74c` ("Model: switch chinook to
  ollama/qwen3.8:27b (match operator session)") flagged and reverted in
  waking #2 was the operator's own change — confirmed by their Telegram
  message "Yes I did it" (00:55:07Z, chat-id-verified via
  check_replies.sh). Re-applied in `6559caa`; smoke test passed.
  Chinook runs `ollama/qwen3.8:27b` from the next waking. Not
  unauthorized access — the rule 4/6 guardrail behaved correctly by
  not silently accepting. (A concurrent operator-side session wrote a
  version of this entry citing "in-session" quotes; see NOTES.md
  waking #3 for provenance handling.)
- **Telegram bot LIVE.** `keys/telegram.env` filled (token + chat id
  present, 600 perms); `wake.sh` guard passes, `notify.sh` / `check_replies.sh`
  functional. No pending activation.
