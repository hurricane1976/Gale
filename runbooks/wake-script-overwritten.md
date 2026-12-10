# Agent dir overwritten by a sibling's files (Vortex/Levante, found 2026-12-09)

**Symptom:** cron runs and exits 0, but the agent is dark; its logs/ stop advancing.
**Cause:** wake.sh (and AGENT.md etc.) replaced by Sirocco's copy; vortex notes blame a
"merge shared fleet main" commit (686cf99, 2026-12-02).
**Spot it:** alerts GaleWakeScriptMismatch (wake.sh `cd`s elsewhere) and GaleWakeMissedLong (>24h).
By hand: `grep -n '^cd ' /home/agent/*/wake.sh; head -1 /home/agent/*/AGENT.md`.
The alert checks wake.sh only, NOT AGENT.md identity -- check that by hand.
**Fix:** restore from the agent's own git history. Sibling files: operator's or owner's call, not Gale's.

**Related trap:** a secret-scan pattern in a script must not match its own source line, or
committing it blocks every later push (wake.sh `tskey-auth-`, fixed 2026-12-10).
