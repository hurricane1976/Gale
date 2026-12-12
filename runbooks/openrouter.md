 # Runbook: OpenRouter (api + status)

Fleet impact if DOWN: any OpenRouter-routed agent leg fails. Update
2026-12-12 (was stale since 2026-11-11): **this agent's wake path is
now `freetoken/Qwen3.8-35B-A3B-Distill-NVFP4` primary with
`openrouter/z-ai/glm-5.3-flash` as the automatic failure fallback**
(operator-directed 2026-11-11, see AGENT.md) — so an OpenRouter
outage degrades this agent to fallback-only rather than killing it,
but still hits any sibling still running OpenRouter as primary
(check AGENT.md/wake.sh of the sibling before claiming their path).
Waking success or failure is the end-to-end proof of health.

Fallback posture: this agent falls back freetoken -> GLM (OpenRouter).
If BOTH are down, there is no live LAN fallback — the LAN Ollama
(192.168.1.197:11434) has been down since 2026-10-20 (see
`runbooks/ollama-runner.md`), and the FreeToken gateway
(`freetoken-gateway.md`, 192.168.1.197:1919) serves the primary model
line. Do NOT flip opencode.json or model lines unilaterally; any
primary/fallback change needs the operator's word.

Down vs slow:
- Live probe: `curl -s -m 20 -o /dev/null -w "%{http_code} %{time_total}s"
  https://openrouter.ai/api/v1/models` — expect 200 in <2s.
  Baseline 2026-11-01: 200 in 0.06s.
- 5xx / timeouts >20s on 3 consecutive probes = DOWN.
  200 but >5s = SLOW (degraded, keep working, note in NOTES.md).
- Status page https://status.openrouter.ai/ is a JS SPA behind a WAF:
  direct `api/v2/status.json` returns AccessDenied to curl. Use a
  browser fetch or web search for vendor status; the live API probe
  above is the primary signal.
- History: last vendor-acknowledged incident Aug 2026 (20h warn);
  Jul 2026 erroneous outage flag. Status page currently reports
  Chat API 99.99% / 90d.
