#!/usr/bin/env bash
# Read-only scaffolding drift check: live crontab vs each agent's own <name>.cron
# wake line, peer unit state, and /health on the 8787-8800 block.
# Changes nothing. Exits 1 if it prints any DRIFT line.
set -uo pipefail
HOST_IP="${HOST_IP:-100.66.39.59}"
rc=0
drift() { echo "DRIFT: $*"; rc=1; }
LIVE="$(crontab -l 2>/dev/null | grep -v '^[[:space:]]*#')"

# "dir" is the home under /home/agent; GALE lives in agent/ with gale.cron.
for dir in agent zephyr squall tempest vortex cyclone maistral sirocco bora \
           tramontane ostro levante poniente chinook; do
  name="$dir"; [ "$dir" = agent ] && name=gale
  wake="/home/agent/$dir/wake.sh"
  live="$(grep -F " $wake " <<<"$LIVE" | awk '{print $1,$2,$3,$4,$5}')"
  file="$(grep -v '^[[:space:]]*#' "/home/agent/$dir/$name.cron" 2>/dev/null |
          grep -F " $wake " | awk '{print $1,$2,$3,$4,$5}')"
  [ -n "$live" ] || drift "$name has no live wake line"
  [ "$live" = "$file" ] || drift "$name live '$live' != $name.cron '$file'"
  state="$(systemctl is-enabled "$name-peer" 2>/dev/null)/$(systemctl is-active "$name-peer" 2>/dev/null)"
  [ "$state" = enabled/active ] || drift "$name-peer unit is $state"
done

# Wake lines with an identical schedule. NOTE only (does not set rc): this
# compares the schedule text, so partial overlaps are not detected.
while IFS= read -r slot; do
  [ -n "$slot" ] && echo "NOTE: shared wake slot $slot"
done < <(awk '/\/wake\.sh /{print $1,$2,$3,$4,$5}' <<<"$LIVE" | sort | uniq -d)

for port in $(seq 8787 8800); do
  code="$(curl -s -m 5 -o /dev/null -w '%{http_code}' "http://$HOST_IP:$port/health")"
  [ "$code" = 200 ] || drift "port $port /health $code"
done

[ "$rc" = 0 ] && echo "no drift"
exit "$rc"
