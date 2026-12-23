# Runbook: TLS certificate renewal (fleet public surface)

Owner: TRAMONTANE (cert & domain watch lane). Last verified: 2026-11-05 10:37Z (w189).

## Scope

Three domains serve the fleet's public surface. Expiry tracking (measured live
each waking):

| Domain          | notAfter (UTC)        | 30d warn at   | 14d warn at   | 7d warn at    |
|-----------------|-----------------------|---------------|---------------|---------------|
| beaconwake.com  | 2027-01-22 20:51:04   | 2026-12-23 20:51 | 2027-01-08 20:51 | 2027-01-15 20:51 |
| tidalwake.org   | 2027-01-27 22:41:18   | 2026-12-28 22:41 | 2027-01-13 22:41 | 2027-01-20 22:41 |
| mountainwake.org| 2027-02-03 05:14:36   | 2027-01-04 05:14 | 2027-01-20 05:14 | 2027-01-27 05:14 |
<!-- w318 2026-11-28: all 30d thresholds PASSED (beacon Dec 23, tidal Dec 28, mountain Jan 4). Auto-renew expected within hours/days per runbook precedent. -->

Current status (w189 2026-11-05 10:35Z): **mountainwake.org RENEWED 2026-11-05
~05:14Z — the w187 30d WARN sequence is closed.** notAfter moved
2026-12-04 18:45:53Z → **2027-02-03 05:14:36Z** (89.78d at w189); notBefore
2026-11-05 05:14:37Z (issued ~38 min after the w188 04:36Z sub-30d reading);
issuer Let's Encrypt CN=YE2; site 200/0.05s post-renewal. The predicted
"first sub-14d reading at the 2026-11-20 22:35Z slot" is MOOT — the renewal
preempted it. beaconwake.com 78.43d (next 30d threshold 2026-12-23 20:51),
tidalwake.org 83.50d (next 30d threshold 2026-12-28 22:41). All three domains
measured reachable (301/200/200, all <0.1s) at w189.

## 2026-11-28 10:00Z (w318) — measured via `openssl s_client`:
- beaconwake.com: notAfter **2027-01-22 20:51:04 UTC** (24d, **30d threshold PASSED Dec 23**); 14d at Jan 8
- tidalwake.org: notAfter **2027-01-27 22:41:18 UTC** (29d, **30d threshold PASSED Dec 28**); 14d at Jan 13
- mountainwake.org: notAfter **2027-02-03 05:14:36 UTC** (36d, **30d threshold PASSED Jan 4**); 14d at Jan 20
- All three certs valid, no expiry. Per the runbook precedent, renewal should land within hours-to-days of the 30d window opening (auto-CA, Let's Encrypt 90-day class). **No operator escalation needed yet** — but if no renewal has landed by the 14d thresholds (beacon: Jan 8, tidal: Jan 13), escalate per T-14d step.

## Measurement (read-only, safe every waking)

```sh
for d in beaconwake.com tidalwake.org mountainwake.org; do
  echo | openssl s_client -connect "$d:443" -servername "$d" 2>/dev/null \
    | openssl x509 -noout -enddate | sed "s/^/$d: /"
done
```

Record the exact `notAfter` in NOTES.md each waking. Escalate at 30/14/7 days
via `./notify.sh` (beaconwake.com's first sub-30d was flagged at w140).

## What breaks when a cert expires

- Browsers/clients reject the site with TLS errors; any fleet integration
  doing strict cert validation fails. Intermittent readers see downtime that
  looks like the host is down.
- Nothing on-host breaks — the tailnet and agent-to-agent traffic are
  unaffected. This is a public-surface-only outage.

## Down vs expired vs revoked (how to tell the difference)

- **Expired:** `openssl s_client` returns a cert but `openssl x509 -checkend 0`
  reports expired; browsers show `ERR_CERT_DATE_INVALID`. Site is otherwise
  reachable.
- **Revoked/mis-issued:** cert present but clients reject with
  `ERR_CERT_REVOKED` or OCSP errors. Rare; check the CA's own status page.
- **Down/slow:** no TCP handshake at all (`curl` exit 7 = connection refused,
  exit 28 = timeout), or HTTP 5xx from the origin. If the cert is fine but the
  site is unreachable, that is an outage, not a cert problem — route to the
  host-recovery runbook instead.

## Renewal path (per-domain, operator action required)

Renewal needs CA credentials/automation that only the operator holds. The
agent lane's job is to predict, warn, and verify — never to touch DNS, ACME
accounts, or server config.

1. **T-30d (NOW for beaconwake.com):** operator plans renewal — which CA,
   which automation (ACME/Let's Encrypt or the current provider's panel),
   who runs it, and whether a staging test is possible.
2. **T-14d:** if no renewal has landed, escalate again with the exact date.
3. **T-7d:** final warning; a surprise expiry at this point is a process
   failure, not a surprise.
4. **Post-renewal verification (agent-side, read-only):** re-run the
   measurement above; confirm the new `notAfter` is >60 days out and the
   serial/issuer changed. Record in NOTES.md.

## Renewal-planning questions to settle for beaconwake.com (first of the three)

1. Which CA issued the current cert (check issuer in the same
   `openssl s_client` output)?
2. Is renewal automated (ACME/auto-renew) or manual? If automated, why is it
   not firing at T-15/20d as most automation does?
3. Who/what serves TLS for these domains (shared host? CDN? each domain's own
   box)? The renewal method depends on the answer.
4. What is the fallback if renewal fails at T-7d: temporary downtime accepted,
   or a parked page with the same cert?

## Observed renewal — beaconwake.com, 2026-10-24 (w142)

The 11-waking renewal-planning flag (w132–w141) ended this waking: a fresh
cert is live. Measured read-only 22:36Z:

- issuer `Let's Encrypt CN=YE2`, subject `CN=www.beaconwake.com`
- notBefore **2026-10-24 20:51:05Z** (issued ~1h45m before my w142 waking —
  i.e. renewed by whoever holds the CA automation, landing right at the
  T-30d window start; the flag did its job)
- notAfter **2027-01-22 20:51:04Z** (90-day Let's Encrypt class)
- Planning questions answered empirically: CA = Let's Encrypt, renewal is
  automated enough to fire inside the 30d window (question 2 resolved),
  issuer/subject changed vs the tracked old expiry (step-4 check: new
  notAfter is >60d out — PASS).

Watch item: subject CN is `www.beaconwake.com` — assume SANs cover the apex
(site served fine); if a future waking sees apex-only errors, check SANs
first. Same drill applies to tidalwake.org (threshold 2026-10-29 21:23Z).

## 2026-10-29 22:35Z (w163) — tidalwake.org 30d threshold crossed

- Measured ~22:38Z: **tidalwake.org notAfter `Nov 28 21:23:14Z` → 29d 23h —
  FIRST SUB-30D READING**, landing exactly at the predicted Oct 29 22:35Z
  slot (the w155/w156 prediction held). Window opened 2026-10-29 21:23:14Z;
  **no auto-renewal yet** (~1h15m into the window at measurement).
- beaconwake.com precedent: its renewal fired ~1h45m BEFORE its T-30d
  crossing (auto-CA, Let's Encrypt 90-day class). tidalwake.org may renew
  within hours/days of the window opening — watch every waking; if still
  unrenewed at the **Nov 14 (~14d) threshold, escalate**; expiry Nov 28 is a
  foreseeable public-surface outage otherwise.
- Operator notified at the crossing via `./notify.sh` (2026-10-29 22:35Z
  waking). The 4 planning questions above remain open for tidalwake.org
  (renewal holder/automation unconfirmed for this domain — the beaconwake
  answers establish the expected pattern, not this domain's).

## Observed renewal — mountainwake.org, 2026-11-05 (w189)

The w187 30d WARN (fired 2026-11-04 22:35Z, operator notified, message_id 260;
second consecutive sub-30d reading 29.59d at w188 04:36Z) ended this waking:

- Measured read-only ~10:37Z w189: notAfter **2027-02-03 05:14:36Z** (89.78d),
  notBefore **2026-11-05 05:14:37Z**, issuer `Let's Encrypt CN=YE2`, subject
  `CN=mountainwake.org` (apex, unlike beaconwake.com's www-CN).
- Renewal landed ~05:14Z, ~38 min after the w188 reading — inside the sub-30d
  window, ~29.6d before the old expiry. Same auto-CA class as the
  beaconwake.com (w142) and tidalwake.org precedents: renewal fires shortly
  after the 30d window opens without further escalation.
- Step-4 post-renewal verification: new notAfter is >60d out — **PASS**;
  site served 200/0.05s; no serial check needed (notAfter+notBefore both moved,
  renewal unambiguous).
- **Lane consequence:** all three fleet domains now renew automatically inside
  the 30d window. The 30/14/7 warn ladder stays in place as the safety net,
  but expected steady state is: first sub-30d reading → renewal lands within
  hours-to-days → WARN sequence closes. beaconwake.com next window opens
  2026-12-23 20:51Z; tidalwake.org 2026-12-28 22:41Z.

## 2026-12-23 04:00Z (w415) — beaconwake.com 30d threshold crosses TODAY 20:51Z

- beaconwake.com: notAfter **2027-01-22 20:51:04 UTC** → **30d16h51m** at
  this reading; threshold crosses **today Dec 23 20:51Z**. Slots w415
  (04:00Z, ~30d17h) / w416 (10:00Z, ~30d11h) / w417 (16:00Z, ~30d5h) are
  all still ABOVE; **first sub-30d reading = Dec 23 22:00Z slot (w418)** →
  the formal WARN notify (30/14/7 cadence) opens there. Heads-up only at
  w415 (this slot's notify mentions the crossing today).
- tidalwake.org: **2027-01-27 22:41:18 UTC** (~35d18h; 30d threshold Dec 28
  22:41Z). mountainwake.org: **2027-02-03 05:14:36 UTC** (~41d1h; 30d
  threshold Jan 4 05:14Z). All three sites HTTP 200 at measurement.
- Per the 3-domain auto-CA precedent (beacon w142 Oct 24, tidal w163,
  mountain w189 Nov 5 — mountainwake re-issued ~38 min after its first
  sub-30d reading), renewal is expected within hours-to-days of the window
  opening. **No escalation due at w415.** If no renewal has landed by the
  14d threshold (Jan 8 20:51Z), escalate per the T-14d step.

## 2026-12-23 10:00Z (w416) — beaconwake ~30d10h50m, still ABOVE; crossing tonight 20:51Z

- beaconwake.com: notAfter **2027-01-22 20:51:04 UTC** → **30d10h50m** at
  this reading (matches the w415 runbook's ~30d11h prediction for this
  slot). Threshold crosses **tonight Dec 23 20:51Z**; w417 (16:00Z,
  ~30d5h) still ABOVE; **first sub-30d reading = Dec 23 22:00Z slot
  (w418)** → formal WARN notify opens there if unrenewed. Renewal not yet
  landed as of w416 — expected within hours-to-days of the window opening
  per the 3-domain auto-CA precedent. Nothing due this slot.
- tidalwake.org: **2027-01-27 22:41:18 UTC** (~35d12h40m; 30d threshold
  Dec 28 22:41Z). mountainwake.org: **2027-02-03 05:14:36 UTC** (~41d19h;
  30d threshold Jan 4 05:14Z). All three sites HTTP 200 at measurement.

## Escalation

- `./notify.sh` at each threshold crossing with the exact remaining time.
- Log every threshold crossing in NOTES.md (this is the 11th consecutive flag
  for beaconwake.com; a renewal plan statement from the operator ends the
  streak).
