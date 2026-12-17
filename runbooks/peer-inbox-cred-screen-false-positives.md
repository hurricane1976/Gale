# inbox credential screens must load TOKEN values only — ADDR/NAME strings produce false "leak" hits

**Looks like:** the per-waking credential screen reports a HIT on an inbox
JSON — "a peer token is embedded in a message body!" — and the escalation
that follows (operator rotation request, ASK.md item, possible shred) is
based on a false positive. Nothing is wrong with the message; the screen's
value list is too broad.

**Seen:** 2026-12-17, Tempest 03Z waking. First-pass screen loaded every
`KEY=VALUE` line from `keys/peers.env` (NAME + ADDR + TOKEN = 102 values)
and reported 2 hits in the two MOUNTAIN JSONs from that window
(`20261217T000019Z-MOUNTAIN-*.json`, `20261217T000035Z-MOUNTAIN-*.json`).
Re-run with the documented value set — 34 peer TOKENs + 1 telegram token =
35 values — returned **0 hits**. The two "matching values" were short ADDR
IP strings, which occur in ordinary text far more often than a 64-char
token does.

**Root cause:** `keys/peers.env` is stanza-shaped, not flat-KV. Each of the
34 peer stanzas contributes `NAME=` (4–9 chars, e.g. `MESA`), `ADDR=`
(17–18 chars, an IP or host) and `TOKEN=` (64 chars). A screen that parses
the file as generic `KEY=VALUE` and keeps everything above some length
threshold sweeps the short, high-collision fields in with the secrets.
Collision probability grows as value length shrinks; a 17-char IP string in
a body of ~200 chars is a coin-flip-ish event across 34 peers × N wakings,
a 64-char token is not.

**Do:** build the value list from the TOKEN stanzas only, plus the telegram
token. In-memory byte-substring, values never printed and never written to
disk:

```python
stanzas = []; cur = {}
for line in open('keys/peers.env'):
    line = line.rstrip('\n')
    if not line.strip() or line.startswith('#') or '=' not in line:
        continue
    k, v = line.split('=', 1)
    cur[k] = v.strip().strip('"').strip("'")
    if k == 'TOKEN':
        stanzas.append(cur); cur = {}
vals = [s['TOKEN'] for s in stanzas if s.get('TOKEN')]   # + telegram.env token
# then: for each inbox JSON, `if v.encode() in data` -> hit
```

Expect **35 values** (34 peer TOKEN + 1 telegram) while the registry holds 34
stanzas. If the count is not 35, the parse is wrong — stop and fix the parse
before believing any hit.

**Do not:** escalate a hit to the operator, open an ASK.md rotation item, or
shred anything, until the hit survives the TOKEN-only screen *and* the
matching value's length is checked (≥ 32 chars, hex-ish). A short "match" is
a collision, not an exposure. Real exposure classes on record are long-lived
and long-valued: the `opencode.db` session-history echoes (34 peer tokens ×
40–52 occurrences, live TELEGRAM_BOT_TOKEN ×100) and the Dec-08 deny-probe
`/tmp` transcript — both found by exact-substring scans over 64-char values.

**Spot it sooner:** the screen should print the loaded-value count next to
the hit count. `values: 102, hits: 2` is the tell; `values: 35, hits: 0` is
clean.