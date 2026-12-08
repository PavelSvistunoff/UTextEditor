"""Text-file persistence for the MVP."""

from codecs import BOM_UTF8
from pathlib import Path
import hashlib
import os
import stat
import tempfile

from .document import Document
from .encoding import detect_line_ending, normalize_line_endings, has_binary_controls
from .write_lock import TEXT_WRITE_LOCK


class ExternalChangeError(ValueError):
    """The on-disk document changed since it was loaded or last saved."""


class BinaryTextError(ValueError):
    """The file contains controls incompatible with a text document."""


def read_regular_file(path: Path, limit: int = -1) -> bytes:
    """Read a regular file, rejecting special files without waiting for a writer."""
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    descriptor = os.open(path, flags)
    with os.fdopen(descriptor, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise OSError(f"Not a regular file: {path}")
        return stream.read(limit)


def _check_disk_digest(
    target: Path, write_target: Path, expected_digest: str, *, during_save: bool
) -> None:
    """Reject a missing or changed source before committing a save."""
    try:
        current = read_regular_file(write_target)
    except FileNotFoundError as exc:
        when = "during saving" if during_save else "after it was opened"
        raise ExternalChangeError(
            f"{target} was removed {when}; use Save As to create a new file."
        ) from exc
    if hashlib.sha256(current).hexdigest() != expected_digest:
        when = "during saving" if during_save else "since it was opened"
        raise ExternalChangeError(
            f"{target} changed on disk {when}; reload, compare, or use Save As."
        )


class FileManager:
    def open(self, path: str | Path) -> Document:
        file_path = Path(path)
        raw = read_regular_file(file_path)
        text = raw.decode("utf-8-sig")
        if has_binary_controls(text):
            raise BinaryTextError("This file contains binary data and cannot be opened as UTF-8 text.")
        document = Document.from_text(text.replace("\r\n", "\n").replace("\r", "\n"), file_path)
        document.line_ending = detect_line_ending(text)
        document.encoding = "utf-8-sig" if raw.startswith(BOM_UTF8) else "utf-8"
        document.disk_digest = hashlib.sha256(raw).hexdigest()
        return document

    def save(self, document: Document, path: str | Path | None = None) -> Path:
        # Coordinate with other manuscript writes in this process. Independent
        # applications are not locked.
        with TEXT_WRITE_LOCK:
            return self._save_locked(document, path)

    def _save_locked(self, document: Document, path: str | Path | None) -> Path:
        target = Path(path) if path is not None else document.path
        if target is None:
            raise ValueError("A path is required to save an untitled document")
        write_target = target.resolve()
        same_document = document.path is not None and write_target == document.path.resolve()
        if same_document and document.disk_digest is not None:
            _check_disk_digest(target, write_target, document.disk_digest, during_save=False)
        write_target.parent.mkdir(parents=True, exist_ok=True)
        if has_binary_controls(document.text):
            raise BinaryTextError("Cannot save text containing binary control characters.")
        payload = normalize_line_endings(document.text, document.line_ending).encode(document.encoding)
        descriptor, temporary_name = tempfile.mkstemp(prefix=f".{write_target.name}.", suffix=".tmp", dir=write_target.parent)
        temporary = Path(temporary_name)
        try:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            try:
                existing = write_target.stat()
            except FileNotFoundError:
                pass
            else:
                if not stat.S_ISREG(existing.st_mode):
                    raise OSError(f"Not a regular file: {write_target}")
                os.chmod(temporary, existing.st_mode)
            if same_document and document.disk_digest is not None:
                _check_disk_digest(target, write_target, document.disk_digest, during_save=True)
            if target.resolve() != write_target:
                raise ExternalChangeError(f"{target} points to a different file during saving.")
            os.replace(temporary, write_target)
        except BaseException:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
            raise
        document.path = target
        document.disk_digest = hashlib.sha256(payload).hexdigest()
        document.mark_saved()
        return target
