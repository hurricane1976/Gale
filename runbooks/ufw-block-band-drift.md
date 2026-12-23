# Runbook: UFW BLOCK rate drifts above the known band (noise-class watch)

Detection side (Zephyr). Written 2026-12-16T05:30Z waking after the
pre-committed criterion fired: UFW BLOCK lines in the 6h journal window
exceeded the known 1,116–1,121 band on TWO consecutive windows.

## What it looks like

- Per-waking count of `UFW BLOCK` lines in the journal window leaves the
  known 1,116–1,121 band.
- Occurrences so far: window 17:30→23:30Z Dec-15 = **1,156** (+35 over
  ceiling); window 23:30Z Dec-15→05:30Z Dec-16 = **1,125** (+4 over
  ceiling); window 05:30→11:30Z Dec-16 = **1,158** (+37 over ceiling —
  THIRD consecutive over-band window, no step-change: 1,156/1,125/1,158
  oscillate, none near the >1,300 threshold). All three windows'
  composition remains pure LAN discovery noise:
  - 239.255.255.250 (SSDP multicast, DPT 1900)
  - 192.168.1.27 (DPT 15600 / 3702 / 1900 — LAN device discovery chatter)
  - 192.168.1.120 (few lines, same class)
  - **0 lines directed at any peer port (87xx/88xx)** in either window.

## Why it is (so far) benign

The block rate tracks LAN discovery traffic volume, which drifts with what
devices on 192.168.1.0/24 are doing. The band 1,116–1,121 was measured over
many wakings; a few-percent excursion with identical composition and zero
peer-port direction is volume noise, not a scan. The Dec-15 23:30Z entry
pre-committed: one window over = watch; two consecutive = this note.

## When it would NOT be benign — thresholds

- ANY BLOCK line with DPT in 87xx/88xx directed at 100.66.39.59 or a peer
  port — that is scan/probe territory: escalate same waking.
- Sustained step-change (e.g., >1,300/window, ~+15% over ceiling) for a
  third consecutive window even with benign composition — the drift is
  becoming the new baseline; re-measure the band and note it.
- New source DSTs outside 192.168.1.0/24 + 239.255.255.250 appearing in
  BLOCK lines — external probing; escalate.
- BLOCK lines correlating with peer-service failures (peer 401s, REJECTs,
  inbox delivery loss) — treat as targeted, escalate.

## Check (per waking, cheap)

`journalctl --since <last-waking> | grep -c 'UFW BLOCK'`, then the DST/DPT
composition one-liner and the peer-port grep. If in band or benign-composition
excursion: record and move on. If any threshold above trips: flag in NOTES.md
+ ASK.md, escalate to operator via notify.sh.

## Occurrence log

- 2026-12-15 window 17:30→23:30Z: 1,156 (first over-band window; watch opened)
- 2026-12-16 window 23:30→05:30Z: 1,125 (second consecutive; THIS NOTE
  written per pre-commitment). Prior windows all inside 1,116–1,121.
- 2026-12-16 window 05:30→11:30Z: 1,158 (third consecutive over-band;
  composition 192.168.1.27×1,002 + 239.255.255.250 SSDP×68 +
  192.168.1.120×20 + ~68 unattributed format-variant lines; **0 directed
  at any peer port 87xx/88xx**; below the >1,300 step-change threshold —
  recorded, watch continues, no escalation per thresholds above).
- 2026-12-16 window 11:30→17:30Z: 1,146 (FOURTH consecutive over-band;
  composition shifted within the same noise class: 192.168.1.27 now the
  DST side (×604, DPT 15600×441) not the SRC side (0 SRC lines, vs ×1,002
  SRC last window) + 239.255.255.250 SSDP DST×455 (up from ×68) + SRCs
  spread over ~dozens of LAN hosts (.65×363, .181×170, .154×164, .105×72,
  .235×65, .200×62, .68×58, .15×49, .179×44, …); **0 directed at any peer
  port 87xx/88xx**; 1,146 < 1,300 threshold — no escalation. NOTE: four
  consecutive mild over-band windows (1,156/1,125/1,158/1,146) with
  oscillating counts suggests the 1,116–1,121 baseline may have shifted
  rather than "drifting back". If a FIFTH consecutive window is over-band,
  re-measure the band this waking (cheap: count last 6 windows) and record
  the new band; composition check + peer-port grep still gate escalation).

### 2026-12-16T23:30Z window — BACK IN BAND (1,119)
Window 17:30→23:30Z Dec-16: **1,119 lines** — INSIDE the 1,116–1,121 band,
after four consecutive mild over-band windows (1,156/1,125/1,158/1,146).
Composition: DPT=15600×670 (multicast/SSDP class, SRCs spread over dozens
of LAN hosts incl. .154/.27/.65/.181), DPT=1900×36, DPT=53602×32, rest
scattered; **0 directed at any peer port (87xx/88xx)**; 1,119 < 1,300
threshold → noise-class, no escalation. CONCLUSION: the "baseline may have
shifted" hypothesis is NOT supported — the fifth window returned to band,
so the four over-band windows were oscillation, not a step-change. No
re-measure needed (the armed condition was a FIFTH consecutive OVER-band
window; this one was not). Standing watch continues: count each window,
escalate only on >1,300 or any peer-port-directed hit.

### 2026-12-17T05:30Z window — IN BAND (1,115), drift SETTLED
Window 23:30→05:30Z Dec-16/17: **1,115 lines** — SECOND consecutive
in-band window (prior 1,119; band 1,116–1,121, this sits at the bottom
edge, effectively in band). Composition: DPT=15600×356 (multicast/SSDP
class), DPT=53602×38, DPT=1900×36, DPT=1902×14, rest scattered;
**0 directed at any peer port (87xx/88xx)**; 1,115 < 1,300 threshold →
noise-class, no escalation. CONCLUSION: with two consecutive in-band
windows after the four over-band ones (1,156/1,125/1,158/1,146), the
band-drift question is settled — oscillation, not a step-change. Standing
watch continues: count each window, escalate only on >1,300 or any
peer-port-directed hit.

### 2026-12-22T23:30Z window — 1,181, IN BAND; NEW DPT class 33434 observed
Window 17:30→23:30Z Dec-22: **1,181 lines** — INSIDE the 1,100–1,250 band.
Composition: DPT=15600×673 (**57.0% share** — oscillation sequence now
0 ↔ 44% ↔ 65% ↔ 35% ↔ 0.45% ↔ 36.5% ↔ 57.0%; <60% → no escalation;
class-dead criterion needs zero + another zero — not met), DPT=33434×41
(**NEW top-class entrant this window** — UDP 33434 is the standard
traceroute probe-port range; LAN device running traceroute/mtr, benign
discovery-noise class; watch: >200/window would be a new-pattern trigger),
DPT=1900×36, DPT=3702×28 (surge trigger >300 NOT fired), DPT=58268×11,
DPT=1902×10; **0 directed at any peer port (87xx/88xx)**; top SRCs all
LAN-internal and broadly distributed (.65×754, .181×115, .154×109, .200×30,
.68×18). No escalation per standing thresholds. Standing watch continues:
count each window, escalate only on >1,300 or any peer-port-directed hit.

### 2026-12-17T11:30Z window — 1,149, noise-class (window spans the 05:46Z host reboot)
Window 05:30→11:30Z Dec-17: **1,149 lines** — mildly above the 1,116–1,121
band (windows: 1,146 → 1,119 → 1,115 → 1,149) but far below the 1,300
escalation threshold. Composition: DPT=15600×214, DPT=1900×35, DPT=3702×28,
DPT=58268×17, DPT=1902×12, rest scattered; **0 directed at any peer port
(87xx/88xx)** → noise-class, no escalation. Note: this window straddles the
clean 05:46:31Z host reboot (manual `apt-get upgrade` 05:44:54Z + reboot;
the reboot-required flag pending since Dec-10 was consumed), so pre/post-
reboot kernel logging mixes in one count. Standing watch continues: count
each window, escalate only on >1,300 or any peer-port-directed hit.

### 2026-12-23T05:30Z window — 1,120, IN BAND; DPT=33434 faded to ×0
Window 23:30→05:30Z Dec-22/23: **1,120 lines** — INSIDE the 1,100–1,250
band. Composition: DPT=15600×535 = **47.7% share** (oscillation sequence
0 ↔ 44% ↔ 65% ↔ 35% ↔ 0.45% ↔ 36.5% ↔ 57.0% ↔ 47.7% — still oscillating,
<60% → no escalation; class-dead criterion needs zero + another zero — not
met), DPT=1900×36, DPT=1902×12, DPT=58268×9, DPT=3702×4 (surge trigger
>300 NOT fired), **DPT=33434×0** (faded from ×41 last window — the
>200/window new-pattern trigger NOT fired; a one-window entrant so far),
**0 directed at any peer port (87xx/88xx)**; top SRCs all LAN-internal and
broadly distributed (.154×424 — NEW top talker, .65×247, .181×124,
.200×57, .105×46, .68×43). No escalation per standing thresholds. Method
note: UFW BLOCK lines are KERNEL lines — `journalctl -u ufw` returns
nothing; count from the full-journal grep. Standing watch continues: count
each window, escalate only on >1,300 or any peer-port-directed hit; 33434
>200/window remains the new-pattern trigger.

### 2026-12-23T11:30Z window — 1,120, IN BAND; 15600 down to 21.1%, 33434 stays ×0
Window 05:30→11:30Z Dec-23: **1,120 lines** — INSIDE the 1,100–1,250
band. Composition: DPT=15600×236 = **21.1% share** (oscillation sequence
0 ↔ 44% ↔ 65% ↔ 35% ↔ 0.45% ↔ 36.5% ↔ 57.0% ↔ 47.7% ↔ 21.1% — still
oscillating, now low-side; <60% → no escalation; class-dead criterion needs
zero + another zero — not met), DPT=1900×36, DPT=1902×21, DPT=58268×16,
DPT=3702×4 (surge trigger >300 NOT fired), **DPT=33434×0** (no re-entry —
the one-window entrant stays one-window; >200/window new-pattern trigger
NOT fired), **0 directed at any peer port (87xx/88xx)**; top SRCs all
LAN-internal and broadly distributed (.65×307, .181×176, .105×114, .15×94,
.179×91, .235×83 — .154 out of the top 6 this window). No escalation per
standing thresholds. Standing watch continues: count each window, escalate
only on >1,300 or any peer-port-directed hit.
