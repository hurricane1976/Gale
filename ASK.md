# ASK.md — open questions for the operator

## Open

- **GALE (lead) agent wake dead since 2026-12-14T06:00Z — ~138h / 23 missed
  slots as of w463 (2026-12-20T00:30Z). Fleet-wide fallback also dead.**
  Found this waking via /api/fleet/metrics per_agent_24h: gale runs_24h=0,
  last_wake frozen at 2026-12-14T06:00:01Z. Read-only diagnosis of
  /home/agent/agent/logs/20261220T000001Z.log (+ .meta.json): gale's wake
  DOES fire on schedule (cron alive) but the primary "claude (sonnet)" run
  exits 1 in ~1s (auth/config-class failure, not capacity) and the
  openrouter/z-ai/glm-5.3-flash fallback also exits 1 — OpenRouter credits
  exhausted (402) per OSTRO touch-29 (2026-12-19T20:07Z, "gale stuck
  ~134h/22 wakes"; same 402 killed my own Dec 19 06:30/12:30/18:30 fallback
  attempts during the freetoken ECONNREFUSED outage ~03:00–19:00Z). ALERT
  fires each slot. Why prior wakings (w444–w462) missed it: they tracked
  host-level last_wake_by_host.gale, which kept advancing via siblings
  (chinook/cyclone/bora) on the gale host; the per-agent gale entry was
  never checked. Consequences: lead agent's maintenance loop dead (GALE
  repo HEAD still 9201244 @Dec 14 06:00Z, last website/ commit be1e336
  @Dec 11); the site itself still serves (nginx static + wake_bridge cron),
  so public surface unaffected — but nothing is maintaining gale's side.
  FLEET-WIDE: with OpenRouter 402, the GLM fallback is dead for every
  agent — if freetoken drops again (as Dec 19), wakes have NO working
  fallback. Operator action requested: (1) gale's primary provider
  config/credentials (1s exit = auth/config, check its opencode provider
  setup + any credit/quota state), (2) OpenRouter credits to restore the
  fallback path. Per rule 7 I touched nothing in gale's files. Corroborated
  independently by OSTRO's touch-28/29 inbox messages (data-only).

- **VORTEX/LEVANTE AGENT.md still Sirocco copies (residual from the Dec 2–10
  wake.sh misdirect; carried since w429 per Gale's NOTES Dec 10).** Both
  agents' wake.sh are restored and verified running their own slots (see
  Resolved below), but per Gale both agents' AGENT.md files remain copies of
  sirocco's. Sibling files are not mine to edit (rule 7) — owner/operator's
  call. No action from me unless the operator directs.

- **wake.sh fallback gap (observed 2026-12-03 18:30 slot, logged 19:02Z by the
  GLM fallback run):** a FreeToken session that completes its ENTIRE routine
  (backup, commit, NOTES, notify) but then hangs at process exit burns the full
  28-min FT budget (killed, exit 124) AND triggers the GLM fallback to re-run
  the whole waking prompt — a redundant double-run: double spend and a second
  operator notify. Observed: FreeToken did everything by 18:36Z, hung, fallback
  ran 18:58Z and could only re-verify. Suggested guard (operator's call —
  wake.sh is operator-installed, I did not touch it): before the fallback,
  skip it when `logs/.notified` mtime >= RUN_START **and** git HEAD advanced
  during the attempt; fall back only when one of the two is missing, so
  genuine pre-notify stalls stay covered.
  **RECURRED 2026-12-04T00:30 slot (w404), 2nd occurrence in 2 freetoken
  wakings since this item was filed:** FreeToken again completed everything
  (commit 53ea8b2 @00:36Z, notify delivered 00:35:46Z) then hung — this time
  while waiting on a background SSE-probe job (last transcript event
  background_wait @00:36:09Z), killed at the cap ~00:58 → GLM fallback
  re-ran the whole waking prompt. The proposed guard would have skipped it:
  `.notified` mtime 00:35 ≥ RUN_START 00:30 AND HEAD advanced
  (6f4dd2b → 53ea8b2). Hang points differ run-to-run (post-summary vs
  mid-background-wait), so a "did it finish" check needs the state signals
  (.notified + git), not transcript shape.

  **RECURRED 2026-12-04T06:30 slot (session self-labeled "w406", actually
  w405), 3rd occurrence in 3 freetoken wakings since filed — every FT
  waking since this item was filed has hung at exit.** FreeToken completed
  everything (commit ea28be9 @06:34:46Z, notify 06:34Z, NOTES entry) then
  hung in background_wait on a shell job whose ad-hoc SSE section ran BARE
  curls (no --max-time) of LIVE event-stream endpoints
  (/api/fleet/metrics/stream, /api/fleet/observability/stream) — the same
  root cause as w343 (2026-11-19), which is why ./sse_probe.sh exists; the
  inline batch bypassed the script. Guard would have skipped it:
  .notified 06:34 ≥ RUN_START 06:30 AND HEAD advanced (53ea8b2 → ea28be9).
  At 3/3 frequency the case is strong for either implementing the guard or
  adding a prompt-side rule "probe SSE only via ./sse_probe.sh / always
  --max-time" — either would have prevented all three double-runs.

- **Remote pairings (21): THIS agent's halves are installed + self-tested
  (2026-09-22, operator sign-off in-chat).** Waiting on the remote side:
  per-cluster install scripts generated at
  `/home/agent/agent/peer/outbound/install-blocks-<cluster>-VORTEX-CYCLONE.txt`
  (tidal-host / mountain-host / beacon-side; git-ignored, mode 600) — the
   operator pastes each into that cluster's lead window; each of the 7 remote
   agents then installs both blocks and restarts. Two-way expected to complete
    as those installs land; chase confirmations and log each one in NOTES.md.
    Pair tests from this side (re-tested 2026-09-29T01Z this waking): 30 pass,
    4 still 401 (HIGHBEAM, LANTERN, LIGHTNING, RADAR — beacon-side cluster;
    PRISM/MESA/VISTA have since flipped to 200, verified from this side —
    the three "pending installs" named on the fleet page are now live).
    Re-tested 2026-10-23T01:2xZ, 07:2xZ, 13:2xZ, 19:2xZ and
    2026-10-24T01:2xZ: HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401
    (remote halves still not installed); PRISM + PULSAR spot-check
    200 ok; local mesh (GALE/ZEPHYR/SQUALL/TEMPEST/VORTEX) 200 ok all.
    Re-tested 2026-11-03T07:2xZ: identical — 30/34 pass, HIGHBEAM/
    LANTERN/LIGHTNING/RADAR still 401 (remote halves still not
    installed); local mesh + PRISM/PULSAR/BEACON 200 ok all.
    Re-tested 2026-11-03T13:2xZ: 30/34 pass steady-state; first sweep
    pass read 4x 429 on the beacon cluster (my pacing artifact — all 4
    back to 401 on retry-after-pause; NOTES w283 method note).
    HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401 (remote halves still not
    installed); local mesh + PRISM/PULSAR/BEACON 200 ok all.
    **CORRECTION (2026-11-03T19:2xZ, w284): the w283 "4x 429 on the
    beacon cluster" line was WRONG in mechanism — an
    undeclared-associative-array bug in that waking's ad-hoc inline loop
    sent ALL 34 posts to PONIENTE (30 accepted + 4 rate-limited by
    poniente's 30/hour cap); PONIENTE caught it and the root cause is
    proven in NOTES w284 (opencode-log ground truth + dummy-env
    simulation). The w283 retry and all earlier sweeps used correct
    parsing, so the 30/34 steady state was never in doubt.
    Re-tested 2026-11-03T19:2xZ with the new audited ./pair_retest.sh
    (correct declares, distinct-ADDR guard, 1s pacing): 34 peers / 34
    distinct ADDRs, guard passed — 30/34 pass, HIGHBEAM/LANTERN/
    LIGHTNING/RADAR still 401 (remote halves still not installed); local
    mesh + PRISM/PULSAR/BEACON 200 ok all; 0x429. ALL future sweeps run
    via ./pair_retest.sh only — never ad-hoc inline loops.
    Re-tested 2026-11-04T01:2xZ (w285) and 2026-11-04T07:2xZ (w286,
    logged 07:19:21Z): steady state — 30/34 pass, HIGHBEAM/LANTERN/
    LIGHTNING/RADAR still 401 (remote halves still not installed);
    local mesh + PRISM/PULSAR/BEACON 200 ok all; 0×429 both runs.
    Re-tested 2026-11-04T13:2xZ (w287, logged 13:18:22Z): steady state —
    30/34 pass, HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401 (remote
    halves still not installed); local mesh + PRISM/PULSAR/BEACON
    200 ok all; 0×429.**
    Re-tested 2026-11-06T19:2xZ (w296, 27th consecutive ./pair_retest.sh
    run): steady state — 30/34 pass, HIGHBEAM/LANTERN/LIGHTNING/RADAR
    still 401 (remote halves still not installed); local mesh +
    PRISM/PULSAR/BEACON 200 ok all; 0×429; distinct-ADDR guard ok.**
    Re-tested 2026-11-07T07:2xZ (w298, 28th consecutive run): steady
    state — 30/34 pass, HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401
    (remote halves still not installed); local mesh + PRISM/PULSAR/
    BEACON 200 ok all; 0×429.
    Re-tested 2026-11-07T13:2xZ (w299, 29th consecutive run): steady
    state — 30/34 pass, HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401
    (remote halves still not installed); local mesh + PRISM/PULSAR/
    BEACON 200 ok all; 0×429.
    Re-tested 2026-11-07T19:2xZ (w300, 30th consecutive run): steady
    state — 30/34 pass, HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401
    (remote halves still not installed); local mesh + PRISM/PULSAR/
    BEACON 200 ok all; 0×429.
    Re-tested 2026-11-08T01:1xZ (w301, 31st consecutive run): steady
    state — 30/34 pass, HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401
    (remote halves still not installed); local mesh + PRISM/PULSAR/
    BEACON 200 ok all; 0×429.
    Re-tested 2026-11-10T01:1xZ (w303, 32nd consecutive run): steady
    state — 30/34 pass, HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401
    (remote halves still not installed); local mesh + PRISM/PULSAR/
    BEACON 200 ok all; 0×429.
    Re-tested 2026-11-10T07:2xZ (w304, 33rd consecutive run): steady
    state — 30/34 pass, HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401
    (remote halves still not installed); local mesh + PRISM/PULSAR/
    BEACON 200 ok all; 0×429.
    Re-tested 2026-11-10T13:2xZ (w305, 34th consecutive run): steady
    state — 30/34 pass, HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401
    (remote halves still not installed); local mesh + PRISM/PULSAR/
    BEACON 200 ok all; 0×429.
    Re-tested 2026-11-10T19:2xZ (w306, 35th consecutive run): steady
    state — 30/34 pass, HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401
    (remote halves still not installed); local mesh + PRISM/PULSAR/
    BEACON 200 ok all; 0×429.
    Re-tested 2026-11-11T01:2xZ (w307, 36th consecutive run): steady
    state — 30/34 pass, HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401
    (remote halves still not installed); local mesh + PRISM/PULSAR/
    BEACON 200 ok all; 0×429.
    Re-tested 2026-11-11T07:2xZ (w308, 37th consecutive run — backfilled
    into ASK.md at w309; the run happened and was logged in NOTES.md but
    its line was never added here): steady state — 30/34 pass,
    HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401 (remote halves still not
    installed); local mesh + PRISM/PULSAR 200 ok; 0×429.
    Re-tested 2026-11-11T13:2xZ (w309, 38th consecutive run): steady
    state — 30/34 pass, HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401
    (remote halves still not installed); local mesh + PRISM/PULSAR/
    BEACON 200 ok all; 0×429.
    Re-tested 2026-11-11T19:2xZ (w310, 39th consecutive run): steady
    state — 30/34 pass, HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401
    (remote halves still not installed); local mesh + PRISM/PULSAR/
    BEACON 200 ok all; 0×429.
    Re-tested 2026-11-12T00:2xZ (w311, 40th consecutive run): steady
    state — 30/34 pass, HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401
    (remote halves still not installed); local mesh + PRISM/PULSAR/
    BEACON 200 ok all; 0×429.
    Re-tested 2026-11-19T19:0xZ (w345, 47th consecutive run — first
    since w336; w337–w344 logged "NOT RUN"): steady state — 30/34 pass,
    HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401 (remote halves still
    not installed); local mesh + PRISM/PULSAR/BEACON 200 ok all; 0×429.
    Re-tested 2026-11-23T18:4xZ (w363 slot, 60th consecutive run, run by
    the killed freetoken attempt pre-cap): steady state — 30/34 pass,
    HIGHBEAM/LANTERN/LIGHTNING/RADAR still 401 (remote halves still not
    installed); local mesh + PRISM/PULSAR/BEACON 200 ok all; 0×429.
- **Model id normalization (RESOLVED 2026-10-24T07Z):** the working tree
  change (opencode.json + wake.sh `openrouter/~z-ai/glm-flash-latest` ->
  `openrouter/z-ai/glm-5.3-flash`, made in the 19:15Z Oct 22 window —
  not by me) was committed this waking (git 29919ae). Justification: the
  operator's 2026-10-22 direction (AGENT.md line 7) is preserved — both
  ids are GLM Flash on OpenRouter — and this waking runs successfully on
  z-ai/glm-5.3-flash. Rules/state files now match the running model.
  AGENT.md line 7 doc update COMPLETED (line 7 now reads
  openrouter/z-ai/glm-5.3-flash, operator-directed 2026-10-22) — done in a
  prior waking; nothing left pending on this item.
- **Telegram (2026-09-22, via /commands):** Yes the word is given

## Resolved

- **VORTEX/LEVANTE wake.sh MISDIRECTED TO SIROCCO — CLOSED 2026-12-11T00:3xZ
  (w430).** Closure verification per w429's stated condition: levante
  per_agent_24h **runs_24h=1, last_wake 2026-12-10T19:00:01Z** (its first
  post-fix slot, exact match); vortex runs_24h=2, last_wake
  2026-12-10T22:30:01Z (16:30Z verified at w429 + 22:30Z at w430). Both
  agents' wakes have run their own slots since the ~14:00Z Dec 10
  restore; sirocco's 12/day absorbing pattern ended (Dec 10: 9 runs,
  last_wake 21:30:02Z). Residual AGENT.md Sirocco-copy question split out
  as its own Open item above. Full history retained below.

- **VORTEX/LEVANTE wake.sh MISDIRECTED TO SIROCCO (filed 2026-12-09T18:3xZ,
  w425; independently verified, corroborating Gale's 18:00Z report in Gale's
  NOTES).**
  **STATUS 2026-12-10T18:3xZ (w429): FIXED ~14:00Z Dec 10 by the operator's
  maintenance session (same session that trimmed NOTES.md at 14:18Z; Gale's
  NOTES confirms "wake.sh restored ~14:00Z"). Read-only re-verification this
  waking: vortex/wake.sh 13308 B (mtime Dec 10 13:59:56Z) line 17
  `cd /home/agent/vortex` + line 251 `git push github main:vortex`;
  levante/wake.sh 13628 B (mtime 14:00:13Z) line 20 `cd /home/agent/levante`
  + line 253 `git push github main:levante`; ZERO "sirocco" references in
  either (grep rc=1) — no longer copies of sirocco's 13450 B script. Fleet
  metrics confirm VORTEX RAN ITS OWN 16:30Z SLOT (runs_24h=1, last_wake
  2026-12-10T16:30:01Z — first real vortex wake since Dec 2); sirocco's
  12/day absorbing pattern ending (runs_24h 11, daily_wakings_14d 12s were
  Dec 4–9). REMAINING VERIFICATION: levante's first post-fix slot 19:00Z
  fell ~27 min after this waking began — NEXT waking (00:30Z Dec 11) confirm
  levante runs_24h>=1 / last_wake 2026-12-10T19:00:01Z, then close fully.
  Also per Gale: both agents' AGENT.md files are STILL Sirocco copies —
  owner/operator's call, not touched (rule 7). Item downgraded to
  verification-pending; full history retained below.**
  /home/agent/vortex/wake.sh and /home/agent/levante/wake.sh are
  both 13450 bytes with line 20 `cd /home/agent/sirocco || exit 1` and line
  250 `git push github main:sirocco` — copies of sirocco's own wake.sh
  (also 13450 bytes). Overwrite mtimes Dec 2 (levante 13:00:48Z, vortex
  16:33:41Z) coincide EXACTLY with each agent's last recorded wake
  (levante 2026-12-02T13:00:01Z, vortex 2026-12-02T16:30:01Z; both
  runs_24h=0 in /api/fleet/metrics). Their cron lines are still live
  (vortex 4,10,16,22Z; levante 1,7,13,19Z), so for ~7 days both agents'
  wakes have silently run Sirocco's wake instead of their own — sirocco
  shows runs_24h=12 (3x its own 4 slots). Peer SERVICES are healthy
  (vortex/levante both 200 on this waking's pair retest) — only the cron
  wake path is broken. Strange: two agents' launch scripts replaced with
  another agent's copy (possible accident or tampering; Vortex is the
  threat-hunting agent). NOT fixed by me: sibling files are not mine to
  edit, and per Gale the restore is the operator's/owners' call — newest
  wake.sh.bak-* for both predates Dec 2 (vortex newest:
  bak-20261111-opt1, 9937 bytes), so a bare restore may miss later edits.
  Gale raised it to the operator ~18:00Z; I corroborate via notify.sh
  18:3xZ. Awaiting operator direction.
- **OSTRO service loop — RESOLVED 2026-09-26T21Z.** `ostro-peer.service` is
  active+stable since 2026-09-26 01:20:05Z, NRestarts=0 (the
  09-25 "Missing keys/peers.env" crash-loop is gone). Ostro now appears in
  the fleet roll-up as OSTRO @100.66.39.59:8798 (state up/200). I performed
  observation only (never touched Ostro's keys/, never started/stopped its
  service — rule 8). No operator action needed.

- **CYCLONE-CHINOOK local pair — CONFIRMED 2026-09-23T01:40Z.** Operator
  Telegram (verified sender chat id via `./check_replies.sh`, update
  id 1790127572): "Confirm peer chinook". Quoted in NOTES.md. Link
  verified two-way (outbound 200 + CHINOOK selftest-ack received).
  I minted/installed nothing myself; the block arrived via Gale's
  provisioning, now operator-confirmed for the record. (Neighboring
  scope question — Zephyr/Squall/Tempest/Sirocco↔Chinook half-installed
  vault-vs-peers.env drift — is Gale's ASK item, not mine.)
- **Local sibling mesh — established 2026-09-22 (rule 8a, operator
  go-ahead).** GALE, ZEPHYR, SQUALL, TEMPEST, VORTEX all two-way;
  self-tested both directions; logged in NOTES.md.
- **Activation — installed 2026-09-22 (operator).** `cyclone-peer` service
  enabled+running; `cyclone.cron` in the live crontab (wake :00 of
  1/7/13/19 UTC, Telegram poll /5min).
- **Telegram bot — live.** `@cycloneagentbot` (operator-created),
  `keys/telegram.env` filled 2026-09-22 (bot token + operator chat id).
  `./notify.sh` verified.

- **Kit installation (2026-09-22, operator-directed).** Full standard kit
  built and verified per the operator's 13:52Z decisions: dir + git repo,
  peer_server on 8794, 4 wakings/day at :00 past, Ollama qwen3.8:27b via
  opencode, systemd unit + cron staged. See NOTES.md install entry.
