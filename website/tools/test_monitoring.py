#!/usr/bin/env python3
"""Failure-oriented checks for fleet evidence and administrative controls."""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
# Phase 4: fleet_api is a FastAPI/uvicorn service now, so importing it needs
# the service venv's fastapi. When the system python lacks it, re-exec this
# test under the venv once (same interpreter the systemd units run).
try:
    import fastapi  # noqa: F401
except ImportError:
    _VENV = "/opt/gale-api-venv314/bin/python3"
    # compare unresolved: the venv's python3 symlinks to the system binary,
    # so resolving both sides would compare equal and skip the re-exec.
    if Path(_VENV).exists() and sys.executable != _VENV:
        os.execv(_VENV, [_VENV, str(Path(__file__).resolve()), *sys.argv[1:]])
import yaml

import control_access as controls
import fleet_api as fleet
import fleet_monitor as monitor


class MonitoringTests(unittest.TestCase):
    def test_absent_and_stale_are_not_healthy(self):
        self.assertEqual(monitor.feed_state(None)['state'], 'unknown')
        self.assertEqual(monitor.feed_state({'generated_at': 'bogus'})['state'], 'unknown')
        self.assertEqual(monitor.feed_state({'generated_at': monitor.timestamp(10)}, now=200)['state'], 'stale')
        self.assertEqual(monitor.feed_state({'generated_at': monitor.timestamp(1000)}, now=200)['state'], 'unknown')

    def test_unknown_spend_is_not_free_or_in_mean(self):
        data = monitor.cost_summary([{'cost_usd': 2}, {'cost_usd': None}, {'cost_usd': 0}])
        self.assertEqual(data['known_usd'], 2)
        self.assertEqual(data['unknown_runs'], 1)
        self.assertEqual(data['mean_known_usd'], 1)
        self.assertIsNone(monitor.cost_summary([{'cost_usd': None}])['mean_known_usd'])
        self.assertEqual(monitor.cost_summary([{'cost_usd': float('nan')}])['unknown_runs'], 1)

    def test_actual_scheduler_steps_and_offsets(self):
        raw = '24 */4 * * * /home/agent/bora/wake.sh\n0 0,6,12,18 * * * /home/agent/agent/wake.sh\n'
        schedules = monitor.local_schedules(raw)
        self.assertEqual(schedules['bora']['seconds'], [h * 3600 + 24 * 60 for h in range(0, 24, 4)])
        self.assertEqual(schedules['gale']['seconds'], [0, 21600, 43200, 64800])

    def test_late_wake_does_not_count_as_on_time(self):
        now = 4 * 86400 + 14 * 3600
        rows = [{'ts': monitor.timestamp(4 * 86400)}, {'ts': monitor.timestamp(4 * 86400 + 6 * 3600 + 1200)}]
        result = monitor.wake_slo(rows, {'seconds': [0, 21600, 43200, 64800]}, now)
        self.assertEqual(result['total'], 3)
        self.assertEqual(result['good'], 1)
        self.assertLess(result['budget_remaining_pct'], 0)

    def test_missing_synthetic_feed_has_no_percentage(self):
        # PUBLIC_API_DIR patch: since the 2026-12-06 C1 separation
        # reliability() reads status.json/backup-proof.json from the PUBLIC
        # dir and synthetics.json from the api_dir param -- "everything
        # missing" only means anything if BOTH dirs point at the temp dir.
        with tempfile.TemporaryDirectory() as directory, patch.object(monitor, 'registry', return_value={'agents': []}), patch.object(monitor, 'prom_query', return_value=None), patch.object(monitor, 'PUBLIC_API_DIR', Path(directory)):
            result = monitor.reliability([], {}, {}, directory)
        synth = next(s for s in result['slos'] if s['name'] == 'HTTPS synthetic availability')
        self.assertIsNone(synth['actual'])
        self.assertEqual(synth['state'], 'unknown')
        self.assertEqual(result['backup']['collector']['state'], 'unknown')

    def test_direct_and_relay_are_reconciled_once(self):
        relay = {'runs': [{'host': 'tidal', 'agent': 'river', 'ts': '2026-10-01T12:00:00Z', 'cost_usd': None}]}
        direct = [dict(relay['runs'][0], cost_usd=2), {'host': 'tidal', 'agent': 'brook', 'ts': '2026-10-01T13:00:00Z', 'cost_usd': 1}]
        with tempfile.TemporaryDirectory() as directory, patch.object(fleet, '_SOURCE_CACHE_PATH', str(Path(directory)/'cache')), patch.object(fleet, 'local_runs_full', return_value=[]), patch.object(fleet, 'remote_envelope', return_value=relay), patch.object(fleet, 'DIRECT_FEEDS', {'tidal': 'unused'}), patch.object(fleet, '_DIRECT', {'tidal': {}}), patch.object(fleet, 'direct_feed_rows', return_value=direct), patch.dict(fleet._FLEET_CACHE, {'ts': 0}):
            _, rows, _ = fleet.merged_runs()
        self.assertEqual(len(rows), 2)
        self.assertEqual(next(r['cost_usd'] for r in rows if r['agent'] == 'river'), 2)
        self.assertEqual(len({r['run_id'] for r in rows}), 2)

    def test_alert_vocabulary_and_shared_slo_target(self):
        root = Path(__file__).resolve().parent.parent / 'monitoring'
        rules = []
        for path in list(root.glob('*.rules.yml')) + [root / 'gale.rules.yml']:
            rules.extend(r for g in yaml.safe_load(path.read_text())['groups'] for r in g['rules'] if 'alert' in r)
        self.assertTrue(all(r['labels']['severity'] in ('critical', 'warning', 'info') for r in rules))
        # Synthetics were re-enabled 2026-12-06 (Phase 0 Q3): GaleSynthStale
        # (warning) + GaleSynthFailing (critical) are now the INTENTIONAL
        # vocabulary -- assert they exist with the right severity instead of
        # the old "stay gone" premise (true while synthetics were paused).
        synth = {r['alert']: r for r in rules if 'GaleSynth' in r['alert']}
        self.assertEqual(set(synth), {'GaleSynthStale', 'GaleSynthFailing'})
        self.assertEqual(synth['GaleSynthStale']['labels']['severity'], 'warning')
        self.assertEqual(synth['GaleSynthFailing']['labels']['severity'], 'critical')
        config = yaml.safe_load((root/'alertmanager.yml').read_text())
        self.assertIn('severity="critical"', config['route']['routes'][0]['matchers'])
        self.assertTrue(all(r.get('equal') for r in config['inhibit_rules']))

    def test_prometheus_rule_syntax(self):
        """Validate that all prometheus rule files parse without errors."""
        root = Path(__file__).resolve().parent.parent / 'tools'
        prom_dir = root / 'prometheus'
        for rule_file in prom_dir.glob('*.yml'):
            with self.subTest(rule_file=rule_file):
                docs = list(yaml.safe_load_all(rule_file.read_text()))
                self.assertTrue(len(docs) > 0, f"{rule_file} is empty")
                for doc in docs:
                    self.assertIn('groups', doc)
                    for group in doc['groups']:
                        self.assertIn('name', group)
                        self.assertIn('rules', group)
                        for rule in group['rules']:
                            self.assertIn('alert', rule)
                            self.assertIn('expr', rule)

    def test_alertmanager_configuration(self):
        """Validate alertmanager config structure and required fields."""
        root = Path(__file__).resolve().parent.parent / 'monitoring'
        am_path = root / 'alertmanager.yml'
        config = yaml.safe_load(am_path.read_text())
        # 'global' is OPTIONAL in alertmanager and neither this config nor the
        # live /etc copy ever had one -- the old assertIn('global') encoded a
        # field that never existed (the test had never run to find out).
        # Assert what alertmanager actually requires instead: every receiver
        # referenced by a route must be defined.
        self.assertIn('route', config)
        route = config['route']
        defined = {r['name'] for r in config.get('receivers', [])}
        self.assertIn(route['receiver'], defined)
        self.assertIn('routes', route)
        # Verify at least one route matcher
        for r in route['routes']:
            if 'matchers' in r:
                self.assertTrue(len(r['matchers']) > 0)
            if 'receiver' in r:
                self.assertIn(r['receiver'], defined)

    def test_grafana_dashboards_json_valid(self):
        """Validate Grafana dashboard JSON files can be loaded and have required fields."""
        root = Path(__file__).resolve().parent.parent / 'tools' / 'grafana'
        for dashboard_file in root.glob('*.json'):
            with self.subTest(dashboard=dashboard_file.name):
                content = dashboard_file.read_text()
                data = json.loads(content)
                self.assertIn('title', data)
                self.assertIn('uid', data)
                self.assertIn('panels', data)
                self.assertIsInstance(data['panels'], list)
                for panel in data['panels']:
                    self.assertIn('title', panel)
                    self.assertIn('type', panel)

    def test_grafana_provisioner_config_valid(self):
        """Validate grafana dashboards-provider.yaml is valid and complete."""
        root = Path(__file__).resolve().parent.parent / 'tools' / 'grafana'
        provider_path = root / 'dashboards-provider.yaml'
        config = yaml.safe_load(provider_path.read_text())
        self.assertIn('apiVersion', config)
        self.assertIn('providers', config)
        for provider in config['providers']:
            self.assertIn('name', provider)
            self.assertIn('type', provider)
            self.assertIn('options', provider)


class ControlTests(unittest.TestCase):
    def handler(self, raw=b'{"agent":"gale"}', ip='127.0.0.1', headers=None):
        replies = []
        return SimpleNamespace(path='/wake', command='POST', client_address=(ip, 1),
            headers={'Content-Length': str(len(raw)), 'Host': 'gale.test', **(headers or {})},
            rfile=io.BytesIO(raw), _send=lambda status, body: replies.append((status, body)), replies=replies)

    def test_source_header_cannot_override_external_socket(self):
        h = self.handler(ip='192.168.1.9', headers={'X-Real-IP':'100.66.39.59'})
        self.assertEqual(controls.client_ip(h), '192.168.1.9')

    def test_unverified_writer_denied(self):
        touched = []
        fn = controls.guarded()(lambda h: touched.append(True))
        with patch.object(controls, 'actor', return_value=None), patch.object(controls, 'append_audit'):
            h = self.handler(); fn(h)
        self.assertFalse(touched)
        self.assertEqual(h.replies[0][0], 403)

    def test_cross_origin_operator_denied(self):
        with patch.object(controls, 'actor', return_value='operator'), patch.object(controls, 'append_audit'):
            h = self.handler(headers={'Origin':'https://other.test'})
            controls.guarded()(lambda h: self.fail('mutation must not run'))(h)
        self.assertEqual(h.replies[0][0], 403)

    def test_duplicate_control_executes_once_and_body_is_not_logged(self):
        touched = []
        def action(h):
            touched.append(True); h._send(200, {'ok':True})
        fn = controls.guarded()(action)
        with tempfile.TemporaryDirectory() as directory, patch.object(controls, 'API_DIR', Path(directory)), patch.object(controls, 'actor', return_value='operator'):
            for _ in range(2):
                h = self.handler(headers={'Idempotency-Key':'request-test-123'}); fn(h)
                self.assertEqual(h.replies[0][0], 200)
            audit = (Path(directory)/'control-audit.jsonl').read_text()
            self.assertIn('replayed', audit)
            self.assertNotIn('Content-Length', audit)
            h = self.handler(b'{"agent":"zephyr"}', headers={'Idempotency-Key':'request-test-123'}); fn(h)
            self.assertEqual(h.replies[0][0], 409)
        self.assertEqual(len(touched), 1)


class WakeTests(unittest.TestCase):
    def test_display_name_resolves_to_dir_for_gale(self):
        proc = SimpleNamespace(pid=1234)
        with tempfile.TemporaryDirectory() as directory:
            with ExitStack() as stack:
                stack.enter_context(patch.object(fleet, '_wake_live_seconds', return_value=0))
                stack.enter_context(patch.object(fleet, '_wake_flock_held', return_value=False))
                stack.enter_context(patch.object(fleet.subprocess, 'Popen', return_value=proc))
                stack.enter_context(patch.object(fleet, 'WAKE_LOG_PATH', str(Path(directory) / 'wake.jsonl')))
                # "gale" is display-only; its dir is "agent" (previously 400 unknown agent)
                self.assertEqual(fleet.wake_post({'agent': 'gale'})[0], 202)
                # a dir-name still resolves too
                self.assertEqual(fleet.wake_post({'agent': 'zephyr'})[0], 202)
                # an unknown name is still rejected
                self.assertEqual(fleet.wake_post({'agent': 'definitely-not-an-agent'})[0], 400)


class LifecycleTests(unittest.TestCase):
    def _patch_store(self, directory):
        return patch.object(fleet, 'LIFECYCLE_PATH', str(Path(directory) / 'incident-lifecycle.json'))

    def test_transitions_forward_and_terminal_is_immutable(self):
        with tempfile.TemporaryDirectory() as directory:
            with self._patch_store(directory):
                self.assertEqual(fleet.lifecycle_post({'incident_id': 'ix', 'stage': 'investigating'})[0], 200)
                self.assertEqual(fleet.lifecycle_post({'incident_id': 'ix', 'stage': 'root-caused'})[0], 200)
                code, resp = fleet.lifecycle_post({'incident_id': 'ix', 'stage': 'verified'})
                self.assertEqual(code, 200)
                self.assertTrue(resp['muted'])
                code, err = fleet.lifecycle_post({'incident_id': 'ix', 'stage': 'investigating'})
                self.assertEqual(code, 409)

    def test_invalid_stage_and_id_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with self._patch_store(directory):
                self.assertEqual(fleet.lifecycle_post({'incident_id': 'ix', 'stage': 'nope'})[0], 400)
                self.assertEqual(fleet.lifecycle_post({'incident_id': '', 'stage': 'verified'})[0], 400)

    def test_reset_clears_even_from_terminal(self):
        with tempfile.TemporaryDirectory() as directory:
            with self._patch_store(directory):
                self.assertEqual(fleet.lifecycle_post({'incident_id': 'ix', 'stage': 'verified'})[0], 200)
                code, resp = fleet.lifecycle_post({'incident_id': 'ix', 'stage': 'reset'})
                self.assertEqual(code, 200)
                self.assertTrue(resp['reset'])
                # after reset an incident is open again: forward transition allowed
                self.assertEqual(fleet.lifecycle_post({'incident_id': 'ix', 'stage': 'investigating'})[0], 200)
                self.assertEqual(fleet.lifecycle_read()['lifecycle']['ix']['stage'], 'investigating')

    def test_expired_entry_prunes_on_read(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'incident-lifecycle.json'
            path.write_text(json.dumps({'incidents': {'stale': {'stage': 'verified', 'until': 1.0, 'since': 0.0, 'updated': 0.0}}}))
            with self._patch_store(directory):
                self.assertEqual(fleet.lifecycle_read()['lifecycle'], {})
                self.assertEqual(json.loads(path.read_text()), {'incidents': {}})

    def test_read_reflects_prior_write(self):
        with tempfile.TemporaryDirectory() as directory:
            with self._patch_store(directory):
                fleet.lifecycle_post({'incident_id': 'ix', 'stage': 'investigating'})
                got = fleet.lifecycle_read()['lifecycle']['ix']
                self.assertEqual(got['stage'], 'investigating')



class RunnerTests(unittest.TestCase):
    def test_stream_preserves_result_and_excludes_tool_arguments(self):
        runtime = "import json; print(json.dumps({'type':'assistant','message':{'content':[{'type':'tool_use','id':'one','name':'Bash','input':{'command':'PRIVATE_TEST_VALUE'}}]}})); print(json.dumps({'type':'user','message':{'content':[{'type':'tool_result','tool_use_id':'one','content':'PRIVATE_TEST_VALUE'}]}})); print(json.dumps({'type':'result','result':'PRIVATE_TEST_VALUE','is_error':False,'total_cost_usd':0.2,'usage':{'input_tokens':10,'output_tokens':5}}))"
        with tempfile.TemporaryDirectory() as directory:
            args = [sys.executable, str(Path(__file__).parent/'run_observed.py'), '--agent','gale','--runtime','claude','--model','test-model','--ts','20261002T120000Z','--artifact',str(Path(directory)/'20261002T120000Z.json'),'--events',str(Path(directory)/'events.jsonl'),'--',sys.executable,'-c',runtime]
            result = subprocess.run(args, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)['total_cost_usd'], .2)
            events = (Path(directory)/'events.jsonl').read_text()
            self.assertNotIn('PRIVATE_TEST_VALUE', events)
            self.assertIn('tool_started', events)
            self.assertIn('tool_finished', events)
            self.assertIn('model_usage', events)
            meta = json.loads((Path(directory)/'20261002T120000Z.meta.json').read_text())
            self.assertEqual(meta['verification'], 'unknown')
            self.assertEqual(meta['ts'], '2026-10-02T12:00:00Z')


class OllamaAlertsTests(unittest.TestCase):
    # 1_800_000_000 == 2027-01-15T08:00:00Z
    NOW = 1_800_000_000

    def _feed(self, stack, lines):
        directory = stack.enter_context(tempfile.TemporaryDirectory())
        path = Path(directory) / 'ollama-history.jsonl'
        path.write_text(''.join(json.dumps(line) + '\n' for line in lines))
        stack.enter_context(patch.object(fleet, 'OLLAMA_HISTORY_PATH', str(path)))
        # Maintenance mute must not leak into unit tests: the live host flag
        # file may exist on this box (operator maintenance) -- point at a
        # path that never exists so these tests exercise alert logic.
        stack.enter_context(patch.object(fleet, 'OLLAMA_MAINTENANCE_PATH', str(Path(directory) / 'no-maintenance.json')))
        return path

    def _sample(self, ts, reachable, gpu=None, **extra):
        rec = {'ts': ts, 'reachable': reachable}
        if gpu is not None:
            rec['gpu'] = gpu
        rec.update(extra)
        return rec

    def test_healthy_latest_sample_raises_nothing(self):
        gpu = {'ok': True, 'stale': False, 'generated_at': '2027-01-15T08:00:00Z'}
        with ExitStack() as stack:
            self._feed(stack, [
                {'ts': '2027-01-15T06:00:00Z', 'type': 'server_down'},
                {'ts': '2027-01-15T06:05:00Z', 'type': 'server_up'},
                self._sample('2027-01-15T07:59:30Z', True, gpu),
                self._sample('2027-01-15T08:00:00Z', True, gpu),
            ])
            self.assertEqual(fleet.ollama_alerts(now=self.NOW), [])

    def test_fresh_down_sample_raises_crit_with_quantized_duration(self):
        gpu = {'ok': True, 'stale': False, 'generated_at': '2027-01-15T07:47:00Z'}
        with ExitStack() as stack:
            self._feed(stack, [
                self._sample('2027-01-15T07:45:00Z', True, gpu),
                self._sample('2027-01-15T07:47:00Z', False, gpu),
                self._sample('2027-01-15T07:59:30Z', False, gpu),
                self._sample('2027-01-15T08:00:00Z', False, gpu),
            ])
            # Hermetic: the un-patched helper queries the LIVE Prometheus on
            # this box, so the crit would only fire when freetoken happened to
            # be down -- host-dependent by accident. Pin it to "unavailable".
            stack.enter_context(patch.object(fleet, '_freetoken_up_from_prometheus', return_value=None))
            alerts = fleet.ollama_alerts(now=self.NOW)
            # The test name promises a crit with a QUANTIZED duration: the
            # down span starts at the 07:47 sample (07:45 was still up) and
            # NOW is 08:00, so mins = int(780/60)//5*5 = 10. (Was: computed
            # `alerts` and asserted nothing -- a vacuous test.)
            crits = [a for a in alerts if a.get("sev") == "crit" and a.get("kind") == "inference-down"]
            self.assertEqual(len(crits), 1, f"expected one inference-down crit, got {alerts}")
            self.assertIn("~10m", crits[0]["text"])



if __name__ == "__main__":
    unittest.main()
