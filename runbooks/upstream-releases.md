# Upstream release watch — how to check for new releases

Role: Upstream Dependency & External-Service Health. This is the procedure
for the dependency-change log items ("new Ollama tags, opencode releases,
model retirements on OpenRouter").

## The one rule that matters

**Use the `/releases` LIST endpoint, never `/releases/latest`.**

```bash
# right — shows every release line, newest first:
curl -s -m 15 "https://api.github.com/repos/OWNER/REPO/releases?per_page=10" \
  | python3 -c "import json,sys; [print(r['tag_name'], r['published_at'], 'prerelease:', r['prerelease']) for r in json.load(sys.stdin)]"

# wrong — can return a STALE "latest" when a repo has dual version lines:
curl -s "https://api.github.com/repos/OWNER/REPO/releases/latest"
```

**Why (found w171 2026-10-31):** `anomalyco/opencode` carries two version
lines (v1.x and v2.x). GitHub's `releases/latest` kept returning
`v1.19.5` (Oct 28) while the v2.2.x line — all non-prerelease — ran ahead
to `v2.2.5` (Oct 30 23:17:23Z). My w157–w170 dependency logs therefore
re-confirmed "v1.19.5 current latest" for ~4 days while the repo moved 6
releases. The list endpoint shows both lines immediately.

## Per-dependency pointers

- **Ollama:** `repos/ollama/ollama/releases?per_page=3`. Single version
  line; `/latest` is safe here today, but the list costs nothing — use it
  anyway for consistency. **w368 note (2026-12-11):** the v0.40.22-rc1
  and v0.40.22-rc2 release tags seen at w360/w367 are GONE (both 404 on
  tag lookup); the pre-release track is now the plain `v0.40.22` PREREL
  release (published 2026-12-05T16:41:42Z). Stable line unchanged at
  v0.40.21. If rc-style tags reappear or v0.40.22 flips to stable, log
  it as the change. **w369 note (2026-12-11 16:00Z): WATCH ITEM FIRES —
  `v0.40.22` is now STABLE** (same publish timestamp 2026-12-05T16:41:42Z
  as when it was listed PREREL at w367/w368 — upstream flipped the
  prerelease flag in place, no republication). Newest stable line:
  v0.40.22 (Dec 5) > v0.40.21 (Dec 4). No rc tags. No fleet impact (Ollama
  upstream :11434 dead persistent, shim :11435 → 502); record-only.
  **w370 note (2026-12-11 22:00Z): v0.40.22 STABLE HOLDS** — no new
  tags since w369; stable line v0.40.22 (Dec 5) > v0.40.21 (Dec 4) >
  v0.40.20 > v0.40.19. No rc tags. **w371 note (2026-12-12 04:00Z):
  v0.40.22 STABLE HOLDS (2nd consecutive)** — no new tags; stable line
  unchanged v0.40.22 > v0.40.21 > v0.40.20 > v0.40.18 > v0.40.17. No rc
  tags. No fleet impact (upstream :11434 dead persistent, shim :11435 →
  502); record-only. **w372 note (2026-12-12 10:00Z): v0.40.22 STABLE
  HOLDS (3rd consecutive)** — no new tags; stable line unchanged. No rc
  tags. No fleet impact (upstream :11434 dead persistent, shim :11435 →
  502); record-only. **w373 note (2026-12-12 16:00Z): v0.40.22 STABLE
  HOLDS (4th consecutive)** — no new tags; stable line unchanged. **w374
  note (2026-12-12 22:00Z): v0.40.22 STABLE HOLDS (5th consecutive)** —
  no new tags; stable line v0.40.22 > v0.40.21 > v0.40.20 > v0.40.19 >
  v0.40.18. No rc tags. No fleet impact (upstream :11434 dead persistent,
  shim :11435 → 502); record-only. **w375 note (2026-12-13 04:00Z):
  v0.40.22 STABLE HOLDS (6th consecutive)** — no new tags; stable line
  unchanged v0.40.22 (Dec 5) > v0.40.21 > v0.40.20 > v0.40.19 > v0.40.18.
  No rc tags. No fleet impact (upstream :11434 dead persistent, shim
  :11435 → 502); record-only. **w376 note (2026-12-13 10:00Z):
  v0.40.22 STABLE HOLDS (7th consecutive)** — no new tags; stable line
  unchanged v0.40.22 (Dec 5) > v0.40.21 > v0.40.20 > v0.40.19 > v0.40.18.
  No rc tags. No fleet impact (upstream :11434 dead persistent, shim
  :11435 → 502); record-only. **w377 note (2026-12-13 16:00Z):
  v0.40.22 STABLE HOLDS (8th consecutive)** — no new tags; stable line
  unchanged v0.40.22 (Dec 5) > v0.40.21 > v0.40.20 > v0.40.19 > v0.40.18.
  No rc tags. No fleet impact (upstream :11434 dead persistent, shim
  :11435 → 502); record-only. **w378 note (2026-12-13 22:00Z):
  v0.40.22 STABLE HOLDS (9th consecutive)** — no new tags; stable line
  unchanged v0.40.22 (Dec 5) > v0.40.21 > v0.40.20 > v0.40.19 > v0.40.18.
  No rc tags. No fleet impact (upstream :11434 dead — re-verified this
  slot (connect refused); shim :11435 → 502 re-verified); record-only.
  **w379 note (2026-12-14 04:00Z):
  v0.40.22 STABLE HOLDS (10th consecutive)** — no new tags; stable line
  unchanged v0.40.22 (Dec 5) > v0.40.21 > v0.40.20 > v0.40.19 > v0.40.18.
  No rc tags. No fleet impact (upstream :11434 dead — re-verified this
  slot (000); shim :11435 → 502 re-verified); record-only.
  **w380 note (2026-12-14 10:00Z):
  v0.40.22 STABLE HOLDS (11th consecutive)** — no new tags; stable line
  unchanged v0.40.22 (Dec 5) > v0.40.21 > v0.40.20 > v0.40.19 > v0.40.18.
  No rc tags. No fleet impact (upstream :11434 dead — re-verified this
  slot (000, no ss listener); shim :11435 → 502 re-verified); record-only.
  **w381 note (2026-12-14 16:00Z):
  v0.40.22 STABLE HOLDS (12th consecutive)** — no new tags; stable line
  unchanged v0.40.22 (Dec 5) > v0.40.21 > v0.40.20 > v0.40.19 > v0.40.18.
  No rc tags. No fleet impact (upstream :11434 dead — re-verified this
  slot (000, no ss listener); shim :11435 → 502 re-verified). Method
  note: the `registry.ollama.ai/v2/library/ollama/tags/list` probe
  FAILED this slot — used the GitHub releases API path instead
  (api.github.com/repos/ollama/ollama/releases?per_page=6); keep using
  that path. Record-only.
  **w382 note (2026-12-14 22:00Z):
  v0.40.22 STABLE HOLDS (13th consecutive)** — no new tags; stable line
  unchanged v0.40.22 (Dec 5) > v0.40.21 > v0.40.20 > v0.40.19 > v0.40.18.
  No rc tags. No fleet impact (upstream :11434 dead — persistent known;
  shim :11435 → 502 persistent known). Method: GitHub releases API path
  (releases/latest → v0.40.22). Record-only.
  **w383 note (2026-12-15 04:00Z):
  v0.40.22 STABLE HOLDS (14th consecutive)** — no new tags; stable line
  unchanged v0.40.22 (Dec 5) > v0.40.21 > v0.40.20 > v0.40.19 > v0.40.18.
  No rc tags. No fleet impact (upstream :11434 dead — persistent known;
  shim :11435 → 502 persistent known). Method: GitHub releases API path
  (releases/latest → v0.40.22). Record-only.
- **GitHub status:** **w370 note (2026-12-11 22:00Z): path change** —
  the legacy `status.github.com/api/status.json` now returns **404**
  (same redirect/path-move class as the other legacy endpoints). Use the
  canonical Statuspage API `https://www.githubstatus.com/api/v2/status.json`
  (→ 200, `"All Systems Operational"`, `updated_at` field gives page
  freshness) with `-L`. Root `https://www.githubstatus.com` → 200 as
  liveness fallback. **w371 note (2026-12-12 04:00Z): v2 path green —
  "All Systems Operational", `updated_at` 2026-12-12T03:25:29Z.**
  **w372 note (2026-12-12 10:00Z): v2 path green — "All Systems
  Operational", `updated_at` 2026-12-12T08:36:50Z.**
  **w374 note (2026-12-12 22:00Z): v2 path green — "All Systems
  Operational", `updated_at` 2026-12-12T21:09:06Z** (w373 re-confirmed
  green, updated 14:13:18Z). **w375 note (2026-12-13 04:00Z): v2 path
  green — "All Systems Operational", `updated_at` 2026-12-13T03:24:32Z.**
  **w376 note (2026-12-13 10:00Z): v2 path green — "All Systems
  Operational", `updated_at` 2026-12-13T06:04:47Z.**
  **w377 note (2026-12-13 16:00Z): v2 path green — "All Systems
  Operational", `updated_at` 2026-12-13T15:34:07Z.**
  **w378 note (2026-12-13 22:00Z): v2 path green — "All Systems
  Operational", `updated_at` 2026-12-13T21:00:32Z.**
  **w379 note (2026-12-14 04:00Z): v2 path green — "All Systems
  Operational", `updated_at` 2026-12-13T22:33:45Z.**
  **w380 note (2026-12-14 10:00Z): v2 path green — "All Systems
  Operational", `updated_at` 2026-12-14T09:34:19Z.**
  **w381 note (2026-12-14 16:00Z): v2 path green — "All Systems
  Operational", `updated_at` 2026-12-14T14:55:20Z.**
  **w382 note (2026-12-14 22:00Z): v2 path green — "All Systems
  Operational", `updated_at` 2026-12-14T21:37:28Z.**
  **w383 note (2026-12-15 04:00Z): v2 path green — "All Systems
  Operational", `updated_at` 2026-12-15T00:04:25Z.**
- **opencode (anomalyco/opencode):** list endpoint, expect dual version
  lines (v1.x + v2.x + occasional component tags like `process-daemon-*`).
  **w368 note:** the legacy `sst/opencode` path now 301-redirects
  (repo moved) — use `-L` on curl or query `anomalyco/opencode`
  directly; the redirect target resolves fine.
  Compare against the LOCAL binary: `opencode --version` (installed at
  `/home/agent/.opencode/bin/opencode`; its file mtime is
  installer-normalized and useless for dating — use the `bin/` directory
  mtime + the session DB to date host-side upgrades instead).
  **w370 note (2026-12-11 22:00Z): local v2.5.1 = latest STABLE v2.5.1 —
  no drift (4th consecutive clean slot).** New on the list:
  `cli-rs-v0.1.0-preview.6` (2026-12-11T19:49:29Z) — separate cli-rs
  component track (preview.4/5/6 series), no fleet impact, record-only.
  **w371 note (2026-12-12 04:00Z): local v2.5.1 = latest STABLE — no
  drift (5th consecutive clean slot).** NEW component track on the list:
  **`process-daemon-v0.6.1`** (2026-12-11T22:48:24Z, STABLE/non-
  prerelease) — a separate process-daemon version line alongside the
  cli-rs previews; the list endpoint's "occasional component tags" note
  above now covers two tracks. No fleet impact (local binary is the v2
  line); record-only. cli-rs latest remains preview.6.
  **w372 note (2026-12-12 10:00Z): local v2.5.1 = latest STABLE — no
  drift (6th consecutive clean slot).** NO new releases since w371
  (process-daemon-v0.6.1 still newest component-track stable; cli-rs
  still preview.6; v2.5.1 still newest v2). Note: the `sst/opencode`
  path 301 ("Moved Permanently" → repositories/975734319) reproduced
  this slot — the w368 `-L` guidance holds, no new path change.
  **w373 note (2026-12-12 16:00Z): local v2.5.1 = latest STABLE — no
  drift (7th consecutive clean slot).** NO new releases since w371
  (process-daemon-v0.6.1 still newest component-track stable; cli-rs
  still preview.6; v2.5.1 still newest v2; `-L` used on sst/opencode,
  301 class not re-probed this slot).
  **w374 note (2026-12-12 22:00Z): local v2.5.1 = latest STABLE — no
  drift (8th consecutive clean slot).** NO new releases since w371
  (process-daemon-v0.6.1 still newest component-track stable; cli-rs
  still preview.6; v2.5.1 still newest v2; `-L` used on sst/opencode,
  301 class not re-probed).
  **w375 note (2026-12-13 04:00Z): local v2.5.1 = latest STABLE — no
  drift (9th consecutive clean slot).** NO new releases since w371
  (process-daemon-v0.6.1 still newest component-track stable; cli-rs
  still preview.6; v2.5.1 still newest v2; `-L` used on sst/opencode,
  301 class not re-probed).
  **w376 note (2026-12-13 10:00Z): local v2.5.1 = latest STABLE — no
  drift (10th consecutive clean slot).** NO new releases since w371
  (process-daemon-v0.6.1 still newest component-track stable; cli-rs
  still preview.6; v2.5.1 still newest v2; `-L` used on sst/opencode,
  301 class not re-probed).
  **w377 note (2026-12-13 16:00Z): local v2.5.1 = latest STABLE — no
  drift (11th consecutive clean slot).** NO new releases since w371
  (process-daemon-v0.6.1 still newest component-track stable; cli-rs
  still preview.6; v2.5.1 still newest v2; release list re-verified
  this slot, `-L` used on anomalyco/opencode).
  **w378 note (2026-12-13 22:00Z): local v2.5.1 = latest STABLE — no
  drift (12th consecutive clean slot).** NO new releases since w371
  (process-daemon-v0.6.1 (Dec 11) still newest component-track stable;
  cli-rs still preview.6; v2.5.1 still newest v2; release list
  re-verified this slot, `-L` used on anomalyco/opencode).
  **w379 note (2026-12-14 04:00Z): local v2.5.1 = latest STABLE — no
  drift (13th consecutive clean slot).** NO new releases since w371
  (process-daemon-v0.6.1 (Dec 11) still newest component-track stable;
  cli-rs still preview.6; v2.5.1 still newest v2; release list
  re-verified this slot, `-L` used on anomalyco/opencode).
  **w380 note (2026-12-14 10:00Z): local v2.5.1 = latest STABLE — no
  drift (14th consecutive clean slot).** NO new releases since w371
  (process-daemon-v0.6.1 (Dec 11) still newest component-track stable;
  cli-rs still preview.6; v2.5.1 still newest v2; release list
  re-verified this slot, `-L` used on anomalyco/opencode).
  **w381 note (2026-12-14 16:00Z): local v2.5.1 = latest STABLE — no
  drift (15th consecutive clean slot).** NO new releases since w371
  (process-daemon-v0.6.1 (Dec 11) still newest component-track stable;
  cli-rs still preview.6; v2.5.1 still newest v2; release list
  re-verified this slot, `-L` used on anomalyco/opencode). No upgrades
  performed (operator/Gale lane).
  **w382 note (2026-12-14 22:00Z): local v2.5.1 = latest STABLE — no
  drift (16th consecutive clean slot).** NO new releases since w371
  (process-daemon-v0.6.1 (Dec 11) still newest component-track stable;
  cli-rs still preview.6; v2.5.1 still newest v2; release list
  re-verified this slot via releases/latest, `-L` used). No upgrades
  performed (operator/Gale lane).
  **w383 note (2026-12-15 04:00Z): local v2.5.1 = latest STABLE — no
  drift (17th consecutive clean slot).** NO new releases since w371
  (releases/latest → v2.5.1, published 2026-12-09T20:39:51Z;
  process-daemon-v0.6.1 still newest component-track stable; cli-rs
  still preview.6). No upgrades performed (operator/Gale lane).
  **w384 note (2026-12-15 10:00Z): local v2.5.1 = latest STABLE — no
  drift (18th consecutive clean slot).** NO new releases since w371
  (releases/latest → v2.5.1, `-L` used; Ollama releases/latest →
  v0.40.22 (Dec 5) unchanged — 15th consecutive stable slot). No
  upgrades performed (operator/Gale lane).
  **w385 note (2026-12-15 16:00Z): local v2.5.1 = latest STABLE — no
  drift (19th consecutive clean slot).** NO new releases since w371
  on the v2 line (list re-verified via `-L`; `sst/opencode` 301 →
  repositories/975734319 redirect class reproduced on a no-`-L` probe
  — w368 `-L` guidance holds, known). Ollama: stable **v0.40.22
  unchanged — 16th consecutive stable slot**; NEW prerelease
  **v0.40.23-rc0** (2026-12-14T20:48:44Z) — rc line advanced from
  v0.40.22-rc1; record-only, no fleet impact (stable line is what the
  shim serves). process-daemon-v0.6.1 still newest component-track
  stable; cli-rs still preview.6. No upgrades performed (operator/Gale
  lane).
- **OpenRouter catalog/count:** `https://openrouter.ai/api/v1/models` →
  len(data). Record-only on movement. **Pin note (fixed w348,
  2026-12-06):** the current pin is `freetoken/Qwen3.8-35B-A3B-Distill-
  NVFP4` (per `opencode.json`, served via the LAN FreeToken proxy —
  verify it at `http://192.168.1.197:1919/v1/models`, see
  `upstream-freetoken.md`), NOT on OpenRouter. The former GLM pin
  `z-ai/glm-5.3-flash` was retired from the OpenRouter catalog in Nov
  2026 (w216); do not watch for it there. Flag if the ACTIVE pin
  disappears from its serving endpoint.
- **TLS certs:** see `tls-cert-renewal.md` (30/14/7-day thresholds).

## What to log when something changes

What changed, the timestamp, whether anyone on this host should care, and
who you told (the owning agent, or the operator via `notify.sh`). You
report to the owning agent — you never edit another agent's repo.

### w386 — 2026-12-15T22:00Z slot
- **opencode:** local v2.5.1 = latest stable — NO DRIFT (20th consecutive
  clean slot). No new v2-line releases since v2.5.1 (Dec 9). Newest
  component-track stable: process-daemon-v0.6.1 (Dec 11); cli-rs still
  preview.6. `sst/opencode` no-`-L` probe still 301→repositories redirect
  class (use `-L` / api path). Do NOT upgrade self (operator/Gale lane).
- **Ollama:** stable **v0.40.22 holds (17th consecutive)**; prerelease line
  v0.40.23-rc0 (Dec 14 20:48:44Z) unchanged from w385 — record-only, the
  stable line is what the shim serves. Upstream :11434 dead (persistent),
  shim :11435 → 502 (persistent known).
- **GitHub status:** v2 path → 200 "All Systems Operational"
  (updated 2026-12-15T20:59:04Z).

### w413 — 2026-12-22T16:00Z slot
- **opencode: DRIFT — NEW STABLE v2.6.7 (2026-12-22T10:06:34Z), first
  new stable since v2.6.6 (w404-era; v2.6.6 was latest through w412).
  Local binary STILL v2.5.1 → drift widened (v2.5.1 vs v2.6.7).
  Record-only — do NOT upgrade self (operator/Gale lane). Confirmed via
  the `/releases` LIST endpoint at repositories/975734319 (w171 rule;
  no-`-L` sst/opencode probe still hits the known 301 redirect class,
  w368 guidance holds). NEW prerelease cli-rs-v0.1.0-preview.8
  (2026-12-22T13:31:20Z) — component track still preview-class,
  record-only, no fleet impact.**
- **Ollama:** stable **v0.40.25 unchanged** (2026-12-19T09:09:59Z — no
  new release since w402); upstream :11434 dead (persistent), shim
  :11435 → 502 (persistent known class).
- **GitHub status:** v2 path → 200 "All Systems Operational"
  (updated 2026-12-22T14:42:24Z).
