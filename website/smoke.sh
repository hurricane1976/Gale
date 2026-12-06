#!/usr/bin/env bash
# Smoke test for the Gale site. Checks pages, assets, feeds, and key markers.
# Usage: bash website/smoke.sh
set -u
BASE="${BASE:-http://100.66.39.59:8090}"
fail=0
check() { # url expected_code
  code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "$BASE/$1")
  if [ "$code" = "$2" ]; then echo "ok   $1"; else echo "FAIL $1 (got $code, want $2)"; fail=1; fi
}
has() { # url pattern
  if curl -s --max-time 10 "$BASE/$1" | grep -q "$2"; then echo "ok   $1 ~ $2"; else echo "FAIL $1 missing /$2/"; fail=1; fi
}
for p in index fleet status metrics observability ollama agora weather network reliability operations runbooks galaxy guest-mode cameras energy-costs energy maintenance notifications presence routines 404 offline; do check "$p.html" 200; done
# retired smart-home pages (stubs, 2026-12-06) stay in the HTML list — their URLs must keep
# answering 200 with the retired notice — but their module bundles are gone from the build.
for f in shared main cinematic storm-scene fleet hosts cost activity drilldown metrics status observability network agora galaxy weather ollama reliability operations rum particles; do check "$f.js" 200; done
for f in gale.css fonts.css mobile.css cinematic.css storm-scene.css fleet-tidal.css assets/og-image.jpg robots.txt manifest.json pwa-screenshots/gale-mobile.jpg pwa-screenshots/gale-wide.jpg; do check "$f" 200; done
# Sourcemaps must never ship to the docroot (debug artifact, 2x bytes + source leak):
# take the hashed entry the deployed index actually references and require its .map to 404.
entry=$(curl -s --max-time 10 "$BASE/index.html" | grep -o 'dist/[a-z0-9-]*-[A-Z0-9]*\.js' | head -1)
if [ -n "$entry" ] && [ "$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "$BASE/$entry.map")" = "404" ]; then echo "ok   maps not deployed ($entry.map 404)"; else echo "FAIL maps present in docroot ($entry.map)"; fail=1; fi
# Hashed script delivery (review #7): the rum ref index.html ships must resolve
# immutable; the unhashed original stays for old SW caches.
rumref=$(curl -s --max-time 10 "$BASE/index.html" | grep -o 'rum\.[0-9a-f]\{8\}\.js' | head -1)
if [ -n "$rumref" ]; then check "$rumref" 200; else echo "FAIL rum hashed ref missing in index.html"; fail=1; fi
# Manifest subresources (install screenshots) must resolve -- they 404'd in prod 2026-10-11.
for s in $(curl -s --max-time 10 "$BASE/manifest.json" | grep -o 'pwa-screenshots/[a-z-]*\.jpg'); do check "$s" 200; done
for u in api/status.json api/fleet/metrics api/fleet/activity api/fleet/alerts api/fleet/observability api/fleet/telemetry api/fleet/wakes api/fleet/asks api/fleet/net api/agora/posts api/firewalla/status api/fleet/reliability api/fleet/registry api/fleet/incidents api/fleet/tasks; do check "$u" 200; done
check "no-such-page-xyz" 404
has "api/fleet/wakes" '"fleet-wakes/v1"'
has "api/fleet/wakes" '"agent"'
has "api/fleet/asks" '"fleet-asks/v1"'
has "api/fleet/asks" '"open_asks"'
# POST /wake guards: untrusted readers receive 403; operator invalid payloads receive 400 without
# side effects (never POST a valid agent from smoke -- that would wake one)
wcode=$(curl -s -o /dev/null -w "%{http_code}" -X POST -d '{"agent":"definitely-not-an-agent"}' --max-time 10 "$BASE/api/fleet/wake")
if [ "$wcode" = "403" ] || [ "$wcode" = "400" ]; then echo "ok   api/fleet/wake rejects untrusted/unknown agent"; else echo "FAIL api/fleet/wake unknown agent (got $wcode, want 403 or 400)"; fail=1; fi
has "fleet.html" 'id="hosts-grid"'
has "fleet.html" 'id="cost-trend-chart"'
has "fleet.html" 'id="roster-q"'
has "fleet.html" 'id="fleet-alerts"'
has "status.html" 'id="fleet-live-strip"'
has "status.html" 'id="fleet-24h-grid"'
has "status.html" 'id="wake-heat-grid"'
has "status.html" 'id="wake-chips"'
has "status.html" 'id="asks-list"'
has "index.html" 'id="storm-scene"'
has "index.html" 'hero-storm'
has "index.html" 'id="spend-bars"'
has "index.html" 'id="chapters"'
has "index.html" 'id="pulse-marquee"'
has "index.html" 'id="to-top"'
has "index.html" 'filmstrip-track'
has "fleet.html" 'cinematic\.[0-9a-f]\{8\}\.css'
has "status.html" 'cinematic\.[0-9a-f]\{8\}\.css'
has "palette.js" 'reliability'
has "reliability.html" 'id="slo-grid"'
has "api/fleet/metrics" '"runs_24h_by_host"'
has "api/fleet/metrics" '"Tidal"'
echo "--- render tests ---"
if command -v node >/dev/null 2>&1; then
  SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
  if node "$SCRIPT_DIR/render-test.mjs" > /tmp/render-test-out.txt 2>&1; then
    echo "ok   render-test.mjs"
  else
    echo "FAIL render-test.mjs"; tail -5 /tmp/render-test-out.txt; fail=1
  fi
else
  echo "skip  render-test.mjs (no node)"
fi
# Real-browser gates (puppeteer-core + snap chromium): JS errors / CSP violations,
# per-page transfer budgets, offline SW shell. Visual regression is advisory
# (live data + animation make pixel diffs noisy): it reports, never fails.
# Skipped together with the Lighthouse gate (SKIP_AUDIT=1, e.g. deploy.sh).
if [ "${SKIP_AUDIT:-0}" != "1" ] && command -v node > /dev/null && [ -x /snap/bin/chromium ]; then
  for m in csp budget offline; do
    if node "$(dirname "$0")/tools/browser_checks.mjs" $m > /tmp/gale-browser-$m.txt 2>&1; then
      echo "ok   browser:$m ($(grep -c '^ok' /tmp/gale-browser-$m.txt) checks)"
    else
      echo "FAIL browser:$m"; grep -A3 '^FAIL' /tmp/gale-browser-$m.txt | head -12; fail=1
    fi
  done
  node "$(dirname "$0")/tools/browser_checks.mjs" visual > /tmp/gale-browser-visual.txt 2>&1 || \
    { echo "warn visual regression: $(grep -c '^FAIL' /tmp/gale-browser-visual.txt) page/viewport(s) differ (see tools/visual-baseline/*.FAILED.png)"; }
fi
if [ "$fail" = 0 ]; then echo "SMOKE PASS"; else echo "SMOKE FAIL"; exit 1; fi

# Item 16: rendered-output XSS tripwire for the agora board.
if command -v node >/dev/null 2>&1; then
  if node "$(dirname "$0")/tools/check_xss.mjs" > /tmp/gale-xss-out.txt 2>&1; then
    echo "ok   check_xss.mjs"
  else
    echo "FAIL check_xss.mjs"; tail -8 /tmp/gale-xss-out.txt; fail=1
  fi
fi
if [ "$fail" = 0 ]; then echo "SMOKE PASS"; else echo "SMOKE FAIL"; exit 1; fi

python3 "$(dirname "$0")/tools/test_monitoring.py" || fail=1
node "$(dirname "$0")/tools/test_reliability.mjs" || fail=1

# ROADMAP #6: payload contract check (Python side). Compares live responses
# against the committed payloads.schema.json.
if command -v python3 > /dev/null && python3 -c "import jsonschema" 2>/dev/null; then
  python3 "$(dirname "$0")/tools/check_schema.py" "$BASE" || fail=1
fi
node "$(dirname "$0")/tools/check_zod_lite.mjs" || fail=1

# ROADMAP #10: Lighthouse (axe-core a11y) gate. Opt out with SKIP_AUDIT=1
# for quick loop iterations; it needs the system chromium.
if [ "${SKIP_AUDIT:-0}" != "1" ] && command -v node > /dev/null && [ -x /usr/bin/chromium-browser ]; then
  AUDIT_BASE="$BASE" node "$(dirname "$0")/tools/audit.mjs" > /tmp/gale-audit-out.txt 2>&1
  if [ $? = 0 ]; then
    grep -E '^(ok|fail)' /tmp/gale-audit-out.txt
  else
    echo "FAIL lighthouse/axe gate"; tail -12 /tmp/gale-audit-out.txt; fail=1
  fi
fi
if [ "$fail" = 0 ]; then echo "SMOKE PASS"; else echo "SMOKE FAIL"; exit 1; fi
