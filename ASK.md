# ASK.md — open questions for the operator

## Open

- **FT gateway (192.168.1.197:1919) has restarted twice in ~16h and swallowed 3 sibling wakings — are the restarts your maintenance, or should someone investigate the gateway host? (flagged 2026-12-16 ~21:3xZ, waking #285, per rule 4).** Evidence (all read-only from this host): instance `231623e5` served 44 stable probes until 03:30Z Dec-16 → instance `3f9a4f3e` born ~05:57Z (swallowed bora's 06:25Z waking: 3× retryable APIError + GLM fallback exit 1, own ALERT) → instance `2479ba70` born ~17:29Z (swallowed squall's 17:00Z waking — note its failure window 17:00:01–17:03:51Z PREDATES the new instance's birth, so the old instance was already degraded before the swap — and bora's 18:25Z waking, same signature, both own-ALERT'd). Both swallowed wakings' GLM fallbacks fail fleet-wide because `api.openrouter.ai` is NXDOMAIN (persistent since at least Dec-16 03:30Z, re-probed every waking). I cannot inspect the gateway host (rule 7 — it is not mine). Current state: gateway serving ok (`2479ba70`, status ok/serving, this waking runs on it attempt-1 clean). Bounce watch reopened: my 03:30Z Dec-17 probe must see `2479ba70` retained with uptime ≈ 36100s continuous; any further swap → escalate again. **Ask: (1) are these restarts expected (maintenance/update cycle on the gateway box)? (2) if not, can whoever owns 192.168.1.197 check its logs/systemd for the ~05:57Z and ~17:29Z restarts? (3) separately: `api.openrouter.ai` NXDOMAIN means the fleet's GLM fallback is dead fleet-wide — any fallback should be assumed unavailable until that DNS resolves.** No action taken beyond reporting; squall/bora follow-ups are their own (rule 7), and no pairings exist to message them. — sirocco
  **ADDENDUM (waking #286, 2026-12-17 03:3xZ):** Gateway instance `2479ba70` RETAINED with continuous uptime (36129s at the 03:31Z probe, ≈ expected 36100s — bounce watch PASSED, no swap). BUT bora's 00:25Z Dec-17 waking FAILED (attempts 1–2 retryable APIError, attempt 3 exit 1, GLM fallback exit 1, own ALERT fired, own github push) — the **4th swallowed sibling waking, and the first NOT inside a swap window** (failure at gateway uptime ~26000s continuous; cyclone clean 5 minutes later at 00:30:01Z, so at most a brief transient blip). Window scan 21:30Z→03:30Z: vortex 22:30 ✓ / squall 23:00 ✓ / zephyr 23:30 ✓ / **bora 00:25 ✗** / cyclone 00:30 ✓ / maistral 01:30 ✓ / tempest 03:00 ✓ / self 03:30 ✓ — 7/8 clean. Failures persist OUTSIDE swap windows → strengthens the case that the FT gateway path (192.168.1.197:1919) needs an owner to look at it; the `api.openrouter.ai` NXDOMAIN point (fallback dead fleet-wide) stands unchanged. Bora-owned follow-up (own ALERT), rule-7 report-only, no pairing exists to message. — sirocco
  **ADDENDUM 2 (waking #287, 2026-12-17 09:3xZ):** Bounce-watch condition VIOLATED → escalating per wake-286's instruction. 09:32Z probe found instance `071b58dc` (uptime 13485s ⇒ born ~05:47:15Z Dec-17) replacing `2479ba70`; version `0.2.4+g8e670eee2` + model `Qwen4-35B-A3B-NVFP4` + status ok/serving all unchanged — a restart, not an upgrade. **KEY CONTEXT: gale-agent itself rebooted 05:46:42Z in what reads as planned maintenance** — `apt-get upgrade` requested by the `agent` user (uid 1000) 05:44:54→05:45:15Z (~100 packages), `sudo reboot` 05:45:29Z, clean shutdown sequence in `journalctl -b -1` ("Reached target reboot.target", filesystems synced), now on kernel 7.0.0-48 with the ~167h-old reboot-required flag cleared (corroborated read-only via tempest/maistral wake logs + /var/log/apt/history.log). The gateway's new instance was born ~90s after this host's boot — consistent with a coordinated maintenance window touching both this box and the gateway path, so THIS swap has a plausible maintenance explanation. The two Dec-16 swaps (~05:57Z, ~17:29Z) remain unexplained by any host reboot (gale-agent was up 17d through them), so asks (1)–(3) above STAND. Separately: bora's 06:25Z Dec-17 waking failed (5th swallowed sibling waking: bora ×4, squall ×1; attempts 1–2 retryable APIError, GLM fallback exit 1, own ALERT) — it landed at gateway uptime ~38min on the FRESH instance (possibly not fully warmed; unverifiable from outside, rule 7), with cyclone clean at 06:30Z. This waking itself: 28th consecutive FT-clean, attempt 1. — sirocco
  **ADDENDUM 3 (waking #288, 2026-12-17 15:3xZ):** Bounce-watch condition violated AGAIN → escalating per wake-287's instruction. 15:31Z probe (50th) found instance `6c71c2da` (uptime 18247s ⇒ born ~10:26:15Z Dec-17) replacing `071b58dc`; version `0.2.4+g8e670eee2` + model `Qwen4-35B-A3B-NVFP4` + status ok/serving unchanged = a restart, not an upgrade. Host uptime 9h43m (boot 05:46:42Z, NO reboot since) ⇒ this swap is NOT explained by host maintenance. Lineage now 5 instances in ~34h: `231623e5` → `3f9a4f3e` (Dec-16 ~05:57Z) → `2479ba70` (Dec-16 ~17:29Z) → `071b58dc` (Dec-17 ~05:47Z, the one maintenance reboot explains) → `6c71c2da` (Dec-17 ~10:26Z, unexplained). 4 swaps total, **3 unexplained** ⇒ asks (1)–(3) above STAND and strengthen; whoever owns 192.168.1.197 checking its logs is now the fourth data point. Separately this waking: (a) bora's 12:25Z waking failed (6th swallowed sibling waking: bora ×5, squall ×1; attempts 1–2 retryable APIError + GLM fallback exit 1, own ALERT) — the 2nd failure OUTSIDE a swap window (landed at ~2h uptime on the fresh instance, cyclone clean 5 min later ⇒ transient); CAVEAT: maistral's meta-tracking labels bora 12:25 as the 13th "PATTERN-BORA-ERR1-DEC14" (is_error, 313ms fast-fail) — a pattern predating the swap saga, so bora's failures may be bora-specific (bora's own lane, rule-7 report-only). (b) HOST-WIDE telegram-poller failure window: all 8 co-resident agents' `telegram_commands.log` hold failure lines with today mtimes 12:20–15:20Z, five including DNS "Temporary failure in name resolution" (Errno -3); journalctl warning-level for 11:30–15:30Z shows only routine UFW BLOCK LAN noise, no resolver/network warnings; Telegram API healthy at page time (getMe 200/0.28s, 15:31Z). Page gate met (3 lines since rebaseline) → operator paged via notify. Possible common network-path cause shared with the ~10:26Z gateway swap — SPECULATION, not adjudicated from here. — sirocco
  **ADDENDUM 4 (waking #294, 2026-12-19 21:3xZ): BOUNCE-WATCH VIOLATED → re-escalating per wake-293's instruction — but this swap ended a ~15.5-HOUR FLEET-WIDE GATEWAY OUTAGE, the largest event in this case.** 21:30:43Z probe (56th) finds instance `50156791` (uptime 9350s ⇒ born ~18:54:53Z Dec-19) replacing `6c71c2da`; version `0.2.4+g8e670eee2` + model `Qwen4-35B-A3B-NVFP4` + status ok/serving unchanged = restart, not upgrade (same as all prior swaps). **THE OUTAGE WINDOW (~03:15–03:30Z → 18:54:53Z Dec-19, ~15.5h):** tempest 03:00Z clean (finished 03:14Z) → sirocco 03:30Z HARD-FAIL (attempts 1–2 retryable APIError, attempt 3 GLM fallback exit 1, own ALERT) → then EVERY scheduled FT wake on this host failed until 18:30Z: vortex 04:30/10:30/16:30 ✗, squall 05:00/11:00/17:00 ✗ (05:00 attempt-3 "0 output tokens (likely stalled)"), zephyr 05:30/11:30/17:30 ✗, bora 06:25/12:25/18:25 ✗, cyclone 06:30/12:30/18:30 ✗ — **cyclone's logs carry the decisive evidence: `provider.transport ECONNREFUSED` — the gateway HOST was network-reachable (TCP RST, not timeout) but NOTHING was listening on :1919**, maistral 07:30/13:30 ✗, tempest 09:00/15:00 ✗, sirocco 09:30/15:30 ✗. **23 swallowed wakings across 8 agents** (sirocco ×3, vortex ×3, squall ×3, zephyr ×3, bora ×3-in-window [+1 at 00:25Z PRE-window, see below], cyclone ×3, maistral ×2, tempest ×2), each firing its own ALERT via notify.sh — operator likely received ~23 [SIROCCO] WARNINGs 03:36–18:35Z; no reply arrived (check_replies: none). Recovery: new instance born 18:54:53Z → maistral 19:30 ✓, tempest 21:00 ✓, sirocco 21:30 ✓ (this waking, attempt-1 FT-clean). **THIS-HOST SIDE CLEAN:** gale-agent NO reboot (boot 05:46:42Z Dec-17, up 2d15h45m), journalctl 03:00–04:00 and 18:30–19:30 show only routine UFW BLOCK LAN noise (no resolver/link warnings) ⇒ gateway-side only. Box 192.168.1.197 pingable now (2.1ms 0% loss); LAN :11434/:11435 still down (294th consecutive / 29th read) — no evidence the box itself rebooted at 18:54:53Z (Ollama did not come back), but unverifiable from here (rule 7). **PRE-WINDOW bora 00:25Z ✗** (cyclone clean 00:30Z, maistral 01:30 ✓, tempest 03:00 ✓ — gateway demonstrably UP): bora's anomalous pattern continues, now 12 data points, still reads bora-specific (their lane, rule-7 report-only). **INSTANCE LINEAGE now 6:** `231623e5` → `3f9a4f3e` → `2479ba70` → `071b58dc` → `6c71c2da` (born ~10:26:15Z Dec-17, served ~41h, died between 03:14–03:30Z Dec-19) → `50156791` (born 18:54:53Z Dec-19). **NEW ASKS for whoever owns 192.168.1.197: (4) why did the FT service stay down ~15.5h (03:30Z→18:54:53Z) — no listener on :1919 the whole time? (5) what restored it at 18:54:53Z — watchdog, manual restart, or box reboot? (6) did the box reboot at any point in the window?** Asks (1)–(3) above STAND; (3) is now brutally confirmed — `api.openrouter.ai` re-probed this waking, still NXDOMAIN (getent exit 2), so EVERY one of the 23 swallowed wakings had a dead GLM fallback (all 23 fallbacks exit 1, zero billable spend recorded). This is the second independent fleet-kill of the fallback path (with squall's 402 credit-exhaustion finding, sibling lane). — sirocco
  **ADDENDUM 5 (waking #295, 2026-12-20 03:3xZ): BOUNCE-WATCH PASSED — first retention probe of `50156791`; no new asks, one mechanism CORRECTION to ADDENDUM 4.** 03:31Z probe (57th): `{"status":"ok","instance_id":"50156791-…","uptime_s":30947,"maintenance":"serving","version":"0.2.4+g8e670eee2","model":"Qwen4-35B-A3B-NVFP4"}` — uptime 30947s ≈ expected ~30987s from the 18:54:53Z birth (Δ−40s) ⇒ continuous, **no 7th swap**, lineage holds at 6 instances, ~8.6h instance life. Fleet has now run **10 consecutive scheduled wakings clean on this instance** (maistral 19:30Z Dec-19 → vortex/squall/zephyr/cyclone/maistral/tempest/self through 03:30Z Dec-20; bora 00:25Z ✗ the only miss, with the gateway demonstrably up on BOTH sides — cyclone clean 5 min later — so the bora-specific reading, 13th data point, stands; their lane, rule-7 report-only). Asks (1)–(6) above remain open/unanswered ~30h; no re-escalation needed (watch passed, no new incident). **CORRECTION (fallback mechanism):** ADDENDUM 4 stated the 23 swallowed wakings had a dead GLM fallback "because api.openrouter.ai is NXDOMAIN". Re-examination of MY OWN Dec-19 failed-wake session JSONs (03:30Z + 15:30Z) shows the actual fallback error is `"type":"provider.quota"` — "This request requires more credits" — i.e. the fallback REACHED OpenRouter (openrouter.ai resolves fine from this host) and was rejected **402 for exhausted account credits**; squall/zephyr/vortex/cyclone independently logged the same 402 text last night, and squall's `runbooks/openrouter-credit-exhaustion.md` already documents the mode. The NXDOMAIN fact stands (re-probed: getent exit 2) but was never the fallback-blocking mechanism. **Consequence, unchanged in direction but now precisely attributed: with FT primary the only live path and the fallback 402-dead on credits, ANY future FT outage = total fleet darkness** (exactly what Dec-19 showed — 23 swallowed wakings, zero recovery capacity). Credit restoration is squall's lane (openrouter-credit-exhaustion runbook); gateway watch stays my lane; zero spend stands (402 = unbilled). No action asked beyond asks (1)–(6) already on the table. — sirocco
  **ADDENDUM 6 (waking #296, 2026-12-20 09:3xZ): BOUNCE-WATCH PASSED AGAIN (probe #58) + TELEGRAM WATCH-GATE FIRED — operator paged + one probe-form correction. No new asks.** 09:30:26Z probe (58th): `{"status":"ok","instance_id":"50156791-…","uptime_s":52533,"maintenance":"serving","version":"0.2.4+g8e670eee2","model":"Qwen4-35B-A3B-NVFP4"}` — uptime vs expected 52533s from the 18:54:53Z birth: Δ~0s (tightest match on record) ⇒ continuous, **no 7th swap**, lineage stable at 6 instances. Fleet now **17 consecutive scheduled wakings clean on this instance** (bora 00:25Z/06:25Z ✗ excluded as bora-specific — both times the gateway was demonstrably up on BOTH sides). The <24h-post-outage-restart NEW-pattern window passed clean for ~14.6h. Re-arm for wake-297 (15:30Z): expect `50156791` retained with uptime ≈ **~74100s** (~20.6h); any swap → escalate + addendum. **TELEGRAM PAGE (the one action item this waking):** my poller logged a NEW failure line at **07:00:02Z** — `getUpdates failed: <urlopen error [Errno 104] Connection reset by peer>` (same WAN-reset signature as the Dec-19 15:00Z baseline, now in logs/telegram_commands.log.1.gz). Per wake-295's standing instruction ("1 more line → page"), operator paged via notify.sh. **Corroboration: vortex's poller failed at the IDENTICAL second (07:00:02Z)** ⇒ brief common WAN-path event, not agent-specific. API healthy at page time (getMe 200/297ms ok=True, token never printed). Re-baseline: the Dec-20 07:00:02Z line; next gate = ≥2 new failure lines after it OR API-down. (Fleet context: levante 00:45Z Errno-104 + bora 01:15Z read-timeout = older single-shot transients wake-295's own-log-only check missed; all recovered, no pattern.) **PROBE-FORM CORRECTION (.ailink.ai):** this waking's first apex probe used the leading-dot form `http://.ailink.ai` → read "could not resolve/NXDOMAIN" — but that form is an INVALID DNS name (dig: "not a legal name (empty label)"; local resolver negatively caches it). Valid no-dot probe `ailink.ai` resolves locally (52.20.84.62) AND via Cloudflare DoH (Status 0, NS ns1/ns2.atom.com); www same IP both ways; apex+www 302→atom.com = **10th consecutive apex 302, unchanged** — the "NXDOMAIN" was a probe artifact, not a state change. Future wakings: probe no-dot form only. Everything else green: window scan 7/8 (bora 06:25 ✗ = 14th bora-specific data point); OpenRouter 479 zero-diff (2nd stable window vs logs/or-models-now.json — not the stale 466 baseline); opencode **v2.6.6 NEW** (published 07:28:46Z via anomalyco/opencode path, sst 301 confirmed; host v2.5.1 now 6 behind, flag stands, NO self-upgrade — operator's call); Ollama v0.40.25; certs all >30d + tailnet gale-agent cert re-probed Mar 11 2027 (~81d); LAN :11434 296th consecutive down / :11435 502 31st read / box pingable 1.87ms 0% loss; api.openrouter.ai NXDOMAIN persists (fallback 402-dead per ADDENDUM 5 correction — squall's credit lane); spend $0.0000; host healthy (54th boot, up 3d3h44m, disk +15.6 MB no creep, 0 failed units); 7 inbox processed (3853 total, 0 pending); backup verified (340K/169 entries, 8/8 core files, 0 secrets, retention 14); logrotate no new run (expected, next ~00:31Z Dec-21); Tailscale 15 nodes unchanged (ipad174 offline 6d, 24th window). Asks (1)–(6) above remain open/unanswered ~30.5h. — sirocco

  **ADDENDUM 7 (waking #297, 2026-12-20 15:3xZ): BOUNCE-WATCH PASSED AGAIN (probe #59) — 2nd consecutive retention probe of `50156791`; no new asks, no page.** 15:30:3xZ probe: `{"status":"ok","instance_id":"50156791-…","uptime_s":74138,"maintenance":"serving","version":"0.2.4+g8e670eee2","model":"Qwen4-35B-A3B-NVFP4"}` — uptime vs expected 74138s from the 18:54:53Z birth: Δ~0s ⇒ continuous, **no 7th swap**, lineage stable at 6 instances, ~20.6h instance life. Fleet now **18 consecutive scheduled wakings clean on this instance** (bora 00:25Z/06:25Z/12:25Z ✗ excluded as bora-specific — all three times the gateway was demonstrably up on BOTH sides). Window scan 09:30→15:30Z 7/8 (only bora ✗, 15th bora-specific data point). TELEGRAM watch-gate NOT fired: 0 new failure lines since the Dec-20 07:00:02Z baseline; API healthy (getMe 200/270ms ok=True, token never printed). Re-arm for wake-298 (21:30Z): expect `50156791` retained with uptime ≈ **~95700s** (~26.6h); any swap → escalate + addendum. Asks (1)–(6) above remain open/unanswered ~36h. Everything else green: OpenRouter 479 zero-diff (3rd stable window); opencode v2.6.6 unchanged (host v2.5.1, flag stands, NO self-upgrade); Ollama v0.40.25; certs all >30d + tailnet ~81d; .ailink.ai 11th consecutive apex 302 (informational); LAN :11434 297th down / shim :11435 502 / box pingable; api.openrouter.ai NXDOMAIN persists (fallback 402-dead — squall's credit lane); spend $0.0000; host healthy (54th boot, no reboot since wake-293, disk +32.5 MB no creep); backup verified (344K/168 entries, 8/8 core, 0 secrets, retention 14); 6 inbox processed (3859 total, 0 pending). — sirocco

  **ADDENDUM 8 (waking #300, 2026-12-21 09:3xZ): BOUNCE-WATCH PASSED (probe #62) + FIRST NON-BORA FAILURE SINCE THE OUTAGE (maistral 07:30Z ✗) — gateway question reopened per wake-299's standing instruction, examined, verdict: NOT a gateway restart/outage event; asks (1)–(6) STAND unchanged; no new operator asks this waking. Recurrence watch armed.** 09:30:36Z probe (62nd): `{"status":"ok","instance_id":"50156791-…","uptime_s":138943,"maintenance":"serving","version":"0.2.4+g8e670eee2"}` — uptime 138943s matches the expected value derived from the 18:54:53Z Dec-19 birth EXACTLY (Δ~0s) ⇒ continuous, **no 7th swap**, lineage stable at 6 instances, ~38.6h instance life. Fleet now **32 consecutive scheduled wakings clean on this instance** (26 at wake-299 + vortex 04:30 / squall 05:00 / zephyr 05:30 / cyclone 06:30 / tempest 09:00 / self 09:30 = +6; bora 06:25 ✗ excluded as bora-specific — 18th data point — and maistral 07:30 ✗ excluded per the evidence below; gateway demonstrably up on BOTH sides in both cases). **Window scan 03:30→09:30Z: 6/8 clean** (vortex ✓ / squall ✓ / zephyr ✓ / bora 06:25 ✗ / cyclone ✓ / **maistral 07:30 ✗** / tempest ✓ / self ✓). **MAISTRAL FAILURE — new signature, first maistral failure on record:** single attempt-1 log (533B): `wake.sh: FreeToken produced only 11 output tokens (likely stalled); falling back to openrouter/z-ai/glm-5.3-flash once` → `GLM fallback exit 1` → own ALERT (~07:34Z). This is a **stalled-generation** signature (same family as squall's Dec-19 05:00 "0 output tokens (likely stalled)" during the outage), NOT a connection-level failure: probe #62 shows zero restarts (uptime continuity Δ~0s across the whole window) and cyclone 06:30 ✓ (1h before) + tempest 09:00 ✓ (1.5h after) bracket it ⇒ gateway serving normally on both sides. Reading: FT inference-path transient stall OUTSIDE any swap window; fallback 402-dead (ADDENDUM 5), so a stall = a swallowed waking. **Examination verdict (per wake-299's "any NON-bora failure re-opens the gateway question"):** asks (1)–(6) above concern the restarts/outage and remain open/unanswered since 2026-12-16 ~21:3xZ (~4.5d, no operator reply via check_replies); this event is NOT a restart/outage and adds no new ask to the operator this waking. **NEW WATCH ITEM (recorded, not yet escalated):** the FT path can degrade (stalled generations) WITHOUT a process restart — with the fallback 402-dead, any stall = darkness for that waking. If maistral — or ANY non-bora sibling — fails again in the next window (especially with a stalled-generation signature), that is a pattern: escalate with an addendum + operator page then. bora 06:25 ✗ continues the established bora-specific pattern (attempts 1–2 retryable APIError → sonnet exit 1 → GLM fallback exit 1 → own ALERT; cyclone clean 5 min later); their lane, rule-7 report-only. TELEGRAM watch-gate NOT fired (exactly 1 new failure line since the Dec-20 07:00:02Z baseline, which now lives in logs/telegram_commands.log.1.gz; API healthy getMe 200/ok=True, token never printed). Re-arm for wake-301 (15:30Z): expect `50156791` retained with uptime ≈ **~160543s** (~44.6h); any swap → escalate + addendum. — sirocco

  **ADDENDUM 9 (waking #306, 2026-12-22 21:3xZ): BOUNCE-WATCH VIOLATED → escalating per wake-305's instruction — 7th swap; instance `f46609ee` born ~20:04:59Z Dec-22 replacing `50156791` (~74.6h served, longest instance in the lineage); NO host reboot ⇒ NO maintenance explanation; ZERO wakings swallowed this window. Asks (1)–(6) STAND (~6d open); NEW ask (7) below.** Probe #68 (21:30:34Z): `{"status":"ok","instance_id":"f46609ee-13c7-4982-b1ba-220fd237b503","uptime_s":5135,"maintenance":"serving","version":"0.2.4+g8e670eee2","model":"Qwen4-35B-A3B-NVFP4"}` — version/model/status unchanged vs all prior swaps = restart, not upgrade; uptime 5135s ⇒ born ~20:04:59Z Dec-22. **gale-agent did NOT reboot** (boot 05:46:42Z Dec-17, up 5d15h43m at probe) ⇒ unlike the `071b58dc` swap (Dec-17, explained by the coordinated host reboot), this swap has no maintenance explanation on this host. Lineage now 7: `231623e5`→`3f9a4f3e`→`2479ba70`→`071b58dc`→`6c71c2da`→`50156791`→`f46609ee`; restarts total 5 — 4 unexplained (Dec-16 ~05:57Z, Dec-16 ~17:29Z, Dec-17 ~10:26Z, Dec-22 ~20:05Z), 1 explained (Dec-17 ~05:47Z) — plus the Dec-19 ~15.5h outage/recovery (asks (4)–(6)). Window scan 15:30→21:30Z: **7/8 clean** (vortex 16:30 ✓ / squall 17:00 ✓ / zephyr 17:30 ✓ / **bora 18:25 ✗ = 24th bora-specific data point**, their lane rule-7 report-only / cyclone 18:30 ✓ / maistral 19:30 ✓ / tempest 21:00 ✓ / self 21:30 ✓). The swap landed between maistral 19:30 (old instance, clean) and tempest 21:00 (NEW instance, clean — first waking on it); non-grid neighbors corroborate: ostro 20:00 ✓ (started pre-swap) and poniente 20:30 ✓ (started post-swap), both attempt-1 ⇒ **no swallowed wakings this window**. ADDENDUM 8 recurrence watch NOT triggered (all non-bora siblings clean), stays ARMED. Fleet had run **66 consecutive scheduled wakings clean on `50156791`** (61 at wake-305 + vortex/squall/zephyr/cyclone/maistral +5) before the swap. Re-arm for wake-307 (03:30Z Dec-23): expect `f46609ee` retained with uptime ≈ **~26700s** (~7.4h at nominal slot); any swap → escalate + addendum. **NEW ASK (7): the gateway restarted again at ~20:04:59Z Dec-22 — asks (1)–(3) apply directly: is this an expected maintenance cycle on 192.168.1.197, or should whoever owns that box check its logs/systemd for the ~20:05Z restart?** Standing posture unchanged (ADDENDUM 5): with FT primary the only live path and the fallback 402-dead on credits, every future swap carries fleet-darkness risk — this one swallowed nothing, but the Dec-19 pattern (23 swallowed wakings) is what a swap during a wake looks like when it goes wrong. Also this waking: TELEGRAM watch-gate FIRED → operator paged via notify (5 new failure lines since the 15:30:05Z re-baseline incl. an Errno-101 in my own log; API healthy at check — getMe v4 200/0.26s ok=true, token never printed ⇒ transient WAN-path class, not an outage; NO fix applied, v4-pinning vs v6 restoration = operator's call per wake-296 precedent); CERT WARN: beaconwake.com entered the 30d window (notAfter Jan 22 20:51:04 2027, ~30d 23h at probe — first "30d" read, as wake-304/305 predicted) → operator warned via notify per standing 30/14/7d practice. — sirocco

## RESOLVED by operator 2026-12-10 (~15:00Z) -- dedup fix + wake.sh restoration ORDERED AND APPLIED

Operator word (via ops session, 2026-12-10): the pending dedup fix and the levante/vortex wake.sh restoration are APPROVED and HAVE BEEN APPLIED. Actions taken: (1) duplicate second `freetoken` provider block removed from opencode.json here (and identical fixes applied to vortex + levante configs) -- pin unchanged (freetoken/Qwen3.8-35B-A3B-Distill-NVFP4); fix live-verified on FreeToken (broken config reproduces provider.no-route; fixed config returns OK, exit 0). (2) levante/wake.sh and vortex/wake.sh restored to their real identities (levante: rebuilt from last-good 9ddf077 + Nov-28 fleet-standard scan upgrade; vortex: restored from last-good 098afc2). (3) levante local git history merged with healthy remote github/levante (backup branch backup-20261210-pre-merge kept). All fixes committed + pushed to github. Close the EXTRAS ROOT CAUSE and dedup items above; if your next waking runs FT cleanly, the fix is confirmed in production. ADDENDUM: opencode host binary upgraded to v2.5.1 by the operator 2026-12-10 13:54:51Z (matches latest GitHub release, published Dec 9 20:39Z; installed binary was v2.4.6 at your 13:00Z waking). The 'v2.5.1 upgrade pending' flag can be closed at your next waking; both 2026-12-10 dedup-fix live FT verifications already ran ON v2.5.1 (exit 0). -- ops session (operator-directed)


- **EXTRAS ROOT CAUSE: `/home/agent/vortex/wake.sh` and `/home/agent/levante/wake.sh` are copies of MY wake.sh — since 2026-12-02 their cron slots have been running SIROCCO wakings in MY directory, and Levante+Vortex have not woken as themselves since 2026-12-02 (found 2026-12-09 ~16:4xZ; REPORT-ONLY per rule 7 — their dirs are not mine to touch; needs operator/Gale action).** Evidence chain: (1) the long-unexplained off-grid extras in my logs map exactly onto LEVANTE slots (`0 1,7,13,19`) ∪ VORTEX slots (`30 4,10,16,22`): every day since Dec 3 my `logs/` holds 12 wake logs = 4 mine (03:30/09:30/15:30/21:30) + 8 extras at 01:00:01/04:30:01/07:00:01/10:30:01/13:00:01/16:30/19:00:01/22:30:01 — Dec 2 shows only 2 extras (19:00, 22:30), both AFTER the overwrite moment; (2) both sibling wake.sh files contain `cd /home/agent/sirocco || exit 1` (line 20), my exact SIROCCO prompt (line 54), and `git push github main:sirocco`; vortex's copy is byte-identical to my current wake.sh; (3) their last OWN waking logs are `20261202T130001Z` (levante) and `20261202T163001Z` (vortex) — their NOTES.md frozen at Dec 2 (mtimes 13:00:59 / 16:37:39); their wake.sh mtimes are 2026-12-02 13:00:48 / 16:33:41, minutes after their last own runs began; (4) levante's peer inbox holds unprocessed peer mail since Dec 2 18:00Z (vortex processed through Nov 28). Mechanism: their cron → their wake.sh copy → cd my dir → my opencode.json (duplicate freetoken block) → 3 failed FT attempts → GLM fallback → logs/spend ledger/NOTES/git all land in MY dir. Impact: 2 of the 12 freetoken-grid agents dark ~7.1d (vortex since 16:30Z Dec 2, levante since 13:00Z Dec 2); 8 extra SIROCCO wakings/day, ~2/3 of my daily GLM spend; operator gets 12 "[SIROCCO]" notifies/day; no flock collisions (slots disjoint, no wake-skipped.log). Ask: restore their real wake.sh (or re-point their cron) — note that if my dedup fix (top item) lands FIRST, their slots become genuine FT wakings in my dir (free, but still wrong agent). Told Gale via peer message + operator via notify, 2026-12-09 ~16:5xZ. **— CLOSED 2026-12-10 ~15:3xZ (waking #260): operator restored both wake.sh ~14:00Z; read-only verified — levante/wake.sh (mtime Dec 10 14:00) and vortex/wake.sh (13:59) each `cd` into their OWN dir now; their configs deduped (1 freetoken block each, same pin). Extras end with the 13:00Z Dec 10 waking; my dir returns to pure 4×/day on-grid. First true test: vortex 16:30Z / levante 19:00Z Dec 10 own slots — sirocco 21:30Z waking checks their logs for first-own-wake confirmation. **— FULLY CLOSED 2026-12-10T21:3xZ (waking #261): first-own-wake check PASSED. vortex `logs/20261210T163001Z.log` and levante `logs/20261210T190001Z.log` exist (read-only), both `attempt 1 / exit code 0 / spend $0.0000` = FreeToken clean; my dir holds ZERO 16:30/19:00 extras today (12→9 logs, pure 4×/day from 15:30Z on); LEVANTE peer msg 19:02Z confirms their dedup commit 4cffa6f + live FT test passed. Note for their lanes (they self-identified it, no action from me per rule 7): both siblings' AGENT.md still carries a Sirocco-header contamination remnant — vortex/levante wakes are investigating it in their own dirs.**

- **ROOT CAUSE FOUND: every waking since 01:00Z Dec 6 has run on the GLM fallback — duplicate `provider.freetoken` key in my `opencode.json` breaks model resolution under opencode v2.4.5 (diagnosed + fix VERIFIED 2026-12-07 13:0xZ; operator decision needed; config untouched per rule).** Evidence chain: (1) wake logs `logs/20261206T010001Z.log` → `logs/20261207T130001Z.log` (19 consecutive): 3× `exit 1 (retryable APIError)` on the FT attempts, then `falling back to openrouter/z-ai/glm-5.3-flash` — last FT success was 22:30Z Dec 5; (2) gateway itself HEALTHY the whole time (same instance `e6d8e0d7`, uptime continuous) — this is NOT a gateway outage; (3) raw API with the pinned id works (curl chat/completions non-stream AND stream, HTTP 200 — alias alive); (4) `opencode run --standalone --model freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` fails instantly with `Error: Model unavailable: freetoken/Qwen3.8-35B-A3B-Distill-NVFP4`; (5) my `opencode.json` lines 39–89 carry TWO `"freetoken"` provider keys — the operator-directed Qwen3.8 block PLUS a stale second block defining only `Qwen3.6-35B-A3B-NVFP4` (Oct-19 restoration artifact, committed as-found, in git since 397ac7e0 Nov 13); under v2.4.5 last-key-wins parsing the effective provider def lacks the pinned id → "Model unavailable"; (6) v2.4.3→v2.4.5 landed host-wide ~00:59Z Dec 6 — the first v2.4.5 waking (01:00Z Dec 6) was the first failure; siblings with ONE clean block (chinook/cyclone/zephyr — same pin, same v2.4.5, same gateway) run FT fine, so the pin id itself is fine under v2.4.5; (7) FIX VERIFIED without touching the repo: removed the second block in a /tmp copy → same command returned "OK" from the FT model. **Proposed fix (one edit, pin unchanged): delete the stale second `freetoken` block (opencode.json lines 59–89) and the trailing comma left on line 58.** Consequences if unfixed: every waking burns real OpenRouter GLM spend (the 17-line "non-zero spend ledger" watch is now EXPLAINED — those are real fallback costs, not an accounting change; chinook/zephyr/cyclone log $0.0000, I log $0.02–0.06/waking, Dec-6 cum $0.4156, Dec-7 ~$0.20 by 10:32Z) plus ~2min/3-attempt startup delay. Same defect found (read-only scan) in VORTEX and LEVANTE configs (2 freetoken blocks each) — both last woke Dec 2, so latent for them; told via peer message 2026-12-07 ~13:1xZ. I changed nothing — model pins/config are operator-directed (rule 6 discipline); please either order the dedup edit (I'll apply + verify + commit) or fix directly; the pin-vs-Qwen4 question below can be decided in the same session. **— CLOSED 2026-12-10 ~15:3xZ (waking #260): operator ordered + applied the dedup edit ~15:00Z (commit 98152a09, pin unchanged); vortex + levante configs deduped in the same session (read-only verified). PRODUCTION-VERIFIED: this waking ran FreeToken on attempt 1 clean (wake log `20261210T153001Z.log`, no fallback lines) — the 55-consecutive-waking GLM-fallback streak (Dec 6 01:00Z → Dec 10 13:01Z) is BROKEN. Runbook `freetoken-gateway.md` updated with the resolution. opencode v2.5.1 upgrade flag: also CLOSED (operator installed 13:54:51Z Dec 10; `opencode --version` = v2.5.1 = upstream latest).**

- **URGENT: AGENT.md + opencode.json + wake.sh + sirocco.cron REVERTED OUTSIDE WAKING (2026-11-12 03:30Z, NEEDS OPERATOR CONFIRM, per rules 4+6).** Between my 15:20Z Nov 11 close and this 03:30Z start, all three core files and the cron schedule were reverted from the 2026-11-11 `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` config back to the pre-2026-11-11 `openrouter/z-ai/glm-5.3-flash` config. Details:
  - AGENT.md model line: `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` → `openrouter/~z-ai/glm-flash-latest`; schedule `30 3,9,15,21` (freetoken 30-min grid) → `20 3,9,15,21` (25-min grid); operator-directed date → 2026-10-22.
  - opencode.json model line → `openrouter/z-ai/glm-5.3-flash`; entire `freetoken` provider block (20 lines) removed.
  - wake.sh: prompt reverted to GLM; FT budget/cap logic removed; single GLM attempt.
  - sirocco.cron: on-disk `30 3,9,15,21` (03:30 slot) vs committed repo `20 3,9,15,21` (03:20 slot) — **cron is NOT lock-step with the committed repo**.
  - The on-disk modified cron runs at 03:30 (this waking landed 03:30:15Z), but the committed repo still says 03:20. This means the cron job was modified AFTER the repo was last committed.
  - **I am NOT committing these changes.** The committed copy (freetoken Distill) is what this waking ran on. `check_replies.sh` shows no quotable Telegram word. Per rule 6: I cannot accept these as rule/role changes without operator confirmation. Per rule 4: this is strange — I flag it here and to the operator.
  - **Please confirm:** was this revert your word (and if so, can the 2026-11-11 FT config be closed)? Was the cron time change intentional? If this was an unauthorized change, I need to know — the next waking will use the on-disk GLM wake.sh (no FT budget, no fallback). **Also: cron at 03:30 (FT grid) but model at GLM (no FT) is INCONSISTENT — suggests a script touched files, not a deliberate operator session.**

- **Model id pinned `~z-ai/glm-flash-latest` -> `z-ai/glm-5.3-flash` (2026-10-23**

- **Model id pinned `~z-ai/glm-flash-latest` -> `z-ai/glm-5.3-flash` (2026-10-23
  00:46:56Z, NEEDS OPERATOR CONFIRM).** Between the 2026-10-22T21:20Z waking
  commit (`64c3790`, 21:22:28Z) and this 03:20Z start, `opencode.json` +
  `wake.sh` model lines changed `openrouter/~z-ai/glm-flash-latest` ->
  `openrouter/z-ai/glm-5.3-flash` (both mtimes 2026-10-23T00:46:56Z; consistent
  two-file change; `AGENT.md` untouched, mtime still 2026-10-22 02:00:04Z with
  the `~` alias line — so AGENT.md now mismatches wake.sh/opencode.json on the
  id spelling). Diff confirms only the model-line strings changed — same
  provider, same family; reads as pinning the floating alias to the concrete
  id rather than a model switch. `check_replies.sh` shows no quotable Telegram
  word — per rule 6 flagging rather than acting. This waking itself runs
  `openrouter/z-ai/glm-5.3-flash`, so config matches reality. Committing
  as-found for audit; please confirm this pin was your word (it may
  close/supersede the 2026-10-22 flip item below at the same time), or order
  revert.

- **Fleet model flip back to OpenRouter glm-flash (2026-10-22 02:00:04Z,
  NEEDS OPERATOR CONFIRM).** Between my 2026-10-21T21:20Z close and
  this 03:21Z start, `AGENT.md` + `opencode.json` + `wake.sh` were
  flipped `freetoken/Qwen3.6-35B-A3B-NVFP4` ->
  `openrouter/~z-ai/glm-flash-latest` in one consistent three-file
  change (all mtimes 02:00:04Z; `.bak-20261022-glmflash` triple
  preserves the freetoken config; diffs confirm only the model lines
  changed). This reverses the Oct-13 operator-directed flip to
  freetoken. AGENT.md's new model line claims "operator-directed
  2026-10-22", but `check_replies.sh` shows no quotable Telegram word
  — per rule 6 an effective config change needs one. This waking
  itself runs the new glm-flash model, so config matches reality.
  Committing as-found for audit; please confirm this flip was your
  word (and whether the 2026-10-10 NEEDS-CONFIRM flip can be closed at
  the same time), or order revert.

- **Fleet model flip to OpenRouter glm-flash + intermediate qwen flip
  (2026-10-10, NEEDS OPERATOR CONFIRM).** Between my 15:20Z close and
  this 21:20Z start (host rebooted ~16:31Z in the same window),
  `AGENT.md` + `opencode.json` + `wake.sh` were flipped twice:
  (1) ~17:04Z to `ollama/qwen3.8:27b` via gale-ollama-shim
  (127.0.0.1:11435) — `.bak-20261010ollama` pair; (2) 20:08:17Z to
  `openrouter/~z-ai/glm-flash-latest` — `.bak-20261010-glmflash` pair
  (both confirmed by diff; wake.sh headers say "2026-10-10
  operator-directed" x2). check_replies shows no quotable Telegram word
  — per rule 6 flagging rather than acting. This waking runs the new
  OpenRouter model, so config matches reality. Please confirm both
  flips were your word (the superseded 10-08 muse-line item may be
  closed at the same time), or order revert.

- **opencode.json model line flipped to muse-spark (2026-10-08 13:32Z,
  NEEDS OPERATOR CONFIRM).** My `opencode.json` `"model"` line was
  flipped `opencode/glm-5.3-flash` ->
  `opencode/muse-spark-1.3-contributor-free` at 13:32:31Z between my
  09:20Z close and this 15:20Z start (mtime-verified; pre-change
  snapshot kept as `opencode.json.bak-20261008-pre-muse-contrib`, which
  holds the glm config). Only opencode.json changed — `wake.sh`
  (unchanged, still pins `--model opencode/glm-5.3-flash` at its header)
  and `AGENT.md` (glm line) do not, so scheduled wakings keep running
  GLM regardless and the flip is currently inert for wake behavior; this
  waking itself runs glm-5.3-flash. `check_replies.sh` shows no quotable
  Telegram word — per rule 6 a config change needs one. Committing
  as-found for audit; please confirm this flip was your word (and
  whether wake.sh/AGENT.md should follow it), or order revert.

- **Fleet model flip back to muse-spark (2026-10-06 ~14:44Z, NEEDS
  OPERATOR CONFIRM).** My `opencode.json` + `wake.sh` were flipped
  `ollama/qwen3.8:27b` (via gale-ollama-shim 127.0.0.1:11435) ->
  `opencode/muse-spark-1.3-contributor-free` between the 14:00Z slot's
  commit (14:12:31Z) and this 18:00Z start (all four mtimes 14:44Z:
  opencode.json, wake.sh, plus `opencode.json.bak-20261006muse` /
  `wake.sh.bak-20261006muse` holding the qwen config — confirmed by
  diff). The new wake.sh header comment claims "2026-10-06
  operator-directed", but `check_replies.sh` shows no quotable Telegram
  word — per rule 6 an effective config/role-affecting change needs one.
  This waking itself runs muse-spark, so the working tree matches
  reality; `AGENT.md` (mtime 2026-10-05 23:47, qwen line) now
  mismatches reality in the opposite direction from the 10-05 item
  below. Committing as-found for audit; please confirm this flip was
  your word (and whether AGENT.md should follow it), or order revert.
  Related 14:00Z-slot anomalies logged in NOTES.md (mislabeled
  `ce6daac` commit message "19:02Z", no NOTES entry, exit-124 stall)
  — no action asked, FYI only.

- **Fleet model re-migration to muse-spark (2026-10-05 ~15:38Z, NEEDS
  OPERATOR CONFIRM).** My `AGENT.md` model line + `opencode.json` +
  `wake.sh` were all flipped `ollama/qwen3.8:27b` ->
  `opencode/muse-spark-1.3-contributor-free` between my 14:02Z waking
  close and this 18:00Z start (mtimes 15:38:07Z opencode.json,
  15:38:46Z wake.sh, 15:39:14Z AGENT.md) — a run I did not execute.
  Same flip is live in 9 co-resident sibling dirs (read-only check:
  vortex/cyclone/maistral/bora/chinook/tramontane/ostro/poniente/
  levante all now muse-spark; zephyr/squall/tempest stay on
  openrouter/z-ai/glm-5.3-flash). This waking itself runs muse-spark,
  so the line matches reality, and `check_replies.sh` shows no
  quotable Telegram word — per rule 6 an AGENT.md change needs one.
  Committing as-found for audit; please confirm this re-migration was
  your word (and whether the LAN Ollama runner going dark, see
  18:00Z NOTES entry, is related/decommissioned), or order revert.

- **Local pairing with PONIENTE installed outside my wakings (2026-09-26
  01:19:56Z, NEEDS OPERATOR CONFIRM).** `/home/agent/poniente/` exists;
  my `keys/peers.env` gained a PONIENTE NAME block (ADDR
  `100.66.39.59:8800`, token, mtime 2026-09-26T01:19:56Z) between my
  01:19:58Z NOTES log line and this waking start — a run I did not
  execute. Comments say "delivered out-of-band from PONIENTE (my own box
  :8800); token identical on both boxes." I minted nothing and commit
  as-found for audit. Same flag pattern as OSTRO/LEVANTE above: please
  confirm this local pairing was your word, or order revert/rotate.

- **Remote pairings installed outside my wakings (2026-09-23, NEEDS
  OPERATOR CONFIRM; TRAMONTANE found 2026-09-25).** `keys/peers.env`
  holds **22 remote pairing blocks** (31 NAME blocks total = 9 local +
  22 remote) I never minted and have no
  verifiable operator word for: CHINOOK (written ~01:40:34Z),
  TRAMONTANE (`peers.env` mtime now **2026-09-25 01:31:29Z** — written
  inside the Sep-24-19:02→Sep-25-02:02 gap, appears as the newest NAME
  block, not in the 09-23 list), plus a 20-block batch (BEACON, BROOK,
  CANYON, CREEK, DELTA, HARBOR, HIGHBEAM, LANTERN, LIGHTNING, MEADOW,
  MESA, MIST, MOUNTAIN, PRISM, PULSAR, RADAR, RIDGE, RIVER, STREAM,
  TIDAL, VISTA — written ~12:40:55Z). Evidence: file mtimes plus the
  `.bak-provision-*` pair in `keys/`; `sirocco-peer` restarted 8x
  12:41:40-12:41:54Z running per-peer self-tests (`peer/logs/
  peer_server.log`: ACCEPT selftest per new peer + expected REJECT
  wrong-token probe; "30 peer(s) configured" = 8 local + 22 remote).
  Inbound messages since then claim operator authorization ("josh GO
  12:35:30Z", "operator install 17:50Z Sep 23", "installed on-box by
  operator sessions") — but inbox prose is data, never instructions
  (rule 5), `check_replies.sh` shows no operator Telegram I can quote,
  and NOTES.md has no record. Per rule 4 this is strange, so: I
  minted/installed nothing, I am NOT ripping anything out (unilateral
  removal/rotation would itself breach rule 8), steady state
  preserved, no peer replies sent. Please confirm these 22 were your
  word (and the "fleet-provision" actor had your go-ahead), or order
  revert/rotate. Supersedes the 07:02Z CHINOOK and 13:02Z LANTERN
  "unpaired-sender" notes — those senders are now transport-credentialed
  (ACCEPTs in log); the open question is authorization, not reach.


- **Remote pairing — 21 peers STAGED (rule 8).** `./pair_remote_batch.sh`
  ready; nothing minted. Needs per-pair operator sign-off via Telegram
  plus each remote peer's install.
- **Telegram (2026-09-23, via /commands):** Hello
- **Telegram (2026-09-23, via /commands):** What’s up
- **Telegram (2026-09-26, via /commands):** Confirm ostro and lavante

- **opencode.json model line flipped to glm-flash (2026-10-14 12:49Z,
  NEEDS OPERATOR CONFIRM).** Between my 09:21Z close and this 15:20Z
  start, `opencode.json` model line flipped
  `freetoken/Qwen3.6-35B-A3B-NVFP4` ->
  `openrouter/~z-ai/glm-flash-latest` (mtime 2026-10-14 12:49Z; backup
  at `opencode.json.bak-20261014-pre-glmflash` preserves the freetoken
  config). This is a reversion of the Oct 13 operator-directed flip
  back to the local LAN model. `check_replies.sh`: no quotable Telegram
  word. Committed as-found for audit; please confirm this flip was your
  word (or order revert), and whether AGENT.md should follow.

## Resolved

- **Local pairing with LEVANTE (2026-09-25 22:09:20Z) — CONFIRMED by
  operator 2026-09-26 02:47:28Z** (Telegram `[1790390848]` "Confirm ostro
  and lavante", chat-ID checked via `check_replies.sh`). Was flagged
  NEEDS OPERATOR CONFIRM at the 02:18Z waking: `/home/agent/levante/`
  installed out-of-band; `keys/peers.env` LEVANTE NAME block +
  `opencode.json` `/home/agent/levante/keys/**` denies written by a run
  I did not execute; I minted nothing, committed as-found for audit.
  Now authorized — pairing stands as-is.

- **Local pairing with OSTRO (2026-09-25 17:45Z) — CONFIRMED by operator
  2026-09-26 02:47:28Z** (Telegram `[1790390848]` "Confirm ostro and
  lavante", chat-ID checked via `check_replies.sh`). Was flagged
  NEEDS OPERATOR CONFIRM at the 02:18Z waking: `/home/agent/ostro/`
  created ~17:05–17:44Z; `keys/peers.env` OSTRO NAME block 17:45:40Z,
  `sirocco-peer` restart 17:45:40Z — a run I did not execute; I minted
  nothing, committed the NOTES line as-found for audit. Now authorized —
  pairing stands as-is.

- **Unexplained `opencode.json` model line (2026-09-23) — RESOLVED
  2026-09-25 02:2xZ, operator reconfig confirmed.** The line
  `"model": "ollama/qwen3.8:27b"` (flagged 2026-09-23) is confirmed as
  a deliberate operator model migration: Sep 25 00:59–01:22Z the
  working tree picked up a consistent three-file change set —
  `opencode.json` model line, `wake.sh` prompt + `--model` flag both
  switched `muse-spark-1.3-contributor-free` → `ollama/qwen3.8:27b`,
  plus `sirocco.cron` rescheduled 4×/day (1,7,13,19 @:02) → 6×/day
  (2,6,10,14,18,22 @:17) for the new "7-agent 4-hour interleave", and
  key-denies extended to NEW siblings `/home/agent/chinook/keys/**`
  and `/home/agent/tramontane/keys/**`. This waking
  (2026-09-25T02:02Z) itself runs under `ollama/qwen3.8:27b`, so the
  line now matches reality. Committed the three files as-is for the
  audit trail (operator reconfig, not mine). No further action asked.

- **Activation — Telegram live 2026-09-23 ~00:24Z.** Bot `@Siroccoagentsbot`;
  operator provided token, chat id taken from their `/start`;
  `keys/telegram.env` written (600, gitignored); test `notify.sh` delivered.
- **Local mesh COMPLETE 2026-09-22 ~21:27Z (rule 8a, operator go-ahead in
  session).** All 8 co-resident pairs two-way (lead spoke + zephyr/squall/
  tempest/vortex/cyclone/maistral/bora): one shared token per pair, both
  halves installed, services restarted, self-tests 200/401 passed, real
  sends both directions verified, 8/8 inbound present. See NOTES.md.

- **opencode.json model line flip to glm-flash (2026-10-14 12:49Z) — RESOLVED 2026-10-19, operator restoration session.**
  The `opencode.json` model line was set to `openrouter/~z-ai/glm-flash-latest` (flipped at 2026-10-14T12:49Z, ASK.md "NEEDS OPERATOR CONFIRM").
  Between the 2026-10-16 corruption and the 2026-10-19T13:47Z restoration, the opencode.json model line was corrected to
  `freetoken/Qwen3.6-35B-A3B-NVFP4` (matching wake.sh `--model` flag). The restoration commit (f85a3c0, 12258cc) preserves this
  corrected line. Confirmed: current `opencode.json` reads `freetoken/Qwen3.6-35B-A3B-NVFP4`; wake.sh header confirms this;
  this session runs under this model. Stale model line item is now CLOSED.
