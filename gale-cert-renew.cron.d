# Gale: renew the nginx TLS cert (see ~agent/agent/renew_cert.sh)
SHELL=/bin/sh
PATH=/usr/sbin:/usr/bin:/sbin:/bin
37 4 * * * root /usr/local/sbin/gale-renew-cert 2>&1 | logger -t gale-renew-cert
