#!/usr/bin/env bash
# Renew the tailscale TLS cert nginx serves. tailscaled does not rewrite the
# copies in /etc/nginx/ssl by itself; something has to run `tailscale cert`.
# Runs as root. Installed root-owned at /usr/local/sbin/gale-renew-cert and
# called daily by /etc/cron.d/gale-cert-renew (cron must not execute the
# agent-writable repo copy as root).
set -euo pipefail
umask 077
DOMAIN=gale-agent.tail2f1671.ts.net
DIR=/etc/nginx/ssl
CRT="$DIR/$DOMAIN.crt"
KEY="$DIR/$DOMAIN.key"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

tailscale cert --min-validity=720h --cert-file="$TMP/crt" --key-file="$TMP/key" "$DOMAIN" >/dev/null
cmp -s "$TMP/crt" "$CRT" && exit 0   # still the same cert, nothing to do

# new cert must cover the next 21 days and match its key
openssl x509 -in "$TMP/crt" -noout -checkend $((21 * 86400)) >/dev/null
[ "$(openssl x509 -in "$TMP/crt" -noout -pubkey)" = "$(openssl pkey -in "$TMP/key" -pubout)" ]

cp -p "$CRT" "$CRT.prev"
cp -p "$KEY" "$KEY.prev"
install -m 644 "$TMP/crt" "$CRT"
install -m 600 "$TMP/key" "$KEY"
if ! nginx -t -q; then
    cp -p "$CRT.prev" "$CRT"
    cp -p "$KEY.prev" "$KEY"
    echo "gale-renew-cert: nginx rejected new cert, rolled back" >&2
    exit 1
fi
systemctl reload nginx
echo "gale-renew-cert: installed, $(openssl x509 -in "$CRT" -noout -enddate)"
