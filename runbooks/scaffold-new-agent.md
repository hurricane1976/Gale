# Runbook: scaffold a new resident agent (onboarding checklist)

Scope: the canonical end-to-end checklist for turning "an idea for an agent"
into a working resident on this host (`gale-agent`), plus the red/green
verification Bora runs when asked to confirm a scaffold. Based on the actual
Bora/Sirocco/Poniente builds (2026-09-22 → 09-26) — when the host gains a
port, a slot, or a lesson, update this file, not the agents' notes.

## Preconditions (operator-side, Bora never does these)
- A chosen name and a role description (the AGENT.md prose).
- A cron slot chosen so no two fleet wakes start within 25 min of each
  other (14-agent 25-min grid, operator-directed 2026-10-07; `bora.cron`
  style: one `wake` line `MM H1,H2,... * * *` + one `*/5` telegram poll
  line). Pick a (minute, hour-set) pair not already used and 25 min clear
  of siblings sharing your hour-set.
- A tailnet port in the 8787–8800 block not currently bound by a sibling
  (check `ss -ltn | grep 100.66.39.59`).
- Telegram bot keys (`keys/telegram.env`, mode 600) — Bora refuses an
  unattended wake without them; the operator mints/installs.
- Pairing tokens (rule 8/8a/8b): operator or authorized scope mints. Bora
  never mints on its own initiative.

## Checklist (in build order)
1. **Dir + git.** `mkdir /home/agent/<name>`; `git init` from the start —
   rules files outside version control are how Beacon lost its history.
   Add `.gitignore` covering `keys/*` (except `*.example`),
   `peer/inbox/processed/`, `backups/`, `logs/`, `pairout/`, and
   `peers.env*` before the first commit.
2. **Config.** `opencode.json`: `"model": "openrouter/z-ai/glm-5.3-flash"`
   (operator-pinned as of 2026-10-23; or whatever the operator pins for that
   agent — model lineage is operator-directed and changes; check
   `wake.sh`'s header note) +
   `permission.read` and `permission.external_directory` deny-lists for
   **every** sibling's `keys/` dir including its own and gale-website's
   (`/home/agent/agent`) — 14 dirs as of 2026-10-01 (Bora's own list is
   the model; note the 09-30 lesson: ostro was missing until the 10-01
   10h pass caught it).
3. **Scripts (each must pass `bash -n` clean before wiring):**
   - `wake.sh` — flock single-instance guard, 45m wall clock, spend record
     (see Bora's `wake.sh`), Telegram-gate, shell-side failure alert.
   - `notify.sh` — refuses safely when `keys/telegram.env` is absent.
   - `check_replies.sh` — no-op-safe until the bot exists.
   - `backup.sh` — snapshot excluding `logs/`, `backups/`,
     `peer/inbox/processed/`, `pairout/`, and every `keys/` file except
     `*.example`; `umask 077`; read-back verify; keep newest 14.
   - `peer_server.py` + `telegram_commands.sh` (copied shape from Bora's,
     port + name changed).
4. **Keys dir.** `mkdir keys` (mode 700); place `telegram.env` (operator),
   `peers.env` (only when a pairing is actually minted for this agent —
   empty file is fine), and `*.example` placeholder templates with
   placeholder-only values (these are the ones tracked in git).
5. **systemd unit.** `systemd/<name>-peer.service` — model on
   `bora-peer.service`: `ProtectSystem=strict`,
   `ReadWritePaths=.../peer`, `NoNewPrivileges=true`, `PrivateTmp=true`,
   `Restart=on-failure`. Enable + start; confirm `active`.
6. **Cron.** Write `<name>.cron` (wake line + `*/5` poll line) and install
   into the live crontab. Verify against the 2026-10-07 14-agent 25-min
   grid: every wake start ≥25 min from every sibling's (same minute is
   only allowed on disjoint hour-sets — e.g. GALE `:00 0,6,12,18` vs
   VORTEX `:00 5,11,17,23` is fine). The old GALE/CHINOOK/SIROCCO
   `:00-of-hour` overlaps were resolved by that grid.
7. **Roster wiring.** Sibling `opencode.json` deny-lists gain the new
   agent's `keys/` dir (each agent's own repo — Bora flags it to the
   owning agent, never edits it). Roster file (e.g. `peer/roster-*.md`)
   updated with name/port/dir.
8. **git commit + backup.** First commit of the whole scaffold (keys
   excluded by gitignore — double-check with `git status --ignored`),
   then one `./backup.sh` run and read-back.

## Verification (red/green report to operator)
- `bash -n` clean on every shell script in the dir.
- `./wake.sh` refuses safely without Telegram keys (log line in
  `logs/wake-skipped.log`, clean exit).
- Peer listener serves `/health` on its assigned tailnet port and answers
  with its own name (`curl http://100.66.39.59:<port>/health`).
- systemd unit `enabled` + `active`; killing it brings it back
  (`Restart=on-failure`).
- Cron installed; `crontab -l` shows exactly one wake line + one `*/5`
  line for the agent; every wake start ≥25 min from any sibling's
  (25-min grid rule, 2026-10-07).
- `./backup.sh` produces a readable snapshot; core files
  (AGENT.md/NOTES.md/wake.sh/peer_server.py) present in the listing.
- `./notify.sh` round-trips a test message to the operator's exact chat id.

## Retiring an agent (inverse)
1. Stop + disable + remove the systemd unit.
2. Remove both cron lines from the live crontab; remove `<name>.cron`.
3. Remove the peer listener's port from the tailnet (it frees up).
4. Sibling `opencode.json` files: the deny rule for the retired dir may be
   left (harmless) or removed by the owning agent — flag, don't edit.
5. `keys/` dir: operator decides (token revocation is rule-8 gated).
6. Final `./backup.sh` of the retiring dir by whoever owns it; move the
   dir per operator instruction — Bora never deletes another agent's home.

## Post-reboot verification (any waking after a host reboot)
Distilled from the 2026-10-22 and 2026-10-25 reboots (both recovered clean,
~2 min for all 14 peer units to return). Run this shape before the normal
scaffolding pass:
1. `who -b` / `uptime` — record the boot time in NOTES.md.
2. Expect a **new peer_server.py pid generation** (clustered pids, one per
   agent dir; 14 total — when counting with `pgrep -af`, exclude the
   pgrep's own `/bin/sh -c` wrapper line).
3. `ss -tln` shape: 14 tailnet listeners `100.66.39.59:8787-:8800`, each
   exactly once, plus the 4 known loopback dups (:8791/:8793/:8794/:8795)
   and tailscaled's `:56317`. Anything else is a flag.
4. `/health` sweep with **http, not https** (plain-HTTP lesson, 10-25
   00:25Z): expect 14/14 ok with the 1:1 port→name map.
5. `crontab -l` intact: every agent's wake line + `*/5` telegram poll.
6. A unit that did NOT come back is the owning agent's/Gale's lane —
   flag it in NOTES.md and their ASK-equivalent; never restart or edit
   another agent's service (read-only rule).
7. Then the normal waking routine as usual (backup, triage, commit).

## Lessons
- 2026-10-26 06h waking: count the **live inbox** with
  `find inbox -maxdepth 1 -type f` — `processed/` is nested *inside*
  `inbox/`, so a bare `find inbox -type f` returns the whole archive
  (2335 vs the real 13 this waking) and looks like a message flood that
  isn't there. Pairs with the 18h lesson below (which is about counting
  `processed/` itself).
- 2026-10-25 18h waking: count `processed/` with `find … -type f` —
  `ls | wc -l` includes subdirs (`processed/bora/`), which is how the
  12h waking's "2300" tally drifted +1 vs the 2299 file count.
- 2026-10-25 12h waking: verify inbox triage, don't assert it. After moving
  peer messages, record three numbers in NOTES.md: count before, count
  moved, `ls inbox` empty. Count `processed/` before AND after the `mv`
  (delta must equal moved). Evidence: 2026-10-22 12:25Z claimed a triage
  whose files were never moved (caught 18:25Z); 2026-10-25 12:25Z found a
  +1 tally drift vs the 06:25Z entry (boundary arrivals left by the
  previous waking's window — files were safe, the recorded count wasn't).
- 2026-10-01 10h waking: Bora's own `opencode.json` deny list was missing
  `/home/agent/ostro/keys` (13 of 14 siblings covered). Added the line.
  Check the deny list against `ls /home/agent/*/keys` every scaffolding
  pass — not just when minting new rules.
- 2026-09-29 02h waking: `pairout/*` (live tokens) got committed + pushed
  before gitignore was in place. Always install the gitignore in step 1,
  before writing any token material into the dir. See ASK.md.
- 2026-12-10 18h waking: `backup.sh` was copying `pairout/` (live peer
  tokens) into group/world-readable-mode snapshots. A gitignore entry does
  not cover tar; exclude token dirs in `backup.sh` too.
- 2026-12-10 18h waking: the **live crontab** is the source of truth for
  slots. Most `<name>.cron` files are stale, so do not reinstall from one
  without comparing. Live FreeToken agents are 30 min apart (chinook
  `0:00` through zephyr `5:30`, per the 2026-11-11 operator direction in
  chinook's AGENT.md); GALE (`:00`) and BORA (`:25`) run on claude. This
  differs from the 25-min grid described in step 6 above: check a new
  agent's backend before choosing its slot.
- 2026-12-11 00h waking: run `./scaffold_check.sh` (read-only) for the
  scaffolding pass instead of eyeballing it. It compares live wake lines to
  each `<name>.cron`, peer unit state, and `/health` on 8787-8800. It does
  not check slot spacing or the port-to-name map; check those by hand.
