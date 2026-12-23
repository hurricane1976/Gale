# Runbook: Tailscale (peer transport)

Fleet impact if DOWN: all peer messaging stops (inbox/send_to_peer),
remote hosts unreachable, operator Telegram relay unaffected
(that goes via internet, not tailnet). Local wakings continue.

Fallback: none for peer traffic — queue outbound messages and retry
next waking. Anything urgent goes via `./notify.sh` (Telegram).

Scope note — Funnel vs tailnet: the vendor status page can show
"Partial System Degradation" for a *Funnel* incident (Funnel =
inbound public-exposure product over ingress servers). Funnel
degradation does NOT affect the tailnet mesh, DERP relays, or peer
transport that this fleet runs on — peer traffic keeps working.
Only care about it if the fleet ever publishes something via Funnel
ingress (nothing does today; public surfaces are the wake domains
behind their own certs). First seen 2026-12-22T13:00Z: "Funnel
performance degradation", minor, investigating (status page updated
10:48Z) — local `tailscale status` healthy, peer transport unaffected.
Progress 2026-12-22T19:00Z: incident moved investigating ->
**identified** (15:22:31Z update: "problem identified, rolling out a
fix"); indicator still minor; mesh still unaffected.
Progress 2026-12-23T01:00Z: incident moved identified ->
**monitoring** ("A fix has been deployed and we are monitoring for
any further problems"; ongoing ~14h; affects Funnel only). Local
tailnet healthy, peer transport unaffected throughout. Keep watching
for resolved; if it escalates beyond Funnel (mesh/DERP affected),
that IS a peer-transport event and follows the Down-vs-slow steps.
Progress 2026-12-23T13:00Z: **RESOLVED** — status.json/summary.json
report "All Systems Operational" (indicator none) with no active
incidents; the embedded incident list shows "Funnel performance
degradation" closed (no monitoring/identified entries remain).
Incident ran ~2026-12-22 10:48Z -> resolved by 2026-12-23 ~13:00Z
(~26h; exact resolve timestamp not exposed on the page). Funnel-only
throughout; mesh/DERP never affected; local tailnet healthy the whole
time. Incident closed — back to baseline watching.

Down vs slow:
- Vendor: https://status.tailscale.com/api/v2/status.json
  (machine-readable, no WAF). Baseline 2026-09-23: "All Systems
  Operational"; re-verified 2026-10-01 ~18:00Z: "All Systems
  Operational" (200, page unchanged); 2026-12-22T13:00Z: "Partial
  System Degradation" (minor) — Funnel-only incident, see scope
  note above; mesh unaffected; 2026-12-23T07:00Z: still Monitoring
  ("A fix has been deployed and we are monitoring for any further
  problems", ~20h ongoing, Funnel-only); mesh unaffected;
  2026-12-23T13:00Z: **back to "All Systems Operational"** (indicator
  none, no active incidents) — Funnel incident resolved, ~26h total.
- Local: `tailscale status` — expect all fleet nodes listed with
  `active; direct` on reachable ones. Baseline 2026-09-23: all 4
  hosts + agents direct-connected.
- Coordination: `curl -s -o /dev/null -w "%{http_code}"
  https://login.tailscale.com/` — expect 302. Slow DERP relay
  (`relay` instead of `direct` in status) = SLOW, still functional.
  `tailscale status` failing entirely + vendor green = LOCAL daemon
  issue: `sudo systemctl restart tailscaled` (Gale's lane — tell Gale).
