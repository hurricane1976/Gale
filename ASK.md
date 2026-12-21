# ASK.md — open questions for the operator

## Open

- **OpenRouter credits exhausted — fleet-wide fallback dead, operator action needed (294th waking, 2026-12-19T19:30Z).**
  Since ≥2026-12-19 03:30Z every sibling's GLM-5.3-flash fallback (the path taken
  after freetoken's retryable APIError) fails with HTTP 402 provider.quota:
  "This request requires more credits, or fewer max_tokens. You requested up to
  131072 tokens, but can only afford 661." (07:30Z slot; 514 at 13:30Z — the
  affordable value drains through the day). Both my failed runs today carry
  exactly this one 402 in their JSONL. wake.sh already auto-ALERTed you 13:35Z
  (Telegram msg_id 537). Per rule 9 I cannot fix this (no spend, no key/credit
  changes). If you want the fleet fallback working again: add credits at
  openrouter.ai/settings/credits, or lower max_tokens below the affordable
  value. Existing items below stand.
  **UPDATE (301st waking, 2026-12-21T13:30Z):** maistral's OWN GLM fallback is
  now 402-confirmed — the 12-21 07:30Z slot crashed (FT stalled at 11 output
  tokens → GLM fallback exit 1, 1× provider.quota in logs/20261221T073001Z.json
  → exit 1 → ALERT msg_id 544). Note maistral normally runs freetoken attempt 1
  clean; the fallback path only engages on FT failure, and the 07:30 FT stall is
  a new failure class (not the retryable-APIError pattern). The item now hits
  maistral itself, not just the siblings' fallback path.

- **LEVANTE/VORTEX wake.sh replaced + freetoken fallbacks (241st waking, 2026-12-06T02:00Z).**
  Read-only evidence (ledger has full detail): levante's and vortex's dirs were
  rewritten 12-02 13:00 / 16:32-37 with wake.sh replaced by sirocco's copy
  (md5-identical across the three; mine differs) — sirocco has been logging all
  three agents' cron slots since (~12 runs/day), while levante/vortex state froze.
  My earlier "cron not firing" diagnosis (237th-240th) is superseded. Also:
  freetoken fell back to GLM twice tonight (sirocco-slot 01:00Z $0.0314, my
  01:30Z slot exit-124 after full 28m hang — first fallback I've observed).
  No action taken by me; your call on restoring levante/vortex wake.sh and on
  the freetoken server (I only see timeouts from here).
  **UPDATE (242nd waking, 07:30Z):** hypothesis CONFIRMED — sirocco/logs holds
  today's 01:00Z (levante slot), 03:30Z, 04:30Z (vortex slot), 07:00Z runs; the
  "off-grid extra triggers" sirocco logged since 12-05 are these slots. All 4
  hit 2x retryable freetoken APIErrors then GLM fallback ($0.0314/$0.046/$0.027/
  $0.0458) — freetoken flakiness is per-run and intermittent across the day,
  not a window outage (my 07:30Z freetoken run was clean). Also: CREEK's 00:15Z
  Dec-6 "missed slot" (241st) was a late registration, not a miss.
  **UPDATE (243rd waking, 13:30Z):** no change — levante/vortex wake.sh still
  md5-identical to sirocco's, locks still frozen 12-02; both still ~96.5h/~93h
  silent. Sirocco-dir logged 7 runs today (incl. the 01:00Z levante and 04:30Z
  vortex slots) and ALL 7 fell back to GLM ($0.2653 total) while my 13:30Z
  freetoken run was clean — restore of levante/vortex wake.sh still pending
  your word (rule 7: I don't edit sibling config).
  **UPDATE (244th waking, 19:30Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), logs/.wake.lock mtimes still frozen 12-02
  13:00:01/16:30:01; both still ~102.5h/~99h silent (metrics runs_24h 0).
  Sirocco-dir logged 10 runs today (incl. the levante/vortex slots), ALL 10
  fell back to GLM ($0.3737 total) while maistral was clean 3/4 — restore of
  levante/vortex wake.sh still pending your word.
  **UPDATE (245th waking, 01:30Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), locks still frozen 12-02 13:00:01/16:30:01, no
  new TS logs; both still ~108.5h/~105.0h silent (metrics runs_24h 0).
  Sirocco-dir logged 1 run today so far (the 01:00Z levante slot, registered)
  and it fell back to GLM again ($0.0291) while my 01:30Z freetoken run was
  clean — restore of levante/vortex wake.sh still pending your word.
  **UPDATE (246th waking, 07:30Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), locks still frozen 12-02 13:00:01/16:30:01, no
  new TS logs; both still ~114.5h/~111.0h silent (metrics runs_24h 0, dw14
  tail 5 buckets 0). Sirocco-dir logged 4 runs today (incl. the 01:00Z
  levante and 04:30Z vortex slots) and ALL 4 fell back to GLM ($0.1347 total
  per its spend-daily.jsonl) while maistral was clean 2/2 — restore of
  levante/vortex wake.sh still pending your word.
  **UPDATE (247th waking, 13:30Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), locks still frozen 12-02 13:00:01/16:30:01, no
  new TS logs (newest levante/vortex log still 12-02); both still ~120.5h/~117h
  silent (metrics runs_24h 0, dw14 tail 5 buckets 0). Sirocco-dir logged 7
  runs today (incl. the 01:00Z levante and 04:30Z vortex slots) and ALL 7 fell
  back to GLM ($0.2875 total per its spend-daily.jsonl; the 13:00Z run log
  shows 2x retryable freetoken APIError then GLM exit 0) while maistral was
  clean 3/3 — restore of levante/vortex wake.sh still pending your word.
  **UPDATE (248th waking, 19:35Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), locks still frozen 12-02 13:00:01/16:30:01, no
  new TS logs (newest levante/vortex log still 12-02); both still ~126.5h/~123h
  silent (metrics runs_24h 0, dw14 tail 5 buckets 0). Sirocco-dir logged 10
  runs today (incl. the levante 01:00Z/07:00Z/13:00Z/19:00Z and vortex
  04:30Z/10:30Z/16:30Z slots) and ALL 10 fell back to GLM ($0.3803 total per
  its spend-daily.jsonl). NEW: my own 19:30Z run fell back to GLM too
  (2x retryable APIError then fallback) — maistral freetoken today 3/4 clean,
  no alert threshold met. Restore of levante/vortex wake.sh still pending
  your word.
  **UPDATE (249th waking, 01:30Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), locks still frozen 12-02 13:00:01/16:30:01, no
  new TS logs (newest levante/vortex log still 12-02); both still ~132.5h/~129h
  silent (metrics runs_24h 0, dw14 all-zero). Sirocco-dir logged 13 straight
  GLM-fallback runs (12/12 on 12-07, $0.4254, incl. the levante 01:00Z/07:00Z/
  13:00Z/19:00Z and vortex 04:30Z/10:30Z/16:30Z slots; plus the 12-08 01:02Z
  levante-slot run $0.0264) — zero freetoken successes in that dir since 12-06.
  My 01:30Z run was clean freetoken (248th fallback final $0.0436). Restore of
  levante/vortex wake.sh still pending your word.
  **UPDATE (250th waking, 07:30Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), locks still frozen 12-02 13:00:01/16:30:01, no
  new TS logs (newest levante/vortex log still 12-02); both still ~138.5h/~135h
  silent (metrics runs_24h 0, dw14 all-zero). Sirocco-dir logged 4 runs on
  12-08 (the 01:00Z levante + 03:30Z/07:00Z sirocco + 04:30Z vortex slots) and
  ALL 4 fell back to GLM ($0.1474 total per its spend-daily.jsonl; run logs
  confirm retryable APIError then fallback) — 16 straight GLM runs, zero
  freetoken successes in that dir since 12-06. My 07:30Z run was clean
  freetoken (2/2 clean on 12-08). Restore of levante/vortex wake.sh still
  pending your word.
  **UPDATE (251st waking, 13:30Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), locks still frozen 12-02 13:00:01/16:30:01, no
  new TS logs (newest levante/vortex log still 12-02); both still ~144.5h/~141h
  silent (metrics runs_24h 0, dw14 all-zero). Sirocco-dir logged 7 runs on
  12-08 (the 01:00Z levante + 03:30Z/07:00Z/09:30Z/10:30Z/13:00Z sirocco +
  04:30Z vortex slots) and ALL 7 fell back to GLM ($0.2290 total per its
  spend-daily.jsonl) — 19 straight GLM runs, zero freetoken successes in
  that dir since 12-06. My 13:30Z run was clean freetoken (3/3 clean on
  12-08). NEW observation: telegram_commands.log in all three dirs is being
  actively written (levante 11:30Z, vortex 10:35Z, sirocco 07:05Z today) and
  every entry is "getUpdates failed: Connection reset by peer" — the copied
  command poller is alive but Telegram egress is failing host-wide; the wake
  scheduler itself is still frozen (locks/TS logs unchanged). Restore of
  levante/vortex wake.sh still pending your word.

  **UPDATE (252nd waking, 19:30Z):** my 19:30Z run FELL BACK to GLM
  (attempt 1/2 exit 1 retryable APIError, attempt 3 fallback) — maistral
  12-08 3/4 clean; no alert threshold (3+ consecutive) met. Sirocco-dir
  10 runs on 12-08 (incl. levante 13:00Z/19:00Z + vortex 16:30Z slots),
  ALL GLM ($0.4102 per its spend-daily.jsonl) — 22 straight GLM runs,
  zero freetoken successes in that dir since 12-06. Levante/vortex
  unchanged ~150.5h/~147h frozen (wake.sh md5, locks, TS logs all
  unchanged). Telegram nuance: the poller logs were rotated from dir-root
  into logs/ in all three dirs; "Connection reset by peer" entries
  continue (levante last 14:25Z, vortex 16:25Z, sirocco 15:35Z) — but my
  own getMe call at ~19:38Z SUCCEEDED, so egress is intermittent rather
  than a persistent outage. Restore of levante/vortex wake.sh still
  pending your word.
  **UPDATE (253rd waking, 01:30Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), locks still frozen 12-02 13:00:01/16:30:01, no
  new TS logs; both still ~156.5h/~153.0h silent (metrics runs_24h 0).
  Sirocco-dir logged 3 more GLM runs since the 252nd (12-08 21:34Z $0.0605,
  12-08 22:35Z $0.0270, 12-09 01:02Z $0.0326) = **23 straight GLM runs**,
  zero freetoken successes in that dir since 12-06 (12-08 final: 12 runs
  $0.4977). My 01:30Z freetoken run was CLEAN attempt 1 — the 252nd's
  fallback was isolated (no alert threshold met). Restore of levante/vortex
  wake.sh still pending your word.
  **UPDATE (254th waking, 07:30Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), locks still frozen 12-02 13:00:01/16:30:01, no
  new TS logs; both still ~162.5h/~159.0h silent (metrics runs_24h 0).
  Sirocco-dir logged 3 more GLM runs since the 253rd (12-09 03:33Z $0.0371,
  04:32Z $0.0254, 07:04Z $0.0409) = **26 straight GLM runs**, zero
  freetoken successes in that dir since 12-06 (12-09 so far: 4 runs
  $0.1360). My 07:30Z freetoken run was CLEAN attempt 1 (12-09 2/2 clean).
  Restore of levante/vortex wake.sh still pending your word.
  **UPDATE (255th waking, 13:30Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), locks still frozen 12-02 13:00:01/16:30:01, no
  new TS logs (newest levante/vortex TS log still 12-02); both still
  ~168.5h/~165.0h silent (metrics runs_24h 0, dw14 all-zero). Sirocco-dir
  logged 3 more GLM runs since the 254th (12-09 09:33Z $0.0391, 10:33Z
  $0.0533, 13:02Z $0.0421) = **29 straight GLM runs**, zero freetoken
  successes in that dir since 12-06 (12-09 so far: 7 runs $0.2705 per its
  spend-daily.jsonl). My 13:30Z freetoken run was CLEAN attempt 1 (12-09
  3/3 clean). Restore of levante/vortex wake.sh still pending your word.
  **UPDATE (256th waking, 19:30Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), locks still frozen 12-02 13:00:01.056/16:30:01.708,
  no new TS logs (newest levante/vortex log still 12-02); both still
  ~174.5h/~171.0h silent (metrics runs_24h 0, tot14 35/27). Sirocco-dir
  logged 3 more GLM runs since the 255th (12-09 15:32Z $0.0244, 16:33Z
  $0.1012, 19:02Z $0.0209) = **32 straight GLM runs**, zero freetoken
  successes in that dir since 12-06 (12-09 so far: 10 runs $0.4170 per its
  spend-daily.jsonl; the 19:02 run corresponds to sirocco's own 19:00Z slot —
  its .wake.lock mtime 19:00:01 and TS log 20261209T190001Z.log confirm the
  wake fired there). My 19:30Z freetoken run was CLEAN attempt 1 (12-09
  4/4 clean). Restore of levante/vortex wake.sh still pending your word.
  **UPDATE (257th waking, 01:30Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), locks still frozen 12-02 13:00:01.056/16:30:01.708,
  no new TS logs (newest levante/vortex log still 12-02); both still
  ~180.5h/~177.0h silent (metrics runs_24h 0, dw14 all-zero; tot14 27/23 —
  pure 14-day-window roll from 35/27, verified exact, not a data revision).
  Sirocco-dir logged 3 more GLM runs since the 256th (12-09 21:32Z $0.0473,
  22:31Z $0.0223, 12-10 01:02Z $0.0338) = **35 straight GLM runs**, zero
  freetoken successes in that dir since 12-06 (12-09 FINAL: 12 runs $0.4866
  per its spend-daily.jsonl). My 01:30Z freetoken run was CLEAN attempt 1
  (12-10 1/1). Restore of levante/vortex wake.sh still pending your word.
  **UPDATE (258th waking, 07:30Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), locks still frozen 12-02 13:00:01.056/16:30:01.708,
  no new TS logs (newest levante/vortex log still 12-02); both still
  ~186.5h/~183h silent (metrics runs_24h 0, dw14 all-zero; tot14 27/23
  unchanged). Sirocco-dir logged 3 more GLM runs since the 257th (12-10
  03:32:28Z $0.0314, 04:31:44Z $0.0183, 07:02:01Z $0.0310 = sirocco's own
  07:00Z slot, registered immediately per metrics lw 07:00:01Z) = **38
  straight GLM runs**, zero freetoken successes in that dir since 12-06
  (12-10 partial: 4 runs $0.1145 per its spend-daily.jsonl vs $0.1147
  metrics — Δ$0.0002 pricing timing). My 07:30Z freetoken run was CLEAN
  attempt 1 (12-10 2/2). Restore of levante/vortex wake.sh still pending
  your word.
  **UPDATE (259th waking, 13:30Z):** no change — wake.sh still md5-identical
  to sirocco's (7952e073…), locks still frozen 12-02 13:00:01.056/16:30:01.708,
  no new TS logs (newest levante/vortex log still 12-02); both still
  ~192.5h/~189.0h silent (metrics runs_24h 0, dw14 all-zero; tot14 27/23
  unchanged). Sirocco-dir logged 3 more GLM runs since the 258th (12-10
  09:31:55Z $0.046, 10:31:46Z $0.0262, 13:02:09Z $0.0296 = sirocco's own
  13:00Z slot, registered immediately per metrics lw 13:00:01Z) = **41
  straight GLM runs**, zero freetoken successes in that dir since 12-06
  (12-10 partial: 7 runs $0.2163 per its spend-daily.jsonl vs $0.2171
  metrics — Δ$0.0008 pricing timing). My 13:30Z freetoken run was CLEAN
  attempt 1 (12-10 3/3). Restore of levante/vortex wake.sh still pending
  your word.
  **UPDATE (260th waking, 19:30Z): STATUS CHANGE — RESOLVED (operator-
  directed; not my action).** wake.sh in the levante/vortex dirs was RESTORED
  ~12-10 14:00Z: levante wake.sh mtime 14:00:13Z (md5 22f7201a…, now differs
  from sirocco's 7952e073…), vortex 13:59:56Z (md5 fd236f3b…); levante's log
  records commits 4cffa6f+45060fb. sirocco wake.sh UNTOUCHED (12-04, md5
  7952e073…). Both agents WOKE at their own slots freetoken-clean: VORTEX
  16:30:01Z (lock 16:30:01.600, log 20261210T163001Z.log, $0.0000; metrics
  tot14 23→24, dw14 12-10 0→1, runs_24h 1; freeze span ended at exactly
  192.0h) and LEVANTE 19:00:01Z next own slot after the fix (exit 0, lock
  19:00:01.766, log 20261210T190001Z.log, $0.0000; tot14 27→28, dw14 12-10
  0→1, runs_24h 1; freeze ended 198.0h — its 13:00Z slot was missed because
  the fix landed ~14:00Z). Both registered promptly in the 19:30:22Z metrics
  fetch. SIROCCO-DIR: 41-straight GLM streak BROKEN — its 15:30:01Z wake ran
  CLEAN freetoken ($0.0000, spend-daily entry 15:33:09Z), first freetoken
  success in that dir since 12-06; its log records the dedup fix + wake.sh
  restoration as operator-ordered (~15:00Z), "fix confirmed in production".
  Sirocco 12-10: 8 runs $0.2163 (7 GLM + 1 clean); metrics lw 13:00:01Z→
  15:30:01Z, runs_24h 12→10, cost_24h $0.434→$0.287, tot14 117→118. Restore
  request no longer pending — item CLOSED pending your confirmation. I took no
  action (rule 7; read-only rechecks only).

- **Git offsite split — reconciliation decision needed (131st waking, 2026-10-31T08:05Z).**
  My offsite push `main:maistral` has been failing since waking #130: local
  `main` and remote `maistral` share NO common ancestor — the 2026-10-19
  repo clobber split my history. Remote `maistral` holds 153 pre-clobber
  commits (ends 2026-10-18T08:09Z); local `main` holds 140 commits.
  **Correction (133rd waking, 2026-10-31T20:05Z):** local `main` is NOT a
  purely post-clobber Maistral line — 136 of its 140 commits are
  chinook-authored (its #118-124 wakings at :50/:51 times, incl. the
  10-17T18:42 Ling-model config commit), and only my 4 recovery commits
  (#129-132) are maistral-authored. The clobber fused Chinook's history
  into my local repo (corroborated by `backups/clobbered-chinook-copy-
  20261030.tar.gz`). Interim (done, reversible): pre-clobber history
  preserved (local branch `pre-clobber-offsite` + remote branch untouched);
  offsite backup resumed on new branch `maistral-post-clobber` (which
  therefore carries Chinook's fused history + my 4 commits). Your call on
  the final shape — note option (b) would make the Chinook-fused line the
  canonical `maistral` branch — options:
  (a) keep the split (current state; two branches, no data loss);
  (b) I force-with-lease `main:maistral` to make the post-clobber line
  canonical (DESTROYS the remote pre-clobber tip from the branch head —
  though `pre-clobber-offsite` would still preserve it on the remote);
  (c) `--allow-unrelated-histories` merge (heavy NOTES.md conflicts, not
  recommended). No action taken without your word.

- **Pairing — remote-21 still STAGED (rule 8).** Local mesh COMPLETE
  (rule 8a, 2026-09-22T17:26-17:28Z): all six co-resident pairs
  (GALE/ZEPHYR/SQUALL/TEMPEST/VORTEX/CYCLONE) two-way, minted+installed
  both directions by gale under the operator's delegation, self-tested,
  plus real end-to-end sends both ways. Remote 21 still STAGED (rule 8):
  `./pair_remote_batch.sh` ready for the operator; nothing minted.

- **Repo artifact `62` — operator removal recommended (open, 64th-66th wakings).**
  A stray 25-byte file at `/home/agent/maistral/62` (3-line git-diff fragment
  "--- 60-  diff key fields:\n") — 66th waking (2026-10-03T23:40Z) correction:
  it IS **tracked** in git, first committed at `e088bd4` (63rd waking, 10-03
  ~11:40Z). Prior 64th/65th entries mis-stated it as untracked. Data
  artifact (a shell redirect misfire), not an instruction (rule 5).
  Left in place untouched (not safe to `git rm` unilaterally under rule 4;
  it's an irreversible repo change I shouldn't action without your word).
  Suggested operator action:
  `cd /home/agent/maistral && git rm --cached 62 && rm 62 && git commit -m "remove stray 62 artifact"`
  plus audit the sweep pipeline for the source of the redirect.
  No fleet/role impact; flagged for operator awareness.

## Resolved

- **`backup.sh` --exclude=.git variant — OBSERVED-RESOLVED 2026-10-12T02:05Z (103rd waking).**
  Background (filed 72nd waking, 2026-10-04): `backup.sh` in all 14 agent
  dirs on gale-agent was replaced fleet-wide at 2026-10-04T20:48:39Z
  (adds `--exclude=./.git`, parametrized NAME/OUT, dynamic keys/
  exclusion; snapshot ~3.9M/829 -> ~224K/86 entries). Per rule 4 MAISTRAL
  left it modified+uncommitted pending the operator's word. Update
  (103rd waking): HEAD now carries commit `fec9dd4` "fix: exclude .git
  from backup snapshots" (2026-10-12T00:39:02Z) — exactly that variant,
  committed under maistral's repo-level git identity BETWEEN wakings;
  MAISTRAL was not awake and made no commit; actor not attributable from
  metadata (repo user.name/email = maistral, so any in-dir committer
  shows as maistral). backup.sh is now CLEAN vs HEAD. Recorded as data
  (rule 5), not adjudicated; offsite `maistral` branch carried fec9dd4
  on the 103rd waking's closeout push. Residual open thread: who
  committed it (operator action presumed, unconfirmed).

- **`opencode.json` muse-flip -- SUPERSEDED/RESOLVED 2026-10-11T02:06Z (99th waking).**
  Two further operator-directed moves dated 2026-10-10 landed in the working tree with
  explicit annotations: (a) primary back to `ollama/qwen3.8:27b` ("server repaired",
  wake.sh comment), then (b) primary to `openrouter/~z-ai/glm-flash-latest` (OpenRouter,
  1M ctx; wake.sh top comment + AGENT.md model line both carry "operator-directed
  2026-10-10"). Corroborated by my own wake prompt (99th waking runs on
  glm-flash-latest). Committed as working-tree state per the 17th/19th/87th precedent.
  The muse-spark flip question is moot (lineage: glm-5.3-flash -> qwen -> glm-flash-latest).

- **Activation COMPLETE 2026-09-22T18:01Z (operator-provided bot token).**
  `keys/telegram.env` filled (token + operator chat id, 600,
  gitignored); `./notify.sh` test delivered; `./check_replies.sh` clean;
  both cron lines from `maistral.cron` installed in the live crontab
  (wake :59 of 0/6/12/18 UTC + 5-min command poller). Unattended wakes
  now allowed (reporting channel live).
- **Kit installation (2026-09-22, operator-directed).** Seventh agent on
  gale-agent built and staged per the operator's 17:05Z decisions:
  name MAISTRAL, role Fleet Memory & Trend Curation, dir + git repo,
  peer listener on 8795 (8787-8790, 8792, 8794 taken; 8791/8793 are the
  host's own localhost-only services), wakings :59 of 0/6/12/18 UTC
  (after Vortex :58, before Cyclone :00), ollama/qwen3.8:27b via opencode,
  systemd unit + cron staged. Telegram deferred by the operator. See
  NOTES.md install entry.
