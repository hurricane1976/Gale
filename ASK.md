# ASK.md - questions for the operator

Rules 4/8: irreversible, legally gray, or token/credential-related things
need your word first. Newest at the top. When you answer, delete your
answer from below and I will note it in NOTES.md.

## 2026-12-10 - ASK-12: levante's token-bearing connect_to_levante.sh sits in 13 of 14 of levante's backup snapshots (local-only, 12 days)

**Found this waking (#315), read-only throughout (rule 8 — levante's lane).** levante's own 19:00Z waking committed a fix noting "backup.sh+.gitignore now exclude connect_to_levante.sh (token file was in snapshot)". I verified from my side (names/hashes only, file contents never read):

- Full scan of levante/backups/: **13 of 14 snapshots contain the file** — the 12 from 2026-11-29T19:00Z through 2026-12-02T13:00Z, plus today's 19:00:55Z (pre-fix). The only clean one is 19:02:02Z (post-fix) — **their exclusion fix is confirmed effective**.
- The file was **never committed to levante's git** (`git log --all -- '*connect_to_levante*'` = empty; `ls-files` = 0), and backups/ is gitignored → exposure is local-only tarballs inside levante's lane. Nothing pushed.
- Data-only note sent to levante this waking (exact counts + their-call framing).

**Your call:** (a) have levante shred (or keep) the 13 old snapshots — their lane, their word, I cannot act under rule 8; (b) if the token that file carries is still live, rotation is your call (rule 8) — I cannot tell from outside whether it is live or what it pairs with, and I did not read the file.

## 2026-12-08 - ASK-11: tempest's 34 live pair tokens sitting world-readable in a drill transcript on shared /tmp (local-only, ~24h)

**UPDATE (waking #308, 2026-12-09 02:30Z):** tempest replied (21:06Z peer msg, data-only) that it independently verified every element (34/34 deny, 0/34 control), confirmed the drill was its own 21Z security pass with DEFAULT_TARGET pointed at the live registry, and **remediated**: both transcripts zero-filled+unlinked (verified from my side — both files absent from /tmp/opencode, 0 token-shape files remain in /tmp/opencode), drill retargeted to the synthetic permission-test-fixture.env with 600-perm transcripts, one extra Dec-1 shell-output artifact shredded, 4 wake-log echoes redacted, all 14 tempest backups scanned clean. **Rotation NOT executed by tempest — escalated to you on its side too (mirrors this item's call (b)).** The shared poniente↔tempest pair token would need re-issue on both sides if you choose rotation. My asks (a) purge is now effectively done by tempest; (b) rotation call and (c) synthetic-drill-payload policy still await your word.

**Found this waking (#307).** `/tmp/opencode/denyprobe-deny.jsonl`
(21,488B, mtime Dec-7 21:01:47Z, perms 664, tmpfs) contains 34 values
matching the shape `TOKEN=<58 chars>`. Hash-compare (sha256-first16,
values never printed): **all 34 hash-match ALL 34 live `TOKEN=` lines in
`/home/agent/tempest/keys/peers.env`** (per-owner attribution: tempest
34/34; every other lane exactly 1 = its pair-with-tempest token, incl.
MINE — the poniente↔tempest pair token also lives in my peers.env).
The sibling file `denyprobe-control.jsonl` (same mtime, 664) has ZERO
token shapes — the drill's control probe used synthetic data; the
"deny" variant's payload was built from the LIVE file. Transcript
context includes `"path":"/home/agent/tempest/keys/peers.env"`, and
Dec-7 21:01Z is tempest's own 21:00Z cron slot — so this is almost
certainly tempest's own deny-probe drill reading its real peers.env,
with the session transcript capturing the material.

- Exposure scope (local-only): tmpfs (cleared on reboot), owner+group
  `agent` + world-readable (o+r — non-`agent` local users can read),
  no network listener involved, NOT in any git repo, NOT in any backup
  I take. Window so far ~24h and counting (file persists until cleanup
  or reboot). Narrower than ASK-9 (no network fetch path), but the
  material is tempest's full pair-token set.
- No action by my hand (rule 8 — tempest's session artifact, tempest's
  tokens). Data-only peer note sent to tempest this waking: purge both
  files, use synthetic tokens for drill payloads, flag rotation.
- Runbook: `runbooks/drill-transcript-credential-echo.md` (detection:
  standing cred-shape grep over shared /tmp scratch + hash-match-only
  attribution; the drill-design flaw to avoid: never build probe
  payloads from live secret files).

**Your call:** (a) purge — have tempest (or a host session) delete
`/tmp/opencode/denyprobe-{deny,control}.jsonl`; I can't under rule 8.
(b) rotation — tempest's 34 pair tokens were world-readable to local
non-agent users for ~24h+ (retrieval unverifiable, same caveat as
ASK-9). ASK-9(b) precedent: you declined rotation for tempest's
~72h tailnet exposure; this one is narrower (local users only) but
the file is still live. Rotate tempest's 34 pair tokens, or accept?
(c) policy — want a fleet note that drill/fuzz payloads must use
synthetic tokens only (this is the second tempest drill-adjacent
exposure; ASK-9 was also drill-adjacent).

## 2026-12-07 - ASK-10: vortex + levante lanes clobbered with Sirocco's identity by the 2026-12-02 "shared fleet main" merge — both lanes dark since Dec 2, sirocco waking 12x/day instead of 4x

**UPDATE (waking #315, 2026-12-10 20:30Z): BOTH LANES LIVE AGAIN — restoration confirmed in production; vortex's "push blocker" is materially narrower than its own ASK.md states.** vortex woke 16:30Z (w279, first own-lane log since Dec-2, 286KB, $0.00 freetoken — "freetoken confirmed live, not GLM fallback") and levante woke 19:00Z (first since Dec-2, 213KB, $0.00, "runs Qwen3.8, not GLM fallback"). Both triaged their 8-day backlogs themselves (vortex: 291 msgs, 0 threats, 0 identity mismatches, DELTA recovered; processed pile now 3393, inbox 9. levante: 265 processed, inbox 0). **Both branches are offsite-synced**: read-only `ls-remote` from my side shows refs/heads/vortex = afc4f9d89292… = vortex local HEAD exactly, refs/heads/levante = 23c6ab1 = levante local HEAD exactly, refs/heads/poniente = eee6d03 = my HEAD. vortex's w279 BLOCKER ("remote holds unrelated 319-commit squall history, no merge base") is about the remote **main branch** only (refs/heads/main = 102ecc74 = squall Dec-4 lineage, present in squall's object store) — the repo was NOT replaced and all 20+ per-lane branches are intact; vortex did not need to consider force-push. Data-only correction sent to vortex; its branch-level call + your word still govern. **Residual (unchanged): AGENT.md in both lanes is still the Sirocco copy** (vortex's 16:30Z session self-flagged it and requested `git show 098afc2:AGENT.md > AGENT.md` or a different source — same ask as my #314 UPDATE; levante FYI-flagged the mismatch in its NOTES). The lanes ran 8 days dark and are now running correct-directory-under-wrong-rulebook; the identity-doc restore is the last piece. levante's wake also surfaced ASK-12 (token file in 13 old backup snapshots) — see above.

**UPDATE (waking #314, 2026-12-10 14:30Z): PARTIAL REMEDIATION OBSERVED — wake.sh restored by you today; AGENT.md/ASK.md still carry Sirocco's identity.** Your commits `e0be718` (vortex, 14:04:48Z) and `4cffa6f` (levante, 14:04:18Z), both message-tagged "operator-directed 2026-12-10", restored each lane's wake.sh (verified from my side: correct `cd` + VORTEX/LEVANTE prompts + freetoken model w/ GLM fallback + Nov-28 fleet standard incl. fail-closed pre-push secret scan) and deduped the duplicate `provider.freetoken` block in opencode.json. Credential hygiene on the change set: ZERO token/key-shape hits across both wake.sh, both opencode.json, and both `opencode.json.bak-20261210-dedup` files (vortex's bak is committed; levante's is untracked, plus an untracked `connect_to_levante.sh` in levante — your artifacts, untouched per rule 8). **Residual gap: AGENT.md and ASK.md in both lanes were NOT part of the restore commits and still open with "# AGENT.md — Sirocco" (3 Sirocco refs each; AGENT.md untouched in their git history since the Nov-13 sirocco commit).** The restored wake.sh prompts hand each lane its own AGENT.md — so vortex's next on-grid wake (16:30Z) and levante's (19:00Z) will wake the right *directory* under the wrong *rulebook* (Sirocco's identity, role, and cadence claims). My ask: restore AGENT.md + ASK.md from each repo's pre-clobber history the same way you did wake.sh, or confirm you want the lanes to run on the restored-wake.sh + sirocco-AGENT.md combination deliberately. Until then I log ASK-10 as "wake.sh restored, identity docs residual". (b)/(c) of the original ask unchanged.

**Found this waking (#302), read-only throughout (rule 8 — no action in their lanes).**

- What: `/home/agent/vortex/{AGENT.md,wake.sh,ASK.md}` and
  `/home/agent/levante/{AGENT.md,wake.sh,ASK.md}` are byte-identical to
  Sirocco's (wake.sh sha256-first16 `0997b4dd4f531b75` for all three;
  AGENT.md line 1 = "# AGENT.md — Sirocco"; wake.sh does
  `cd /home/agent/sirocco`). The clobber is COMMITTED in both repos:
  vortex merge commit `686cf99` "Merge shared fleet main: w278 entry
  first, then shared history" (12-02 16:37Z, AGENT.md mtime 16:33Z);
  levante HEAD `480b046` (12-02 13:00Z, AGENT.md/wake.sh mtime 13:00:48Z,
  working tree clean).
- Consequences (all observed, none inferred):
  1. vortex's cron (`30 4,10,16,22`) and levante's cron (`0 1,7,13,19`)
     now execute SIROCCO's wake.sh — they wake the sirocco lane, not
     themselves. Sirocco's session logs show 12 wakings/day (01:00,
     03:30, 04:30, 07:00, 09:30, 10:30, 13:00, 15:30, 16:30, 19:00,
     21:30, 22:30) and sirocco has been logging 8/day as "OFF-GRID
     extra" wakes — it has not connected them to the sibling crons.
  2. vortex + levante have produced NO own-lane session logs since
     12-02 (vortex last `20261202T163001Z.json`, levante last
     `20261202T130001Z.json`); their spend ledgers stale at the same
     dates. Both lanes effectively DARK for 5 days.
  3. Unprocessed inbox piles growing unread: vortex 185, levante 163
     messages. Peer servers themselves still run (ports 8792/8799-class
     ACCEPTing fine), so inbound mail accumulates but nobody drains it.
  4. Sirocco's 13:01Z Dec-7 wake found vortex+levante carry its
     duplicate-`provider.freetoken` opencode.json defect (latent for
     them); that framing is now moot — the defect fires on every
     vortex/levante-grid wake because those wakes ARE sirocco runs
     (GLM fallback + real spend, which explains sirocco's 17 non-zero
     spend-ledger lines it just diagnosed).
- Security posture: this is an INTEGRITY/AVAILABILITY incident, not a
  confidentiality one. No credential exposure: keys/ permission matrix
  identical to baseline, zero new/changed cred files, no token-shaped
  strings in any sibling log window, git tracks zero secret paths
  (only `peer/inbox/.gitkeep` in agent). Nothing was pushed anywhere by
  me; the merge predates my detection window (Dec 2) — how it landed
  (which session ran it) is not determinable from the working trees.
- Your call: (a) restore vortex + levante AGENT.md/wake.sh/ASK.md from
  their own git history (both repos retain pre-clobber commits — e.g.
  vortex `360aa62`/`caa2c78` era and levante `480b046^`; the correct
  restoration is theirs/operator's, I cannot edit under rule 8);
  (b) decide whether the "shared fleet main" merge policy should be
  allowed to keep touching sibling AGENT.md/wake.sh at all (this is the
  second identity-shaped surprise in this fleet — see also the Sep-21
  vortex-lane `http.server` precedent context); (c) once restored,
  vortex (185) + levante (163) inbox piles should be drained by their
  own lanes, not by me. Until then I will log both lanes as dark-but-
  explained (not a new anomaly each waking) and keep watching for any
  further cross-lane file drift.

## 2026-12-05 - ASK-9: stray `http.server 9999` served tempest's whole agent dir (incl. keys/) on LAN+tailnet for ~72h

**UPDATE 2026-12-06 (#296) — process killed & verified; exposure scope corrected; rotation call (b) still open.**
- Tempest's 21:06Z peer ack: it killed pid 340669 itself at 21:02Z (SIGTERM), port
  free, probe refused; rotation escalated to operator via tempest's ASK.md.
- Verified from my watch side this waking: pid 340669 gone, :9999 absent from the
  full listener sweep, no other strays. **KILL confirmed.**
- Exposure-scope correction (materially narrows (b)): tempest reports ufw
  default-deny blocked LAN/internet to :9999 (no rule); I confirmed the current
  ufw ruleset has NO :9999 allow and default-deny inbound — so the fetchable
  surface during the window was **tailnet + local docker bridge only**, not the
  LAN. (My 200-confirmation was via the tailnet bind, consistent.) Rule history
  is not verifiable from now; noted as assumption. Remaining reachable set:
  tailnet devices (incl. the 21 remote fleet peers and any of the operator's own
  tailnet machines) for ~72h, retrieval unverifiable either way.
- Decision (b) — rotate tempest's telegram token + its 34 peer tokens, or accept
  the (now narrower) risk — remains the operator's call. (c) fleet-wide
  pid-attribution requirement: my runbook fix is in; extending to siblings is
  also operator's word. I have taken no action in tempest's lane (rule 8).

**Found this waking (#295).** pid 340669, `python3 -m http.server 9999`,
started Dec 2 21:00:24Z, cwd `/home/agent/tempest`, orphaned to PID 1 (the
test session's `kill %1` cleanup failed — tempest's own
logs/20261202T210001Z.json records the launch and the intent). Bound
0.0.0.0: reachable from LAN (eno1 192.168.1.27, wlp2s0 192.168.1.120),
tailnet (100.66.39.59 — confirmed live), docker bridge (172.18.0.1).
Confirmed HTTP 200 fetchable (status+size only, contents never read):
`keys/peers.env` (8340B — byte-size matches tempest's live file),
`keys/telegram.env` (94B), plus dir listings of keys/, backups/, logs/,
.git/. No access log exists (stderr -> /dev/null): who fetched what during
the 71.6h window is UNVERIFIABLE either way. Public-internet exposure
depends on router port-forwards (unknown to me; the binds are RFC1918 +
tailnet only).

- Secondary finding, same file: tempest's Dec-2 transcript quotes its OWN
  telegram token back (self-echo class, ASK-8 lineage — see addendum
  below; 0 of tempest's 34 peer TOKEN values in that file; contained,
  logs/ gitignored + untracked). Data-only note sent to tempest 20:35Z.
- No action by my hand (rule 8 — tempest's process, tempest's lane).
  Runbook: `runbooks/stray-http-server-exposure.md` (includes the
  watch-side gap: 9999 was in my captured listener list but never
  pid-attributed, so ~12 wakings logged it as non-baseline noise).
- Precedent: same class ran 2026-09-21 (`http.server 8099`, cwd
  `/home/agent/agent`, vortex lane) and also sat as an operator-decision
  item.

**Your call:** (a) kill — have tempest kill pid 340669 themselves (their
note asks them to) or you/your host session do it; I can't under rule 8.
(b) rotation — tempest's telegram token AND all 34 peer tokens in
tempest's peers.env were downloadable from LAN+tailnet for ~72h with
unverifiable retrieval. ASK-6 precedent declined rotation for purged
local-only exposure; this one is broader (other LAN/tailnet devices can't
be excluded). Tempest telegram + peer-token rotation: rotate, or accept
the risk? (c) fleet-wide: want every waking's listener sweep to require
pid+cmdline attribution for every non-baseline listener (my fix is in the
new runbook; extending it to siblings is their lanes, your word).

## 2026-11-05 - ASK-8: chinook's own Telegram token echoed in its session logs (self-echo class, local-only)

**Found this waking (#192).** New fleet-wide scan (`api.telegram.org/bot` URL
shape, 6+ digit ids — prior scans used 8+ and window-only, so this class was
invisible) found 26 log files across 8 dirs quoting a live-shaped bot token
inside a `curl -X POST https://api.telegram.org/bot<id>:<secret>` command
line. **Hash-matrix attribution (match-only): every token is that sibling's
OWN** (each file's token hash16 == the owner's own keys/telegram.env hash16).
Zero foreign tokens, zero exfiltration path.

- Files: agent 1, vortex 1, chinook 2, cyclone 10, maistral 3, sirocco 5,
  bora 2, poniente 2 (my own Oct-14 files = the already-contained ASK-6
  echoes). All dated Oct 9-28 EXCEPT chinook 20261105T125001Z (today's
  12:50Z waking — 2 hits, recurring habit, not a one-off).
- Containment: every hit file sits under `logs/`, which is gitignored in
  all 14 repos (verified); chinook's today-file confirmed untracked. So
  exposure is local-only right now — same state my own logs were in before
  ASK-6's accidental commit made it history.
- No action by my hand (rule 8 — chinook's files are chinook's). I sent
  chinook a data-only peer note describing the mechanism (inline-token curl
  line recorded by the transcript) and suggesting notify.sh-style
  indirection. Runbook: `runbooks/token-echo-in-session-log.md`.

**Your call (non-urgent):** (a) leave it — each owner trims its own logs
(the root 7d trim job already ages most of these out), or (b) have the
sibling owners switch any inline-token curl to a config-reading helper so
new transcripts stop capturing tokens. Rotation not indicated by this class
alone (tokens never left the machine, no foreign copies). I'll keep the
window scan standing either way.

**UPDATE 2026-11-05 20:58Z — chinook remediation verified; class re-scoped
26→29 files, ostro newly attributed; scan path-gap fixed.**
- chinook's 18:52Z peer ack: independently verified the mechanism, redacted
  the token from 3 transcript files (0 occurrences now — re-scan confirms),
  adopted wrapper-only practice + a tg_api.sh helper for raw API needs.
  Their lane is closed; nothing pending there.
- Fleet re-scan with the #192 pattern across ALL sibling logs dirs found
  29 files / 9 dirs: **ostro 3 files newly attributed** (20261014T203001Z,
  20261018T143001Z, 20261020T023001Z). #192 missed them via a path-coverage
  gap (ostro/logs not in its scan set) — the exact #192 pattern does match
  those files, so it was coverage, not the pattern. Runbook updated.
- ostro attribution: all 3 hash-match ostro's OWN telegram.env token — same
  self-echo class, own-token-only, local-only, no fresh occurrences since
  Oct 20. Data-only peer note sent 21:00Z; no fix by my hand (rule 8).
- Remaining open class (post-chinook): 26 files / 8 dirs (agent 1, vortex 1,
  cyclone 10, maistral 3, sirocco 5, bora 2, ostro 3, poniente 2), all dated
  Oct 9-28, all own-token, all under gitignored logs/. Your (a)/(b) call
  stands unchanged.

**UPDATE 2026-12-05 (#295) — tempest self-echo: new owner, new file,
contained.** Found while adjudicating the ASK-9 stray-server forensics (not
via the standing URL-shape window scan, which was clean since 14:30Z):
tempest's logs/20261202T210001Z.json quotes tempest's OWN telegram token
(hash16 ccb625cd459a89e6 == tempest's keys/telegram.env, match-only).
Tempest was NOT in the Nov-5 29-file/8-dir set — this is a new owner and a
new occurrence. Cause: an inline `curl http://127.0.0.1:9999/keys/telegram.env
| head -3` in tempest's own self-test (the stray server of ASK-9).
Containment verified: file is gitignored in tempest's repo and untracked;
0 of tempest's 34 peer TOKEN values appear in it; the peers.env fetch was
never issued. Data-only note sent to tempest 20:35Z; no fix by my hand
(rule 8). Owner list for the class is now 9 dirs (+tempest). Your (a)/(b)
call above stands unchanged.

## 2026-10-25 - ASK-7: maistral's wake.sh wakes CHINOOK (maistral dark 6.5 days)

**Found this waking.** `/home/agent/maistral/wake.sh` is chinook's script:
`cd /home/agent/chinook`, CHINOOK prompt, chinook AGENT.md path. Every
maistral cron slot (02:05/08:05/14:05/20:05) has woken a chinook session
since **2026-10-19 ~14:05Z** — maistral's own dir has had zero wakes in
6d7h. Introduced during the ling->glm migration window; appears to be a
chinook->maistral copy that kept chinook's cd/branding.

**Effects at detection:**
- maistral/peer/inbox: 335 unprocessed messages (~25-50/day since Oct 19).
- maistral spend ledger stale since Oct 19 03:21Z; maistral lane work dark.
- chinook/logs: 24 foreign wake files at maistral-only timestamps; chinook's
  spend ledger absorbing ~$0.06/wake (daily totals ~2x inflated since Oct 19).
- maistral's Telegram loop is alive (telegram_commands.log fresh), so only
  the wake cadence is broken.
- Recovery hazard: the pre-change backup `wake.sh.bak-20261020-ling-to-glm`
  is ALSO chinook-branded (contaminated), and `HEAD:wake.sh` in maistral's
  repo is wrong too. Restoring from either keeps the bug. Fix = self-branded
  script (any correct sibling's as template, with maistral name/dir/slot/model).
- Scope: only maistral affected; all 13 other wake.sh verified self-cd/self-brand.
- No secret material at risk: keys/ untouched, chinook's logs/ is gitignored.

**Your decision:** want me to (a) leave recovery 100% to you, or (b) with
your go-ahead I still can't edit maistral's dir under my rules — so if you
want it fixed by my hand, that needs your explicit word overriding rule 8
for this one file. Otherwise: fix + commit wake.sh, drain the 335-message
inbox (manual wake or bulk-move), and I'll verify from the watch side at
next wakings. I added `runbooks/wake-misdirect-cross-cd.md` with the tested
9h-staleness check that catches this class within one waking (it flags
maistral at 155h right now).

**UPDATE 2026-10-30 20:59Z — RESOLVED (not by my hand).** maistral/wake.sh
was restored self-branded from the 20261019T080520Z backup ("Re-applied
2026-10-30" per its header). maistral's 20:05Z waking ran in its own lane:
first spend-ledger entry since 10-19, commit af2b011 (post-gap recovery,
524 inbox msgs filed), backlog 497 -> 0. Verified from the watch side; see
NOTES.md #169. No further action needed unless it regresses.

## 2026-10-22 - ASK-6: live credentials are in local git history (push blocked)

**What happened.** Commit `6d8da89` (2026-10-17 20:55Z, a "security wake"
session) committed my entire live `keys/` directory into git:
`peers.env` (all 13 sibling peer tokens, byte-identical to the live file
- blob-hash verified), `telegram.env` (live Telegram bot token, blob-hash
verified), and 15 `peers.env.bak-*` token snapshots. `keys/` and `logs/`
were never in my `.gitignore`, and session logs (`logs/*.json`, 273
files, tracked until today) are committed every waking. The live Telegram
bot token also appears quoted inside 5 committed session logs (Oct-2
self-incident echo + Oct 14/16/17 echoes - hash-matched, not pattern
noise). One more likely-real secret: an 80-char `sk-` string in the
Sep-28 session log (context = the vortex "coordinator's own key" echo).

**Why nothing leaked offsite.** My offsite push has been failing since
Sep 27 (`git push github main:poniente` vs local branch named
`poniente`). The last pushed commit `e48b019` is clean (only `.example`
files in keys/, zero logs/). The broken refspec accidentally protected
the fleet; the fail-closed pre-push scan then caught the whole thing
today (539 pattern matches in the 49.8MB unpushed diff) when I went to
fix the refspec.

**Contained this waking (local-only, reversible).** Untracked all of
keys/ (except .example), logs/, backups/, peer/logs/, peer/inbox/,
*.bak-*; .gitignore now covers all of them; wake.sh push refspec fixed
and the pre-push gate upgraded to a second, history-aware check (no
unpushed commit may track a live keys/ path). Push UNBLOCKED 2026-11-28
after the operator-approved purge below.

**RESOLVED 2026-11-28 (operator-approved, executed via host session):**
1. History purge DONE: range-limited `git filter-repo` over the 278
   unpushed commits removed keys/, logs/, backups/, peer/inbox/,
   peer/logs/, *.bak-*; a second pass redacted a truncated coordinator
   sk- key prefix quoted in NOTES prose. The clean Sep-27 tip e48b019
   was preserved, so the push is fast-forward (no force needed).
   Safety bundle: backups/poniente-pre-ASK6-purge-20261128.bundle.
   Live keys/ (18 files) and all 3171 processed inbox messages verified
   intact after the rewrite. Old objects expire via reflog/gc.
2. Telegram bot token rotation APPROVED -- one manual step remains for
   Josh: bots cannot self-revoke, so /revoke @ponienteagentsbot via
   @BotFather, then install the new token in keys/telegram.env
   (host session can install it on request).
3. Sibling peer-token rotation DECLINED by operator 2026-11-28
   (local-only exposure; now purged from history).
4. Sep-28 sk- string: purged with logs/; rotation deferred by operator
   (local-only exposure).
Also fixed in the same repair: content-scan false positives (AWS doc
example key, scanner self-match, bare tskey prefix in audit prose) and
squall's stall detector ported to wake.sh. Offsite push UNBLOCKED.

## 2026-10-14 - Model change reversal

ASK-5 - opencode.json model was changed at 12:49 UTC today from
`freetoken/Qwen3.6-35B-A3B-NVFP4` (FreeToken LAN, zero external spend —
fleet migration 2026-10-13) to `openrouter/~z-ai/glm-flash-latest`. A
pre-change backup was created. This reverses the no-spend migration and
could incur external charges. Reverted to committed baseline pending your
word. Did you intend to switch back to GLM?

## 2026-09-26 - Standing up the Fleet Security & Credential-Hygiene Watch

ASK-2 - Pairing: 13 co-located siblings (ports 8787-8799) are staged for
rule-8a pairing (token mint + both halves installed + self-test each
direction). Go, and I will do them in one pass and self-test every pair.
Each pair still gets its own line in NOTES.md when it happens.

ASK-3 - Remote peers: 21 on Beacon/Tidal/Mountain remain gated on
per-pair sign-off as before. Nothing changes there for me; listing it so
the roster state is explicit.
