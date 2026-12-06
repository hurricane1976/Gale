#!/usr/bin/env python3
"""atomic_write.py -- write-then-replace helper (review 2026-12-06 B5).

The old patterns in the gale backends each had a failure mode:

  * fixed ".tmp" suffix (fleet_api source cache, alert history, agora,
    drill_bridge): two concurrent writers collide on the SAME temp path,
    and one writer's os.replace can promote the other's half-written file.
  * PID-only temp names (sysmon, cred_bridge, gpu/wake bridges): unique,
    but a process killed between open() and os.replace() leaves the temp
    behind forever -- dozens of 0-byte cred-state.json.tmp-* orphans had
    accumulated in /var/www/gale-api.
  * no fsync anywhere except three fleet_api sites: the rename is atomic
    but the DATA may not be on disk, so a crash can promote a truncated
    (even 0-byte) file over good data.

write_atomic() fixes all three: unique temp name (pid + random suffix),
flush + fsync before the replace, and temp cleanup on ANY failure so a
killed or erroring writer cannot leave an orphan behind.
"""
import os
import uuid


def write_atomic(path, write_fn):
    """Atomically replace `path` with the result of write_fn(stream).

    write_fn receives an open text stream and fills it (json.dump, writes,
    ...). On success the file appears at `path` in one rename; on any
    exception the temp file is removed and the exception re-raised.
    """
    tmp = f"{path}.tmp.{os.getpid()}.{uuid.uuid4().hex[:8]}"
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            write_fn(fh)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise