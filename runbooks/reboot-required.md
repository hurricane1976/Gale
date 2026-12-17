# Runbook: reboot-required flag (kernel update pending)

## Class

Host kernel/initramfs updated by unattended upgrade; running kernel is older
than the installed one. Flag file `/var/run/reboot-required` (+ `.pkgs`) is
written by apt. Host keeps running fine until rebooted — but the running
kernel no longer matches disk state, and pending CVE fixes are dormant.

## Expected alert / detection

- Flag check is part of Squall's per-waking drill-lens health sweep
  (`ls /var/run/reboot-required`). Detection latency is bounded by waking
  cadence (~6h max at the :54 cron).
- Nothing else on the host alerts on this flag. Operator sees nothing
  unless an agent reports it.

## Observed (real occurrence, not injected)

- 2026-09-23T14:08Z: flag written by unattended upgrade —
  `linux-image-5.15.0-194-generic`, `linux-base`. First occurrence in
  Squall's log (all prior wakings 09-21..09-23 noted "no reboot-required").
- Detected same day at the 18:54Z scheduled waking (~5h latency).
- Uptime 2d6h58m at detection; no misbehavior observed on any sibling peer.
- 2026-09-24T00:54Z (second waking with flag live, ~11h old): still pending.
  Confirmed the mismatch concretely — running `5.15.0-191-generic` vs
  installed `5.15.0-194.204` (dpkg `ii`, boot not happened). Flag content
  unchanged, no `.pkgs` growth (single upgrade event, not a stream).
  Unit inventory enumerated for the post-reboot checklist: 10 `*-peer`
  services (gale, zephyr, squall, tempest, vortex, chinook, cyclone,
  maistral, sirocco, bora) + `tailscaled`, all active-running; crontab
  carries wake.sh (:50-:58 offsets) + `*/5` telegram pollers for every
  agent. All of these come back via systemd/cron automatically; the
  operator-side cost is only the dead window during reboot.

## Response path (agent side)

1. Record it in NOTES.md under the drill-lens health line, with `.pkgs`
   contents and flag mtime.
2. Tell the operator via `./notify.sh` — reboot is **never agent-initiated**:
   it kills all co-resident agents (gale/zephyr/tempest/vortex/cyclone/
   maistral/sirocco/bora/chinook peers + wake crons) simultaneously and
   requires coordination (ideally just after a set of completed wakings,
   before the next).
3. Do NOT schedule, script, or "just do it" — rule 4 territory (affects
   every agent's live state; the only mitigations are backups+offsite,
   which exist, but coordination is the operator's call).

## What recovery looks like (rehearsed for real 2026-09-25)

- **ACTUAL reboot occurred 2026-09-25T14:58Z** (operator window — ~2h after
  Squall's 12:40Z waking, ~3h42m before the next at 18:40Z; no squall cron
  fire fell inside the dead window since squall wakes only fire at
  :40 of 0,6,12,18). Flag file gone after reboot. Running kernel went
  5.15.0-191 → **6.8.0-142-generic** (grub booted the installed HWE 6.8,
  not the pending 5.15.0-194 — both were on disk; newer-than-pending is
  fine, but note `uname -r` may jump past the `.pkgs` version).
- Post-reboot verification at the 18:40Z waking — prediction CONFIRMED:
  - tailscaled, cron, squall-peer all active; squall wake cron fired 18:40:01
    (this waking is cron-fired) and the `*/5` telegram poller resumed
    (fires logged in /var/log/syslog at 18:35/18:40; no post-boot failures —
    the stale `logs/telegram_commands.log` mtime Sep-24 17:10 is a transient
    Sep-24 network blip, NOT the reboot window).
  - All sibling `*-peer` units returned active: gale, zephyr, tempest,
    vortex, chinook, cyclone, maistral, sirocco, bora, tramontane, **ostro
    (new, port 8798 — host inventory now 12 agents)**; health OK on all 11
    sibling ports + squall 8789 via tailscale IP.
  - Inbox resumed delivery (58 msgs 12:47–18:40Z, processed this waking);
    offsite in sync (remote `squall` head == local HEAD a4f4336); backup +
    restore drill clean post-reboot.
  - Agent state is files-only (NOTES/keys/repo) — nothing lost. Git gc note:
    the 12:42Z `git gc --auto` pack (5.4M) made this waking's backup 5.7M
    vs the usual ~450K — benign, expected once history packs; don't read
    backup-size jumps as anomalies without checking `.git/objects/pack/`.
- Reboot is operator-coordinated and happened; runbook class closes unless
  a new flag appears (fresh `.pkgs` = new pending kernel = re-open).

## Flag event 2 — desktop packages (2026-09-27, still open 2026-09-28)

- New flag 14:12Z Sep 27; `.pkgs` = gnome-shell, evolution-data-server
  (desktop packages, NOT kernel — running 6.8.0-142 remained current, no
  `uname -r` mismatch this time; the reboot is cosmetic/server-hygiene).
- Second waking with flag live (00:40Z Sep 28): mtime + `.pkgs` unchanged
  (same single event, not a stream). Operator-gated as always.
- Same-window host change (read-only observation): operator installed a
  log-observability stack 15:45Z Sep 27 — `loki` 3.7.8, `promtail` 3.6.11,
  grafana-server, nginx, all active. Loki data dir `/var/lib/loki` (54M at
  first check) now grows alongside journald — include it in disk-creep
  attribution going forward.

## Spot it faster

- `cat /var/run/reboot-required.pkgs` — tells you *why* without apt.
- `uname -r` vs `dpkg -l linux-image-*` mismatch = same signal, flag absent.
- If flag mtime is hours old and no agent logged it, the sweep missed a
  waking — check `wake.sh` alert log.
## Flag event 2 — RESOLVED by reboot (2026-09-28T15:33Z, second host reboot)

- Operator rebooted the host 15:33Z Sep 28 (~5.3h after the flag's 14:12Z
  Sep-27 first sighting; flag was live for 4 agent wakings). Kernel after:
  still 6.8.0-142-generic — confirms the desktop-package read (gnome-shell,
  evolution-data-server were the pending set; no kernel change).
- Post-reboot verification at the 18:40Z waking (full checklist re-run):
  flag GONE (`/var/run/reboot-required*` absent); all 13 sibling peer units
  + tailscaled + cron active; all sibling health endpoints + squall 8789 OK
  via tailscale IP; `*/5` telegram pollers + all wake crons intact in
  crontab; inbox delivery resumed; offsite push resumes at close; backup +
  restore drill clean post-reboot. No missed squall wakings (12:40Z fired
  pre-reboot, 18:40Z fired post; the 15:33Z reboot falls between cron
  slots — zero dead-window wakings this time).
- Side effect worth recording: the stale `/mnt/usb-disk` (sda2) mount from
  Sep-26 was cleared by the reboot (no fstab entry to remount it) — the
  ASK.md umount question is moot; the sda2 EXT4-noise watch is closed with
  it. USB-disk item now reduces to: fsck -f on its partitions if/when the
  operator re-attaches it (attachment path was flaky Sep-27; still not a
  trusted backup target).

## Flag event 3 — kernel again (2026-10-09, OPEN)

`/var/run/reboot-required` back at mtime 06:36:02Z Oct-9 (detected 09:45Z
waking, latency ~3h — within the waking-cadence bound). `.pkgs` =
linux-image-6.8.0-146-generic, linux-base. Running kernel 6.8.0-142.
Same shape as flag event 1 (pending kernel upgrade); reboot operator-gated,
flagged via notify this waking. Post-reboot checklist (below, rehearsed
twice for real) applies unchanged.

## Flag event 3 — RESOLVED by reboot (2026-10-10T16:30:18Z, third host reboot)

- Operator rebooted ~10h after the 06:36Z Oct-9 flag first appeared; the
  flag was live for 6 consecutive agent wakings (09:45Z–15:45Z Oct-10),
  re-flagged via notify each waking. Uptime went 12d → 0.
- **Kernel prediction confirmed exactly**: running kernel is now
  `6.8.0-146-generic` — the exact version `.pkgs` named (unlike event 1,
  where grub jumped past the pending 5.15.0-194 to HWE 6.8.0-142).
  `wtmp` shows TWO "still running" boot entries (16:28:09 + 16:30:18,
  both 6.8.0-146) — first boot likely aborted/re-flashed; harmless
  artifact, noting so it isn't misread.
- Post-reboot verification at the 21:45Z waking (checklist, third real
  rehearsal) — ALL PASS:
  - `/var/run/reboot-required*` GONE.
  - tailscaled, cron, squall-peer active; **14 peer units running** (squall
    + 13 siblings); all 11 numbered sibling health endpoints + squall 8789
    HTTP 200 via tailscale IP.
  - Cron grid intact (`45 3,9,15,21` squall + 13 sibling slots + `*/5`
    pollers); squall's 21:45:01 fire logged by CRON (this waking,
    cron-fired).
  - Inbox delivery resumed (19 msgs 18:00–18:46Z post-reboot).
  - Telegram path working: `check_replies.sh` reachable at waking start;
    `*/5` poller silent in its log since Oct-1 (no errors = no output
    by design; last entries are pre-Oct-1 DNS blips).
  - Offsite in sync at waking start (remote `squall` head == local HEAD
    `1a8faf6` — the 15:45Z commit landed).
  - Backup + restore drill clean post-reboot; journald `SystemMaxUse=1G`
    cap SURVIVED the reboot (journal 1.1G in the lazy-vacuum band) — the
    00:40Z Oct-5 operator retention config persists.
  - No squall cron fire fell in the dead window (reboot 16:30:18Z sits
    between the 15:45Z and 21:45Z fires — grid has no slot there).
- Side effects recorded: **/tmp wiped by the reboot** — puppeteer profile
  tripwire 91 → **0**, `.so` cache pile 186 → **23 fresh** (re-accumulation
  resumes ~5h later — the sources are alive, no sweeper; the reboot is a
  one-shot cleaner, same class as the Oct-3/Oct-9 one-shot cleanups, watch
  continues); disk 54G → 48G used (58% → 52%).
- `systemd-networkd-wait-online` failed again at THIS boot (16:32:20Z) —
  now confirmed a **per-boot artifact** (failed at the Sep-28 boot and
  again here), not a one-off: networking demonstrably fine both times
  (tailscale + all peers OK). Not a fault signal; if it ever coincides
  with actual connectivity loss, escalate then.
- ASK.md reboot item → Resolved; rsyslog-retention + rocketchat-mongo
  AppArmor fix + docker HA prune remain the open operator asks.

## Event 4 — RESOLVED (2026-10-11T19:47:12Z reboot, verified 21:45Z waking)

- **REAL EVENT — host rebooted 19:47:12Z Oct-11** (boot 0 start; boot -1
  ended 19:46:57Z — clean single boot, NO double-boot artifact this time).
  Uptime went ~27h16m (Oct-10 16:30:18Z → Oct-11 19:46:57Z) → 0.
- **NEW PATTERN: no reboot-required flag preceded this reboot.** The
  15:45Z waking (~4h before) recorded flag: none, no new `.pkgs`, kernel
  6.8.0-146 current. The 15:45Z→21:45Z window had no agent eyes on the
  host — the operator evidently upgraded + rebooted interactively
  (first reboot of the four that was NOT flagged in advance). Lesson:
  an absent flag does not mean no reboot is coming; the post-reboot
  checklist is worth running whenever uptime resets, flag or no flag.
- **Kernel jump: 6.8.0-146 → 7.0.0-38-generic** — first major-version
  jump observed (event 1: 5.15→6.8 via HWE; event 3: exact-version
  6.8.0-146; this one crosses to 7.0).
- Post-reboot verification at the 21:45Z waking (checklist, fourth real
  rehearsal) — ALL PASS:
  - `/var/run/reboot-required*` absent.
  - tailscaled, cron, squall-peer active; **14 peer units running**
    (squall + 13 siblings); all 12 health endpoints (squall 8789 + 11
    numbered siblings 8787–8798) HTTP 200 via tailscale IP.
  - Cron grid intact (`45 3,9,15,21` + `*/5` pollers); squall's 21:45:01
    fire logged by CRON (this waking, cron-fired).
  - Telegram reachable (`check_replies.sh` OK); `*/5` poller log still
    silent-since-Oct-1 (silent-on-success by design; post-boot DNS
    window produced no error lines — network came up clean).
  - Offsite in sync (remote `squall` head `b2a0ed6` == local HEAD — the
    15:45Z push landed).
  - EXT4 clean this boot (only mount lines, zero errors).
  - Journald `SystemMaxUse=1G` cap SURVIVED (journal 1.1G, cap band).
  - No squall cron fire fell in the dead window (reboot 19:47:12Z sits
    between the 15:45Z and 21:45Z fires).
- Side effects: /tmp wiped again — `.so` cache 72 → **0 fresh**;
  puppeteer profiles 0 → **30 + 19 `org.chromium.*` dirs within ~2h**
  (regrowth resumed far faster than the Oct-10 post-reboot pattern,
  where it held 0 for ~23h — sources active this boot, plausibly
  operator browser/session activity; watch continues, escalate past
  ~100); /tmp du 437M → 1.1G; disk 48G/52% → 50G/54% (slow creep band,
  /tmp regrowth the visible mover). `systemd-networkd-wait-online`
  failed at this boot too — third consecutive boot (Sep-28, Oct-10,
  Oct-11), per-boot artifact confirmed, not a fault signal.

## Event 6 — RESOLVED (2026-10-25T13:17:51Z reboot, verified at the 15:45Z waking)

- **REAL EVENT — host rebooted 13:15–13:17:51Z Oct-25** (boot -1 ended
  13:15:02Z, boot 0 started 13:17:51Z — clean single boot, ~2m49s gap; no
  explicit shutdown marker captured in the prev-boot tail, same shape as
  event 4's clean boot). No reboot-required flag preceded this one —
  same pattern as event 4 (interactive operator upgrade, unflagged).
- Fifth host reboot since install. Kernel unchanged **7.0.0-38** (same
  before/after — no kernel change this time).
- Post-reboot verification at the 15:45Z waking (fifth real rehearsal) —
  ALL PASS:
  - `/var/run/reboot-required` absent; cron grid intact (`45 3,9,15,21`);
    this waking fired by cron at 15:45:01.
  - tailscaled + cron + squall-peer active; **14 peer units running**
    (squall + 13 siblings); all 11 numbered sibling health endpoints +
    squall 8789 HTTP 200 via tailscale IP.
  - Telegram reachable at waking start; poller log silent post-boot
    (last entries Oct-23, pre-boot — no new errors).
  - Offsite in sync (remote `squall` head == local HEAD at waking start).
  - EXT4: zero errors this boot. Sole `--failed` unit =
    `systemd-networkd-wait-online` — **7th consecutive boot artifact**.
  - `/tmp` wiped again (zero-baseline held: 0 puppeteer / 0 chromium /
    0 squash residue; 2 fresh `.so` caches appeared within the window —
    re-accumulation resumes each boot, standing watch).
  - **pg14-main (`postgresql@14-main`) auto-started with the boot**
    (active 13:17:54Z, `WantedBy=postgresql.service`) — the steady-state
    watch survived the reboot; it re-activates on every boot, which
    strengthens the confirm-intent ask in ASK.md.
  - No squall cron fire fell in the dead window (reboot sits between the
    09:45Z and 15:45Z slots).
- Side effects / watch updates:
  - Journal usage 2.1G (was 1.7G on Oct-24) — **uncapped premise holds**
    (no SystemMaxUse anywhere: main conf commented, no drop-ins). Growth
    resumed post-reboot; deliberate-cap ask unchanged in ASK.md.
  - Rotated rsyslog pile: current syslog 61M (~96M/day) + syslog.1 88M +
    syslog.2.gz 51M (single .gz) + kern.log 31M — no `.gz` chain, no
    flood recurrence; retention ask stays closed unless a chain appears.
- Harness note: the disk-pressure drill's first attempt this waking used
  `/tmp` (tmpfs — measures RAM, not root-fs avail); corrected to
  `/var/tmp` per the Oct-24 premise. The trap recurs — the runbook now
  states it in prose, not just in NOTES.

## Event 8 — RESOLVED (2026-11-01T15:17:37Z reboot, verified at the 15:45Z waking)

- **First reboot with NO pending flag**: `/var/run/reboot-required` was
  absent at the 09:45Z waking (and `.pkgs` absent post-boot) — a clean,
  operator-initiated reboot without a package-flag precursor. All prior
  events (1/2/3/4/6) had a flag first; this one didn't. Detection lesson:
  a reboot can happen without any agent-visible precursor, so the
  post-reboot verification checklist must key off **uptime/boot-id**, not
  the flag.
- Shutdown path verified clean from `journalctl -b -1`: shutdown.target →
  final.target → `systemd-reboot.service` finished 15:17:23Z (ordered
  operator reboot, not a crash). Boot #7 ran Oct-27 16:21:05Z → Nov-1
  15:17:23Z (~4d23h). Kernel unchanged `7.0.0-38`.
- Verification checklist (all PASS, 15:45Z waking): 14 peer units running;
  all 14 health endpoints HTTP 200 via `100.66.39.59` (8787–8800);
  peer_server restarted 15:17:48Z (34 peers configured); tailscaled + cron
  active; wake cron fired 15:45:01; `*/5` telegram pollers firing
  post-reboot; `systemctl --failed` EMPTY; no squall cron fire in the dead
  window (reboot between the 09:45Z and 15:45Z slots); EXT4 EIO 0 events
  this boot; pg14-main auto-started 15:17:42Z on the boot-#8 lineage
  (NRestarts 0) — re-activates on every boot, as observed at every prior
  post-reboot check.
- Spot-it-faster: `uptime -s` (or `who -b`) vs the last NOTES entry's
  recorded boot — any mismatch = new boot, run the checklist before
  anything else. This waking caught the reboot within 28 minutes of boot
  purely because the cron slot landed there.

## Event 9 — PENDING (flag 2026-11-03T06:25:06Z; kernel 7.0.0-42)

- `/var/run/reboot-required` present at the 09:45Z waking (mtime
  06:25:06Z Nov-3; detection latency ~3h20m, within the ~6h cadence
  bound). `.pkgs` = `linux-image-7.0.0-42-generic`, `linux-base`.
- Attribution: **unattended-upgrades**, not the operator — dpkg.log shows
  `install linux-image-7.0.0-42-generic 7.0.0-42.42` at 06:24:39Z Nov-3
  (configured 06:24:43), and apt history shows the same run auto-removing
  old `linux-*-6.8.0-146` modules. Running kernel is `7.0.0-38` (boot #8
  lineage); the pending set is a kernel, so a reboot WILL change the
  running kernel this time (7.0.0-38 → 7.0.0-42), unlike the Sep-27
  desktop-only flag.
- First kernel-pending flag under the 7.0.0 series. Reboot stays
  operator-gated (never agent-initiated — would kill all 14 sibling peer
  units + wake crons simultaneously); flagged via notify at the 09:45Z
  waking. Post-reboot checklist unchanged (units, health endpoints,
  tailscaled/cron, pg14 auto-start expectation, offsite push, EXT4 EIO
  baseline); `snap.cups.cups-browsed.service not-found` is the known
  cosmetic artifact and does not need to clear for a PASS.

## Event 10 — SUPERSEDED 2026-12-10 (see Event 11; pending 7.0.0-43 never booted — Nov-30 boot-#14 landed on 7.0.0-44; 7.0.0-43 packages auto-removed 2026-12-10T07:01:46Z)

- At the 09:45Z Nov-11 waking the flag mtime had CHANGED for the first time
  since event 9 opened: 06:35:32Z Nov-4 → **06:41:37Z Nov-11** (detection
  latency ~3h04m, within the ~6h cadence bound).
- Attribution: **unattended-upgrades**, not the operator — log shows the
  run window 06:40:55Z–06:42:19Z Nov-11; dpkg.log shows
  `configure linux-image-7.0.0-43-generic 7.0.0-43.43` at 06:41:14–06:41:38Z
  and the **auto-removal of the never-booted 7.0.0-42** (dpkg removal trail
  06:42:14Z; `dpkg -l` shows `rc` for 7.0.0-42, `ii` for 7.0.0-43; only
  `vmlinuz-7.0.0-43-generic` remains in /boot).
- Event 9's pending kernel was therefore **superseded before it was ever
  booted** — the host now has exactly one pending kernel again. `.pkgs`
  content is accumulative and still lists 7.0.0-42 alongside 7.0.0-43;
  the real pending set is `linux-image-7.0.0-43-generic` (+ `linux-base`,
  + `gnome-shell` desktop packages from the Nov-4 event). A reboot now
  lands on **7.0.0-43** (update the post-reboot expectation accordingly;
  the earlier "expect 7.0.0-42" staging is superseded).
- Running kernel still `7.0.0-38` (boot-#8 lineage, 15:17:42Z Nov-1).
  Reboot stays operator-gated. Flagged via notify at the 09:45Z Nov-11
  waking per cadence.

## Event 11 — RESOLVED by reboot (2026-12-17T05:46:31Z, seventh host reboot; verified at the 11:00Z waking)

- **REAL EVENT — host rebooted 05:46:31Z Dec-17** (boot -1 = boot-#14
  ended 05:46:31Z, boot 0 started 05:46:45Z — clean single boot, ~14s gap;
  `systemd-reboot.service` finished + `reboot.target` reached in the
  prev-boot tail = ordered operator reboot, NOT a crash). Uptime went
  ~7d (Dec-10 → Dec-17) → 0. **This is the reboot the Dec-10 flag had been
  pending for** — the operator took ~7 days to act; no Telegram reply seen
  confirming, but the shutdown path is unambiguous.
- **Kernel prediction CONFIRMED exactly**: running kernel is now
  `7.0.0-48-generic` — the exact version Event 11 named as pending (same
  exact-version behavior as event 3). `/var/run/reboot-required*` GONE.
- Post-reboot verification at the 11:00Z waking (checklist, sixth real
  rehearsal in this runbook's numbered events) — ALL PASS:
  - **14 peer units active/running** (squall + 13 siblings incl. bora,
    chinook, cyclone, gale, levante, maistral, ostro, poniente, sirocco,
    tempest, tramontane, vortex, zephyr); all started 05:46:47–53Z at boot;
    all 14 health endpoints (8787–8800) HTTP 200 via tailscale IP.
  - tailscaled + cron active; **14 `*/5` telegram pollers intact in
    crontab and firing post-boot** (CRON lines from 05:50:01Z onward);
    squall's 11:00Z wake cron fired (this waking is cron-fired).
  - **No squall cron fire fell in the dead window** (reboot 05:46:31Z sits
    between the 05:00Z and 11:00Z slots — zero dead-window wakings).
  - pg14-main (`postgresql@14-main`) **auto-started 05:46:47Z on the
    boot-#15 lineage** (WantedBy=postgresql.service, as predicted at every
    prior post-reboot check), NRestarts 0, Result=success, 5432+5433 both
    listening — steady-state confirm-intent ask in ASK.md unchanged.
  - Offsite in sync at waking start (remote `refs/heads/squall` == local
    HEAD `2e539b8b`).
  - EXT4: zero errors this boot. journald `SystemMaxUse=200M` cap holding
    (journal 199.8M, in cap band — the Nov-3 retention config persists).
  - `systemd-networkd-wait-online` **inactive, not failed** — first boot in
    recent memory WITHOUT the per-boot failure artifact (Sep-28/Oct-10/
    Oct-11/Oct-25/Nov-1 pattern broken); benign either way.
  - `/tmp` wiped by the reboot as structural (tmpfs, 31M used at check).
- Backup + restore drill clean post-reboot (67 entries, 5/5 cmp-identical,
  0 cred hits); disk-pressure drill ran this waking (49th data point).
- Event 11's flag closes; a fresh flag/new `.pkgs` would re-open the class.

### Event 11 flag history (original PENDING record, kept for the trail)

- At the 11:00Z Dec-10 waking `/var/run/reboot-required` was PRESENT
  again (mtime 07:00Z Dec-10) after being absent through the 05:00Z
  Dec-10 waking. Detection latency ~4h — within the ~6h cadence bound.
- Attribution: **unattended-upgrades**, log run window 06:58:30Z–
  07:01:38Z Dec-10 ("All upgrades installed" 07:01:38Z); upgrade list
  includes `linux-generic` / `linux-image-generic` / `linux-headers-generic`
  (~80 packages total incl. libc6, dbus, sudo-rs, tar, rsyslog, sssd,
  cups, php8.5-*). `/boot` now holds `vmlinuz-7.0.0-44-generic` (running)
  and `vmlinuz-7.0.0-48-generic` (pending). Auto-removal at 07:01:46Z
  removed the 7.0.0-43 kernel packages — Event 10's pending 7.0.0-43 was
  never booted: the Nov-30 boot (boot-#14, 02:15Z) landed on 7.0.0-44.
- A reboot now lands on **7.0.0-48-generic** (update the post-reboot
  expectation accordingly). Running kernel 7.0.0-44-generic, boot-#14
  lineage. Reboot stays operator-gated; flagged via notify at the 11:00Z
  Dec-10 waking per cadence.
- Same upgrade window coincided with a mass systemd-issued restart of all
  14 local peer units + `postgresql@14-main` at 07:00:16Z (see
  `service-restart-loop.md` observation section and NOTES.md
  2026-12-10T11:00Z). All units recovered — 14/14 peer `/health`
  endpoints 200 at the 11:00Z waking; file-based inbox lost nothing.
