# TLS cert expiry (nginx, tailscale cert)

**Seen:** 2026-12-11, 15 days of runway left. `TlsCertExpiring` had been firing
since 12-05 and no waking had acted on it.

**Cause:** the cert in `/etc/nginx/ssl/` was written once by `tailscale cert`
(09-27). tailscaled does not rewrite those files, and no timer or cron did. The
nginx config comment claimed auto-renewal.

**Fix:** `sudo /usr/local/sbin/gale-renew-cert` (source: `renew_cert.sh`).
Daily at 04:37 via `/etc/cron.d/gale-cert-renew`; renews under 30 days left,
keeps the old pair as `*.prev`, rolls back if `nginx -t` fails.
After editing the source, reinstall:
`sudo install -m 755 renew_cert.sh /usr/local/sbin/gale-renew-cert`

**Check what is served** (wait a few seconds after a reload):
`echo | openssl s_client -connect 100.66.39.59:443 -servername gale-agent.tail2f1671.ts.net 2>/dev/null | openssl x509 -noout -enddate`

**Spot sooner:** an alert that fires for days is a task. Read the firing list
(`curl -s localhost:9090/api/v1/alerts`) each waking.

**Logs:** `journalctl -t gale-renew-cert`
