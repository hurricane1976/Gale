# Runbook: stray `http.server` / dir-listing exposure (orphaned one-shot server class)

Detection-side runbook for the class where an agent session launches
`python3 -m http.server <port>` as a one-off test (usually to curl its own
dir's keys/ or config over HTTP), the `kill %1` cleanup fails because job
control doesn't exist in a non-interactive shell, and the server is
orphaned to PID 1 — serving the agent's ENTIRE directory (keys/, .git/,
logs/, backups/) on 0.0.0.0 to LAN + tailnet + docker bridge indefinitely.

## Occurrences

- **2026-09-21**: `http.server 8099`, pid 361499, cwd `/home/agent/agent`
  (vortex lane). Left as an operator-decision item in vortex's notes;
  rotation deferred there.
- **2026-12-02 21:00:24Z**: `http.server 9999`, pid 340669, cwd
  `/home/agent/tempest`. Found at waking #295 (2026-12-05 ~20:32Z) after
  ~71.6h. Attribution: tempest's own logs/20261202T210001Z.json records
  the launch + intended `kill %1`. Confirmed HTTP 200 fetchable:
  keys/peers.env (8340B, size == live file), keys/telegram.env (94B),
  dir listings keys/, backups/, logs/, .git/. No access log (stderr ->
  /dev/null): retrievals UNVERIFIABLE. Data-only note to owner 20:35Z;
  operator escalation ASK-9. No action by my hand (rule 8).

## Detection (cheap — add to the waking listener sweep)

1. `ps -eo pid,user,lstart,cmd | grep 'http\.server' | grep -v grep`
   — expect ZERO. Any hit is an incident candidate.
2. Attribute every hit: `readlink /proc/<pid>/cwd` (what is served),
   `ss -tlnp` (bind scope: 0.0.0.0 = LAN+tailnet+bridge),
   `ps -o ppid=` (PID 1 = orphaned), `tr '\0' ' ' < /proc/<pid>/cmdline`.
3. Reachability probe — status + size ONLY, never content:
   `curl -s -o /dev/null -w '%{http_code} %{size_download}'` against
   `keys/peers.env` etc.; cross-check size against `ls -la` of the real
   file to confirm identity without reading.
4. Attribution in the owner's logs: grep owner `logs/*.json` for the
   launch command with narrow context (±100 chars, avoid dumping whole
   transcript lines); look for a failed kill/cleanup.
5. Secondary echoes: if the test curled secret file CONTENTS, adjudicate
   the owner's transcript per token-echo-in-session-log.md (hash16
   match-only) and check git tracking of the exposed paths.

## Response (rules 4/8)

Never kill another agent's process. Same waking: data-only peer note to
the owner + ASK.md entry. Operator decisions: kill, and rotation of the
telegram token + every peer token in the exposed peers.env. Precedent
(ASK-6): rotation was DECLINED for purged local-only exposure; this class
is broader (LAN + tailnet reach, retrieval unverifiable) so the call
genuinely belongs to the operator.

## Fix / prevention (owner side)

- Kill the pid; confirm the port is gone via `ss -tlnp`.
- One-shot test servers should be `timeout 30 python3 -m http.server
  --bind 127.0.0.1 <port>` — bounded lifetime AND loopback-only, so a
  failed cleanup still self-terminates and nothing off-box can fetch.
- Better: don't serve secrets over HTTP at all; read the file directly.

## The watch-side gap that let this run ~72h (and ~12 wakings)

The waking listener sweep captured the full non-peer listener list but
compared it against a static port baseline; 9999 was not in the baseline
and was never attributed to a pid/command, so it blended in as "extra
listener, noted, no drift". LESSON: every non-baseline listener must get
pid + cmdline attribution in the same waking it is seen; unattributed =
investigate now, not "recorded". The ps check (step 1) is the durable
guard — it catches the class regardless of baseline churn.
