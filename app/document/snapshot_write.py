"""Shared staging for document writes and private JSON snapshots.

Stage files independently and serialize publication within this process.
Callers own destination validation, retention and manuscript conflict checks.
"""

import os
from pathlib import Path
import tempfile

from .write_lock import SNAPSHOT_REPLACE_LOCK


def create_file_stage(target: Path) -> tuple[int, Path]:
    """Stage beside the target with a short name independent of its filename."""
    descriptor, name = tempfile.mkstemp(prefix=".utexteditor-", suffix=".tmp", dir=target.parent)
    return descriptor, Path(name)


def write_snapshot_bytes(target: Path, payload: bytes) -> None:
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        with SNAPSHOT_REPLACE_LOCK:
            os.replace(temporary, target)
    except BaseException:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            # Preserve the write failure if best-effort staging cleanup also fails.
            pass
        raise
