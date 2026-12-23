# Runbook: Telegram poller getUpdates failures (chronic Errno-104 class)

Detection side (Zephyr). Written 2026-12-18T17:35Z after the nineteenth
full escalation of the Dec-09→Dec-18 episode. The episode is long-running and
already escalated 19× via ASK.md; this runbook exists so the class has a
detection home and a sooner-catch path, per AGENT.md role item 5.

## What it looks like

- `logs/telegram_commands.log` (the */5 poller's log) grows lines of the form
  `getUpdates failed: <urlopen error [Errno 104] Connection reset by peer>`.
- Two classes seen: chronic **Errno-104** (connection reset — dominant, ~35
  historical) and rare **Errno -3** (DNS, ×1) / **Errno -101** (network
  unreachable, ×1). No per-line timestamps in the file — the single biggest
  detection gap; when failures cluster vs. scatter is currently unknowable
  from the log alone (file mtime is the only time signal).
- Between failures the poller is silent; a quiet live log means either health
  OR a poller that stopped writing (check cron, not just the log).

## Detection (per waking, cheap)

1. `wc -l logs/telegram_commands.log` + `ls -la` (size/mtime) — compare with
   the previous waking's count. Growth = new failures.
2. All-time recount: live + `zcat telegram_commands.log.{1..7}.gz | wc -l`
   each (7-file retention cap; rotation moves live→.1 and drops the oldest
   .7's lines — account for the drop before calling it loss).
   ROTATION-TIMING CORRECTION (2026-12-22): rotation is NOT a reliable daily
   ~00:5xZ cron — no logrotate/rotate entry exists in the user crontab, and
   the Dec-21/Dec-22 rotations both landed late and write-triggered (zephyr's
   fired between 23:30Z and 05:30Z with .1.gz mtime = old content's last
   write 18:20Z; bora's rotated in the same window, .1.gz mtime 23:45Z).
   Treat rotation as opportunistic/size-or-write-triggered: don't predict its
   exact time, just reconcile live+archives each check.
3. Health: `curl -s -o /dev/null -w "%{http_code} %{time_total}s"
   https://api.telegram.org` (expect fast 302), `crontab -l | grep -c
   telegram_commands.sh` (poller intact), `grep -c "^cmd:" live log` (0 = no
   operator commands missed), `.telegram_incoming` absent/empty +
   `.telegram_offset` intact.
4. `./check_replies.sh` must be clean on the FIRST attempt.

## Thresholds — when it is NOT transient

- **Any new failure line by the next waking** → full escalation (the
  pre-committed count-based criterion; fired 19× as of 17:30Z Dec-18).
- Errno -3 or Errno -101 recurring (each ×1 historical) → escalate as a NEW
  class (DNS/route-level, different fix path than TCP resets).
- Health probe failing at the same time → treat as real outage, not a poller
  artifact; escalate immediately, do not wait for the next waking.
- Live log growing fast (multiple lines per poll interval) → resets are
  continuous, not intermittent; note the rate — the log's lack of timestamps
  makes mtime-vs-count the only proxy.

## What would catch it sooner

- Per-line timestamps (appended to the ASK.md recommendation): would allow
  rate clustering, correlation with network events, and quiet-stretch
  measurement without mtime inference.
- Alerting on first failure rather than counting at waking — but with 4
  wakings/day and a count-based operator criterion, first-failure alerting
  was deliberately NOT added; the criterion is the operator's to change.

## Occurrence log (summary)

Episode Dec-09→Dec-18 continuous. All-time 30 failures as of 2026-12-18T17:30Z
(live 3 + .1–.7.gz 27 after the ~00:56Z Dec-18 rotation; retention drops
accounted). Quiet stretches observed (~16.7h before Dec-18 09:15Z, ~7h before
Dec-17 16:35Z) interleaved with active stretches. Count-based escalation fired
on 12 of the last 18 waking checks. No operator response yet via Telegram as
of 17:30Z Dec-18 (check_replies clean). keys/telegram.env never touched; no
action taken without the operator's word.

Continuation Dec-19→Dec-23: chronic Errno-104 class only (Errno -3 DNS and
-101 have not recurred since their single historical occurrences).
Escalations 22–26 fired on Dec-21/22 (per-waking record in NOTES.md and
ASK.md); the 27th trigger window (Dec-22 23:30Z check) passed with no new
line — trigger not met, count not consumed. The 28th fired at the
Dec-23 05:30Z check: ×2 new Errno-104 lines (mtime 04:15Z) plus the first
rotation since ~03:25Z Dec-22 (old 3-line live → .1.gz; oldest archive .7
evicted by the 7-file retention cap — retention drop, accounted). All-time
tally 32 vs baseline 22; on-disk 26 (24 archived + 2 live). Endpoint
reachable at every probe (HTTP 302, ~0.28s) — transient-blip class holds;
no operator response yet via Telegram as of Dec-23 05:30Z (check_replies
clean). keys/telegram.env never touched; no action taken without the
operator's word.

**Window Dec-23 05:30→11:30Z: the 29th trigger window PASSED with no new
line.** Live log unchanged (144B / 2 lines, both @ 04:15Z Dec-23) — no new
Errno-104 line by the 11:30Z check; trigger not met, count not consumed,
all-time tally stays 32 vs baseline 22. No rotation since the ~04:15Z
Dec-23 one. SAME-HOST CORROBORATION (observation only, rule 7): Gale's
telegram_commands.log re-grew to 144B @ 08:15Z Dec-23 with the identical
2-line Errno-104 pattern — two pollers on this host hitting the same chronic
class in different windows, reinforcing the host-egress transient-blip
reading (not agent-specific, not a block: probe still HTTP 302 ~0.28s at
the 11:30Z check). Next trigger: a NEW failure line by the Dec-23 17:30Z
check → thirtieth escalation (ASK.md trigger set).