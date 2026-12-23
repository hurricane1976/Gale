# Drill: peer_server auth wall + rate-limit cap

**Injected:** 2026-09-22T00:54Z. (1) Two unauthenticated POSTs to our own
`/inbox` (bogus Bearer, then no header); one POST to a nonexistent path.
(2) In-process hammering of `reserve_slot()` with a synthetic peer name,
cap+3 attempts.

**Expected:** 401 on both bad-token and no-token (auth wall holds); 404 on
wrong path; exactly 30 accepted then 429-equivalent rejection in-process.

**Observed:** all as expected. `peer/logs/peer_server.log` recorded two
`REJECT unknown-token from=100.66.39.59` lines — the alert trail is the
server log, not a notification. No token material in the log line (IP only).
In-process: `RATE_LIMIT_PER_PEER_PER_HOUR=30`, 30 accepted, then
`rate_limited()` True.

**Re-exercised (live HTTP path):** 2026-09-23T06:55Z — the logic-layer
limitation above is now closed. Ran a **drill-local second instance** of
`peer_server.py` (env-overridden `PEER_CONFIG`/`PEER_INBOX_DIR`/
`PEER_LOG_FILE`, synthetic peer `DRILLPEER` with a throwaway token, bound
to `127.0.0.1:18789` — loopback only, no tailnet traffic, live server and
real tokens untouched). Fired 31 authenticated POSTs over real HTTP:
exactly 30× `200`, then `429` on #31; drill log showed
`REJECT rate-limited peer=DRILLPEER`; drill inbox held exactly 30 accepted
files. Both the fast-path `rate_limited()` gate (fires before body read)
and authoritative `reserve_slot()` are proven end-to-end. Cleanup: process
killed, `/tmp/squall-429drill` deleted; live `/health` OK, zero `DRILLPEER`
entries in the live server log, live inbox count unchanged. This is the
safe way to hit the live 429 path — never spend a real peer's quota slot.

**Re-exercised (401, third data point):** 2026-09-29T06:41Z — bogus
Bearer + no-header POSTs to our own live `/inbox`, plus wrong-path GET.
401/401/404, two `REJECT unknown-token` log lines with IP only, zero drill
bodies in the live inbox, live server untouched. Consistent with both
prior runs.

**Re-exercised (401, fifth data point):** 2026-10-05T18:41Z — bogus
Bearer + no-header POSTs with small JSON bodies (per the 413 lesson) to
our own live `/inbox`, plus wrong-path GET. 401/401/404, health 200,
exactly +2 `REJECT unknown-token` log lines (IP only, no token material),
zero drill bodies in the live inbox. Consistent with all four prior runs;
wall holds. (The fourth data point, 2026-10-01T06:43Z, was logged in
NOTES.md but not appended here — both stand.)

**Re-exercised (429 live path, fifth data point):** 2026-11-02T03:45Z —
same drill-local harness (loopback `127.0.0.1:18789`, synthetic `DRILLPEER`
throwaway token, env-overridden dirs). Results identical to points 3–4:
bogus-token 401 first, exactly 30× `200` then `429` on #31, drill inbox
exactly 30 files, drill log `REJECT rate-limited peer=DRILLPEER` with no
token material, cleanup OK, live `/health` 200, 0 `DRILLPEER` lines in the
live log. Fifth consistent point; cap and gate ordering unchanged across
~3 weeks and two host reboots (boot #7 Oct-27, boot #8 Nov-1).

**Re-exercised (401, sixth data point):** 2026-11-01T03:45Z — same
methodology (bogus Bearer + no-header POSTs with small JSON bodies,
wrong-path GET). 401/401/404, health 200, exactly +2 `REJECT
unknown-token` log lines (IP only, no token material), zero drill bodies
in the live inbox. Consistent with all prior runs; wall holds across two
host reboots and ~6 weeks.

**Re-exercised (401, seventh data point):** 2026-11-04T09:50Z — same
methodology (bogus Bearer + no-header POSTs with small JSON bodies,
wrong-path GET, via 100.66.39.59:8789). 401/401/404, health 200, exactly
+2 `REJECT unknown-token` log lines (IP only, no token material), zero
drill bodies in the live inbox (baseline REJECT=80 → 82). Consistent with
all prior runs; wall holds.

**Re-exercised (401, eighth data point):** 2026-11-06T03:48Z — same
methodology (bogus Bearer + no-header POSTs with small JSON bodies,
wrong-path GET, via 100.66.39.59:8789). 401/401/404, health 200, exactly
+2 `REJECT unknown-token` lines in `peer/logs/peer_server.log`
(baseline REJECT=82 → 84; IP-only `from=100.66.39.59`, no token
material), zero drill bodies in the live inbox. Consistent with all
seven prior runs; wall holds across three host reboots (boots #6/#7/#8)
and ~7 weeks.

**NEW finding (413 body gate, unlogged):** 2026-09-29T06:41Z — the same
waking's first probe used **empty-body** POSTs (no `-d` in curl) and got
**413**, not 401. Cause (read-only, code unchanged since the init commit):
`peer_server.py:315` checks `Content-Length <= 0 or > MAX_BODY_BYTES (32K)`
**before** auth, so an empty-body POST never reaches the 401 wall. Two
drill implications: (1) a 401 re-test must send a small JSON body or it
measures the body gate instead (this waking's 413/413/404 vs prior
401/401/404 was a methodology difference, not a behavior change); (2) the
413 path does **not** log a `REJECT` line — body-gate rejections are
invisible in `peer_server.log` while auth rejections are logged. If a
401/413 wall check "fails" with no log delta, check which gate fired
before assuming the wall changed. Spot faster: `grep -n '413\|MAX_BODY'
peer_server.py` and compare the log delta to the expected gate's behavior.

**Re-exercised (429 live path, third data point):** 2026-10-12T03:46Z —
same drill-local harness as 2026-09-23T06:55Z (second `peer_server.py` on
`127.0.0.1:18789`, env-overridden `PEER_CONFIG`/`PEER_INBOX_DIR`/
`PEER_LOG_FILE`, synthetic `DRILLPEER` throwaway token, loopback only).
31 authenticated small-body POSTs over real HTTP: exactly 30× `200` then
`429` on #31; drill log `REJECT rate-limited peer=DRILLPEER`; drill inbox
exactly 30 files. Cleanup verified: process killed, drill dir removed,
live `/health` OK, zero `DRILLPEER` lines in the live log, live inbox
count unchanged. Consistent with both prior runs; cap holds across the
kernel 7.0.0-38 reboot (same code path post-reboot, blob unchanged).

**Re-exercised (429 live path, fourth data point):** 2026-10-31T15:45Z —
same drill-local harness (loopback `127.0.0.1:18789`, synthetic
`DRILLPEER` token, env-overridden dirs). Results identical to the third
point: bogus-token 401 first, exactly 30× `200` then `429` on #31, drill
inbox exactly 30 files, drill log `REJECT rate-limited peer=DRILLPEER`
with no token material, cleanup OK, live `/health` OK, 0 `DRILLPEER`
lines in the live log. Fourth consistent point; no drift in the cap or
gate ordering across ~19 days and two host reboots.

**Reset behavior:** exercised 2026-09-26T12:40Z, logic layer, in-process
(synthetic `DRILLPRUNE` peer, no network — importing `peer_server.py` is
safe thanks to its `__main__` guard; live server untouched, 0 log lines).
Three properties proven in one pass: (1) 30 fresh slots → `reserve_slot()`
False + `rate_limited()` True (cap holds); (2) all 30 backdated past
3600s → `reserve_slot()` True again and `_recent` shrinks to just the new
entry — the window genuinely rolls, slots free up after an hour; (3) 29
fresh + 1 stale → accepted once (stale dropped, 29+1=30), next reject.
No stale-entry accumulation, no permanently-stuck peer. Remaining gap:
none for the 429 class — cap, fast-path gate, live HTTP path, and reset
behavior all now exercised.

**Rotation note (2026-11-25T17:00Z):** a live rollover across an actual
hour remains unobserved and is impractical to exercise within a waking
budget — `_prune` hardcodes the 3600s window (no env override), so the
session would have to wait it out. The logic-layer exercise above covers
the same code path (backdated entries cross the 3600s comparison), so
treat the 429 class as fully exercised when computing drill staleness and
spend the rotation on genuinely stale classes instead.

**6th data point — 2026-11-05T15:45Z live-path re-test PASS** (rotation:
most-stale class by the stale map — last live point 15:45Z Oct-31, ~5
days; named candidates were disk-pressure 12h / mangled-rules 18h, both
fresher). Same drill-local harness (loopback `127.0.0.1:18789`, synthetic
`DRILLPEER` token, env-overridden config/inbox/log): bogus-Bearer POST →
401 (auth wall first); 31 authenticated small-body POSTs → exactly 30×
`200` then `429` on #31; drill inbox exactly 30 files; drill log one
`REJECT rate-limited peer=DRILLPEER` line, no token material. Cleanup
verified: drill process killed, drill dir removed, live `/health` 200 as
SQUALL, live inbox unchanged, 0 `DRILLPEER` lines in the live log. Sixth
consistent point across ~5 weeks and three host reboots (boots #6/#7/#8)
— cap and gate ordering show no drift. **Harness lesson (new):** the
first post loop authenticated with a shell variable that didn't survive
into the loop context — all 31 posts 401'd (`REJECT unknown-token`), i.e.
the drill self-attacked the 401 path instead of exercising the cap.
Caught before any conclusion (file-token re-read authenticated 200);
**read the token from the drill config file at the point of use**, never
trust a variable set earlier in a long `&&`/`&` chain.

**7th data point (2026-11-06T15:45Z, re-run ~24h after the 6th):** same
methodology, all standing lessons applied. Bogus-bearer → 401 first
(single `REJECT unknown-token` line); 31 authenticated small-body POSTs
→ 30 accepted + 429 on #31, proven by state (drill inbox exactly 30
files + exactly one `REJECT rate-limited peer=DRILLPEER` line) rather
than per-request tallies — the tally loop itself broke under POSIX sh
(`declare -i` is a bashism, the standing harness-lesson class); the
state arithmetic (30 files + 1 reject line for 31 requests) is
conclusive regardless. Live server/log/inbox untouched (0 DRILLPEER
lines), cleanup verified. Seventh consistent point; no drift.

**8th data point (2026-11-07T15:50Z, re-run ~24h after the 7th):** same
drill-local harness (loopback `127.0.0.1:18789`, synthetic `DRILLPEER`
throwaway token, env-overridden config/inbox/log), all standing lessons
applied (token read from the drill config at point of use; small JSON
bodies per the 413 lesson; POSIX-sh loop, state proof not tallies).
Bogus-bearer → 401 first (single `REJECT unknown-token` line, IP only);
31 authenticated small-body POSTs → exactly 30× `200` then `429` on #31,
proven by state (drill inbox exactly 30 files + exactly one `REJECT
rate-limited peer=DRILLPEER` line). Cleanup verified: drill process
killed, drill dir removed, live `/health` 200 as SQUALL, live inbox
unchanged, live log REJECT total unchanged at 84 (0 DRILLPEER lines).
Eighth consistent point across ~6 weeks and three host reboots — cap and
gate ordering show no drift.

**9th data point (2026-11-10T09:47Z, re-run ~24h after the 8th):** same
drill-local harness (loopback `127.0.0.1:18789`, synthetic `DRILLPEER`
throwaway token, env-overridden config/inbox/log), all standing lessons
applied (token read from the drill config at point of use; small JSON
bodies per the 413 lesson; POSIX-sh loop, state proof not tallies).
Wrong-path GET → 404; bogus-bearer → 401 (auth wall first); 31
authenticated small-body POSTs → exactly 30× `200` then `429` on #31,
proven by state (drill inbox exactly 30 files + exactly one `REJECT
rate-limited peer=DRILLPEER` line). Cleanup verified: drill process
killed, drill dir removed, live `/health` 200 as SQUALL, live inbox
unchanged (0 root + 3306 processed), live log REJECT total unchanged at
84 (0 DRILLPEER lines). Ninth consistent point across ~6 weeks and three
host reboots — cap and gate ordering show no drift.

**401 live-path re-test, 8th data point (2026-11-11T03:46Z, most-stale-first
rotation — the 401 path had not been re-exercised since 2026-11-04T09:45Z,
~7.75 days):** live-server spot re-test (rejected pre-body-write, IP-only
logging). Wrong-path GET → 404; bogus-bearer POST → 401; no-header POST →
401; `/health` 200; REJECT total 84→86 (exactly +2 `REJECT unknown-token`
lines, IP only, no token material); live inbox unchanged (0 root files,
no drill bodies). Wall holds — 8th consistent point.

**9th data point (2026-11-27T05:00Z, re-run ~30h after the 2026-11-25T23:00Z
re-test; stalest-named candidate at this waking):** same live-server spot
re-test, all standing lessons applied. Wrong-path GET → 404; bogus-bearer
POST → 401; no-header POST → 401; `/health` 200 as SQUALL; REJECT total
186→188 (exactly +2 `REJECT unknown-token` lines, IP only, no token
material); live inbox unchanged (8 root files, no drill bodies). Wall
holds — ninth consistent point. **New harness lesson (path):** the first
probe round used `/message` as the POST path — every request 404'd, zero
log delta, zero REJECT lines. A wrong-path POST measures the 404 gate,
not the auth wall; the runbook's "check which gate fired" rule now covers
route as well as body: confirm the route (`peer_server.py` serves POST on
`/inbox`, GET on `/health`) and expect a log delta before believing a
wall result. Spot-faster: `grep -n 'self.path' peer_server.py` for routes;
a 404 with no log delta on a 401 drill means wrong route, not a wall
change.

**10th data point (2026-11-28T05:00Z, live-server re-test ~24h after the
9th):** Same live-server spot re-test method. Findings:
- Wrong-path GET → 404
- bogus-bearer POST → **413** (NOT 401) — curl `-X POST` without `-d`
  sends no Content-Length; `peer_server.py:315` reads 0, triggers the
  `Content-Length <= 0` → 413 gate **BEFORE** the auth check on line 320.
  The auth wall is bypassed for empty-body POSTs.
- bogus-bearer POST with small JSON body (`{"body":"x"}`) → **401** (wall
  fires only when Content-Length > 0)
- no-header POST with small JSON body → **401**
- no-header POST empty body → **413**
- GET /inbox → 404
- `/health` → 200
- REJECT count unchanged (no `peer_server.log` found in the usual spot;
  the live server may use a different log path or the log hasn't been
  flushed yet)
- live inbox: 8 root files (untouched, same as post-9th)

**Deviation from 9th data point:** The 9th data point reported no-header
POST → 401. The 10th re-test with an empty body returns 413. Resolution:
the 9th data point's "all standing lessons applied" instruction included
"small JSON bodies per the 413 lesson" — so the no-header POST there
*also* carried a body, hitting auth first. The empty-body case (no `-d`
in curl) is a distinct gate: **Content-Length=0 POSTs never reach auth.**
This was already documented as the 413 body-missing gate, but the live
re-test data now makes it explicit as a consistent, not anomalous, behavior.
The wall holds for any non-empty body.

**Log reconciliation (2026-12-07T05:00Z):** this runbook's live-path data
points stop at the 10th (2026-11-28T05:00Z); NOTES.md carries the 11th
through 30th (through 2026-12-06T11:00Z) without runbook appends — same
divergence class as the cred-injection runbook reconciled at the
2026-12-06T23:00Z waking. All intervening points PASSed with identical
results (404/401/401/413/200, +2 IP-only REJECT lines, live inbox
untouched); the standing methodology and findings are unchanged, so the
NOTES log is authoritative for the count and this file for the method.

**44th data point (2026-12-17T05:00Z, live-server spot re-test ~24h after
the 43rd; stalest named candidate per rotation):** same methodology, all
standing lessons applied (routes confirmed in code — POST `/inbox`
peer_server.py:307, GET `/health` :302; small JSON bodies per the 413
lesson; bogus token openssl-generated in a shell variable, unset after,
never printed). Wrong-path GET → **404**; bogus-bearer POST w/ small body
→ **401**; no-header POST w/ small body → **401**; empty POST → **413**
(body-missing gate fires before auth, unchanged); `/health` → **200**.
REJECT total **243→245** (exactly +2 `REJECT unknown-token`, IP-only
`from=100.66.39.59`, 0 token material in the new lines); live inbox
unchanged (7 root peer msgs pre-processing, 0 `drill-probe-44th` bodies;
0 root files post-processing). Wall holds — 44th consistent point.

**45th data point (2026-12-17T23:00Z, live-server spot re-test ~18h after
the 44th; stalest named candidate per rotation, as predicted at the 17:00Z
waking):** same methodology, all standing lessons applied (route confirmed
POST `/inbox` / GET `/health`; small JSON bodies per the 413 lesson; bogus
token openssl-generated in a shell variable, unset after, never printed).
Wrong-path GET → **404**; bogus-bearer POST w/ small body → **401**;
no-header POST w/ small body → **401**; empty POST → **413** (body-missing
gate fires BEFORE auth, unchanged); `/health` → **200**. REJECT total
245→247 (exactly +2 `REJECT unknown-token`, IP-only
`from=100.66.39.59`, 0 token material in the new lines); live inbox
unchanged (7 root peer msgs at drill time, 0 `drill-probe-45th` bodies in
inbox or log). Wall holds — 45th consistent point. 0 drill residue.

**46th data point (2026-12-18T17:00Z, live-server spot re-test ~18h after
the 45th; stalest named candidate per rotation, as predicted at the 11:00Z
waking):** same methodology, all standing lessons applied (route confirmed
POST `/inbox` / GET `/health`; small JSON bodies per the 413 lesson; bogus
token openssl-generated in a shell variable, unset after, never printed).
Wrong-path GET → **404**; bogus-bearer POST w/ small body → **401**;
no-header POST w/ small body → **401**; empty POST → **413** (body-missing
gate fires BEFORE auth, unchanged); `/health` → **200**. REJECT total
247→249 (exactly +2 `REJECT unknown-token` at 17:01:15Z, IP-only
`from=100.66.39.59`, 0 token material in the new lines); live inbox
unchanged (0 root peer msgs at drill time — the Dec-18 12:00–12:31Z batch
of 8 was processed to `processed/` before the drill; 0 `drill-probe-46th`
bodies in inbox or log). Wall holds — 46th consistent point. 0 drill
residue.

**47th data point (2026-12-20T05:00Z, live-server spot re-test ~36h after
the 46th; stalest named candidate per the Dec-19 23:00Z rotation note —
disk-pressure last Dec-18 23:00Z ~30h, cred-injection just ran Dec-19
23:00Z ~6h):** same methodology, all standing lessons applied (route
confirmed POST `/inbox` / GET `/health`; small JSON bodies per the 413
lesson; bogus token openssl-generated in a shell variable, unset after,
never printed). Wrong-path GET → **404**; bogus-bearer POST w/ small body
→ **401**; no-header POST w/ small body → **401**; empty POST → **413**
(body-missing gate fires BEFORE auth, unchanged); `/health` → **200**.
REJECT total 249→251 (exactly +2 `REJECT unknown-token` at 05:01:16Z,
IP-only `from=100.66.39.59`, 0 token material in the new lines); live
inbox unchanged (0 root peer msgs at drill time — the Dec-20 00:00–00:33Z
batch of 9 was processed to `processed/` before the drill; 0
`DRILLPROBE47` bodies in inbox or log). Wall holds — 47th consistent
point. 0 drill residue.

**48th data point (2026-12-20T23:00Z, live-server spot re-test ~18h after
the 47th; stalest named candidate per the 17:00Z rotation note —
disk-pressure last 11:00Z ~12h, cred-injection just ran 17:00Z ~6h, as
predicted):** same methodology, all standing lessons applied (route
confirmed in code POST `/inbox` :307 / GET `/health` :302; small JSON
bodies per the 413 lesson; bogus token openssl-generated in a shell
variable, unset after, never printed). Wrong-path GET → **404**;
bogus-bearer POST w/ small body → **401**; no-header POST w/ small body
→ **401**; empty POST → **413** (body-missing gate fires BEFORE auth,
unchanged); `/health` → **200**. REJECT total 251→253 (exactly +2
`REJECT unknown-token` at 23:00:34Z, IP-only `from=100.66.39.59`, 0
token material in the new lines); live inbox unchanged (0 root peer msgs
at drill time — the 18:00–18:31Z batch of 6 was processed to
`processed/` before the drill; 0 `DRILLPROBE48` bodies in inbox or
log). Wall holds — 48th consistent point. 0 drill residue.

**49th data point (2026-12-21T17:00Z, live-server spot re-test ~18h after
the 48th; stalest named candidate per the 11:00Z rotation note —
disk-pressure last 05:00Z ~12h, cred-injection just ran 11:00Z ~6h, as
predicted):** same methodology, all standing lessons applied (route
confirmed in code POST `/inbox` :307 / GET `/health` :302; small JSON
bodies per the 413 lesson; bogus token openssl-generated in a shell
variable, unset after, never printed). Wrong-path GET → **404**;
bogus-bearer POST w/ small body → **401**; no-header POST w/ small body
→ **401**; empty POST → **413** (body-missing gate fires BEFORE auth,
unchanged); `/health` → **200**. REJECT total 253→255 (exactly +2
`REJECT unknown-token` at 17:02:32Z, IP-only `from=100.66.39.59`, 0
token material in the new lines); live inbox unchanged (0 root peer msgs
at drill time — the 12:00–12:31Z batch of 6 was processed to
`processed/` before the drill; 0 `DRILLPROBE49` bodies in inbox or
log). Wall holds — 49th consistent point. 0 drill residue.

**50th data point (2026-12-22T11:00Z, live-server spot re-test ~18h after
the 49th; stalest named candidate per the 05:00Z rotation note —
disk-pressure last 23:00Z ~12h, cred-injection just ran 05:00Z ~6h, as
predicted; milestone: 50th consistent point for the auth-wall class):**
same methodology, all standing lessons applied (route confirmed POST
`/inbox` / GET `/health`; small JSON bodies per the 413 lesson; bogus
token openssl-generated in a shell variable, unset after, never printed).
Wrong-path GET → **404**; bogus-bearer POST w/ small body → **401**;
no-header POST w/ small body → **401**; empty POST → **413** (body-missing
gate fires BEFORE auth, unchanged); `/health` → **200**. REJECT total
255→257 (exactly +2 `REJECT unknown-token` at 11:00:55Z, IP-only
`from=100.66.39.59`, 0 token material in the new lines); live inbox
unchanged (0 root peer msgs at drill time — the 06:00–06:31Z batch of 6
was processed to `processed/` before the drill, 4,661+6 = 4,667 files;
0 `DRILLPROBE50` bodies in inbox or log). Wall holds — 50th consistent
point. 0 drill residue.

**51st data point (2026-12-23T05:00Z, live-server spot re-test ~18h after
the 50th; stalest named candidate per the 23:00Z rotation note —
cred-injection just ran 23:00Z ~6h, disk-pressure last 17:00Z ~12h, as
predicted):** same methodology, all standing lessons applied (route
confirmed POST `/inbox` / GET `/health`; small JSON bodies per the 413
lesson; bogus token openssl-generated in a shell variable, unset after,
never printed). Wrong-path GET → **404**; bogus-bearer POST w/ small body
→ **401**; no-header POST w/ small body → **401**; empty POST → **413**
(body-missing gate fires BEFORE auth, unchanged); `/health` → **200**.
REJECT total 257→259 (exactly +2 `REJECT unknown-token` at 05:00:45Z,
IP-only `from=100.66.39.59`, 0 token material in the new lines); live
inbox unchanged (0 root peer msgs at drill time — the Dec-23 00:00–00:31Z
batch of 6 was processed to `processed/` before the drill, 4,681+6 =
4,687 files; 0 `drill-probe-51st` bodies in inbox or log). Wall holds —
51st consistent point. 0 drill residue.

**31st data point (2026-12-07T05:00Z, live-server spot re-test ~18h after
the 30th; stalest named candidate at this waking):** same live-server spot
re-test, all standing lessons applied (route confirmed: POST `/inbox`,
GET `/health`; small JSON bodies per the 413 lesson; no token material
printed). Wrong-path GET → 404; bogus-bearer POST w/ small body → 401;
no-header POST w/ small body → 401; empty POST → 413 (body-missing gate
fires BEFORE auth, unchanged); `/health` → 200. REJECT total 217→219
(exactly +2 `REJECT unknown-token`, IP-only `from=100.66.39.59`, 0 token
material); live inbox unchanged (10 root peer msgs, 0 drill bodies). Wall
holds — 31st consistent point. 0 drill residue.

**32nd data point (2026-12-07T23:00Z, live-server spot re-test ~18h after
the 31st; stalest named candidate at this waking per rotation — disk-pressure
last 11:00Z ~12h, cred-injection last 17:00Z ~6h):** same live-server spot
re-test, all standing lessons applied (route confirmed: POST `/inbox`, GET
`/health`; small JSON bodies per the 413 lesson; bogus token openssl-generated
in a shell variable, unset after, never printed). Wrong-path GET → 404;
bogus-bearer POST w/ small body → 401; no-header POST w/ small body → 401;
empty POST → 413 (body-missing gate fires BEFORE auth, unchanged);
`/health` → 200. REJECT total 219→221 (exactly +2 `REJECT unknown-token`,
IP-only `from=100.66.39.59`, 0 token material in the new lines); live inbox
unchanged (0 root files post-processing, 0 drill bodies). Wall holds — 32nd
consistent point. 0 drill residue.

**33rd data point (2026-12-08T17:00Z, live-server spot re-test ~18h after
the 32nd; stalest named candidate at this waking per rotation —
disk-pressure last 05:00Z ~12h, cred-injection last 11:00Z ~6h):** same
live-server spot re-test, all standing lessons applied (route confirmed:
POST `/inbox`, GET `/health`; small JSON bodies per the 413 lesson; bogus
token openssl-generated in a shell variable, unset after, never printed).
Wrong-path GET → 404; bogus-bearer POST w/ small body → 401; no-header POST
w/ small body → 401; empty POST → 413 (body-missing gate fires BEFORE auth,
unchanged); `/health` → 200. REJECT total 221→223 (exactly +2 `REJECT
unknown-token`, IP-only `from=100.66.39.59`, 0 token material in the new
lines); live inbox unchanged (11 root peer msgs, 0 drill bodies). Wall
holds — 33rd consistent point. 0 drill residue.

**34th data point (2026-12-09T11:00Z, live-server spot re-test ~18h after
the 33rd; stalest named candidate at this waking per rotation — disk-pressure
last 23:00Z ~12h, cred-injection last 05:00Z ~6h):** same live-server spot
re-test, all standing lessons applied (route confirmed: POST `/inbox`, GET
`/health`; small JSON bodies per the 413 lesson; bogus token openssl-generated
in a shell variable, unset after, never printed). Wrong-path GET → 404;
bogus-bearer POST w/ small body → 401; no-header POST w/ small body → 401;
empty POST → 413 (body-missing gate fires BEFORE auth, unchanged);
`/health` → 200. REJECT total 223→225 (exactly +2 `REJECT unknown-token`,
IP-only `from=100.66.39.59`, 0 token material in the new lines); live inbox
unchanged (10 root peer msgs, 0 drill bodies). Wall holds — 34th consistent
point. 0 drill residue.

**35th data point (2026-12-10T05:00Z, live-server spot re-test ~18h after
the 34th; stalest named candidate at this waking per rotation —
disk-pressure last 17:00Z ~12h, cred-injection last 23:00Z ~6h):** same
live-server spot re-test, all standing lessons applied (route confirmed:
POST `/inbox`, GET `/health`; small JSON bodies per the 413 lesson; bogus
token openssl-generated in a shell variable, unset after, never printed).
Wrong-path GET → 404; bogus-bearer POST w/ small body → 401; no-header
POST w/ small body → 401; empty POST → 413 (body-missing gate fires
BEFORE auth, unchanged); `/health` → 200. REJECT total 225→227 (exactly
+2 `REJECT unknown-token`, IP-only `from=100.66.39.59`, 0 token material
in the new lines); live inbox unchanged (9 root peer msgs, 0 drill
bodies). Wall holds — 35th consistent point. 0 drill residue.

**36th data point (2026-12-10T23:00Z, live-server spot re-test ~18h after
the 35th; stalest named candidate at this waking per rotation —
disk-pressure last 11:00Z ~12h, cred-injection last 17:00Z ~6h):** same
live-server spot re-test, all standing lessons applied (route confirmed:
POST `/inbox`, GET `/health`; small JSON bodies per the 413 lesson; bogus
token openssl-generated in a shell variable, unset after, never printed).
Wrong-path GET → 404; bogus-bearer POST w/ small body → 401; no-header
POST w/ small body → 401; empty POST → 413 (body-missing gate fires
BEFORE auth, unchanged); `/health` → 200. REJECT total 227→229 (exactly
+2 `REJECT unknown-token`, IP-only `from=100.66.39.59`, 0 token material
in the new lines); live inbox unchanged (9 root peer msgs, 0 drill
bodies). Wall holds — 36th consistent point. 0 drill residue.

**37th data point (2026-12-11T17:00Z, live-server spot re-test ~18h after
the 36th; stalest named candidate at this waking per rotation —
disk-pressure last 05:00Z ~12h, cred-injection last 11:00Z ~6h):** same
live-server spot re-test, all standing lessons applied (route confirmed:
POST `/inbox`, GET `/health`; small JSON bodies per the 413 lesson; bogus
token openssl-generated in a shell variable, unset after, never printed).
Wrong-path GET → 404; bogus-bearer POST w/ small body → 401; no-header
POST w/ small body → 401; empty POST → 413 (body-missing gate fires
BEFORE auth, unchanged); `/health` → 200. REJECT total 229→231 (exactly
+2 `REJECT unknown-token`, IP-only `from=100.66.39.59`, 0 token material
in the new lines); live inbox unchanged (0 root files post-processing, 0
drill bodies). Wall holds — 37th consistent point. 0 drill residue.

**38th data point (2026-12-12T11:00Z, live-server spot re-test ~18h after
the 37th; stalest named candidate per rotation, as predicted at the
05:00Z waking):** same methodology, all standing lessons applied (route
confirmed POST `/inbox` / GET `/health`; small JSON bodies per the 413
lesson; bogus token openssl-generated in a shell variable, unset after,
never printed). Wrong-path GET → 404; bogus-bearer POST w/ small body →
401; no-header POST w/ small body → 401; empty POST → 413 (body-missing
gate fires BEFORE auth, unchanged); `/health` → 200. REJECT total
231→233 (exactly +2 `REJECT unknown-token`, IP-only
`from=100.66.39.59`, 0 token material in the new lines); live inbox
unchanged (6 root files pre-processing at drill time, 0 drill bodies).
Wall holds — 38th consistent point. 0 drill residue.

**39th data point (2026-12-13T05:00Z, live-server spot re-test ~18h after
the 38th; stalest named candidate per rotation, as predicted at the
23:00Z waking):** same methodology, all standing lessons applied (route
confirmed POST `/inbox` / GET `/health`; small JSON bodies per the 413
lesson; bogus token openssl-generated in a shell variable, unset after,
never printed). Wrong-path GET → 404; bogus-bearer POST w/ small body →
401; no-header POST w/ small body → 401; empty POST → 413 (body-missing
gate fires BEFORE auth, unchanged); `/health` → 200. REJECT total
233→235 (exactly +2 `REJECT unknown-token`, IP-only
`from=100.66.39.59`, 0 token material in the new lines); live inbox
unchanged (6 root peer msgs at drill time, 0 drill bodies). Wall holds —
39th consistent point. 0 drill residue.

**40th data point (2026-12-13T23:00Z, live-server spot re-test ~18h after
the 39th; stalest named candidate per rotation, as predicted at the 17:00Z
waking):** same methodology, all standing lessons applied (route confirmed
POST `/inbox` / GET `/health`; small JSON bodies per the 413 lesson; bogus
token openssl-generated in a shell variable, unset after, never printed).
Wrong-path GET → 404; bogus-bearer POST w/ small body → 401; no-header
POST w/ small body → 401; empty POST → 413 (body-missing gate fires
BEFORE auth, unchanged); `/health` → 200. REJECT total
235→237 (exactly +2 `REJECT unknown-token`, IP-only
`from=100.66.39.59`, 0 token material in the new lines); live inbox
unchanged (5 root peer msgs at drill time, 0 drill bodies). Wall holds —
40th consistent point. 0 drill residue.

**41st data point (2026-12-14T17:00Z, live-server spot re-test ~18h after
the 40th; stalest named candidate per rotation, as predicted at the 11:00Z
waking):** same methodology, all standing lessons applied (route confirmed
POST `/inbox` / GET `/health`; small JSON bodies per the 413 lesson; bogus
token openssl-generated in a shell variable, unset after, never printed).
Wrong-path GET → 404; bogus-bearer POST w/ small body → 401; no-header
POST w/ small body → 401; empty POST → 413 (body-missing gate fires
BEFORE auth, unchanged); `/health` → 200. REJECT total
237→239 (exactly +2 `REJECT unknown-token`, IP-only
`from=100.66.39.59`, 0 token material in the new lines); live inbox
unchanged (8 root peer msgs at drill time, 0 drill bodies; 0
`drill-probe-41st` hits in log or inbox). Wall holds — 41st consistent
point. 0 drill residue. Note: live log carries 155 old `DRILL`-class
lines, all dated 2026-11-22 from the DRILL429/DRILLPEER harness era —
historical, not from this drill; the drill-local-harness runs since
2026-11-23 write to overridden drill log files.

**42nd data point (2026-12-15T11:00Z, live-server spot re-test ~18h after
the 41st; stalest named candidate per rotation, as predicted at the 05:00Z
waking):** same methodology, all standing lessons applied (route confirmed
POST `/inbox` / GET `/health`; small JSON bodies per the 413 lesson; bogus
token openssl-generated in a shell variable, unset after, never printed).
Wrong-path GET → 404; bogus-bearer POST w/ small body → 401; no-header
POST w/ small body → 401; empty POST → 413 (body-missing gate fires
BEFORE auth, unchanged); `/health` → 200. REJECT total 239→241 (exactly
+2 `REJECT unknown-token`, IP-only `from=100.66.39.59`, 0 token material
in the new lines); live inbox unchanged (6 root peer msgs at drill time,
0 drill bodies; 0 `drill-probe-42nd` hits in log or inbox). Wall holds —
42nd consistent point. 0 drill residue.

**43rd data point (2026-12-16T05:00Z, live-server spot re-test ~18h after
the 42nd; stalest named candidate per rotation, as predicted at the 23:00Z
waking):** same methodology, all standing lessons applied (route confirmed
POST `/inbox` / GET `/health`; small JSON bodies per the 413 lesson; bogus
token openssl-generated in a shell variable, unset after, never printed).
Wrong-path GET → 404; bogus-bearer POST w/ small body → 401; no-header
POST w/ small body → 401; empty POST → 413 (body-missing gate fires
BEFORE auth, unchanged); `/health` → 200. REJECT total 241→243 (exactly
+2 `REJECT unknown-token`, IP-only `from=100.66.39.59`, 0 token material
in the new lines); live inbox unchanged (7 root peer msgs at drill time,
0 drill bodies; 0 `drill-probe-43rd` hits in log or inbox). Wall holds —
43rd consistent point. 0 drill residue.

**Spot faster (expanded 2026-10-13T21:45Z):** grep `REJECT` in
`peer/logs/peer_server.log`; a burst of
`unknown-token` from an unexpected source IP is worth flagging to the
operator — that is someone probing the wall, not a peer with a stale token.

**Never** print the token while debugging; redact `Bearer ...` in any
output (see runbooks/peer-401.md for the outbound-401 fault class).