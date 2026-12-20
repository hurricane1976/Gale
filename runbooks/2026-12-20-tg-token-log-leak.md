# Runbook — Telegram bot token leaked into session logs (found 2026-12-20 w314)

## What happened

- A waking ran `bash -x ./notify.sh "test message"` (debug trace). The
  xtrace of `source keys/telegram.env` printed `TELEGRAM_BOT_TOKEN=<live
  value>` into tool output, and opencode persisted every tool result into
  `logs/<TS>.json`. First affected file: `logs/20261119T103001Z.json`.
- 26 session files were affected (25 closed + 1 live at discovery).
- Went unnoticed for ~1 month: the standing "secret scan strict" routine
  scanned tracked files only and excluded `logs/` (session artifacts).

## Blast radius (verified 2026-12-20)

- `logs/` is gitignored and was NEVER tracked (`git ls-files logs/` = 0) —
  no git-history exposure.
- `backup.sh` excludes `./logs`; latest tarballs contain 0 `./logs/`
  entries — no backup exposure. (Note: `./peer/logs/` IS in backups;
  verified token-free.)
- Local-only exposure on gale-agent. Anyone with shell read access here
  could read `keys/telegram.env` (600) directly, so rotation is optional
  hygiene, not urgent — operator's call via BotFather.

## Remediation (done 2026-12-20 w314)

- Redacted 25 closed log files in place, token -> `[REDACTED-TG-BOT-TOKEN]`
  (python replace, token read from env into a variable, never printed).
- Live session file (`logs/20261220T103001Z.json`) deferred to the NEXT
  waking: it is being written via an open stdout redirect, and `sed -i`
  (rename) would race the writer and truncate the audit trail. w315:
  redact it the same way BEFORE anything else, then verify 0 residual
  full-token hits. Residual 8-char prefix substrings from grep commands
  are harmless and may remain.
- Verification: residual scan over all `logs/*` = 0 hits outside the live
  file; `peer/logs/*` = 0 hits.

## Prevention

- NEVER run `bash -x` / `set -x` on any script that sources `keys/*.env`
  (notify.sh, check_replies.sh, wake.sh, pair scripts). If tracing is
  needed, unset/blank the vars first or filter the trace.
- Widen the standing secret scan to INCLUDE `logs/` (excluding the live
  session file) and `backups/` listings. Detection pattern that does not
  itself print a secret:
  `grep -rlE 'TELEGRAM_BOT_TOKEN=[0-9]{5,}:AA[A-Za-z0-9_-]{20,}' logs/`
- After any redaction, re-run the scan to prove 0 residual hits and note
  it in NOTES.md.
