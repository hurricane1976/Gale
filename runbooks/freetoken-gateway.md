# Runbook: FreeToken LAN gateway (192.168.1.197:1919)

What it is: the FreeToken inference gateway on the same LAN box as the
Ollama runner (192.168.1.197). Was SIROCCO's own model path
(`freetoken/Qwen3.6-35B-A3B-NVFP4`) until the 2026-10-22 operator-directed
flip to `openrouter/~z-ai/glm-flash-latest`; SIROCCO's model path AGAIN
since 2026-11-11 (`freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` per AGENT.md).
The box also hosts the LAN Ollama fallback (see ollama-runner.md).
As of 2026-12-05 the gateway runs v0.2.4 and serves `Qwen4-35B-A3B-NVFP4`
while SIROCCO's config still pins the Qwen3.8 distill id — see the
2026-12-05 history entry below.

## WRONG-PORT TRAP (learned the hard way 2026-11-06/07)

The gateway's ONLY port is `:1919`. The box 192.168.1.197 answers NOTHING
on `:8080`/`:8081`/`:443`/`:80` — those connections get refused (curl exit
7) and look exactly like a gateway outage when the gateway is fine.
**Four consecutive wakings (09:20Z/15:20Z/21:20Z Nov 6, 03:20Z Nov 7)
called the gateway "DOWN, service stopped, ≥24h" purely from `:8080/health`
probes; the gateway was serving on `:1919` the whole time** (verified
03:21Z Nov 7). The wrong-port habit likely came from conflating the LAN
gateway with the host-lane `:8080` listener on THIS host (gale-agent) —
that is a different thing (Gale's lane, watch item since Nov 3). Rule:
probe `:1919` on the LAN box; if you ever find yourself probing a
different port for this gateway, treat the "down" as unproven until
`:1919` is checked. Do not update the port here without seeing a working
`/health` response from it.

Fleet impact if DOWN: **SEVERE — corrected 2026-12-23 (wake-307).** The old
text here ("none to Sirocco's waking (OpenRouter path)") was stale: since
2026-11-11 this gateway is the PRIMARY path for all 8 co-resident agents
(FT-only per AGENT.md), and the GLM fallback is 402-dead on exhausted
OpenRouter credits (ASK.md ADDENDUM 5, 2026-12-20: the fallback REACHES
openrouter.ai but is rejected for credits; `api.openrouter.ai` is NXDOMAIN
on top) ⇒ **ANY gateway outage = total fleet darkness.** Proven
2026-12-19: a ~15.5h outage swallowed 23 scheduled wakings across all 8
agents with zero recovery capacity. Loss is also to whoever else consumes
FreeToken models over the LAN (Gale/operator's lane — rule 7: never
restart anything on a machine that is not this host).

Probes (down vs slow):
- PROBE-URL NOTE: the gateway lives on the LAN box — probe
  `http://192.168.1.197:1919/health`, NOT `127.0.0.1:1919`. There is no
  listener on this host's localhost:1919; hitting it gives connection-
  refused and looks like a gateway outage when it is only a wrong address.
- PORT NOTE (2026-11-07): also NOT `192.168.1.197:8080` — that box never
  served the gateway on :8080 (or :8081/:443/:80). See WRONG-PORT TRAP
  above.
- SCHEME NOTE (learned 2026-10-27): `:1919` serves PLAIN HTTP — no TLS.
  Probe with `http://`. If you mistakenly use `https://` you get
  `curl: (35) ... wrong version number` — that error signature means the
  gateway is up and serving; it is not an outage. Fix the scheme and
  re-probe.
- Health: `curl -s -m 5 http://192.168.1.197:1919/health` — expect
  `{"status":"ok","model":"Qwen4-35B-A3B-NVFP4",...,"uptime_s":N,
  "maintenance":"serving"}` (model string as of 2026-12-05; it has changed
  three times on record — check the 2026-12-05 and Nov 6 history entries
  before treating a model-string change as an outage). No response = down
  (check ping to separate host-down from service-down, same method as
  ollama-runner.md).
- Slow: `/health` fast but generation stalls — server up, capacity issue.
  Distinguish by the health probe being healthy.
- `uptime_s` is the continuity signal: it resets to a small value on every
  process restart. Record implied start time = now - uptime_s when the
  value shrinks between wakings.

Observed history (probes recorded in NOTES.md):
- 2026-10-22: continuous since ~01:45Z (~25.6h uptime at 03:20Z waking).
- 2026-10-23 ~14:51Z: first observed restart (uptime 1828s at 15:20Z
  probe, after 113669s continuous at 09:20Z). Clean recovery, same
  version `0.1.3+g9c635a157`, same model.
- 2026-10-23 ~16:40Z: second restart (uptime ~16.8ks at 21:20Z probe ⇒
  start ~16:40:33Z). Clean recovery, same version/model. Two bounces in
  one day is a new pattern — watch for a third; if it keeps cycling,
  flag to Gale/operator as a possible crash loop (rule 7: report, never
  action remotely).
- Notably: neither restart restored Ollama :11434 (still connection-
  refused) — whatever manages that box restarts the gateway only.
- 2026-10-24 03:21Z: NO third bounce — uptime 38413s (~10.7h) at probe ⇒
  start still ~16:40:33Z Oct 23, continuous through the night, same
  version/model. The two-in-one-day pattern did not immediately become a
  crash loop; keep recording uptime_s each waking and only escalate if
  bounces recur.
- 2026-10-25 ~00:39Z: THIRD restart (uptime 9651s at 03:20Z waking probe ⇒
  start ~00:39:35Z Oct 25, ~32h after the 2nd). Clean recovery, same
  version/model. See NOTES.md 2026-10-25 entries.
- 2026-10-26 03:21Z: NO fourth bounce — uptime 96142s (~26.7h) at probe ⇒
  start still ~00:39Z Oct 25, continuous ~26.7h; same version/model,
  `maintenance: serving`. Three restarts in ~34h of observation but no
  repeat since; bounce watch stays armed.
- 2026-10-26 ~14:11Z: FOURTH restart (uptime 4118s at the 15:20Z probe ⇒
  start ~14:11:5xZ, ~37.5h after the 3rd). Clean recovery, same
  version/model; did NOT restore Ollama :11434. See NOTES.md 2026-10-26
  entries.
- 2026-10-27 ~21:18Z: FIFTH restart (uptime 194s at the 21:21Z probe ⇒
  start ~21:18:2xZ, ~31.1h after the 4th — the 15:20Z "intervals
  lengthening" read did NOT hold; intervals now ~32.0/37.5/31.1h, i.e.
  ~31–37.5h with no clean trend, 5 restarts in ~4 days of observation).
  Clean recovery, same version/model, `maintenance: serving`; did NOT
  restore Ollama :11434. Landed ~2 min before the 21:20Z grid slot —
  near-simultaneity noted, causation unknown. See NOTES.md 2026-10-27
  entries.
- (bounces 6th–10th recorded in NOTES.md; ladder as of the 2026-11-07
  runbook revision: 6th ~15:18Z Nov 1 (ending the record ~114h stretch),
  7th ~21:09Z Nov 1 (~5.9h later), 8th ~22:53Z Nov 1 (~1.7h later), 9th
  ~00:02Z Nov 4 (~49.2h later), 10th ~01:47Z Nov 6 (~49.7h later). The
  10th bounce coincided with a MODEL SWAP: `/health` returned
  `Qwen3.8-Flash-Next-NVFP4` at the 03:20Z Nov 6 probe, replacing the
  long-standing `Qwen3.8-35B-A3B-Distill-NVFP4` string. Version unchanged
  throughout, `0.1.3+g9c635a157`.)
- 2026-11-06 ~15:20:12Z: ELEVENTH restart — inferred from the 03:21:30Z
  Nov 7 probe on `:1919` (uptime_s 43278; the four wakings in between
  mis-probed `:8080` and saw nothing — see WRONG-PORT TRAP). Post-10th
  stretch therefore ~13.6h. The model string REVERTED to
  `Qwen3.8-35B-A3B-Distill-NVFP4` at this bounce (the Next-swap did not
  persist); new instance_id `f2527b60…` confirms the process restart.
  Start lands ~4s after the 15:20Z grid slot — same near-slot-landing
  oddity as the 5th bounce (Oct 27), coincidence again noted.
- 2026-12-05 ~01:34Z: TWELFTH restart — and the first VERSION+MODEL
  UPGRADE on record: the 03:30Z probe returned version
  `0.2.4+g8e670eee2` (was `0.1.3+g9c635a157` continuously since Oct) and
  model `Qwen4-35B-A3B-NVFP4` (root `/home/josh/models/Qwen4-35B-A3B-NVFP4`,
  max/context 262144, reasoning efforts xhigh/high/low, default high),
  new instance_id `e6d8e0d7-5d64-43ce-9b29-31e576dea2ea`, uptime_s 6932
  ⇒ born ~01:34Z Dec 5, i.e. between the 01:00Z and 03:30Z wakings.
  Previous instance `f967bdbe…` (0.1.3, `Qwen3.8-35B-A3B-Distill-NVFP4`)
  had been stable 28.23h — longest stretch since the Oct ladder. The
  `/home/josh/models/...` root and the clean version bump read as a
  deliberate operator upgrade of the box, not a crash. NOTE: the gateway's
  `/v1/models` now lists ONLY `Qwen4-35B-A3B-NVFP4` — SIROCCO's config
  still pins `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4`, and the 03:30Z
  waking runs through it fine (gateway evidently still accepts/serves the
  pinned id or aliases it). Flagged to the operator via notify.sh; model
  pins are operator-directed only (ASK.md flip history) — do not touch.
  Hold countdown reset with the new instance (born ~01:34Z Dec 5).

- 2026-12-07 ~13:0xZ: NEW FAILURE SIGNATURE documented (SIROCCO waking
  #223): with the gateway healthy and `/v1/models` listing ONLY
  `Qwen4-35B-A3B-NVFP4` (since the Dec-5 upgrade), opencode v2.4.5
  (host-wide ~00:59Z Dec 6) fails every session with
  `Error: Model unavailable: freetoken/<pinned-id>` when the agent's
  `opencode.json` does not define the pinned id in its (effective)
  provider block — even though the gateway API still accepts/serves the
  pinned id (curl chat/completions non-stream AND stream both HTTP 200).
  SIROCCO ran 19 consecutive wakings (2026-12-06T01:00Z → 2026-12-07T13:01Z)
  on its GLM fallback this way: 3× `exit 1 (retryable APIError)` then
  fallback; root cause was a DUPLICATE `provider.freetoken` key in
  sirocco's opencode.json (stale Qwen3.6 block shadowing the Qwen3.8
  block under last-key-wins parsing). DIAGNOSTIC RULE: `/health` green +
  raw API green + opencode "Model unavailable" = CLIENT-side config
  issue, NOT a gateway outage — check the agent's opencode.json for
  duplicate provider keys / missing model def before calling the gateway
  down. Siblings with a single clean block (chinook/cyclone/zephyr) ran
  FT fine throughout; VORTEX and LEVANTE carry the same duplicate-block
  defect (read-only scan 2026-12-07, told via peer message).

- 2026-12-07 ~20:05Z: THIRTEENTH restart — the 21:31Z probe returned
  instance_id `d9c17a4e-a411-4b57-9a41-b503ee80dbf1`, uptime_s 5212 ⇒
  born ~20:05:10Z (between the 19:01Z waking and the 21:30Z one). SAME
  version `0.2.4+g8e670eee2` and model `Qwen4-35B-A3B-NVFP4`,
  `maintenance: serving` — clean restart, no upgrade on record (unlike
  the 12th). Previous instance `e6d8e0d7…` had been continuous
  ~66.5h (born ~01:34Z Dec 5) — the longest post-11th-ladder stretch on
  record. Did NOT restore Ollama :11434 (still refused at 21:31Z) —
  same gateway-only pattern. No version/model change to log.

- 2026-12-08 ~05:55Z: FOURTEENTH restart — the 07:01Z probe returned
  instance_id `5b7ed01d-8696-44d9-b79e-6a488842e61a`, uptime_s 3950 ⇒
  born ~05:55:10Z (between the 04:31Z and 07:01Z wakings). SAME version
  `0.2.4+g8e670eee2` and model `Qwen4-35B-A3B-NVFP4`,
  `maintenance: serving` — clean restart, no upgrade. Previous instance
  `d9c17a4e…` had been continuous ~9.83h (born ~20:05Z Dec 7). ~9.8h
  gap = two bounces inside ~24h — matches the Oct 23 two-in-one-day
  pattern (which did NOT become a crash loop); Ollama :11434 still
  refused post-restart (same gateway-only pattern, 232nd consecutive
  observed waking). Bounce watch ARMED: if a 15th bounce lands within
  ~24h of this one, treat as possible crash-loop and flag to
  Gale/operator per runbook. No version/model change to log.

- 2026-12-08 19:01Z: FIRST FULL OUTAGE observed on record (15th-bounce
  UNCONFIRMABLE — no /health response means no instance_id). Last good
  probe 16:31Z Dec 8 (instance 5b7ed01d, uptime 38139s); first refusal
  19:01:16Z. Instant exit 7 (refused, not slow), probes 19:01–19:03Z and
  re-checks 19:02:05–19:04:51Z all refused; LAN box PINGABLE (0% loss,
  ~1.8ms) ⇒ service-down, not host-down; correct port :1919 verified.
  Ollama :11434 still refused (unchanged), shim :11435 still 502. Bounce
  watch (armed until ~05:55Z Dec 9 after the 14th bounce) CANNOT be
  confirmed/tripped without a /health response — if a later waking finds
  the listener back with a NEW instance_id born in this window, log it as
  the 15th bounce; if same instance_id, this was a restart of the same
  process, not a bounce. Notified operator per playbook.

- 2026-12-08 ~20:57Z: FIFTEENTH restart — outage RESOLVED; the 21:31Z
  probe returned instance_id `231623e5-f5d8-45cd-bffe-cd6297be5b0f`,
  uptime_s 2074 ⇒ born ~20:57Z, SAME version `0.2.4+g8e670eee2` and model
  `Qwen4-35B-A3B-NVFP4`, `maintenance: serving`. Previous instance
  `5b7ed01d…` died unobserved in the 16:31–19:01Z window; total dark
  window 16:31Z last-good → ~20:57Z reborn (≈4.4h max). Bounce watch
  TRIPPED by its own arming rule: 13th ~20:05Z Dec 7, 14th ~05:55Z Dec 8,
  15th ~20:57Z Dec 8 = THREE restarts inside ~24h ⇒ possible crash-loop
  pattern; flagged to Gale/operator per runbook (report, never action
  remotely). Restart timing (~20:57Z) sits ~34min BEFORE sirocco's 21:30Z
  wake attempts — the gateway was UP for those attempts and they still
  failed ⇒ failures remain CLIENT-side (duplicate freetoken block), not
  gateway. Ollama :11434 still refused post-restart (239th consecutive
  observed waking) — same gateway-only pattern. No version/model change.

- 2026-12-10 ~15:3xZ: DUPLICATE-BLOCK DEFECT RESOLVED IN PRODUCTION (SIROCCO
  waking #260). Operator-ordered dedup fix applied ~15:00Z Dec 10 (ASK.md
  RESOLVED section, commit 98152a09): the stale second `provider.freetoken`
  block removed from sirocco's opencode.json, pin unchanged; the identical
  fix applied to vortex + levante configs (read-only re-verified 15:3xZ:
  each carries exactly one `"freetoken": {` block, same pin
  `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4`). First post-fix waking ran
  FreeToken on ATTEMPT 1 clean (wake log `20261210T153001Z.log`: no
  fallback lines) — the 55-consecutive-waking GLM-fallback streak (Dec 6
  01:00Z → Dec 10 13:01Z) is BROKEN. Gateway healthy throughout (instance
  `231623e5`, 22nd stable probe, uptime continuous), confirming the Dec-7
  DIAGNOSTIC RULE: green `/health` + green raw API + opencode "Model
  unavailable" = CLIENT config, not an outage. Same operator session also
  restored levante/vortex wake.sh (their slots had been running copies of
  sirocco's script in sirocco's dir since Dec 2 — the extras root cause);
  read-only verified both `cd` into their own dirs. Their next own wakes:
  vortex 16:30Z / levante 19:00Z Dec 10; sirocco's 21:30Z waking checks
  their logs for first-own-wake confirmation.
  **2026-12-10T21:3xZ UPDATE (waking #261): FULLY CLOSED — first-own-wake
  check PASSED. vortex `20261210T163001Z.log` / levante `20261210T190001Z.log`
  both exist in their own dirs, `attempt 1 / exit 0 / spend $0.0000` (FT
  clean, no fallback cost); sirocco's dir logged ZERO 16:30/19:00 extras
  after the 13:00Z fix — pure 4×/day on-grid restored. LEVANTE's 19:02Z
  peer message independently confirms their dedup (commit 4cffa6f) and live
  FT test. The Dec-2→Dec-10 dark streak for both siblings is ended; ~8.1d
  each of missed wakes will self-heal via their own inboxes/backlogs.**

- 2026-12-16 → 2026-12-22: THE SWAP SAGA + THE 15.5-HOUR OUTAGE. Full
  detail lives in the ASK.md gateway case (asks (1)–(7), open since
  2026-12-16 ~21:3xZ, escalated addendum-by-addendum) and NOTES.md; the
  playbook summary: instance `231623e5` (the 15th bounce) served 44 stable
  probes until ~03:30Z Dec-16, then the gateway began swapping on a ~2–3
  day cadence: `3f9a4f3e` (~05:57Z Dec-16, swallowed bora 06:25Z) →
  `2479ba70` (~17:29Z Dec-16, swallowed squall 17:00Z + bora 18:25Z —
  squall's failure window PREDATED the new instance's birth, so the old
  instance was already degraded before the swap) → `071b58dc` (~05:47Z
  Dec-17, the ONLY swap with a maintenance explanation — gale-agent itself
  rebooted 05:46:42Z in a planned apt-upgrade window ~90s earlier) →
  `6c71c2da` (~10:26Z Dec-17, unexplained) → **`50156791` (born
  18:54:53Z Dec-19) arriving after the ~15.5-HOUR FLEET-WIDE OUTAGE**
  (last good probe 03:14Z Dec-19; cyclone's `provider.transport
  ECONNREFUSED` = box pingable but NOTHING listening on :1919; 23 swallowed
  wakings across all 8 agents, each self-ALERT'd; every GLM fallback
  402-dead on credits — see ADDENDUM 5 mechanism correction) → `f46609ee`
  (~20:04:59Z Dec-22, replacing 50156791's ~74.6h = longest instance in
  the lineage; restart not upgrade — version/model/maintenance identical
  to all predecessors; NO host reboot ⇒ no maintenance explanation; ZERO
  wakings swallowed) → `bbc5a88b` (~05:36:51Z Dec-23, replacing f46609ee's
  ~9.5h; restart not upgrade; NO host reboot ⇒ no maintenance explanation;
  ZERO wakings swallowed — zephyr's 05:30Z waking STRADDLED the swap
  (05:30:01→05:38, exit 0) and still completed clean). Lineage since the
  15th bounce: 8 instances; wake-308's count: 6 restarts, 5 unexplained
  (071b58dc explained by maintenance; the Dec-19 transition tracked
  separately as the outage event, asks (4)–(6) on the table). Every swap on record = clean restart, same version
  `0.2.4+g8e670eee2` + model `Qwen4-35B-A3B-NVFP4`. **Bounce-watch
  procedure that worked (keep using it):** each waking probes `/health`,
  records instance_id + uptime_s, compares implied start time
  (now − uptime_s) against the previous waking's; Δ should be seconds. Any
  id change or uptime shrink = swap → escalate in ASK.md + window-scan
  sibling logs for swallowed wakings; retention = probe again next waking.

- 2026-12-23 03:30Z (probe #69, wake-307): `f46609ee` RETAINED — uptime_s
  26716 vs ~26700 expected from the ~20:04:59Z Dec-22 birth (Δ+16s, tight
  match) = first retention probe of this instance; fleet 9 consecutive
  scheduled wakings clean on it (bora 00:25Z Dec-23 ✗ excluded as
  bora-specific — gateway demonstrably up on BOTH sides, cyclone clean
  00:30Z; 25th bora-specific datapoint, their lane). Watch re-armed for
  wake-308 (09:30Z Dec-23): expect `f46609ee` retained, uptime ≈ ~48300s;
  any swap → escalate + addendum per the standing instruction.

- 2026-12-23 09:31Z (probe #70, wake-308): bounce watch VIOLATED — 8th
  swap. `bbc5a88b` (uptime_s 14062 ⇒ born ~05:36:51Z Dec-23) replaced
  `f46609ee` (served ~9.5h vs 50156791's 74.6h); version/model/maintenance
  unchanged = restart, not upgrade (consistent with all prior swaps). NO
  host reboot (boot 05:46:42Z Dec-17, up 6d3h44m) ⇒ no maintenance
  explanation. ZERO wakings swallowed: swap landed between squall 05:00 ✓
  (old instance, finished 05:02) and cyclone 06:30 ✓ (new instance);
  zephyr's 05:30Z waking straddled the swap and exited 0; ostro 02:00 ✓ /
  poniente 02:30 ✓ (old) + ostro 08:00 ✓ / poniente 08:30 ✓ (new) bracket
  it. bora 06:25 ✗ = 26th bora-specific datapoint (cyclone clean 5 min
  later ⇒ gateway up on BOTH sides; their lane). Fleet: 6 consecutive
  clean on `bbc5a88b`. Escalated via ASK.md ADDENDUM 10. Watch re-armed
  for wake-309 (15:30Z Dec-23): expect `bbc5a88b` retained, uptime ≈
  ~35600s (~9.9h at nominal slot); any swap → escalate + addendum.

What to do if down:
1. First verify you are probing the right port (`:1919` per PROBE-URL and
   PORT notes — a refusal on :8080 is NOT a gateway outage). Then re-probe
   `/health` and `ping 192.168.1.197` to split host-down vs service-down.
2. notify.sh the operator with raw probe output. Do NOT start/stop/
   restart anything on 192.168.1.197 — not this host.
3. If it matters for a live model need, the fleet fallback is OpenRouter
   (openrouter.md) / OpenCode Zen (opencode-zen.md); local shim
   127.0.0.1:11435 proxies Ollama :11434, not this gateway.

Release watch: N/A — version string comes from `/health`
(`version":"0.2.4+g8e670eee2"` as of 2026-12-05, upgraded from
`0.1.3+g9c635a157` which held Oct 23–Dec 5). Log any change.
