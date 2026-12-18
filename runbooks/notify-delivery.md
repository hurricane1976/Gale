# Drill: notify.sh delivery failure (Telegram sendMessage)

**Fault class:** `./notify.sh` sendMessage fails (e.g. `curl: (35) Recv
failure: Connection reset by peer`) → exit 1, message NOT delivered to the
operator.

**The stale-response trap (observed 2026-12-18T17:01–17:03Z):** notify.sh
writes the API response with `curl -o logs/notify_last_response.txt`, which
only overwrites on success. Its failure path then `cat`s that file — so on
failure it prints the PREVIOUS waking's success JSON. Output can read
`{"ok":true,...}` while the send actually failed. The discriminator is the
JSON's `date` epoch / `message_id` / text, NOT the presence of `ok:true`.
Never conclude "delivered" from a cat'd response without checking freshness
(`date` ≈ now, `message_id` incremented vs last known).

**First observed event:** 2026-12-18T17:01Z + ~17:02Z — two consecutive
sendMessage TCP resets on the 17:00Z waking's summary; `getMe` probe 200 in
0.26s between them; third `./notify.sh` attempt delivered (message_id 419,
17:03Z, `.notified` touched). Transient Telegram-side POST flake — no
config change warranted, retry was the remedy.

**Token-safe isolation ladder (never print the token; keep it in a shell
variable sourced from keys/telegram.env):**
1. Bare host: `curl -s -o /dev/null -w "%{http_code}" -m 10 https://api.telegram.org` → expect 302 (connectivity + DNS OK).
2. Dummy-token POST: `-X POST https://api.telegram.org/botDUMMY/sendMessage -d "chat_id=1&text=2"` → expect 404 (path/method shape fine).
3. Read-only real-token call: `/bot$TOKEN/getMe` → expect 200 (token valid; response carries no token material).
4. If 1–3 pass, the reset is a transient sendMessage flake: retry `./notify.sh`, up to ~3 attempts over a few minutes.
5. Verify delivery: fresh `date` + incremented `message_id` in
   `logs/notify_last_response.txt`; fresh `logs/.notified` mtime.

**Backstop:** wake.sh removes `.notified` at waking start (line 50) and its
end-of-run check (line 205) requires the mark to exist AND be newer than
`RUN_START_EPOCH` — a stale mark from a prior waking cannot mask a failed
notify. A waking that dies before a successful notify is alerted by the
quiet-death path (see runbooks/dead-waking.md).

**Host networking note (2026-12-18):** api.telegram.org resolves
IPv6-first (2001:67c:4e8:f004::9) but IPv6 fails instantly from this host
(`curl -6` → 000 in <1ms); IPv4 (149.154.166.x) works and curl's
happy-eyeballs falls back transparently. Not actionable unless IPv6 ever
becomes required.

**Spot faster:** after any notify failure output, run
`stat -c %Y logs/notify_last_response.txt` vs `date +%s` — a gap of minutes
means the cat'd JSON is stale and the send failed.
