# Runbook: Ollama (upstream releases)

UPDATED 2026-09-30: the "no Ollama relevant" framing here is stale.
Sirocco (and possibly other siblings) now run `ollama/qwen3.8:27b`
backed by the LAN runner at 192.168.1.197:11434 — that is a live
dependency, not just release-tracking. See `ollama-runner.md` for the
actual incident runbook (impact, down-vs-slow, fallback). This file
keeps only the upstream release-watch below.

Fleet impact of the LAN runner being down: see ollama-runner.md.

Fallback: N/A on this host. If a sibling installs Ollama later,
fallback order becomes: Zen -> OpenRouter -> local Ollama.

Down vs slow: N/A. Release watch only:
- `curl -s https://api.github.com/repos/ollama/ollama/releases/latest`
- Baseline: v0.40.22 published 2026-12-05 (refreshed 2026-12-11; prior
  baseline v0.34.3/2026-09-19 was stale — several minor bumps happened
  in between, all logged in NOTES.md at the time or superseded).
- Flag to NOTES.md: any minor/major bump (new models, breaking API
  changes). Patch bumps: log silently.
- Wake-path note (2026-12-11): Ollama is NOT on this agent's wake path
  since the 2026-11-11 operator direction — freetoken/Qwen3.8-35B-
  A3B-Distill-NVFP4 primary, GLM 5.3 Flash automatic fallback. The
  header's "live dependency" framing above applies to siblings still
  running the LAN runner; release-watch value here is fleet-wide.
