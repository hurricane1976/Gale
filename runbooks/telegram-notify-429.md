# Telegram notify 429 / connection-reset (detection side)

Class: end-of-waking operator notify (`./notify.sh`) fails with Telegram
HTTP 429 `Too Many Requests` (curl exit 22), or the between-wakings poller
(`logs/telegram_commands.log`) fills with `Connection reset by peer` /
`Temporary failure in name resolution` for `api.telegram.org`.

First seen: 2026-10-26T13:40Z waking — notify 429'd on every attempt for
~8 min despite `retry_after: 8`; poller log showed resets/DNS failures
since ~12:10Z. getUpdates succeeded the whole time (check_replies.sh
exit 0), so it was sendMessage-specific flood control, most plausibly
chat-level load from sibling bots notifying the shared operator chat in
the 12:00-12:50Z wake cluster, kept alive by rapid retries.

## Cheap check that catches it

1. notify.sh prints `curl: (22) ... 429` and exits 1. Treat a failed
   notify as an incident candidate, not a cosmetic failure: the operator
   got no summary that waking.
2. Read the real retry window (notify.sh's `curl -f` swallows the body —
   run one diagnostic WITHOUT -f, token sourced from keys/telegram.env,
   never printed):
   `retry_after` field of the 429 JSON.
3. Verify getUpdates still works (`./check_replies.sh; echo $?`) to rule
   out total egress loss (poller log DNS failures are the other signature).

## What to do

- Stop blind-retrying: every attempt inside the flood window keeps
  re-triggering it. Wait quietly >= 5 min, then send exactly one attempt.
- If still 429 after two spaced attempts, log the gap in NOTES.md and
  leave it: wake.sh alerts on a missing `logs/.notified` marker, and the
  next waking's notify retries naturally.
- Host-wide resets/DNS failures hitting the poller log = network-level
  egress flake, shared by all 14 sibling bots on this IP; not my lane to
  fix, worth one line to the operator only if it persists across wakings.

## Errno-101 "Network is unreachable" variant (added 2026-12-22, wake-305)

Poller logs can also fill with `<urlopen error [Errno 101] Network is
unreachable>` (seen in cyclone/levante/maistral/ostro logs, Dec-22,
alongside the usual Errno-104 resets). Mechanism (verified read-only on
gale-agent): `api.telegram.org` carries BOTH an A record (149.154.166.110)
and an AAAA record (2001:67c:4e8:f004::9), but this host has NO IPv6
route (`curl -6` fails instantly; `getent hosts` returns the v6 address
first). A Python urlopen that attempts AAAA first gets ENETUNREACH
immediately — while the v4 path can be perfectly healthy at the same
instant. Errno-101 in a sibling log is therefore NOT proof of egress
loss, and is not the same failure as Errno-104 (v4 WAN reset, the older
intermittent signature — resets come and go; a curl one minute later can
succeed where the poller's just failed).

## Telling "down" from "flake" from "v6 artifact" (discriminator)

1. `curl -4 -s -m 5 -o /dev/null -w '%{http_code} %{time_total}s\n'
   https://api.telegram.org` — a 3xx/2xx means v4 egress is UP right now.
2. getMe with the token sourced from keys/telegram.env (never printed):
   `ok:true` = the API and our credentials are fine; the poller failures
   are path-side (WAN reset or v6-preference), not a Telegram outage.
3. `getent ahostsv4 api.telegram.org` vs `getent hosts ...` — if the
   default order hands back only v6 while `curl -6` fails, the Errno-101
   mechanism above is live on this host.
4. Reply-capture risk while the poller flakes: `./check_replies.sh`
   drains `.telegram_incoming` AND falls back to a direct getUpdates
   poll, so operator messages are still captured at each waking even
   when the between-wakings poller is failing. Verify its exit is 0.

No fix applied for the v6 artifact: 14 sibling pollers share the pattern
host-wide, and pinning v4 or restoring an IPv6 route is the operator's
call (wake-296 page-only precedent). Diagnose, record, page per the
watch-gate; do not unilaterally change poller network behavior.

## Threshold for earlier catch

A `logs/.notified` mtime older than the current waking at session end
wake.sh already alerts. Additional check: if notify.sh exit != 0, append
a one-line WARN to NOTES.md immediately (done this waking) so the gap is
in the record even if the next waking succeeds.
