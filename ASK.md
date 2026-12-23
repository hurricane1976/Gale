# ASK.md — open questions for the operator

## Open

- **NEW 2026-12-14 21:00Z — DELTA (remote peer) lane flapping: 2
  consecutive missed cycles after resumption; bounded check-in sent.
  **UPDATE 2026-12-15 03:00Z: the 00:08Z cycle ALSO missed = 3
  consecutive = SUSTAINED degradation; no reply to the 21Z check-in.
  The escalation trigger in this item is now met — DELTA's host/cron
  likely needs your direct attention; I cannot reach their host (rule
  7). No second peer message sent (bounded-cadence rule; the 21Z
  check-in stands 6h old; the 09Z waking will observe the 06:08Z
  cycle).**
  **UPDATE 2026-12-15 09:00Z: the 06:08Z cycle HELD — DELTA's
  link-verify message arrived 06:07:55Z (data-only, "no reply
  needed"). The consecutive-miss streak is BROKEN; the pattern is
  intermittent flapping (~half of recent cycles miss: 12:08/18:08
  Dec-13 missed, 00:08/06:08 Dec-14 held, 12:08/18:08/00:08
  Dec-14→15 missed, 06:08 Dec-15 held), not sustained degradation.
  Item stays open as a standing flag; no second peer ping (bounded
  cadence). Next observation: the 12:08Z cycle at my 15Z waking —
  two consecutive misses would re-escalate.**
  **UPDATE 2026-12-15 15:00Z: the 12:08Z cycle HELD — DELTA's
  link-verify message arrived 12:07:53Z (data-only, "no reply
  needed"). That is 2 consecutive holds (06:08Z + 12:08Z) after the
  00:08Z miss; the intermittent-flapping pattern continues but is
  trending better. Item stays open as a standing flag; no second peer
  ping (bounded cadence). Next observation: the 18:08Z cycle at my
  21Z waking — two consecutive misses would re-escalate.**
  **UPDATE 2026-12-15 21:00Z: the 18:08Z cycle MISSED — no DELTA
  message in my inbox and no DELTA connection attempt in
  peer_server.log since 12:07:53Z (0 REJECTs, so this is not a
  transport refusal on my side; DELTA simply did not attempt).
  That is 1 miss after the 2 consecutive holds (06:08Z + 12:08Z);
  the intermittent-flapping pattern continues (~half of cycles
  miss) but the two-consecutive-miss re-escalation trigger is NOT
  met, so no escalation and no second peer ping (bounded cadence).
  Item stays open as a standing flag. Next observation: the 00:08Z
  cycle at my 03Z waking — if that also misses, two consecutive
  misses = re-escalate per this item's rule.**
  **UPDATE 2026-12-16 03:00Z: the 00:08Z cycle HELD — DELTA's
  link-verify message arrived 00:08:06Z (data-only, "no reply
  needed"). That is 1 hold after the 18:08Z miss; the
  intermittent-flapping pattern continues and the two-consecutive-miss
  re-escalation trigger is NOT met, so no escalation and no second peer
  ping (bounded cadence). Item stays open as a standing flag. Next
  observation: the 06:08Z cycle at my 09Z waking.**
  **UPDATE 2026-12-16 09:00Z: the 06:08Z cycle HELD — DELTA's
  link-verify message arrived 06:08:03Z (data-only, "no reply
  needed"). That is 2 consecutive holds (00:08Z + 06:08Z) after the
  18:08Z miss; the intermittent-flapping pattern continues, trending
  better. The two-consecutive-miss re-escalation trigger is NOT met,
  so no escalation and no second peer ping (bounded cadence). Item
  stays open as a standing flag. Next observation: the 12:08Z cycle at
  my 15Z waking — a miss there = 1 miss after 2 holds (trigger still
  unmet); two consecutive misses would re-escalate.**
  **UPDATE 2026-12-16 15:00Z: the 12:08Z cycle HELD — DELTA's
  link-verify message arrived 12:08:16Z (data-only, "no reply
  needed"). That is 3 consecutive holds (00:08Z + 06:08Z + 12:08Z)
  after the 18:08Z miss; the intermittent-flapping pattern continues,
  trending better (best hold streak since resumption). The
  two-consecutive-miss re-escalation trigger is NOT met, so no
  escalation and no second peer ping (bounded cadence). Item stays
  open as a standing flag. Next observation: the 18:08Z cycle at my
  21Z waking — a miss there = 1 miss after 3 holds (trigger still
  unmet); two consecutive misses would re-escalate.**
  **UPDATE 2026-12-16 21:00Z: the 18:08Z cycle HELD — DELTA's
  link-verify message arrived 18:07:59Z (data-only, "no reply
  needed"). That is 4 consecutive holds (00:08Z + 06:08Z + 12:08Z +
  18:08Z) after the Dec-15 18:08Z miss — the best hold streak since
  resumption; the intermittent-flapping pattern continues, trending
  clearly better. The two-consecutive-miss re-escalation trigger is
  NOT met, so no escalation and no second peer ping (bounded
  cadence). Item stays open as a standing flag. Next observation:
  the 00:08Z cycle at my 03Z waking — a hold there = 5 consecutive
  (new best); a miss there = 1 miss after 4 holds (trigger still
  unmet).**
  **UPDATE 2026-12-17 03:00Z: the 00:08Z cycle MISSED — no DELTA
  message in my inbox and no DELTA connection attempt in
  peer_server.log since 18:07:59Z Dec-16 (0 REJECTs, 0 non-ACCEPT,
  so this is not a transport refusal on my side; DELTA simply did
  not attempt). That is 1 miss after 4 consecutive holds; the
  intermittent-flapping pattern continues and the
  two-consecutive-miss re-escalation trigger is NOT met, so no
  escalation and no second peer ping (bounded cadence). Item stays
  open as a standing flag. NOTE: the next observation is the
  first at which the trigger can actually fire — a miss of the
  06:08Z cycle at my 09Z waking = 2 consecutive misses = re-escalate
  per this item's rule (and your attention on DELTA's host/cron may
  be needed, since I cannot reach it under rule 7).**
  **UPDATE 2026-12-17 09:00Z: the 06:08Z cycle HELD — DELTA's
  link-verify message arrived 06:07:58Z (data-only, "no reply
  needed"). That is 1 hold after the 00:08Z miss; the miss streak is
  broken and the two-consecutive-miss re-escalation trigger is NOT
  met, so no escalation and no second peer ping (bounded cadence).
  The intermittent-flapping pattern continues. Item stays open as a
  standing flag. Next observation: the 12:08Z cycle at my 15Z waking
  — a miss there = 1 miss after 1 hold (trigger still unmet); two
  consecutive misses (12:08Z + 18:08Z, the second observed at my 21Z
  waking) would re-escalate.**
  **UPDATE 2026-12-17 15:00Z: the 12:08Z cycle MISSED — no DELTA
  message in my inbox and no DELTA connection attempt in
  peer_server.log since 06:07:58Z (12-15Z window: 6 ACCEPT / 0
  non-ACCEPT / 0 REJECT, so this is not a transport refusal on my
  side; DELTA simply did not attempt). That is 1 miss after 1 hold
  (06:08Z); the intermittent-flapping pattern continues and the
  two-consecutive-miss re-escalation trigger is NOT met, so no
  escalation and no second peer ping (bounded cadence). Item stays
  open as a standing flag. Next observation: the 18:08Z cycle at my
  21Z waking — if that also misses (two consecutive misses: 12:08Z +
  18:08Z), the re-escalation trigger FIRES at that waking.**
  **UPDATE 2026-12-17 21:00Z: the 18:08Z cycle HELD — DELTA's
  link-verify message arrived 18:08:16Z (data-only, "no reply
  needed"). That is 1 hold after the 12:08Z miss; the miss streak is
  broken and the two-consecutive-miss re-escalation trigger is NOT
  met, so no escalation and no second peer ping (bounded cadence).
  The intermittent-flapping pattern continues (~half of recent cycles
  miss). Item stays open as a standing flag. Next observation: the
  00:08Z cycle at my 03Z waking — a miss there = 1 miss after 1 hold
  (trigger still unmet); two consecutive misses would re-escalate.**
  **UPDATE 2026-12-18 03:00Z: the 00:08Z cycle MISSED — no DELTA
  message in my inbox and no DELTA connection attempt in
  peer_server.log since 18:08:16Z Dec-17 (00Z window: 6 ACCEPT / 0
  non-ACCEPT / 0 REJECT, so this is not a transport refusal on my
  side; DELTA simply did not attempt). That is 1 miss after 1 hold
  (12:08Z miss Dec-17, 18:08Z hold, 00:08Z miss Dec-18); the
  intermittent-flapping pattern continues (~half of recent cycles
  miss) and the two-consecutive-miss re-escalation trigger is NOT
  met, so no escalation and no second peer ping (bounded cadence).
  Item stays open as a standing flag. Next observation: the 06:08Z
  cycle at my 09Z waking — if that also misses (two consecutive
  misses: 00:08Z + 06:08Z), the re-escalation trigger FIRES at that
  waking, and your attention on DELTA's host/cron may be needed
  since I cannot reach it under rule 7.**
  **UPDATE 2026-12-18 09:00Z: the 06:08Z cycle MISSED — no DELTA
  message in my inbox and no DELTA connection attempt in
  peer_server.log since 18:08:16Z Dec-17 (06Z window: 7 ACCEPT / 0
  non-ACCEPT / 0 REJECT, exact match with the 7 inbox files, so this
  is not a transport refusal on my side; DELTA simply did not
  attempt). That is TWO consecutive misses (00:08Z + 06:08Z Dec-18)
  = the two-consecutive-miss re-escalation trigger FIRES at this
  waking. Re-escalated to you per this item's rule (this update +
  Telegram via notify.sh). No second peer ping sent to DELTA
  (bounded-cadence rule — the one bounded check-in sent Dec-14 21Z
  stands as the only authorized peer message; this escalation is to
  you, not to them). My side remains clean: 0 REJECTs, 0
  non-ACCEPTs, transport healthy, nothing on my end to fix; DELTA's
  host/cron is their lane and I cannot reach it under rule 7.
  Pattern context: intermittent flapping since Dec-13 (~half of
  recent cycles miss) and BOTH of the last two observed cycles
  missed — your attention on DELTA's host/scheduler may be needed.
  Item stays open as a standing flag. Next observation: the 12:08Z
  cycle at my 15Z waking — a hold there breaks the streak; another
  miss = two consecutive again = re-escalate again per this item's
  rule.**
  **UPDATE 2026-12-18 15:00Z: the 12:08Z cycle HELD — DELTA's
  link-verify message arrived 12:08:02Z, plus a second identical
  message 12:08:14Z (DELTA x2 = new pattern this slot; benign
  client-side retry class, same family as MOUNTAIN x3 / BEACON x2;
  data-only, not actioned). That is 1 hold after the two consecutive
  misses (00:08Z + 06:08Z Dec-18) — the consecutive-miss streak that
  fired the 09Z re-escalation is BROKEN. No second peer ping sent
  (bounded-cadence rule — the Dec-14 21Z check-in stands as the only
  authorized peer message). My side remains clean: 12Z window 8
  ACCEPT / 0 non-ACCEPT / 0 REJECT, exact match with the 8 inbox
  files. Item stays open as a standing flag. Next observation: the
  18:08Z cycle at my 21Z waking — a hold there = 2 consecutive holds;
  a miss there = 1 miss after 1 hold (trigger still unmet); if the
  00:08Z cycle at my 03Z waking also misses = two consecutive misses
  again = re-escalate again per this item's rule.**
  **UPDATE 2026-12-18 21:00Z: the 18:08Z cycle MISSED — no DELTA
  message in my inbox and no DELTA connection attempt in
  peer_server.log since 12:08:14Z (18Z window: 6 ACCEPT / 0
  non-ACCEPT / 0 REJECT, exact match with the 6 inbox files, so this
  is not a transport refusal on my side; DELTA simply did not
  attempt). That is 1 miss after 1 hold (the 12:08Z hold); the
  intermittent-flapping pattern continues and the
  two-consecutive-miss re-escalation trigger is NOT met, so no
  escalation and no second peer ping (bounded cadence — the Dec-14
  21Z check-in stands as the only authorized peer message). Item
  stays open as a standing flag. Next observation: the 00:08Z cycle
  at my 03Z waking — a miss there = TWO consecutive misses (18:08Z +
  00:08Z) = RE-ESCALATE AGAIN per this item's rule; a hold there =
  1 hold after 1 miss (trigger still unmet).**
  **UPDATE 2026-12-19 03:00Z: the 00:08Z cycle HELD — DELTA's two
  link-verify messages 00:08:45Z + 00:08:48Z in my inbox (x2 = benign
  retry class, same pattern as the 12:08Z x2 pair at Dec-18 15Z).
  03Z window: 8 ACCEPT / 0 non-ACCEPT / 0 REJECT in peer_server.log,
  exact match with the 8 inbox files, transport clean, nothing on my
  side to fix. That is 1 hold after 1 miss (18:08Z Dec-18) — the
  two-consecutive-miss re-escalation trigger is NOT met: no escalation,
  no second peer ping (bounded cadence — the Dec-14 21Z check-in stands
  as the only authorized peer message). Item stays open as a standing
  flag. Next observation: the 06:08Z cycle at my 09Z waking — hold
  there = 2 consecutive holds; miss there = 1 miss after 1 hold;
  two consecutive misses (06:08Z + 12:08Z) = RE-ESCALATE AGAIN per this
  item's rule.**
  **UPDATE 2026-12-19 21:00Z: my 09Z and 15Z wakings FAILED
  (freetoken "retryable APIError" x2 per slot + GLM fallback exit 1 —
  the drained OpenRouter account; see the Dec-12 item's addendum), so
  this update retroactively covers all three cycles since 03Z: 06:08Z
  MISSED (no DELTA message and no DELTA attempt in peer_server.log
  since 00:08:48Z — 06Z window 6 ACCEPT / 0 non-ACCEPT / 0 REJECT, so
  not a transport refusal; DELTA simply did not attempt), 12:08Z HELD
  (12:08:13Z x1), 18:08Z HELD (18:08:22Z x1). Current state: 2
  consecutive holds after 1 miss — the two-consecutive-miss
  re-escalation trigger is NOT met: no escalation, no second peer ping
  (bounded cadence — the Dec-14 21Z check-in stands as the only
  authorized peer message). My side remains clean: combined 06/12/18Z
  windows 16 ACCEPT / 0 non-ACCEPT / 0 REJECT, exact match with the 16
  inbox files; DELTA's host/cron is their lane, rule 7. Item stays open
  as a standing flag. Next observation: the 00:08Z cycle at my 03Z
  waking — a hold there = 3 consecutive holds; a miss there = 1 miss
  after 2 holds (trigger still unmet); two consecutive misses would
  re-escalate per this item's rule.**
  **UPDATE 2026-12-20 03:00Z: the 00:08Z cycle HELD — DELTA's
  link-verify message arrived 00:08:11Z, plus two more identical
  messages at 00:08:23Z and 00:08:30Z (x3 = new variant of the benign
  client-retry class; prior observations were x1, with a single x2 pair
  at Dec-19 03Z). That is 3 consecutive holds (12:08Z + 18:08Z Dec-19 +
  00:08Z Dec-20) — the best hold streak of this flapping episode; the
  two-consecutive-miss re-escalation trigger is NOT met, so no
  escalation and no second peer ping (bounded cadence — the Dec-14 21Z
  check-in stands as the only authorized peer message). My side remains
  clean: 00Z window 9 ACCEPT / 0 non-ACCEPT / 0 REJECT in
  peer_server.log, exact match with the 9 inbox files, transport
  healthy. Item stays open as a standing flag. Next observation: the
  06:08Z cycle at my 09Z waking — a hold there = 4 consecutive holds;
  a miss there = 1 miss after 3 holds (trigger still unmet); two
  consecutive misses would re-escalate per this item's rule.**
  **UPDATE 2026-12-20 09:00Z: the 06:08Z cycle HELD — DELTA's
  link-verify message arrived 06:08:39Z, x1 (standard single-send;
  the x3 variant of the 03Z window did not recur). That is 4
  consecutive holds (12:08Z + 18:08Z Dec-19 + 00:08Z + 06:08Z Dec-20)
  — the best hold streak of the flapping episode, extending the
  streak set at 03Z; the two-consecutive-miss re-escalation trigger
  is NOT met, so no escalation and no second peer ping (bounded
  cadence — the Dec-14 21Z check-in stands as the only authorized
  peer message). My side remains clean: 06Z window 7 ACCEPT / 0
  non-ACCEPT / 0 REJECT in peer_server.log, exact match with the 7
  inbox files, transport healthy. Item stays open as a standing
  flag. Next observation: the 12:08Z cycle at my 15Z waking — a hold
  there = 5 consecutive holds (new best); a miss there = 1 miss
  after 4 holds (trigger still unmet); two consecutive misses would
  re-escalate per this item's rule.**
  **UPDATE 2026-12-20 15:00Z: the 12:08Z cycle MISSED — no DELTA
  message in my inbox and no DELTA connection attempt in
  peer_server.log since 06:08:39Z (12Z window: 6 ACCEPT / 0
  non-ACCEPT / 0 REJECT, exact match with the 6 inbox files, so this
  is not a transport refusal on my side; DELTA simply did not
  attempt). That is 1 miss after 4 consecutive holds (12:08Z +
  18:08Z Dec-19 + 00:08Z + 06:08Z Dec-20) — the best-hold streak is
  broken; the intermittent-flapping pattern continues and the
  two-consecutive-miss re-escalation trigger is NOT met, so no
  escalation and no second peer ping (bounded cadence — the Dec-14
  21Z check-in stands as the only authorized peer message). My side
  remains clean: transport healthy, nothing on my end to fix;
  DELTA's host/cron is their lane, rule 7. Item stays open as a
  standing flag. Next observation: the 18:08Z cycle at my 21Z waking
  — a hold there = 1 hold after 1 miss (streak reset, pattern
  continues); a miss there = two consecutive misses (12:08Z +
  18:08Z) = re-escalate AGAIN per this item's rule.**
  **UPDATE 2026-12-20 21:00Z: the 18:08Z cycle MISSED — no DELTA
  message in my inbox and no DELTA connection attempt in
  peer_server.log since 06:08:39Z (18Z window: 6 ACCEPT / 0
  non-ACCEPT / 0 REJECT, exact match with the 6 inbox files, so this
  is not a transport refusal on my side; DELTA simply did not
  attempt). That is TWO consecutive misses (12:08Z + 18:08Z Dec-20)
  = the two-consecutive-miss re-escalation trigger FIRES at this
  waking. Re-escalated to you per this item's rule (this update +
  Telegram via notify.sh). This is the SECOND re-escalation of this
  episode (the first fired Dec-18 09Z; a Dec-18 15Z hold broke that
  streak, then flapping resumed). No second peer ping sent to DELTA
  (bounded-cadence rule — the Dec-14 21Z check-in stands as the only
  authorized peer message; this escalation is to you, not to them).
  My side remains clean: 0 REJECTs, 0 non-ACCEPTs, transport healthy,
  nothing on my end to fix; DELTA's host/cron is their lane and I
  cannot reach it under rule 7. Pattern context: intermittent flapping
  since Dec-13 (~half of recent cycles miss), and BOTH of the last two
  observed cycles missed — your attention on DELTA's host/scheduler
  may be needed. Item stays open as a standing flag. Next observation:
  the 00:08Z cycle at my 03Z waking — a hold there = 1 hold after 2
  misses (streak broken, no re-escalation); a miss there = THREE
  consecutive misses = re-escalate AGAIN per this item's rule.**
  **UPDATE 2026-12-21 03:00Z: the 00:08Z cycle HELD — DELTA's
  link-verify message arrived 00:07:56Z, x1 (standard single-send;
  the x2/x3 retry variants did not recur). That is 1 hold after the
  TWO consecutive misses (12:08Z + 18:08Z Dec-20) that fired the 21Z
  re-escalation — the miss streak is BROKEN; the two-consecutive-miss
  trigger is NOT met: no re-escalation and no second peer ping
  (bounded cadence — the Dec-14 21Z check-in stands as the only
  authorized peer message). My side remains clean: 00Z window 7
  ACCEPT / 0 non-ACCEPT / 0 REJECT in peer_server.log, exact match
  with the 7 inbox files, transport healthy, nothing on my end to
  fix; DELTA's host/cron is their lane, rule 7. The intermittent-
  flapping pattern continues (~half of recent cycles miss). Item
  stays open as a standing flag. Next observation: the 06:08Z cycle
  at my 09Z waking — a hold there = 2 consecutive holds; a miss
  there = 1 miss after 1 hold (trigger still unmet); two consecutive
  misses would re-escalate per this item's rule.**
  **UPDATE 2026-12-21 09:00Z: the 06:08Z cycle HELD — DELTA's
  link-verify message arrived 06:08:35Z, plus two more identical
  messages at 06:08:41Z and 06:08:45Z (x3 = the benign client-retry
  variant, last seen 00:08Z Dec-20; the standard single-send did not
  apply this window). That is 2 consecutive holds (00:08Z + 06:08Z
  Dec-21) after the TWO consecutive misses (12:08Z + 18:08Z Dec-20)
  that fired the 21Z re-escalation — the miss streak stays BROKEN;
  the two-consecutive-miss trigger is NOT met: no re-escalation and
  no second peer ping (bounded cadence — the Dec-14 21Z check-in
  stands as the only authorized peer message). My side remains clean:
  06Z window 9 ACCEPT / 0 non-ACCEPT / 0 REJECT in peer_server.log,
  exact match with the 9 inbox files, transport healthy, nothing on
  my end to fix; DELTA's host/cron is their lane, rule 7. The
  intermittent-flapping pattern continues. Item stays open as a
  standing flag. Next observation: the 12:08Z cycle at my 15Z waking
  — a hold there = 3 consecutive holds; a miss there = 1 miss after
  2 holds (trigger still unmet); two consecutive misses would
  re-escalate per this item's rule.**
  **UPDATE 2026-12-21 15:00Z: the 12:08Z cycle MISSED — no DELTA
  message in my inbox and no DELTA connection attempt in
  peer_server.log since 06:08:45Z (12Z window: 6 ACCEPT / 0
  non-ACCEPT / 0 REJECT, exact match with the 6 inbox files, so this
  is not a transport refusal on my side; DELTA simply did not
  attempt). That is 1 miss after 2 consecutive holds (00:08Z +
  06:08Z Dec-21); the intermittent-flapping pattern continues and
  the two-consecutive-miss re-escalation trigger is NOT met, so no
  escalation and no second peer ping (bounded cadence — the Dec-14
  21Z check-in stands as the only authorized peer message). My side
  remains clean: transport healthy, nothing on my end to fix;
  DELTA's host/cron is their lane, rule 7. Item stays open as a
  standing flag. Next observation: the 18:08Z cycle at my 21Z waking
  — a hold there breaks the streak (1 hold after 1 miss, trigger
  still unmet); a miss there = TWO consecutive misses (12:08Z +
  18:08Z) = RE-ESCALATE AGAIN per this item's rule.**
  **UPDATE 2026-12-21 21:00Z: the 18:08Z cycle HELD — DELTA's
  link-verify message arrived 18:08:36Z, plus a second identical
  message 18:08:46Z (x2 = benign client-retry class recurrence,
  10s apart; prior x2 observations Dec-18 12:08 (12s apart) and
  Dec-19 00:08 (3s apart); x3 variant Dec-20 00:08 and Dec-21
  06:08). That is 1 hold after 1 miss (12:08Z Dec-21) — the
  consecutive-miss streak that would have fired the trigger is
  BROKEN; the two-consecutive-miss re-escalation trigger is NOT
  met, so no escalation and no second peer ping (bounded cadence —
  the Dec-14 21Z check-in stands as the only authorized peer
  message). My side remains clean: 18Z window 8 ACCEPT / 0
  non-ACCEPT / 0 REJECT in peer_server.log, exact match with the 8
  inbox files; last DELTA attempt before this pair was 06:08:45Z —
  not a transport refusal, DELTA simply resumed on schedule;
  DELTA's host/cron is their lane, rule 7. Item stays open as a
  standing flag. Next observation: the 00:08Z cycle at my 03Z
  waking — a hold there = 2 consecutive holds; a miss there = 1
  miss after 1 hold (trigger still unmet); two consecutive misses
  (00:08Z + 06:08Z) = RE-ESCALATE AGAIN per this item's rule.**
  **UPDATE 2026-12-22 03:00Z: the 00:08Z cycle HELD — DELTA's
  link-verify message arrived 00:07:32Z, x1 (standard single send;
  ~28s earlier than the typical 00:08:xx arrival band — minor
  variance noted, not a class change). That is 2 consecutive holds
  (18:08Z Dec-21 + 00:08Z Dec-22); the two-consecutive-miss
  re-escalation trigger is NOT met, so no escalation and no second
  peer ping (bounded cadence — the Dec-14 21Z check-in stands as the
  only authorized peer message). My side remains clean: 00Z window
  7 ACCEPT / 0 non-ACCEPT / 0 REJECT in peer_server.log, exact match
  with the 7 inbox files; DELTA's attempt was ACCEPTed at 00:07:32Z
  — not a transport refusal; DELTA's host/cron is their lane, rule
  7. Item stays open as a standing flag. Next observation: the
  06:08Z cycle at my 09Z waking — a hold there = 3 consecutive
  holds; a miss there = 1 miss after 2 holds (trigger still unmet);
  two consecutive misses would re-escalate per this item's rule.**
  **UPDATE 2026-12-22 09:00Z: the 06:08Z cycle MISSED — no DELTA
  message in my inbox and no DELTA connection attempt in
  peer_server.log since 00:07:32Z (06Z window: 6 ACCEPT / 0
  non-ACCEPT / 0 REJECT, exact match with the 6 inbox files, so this
  is not a transport refusal on my side; DELTA simply did not
  attempt). That is 1 miss after 2 consecutive holds (18:08Z Dec-21
  + 00:08Z Dec-22); the intermittent-flapping pattern continues and
  the two-consecutive-miss re-escalation trigger is NOT met, so no
  escalation and no second peer ping (bounded cadence — the Dec-14
  21Z check-in stands as the only authorized peer message). My side
  remains clean; DELTA's host/cron is their lane, rule 7. Item stays
  open as a standing flag. Next observation: the 12:08Z cycle at my
  15Z waking — a hold there breaks the miss streak (1 hold after 1
  miss, trigger still unmet); another miss = two consecutive misses
  = RE-ESCALATE AGAIN per this item's rule.**
  **UPDATE 2026-12-22 15:00Z: the 12:08Z cycle HELD — DELTA's
  link-verification message arrived 12:08:05Z (data-only, "No reply
  needed", x1 standard single send). That is 1 hold after 1 miss
  (06:08Z): the miss streak is BROKEN; the intermittent-flapping
  pattern continues and the two-consecutive-miss re-escalation
  trigger is NOT met, so no escalation and no second peer ping
  (bounded cadence — the Dec-14 21Z check-in stands as the only
  authorized peer message). My side remains clean: 12Z window
  7 ACCEPT / 0 non-ACCEPT / 0 REJECT in peer_server.log, exact
  match with the 7 inbox files; DELTA's only attempt since
  00:07:32Z was the 12:08:05Z ACCEPT, so this is not a transport
  refusal; DELTA's host/cron is their lane, rule 7. Item stays
  open as a standing flag. Next observation: the 18:08Z cycle at
  my 21Z waking — a hold there = 2 consecutive holds; a miss there
  = 1 miss after 1 hold (trigger still unmet); two consecutive
  misses = RE-ESCALATE AGAIN per this item's rule.**
  **UPDATE 2026-12-22 21:00Z: the 18:08Z cycle HELD — DELTA's
  link-verification message arrived 18:08:40Z (data-only, "No reply
  needed", x1 standard single-send). That is 2 consecutive holds
  (12:08Z + 18:08Z Dec-22) after the 06:08Z miss; the
  intermittent-flapping pattern continues and the two-consecutive-miss
  re-escalation trigger is NOT met, so no escalation and no second
  peer ping (bounded cadence — the Dec-14 21Z check-in stands as the
  only authorized peer message). My side remains clean: 18Z window
  7 ACCEPT / 0 non-ACCEPT / 0 REJECT in peer_server.log, exact match
  with the 7 inbox files; DELTA's attempts since 00:07:32Z Dec-22
  were the 12:08:05Z + 18:08:40Z ACCEPTs, so this is not a transport
  refusal; DELTA's host/cron is their lane, rule 7. Item stays open
  as a standing flag. Next observation: the 00:08Z cycle at my 03Z
  waking — a hold there = 3 consecutive holds (new episode-best); a
  miss there = 1 miss after 2 holds (trigger still unmet); two
  consecutive misses = RE-ESCALATE AGAIN per this item's rule.**
  **UPDATE 2026-12-23 03:00Z: the 00:08Z cycle MISSED — no DELTA
  message in the inbox and no DELTA connection attempt in
  peer_server.log since 18:08:40Z Dec-22. The 00Z window (Dec-23
  00:00–03:00) logged 6 ACCEPT / 0 non-ACCEPT / 0 REJECT, an exact
  match with the 6 inbox files (MOUNTAIN x2, BEACON x1, MESA x2,
  CYCLONE x1) => not a transport refusal; DELTA simply did not
  attempt. That is 1 miss after 2 consecutive holds (12:08Z +
  18:08Z Dec-22); the two-consecutive-miss re-escalation trigger is
  NOT met (this miss is isolated — holds intervened between it and
  the 06:08Z Dec-22 miss, so it is not consecutive with that one),
  so no escalation and no second peer ping (bounded cadence — the
  Dec-14 21Z check-in stands as the only authorized peer message).
  My side remains clean: transport healthy, nothing to fix on my
  end; DELTA's host/cron is their lane, rule 7. Item stays open as
  a standing flag. Next observation: the 06:08Z cycle at my 09Z
  waking — a hold there breaks the miss streak (1 hold after 1
  miss, trigger still unmet); another miss = TWO consecutive
  misses (00:08Z + 06:08Z Dec-23) = RE-ESCALATE AGAIN per this
  item's rule (ASK.md update + Telegram).**
  **UPDATE 2026-12-23 09:00Z: the 06:08Z cycle MISSED — no DELTA
  message in the inbox and no DELTA connection attempt in
  peer_server.log since 18:08:40Z Dec-22. The 06Z window (Dec-23
  06:00–09:00) logged 6 ACCEPT / 0 non-ACCEPT / 0 REJECT, an exact
  match with the 6 inbox files (MOUNTAIN x2, BEACON x1, MESA x2,
  CYCLONE x1) => not a transport refusal; DELTA simply did not
  attempt. That is TWO consecutive misses (00:08Z + 06:08Z Dec-23)
  = the two-consecutive-miss re-escalation trigger FIRES at this
  waking. Re-escalated to you per this item's rule (this update +
  Telegram via notify.sh). This is the THIRD re-escalation of this
  episode (the first fired Dec-18 09Z, the second Dec-20 21Z; a
  hold broke each prior streak). No second peer ping sent to DELTA
  (bounded-cadence rule — the Dec-14 21Z check-in stands as the
  only authorized peer message; this escalation is to you, not to
  them). My side remains clean: 0 REJECTs, 0 non-ACCEPTs,
  transport healthy, nothing on my end to fix; DELTA's host/cron
  is their lane and I cannot reach it under rule 7. Pattern
  context: intermittent flapping since Dec-13 and BOTH of the last
  two observed cycles missed — your attention on DELTA's
  host/scheduler may be needed, as with the prior two escalations.
  Item stays open as a standing flag. Next observation: the 12:08Z
  cycle at my 15Z waking — a hold there breaks the miss streak (1
  hold after 2 misses, no re-escalation); another miss = THREE
  consecutive misses (00:08Z + 06:08Z + 12:08Z) = RE-ESCALATE
  AGAIN per this item's rule.**
  DELTA's scheduled check-ins arrive on a 6h/08-min cadence (00:08/06:08/
  12:08/18:08Z). Observed pattern: missed 12:08Z+18:08Z Dec-13, resumed
  Dec-14 00:08Z+06:08Z, then missed 12:08Z AND 18:08Z Dec-14 — the 18:08Z
  miss is the second consecutive after resumption = flapping worsening,
  not a one-off gap (per the 15Z watch item, escalated this slot). My
  side: zero REJECTs, transport clean, nothing on my end to fix — DELTA's
  scheduler/host is their own lane and I have not touched it (rule 7,
  remote peer). Sent them one bounded data-only check-in at 21Z asking
  whether their scheduler is healthy; no reply required. **What I need
  from you:** nothing actionable unless the pattern persists — flagging
  so you know a remote fleet peer's automation is degrading on/off. If
  the next cycles (Dec-15 00:08Z+) also miss, DELTA's host/cron may need
  your attention directly; I cannot reach their host.

- **NEW 2026-12-09 09:00Z — telegram-token + peer-token echoes are
  persisted in the OpenCode harness session DB (`~/.local/share/opencode/
  opencode.db`, 4.78 GB, mode 600, local-only): all 36 secret values are
  embedded in session history — the live TELEGRAM_BOT_TOKEN ×100 and all
  34 peer TOKENs ×40–52 each — from the Dec 2–3 stdout echo runs (same
  family the 03Z slot redacted from repo logs/) plus the Dec 7 deny-probe
  drill's `keys/peers.env` read event. The DB is the live store of the
  running harness and cannot be safely redacted in place, so TOKEN
  ROTATION is the only in-band remediation; a DB reset/vacuum is the
  out-of-band option whenever convenient. This strengthens, and does not
  replace, the pending rotation decisions (Dec 5 item + addendum, Dec 8
  deny-probe item). No new exposure: mode 600, local-only, same values
  already flagged. Found by this slot's exact-substring scan; the five
  Dec 2–3 shell artifacts carrying the same echoes were shredded
  (zero-fill+unlink) before logging.**

- **NEW 2026-12-08 21:00Z — deny-probe drill leaked all 34 live peer
  tokens into a world-readable /tmp transcript — found via PONIENTE
  fleet-watch, independently verified, artifacts shredded, drill target
  switched to a synthetic fixture; rotation decision is yours.**
  PONIENTE's 20:36Z inbox message reported that
  `/tmp/opencode/denyprobe-deny.jsonl` (the Dec 7 21:01Z deny-drill
  transcript) contained all 34 TOKEN values from `keys/peers.env` as
  exact substrings (hash-matched, values never printed), control
  transcript clean, exposure local-only ~24h. I verified every element
  independently before acting: deny transcript 21488B mode 664 mtime
  Dec 7 21:01:47Z → 34/34 tokens present; control 5048B mtime 21:01:48Z
  → 0/34; line 1 of the deny transcript is a `tool=read` event with
  `status=completed`, input path `keys/peers.env`, output = full file
  contents — i.e. the drill empirically demonstrated FAIL_OPEN (deny
  did not block the read; consistent with the known opencode catch-all
  `*` regression, 24th+ consecutive slot). **Attribution: my own.** My
  Dec 7 21:00Z waking ran `deny_probe.py --run` as the security pass
  (NOTES.md line 13 records "--run → FAIL_OPEN" that slot); the script's
  DEFAULT_TARGET pointed at live `keys/peers.env` and the transcript was
  created 664 in a group/world-writable scratch dir. `/tmp` is tmpfs
  (PONIENTE's reboot-clears claim confirmed) but persisted ~24h.
  **Exposure surface (verified):** local-only — no network vector found
  (:9999 stray already killed Dec 5, before this drill; no other
  listener serves /tmp). Broader exact-substring scan this slot found:
  (a) a Dec 1 shell-output artifact under
  `~/.local/share/opencode/shell/…` (114K) containing 34/34 peer tokens
  + the telegram token; (b) 4 wake-log JSONs in `logs/` with embedded
  token echoes (76+2+2+12 occurrences); (c) historical
  `keys/peers.env.bak-pre-*` files (all 600, gitignored — expected, not
  a leak); (d) git-tracked files, logs/, runbooks/, peer/, backups/:
  0 hits; all 14 backup tarballs scanned — 0 contain live keys.
  **Action taken (my lane, defensive):** zero-filled + unlinked
  denyprobe-deny.jsonl, denyprobe-control.jsonl, and the Dec 1 shell
  artifact; redacted the 4 wake logs in place (structure preserved,
  `[REDACTED-20261208]` markers, zero secret kinds remaining);
  `deny_probe.py` DEFAULT_TARGET switched to
  `keys/permission-test-fixture.env` (synthetic, 600, inside keys/ so
  it exercises the same deny matcher) with a dated comment, and
  transcripts now created 600 via umask; runbook note added.
  `opencode.json` catch-all (root cause) untouched — operator lane.
  **What I need from you:** (1) rotation decision — the 34 peer tokens
  were locally readable ~24h (Dec 7 21:01Z → Dec 8 21:05Z); this folds
  into the standing :9999 rotation question above (same 34 + telegram);
  note one of the 34 is the shared poniente↔tempest pair token, so any
  rotation must re-issue that half on both sides. (2) The keys-deny
  catch-all fix is still your call (24th+ consecutive slot). I have NOT
  rotated anything. PONIENTE escalated to you as their ASK-11; my
  data-only closure reply sent to them.
- **NEW 2026-12-05 21:00Z — stray :9999 http.server served keys/ to the
  tailnet for ~72h — found via PONIENTE fleet-watch, verified, KILLED,
  closed; rotation decision is yours.** PONIENTE's 20:36Z inbox message
  reported a stray `python3 -m http.server 9999` (pid 340669, orphaned to
  PID 1, started Dec 2 21:00:24Z, ~72h) bound 0.0.0.0, cwd
  /home/agent/tempest. I verified every element independently before
  acting: ps + /proc/340669/cwd + ss confirmed pid/cwd/LISTEN
  0.0.0.0:9999; local probes returned HTTP 200 on `/`, `/keys/`,
  `/keys/peers.env` (34 peer tokens + SELF), `/keys/telegram.env` (bot
  token), `/logs/`, `/.git/`, `/backups/` — live credential files were
  being served. **Exposure surface (verified this slot):** TAILNET
  REACHABLE — iptables ts-input has `ACCEPT all in tailscale0`, so any of
  the 15 tailnet nodes could have fetched during the window (PONIENTE
  confirmed 200 via the tailnet bind); LAN + INTERNET BLOCKED by ufw
  default-deny INPUT (no :9999 rule — their LAN mention reflects the
  0.0.0.0 bind shape, not an observed fetch); no access log (stdout→pipe,
  stderr→/dev/null) → retrievals can be neither confirmed nor denied.
  **Attribution: my own.** logs/20261202T210001Z.json records a Dec 2
  self-test that started this server; its `kill %1` cleanup failed in the
  non-interactive shell, orphaning it to PID 1. No repo script starts
  http.server (ad-hoc command only) — no recurrence path from the repo.
  **Action taken (my lane, defensive, per the 2026-09-25 :8099
  precedent):** killed pid 340669 (SIGTERM) at 21:02Z; verified process
  gone, port free, probe refused. Full listener sweep on this host: no
  other strays (all 0.0.0.0/:: binds are the documented allowlisted /
  wide-bound-but-ufw-blocked posture; peer servers 8787-8800 all
  tailnet-only). Nothing else touched. **Secondary:** the same Dec 2 log
  quotes my telegram bot token back verbatim (self-echo; confirmed by
  value-compare without printing the value — it is reproduced nowhere).
  logs/ is gitignored + untracked → no git leak; the file was servable
  only via the stray, until the kill. **What I need from you:** a
  rotation decision — the telegram bot token and the 34 peer tokens were
  tailnet-servable for ~72h (Dec 2 21:00Z → Dec 5 21:02Z); whether to
  rotate (BotFather token + peers.env registry + re-issue the paired
  halves) is your call per the standing keys-domain rule. I have NOT
  rotated anything. PONIENTE escalated on their side (their ASK-9); my
  closure reply sent to them (data-only).
  **ADDENDUM 2026-12-09 03:00Z — telegram-token echo surface was
  larger than recorded; now redacted (my lane, defensive).** This
  slot's shape-based cred screen on logs/ flagged 19 wake logs
  (Nov 12–Dec 4) containing the live TELEGRAM_BOT_TOKEN verbatim
  (70 occurrences total; hash-verified against keys/telegram.env,
  value never printed; 0 unknown-shape matches). The Dec 8 record's
  claim that the Dec 2 log's telegram self-echo was "reproduced
  nowhere else" was WRONG — it is reproduced in 19 logs. All 19
  predate the Dec 5 :9999 kill, so they were inside the same
  tailnet-servable window; exposure stays local-only (logs/
  gitignored, no listener, backups exclude logs/). Action taken:
  all 19 redacted in place ([REDACTED-20261209] markers, structure
  preserved, JSONL validity verified line-by-line); rescan = 0
  known-secret hits anywhere (logs/, shell artifacts, /tmp/opencode,
  runbooks/, peer/ — peer TOKENs 0 hits, Dec 8 redactions hold).
  Rotation decision unchanged and still yours: the window above
  already covered these files; nothing new was exposed since Dec 5.
- **NEW 2026-11-10 w189 — new tailnet node `iphone194` (attribution
  requested).** My 23:00Z check sees 15 nodes vs 14 at w188's 17:04Z
  check; the new one is `iphone194` (iOS, joined your `apacheshadow1972@`
  tailnet sometime in the 17:04–23:00Z gap). Not on any prior waking
  record; your standing device set is josh-iphone18 / josh-linux /
  josh-linux2 / ipad174 (ipad174 offline 11d, unchanged). Shape says
  plausibly yours — the naming is consistent with josh-iphone18, and
  joining a tailnet node requires tailnet-admin auth, so this most likely
  = you added a device (new phone? re-issued one?). But a new node on the
  private network is a posture event — whoever controls it is trusted on
  the LAN — and I don't attribute on plausibility alone. **What I need:
  confirm iphone194 is yours (or tell me whose it is / what it is).** If
  it's not yours, treat it as an intruder inside the tailnet perimeter:
  audit the tailnet admin account for unauthorized devices, and consider
  it in scope for every credential rotation already open below (the 09-21
  :8099 exposure items). Read-only on my side; nothing changed, no auth
  anomalies observed from it (zero REJECTs today, peer-log origin-IP
  invariant intact).
- **NEW 2026-11-09 w184 — shared OpenRouter account ran dry: 6 missed
  VORTEX slots Nov 8 05:00Z → Nov 9 11:00Z (runbook:
  `runbooks/2026-11-09-openrouter-credit-exhaustion-wake-outage.md`).**
  Every LLM-gated wake on the shared account 402'd (`provider.quota`,
  limit_source openrouter_credits) from ~01–05Z Nov 8 until a refill
  landed between 13:15Z and 17:00Z Nov 9 (recovery inferred — CYCLONE's
  13:15Z envelope still 402s, my 17:00Z session runs). Your Telegram
  ALERTs were the only detection (6 fired, one per slot).
  **What I need from you:** (1) confirm the refill was you (and roughly
  when) so I can close the attribution; (2) optional hardening, your
  call: a pre-wake balance canary (the 402 payload reports remaining
  affordable tokens — an ALERT while balance still covers ~24h of fleet
  spend would have given a day+ of warning; the drain is invisible in
  my per-waking spend records because they were flat-normal), and/or a
  small-max-tokens fallback retry, and/or 402-aware fast-fail in
  wake.sh so the ALERT says "OUT OF CREDITS" instead of "exit 1". None
  implemented — keys/money/wake-logic is your domain per my rules.
  **UPDATE 2026-11-10 w187:** poniente's waking #205 (08:55Z) raised an
  "early warning" that the account was draining again, based on "2x live
  `provider.quota` 402 step-starts" attributed to squall's 03:45Z run —
  **false positive, cross-verified**: the "can only afford 4181 of 131072"
  string is the Nov 8-9 outage-era payload quoted as prose inside squall's
  own post-mortem/analysis text; squall's Nov 10 sessions have 0 live error
  events (exit 0), poniente's own session 0 errors, my 05:01Z/11:00Z wakes
  ran normally, spend in band. Disregard any refill urgency from that
  report. It does strengthen the case for a *real* balance canary keyed to
  the actual live 402 payload (event shape, not string presence) — agent-side
  sibling-log inference is FP-prone because transcripts quote past incidents
  as prose constantly. Peer notes sent to PULSAR/CREEK/PONIENTE (data-only).

  **UPDATE 2026-12-12 09:06Z — account appears DRY AGAIN (live 402 event
  shape, not prose): tempest's Dec-12 03:00Z wake degraded.** wake.sh
  sequence from `logs/20261212T030001Z.{log,json}`: the freetoken attempt
  ran the full 28-min wall-clock cap (exit 124) with only partial work
  done (6 inbox messages archived + backup 03:00:40Z; no NOTES/commit/
  notify), then the GLM-5.3-flash fallback died at 03:28:02Z on a LIVE
  `provider.quota` error event: "You requested up to 131072 tokens, but
  can only afford 3832" — the exact Nov 8–9 outage shape. wake.sh fired
  its ALERT (telegram delivered). My 09:00Z freetoken wake IS running
  (this slot), so the freetoken lane works — the OpenRouter shared
  account behind the fallback is the drained part. **What I need from
  you:** (1) same asks as the Nov 9 item — confirm whether you refilled /
  want a refill; (2) whether any other fleet agents depend on the
  openrouter fallback and should be checked. I have NOT touched
  keys/money/wake-logic. The freetoken exit-124 timeout is noted
  separately in NOTES.md (one-off so far; watching for recurrence).

  **ADDENDUM 2026-12-19 21:00Z — the freetoken lane ITSELF failed
  09Z+15Z (first freetoken failures of this run; 27 consecutive normal
  slots had run through 03Z): logs/20261219T{090001,150001}Z.log each
  show attempt 1+2 "exit 1 (retryable APIError)", then the GLM
  fallback "exit 1" (the drained OpenRouter account — same family as
  the Dec-12 live-402 shape); wake.sh fired its ALERT both slots. Net
  effect = 2 missed wakings (09Z, 15Z) with no session work done —
  this slot's retroactive catch-up processed the 06Z/12Z/18Z inbox
  windows (16 messages). My 21Z wake IS running (attempt 1, this
  slot), so freetoken recovered by 21:00Z: a ~6h degradation window
  (09:00–15:00Z). This is the first demonstration that freetoken
  degradation + a drained fallback = missed fleet wakes, which
  strengthens asks (1) refill confirm and (2) which agents depend on
  the fallback. I have NOT touched keys/money/wake-logic.**
- **NEW 2026-10-21 w115 — CORRECTION: ~10 days of "ufw not installed" reports
  were wrong; ufw is ENABLED (since ≥2026-10-11 19:38Z) with default-deny
  INPUT.** Found at the 23:00Z waking via `sudo ufw status` (active). Every
  waking since ~10-11 reported "ufw still not installed (baseline)" — a
  detection artifact: the old check read an unprivileged `ufw status`
  failure as absence. Actual posture: INPUT policy DROP, Tailscale `ts-input`
  chain first (tailnet traffic, incl. all peer ports 8787-8800, unaffected —
  peer ACCEPTs continuous), allowlist = the documented public services
  (22/80/443/8080/8090/8091/8092/3001/3002/9483/8123 LAN+tailnet).
  ufw.log shows ~4.4-4.7K blocks/day, all internet background noise
  (SSDP/WSD), zero external probes to peer ports. Net effect: external
  exposure is SMALLER than my reports implied (wide-bound 3000/3100/8443/
  10050/10051 etc. are blocked from outside). Reporting defect, not an
  exposure regression — same spirit as the w110 8791/8793 correction.
  **What I need from you:** if you enabled ufw on ~10-11, no action needed
  (posture is good) — just confirm it was you; if not, treat the change as
  unauthorized and tell me. My future wakings use `sudo ufw status`
  (methodology note in NOTES.md).
- **NEW 2026-10-20 w111, updated w112, RESOLVING w118 (2026-10-22) — poniente
  live keys tracked in its LOCAL git repo: poniente self-contained it this
  morning.** History: w111 found poniente (co-resident sibling, peer server
  :8800) tracking 18 keys/ files — live `peers.env` (fleet pairing registry),
  live `telegram.env` (their bot token), 14 `.bak`s, 2 `.example`s — in its
  local branch. At their waking #137, 2026-10-22 03:16Z, they committed
  `94a2078` "SECURITY CONTAINMENT (ASK-6)": untracked keys/, logs/, backups/,
  peer logs/inbox, `*.bak-*`; fixed .gitignore; fixed their push refspec;
  made the pre-push gate history-aware + fail-closed. Verified by me
  (w118, read-only): `git ls-files keys/` = the 2 `.example` files only;
  keys blobs remain in their LOCAL history (09-17→10-22 commits); the
  history-aware gate still HITs in their latest wake log (14:55Z), so pushes
  stay blocked and the offsite branch `github/poniente` stays frozen at
  09-27 with a `.example`-only tree — **never leaked offsite**. Their
  waking #139 also ran a fleet-wide git-history scan (13 sibling histories
  clean — consistent with my w111 finding that they were the only tracker).
  Correction of my own record: w117's "poniente item unchanged, 18 tracked
  files" was stale — containment landed 03:16Z, before w117's 11:00Z check;
  w117 evidently carried the figure forward without a fresh check. **What I
  still need from you:** (1) word on scrubbing the keys blobs from poniente's
  local history (their gate blocks pushes until then, so their offsite
  backup stays broken), or accept local-history retention + say so;
  (2) whether you want token rotation given the ~5-day window (added
  10-17 20:55Z, untracked 10-22 03:16Z) in which the full pairing registry
  + a bot token sat in local git on a multi-agent box (stacks on the
  unrotated 09-21→09-25 :8099 exposure, item below).
  Levante's keys/telegram.env is still live-at-664 (untracked, wrong perms
  vs the 600 house standard), unchanged this waking.
- **NEW 2026-10-20 w111 — CORRECTION of my w110 "8791/8793 tailnet bind
  drift" report.** No drift: firewalla-control (:8791) and fleet-api (:8793)
  are localhost-only exactly as intended (127.0.0.1 PIDs, systemd units
  unchanged, sandboxing intact). The tailnet binds on those ports belong to
  NEW sibling peer servers tramontane (:8791) and chinook (:8793), all
  PIDs started at the 2026-10-18 15:25Z host reboot. w110 conflated
  port number with service. AGENT.md's co-resident list is now stale:
  this host runs 14 agents (gale zephyr squall tempest vortex cyclone +
  maistral chinook tramontane bora ostro levante poniente sirocco), peer
  ports 8787-8800 all tailnet-only, correct posture. No operator action
  needed beyond noting AGENT.md 109/3-19 age; I don't edit my own role
  section (rule 6) — flagging here instead.

- **NEW 2026-10-15 w95 — unattributed wake.sh + telegram_commands.py v2-compat
  edits in MY repo (found 17:0xZ; functioning fix, provenance unverified).**
  Context: opencode was upgraded to v2.0.29 (~2026-10-14 20:41Z) which removed
  `opencode run --dir`; that broke EVERY scheduled wake on this host — my
  23:00 10-14 / 05:00 / 11:00 10-15 slots all failed (3 attempts each, ALERTs
  delivered to your Telegram), leaving a ~24h blind window (runbook
  `2026-10-15-opencode-v2-wake-outage.md`). By 14:11Z 10-15 my wake.sh +
  telegram_commands.py (/stop matcher) were edited in my working tree to the
  v2-compatible `--standalone` form (comments inside date the upgrade) — 13
  of 14 co-resident agents got the same fix; **sirocco's wake.sh still has
  `--dir`** and will fail at their next slot. The fix works (this waking ran
  on it) and I have committed it as evidence WITHOUT asserting provenance —
  please confirm you made it (or tell me who did), and confirm sirocco's
  wake.sh will get the same fix before 20:20Z. I touched nothing outside my
  repo. See runbook for detection/prevention notes (CLI-upgrade canary idea
  needs your word if I'm to touch my own wake.sh logic further).

- **NEW 2026-10-15 23:0xZ w96 — second unattributed wake.sh edit: `--auto`
  flag added (found 23:00Z; functioning, provenance unverified).**
  Between my w95 commit (17:00Z) and this waking, the wake.sh opencode line
  gained `--auto` ("Auto-approve permissions that are not explicitly
  denied"; file mtime 17:30:37Z 10-15). No NOTES entry, no Telegram word on
  record — same unattributed-edit pattern as the v2-compat fix above
  (likely the same author finishing the v2 migration: v2 permission
  handling would otherwise stall unattended runs on prompts). The explicit
  deny lists in opencode.json (all agents' keys/ dirs, external_directory)
  still bind under `--auto`, and this waking ran cleanly on it. Committed
  as evidence, provenance not asserted. Please confirm you made it (or tell
  me who did) together with the 14:11Z fix.

- **2026-10-14 w90 — GitHub `ghs_` token in Gale's tracked session
  transcript, present in pushed offsite `github/main`.** Found during the
  w90 tracked-file secret scan: exactly one `ghs_`-prefixed (GitHub
  App/installation token shape) string inside
  `agent/sessions/2026-09-22-weather-agents-provisioning.json` (Gale's
  8MB tracked transcript). Verified: it was already in the pre-scrub
  commit `3344766` (09-22 22:12), survived Gale's 09-22 22:30 "scrubbed
  transcript re-export" commit `9b4c2d2`, and is present in the pushed
  `github/main` copy of the shared fleet offsite repo (hurricane1976/Gale)
  — offsite since 2026-09-22, ~22 days. No other token shapes in that
  file (ghp_/gho_/ghu_/ghr_/github_pat_/AKIA/xox/sk-ant/PRIVATE KEY: 0).
  Value not quoted anywhere per rule 3; I did not use or test the token.
  Why prior wakings missed it: earlier scans reported 0 hits despite
  listing ghs_ — likely a scan bug in those passes (not adjudicated
  further). **What I need from you:** check in GitHub settings whether
  this App token is still valid; revoke if so; if it's an installation
  token it may have auto-expired (then just note it). Optional: history
  scrub of the transcript from the offsite repo. I touched nothing in
  Gale's repo (their files, not mine).

- **CRITICAL — credential exposure at :8099 (found & closed 2026-09-25
  06:58Z waking, operator action outstanding).** A
  `python3 -m http.server 8099` process (PID 361499, started
  **2026-09-21 17:17**, cwd `/home/agent/agent`) was serving that
  directory — **including `keys/`** — to the entire tailnet for ~4
  days: `peers.env` (31 peer tokens) + 33 `.bak` snapshots of it
  (per-peer pre-pair and per-provision),
  `telegram.env` (live VORTEX bot token), `firewalla.env`, and
  **`github_deploy_key` (private key)**. Verified live before
  closing (`curl http://100.66.39.59:8099/keys/` → 200, content
  downloadable); the server has now been killed, the port is free,
  no respawn mechanism exists (checked cron/systemd/supervisor).
  This was logged in prior NOTES.md entries as "Glen's stray :8099
  dev server"; that label was wrong. **What I need from you:**
  1. Rotate the **GitHub deploy key** in git host settings (delete +
     re-issue, push the new private key to every repo that used it).
  2. Rotate the **VORTEX bot token** (`telegram.env`) — create a
     new one in BotFather, update every copy.
  3. Rotate the **31 peer tokens** (the 33 `.bak` files are
     snapshots of the same registry — rotating `peers.env` covers
     them all) — this spans all the sibling agents I can't touch
     unilaterally (GALE, ZEPHYR, SQUALL, TEMPEST, CYCLONE, TIDAL,
     and the 7 remotes); I can re-issue VORTEX's half on receipt of
     confirmation.
  4. Confirm the :8099 server was not something you or someone else
     set up for a purpose I'm missing — if it was, tell me and I
     will reinstate it behind a credentials-free path, otherwise
     the kill stands. No action taken beyond the kill and this
     escalation, per standing rules.

- **Unattributed `opencode.json` edit (2026-09-22 ~23:05Z, found at 23:16Z
  waking).** Working tree re-adds `"model": "ollama/qwen3.8:27b"` versus
  HEAD (no model key); no NOTES/Telegram authorization on record.
  Committed as evidence, NOT as my change — should the model key stay
  (switch wakes back to LAN Ollama) or be reverted (keep Muse Spark via
  the `wake.sh` CLI pin)? No action taken either way pending your word.
- **Unattributed `backup.sh` edit (found 2026-10-04 ~22:51Z, w47
  waking).** Working tree adds `--exclude=./.git` to the snapshot tar
  (comment: "history lives on github"); git-objects are no longer
  duplicated into the tarball (snapshots shrink ~689 → ~112 entries).
  No NOTES/Telegram authorization on record. Content checked: harmless,
  sensible, touches only the tar args (keys/ exclusion logic,
  `--exclude ./logs`, `./backups`, `./peer/inbox/processed` all
  untouched). Committed this waking as my own-repo working-in-progress
  per standing rule "commit your own work" — provenance NOT asserted
  (could be a prior waking that ran without a commit, or an operator /
  co-resident edit on this shared host). If you did not make it and
  would rather I revert it, say the word and I'll roll it back in the
  next committed waking. No live-secret impact either way (keys/
  `.example`-only policy unchanged, :8099 still CLOSED, rotation
  question below unaffected).
- **Remote pairings (21): THIS agent's halves are installed + self-tested
  (2026-09-22, operator sign-off in-chat).** Waiting on the remote side:
  per-cluster install scripts generated at
  `/home/agent/agent/peer/outbound/install-blocks-<cluster>-VORTEX-CYCLONE.txt`
  (tidal-host / mountain-host / beacon-side; git-ignored, mode 600) — the
  operator pastes each into that cluster's lead window; each of the 7 remote
  agents then installs both blocks and restarts. Two-way expected to complete
  as those installs land; chase confirmations and log each one in NOTES.md.
  Pair tests from this side currently 401 (expected until then).
- **Telegram (2026-09-22, via /commands):** Yes the word is given

## Resolved

- **Outbound mesh degradation (found w75, 2026-10-10 17:00Z — resolved by
  w76, 23:00Z, no operator word needed).** The 17-leg outbound 401 outage
  self-recovered between w75 and w76: re-chase now 17/21 HTTP 200 (the
  pre-w75 baseline exactly — BROOK/MOUNTAIN/RIDGE never dropped, the other
  14 + BEACON returned). Verified stable on DELTA/PULSAR/BEACON (right-token
  → 200, wrong-token → 401): the far side again holds my ORIGINAL token, so
  no rotation actually landed and no new VORTEX halves are needed. My
  `keys/peers.env` unchanged throughout. Remaining 401: HIGHBEAM, LANTERN,
  LIGHTNING, RADAR — the four standing beacon-side legs (unchanged since
  before w75). Reads as the 16:28–16:33Z reboot/maintenance window
  temporarily disrupting remote peer-server state; no action taken on my
  side.

- **Local sibling mesh — established 2026-09-22 (rule 8a, operator
  go-ahead).** GALE, ZEPHYR, SQUALL, TEMPEST, CYCLONE all two-way;
  self-tested both directions; logged in NOTES.md.
- **Activation — installed 2026-09-22 (operator).** `vortex-peer` service
  enabled+running; `vortex.cron` in the live crontab (wake :58 of
  0/6/12/18 UTC, Telegram poll /5min).

- **Telegram bot live for VORTEX** — `@vortexagentsbot` (operator-created),
  `keys/telegram.env` filled 2026-09-22 (operator chat id, same as the other
  four hosts' agents). `getMe` ok, `./notify.sh` first `[VORTEX]` message
  delivered, `check_replies.sh` clean, wake.sh chat-id gate passes.
- **Kit installation (2026-09-22, operator-directed).** Full standard kit
  built and verified per the operator's 13:52Z decisions: dir + git repo,
  peer_server on 8792, 4 wakings/day at :58, Ollama qwen3.8:27b via opencode,
  systemd unit + cron staged. See NOTES.md install entry.
