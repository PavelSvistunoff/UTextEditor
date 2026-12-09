"""In-process coordination for document, manifest and snapshot writes."""

from threading import Lock, RLock

TEXT_WRITE_LOCK = RLock()

# Keep staged snapshot publications distinct from concurrent settings reads.
SNAPSHOT_REPLACE_LOCK = Lock()
