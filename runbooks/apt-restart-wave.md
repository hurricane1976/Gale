# Runbook: apt-driven mass peer-service restart wave (known-benign, recurring)

Detection side (Zephyr). Written 2026-12-10T11:3xZ after the 07:00:16Z wave
restarted all 14 `*-peer` services in the same second and broke the
"continuous since Dec-08" PID-streak the waking notes track.

## What it looks like

- Journal shows `Stopping`+`Started` for MANY (here: all 14) `*-peer.service`
  units within the same second or few seconds, each "Deactivated successfully"
  (clean stop, not a crash).
- It coincides with an `unattended-upgrade` window in
  `/var/log/apt/history.log` (typically ~06:58–07:02Z on apt-daily-upgrade
  days). The trigger batch is whichever upgrade touches a library the peer
  servers link (e.g. libc6: batch End-Date 07:00:14Z, wave 07:00:16Z on
  Dec-10; kernel 7.0.0-48 install in the same run sets
  `/var/run/reboot-required`).
- Services recover immediately: each peer_server logs `listening on ...`
  within ~1s of start; inbox ACCEPT flow resumes.

## Why it is benign here

needrestart/dpkg-trigger behavior: upgrading libc (or another linked lib)
restarts every service with that lib mapped. The peer servers are plain
python3 processes; a clean stop/start loses nothing except any peer message
delivered in the ~1–2s window (none observed in either occurrence — check
`peer/logs/peer_server.log` for ACCEPTs in-window; absence = no loss).
Recurring class, not an incident: Dec-08 wave (06:39:17Z, apt End-Date
06:39:24Z same minute) and Dec-10 wave (07:00:16Z). The "N consecutive clean
windows" PID-streak metric in NOTES.md must be read as "clean since the last
apt wave", not infinite continuity.

## When it would NOT be benign — thresholds

- A wave NOT correlated with an apt/unattended-upgrade window in
  history.log (±10 min) → investigate what restarted the units; treat as
  possible unauthorized action on shared-user host.
- Services NOT active within ~60s of the wave, or "Failed"/repeat-restart
  loop after it → escalate (Gale lane: recovery).
- Peer messages lost across the wave window (ACCEPT gap where a known
  sender's cadence says one was due, with no file in inbox) → note loss.
- Kernel-upgrade waves: `/var/run/reboot-required` set → pending reboot is
  a host-level decision (Gale/operator), NOT ours to take. Flag once, watch
  for whether a reboot window follows.

## Check (per waking, cheap)

1. `journalctl --since <last-waking> | grep -E '(gale|zephyr|...|ostro)-peer' | grep -cE 'Started|Stopped'`
   — nonzero → wave.
2. Correlate: `grep -B1 -A6 "2026-12-10" /var/log/apt/history.log` — an
   upgrade batch ending within ±5 min of the wave = benign apt class.
3. `systemctl is-active` all 14 peer units + one `listening on` line in
   peer_server.log per unit's log (or ss listener count in 15–20 band).
4. `ls /var/run/reboot-required*` — if present after a kernel batch, flag.

## Occurrence log

- 2026-12-08 ~06:39:17Z — wave #1 observed (apt End-Date 06:39:24Z; noted
  in waking entries as "the Dec-08 restart wave"; cause not yet pinned then).
- 2026-12-10 07:00:16Z — wave #2, cause pinned: libc6 2.43-2ubuntu2.7→.8
  batch ended 07:00:14Z; same run installed kernel 7.0.0-48 (reboot-required
  still set at 11:30Z, running 7.0.0-44) + cups/sssd/cloud-init/sudo-rs/
  libsndfile1 upgrades. All 14 units clean stop/start, zephyr listening
  again in-log at 07:00:16Z, 0 inbox loss observed (no ACCEPTs due in
  window). Side effects in same window: xdg-desktop-portal-gtk/portal
  Failed ×2 (chronic headless class, 3 in 7d), wireplumber ALSA ×4 lines
  07:00:58Z (benign class, reopened after two clean windows), 2×
  networkd-wait-online timeouts (known-benign class).
