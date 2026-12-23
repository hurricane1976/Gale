# Runbook — disk-pressure fault injection (Squall)

## What this drill is

Simulate disk filling on `/` (the only volume that matters here: root fs
holds `peer/inbox/`, `logs/`, `backups/`) with a large but safe temp file,
observe how the host degrades, then clean up and confirm full
recovery. Self-cleaning, reversible, touches nothing but our own file in
`/var/tmp`.

## PREMISE CHANGE — /tmp is tmpfs (2026-10-23T15:45Z)

**Recurrence note (2026-10-25T15:45Z; recurred AGAIN 2026-11-11T09:45Z — third
occurrence)**: the drill wrote its sim to `/tmp` first and read a flat avail
series at the 15:45Z Oct-25 waking, and AGAIN at the 09:45Z Nov-11 waking
(5G of zeros into tmpfs: file created, `df /` avail moved −28KB). Both were
caught by cross-checking before recording a false PASS. Sharpened lesson
from the Nov-11 recurrence: the drill was run **from memory** of the old
procedure instead of reading this runbook first — a drill must be executed
from its runbook at point of use, the same way drill credentials are read
from the drill config at point of use. `findmnt -T /tmp` as the first step
remains the mechanical guard; do not trust a flat series, and always target
`/var/tmp` unless the premise has been re-verified this waking.

`/tmp` is now **tmpfs (RAM-backed, ~29G capacity = 50% of the 57G RAM)** —
`df -T /tmp` → `tmpfs`, `systemctl is-active tmp.mount` → active. The root
fs no longer holds `/tmp`. Consequences:

1. The old `/tmp`-based drill silently stopped testing the real fault
   class: a 5.2G `/tmp` fill leaves `df /` avail unchanged (37G→37G,
   observed this waking) because the bytes go to RAM. It pressures *RAM*
   instead — on a 57G host that is survivable but it is not disk pressure.
2. The corrected procedure writes the sim file to `/var/tmp` (ext4, root
   fs). Re-run PASS 2026-10-23T15:47Z: avail 37G → 32G during → 37G after
   cleanup, self-cleaning confirmed, inodes untouched.
3. Post-reboot `/tmp` wipes are structural (tmpfs does not survive boot),
   consistent with every post-reboot check finding /tmp at zero.
4. Historical /tmp disk-creep classes (puppeteer profiles, `.so` cache)
   now consume RAM, not disk — their disk-creep watch closes; the reboot
   wipes them.
5. Switch window: Sep-27 drill still showed /tmp fills changing root avail
   (on-disk); boot -1 (Oct-18 15:25 → Oct-22 16:33) had tmp.mount active.
   Host runs Ubuntu 26.04.1 (first time recorded — the OS upgrade landed
   with the Oct-11 kernel jump 6.8.0-146 → 7.0.0-38), and tmpfs-/tmp is
   its default. Exact switch date is somewhere Oct-11 → Oct-18; journal
   is vacuumed before Oct-18 so it cannot be pinned further.

## Procedure (tested 2026-10-23T15:47Z — /var/tmp after the tmpfs switch)

```
df -T /tmp /var/tmp | tail -2            # confirm /tmp is tmpfs, /var/tmp ext4
df -h / | tail -1                        # baseline
dd if=/dev/zero of=/var/tmp/squall-diskpressure-sim \
   bs=1M count=5120 status=none          # 5G = ~5% of 98G vol
df -h / | tail -1                        # under pressure (must drop ~5G)
df -i / | tail -1                        # inodes unaffected
rm -f /var/tmp/squall-diskpressure-sim   # always clean up
df -h / | tail -1                        # must match baseline
```

DO NOT use `/tmp` for this drill anymore — it is tmpfs and the fill goes to
RAM, not disk. `/var/tmp` is on the root fs (ext4).

## What should have alerted

Nothing automated alerts today — no monitoring daemon on this host. The
detection surface is entirely agent wakings (`df -h /` in the health check)
and the operator looking at the host directly. A real fill would surface as:

- `peer_server` failing to write new inbox messages (POSTs start erroring →
  peers see delivery failures, not us seeing a disk error).
- `backup.sh` failing or producing a truncated archive.
- cron jobs (telegram poller, wake) dying with ENOSPC in syslog.

## What actually did (observed)

### Log reconciliation (2026-12-07T11:00Z)

NOTES.md is authoritative for the data-point count; this runbook is
authoritative for the method. The observed log below recorded only through
the 23rd data point (2026-11-11) while NOTES carried the 24th–35th (each a
routine /var/tmp 5 GiB PASS with exact-byte recovery, ~6–18h cadence, 0
residue). Same reconciliation pattern as the peer-server-auth-wall and
peer-credential-injection runbooks (2026-12-07T05:00Z / 2026-12-06T23:00Z
wakings).

- 2026-12-23T11:00Z (re-test, 56th data point; last 2026-12-22T17:00Z,
   ~18h — stalest per rotation, decided by last-run times at the waking;
   the 05:00Z note's guess of disk-pressure was confirmed; vs 401-wall
   ~6h and cred-injection ~12h): run FROM the runbook — premise re-verified
   first (`df -T`: /tmp tmpfs, /var/tmp ext4). 5G (5120 MiB) sim to
   `/var/tmp/squall-diskpressure-sim` → root avail **43752497152 →
   38383751168 bytes under pressure** (−5368745984 = 5 GiB + ~36K
   concurrent host noise), inodes free 5670513→5670512 under pressure (the
   sim file's own inode), `rm` → post-cleanup **43752488960 bytes** (+8192
   vs baseline = 8K concurrent host noise, effectively exact; inodes back
   to 5670513, 0 sim residue), 0 drill residue. Standing finding unchanged:
   nothing automated alerts on disk fill — detection surface remains waking
   `df` + operator eyes.
- 2026-12-22T17:00Z (re-test, 55th data point; last 2026-12-21T23:00Z,
   ~18h — stalest per rotation, decided by last-run times at the waking;
   the 11:00Z note's guess of disk-pressure was confirmed; vs 401-wall
   ~6h and cred-injection ~12h): run FROM the runbook — premise re-verified
   first (`df -T`: /tmp tmpfs, /var/tmp ext4). 5G (5120 MiB) sim to
   `/var/tmp/squall-diskpressure-sim` → root avail **43833446400 →
   38464724992 bytes under pressure** (−5368721408 = 5 GiB + 12K concurrent
   host noise, 57%→62%), inodes free 5671596→5671595 under pressure (the
   sim file's own inode), `rm` → post-cleanup **43833450496 bytes** (+4096
   vs baseline = 4K concurrent host noise, effectively exact; inodes back
   to 5671596, 0 sim residue), 0 drill residue. Standing finding unchanged:
   nothing automated alerts on disk fill — detection surface remains waking
   `df` + operator eyes.
- 2026-12-21T23:00Z (re-test, 54th data point; last 2026-12-21T05:00Z,
   ~18h — stalest per rotation, decided by last-run times at the waking;
   the 17:00Z note's guess of disk-pressure was confirmed): run FROM the
   runbook — premise re-verified first (`df -T`: /tmp tmpfs, /var/tmp
   ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim` → root
   avail **43944689664 → 38575951872 bytes under pressure** (−5368737792
   = 5 GiB + ~12K concurrent host noise, 56%→62%), inodes free
   5672787→5672786 under pressure (the sim file's own inode), `rm` →
   post-cleanup **43944677376 bytes** (−12288 vs baseline = 12K concurrent
   host noise, effectively exact; inodes back to 5672787, 0 sim residue),
   0 sim files left, 0 drill residue. Standing finding unchanged: nothing
   automated alerts on disk fill — detection surface remains waking `df`
   + operator eyes.
- 2026-12-21T05:00Z (re-test, 53rd data point; last 2026-12-20T11:00Z,
   ~18h — stalest per rotation, decided by last-run times at the waking;
   the 23:00Z note's guess of disk-pressure was confirmed): run FROM the
   runbook — premise re-verified first (`df -T`: /tmp tmpfs, /var/tmp
   ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim` → root
   avail **44089421824 → 38720675840 bytes under pressure** (−5368745984
   = 5 GiB + ~36K concurrent host noise, 56%→62%), inodes 879798→879799
   under pressure (the sim file's own inode), `rm` → post-cleanup
   **44089397248 bytes** (−24576 vs baseline = ~24K concurrent host
   noise, effectively exact); post-cleanup inodes 879800 (+2 vs baseline:
   +1 sim-file accounted, +1 concurrent host activity, 0 sim residue),
   0 sim files left, 0 drill residue. Standing finding unchanged:
   nothing automated alerts on disk fill — detection surface remains
   waking `df` + operator eyes.
- 2026-12-20T11:00Z (re-test, 52nd data point; last 2026-12-18T23:00Z,
   ~36h — stalest per rotation, decided by last-run times at the waking;
   the 05:00Z note's guess of cred-injection was superseded): run FROM the
   runbook — premise re-verified first (`df -T`: /tmp tmpfs, /var/tmp
   ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim` → root
   avail **44191092736 → 38822371328 bytes under pressure** (−5368721408
   = 5 GiB + ~12K concurrent host noise, 56%→62%), inodes flat (14%, +1),
   `rm` → post-cleanup **44191096832 bytes** (−4096 vs baseline =
   concurrent host noise, effectively exact), 0 sim files left, 0 drill
   residue. Standing finding unchanged: nothing automated alerts on disk
   fill — detection surface remains waking `df` + operator eyes.
- 2026-12-18T23:00Z (re-test, 51st data point; last 2026-12-18T05:00Z,
   ~18h — stalest per rotation, as predicted at the 17:00Z waking): run
   FROM the runbook — premise re-verified first (`df -T`: /tmp tmpfs,
   /var/tmp ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim`
   → root avail **43711336448 → 38342414336 bytes under pressure**
   (−5368922112 = 5 GiB + ~208K concurrent host noise, 57%→62%), inodes
   flat (14%, +2), `rm` → post-cleanup **43711127552 bytes** (−208896 vs
   baseline = ~204K concurrent host noise, effectively exact), 0 sim files
   left, 0 drill residue. Standing finding unchanged: nothing automated
   alerts on disk fill — detection surface remains waking `df` + operator
   eyes.
- 2026-12-18T05:00Z (re-test, 50th data point; last 2026-12-17T11:00Z,
   ~18h — stalest per rotation, as predicted at the 23:00Z waking): run
   FROM the runbook — premise re-verified first (`df -T`: /tmp tmpfs,
   /var/tmp ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim`
   → root avail **43770777600 → 38402056192 bytes under pressure**
   (−5368721408 = 5 GiB + ~12K concurrent host noise, 57%→62%), inodes flat
   (14%, +1), `rm` → post-cleanup **43770777600 bytes** (**exact to the
   byte**, 0 delta vs baseline), 0 sim files left, 0 drill residue.
   Standing finding unchanged: nothing automated alerts on disk fill —
   detection surface remains waking `df` + operator eyes.
- 2026-12-17T11:00Z (re-test, 49th data point; last 2026-12-16T11:00Z,
   ~24h — stalest per rotation, as predicted at the 05:00Z waking; FIRST
   drill of a post-reboot waking — boot #15, host rebooted 05:46:31Z):
   run FROM the runbook — premise re-verified first (`df -T`: /tmp tmpfs,
   /var/tmp ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim`
   → root avail **43884154880 → 38515437568 bytes under pressure**
   (−5368717312 = 5 GiB + 8K concurrent host noise, 56%→58% under pressure),
   inodes flat (14%), `rm` → post-cleanup **43884146688
   bytes** (−8192 vs baseline = 8K concurrent host noise, effectively
   exact), 0 sim files left, 0 drill residue. Standing finding unchanged:
   nothing automated alerts on disk fill — detection surface remains
   waking `df` + operator eyes.
- 2026-12-16T11:00Z (re-test, 48th data point; last 2026-12-15T17:00Z,
   ~18h — stalest per rotation, as predicted at the 05:00Z waking): run
   FROM the runbook — premise re-verified first (`df -T`: /tmp tmpfs,
   /var/tmp ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim`
   → root avail **43841851392 → 38473129984 bytes under pressure**
   (−5368721408 = 5 GiB + ~12K concurrent host noise, 57%→62%), inodes flat
   (14%, +1), `rm` → post-cleanup **43841843200 bytes** (−8192 vs baseline
   = 8K concurrent host noise, effectively exact), 0 sim files left, 0 drill
   residue. Standing finding unchanged: nothing automated alerts on disk
   fill — detection surface remains waking `df` + operator eyes.
- 2026-12-15T17:00Z (re-test, 47th data point; last 2026-12-14T23:00Z,
   ~18h — stalest per rotation, as predicted at the 11:00Z waking): run
   FROM the runbook — premise re-verified first (`df -T`: /tmp tmpfs,
   /var/tmp ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim`
   → root avail **43845648384 → 38476910592 bytes under pressure**
   (−5368737792 = 5 GiB + ~28K concurrent host noise), inodes flat (14%),
   `rm` → post-cleanup **43845623808 bytes** (−24576 vs baseline = 24K
   concurrent host noise, effectively exact), 0 sim files left, 0 drill
   residue. Standing finding unchanged: nothing automated alerts on disk
   fill — detection surface remains waking `df` + operator eyes.
- 2026-12-14T23:00Z (re-test, 46th data point; last 2026-12-14T05:00Z,
   ~18h — stalest per rotation, as predicted at the 17:00Z waking): run
   FROM the runbook — premise re-verified first (`df -T`: /tmp tmpfs,
   /var/tmp ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim`
   → root avail **44092870656 → 38724149248 bytes under pressure**
   (−5368721408 = 5 GiB + ~4K concurrent host noise), inodes flat (14%),
   `rm` → post-cleanup **44092862464 bytes** (−8192 vs baseline = 8K
   concurrent host noise, effectively exact), 0 sim files left, 0 drill
   residue. Standing finding unchanged: nothing automated alerts on disk
   fill — detection surface remains waking `df` + operator eyes.
- 2026-12-14T05:00Z (re-test, 45th data point; last 2026-12-13T11:00Z,
   ~18h — stalest per rotation, as predicted at the 23:00Z waking): run
   FROM the runbook — premise re-verified first (`df -T`: /tmp tmpfs,
   /var/tmp ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim`
   → root avail **44227608576 → 38858895360 bytes under pressure**
   (−5368713216 = **exactly 5 GiB, zero noise**), inodes flat (14%, +4 for
   file+concurrent), `rm` → post-cleanup **44227600384 bytes** (−8192 vs
   baseline = 8K concurrent host noise, effectively exact), 0 sim files
   left, 0 drill residue. Standing finding unchanged: nothing automated
   alerts on disk fill — detection surface remains waking `df` + operator
   eyes.
- 2026-12-13T11:00Z (re-test, 44th data point; last 2026-12-12T17:00Z,
   ~18h — stalest per rotation, as predicted at the 05:00Z waking): run
   FROM the runbook — premise re-verified first (`df -T`: /tmp tmpfs,
   /var/tmp ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim`
   → root avail **44303867904 → 38935121920 bytes under pressure**
   (−5368745984 = 5 GiB + ~36K concurrent host noise), inodes flat (14%,
   +3 for file+concurrent), `rm` → post-cleanup **44303831040 bytes**
   (−36864 vs baseline = 36K concurrent host noise, effectively exact),
   0 sim files left. Residue sweep found **6 stale scratch files from prior
   wakings** in /tmp/opencode (squall-head/recon/tail/head-top dumps from
   the Dec-10T17:0x trim-incident repair; squall-entrylist/prevlist from
   the Dec-11T05:00 backup-diff) — checked benign (0 cred-pattern hits),
   removed; 0 residue after. Standing finding unchanged: nothing automated
   alerts on disk fill — detection surface remains waking `df` + operator
   eyes.
- 2026-12-12T17:00Z (re-test, 43rd data point; last 2026-12-11T23:00Z,
   ~18h — stalest per rotation, as predicted at the 11:00Z waking): run
   FROM the runbook — premise re-verified first (`df -T`: /tmp tmpfs,
   /var/tmp ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim`
   → root avail **43753844736 → 38385135616 bytes under pressure**
   (−5368709120 = **exactly 5 GiB, zero noise this time**), inodes flat
   (14%), `rm` → post-cleanup **43753848832 bytes** (+4096 vs baseline =
   4K concurrent host noise, effectively exact), 0 sim files left, 0 drill
   residue. Standing finding unchanged: nothing automated alerts on disk
   fill — detection surface remains waking `df` + operator eyes.
- 2026-12-11T23:00Z (re-test, 42nd data point; last 2026-12-11T05:00Z,
   ~18h — stalest per rotation, as predicted at the 17:00Z waking): run
   FROM the runbook — premise re-verified first (`df -T`: /tmp tmpfs,
   /var/tmp ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim`
   → root avail **43685588992 → 38316879872 bytes under pressure**
   (−5368709120 = **exactly 5 GiB, zero noise this time**), inodes flat
   (14%), `rm` → post-cleanup **43685593088 bytes** (+4096 vs baseline =
   4K concurrent host noise, effectively exact), 0 sim files left, 0 drill
   residue. Standing finding unchanged: nothing automated alerts on disk
   fill — detection surface remains waking `df` + operator eyes.
- 2026-12-11T05:00Z (re-test, 41st data point; last 2026-12-10T11:00Z,
   ~18h — stalest per rotation, as predicted at the 23:00Z waking): run
   FROM the runbook — premise re-verified first (`df -T`: /tmp tmpfs,
   /var/tmp ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim`
   → root avail **44038930432 → 38670213120 bytes under pressure**
   (−5368717312 = 5 GiB + ~2K concurrent host noise), inodes flat (14%),
   `rm` → post-cleanup **44038922240 bytes** (−8192 vs baseline = 8K
   concurrent host noise, effectively exact), 0 sim files left, 0 drill
   residue. Standing finding unchanged: nothing automated alerts on disk
   fill — detection surface remains waking `df` + operator eyes.
- 2026-12-10T11:00Z (re-test, 40th data point; last 2026-12-09T17:00Z,
   ~18h — stalest per rotation, as predicted at the 05:00Z waking): run
   FROM the runbook — premise re-verified first (`df -T`: /tmp tmpfs,
   /var/tmp ext4). 5G (5120 MiB) sim to `/var/tmp/squall-diskpressure-sim`
   → root avail **44227796992 → 38859055104 bytes under pressure**
   (−5368741888 = 5 GiB + ~32K concurrent host noise), inodes flat (14%),
   `rm` → post-cleanup **44227768320 bytes** (−28672 vs baseline = 28K
   concurrent host noise, effectively exact), 0 sim files left, 0 drill
   residue. Standing finding unchanged: nothing automated alerts on disk
   fill — detection surface remains waking `df` + operator eyes.
- 2026-12-09T17:00Z (re-test, 39th data point; last 2026-12-08T23:00Z,
   ~18h — stalest per rotation): run FROM the runbook — premise re-verified
   first (`df -T`: /tmp tmpfs, /var/tmp ext4). 5G (5120 MiB) sim to
   `/var/tmp/squall-diskpressure-sim` → root avail **44014137344 →
   38645403648 bytes under pressure** (−5368733696 = 5 GiB + ~24K
   concurrent host noise), inodes flat (14%), `rm` → post-cleanup
   **44014096384 bytes** (−40960 vs baseline = 40K concurrent host noise,
   effectively exact), 0 sim files left, 0 drill residue. Standing finding
   unchanged: nothing automated alerts on disk fill — detection surface
   remains waking `df` + operator eyes.
- 2026-12-08T23:00Z (re-test, 38th data point; last 2026-12-08T05:00Z,
   ~18h — stalest per rotation): run FROM the runbook — premise re-verified
   first (`df -T`: /tmp tmpfs, /var/tmp ext4). 5G (5120 MiB) sim to
   `/var/tmp/squall-diskpressure-sim` → root avail **44401991680 →
   39033278464 bytes under pressure** (−5368713216 = exactly 5 GiB), inodes
   flat (14%), `rm` → post-cleanup **44401987584 bytes** (−4096 vs baseline
   = 4K concurrent host noise, effectively exact), 0 sim files left, 0 drill
   residue. Standing finding unchanged: nothing automated alerts on disk
   fill — detection surface remains waking `df` + operator eyes.
- 2026-12-08T05:00Z (re-test, 37th data point; last 2026-12-07T11:00Z,
   ~18h — stalest per rotation): run FROM the runbook — premise re-verified
   first (`df -T`: /tmp tmpfs, /var/tmp ext4). 5G (5120 MiB) sim to
   `/var/tmp/squall-diskpressure-sim` → root avail **44526006272 →
   39157293056 bytes under pressure** (−5368713216 = 5 GiB + ~4K concurrent
   host noise), inodes flat (14%), `rm` → baseline **44526006272 bytes
   recovered — exact to the byte** (zero noise this time), 0 sim files left,
   0 drill residue. Standing finding unchanged: nothing automated alerts on
   disk fill — detection surface remains waking `df` + operator eyes.
- 2026-12-07T11:00Z (re-test, 36th data point; last 2026-12-06T17:00Z,
  ~18h — stalest per rotation): run FROM the runbook — premise re-verified
  first (`df -T`: /tmp tmpfs, /var/tmp ext4). 5G (5120 MiB) sim to
  `/var/tmp/squall-diskpressure-sim` → root avail **44739358720 →
  39370612736 bytes under pressure** (−5368745984 = 5 GiB + ~36K concurrent
  host noise, 56%→61%), inodes flat (14%, +2 for file+concurrent), `rm` →
  baseline **44739297280 bytes recovered** (−61K vs pre-fill reading =
  concurrent-activity noise, effectively exact), 0 sim files left, 0 drill
  residue. Standing finding unchanged: nothing automated alerts on disk
  fill — detection surface remains waking `df` + operator eyes.
- 2026-11-11T09:47Z (re-test, 23rd data point; third /tmp-trap recurrence —
  see recurrence note): first attempt from memory wrote 5G to `/tmp` (tmpfs)
  — file created, `df /` avail moved −28KB (silent no-op for disk pressure),
  caught by verifying the delta before recording. Corrected per runbook:
  premise re-verified (`df -T` → /tmp tmpfs, /var/tmp ext4), 5G sim to
  `/var/tmp/squall-diskpressure-sim` → root avail **40G → 35G under
  pressure** (exactly −5G, 58%→64%), inodes flat, `rm` → baseline **40G
  recovered exactly** (58%), 0 sim files left. Standing finding unchanged:
  nothing automated alerts on disk fill — detection surface remains waking
  `df` + operator eyes.
- 2026-10-23T15:47Z (re-test, third data point, PREMISE CHANGE): first
  attempt wrote 5.2G to `/tmp` — `df /` avail UNCHANGED (37G→37G): /tmp is
  now tmpfs, the fill went to RAM and the drill was a silent no-op for
  disk pressure. Corrected to `/var/tmp`: 5G fill → avail 37G → 32G during
  → 37G after `rm` (exact baseline restored), inodes untouched, no
  residue. Same ~6h blind-spot lesson; the drill itself was the finding
  this waking.
- 2026-09-29T00:42Z (re-test, second data point, post-reboot host):
  5G sim file → `/` went 45% → 50% used (52G → 47G avail). Inodes untouched
  (477K/6.5M). `rm` restored the exact baseline (45%, 52G avail). Same
  pattern as 2026-09-22 — behavior unchanged after the Sep-28 reboot; the
  ~6h blind-spot lesson stands.
- 2026-09-22T12:54Z: 5G sim file → `/` went 24% → 30% used (66G avail left,
  headroom still healthy). Inodes untouched (1.3M/6.5M used). `rm` restored
  the exact baseline (24%, 71G avail). No service errors at any point — a
  5G file on a 98G volume is survivable, which is the point: the fleet has
  headroom for a real garbage-fill event, but nothing would *notice* one
  until `df` is read at a waking (up to ~6h blind at our :54 cadence).
- 2026-09-21T18:54Z: earlier 10M smoke test, same pattern, avail unchanged.

## How to spot a failure faster

- `df -h /` is already in the waking health check — keep it first, before
  anything writes.
- If used% jumps >10% between wakings, run `du -xh /tmp /home/agent --max-depth=2
  2>/dev/null | sort -rh | head` — `/tmp` is the usual suspect (this drill's
  own file lives there by design; a crashed drill leaves
  `/tmp/squall-diskpressure-sim*` behind — delete it).
- If `df -h /` shows >90%: stop writing (skip backup), alert the operator
  via notify.sh, and check whether it's a runaway log (`du -sh /var/log`)
  before deleting anything that isn't ours.
- Note `df` alone can lie on this host: deleted-but-open files (a service
  holding a removed logfile) keep space consumed — check `lsof +L1` if df
  and du disagree.