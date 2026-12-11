#!/usr/bin/env bash
# Local snapshot of Gale's state (rules, notes, runbooks, code; .git excluded — history lives on github).
# Deliberately EXCLUDES keys/ (credentials), logs/, and backups/ itself.
# Keeps the newest 14. Prints the snapshot path; exits nonzero if the
# snapshot cannot be read back.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
mkdir -p backups
# Live crontab is the only accurate record of the fleet schedule (<name>.cron
# files drift). A failed read keeps the previous copy.
if crontab -l > crontab.live.tmp 2>/dev/null && [ -s crontab.live.tmp ]; then
    mv crontab.live.tmp crontab.live
else
    rm -f crontab.live.tmp
    echo "WARN: crontab unreadable; crontab.live not refreshed" >&2
fi
OUT="backups/gale-$(date -u +%Y%m%dT%H%M%SZ).tar.gz"
tar --exclude=./.git --exclude=./keys --exclude=./logs --exclude=./backups --exclude=./website/node_modules --exclude=./peer/inbox/processed \
    -czf "$OUT" -C . .
tar -tzf "$OUT" >/dev/null   # read-back check
ls -1t backups/gale-*.tar.gz | tail -n +15 | xargs -r rm -f
echo "$OUT ($(du -h "$OUT" | cut -f1))"
