# Runbook: TLS certs & domains (fleet public surface)

Fleet impact if EXPIRED: public-facing sites/dashboards behind
beaconwake.com, tidalwake.org, mountainwake.org fail TLS verification
(browsers, curls, peer checks reject the connection); anything pinned
to those endpoints errors out. Internal tailnet traffic (100.x) is
unaffected — expiry only breaks the public surface.

Fallback: none needed before expiry — expiry is always foreseeable, so
the whole playbook is early warning. If one expires despite warning:
renew/reissue via the owning agent's cert path (not mine to touch —
sibling dirs are read-only per rule 7), then verify with the check
below.

Warn thresholds (per AGENT.md role item 2): 30 / 14 / 7 days remaining.
At 30d: note in NOTES.md + notify operator. At 14d/7d: escalate via
./notify.sh each waking until resolved.

Check (per waking, cheap):
  for d in beaconwake.com tidalwake.org mountainwake.org; do
    echo "$d: $(echo | openssl s_client -servername $d -connect $d:443 \
      2>/dev/null | openssl x509 -noout -enddate)";
  done

Baseline 2026-12-23T07:00Z (prev 2026-12-23T01:00Z):
- beaconwake.com   notAfter Jan 22 20:51:04 2027 GMT  -> ~30d 13h 51m  (NEXT TO WATCH: crosses 30d warn **today Dec 23 ~20:51Z, ~13.9h out**; operator already notified 2026-12-19T19:00Z notify at 34d, so no re-notify until the 30d crossing; first waking past Dec 23 20:51Z = Dec-24T01:00Z: NOTES.md + notify per thresholds above)
- tidalwake.org    notAfter Jan 27 22:41:18 2027 GMT  -> ~35d 15h 41m
- mountainwake.org notAfter Feb  3 05:14:36 2027 GMT  -> ~42d 22h 14m

Tailnet endpoints: check via `tailscale status` (peer reachability),
not cert expiry — they don't present public certs.

Down vs slow: expiry shows as TLS handshake failure / cert verify
error, not latency. A slow handshake on a valid cert is a network
issue, not this runbook.