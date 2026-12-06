#!/usr/bin/env python3
"""drill_bridge.py -- restore-drill verdict -> Prometheus textfile (cron */15).
restore_drill.sh writes /var/lib/gale-api/restore-drill.json; nothing watched
it, so a drill that stopped running (or started failing) was invisible.
Metrics: gale_restore_drill_ok, gale_restore_drill_age_seconds,
gale_restore_drill_checks, gale_restore_drill_unixtime."""
import json
import os
import sys
import time
from datetime import UTC, datetime

# B5 (review 2026-12-06): shared atomic-write helper lives in the parent dir
# (cron runs these with tools/ as sys.path[0]).
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from atomic_write import write_atomic

SRC = "/var/lib/gale-api/restore-drill.json"  # internal dir (separated 2026-12-06, review C1)
OUT = os.environ.get("DRILL_TEXTFILE", "/var/snap/node-exporter/common/gale_drill.prom")
try:
    d = json.load(open(SRC))
    ts = datetime.strptime(d["ts"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC).timestamp()
    lines = ["# TYPE gale_restore_drill_ok gauge", f'gale_restore_drill_ok {1 if d.get("ok") else 0}',
             "# TYPE gale_restore_drill_age_seconds gauge", f"gale_restore_drill_age_seconds {int(time.time() - ts)}",
             "# TYPE gale_restore_drill_checks gauge", f'gale_restore_drill_checks {int(d.get("checks") or 0)}',
             "# TYPE gale_restore_drill_unixtime gauge", f"gale_restore_drill_unixtime {int(ts)}"]
except Exception:
    lines = ["# TYPE gale_restore_drill_ok gauge", "gale_restore_drill_ok 0",
             "# TYPE gale_restore_drill_age_seconds gauge", "gale_restore_drill_age_seconds 99999999"]
# B5: was a FIXED ".tmp" name (drill_bridge races nothing today, but a killed
# run orphaned it and there was no fsync); shared helper fixes all three.
write_atomic(OUT, lambda fh: fh.write("\n".join(lines) + "\n"))
