"""Local, bounded recovery snapshots kept separate from canonical documents."""

from codecs import BOM_UTF8
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
import stat
from pathlib import Path
from typing import Iterable
from uuid import uuid4

from .snapshot_write import write_snapshot_bytes
import difflib
import fnmatch

from .document import Document
from .file_manager import digest_regular_file, read_regular_file
from .encoding import detect_line_ending, normalize_line_endings


@dataclass(frozen=True)
class RecoveryEntry:
    snapshot_id: str
    document_id: str
    canonical_path: str | None
    project_path: str | None
    text: str
    captured_at: str
    canonical_digest: str | None
    canonical_existed: bool
    project_id: str | None
    snapshot_path: Path
    project_item_id: str | None = None
    project_item_kind: str | None = None


@dataclass(frozen=True)
class RecoveryIssue:
    snapshot_path: Path
    message: str
    incomplete_write: bool = False
    recoverable_text: str | None = None


@dataclass(frozen=True)
class RecoveryFileStatus:
    snapshot_id: str
    state: str
    detail: str = ""


@dataclass(frozen=True)
class RecoveryScan:
    entries: tuple[RecoveryEntry, ...]
    issues: tuple[RecoveryIssue, ...]
    file_statuses: tuple[RecoveryFileStatus, ...] = ()


@dataclass(frozen=True)
class RecoveryComparisonLabels:
    untitled: str = "No canonical file exists for this untitled document."
    missing: str = "Canonical file is missing: {path}"
    disk: str = "{path} (disk)"
    snapshot: str = "Recovery snapshot"
    identical: str = "The recovery snapshot matches the current canonical file."


class RecoveryConflictError(ValueError):
    """Raised when a canonical file no longer matches a recovery snapshot."""


def _valid_project_item_identity(item_id: object, item_kind: object) -> bool:
    if item_id is None:
        return item_kind is None
    return isinstance(item_id, str) and bool(item_id) and item_kind in ("scene", "note")


class RecoveryStore:
    """Persist recoverable editor buffers without modifying their source files."""

    FORMAT_VERSION = 1

    def __init__(self, root: str | Path | None = None, *, retention: int = 5) -> None:
        if isinstance(retention, bool) or retention < 1:
            raise ValueError("Recovery retention must be at least one snapshot.")
        self.root = Path(root) if root is not None else self._default_root()
        self.retention = retention

    @staticmethod
    def _default_root() -> Path:
        if os.name == "nt":
            base = Path(os.environ.get("APPDATA", Path.home())) / "UTextEditor"
        elif os.uname().sysname == "Darwin":
            base = Path.home() / "Library" / "Application Support" / "UTextEditor"
        else:
            base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "utexteditor"
        return base / "recovery"

    def save(
        self,
        document_id: str,
        text: str,
        *,
        canonical_path: str | Path | None = None,
        project_path: str | Path | None = None,
        canonical_digest: str | None = None,
        project_id: str | None = None,
        project_item_id: str | None = None,
        project_item_kind: str | None = None,
    ) -> RecoveryEntry:
        if not document_id.strip():
            raise ValueError("A document ID is required for recovery.")
        if not isinstance(text, str):
            raise TypeError("Recovery text must be a string.")
        if not _valid_project_item_identity(project_item_id, project_item_kind):
            raise ValueError("Recovery project item identity is invalid.")
        canonical_existed = False
        if canonical_path is not None:
            canonical = Path(canonical_path)
            canonical_existed = canonical_digest is not None or canonical.is_file()
            if canonical_existed and canonical_digest is None:
                canonical_digest = digest_regular_file(canonical)

        captured_at = datetime.now(timezone.utc).isoformat()
        snapshot_id = uuid4().hex
        safe_id = hashlib.sha256(document_id.encode("utf-8")).hexdigest()
        directory = self.root / safe_id
        directory.mkdir(parents=True, exist_ok=True)
        try:
            directory.resolve().relative_to(self.root.resolve())
        except ValueError as exc:
            raise OSError("Recovery storage path resolves outside the configured directory.") from exc
        target = directory / f"{captured_at.replace(':', '-')}-{snapshot_id}.json"
        payload = {
            "format_version": self.FORMAT_VERSION,
            "snapshot_id": snapshot_id,
            "document_id": document_id,
            "canonical_path": str(canonical_path) if canonical_path is not None else None,
            "project_path": str(project_path) if project_path is not None else None,
            "text": text,
            "captured_at": captured_at,
            "canonical_digest": canonical_digest,
            "canonical_existed": canonical_existed,
            "project_id": project_id,
            "project_item_id": project_item_id,
            "project_item_kind": project_item_kind,
        }
        self._atomic_write(target, json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        self._prune(directory, keep=target)
        return RecoveryEntry(
            snapshot_id=snapshot_id,
            document_id=document_id,
            canonical_path=payload["canonical_path"],
            project_path=payload["project_path"],
            text=text,
            captured_at=captured_at,
            canonical_digest=canonical_digest,
            canonical_existed=canonical_existed,
            project_id=project_id,
            snapshot_path=target,
            project_item_id=project_item_id,
            project_item_kind=project_item_kind,
        )

    def scan(self) -> RecoveryScan:
        if not self.root.exists():
            return RecoveryScan((), ())
        entries: list[RecoveryEntry] = []
        issues: list[RecoveryIssue] = []
        try:
            root = self.root.resolve()
            directories = sorted(self.root.iterdir())
        except OSError as exc:
            return RecoveryScan((), (RecoveryIssue(self.root, str(exc)),))
        for directory in directories:
            self._scan_directory(root, directory, entries, issues)
        entries.sort(key=lambda entry: datetime.fromisoformat(entry.captured_at), reverse=True)
        fingerprints: dict[str, tuple[str, str]] = {}
        statuses = []
        for entry in entries:
            if entry.canonical_path is None:
                statuses.append(RecoveryFileStatus(entry.snapshot_id, "untitled"))
                continue
            if entry.canonical_path not in fingerprints:
                fingerprints[entry.canonical_path] = self._canonical_fingerprint(entry.canonical_path)
            statuses.append(self._compare_canonical_status(entry, fingerprints[entry.canonical_path]))
        return RecoveryScan(tuple(entries), tuple(issues), tuple(statuses))

    def _scan_directory(self, root: Path, directory: Path, entries: list[RecoveryEntry], issues: list[RecoveryIssue]) -> None:
        if not directory.is_dir():
            return
        try:
            directory.resolve().relative_to(root)
        except ValueError:
            issues.append(RecoveryIssue(directory, "Recovery directory resolves outside the configured location."))
            return
        except (OSError, RuntimeError) as exc:
            issues.append(RecoveryIssue(directory, str(exc)))
            return
        try:
            children = sorted(directory.iterdir())
            snapshots = [path for path in children if fnmatch.fnmatchcase(path.name, "*.json")]
            unfinished = [path for path in children if fnmatch.fnmatchcase(path.name, ".*.json.*.tmp")]
        except OSError as exc:
            issues.append(RecoveryIssue(directory, str(exc)))
            return
        for path in snapshots:
            payload = None
            try:
                payload = self._read_payload(path)
                entries.append(self._entry_from_payload(path, payload))
            except (OSError, UnicodeError, json.JSONDecodeError, TypeError, ValueError) as exc:
                issues.append(RecoveryIssue(path, str(exc), recoverable_text=self._recover_text(payload)))
        for path in unfinished:
            if path.is_file():
                issues.append(RecoveryIssue(
                    path, "Unfinished recovery write; it may still be in progress.", True
                ))

    @staticmethod
    def _canonical_fingerprint(path: str) -> tuple[str, str]:
        try:
            return "present", digest_regular_file(Path(path))
        except FileNotFoundError:
            return "missing", ""
        except OSError as exc:
            return "unreadable", str(exc)

    @classmethod
    def inspect_canonical_file(cls, entry: RecoveryEntry) -> RecoveryFileStatus:
        """Describe current disk state; restore still verifies the file independently."""
        if entry.canonical_path is None:
            return RecoveryFileStatus(entry.snapshot_id, "untitled")
        return cls._compare_canonical_status(entry, cls._canonical_fingerprint(entry.canonical_path))

    @staticmethod
    def _compare_canonical_status(
        entry: RecoveryEntry, fingerprint: tuple[str, str],
    ) -> RecoveryFileStatus:
        availability, detail = fingerprint
        if availability != "present":
            return RecoveryFileStatus(entry.snapshot_id, availability, detail)
        if not entry.canonical_existed:
            state = "appeared"
        elif entry.canonical_digest is None:
            state = "unknown"
        else:
            state = "unchanged" if detail == entry.canonical_digest else "changed"
        return RecoveryFileStatus(entry.snapshot_id, state)

    def discard(self, entries: Iterable[RecoveryEntry] | None = None) -> None:
        targets = ([entry.snapshot_path for entry in entries] if entries is not None else
                   [*self.root.glob("*/*.json"), *self.root.glob("*/.*.json.*.tmp")])
        for target in targets:
            resolved_parent = target.parent.resolve()
            if not target.is_file() or self.root.resolve() not in resolved_parent.parents:
                continue
            target.unlink()
            try:
                target.parent.rmdir()
            except OSError:
                pass

    def discard_document(self, document_id: str) -> None:
        safe_id = hashlib.sha256(document_id.encode("utf-8")).hexdigest()
        directory = self.root / safe_id
        if not directory.exists():
            return
        try:
            directory.resolve().relative_to(self.root.resolve())
        except ValueError as exc:
            raise OSError("Recovery directory resolves outside the configured location.") from exc
        for path in directory.glob("*.json"):
            if self._is_readable_snapshot(path):
                path.unlink()
        try:
            directory.rmdir()
        except OSError:
            pass

    def restore(self, entry: RecoveryEntry) -> Document:
        canonical_digest = None
        line_ending = "LF"
        encoding = "utf-8"
        saved_text = ""
        if entry.canonical_path is not None:
            canonical = Path(entry.canonical_path)
            if canonical.exists():
                if not entry.canonical_existed or entry.canonical_digest is None:
                    raise RecoveryConflictError(
                        f"{canonical} appeared after this recovery snapshot; save recovered text elsewhere."
                    )
                current_bytes = read_regular_file(canonical)
                current_digest = self.digest(current_bytes)
                if current_digest != entry.canonical_digest:
                    raise RecoveryConflictError(
                        f"{canonical} changed after this recovery snapshot; compare or save the recovered text elsewhere."
                    )
                canonical_digest = current_digest
                encoding = ("utf-8-sig" if current_bytes.startswith(BOM_UTF8) else "utf-8")
                # Project files retain a leading BOM as manuscript text.
                if entry.project_id is not None:
                    encoding = "utf-8"
                canonical_text = current_bytes.decode(encoding)
                line_ending = detect_line_ending(canonical_text)
                saved_text = canonical_text.replace("\r\n", "\n").replace("\r", "\n")
            elif entry.canonical_existed:
                raise RecoveryConflictError(
                    f"{canonical} was removed after this recovery snapshot; locate it or save the recovered text elsewhere."
                )
        document = Document(
            text=entry.text,
            path=Path(entry.canonical_path) if entry.canonical_path else None,
            line_ending=line_ending,
            encoding=encoding,
            dirty=True,
            _saved_text=saved_text,
        )
        document.disk_digest = canonical_digest
        return document

    @staticmethod
    def compare(entry: RecoveryEntry, labels: RecoveryComparisonLabels | None = None) -> str:
        labels = labels or RecoveryComparisonLabels()
        if entry.canonical_path is None:
            return f"{labels.untitled}\n\n{labels.snapshot}\n{entry.text}"
        canonical = Path(entry.canonical_path)
        if not canonical.is_file():
            return f"{labels.missing.format(path=canonical)}\n\n{labels.snapshot}\n{entry.text}"
        disk_text = read_regular_file(canonical).decode(
            "utf-8" if entry.project_id is not None else "utf-8-sig"
        )
        # The editor stores logical LF text, even when a manuscript uses CRLF
        # or CR on disk. Keep recovery comparison aligned with that model.
        current = normalize_line_endings(disk_text)
        recovered = normalize_line_endings(entry.text)
        difference = "".join(
            difflib.unified_diff(
                current.splitlines(keepends=True),
                recovered.splitlines(keepends=True),
                fromfile=labels.disk.format(path=canonical),
                tofile=labels.snapshot,
            )
        )
        return difference or labels.identical

    @staticmethod
    def digest(data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()

    @classmethod
    def _read_payload(cls, path: Path) -> object:
        if path.is_symlink():
            raise ValueError("Recovery snapshot must not be a symbolic link.")
        flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
        descriptor = os.open(path, flags)
        with os.fdopen(descriptor, "r", encoding="utf-8") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError("Recovery snapshot is not a regular file.")
            try:
                return json.load(stream)
            except RecursionError as exc:
                raise ValueError("Recovery snapshot has excessive JSON nesting.") from exc

    @classmethod
    def _recover_text(cls, payload: object) -> str | None:
        """Extract text only from parseable version-1 data, without trusting metadata."""
        if isinstance(payload, dict) and payload.get("format_version") == cls.FORMAT_VERSION:
            text = payload.get("text")
            if isinstance(text, str):
                return text
        return None

    @classmethod
    def _read_entry(cls, path: Path) -> RecoveryEntry:
        return cls._entry_from_payload(path, cls._read_payload(path))

    @classmethod
    def _entry_from_payload(cls, path: Path, payload: object) -> RecoveryEntry:
        if not isinstance(payload, dict) or payload.get("format_version") != cls.FORMAT_VERSION:
            raise ValueError("Unsupported recovery snapshot format.")
        required = ("snapshot_id", "document_id", "captured_at")
        if any(not isinstance(payload.get(key), str) or not payload[key] for key in required):
            raise ValueError("Recovery snapshot is missing required fields.")
        try:
            captured_at = datetime.fromisoformat(payload["captured_at"])
            if captured_at.utcoffset() is None:
                raise ValueError("Missing timezone")
        except (ValueError, OverflowError) as exc:
            raise ValueError("Recovery snapshot has an invalid or timezone-free capture timestamp.") from exc
        cls._validate_file_metadata(payload)
        item_id = payload.get("project_item_id")
        item_kind = payload.get("project_item_kind")
        if not _valid_project_item_identity(item_id, item_kind):
            raise ValueError("Recovery snapshot has an invalid project item identity.")
        return RecoveryEntry(
            snapshot_id=payload["snapshot_id"],
            document_id=payload["document_id"],
            canonical_path=payload.get("canonical_path"),
            project_path=payload.get("project_path"),
            text=payload["text"],
            captured_at=payload["captured_at"],
            canonical_digest=payload.get("canonical_digest"),
            canonical_existed=payload["canonical_existed"],
            project_id=payload.get("project_id"),
            snapshot_path=path,
            project_item_id=item_id,
            project_item_kind=item_kind,
        )

    @staticmethod
    def _validate_file_metadata(payload: dict) -> None:
        if not isinstance(payload.get("text"), str):
            raise ValueError("Recovery snapshot has invalid text.")
        if payload.get("canonical_digest") is not None and not isinstance(payload["canonical_digest"], str):
            raise ValueError("Recovery snapshot has an invalid canonical digest.")
        if not isinstance(payload.get("canonical_existed"), bool):
            raise ValueError("Recovery snapshot has an invalid canonical file state.")
        for field in ("canonical_path", "project_path"):
            if payload.get(field) is not None and (
                not isinstance(payload[field], str) or not payload[field] or "\x00" in payload[field]
            ):
                raise ValueError(f"Recovery snapshot has an invalid {field}.")
        if payload.get("project_id") is not None and not isinstance(payload["project_id"], str):
            raise ValueError("Recovery snapshot has an invalid project ID.")

    def _prune(self, directory: Path, *, keep: Path) -> None:
        snapshots = sorted(
            (path for path in directory.glob("*.json") if path != keep and self._is_readable_snapshot(path)),
            key=lambda path: path.stat().st_mtime_ns,
            reverse=True,
        )
        for path in snapshots[max(0, self.retention - 1):]:
            path.unlink()

    @classmethod
    def _is_readable_snapshot(cls, path: Path) -> bool:
        # Automatic cleanup must not destroy data that needs diagnosis, even
        # when it is unreadable, malformed, or from a newer format version.
        try:
            cls._read_entry(path)
        except (OSError, UnicodeError, json.JSONDecodeError, TypeError, ValueError):
            return False
        return True

    @staticmethod
    def _atomic_write(target: Path, payload: bytes) -> None:
        write_snapshot_bytes(target, payload)
