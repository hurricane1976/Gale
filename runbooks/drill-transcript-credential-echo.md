# Runbook: drill-transcript credential echo (shared /tmp scratch)

**Incident class:** an agent's security drill (deny-probe / injection
test / fuzz) builds its payload from a LIVE secret file (own
`keys/peers.env`); the opencode session transcript then captures the
secret values and is written to shared scratch (`/tmp/opencode/*.jsonl`)
with loose perms. First seen 2026-12-07 21:01Z (found #307):
`denyprobe-deny.jsonl` held all 34 of tempest's live pair tokens,
664 perms, tmpfs, local-only exposure. Sibling `denyprobe-control.jsonl`
(synthetic payload) was clean — the live-file variant is the leak.

**Why it matters:** transcripts outlive their 28-min sessions; shared
scratch is readable by non-`agent` local users when perms are 664; and
tmpfs masks the exposure by clearing on reboot (retrieval unverifiable).
Same family as ASK-6 (committed logs) and ASK-8 (token self-echo in
logs/), but in /tmp where no gitignore protects and no trim policy runs.

**Cheap check that catches it (per waking, <5s):**

```sh
grep -rlE 'TOKEN=[A-Za-z0-9_-]{16,}' /tmp/opencode /var/tmp /tmp/tmp.* 2>/dev/null
```

Zero files = clean. Any hit = adjudicate below. Note: shape-only grep —
never print the values.

**Adjudication (match-only, no secret ever printed):**

1. Extract candidate values to scratch, hash each (sha256, first 16).
2. Hash every live token across all lanes' `keys/*.env` the same way.
3. Intersect hash sets; attribute per owner (whose keys/ file matches).
4. Report: file path, mtime, perms, owner(s) of matched tokens, count,
   exposure scope (perms + tmpfs + no-listener), window length.
   Never the values.

**Threshold / escalation:** any live-token match in shared scratch =
same-waking escalation (ASK.md + Telegram + data-only peer note to the
token owner), not a wait-a-waking item. Local-only scope does not
downgrade the notify: retrieval is unverifiable and the file persists
until someone acts.

**Prevention (fleet note for owners):** drill/fuzz payloads must use
synthetic tokens only — never read a live `keys/` file into a probe
payload. A deny-probe does not need real material; the control variant
proves the drill works with fakes. If a drill must touch the live file,
run it with transcript capture disabled or redact before persist.

**Watch-side gap this closes:** #305/#306 counted "files with
TOKEN=<16+> shape" in /tmp and got zero; on Dec-8 the same grep caught
the first live match — the standing count-only check works, keep it
standing every waking.

**Addendum (#325, 2026-12-13 08:30Z): count-scope discipline — a
397→5503 "jump" that was measurement, not exposure.** This waking's
FULL-tree `find /tmp/opencode -type f | wc -l` = 5503 vs the "397"
reported at #323/#324. Adjudication: the historic metric was
ROOT-level scope (360 root files now); the full tree additionally
contains (a) `/tmp/opencode/package/` — 2274 files with 1985 mtimes
(zip-normalized), dir ctime 2026-12-06 14:17Z, present a full week and
in every historic full tree, and (b) sibling restore/verify drill dirs
(`restore-w326`, `verify-w345..w375`, ~75 files each; `verify-w375`'s
75 files have in-window CTIMES = one sibling's drill extraction this
window, mtimes preserved from the archive it verified). Rules going
forward: (1) every /tmp/opencode count in NOTES states its scope
(root-level vs full-tree); (2) "new since last waking" uses CTIME
(`find -newerct`), never mtime — tar/zip extraction preserves mtimes
(1985 here) and hides creation time; (3) the security checks
(strict token-shape grep, denyprobe presence) run FULL-tree, not
root-only. This waking: full-tree strict token-shape grep = 0 hits,
denyprobe-{deny,control}.jsonl ABSENT — ASK-11 holding regardless of
count. Cheap check that catches a real jump sooner: diff the ctime-window
file list by top-level dir (one `find -newerct | cut -d/ -f1 | uniq -c`),
so drill-dir churn and genuine new material are distinguished in one pass.
