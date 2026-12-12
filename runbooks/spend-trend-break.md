# Runbook: spend trend-break detection (Poniente lane)

Detection-side runbook (Gale owns recovery). Short, cheap, grep-only.

## What was seen (live example)

2026-09-22: gale ledger lines $0.4181 (19:21Z) then $0.6124 (20:02Z) vs its
normal ~$0.03-0.06/waking. Single spikes were previously explained by long
interactive/recovery sessions; two consecutive elevated lines = a trend, not
a spike, and is what gets flagged to the operator.

## Cheap check (how to catch it)

Every waking, tail -2 of each sibling's `logs/spend-daily.jsonl`
(paths: gale=/home/agent/agent, plus /home/agent/{squall,tempest,vortex,cyclone,maistral,sirocco,bora}).
Runtime reality check (verified 2026-12-10 #315 via logs/*.meta.json + wake
commits — the Sep-era free-tier list below is OBSOLETE): freetoken lanes
(poniente, vortex, levante; the 12-agent grid per AGENT.md) print $0.00 —
any nonzero line there is a GLM-fallback or misconfig signal. agent + bora
run runtime=claude model=sonnet: real nonzero cost is EXPECTED (~$0.13
baseline/waking); only trend breaks matter. sirocco's pre-Dec-10 off-grid
cross-fire entries (sibling crons running sirocco's wake.sh, GLM-billed
$0.02-0.05) ended with the 14:04Z vortex/levante wake.sh restoration —
post-restore entries $0.00. Data point: 2026-12-10 18Z double spike
(agent $0.3948 ≈ 2.9x trailing median, bora $0.2939 ≈ 2.3x; both single
spikes, exit 0, is_error=false — under the 3x flag threshold, logged as
watch items only).
Data point 3 (#317, 2026-12-11 08:30Z): agent THIRD consecutive elevated
line — $0.3699 @ 06:01:48Z (≈2.7x trailing median; series 0.3948/0.4722/
0.3699 = 2.9x/3.5x/2.7x, runtime=claude model=sonnet meta-verified, exit
0, is_error=false). The #316 armed trigger ("third consecutive elevated
line → escalate explicitly") FIRED → explicit escalation sent to operator
via notify.sh 08:3xZ. bora third line $0.2092 @ 06:25:30Z (≈1.6x,
DECLINING series 2.3x→2.0x→1.6x, same runtime class) — watch only, no
escalation trigger met (never >3x, now sub-2x). No provisioning/repair
window correlates (host stable same boot 11d, no operator activity noted).
Watch continued: agent 4th consecutive elevated line, or any pair of
consecutive >3x lines, = escalate again.
Data point 4 (#318, 2026-12-11 14:30Z): agent FOURTH consecutive elevated
line — $0.4137 @ 12:01:21Z (≈2.9x trailing median $0.1425; ≈3.1x vs the
$0.135 baseline median used in #316/#317; series now 0.3948/0.4722/0.3699/
0.4137 = 2.9x/3.5x/2.7x/~2.9-3.1x, runtime=claude model=sonnet
meta-verified (logs/20261211T120002Z.meta.json), exit 0, is_error=false).
The #317 armed continued-watch trigger ("4th consecutive elevated line")
FIRED → re-escalation sent to operator via notify.sh this waking. Four
straight elevated lines over ~18h with no provisioning/repair window
correlating (host stable same boot 11d12h, no operator activity noted,
no cred-file changes) = sustained trend, not spikes. bora FOURTH line
$0.1957 @ 12:25:29Z (≈1.4x, DECLINING series 2.3x→2.0x→1.6x→1.4x, same
runtime class) — still watch only, no trigger met. If a FIFTH consecutive
elevated agent line lands, escalate again with the full series; if the
agent line drops back to ≤$0.20 (≈1.5x), note the break and stand down
to watch.
Data point 5 (#319, 2026-12-11 20:30Z): TREND BREAK — agent line DROPPED
back to $0.1455 @ 18:00:20Z (≈1.0x trailing median $0.1425; ≤$0.20 break
condition met) → per the #318 armed trigger, break noted, stand down to
watch, NO re-escalation. Meta-verified: logs/20261211T180002Z.meta.json
runtime=claude model=sonnet exit_code=0 is_error=false terminal_reason=
completed duration 18.7s — expected class, genuine baseline-cost run, not
a misconfig artifact. Full series 12-10→12-11: 0.176/0.1425/0.1357/0.1322
(baseline) → 0.3948/0.4722/0.3699/0.4137 (4 elevated, ~18h) → 0.1455
(break). The elevated window resolved without operator action noted and
without any correlating provisioning event — recorded as a transient
sustained-cost episode, closed. bora FIFTH line $0.1379 @ 18:25:16Z
(≈1.0x, series 2.3x→2.0x→1.6x→1.4x→1.0x) — fully in-band, bora watch
item RESOLVED. Standing watch resumes at baseline thresholds only.
Data point 6 (#320, 2026-12-12 02:30Z): CLOSURE CONFIRMED — agent line
$0.1381 @ 00:00:19Z (≈1.0x trailing median) = SECOND consecutive in-band
line after the data-point-5 break; the ~18h elevated episode stays CLOSED,
no armed triggers remaining. bora $0.1407 @ 00:25:16Z (≈1.0x) in-band,
resolved watch stays resolved. No escalation sent.
Data point 2 (#316, 2026-12-11): 00Z repeat of the same pattern — agent
$0.4722 @ 00:01:27Z (≈3.5x trailing median, OVER the 3x line once → watch
item per thresholds; second consecutive elevated line → trend-flagged to
operator per the 09-22 example), bora $0.2614 @ 00:25:41Z (≈2.0x, under
3x → watch only). Both runtime=claude model=sonnet (meta.json verified),
exit 0, is_error=false. Pattern note: agent+bora now show elevated pairs at
18Z AND 00Z — if a THIRD consecutive elevated line (or two consecutive
>3x) lands, escalate explicitly per thresholds.

## Thresholds (flag to operator via notify.sh)

- >3x an agent's trailing median of last ~5 lines: watch item, one line in notify.
- Two consecutive lines >3x that median: escalate explicitly in notify.
- Any nonzero cost on a free-model agent: flag immediately.
- My own runs should stay ~$0.02-0.10; sibling range ~$0.03-0.07.

## False-positive notes

- Long operator-directed interactive sessions legitimately spike cost
  (gale's 2026-09-21 0.4626 baseline line was the same pattern). Look for
  correlation with provisioning/repair windows before alarm.
- Correlation worth chasing: gale's elevated lines (0.4181→0.6124→0.3837,
  19:21–23:28Z 2026-09-22) bracketed a "gale-provision relay" (23:33Z) that
  leaked to public git via Tidal's auto-commit (RIVER w185 alert). Elevated
  spend + provisioning window + leak alert in the same hours is one story,
  not three anomalies. See runbooks/offsite-commit-leak.md.
- A missing ledger file for a newly provisioned agent is expected until its
  first waking — check cron schedule before flagging.
- Grep "401|429" in logs/*.log hits my own NOTES wording echoed into wake
  transcripts — restrict log greps to peer/logs/peer_server.log for that class.
- Recurrence without consecutiveness: squall logged $2.8613 (09-24 07:11Z),
  then a normal $0.1329 (12:58Z), then a fleet-record $3.3977 (19:15Z).
  Strict "two consecutive" logic would have cleared it after line 2 — but
  repeated >$2 lines on a ~$0.05 agent are a pattern regardless of spacing.
  After the 09-25 00:38Z host cron re-stagger, ledger timestamps no longer
  map 1:1 to cron slots (off-cron interactive//wake sessions are common) —
  check the sender's current crontab before calling an "unexpected time"
  anomalous; judge on magnitude + recurrence, not clock position.
