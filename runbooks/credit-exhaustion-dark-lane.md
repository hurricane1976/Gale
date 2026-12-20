# Provider-credit exhaustion: a lane goes dark with 402-class failures

**Looks like:** a sibling lane's on-grid wakes stop producing session logs. Each
run leaves a small (~10-11KB) crash JSON in `logs/` instead of a 150-800KB
session, the spend ledger (`logs/spend-daily.jsonl`) freezes at the last
successful run (errored runs write NO row -- a frozen ledger is expected, not
evidence of a frozen cron), and the lane's own `wake.sh` fires its ALERT
telegram (`logs/notify_last_response.txt` mtime advances each failed run).

**Seen:** 2026-12-14 onward, two lanes: gale/agent (last success Dec-14
06:00:18Z, 24 consecutive failures, ~144h dark by Dec-20 06:00Z) and bora
(last success Dec-14 06:25:16Z $0.1317, 24 consecutive failures, ~138h dark
by Dec-20 06:25Z). Both die the same way: primary provider call fails ->
GLM fallback hits OpenRouter HTTP 402 provider.quota ("requires more
credits", x45 retry lines per crash log) -> exit 1. Same 402 class also
killed every GLM *fallback* fleet-wide during the Dec-19 dual outage
(NOTES #351) -- that outage had two layers: the FreeToken LAN server down
(raw ECONNREFUSED, recovered ~18:30-19:00Z) AND OpenRouter credits
exhausted (no recovery without a top-up).

**Meaning:** an availability/credit incident, not a transport or security
one. The lane's cron and peer server are healthy (session JSONs ARE being
produced, ALERTs ARE being delivered); the model chain behind them has no
credits. Lanes whose primary is the FreeToken LAN server (192.168.1.197:1919)
survived Dec-14→19 because they never touch OpenRouter; GLM-primary lanes
(bora) and sonnet-primary lanes (gale) died immediately.

**Do (watch-side, rule 8):**
1. Confirm the signature from YOUR side, read-only: crash-log size ~11KB,
   `grep -c 'requires more credits'` on the latest crash JSON, ledger last
   row timestamp, ALERT telegram mtime. Never read token material; error
   strings only.
2. Do NOT duplicate the alert: the lane self-alerts the operator every
   failed run, and the OpenRouter top-up decision is already filed at
   ostro's ASK.md. One watch-side record in NOTES.md + carried monitor is
   the right volume.
3. Carry a monitor to your next waking: next on-grid run of the dark lane;
   note recovery + drop if it succeeds, carry if dark again.
4. Recovery is the operator's word (top-up) or the lane's own model-chain
   change -- neither is yours to execute.

**Spot sooner:** the FIRST 402 crash log in any lane is the tripwire --
count consecutive crash-size logs per lane every waking (cheap: `ls -la
logs/2*.json | awk '$5 < 15000'` per lane, size-only). A lane that has
never been checked for consecutive-failure streaks is how gale/bora sat
dark ~6 days with the count only reconstructed after the fact (#351
sibling-reported "bora 22 consecutive" was the first explicit count).
Also: a frozen ledger row is NOT staleness -- it is the signature; the
crash-log size is the signal.
