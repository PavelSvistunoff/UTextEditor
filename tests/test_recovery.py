import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from app.document.recovery import RecoveryComparisonLabels, RecoveryConflictError, RecoveryStore
from app.document.file_manager import FileManager


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="FIFOs are unavailable")
def test_fifo_snapshot_is_reported_without_blocking_scan_or_cleanup(tmp_path):
    store = RecoveryStore(tmp_path / "recovery")
    valid = store.save("doc", "first draft")
    fifo = valid.snapshot_path.parent / "damaged.json"
    os.mkfifo(fifo)
    script = """
import sys
from app.document.recovery import RecoveryStore
store = RecoveryStore(sys.argv[1])
store.save('doc', 'second draft')
scan = store.scan()
assert {entry.text for entry in scan.entries} == {'first draft', 'second draft'}
assert len(scan.issues) == 1 and 'not a regular file' in scan.issues[0].message
"""
    subprocess.run([sys.executable, "-c", script, str(store.root)], check=True, timeout=5)
    assert fifo.exists()
    assert valid.snapshot_path.exists()


@pytest.mark.parametrize("state", ["untitled", "unchanged", "changed", "missing", "appeared", "unreadable"])
def test_scan_reports_canonical_status_without_invalidating_recoverable_text(tmp_path, state):
    canonical = tmp_path / "draft.txt"
    if state not in {"untitled", "appeared"}:
        canonical.write_text("saved", encoding="utf-8")
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("doc", "unsaved text", canonical_path=None if state == "untitled" else canonical)
    if state in {"changed", "appeared"}:
        canonical.write_text("external edit", encoding="utf-8")
    elif state in {"missing", "unreadable"}:
        canonical.unlink()
        if state == "unreadable":
            canonical.mkdir()
    snapshot_bytes = entry.snapshot_path.read_bytes()
    scan = store.scan()
    assert not scan.issues
    assert scan.entries == (entry,)
    assert len(scan.file_statuses) == 1
    status = scan.file_statuses[0]
    assert status.snapshot_id == entry.snapshot_id and status.state == state
    assert bool(status.detail) == (state == "unreadable")
    assert entry.snapshot_path.read_bytes() == snapshot_bytes
    if state in {"changed", "appeared"}:
        assert canonical.read_text(encoding="utf-8") == "external edit"


def test_recovery_inspection_permission_failure_preserves_valid_snapshot(tmp_path, monkeypatch):
    import os

    canonical = tmp_path / "draft.txt"
    canonical.write_text("saved", encoding="utf-8")
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("doc", "recoverable", canonical_path=canonical)
    original_open = os.open

    def denied(path, *args, **kwargs):
        if Path(path) == canonical:
            raise PermissionError("permission denied for diagnosis")
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(os, "open", denied)
    scan = store.scan()
    assert scan.entries == (entry,) and not scan.issues
    assert scan.file_statuses[0].state == "unreadable"
    assert "permission denied" in scan.file_statuses[0].detail


def test_recovery_status_is_advisory_and_restore_rechecks_disk(tmp_path):
    canonical = tmp_path / "draft.txt"
    canonical.write_text("saved", encoding="utf-8")
    store = RecoveryStore(tmp_path / "recovery")
    store.save("doc", "unsaved", canonical_path=canonical)
    scan = store.scan()
    assert scan.file_statuses[0].state == "unchanged"
    canonical.write_text("later edit", encoding="utf-8")
    with pytest.raises(RecoveryConflictError, match="changed"):
        store.restore(scan.entries[0])
    assert canonical.read_text(encoding="utf-8") == "later edit"


def test_recovery_status_with_unknown_saved_digest_does_not_claim_unchanged(tmp_path):
    from dataclasses import replace

    canonical = tmp_path / "draft.txt"
    canonical.write_text("saved", encoding="utf-8")
    entry = RecoveryStore(tmp_path / "recovery").save("doc", "unsaved", canonical_path=canonical)
    assert RecoveryStore.inspect_canonical_file(replace(entry, canonical_digest=None)).state == "unknown"


def test_recovery_diagnosis_rejects_fifo_without_waiting_for_a_writer(tmp_path):
    import os

    if not hasattr(os, "mkfifo"):
        pytest.skip("Named pipes are unavailable")
    canonical = tmp_path / "draft.txt"
    canonical.write_text("saved", encoding="utf-8")
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("doc", "recoverable", canonical_path=canonical)
    canonical.unlink()
    os.mkfifo(canonical)
    scan = store.scan()
    assert scan.entries == (entry,)
    assert scan.file_statuses[0].state == "unreadable"
    assert "not a regular file" in scan.file_statuses[0].detail.casefold()


def test_recovery_snapshot_is_local_and_restores_as_dirty_without_writing_source(tmp_path: Path) -> None:
    canonical = tmp_path / "draft.txt"
    canonical.write_text("saved", encoding="utf-8")
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("scene-1", "unsaved", canonical_path=canonical)

    recovered = store.restore(entry)

    assert canonical.read_text(encoding="utf-8") == "saved"
    assert recovered.path == canonical
    assert recovered.text == "unsaved"
    assert recovered.dirty


def test_recovery_refuses_automatic_restore_when_canonical_file_changed(tmp_path: Path) -> None:
    canonical = tmp_path / "draft.txt"
    canonical.write_text("saved", encoding="utf-8")
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("scene-1", "recovered", canonical_path=canonical)
    canonical.write_text("external edit", encoding="utf-8")

    with pytest.raises(RecoveryConflictError, match="changed after"):
        store.restore(entry)

    assert canonical.read_text(encoding="utf-8") == "external edit"


def test_recovery_conflicts_if_canonical_file_appeared_after_snapshot(tmp_path: Path) -> None:
    canonical = tmp_path / "new-draft.txt"
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("untitled", "recovered", canonical_path=canonical)
    canonical.write_text("different file", encoding="utf-8")

    with pytest.raises(RecoveryConflictError, match="appeared after"):
        store.restore(entry)


def test_recovery_comparison_shows_changes_without_editing_canonical_file(tmp_path: Path) -> None:
    canonical = tmp_path / "draft.txt"
    canonical.write_text("saved text\n", encoding="utf-8")
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("scene", "recovered text\n", canonical_path=canonical)

    comparison = store.compare(entry)

    assert "-saved text" in comparison
    assert "+recovered text" in comparison
    assert canonical.read_text(encoding="utf-8") == "saved text\n"


def test_recovery_comparison_localizes_labels_without_translating_document_text(tmp_path: Path) -> None:
    canonical = tmp_path / "draft.txt"
    canonical.write_text("saved text\n", encoding="utf-8", newline="\n")
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("scene", "recovered text\n", canonical_path=canonical)
    labels = RecoveryComparisonLabels(
        untitled="Без назви", missing="Відсутній: {path}", disk="{path} (диск)",
        snapshot="Копія", identical="Збігається",
    )
    comparison = store.compare(entry, labels)
    assert f"--- {canonical} (диск)" in comparison
    assert "+++ Копія" in comparison
    assert "-saved text" in comparison and "+recovered text" in comparison
    # Compare editor text, not the platform-specific on-disk line terminator.
    canonical.write_bytes(b"recovered text\r\n")
    assert store.compare(entry, labels) == "Збігається"
    canonical.unlink()
    assert store.compare(entry, labels) == f"Відсутній: {canonical}\n\nКопія\nrecovered text\n"
    untitled = store.save("untitled", "text")
    assert store.compare(untitled, labels) == "Без назви\n\nКопія\ntext"


def test_scan_reports_corrupt_snapshot_and_preserves_it_for_diagnosis(tmp_path: Path) -> None:
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("scene-1", "recover me")
    corrupt = entry.snapshot_path.parent / "corrupt.json"
    corrupt.write_text("{broken", encoding="utf-8")

    scan = store.scan()

    assert [item.text for item in scan.entries] == ["recover me"]
    assert len(scan.issues) == 1
    assert scan.issues[0].snapshot_path == corrupt
    assert corrupt.exists()


def test_scan_recovers_text_from_invalid_metadata_without_trusting_unknown_formats(tmp_path):
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("doc", "draft to recover")
    payload = json.loads(entry.snapshot_path.read_text(encoding="utf-8"))
    payload["captured_at"] = "invalid"
    entry.snapshot_path.write_text(json.dumps(payload), encoding="utf-8")
    unknown = entry.snapshot_path.parent / "unknown.json"
    payload["format_version"] = 999
    unknown.write_text(json.dumps(payload), encoding="utf-8")
    original = entry.snapshot_path.read_bytes()
    scan = store.scan()
    issues = {issue.snapshot_path: issue for issue in scan.issues}
    assert not scan.entries
    assert issues[entry.snapshot_path].recoverable_text == "draft to recover"
    assert issues[unknown].recoverable_text is None
    assert entry.snapshot_path.read_bytes() == original


def test_scan_reports_unfinished_snapshot_write_and_preserves_it_until_discard(tmp_path: Path) -> None:
    store = RecoveryStore(tmp_path / "recovery", retention=1)
    entry = store.save("doc", "valid")
    partial = entry.snapshot_path.parent / f".{entry.snapshot_path.name}.interrupted.tmp"
    partial.write_text('{"text":"partial', encoding="utf-8")

    store.save("doc", "newer")
    scan = store.scan()
    assert [item.text for item in scan.entries] == ["newer"]
    assert len(scan.issues) == 1
    assert scan.issues[0].snapshot_path == partial and scan.issues[0].incomplete_write
    store.discard_document("doc")
    assert partial.read_text(encoding="utf-8") == '{"text":"partial'
    store.discard()
    assert not partial.exists()


@pytest.mark.parametrize("timestamp", ["not a timestamp", "2026-01-01T12:00:00"])
def test_scan_reports_invalid_timestamp_without_hiding_valid_snapshot(tmp_path: Path, timestamp: str) -> None:
    store = RecoveryStore(tmp_path / "recovery")
    good = store.save("doc", "valid")
    damaged = store.save("other", "recoverable text")
    payload = json.loads(damaged.snapshot_path.read_text(encoding="utf-8"))
    payload["captured_at"] = timestamp
    damaged.snapshot_path.write_text(json.dumps(payload), encoding="utf-8")

    scan = store.scan()
    assert scan.entries == (good,)
    assert len(scan.issues) == 1 and "timestamp" in scan.issues[0].message
    assert damaged.snapshot_path.exists()
    assert store.restore(scan.entries[0]).text == "valid"


def test_scan_orders_timestamps_by_instant_across_timezones(tmp_path: Path) -> None:
    store = RecoveryStore(tmp_path / "recovery")
    first = store.save("doc", "earlier")
    second = store.save("doc", "later")
    for entry, timestamp in ((first, "2026-01-01T12:00:00+02:00"),
                             (second, "2026-01-01T11:00:00+00:00")):
        payload = json.loads(entry.snapshot_path.read_text(encoding="utf-8"))
        payload["captured_at"] = timestamp
        entry.snapshot_path.write_text(json.dumps(payload), encoding="utf-8")

    assert [entry.text for entry in store.scan().entries] == ["later", "earlier"]


def test_empty_recovery_snapshot_can_be_scanned_and_restored(tmp_path: Path) -> None:
    store = RecoveryStore(tmp_path / "recovery")
    store.save("scene", "")

    scan = store.scan()

    assert not scan.issues
    assert store.restore(scan.entries[0]).text == ""


@pytest.mark.parametrize("ending", [b"\r\n", b"\r"])
def test_restored_document_preserves_canonical_line_endings_on_save(tmp_path: Path, ending: bytes) -> None:
    canonical = tmp_path / "draft.txt"
    canonical.write_bytes(b"first" + ending + b"second")
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("scene", "changed\ntext", canonical_path=canonical)

    recovered = store.restore(entry)
    FileManager().save(recovered)

    assert canonical.read_bytes() == b"changed" + ending + b"text"


def test_recovery_retention_keeps_latest_snapshots_for_document(tmp_path: Path) -> None:
    store = RecoveryStore(tmp_path / "recovery", retention=2)

    entries = [store.save("scene-1", f"version {index}") for index in range(4)]

    scan = store.scan()
    assert len(scan.entries) == 2
    assert {entry.text for entry in scan.entries} == {entries[-1].text, entries[-2].text}


def test_automatic_cleanup_preserves_damaged_snapshots(tmp_path: Path) -> None:
    store = RecoveryStore(tmp_path / "recovery", retention=1)
    damaged = store.save("scene-1", "original").snapshot_path
    damaged.write_text("{broken", encoding="utf-8")

    latest = store.save("scene-1", "new content")
    assert damaged.read_text(encoding="utf-8") == "{broken"
    assert latest.snapshot_path.exists()

    store.discard_document("scene-1")
    assert not latest.snapshot_path.exists()
    assert damaged.read_text(encoding="utf-8") == "{broken"
    assert store.scan().issues[0].snapshot_path == damaged

    store.discard()  # Explicit discard can remove damaged data.
    assert not damaged.exists()


def test_discard_only_removes_recovery_data_not_canonical_files(tmp_path: Path) -> None:
    canonical = tmp_path / "draft.txt"
    canonical.write_text("canonical", encoding="utf-8")
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("scene-1", "recovered", canonical_path=canonical)

    store.discard()

    assert not entry.snapshot_path.exists()
    assert canonical.read_text(encoding="utf-8") == "canonical"


def test_scan_rejects_unsupported_recovery_version_and_keeps_data(tmp_path: Path) -> None:
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("scene-1", "text")
    payload = json.loads(entry.snapshot_path.read_text(encoding="utf-8"))
    payload["format_version"] = 99
    entry.snapshot_path.write_text(json.dumps(payload), encoding="utf-8")

    scan = store.scan()

    assert not scan.entries
    assert len(scan.issues) == 1
    assert entry.snapshot_path.exists()


def test_scan_rejects_malformed_project_item_identity(tmp_path: Path) -> None:
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("document", "text")
    payload = json.loads(entry.snapshot_path.read_text(encoding="utf-8"))
    payload.update(project_item_id="scene-id", project_item_kind=[])
    entry.snapshot_path.write_text(json.dumps(payload), encoding="utf-8")
    scan = store.scan()
    assert not scan.entries and len(scan.issues) == 1
    assert entry.snapshot_path.exists()


@pytest.mark.parametrize(
    ("item_id", "item_kind", "valid"),
    [(None, None, True), ("scene-1", "scene", True), ("note-1", "note", True),
     (None, "scene", False), ("scene-1", None, False), ("", "scene", False),
     (42, "scene", False), ("scene-1", [], False)],
)
def test_recovery_item_identity_has_same_rules_on_save_and_scan(
    tmp_path: Path, item_id, item_kind, valid: bool
) -> None:
    store = RecoveryStore(tmp_path / "recovery")
    if valid:
        entry = store.save("document", "text", project_item_id=item_id, project_item_kind=item_kind)
        assert store.scan().entries == (entry,)
    else:
        with pytest.raises(ValueError, match="identity"):
            store.save("invalid", "text", project_item_id=item_id, project_item_kind=item_kind)
        entry = store.save("document", "text")
        payload = json.loads(entry.snapshot_path.read_text(encoding="utf-8"))
        payload.update(project_item_id=item_id, project_item_kind=item_kind)
        entry.snapshot_path.write_text(json.dumps(payload), encoding="utf-8")
        scan = store.scan()
        assert not scan.entries and len(scan.issues) == 1
        assert entry.snapshot_path.exists()


def test_unreadable_directory_does_not_hide_other_recovery_snapshots(tmp_path, monkeypatch):
    store = RecoveryStore(tmp_path / "recovery")
    inaccessible = store.save("unreadable", "preserve me")
    readable = store.save("readable", "recover me")
    original_iterdir = Path.iterdir

    def denied_iterdir(path):
        if path == inaccessible.snapshot_path.parent:
            raise PermissionError("Cannot list recovery directory")
        return original_iterdir(path)

    monkeypatch.setattr(Path, "iterdir", denied_iterdir)
    scan = store.scan()
    assert scan.entries == (readable,)
    assert len(scan.issues) == 1
    assert scan.issues[0].snapshot_path == inaccessible.snapshot_path.parent
    assert "Cannot list" in scan.issues[0].message
    assert inaccessible.snapshot_path.read_bytes()


def test_unreadable_recovery_root_is_reported_without_deleting_data(tmp_path, monkeypatch):
    store = RecoveryStore(tmp_path / "recovery")
    entry = store.save("doc", "preserved")
    original_iterdir = Path.iterdir

    def denied_iterdir(path):
        if path == store.root:
            raise PermissionError("Cannot list recovery root")
        return original_iterdir(path)

    monkeypatch.setattr(Path, "iterdir", denied_iterdir)
    scan = store.scan()
    assert not scan.entries
    assert len(scan.issues) == 1
    assert scan.issues[0].snapshot_path == store.root
    assert "Cannot list recovery root" in scan.issues[0].message
    assert entry.snapshot_path.exists()


def test_symbolic_link_snapshot_is_reported_and_preserved_by_automatic_cleanup(tmp_path):
    store = RecoveryStore(tmp_path / "recovery", retention=1)
    entry = store.save("doc", "original")
    external = tmp_path / "external.json"
    external.write_bytes(entry.snapshot_path.read_bytes())
    entry.snapshot_path.unlink()
    entry.snapshot_path.symlink_to(external)
    original = external.read_bytes()

    scan = store.scan()
    assert not scan.entries
    assert len(scan.issues) == 1
    assert "symbolic link" in scan.issues[0].message
    store.save("doc", "new snapshot")
    store.discard_document("doc")
    assert entry.snapshot_path.is_symlink()
    assert external.read_bytes() == original
    store.discard()
    assert not entry.snapshot_path.is_symlink()
    assert external.read_bytes() == original


@pytest.mark.parametrize("error_type", [OSError, RuntimeError])
def test_directory_resolution_failure_does_not_hide_valid_snapshots(tmp_path, monkeypatch, error_type):
    store = RecoveryStore(tmp_path / "recovery")
    damaged = store.save("damaged", "preserved")
    valid = store.save("valid", "readable")
    original_resolve = Path.resolve

    def failed_resolve(path, *args, **kwargs):
        if path == damaged.snapshot_path.parent:
            raise error_type("Cannot resolve recovery directory")
        return original_resolve(path, *args, **kwargs)

    monkeypatch.setattr(Path, "resolve", failed_resolve)
    scan = store.scan()
    assert scan.entries == (valid,)
    assert len(scan.issues) == 1
    assert scan.issues[0].snapshot_path == damaged.snapshot_path.parent
    assert "Cannot resolve" in scan.issues[0].message
    assert damaged.snapshot_path.exists()


@pytest.mark.parametrize("field", ["canonical_path", "project_path"])
@pytest.mark.parametrize("invalid_path", ["", "bad\x00path"])
def test_invalid_recovery_paths_are_diagnosed_and_preserved(tmp_path, field, invalid_path):
    store = RecoveryStore(tmp_path / "recovery", retention=1)
    damaged = store.save("doc", "preserve draft")
    payload = json.loads(damaged.snapshot_path.read_text(encoding="utf-8"))
    payload[field] = invalid_path
    damaged.snapshot_path.write_text(json.dumps(payload), encoding="utf-8")
    original = damaged.snapshot_path.read_bytes()
    valid = store.save("other", "readable")

    scan = store.scan()
    assert scan.entries == (valid,)
    assert len(scan.issues) == 1
    assert field in scan.issues[0].message
    store.save("doc", "new draft")
    store.discard_document("doc")
    assert damaged.snapshot_path.read_bytes() == original
    assert store.restore(valid).text == "readable"


def test_recovery_does_not_rebind_a_canonical_file_missing_before_capture(tmp_path):
    canonical = tmp_path / "deleted.txt"
    store = RecoveryStore(tmp_path / "recovery")
    expected = store.digest(b"saved manuscript")
    entry = store.save("document", "unsaved edits", canonical_path=canonical, canonical_digest=expected)
    assert entry.canonical_existed
    with pytest.raises(RecoveryConflictError, match="removed"):
        store.restore(entry)


def test_recovery_restores_last_saved_base_and_bom(tmp_path):
    from codecs import BOM_UTF8
    from app.document.file_manager import FileManager

    canonical = tmp_path / "draft.txt"
    canonical.write_bytes(BOM_UTF8 + b"saved base\r\n")
    store = RecoveryStore(tmp_path / "recovery")
    document = store.restore(store.save("doc", "recovered draft\n", canonical_path=canonical))
    assert document._saved_text == "saved base\n" and document.dirty
    FileManager().save(document)
    assert canonical.read_bytes() == BOM_UTF8 + b"recovered draft\r\n"


def test_recovery_scan_hashes_each_canonical_path_once(monkeypatch, tmp_path):
    from app.document import recovery

    canonical = tmp_path / "draft.txt"
    canonical.write_text("base one", encoding="utf-8")
    store = RecoveryStore(tmp_path / "recovery")
    old = store.save("doc", "older edit", canonical_path=canonical)
    canonical.write_text("base two", encoding="utf-8")
    current = store.save("doc", "newer edit", canonical_path=canonical)

    fingerprint = recovery.digest_regular_file
    calls = []

    def record(path):
        calls.append(path)
        return fingerprint(path)

    monkeypatch.setattr(recovery, "digest_regular_file", record)
    statuses = {item.snapshot_id: item.state for item in store.scan().file_statuses}
    assert statuses == {old.snapshot_id: "changed", current.snapshot_id: "unchanged"}
    assert calls == [canonical]


def test_recovery_scan_isolates_an_unreadable_nested_snapshot(tmp_path):
    store = RecoveryStore(tmp_path / "recovery")
    valid = store.save("doc", "preserved")
    malformed = valid.snapshot_path.parent / "too-deep.json"
    depth = 10_000
    malformed.write_text("[" * depth + "0" + "]" * depth, encoding="utf-8")
    store.save("doc", "more writing")
    scan = store.scan()
    assert {entry.text for entry in scan.entries} == {"preserved", "more writing"}
    assert len(scan.issues) == 1
    assert scan.issues[0].snapshot_path == malformed
    assert "nesting" in scan.issues[0].message
