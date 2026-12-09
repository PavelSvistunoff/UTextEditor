import json
import os
import subprocess
import sys

import pytest

from app.document.revisions import RevisionStore


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="FIFOs are unavailable")
def test_fifo_revision_is_reported_without_blocking_other_snapshots(tmp_path):
    store = RevisionStore(tmp_path / "revisions")
    valid = create_snapshot(store, order=[], titles={}, documents={})
    fifo = store.root / "damaged.json"
    os.mkfifo(fifo)
    script = """
import sys
from app.document.revisions import RevisionStore
snapshots, issues = RevisionStore(sys.argv[1]).list_snapshots()
assert len(snapshots) == 1 and len(issues) == 1
assert 'not a regular file' in issues[0].message
"""
    subprocess.run([sys.executable, "-c", script, str(store.root)], check=True, timeout=3)
    assert fifo.exists() and valid.snapshot_path.exists()


def create_snapshot(store, *, order, titles, documents):
    return store.create(
        "Draft",
        structure={"chapter_ids": ["chapter"]},
        scene_order=order,
        scene_titles=titles,
        documents=documents,
    )


def test_snapshot_captures_in_memory_state_and_text_comparison(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    before = create_snapshot(
        store,
        order=["one"],
        titles={"one": "Opening"},
        documents={"one": "A first draft.\n"},
    )
    after = create_snapshot(
        store,
        order=["one", "two"],
        titles={"one": "Beginning", "two": "New scene"},
        documents={"one": "A revised draft.\n", "two": "Added text."},
    )

    comparison = store.compare(before, after)

    assert [(change.scene_id, change.kind) for change in comparison.changes] == [
        ("two", "added"),
        ("one", "title-changed"),
        ("one", "text-changed"),
    ]
    text_change = next(change for change in comparison.changes if change.kind == "text-changed")
    assert "-A first draft." in text_change.diff
    assert "+A revised draft." in text_change.diff
    assert before.documents["one"] == "A first draft.\n"


@pytest.mark.parametrize("item_type", ["scene", "note"])
def test_comparison_keeps_unterminated_lines_separate_and_reports_newline_changes(tmp_path, item_type) -> None:
    store = RevisionStore(tmp_path / "revisions")

    def snapshot(text):
        if item_type == "scene":
            return create_snapshot(store, order=["item"], titles={"item": "Title"}, documents={"item": text})
        return store.create("Draft", structure={"notes": [{"id": "item", "title": "Title", "type": "note"}]},
                            scene_order=[], scene_titles={}, documents={"item": text})

    before = snapshot("old")
    after = snapshot("new")
    diff = next(c.diff for c in store.compare(before, after).changes if c.kind == "text-changed")
    assert "-old\n\\ No newline at end of file\n+new\n\\ No newline at end of file\n" in diff

    with_newline = snapshot("old\n")
    diff = next(c.diff for c in store.compare(before, with_newline).changes if c.kind == "text-changed")
    assert "-old\n\\ No newline at end of file\n+old\n" in diff

    unicode_separator = snapshot("one\u2028two\n")
    unicode_changed = snapshot("one\u2028three\n")
    diff = next(c.diff for c in store.compare(unicode_separator, unicode_changed).changes if c.kind == "text-changed")
    assert "\\ No newline at end of file" not in diff
    assert "-one\u2028two\n+one\u2028three\n" in diff


def test_comparison_reports_removal_and_reorder_without_false_moves_from_additions(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    before = create_snapshot(
        store,
        order=["one", "two"],
        titles={"one": "One", "two": "Two"},
        documents={"one": "1", "two": "2"},
    )
    after = create_snapshot(
        store,
        order=["new", "two"],
        titles={"new": "New", "two": "Two"},
        documents={"new": "new", "two": "2"},
    )

    changes = store.compare(before, after).changes

    assert {(change.scene_id, change.kind) for change in changes} == {
        ("one", "removed"),
        ("new", "added"),
    }


def test_reordered_scenes_are_reported_as_moved(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    before = create_snapshot(
        store,
        order=["one", "two"],
        titles={"one": "One", "two": "Two"},
        documents={"one": "1", "two": "2"},
    )
    after = create_snapshot(
        store,
        order=["two", "one"],
        titles={"one": "One", "two": "Two"},
        documents={"one": "1", "two": "2"},
    )

    assert {(change.scene_id, change.kind) for change in store.compare(before, after).changes} == {
        ("one", "moved"),
        ("two", "moved"),
    }


def test_comparison_reports_chapter_changes_without_false_moves_for_additions(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    def snapshot(chapters):
        return store.create("Draft", structure={"chapters": chapters}, scene_order=[],
                            scene_titles={}, documents={})
    before = snapshot([{"id": "a", "title": "Alpha"}, {"id": "b", "title": "Beta"},
                       {"id": "removed", "title": "Old"}])
    after = snapshot([{"id": "new", "title": "New"}, {"id": "b", "title": "Beta"},
                      {"id": "a", "title": "Renamed"}])
    changes = store.compare(before, after).changes
    assert {(c.item_id, c.kind, c.item_type) for c in changes} == {
        ("removed", "removed", "chapter"), ("new", "added", "chapter"),
        ("a", "moved", "chapter"), ("b", "moved", "chapter"),
        ("a", "title-changed", "chapter"),
    }
    assert next(c for c in changes if c.kind == "title-changed").old_title == "Alpha"
    unchanged_order = snapshot([{"id": "new", "title": "New"},
                                {"id": "a", "title": "Alpha"}, {"id": "b", "title": "Beta"}])
    assert not any(c.kind == "moved" for c in store.compare(before, unchanged_order).changes)


def test_comparison_reports_added_and_removed_directed_links(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    def snapshot(links):
        return store.create("Draft", structure={"links": links}, scene_order=[], scene_titles={}, documents={})
    before = snapshot([{"source_id": "note", "target_id": "scene"}])
    after = snapshot([{"source_id": "scene", "target_id": "note"}])
    assert [(c.item_id, c.kind, c.item_type) for c in store.compare(before, after).changes] == [
        ("note → scene", "removed", "link"), ("scene → note", "added", "link")
    ]


def test_comparison_reports_scene_chapter_changes_even_if_flat_order_is_unchanged(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    def snapshot(chapters, ungrouped):
        return store.create("Draft", structure={"chapters": chapters, "ungrouped_scenes": ungrouped},
                            scene_order=["scene"], scene_titles={"scene": "Opening"}, documents={"scene": "text"})
    before = snapshot([{"id": "a", "title": "Chapter", "scenes": [{"id": "scene"}]}], [])
    after = snapshot([{"id": "a", "title": "Chapter", "scenes": []}], [{"id": "scene"}])
    change, = store.compare(before, after).changes
    assert change.kind == "chapter-changed" and change.item_id == "scene"
    assert (change.old_chapter_id, change.new_chapter_id) == ("a", None)
    reverse, = store.compare(after, before).changes
    assert (reverse.old_chapter_id, reverse.new_chapter_id) == (None, "a")


def test_chapter_reordering_does_not_report_its_scenes_as_moved(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")

    def snapshot(chapters):
        order = [scene["id"] for chapter in chapters for scene in chapter["scenes"]]
        return store.create("Draft", structure={"chapters": chapters, "ungrouped_scenes": []},
                            scene_order=order, scene_titles={key: key for key in order},
                            documents={key: key for key in order})

    chapter_a = {"id": "a", "title": "A", "scenes": [{"id": "one"}, {"id": "two"}]}
    chapter_b = {"id": "b", "title": "B", "scenes": [{"id": "three"}]}
    before = snapshot([chapter_a, chapter_b])
    after = snapshot([chapter_b, chapter_a])
    changes = store.compare(before, after).changes
    assert {(c.item_id, c.item_type, c.kind) for c in changes} == {
        ("a", "chapter", "moved"), ("b", "chapter", "moved")}
    reordered = snapshot([{**chapter_a, "scenes": list(reversed(chapter_a["scenes"]))}, chapter_b])
    assert {(c.item_id, c.item_type, c.kind) for c in store.compare(before, reordered).changes} == {
        ("one", "scene", "moved"), ("two", "scene", "moved")}


def test_comparison_reports_project_title_and_scene_and_note_path_changes(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    def snapshot(title, scene_path, note_path):
        return store.create("Draft", structure={
            "title": title, "chapters": [],
            "ungrouped_scenes": [{"id": "scene", "path": scene_path}],
            "notes": [{"id": "note", "title": "Reference", "type": "general", "path": note_path}],
        }, scene_order=["scene"], scene_titles={"scene": "Opening"},
            documents={"scene": "text", "note": "reference"})
    before = snapshot("Old project", "manuscript/old.txt", "notes/old.txt")
    after = snapshot("New project", "manuscript/new.txt", "notes/new.txt")
    changes = store.compare(before, after).changes
    assert [(c.item_id, c.kind, c.item_type) for c in changes] == [
        ("project", "title-changed", "project"), ("scene", "path-changed", "scene"),
        ("note", "path-changed", "note"),
    ]
    assert (changes[1].old_path, changes[1].new_path) == ("manuscript/old.txt", "manuscript/new.txt")
    assert (changes[2].old_path, changes[2].new_path) == ("notes/old.txt", "notes/new.txt")


def test_comparison_reports_project_identity_and_version_when_captured(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")

    def snapshot(structure):
        return store.create("Draft", structure=structure, scene_order=[], scene_titles={}, documents={})

    before = snapshot({"project_id": "first", "format_version": 1})
    after = snapshot({"project_id": "second", "format_version": 2})
    change, = store.compare(before, after).changes
    assert (change.item_type, change.kind, change.changed_fields) == (
        "project", "metadata-changed", ("format_version", "project_id"))
    assert '"first"' in change.diff and '"second"' in change.diff
    assert not store.compare(snapshot({}), before).changes


@pytest.mark.parametrize("field,item_type", [("characters", "character"),
                                             ("character_relationships", "relationship")])
def test_comparison_reports_metadata_reordering_without_false_moves_for_additions(tmp_path, field, item_type) -> None:
    store = RevisionStore(tmp_path / "revisions")

    def snapshot(ids):
        return store.create("Draft", structure={field: [{"id": value} for value in ids]},
                            scene_order=[], scene_titles={}, documents={})

    before = snapshot(["a", "b", "removed"])
    same_order = snapshot(["new", "a", "b"])
    assert not any(c.kind == "moved" for c in store.compare(before, same_order).changes)
    reordered = snapshot(["new", "b", "a"])
    assert {(c.item_id, c.kind, c.item_type) for c in store.compare(before, reordered).changes} == {
        ("removed", "removed", item_type), ("new", "added", item_type),
        ("a", "moved", item_type), ("b", "moved", item_type),
    }


def test_comparison_reports_character_and_directed_relationship_metadata(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    def snapshot(characters, relationships):
        return store.create("Draft", structure={"characters": characters, "character_relationships": relationships},
                            scene_order=[], scene_titles={}, documents={})
    before = snapshot([{"id": "same", "full_name": "Mira", "goals": ["leave"]},
                       {"id": "removed", "full_name": "Mira"}],
                      [{"id": "rel", "source_id": "same", "target_id": "removed", "trust": 1}])
    after = snapshot([{"id": "same", "full_name": "Mira", "goals": ["stay"]},
                      {"id": "added", "full_name": "Mira"}],
                     [{"id": "rel", "source_id": "same", "target_id": "removed", "trust": 2}])
    changes = store.compare(before, after).changes
    assert [(c.item_id, c.kind, c.item_type) for c in changes] == [
        ("removed", "removed", "character"), ("added", "added", "character"),
        ("same", "metadata-changed", "character"), ("rel", "metadata-changed", "relationship"),
    ]
    assert changes[2].changed_fields == ("goals",)
    assert changes[3].changed_fields == ("trust",)
    assert '-    "leave"' in changes[2].diff
    assert '+    "stay"' in changes[2].diff
    assert '-  "trust": 1' in changes[3].diff
    assert '+  "trust": 2' in changes[3].diff
    assert '-  "full_name": "Mira"' in changes[0].diff
    assert '+  "full_name": "Mira"' in changes[1].diff
    assert not store.compare(after, after).changes


def test_metadata_diff_preserves_unicode_missing_values_and_captured_snapshots(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    def snapshot(record):
        return store.create("Draft", structure={"characters": [record]},
                            scene_order=[], scene_titles={}, documents={})

    before = snapshot({"id": "mira", "full_name": "Міра", "portrait": None})
    after = snapshot({"full_name": "Міра", "id": "mira", "goals": ["<stay>", "leave\nlater"]})
    captured = [path.read_bytes() for path in (before.snapshot_path, after.snapshot_path)]
    change, = store.compare(before, after).changes
    assert change.changed_fields == ("goals", "portrait")
    assert '-  "portrait": null' in change.diff
    assert '+    "<stay>"' in change.diff
    assert '"leave\\nlater"' in change.diff
    assert '"Міра"' in change.diff
    assert "\\u041c" not in change.diff
    assert change.diff == store.compare(before, after).changes[0].diff
    assert [path.read_bytes() for path in (before.snapshot_path, after.snapshot_path)] == captured
    assert before.structure["characters"][0]["portrait"] is None
    assert "portrait" not in after.structure["characters"][0]


def test_comparison_reports_scene_character_associations_by_stable_id(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    def snapshot(associations):
        scene = {"id": "scene", "character_associations": associations}
        return store.create("Draft", structure={"chapters": [], "ungrouped_scenes": [scene]},
                            scene_order=["scene"], scene_titles={"scene": "Opening"}, documents={"scene": "text"})
    before = snapshot([{"character_id": "removed", "presence": "present"},
                       {"character_id": "same", "presence": "present"}])
    after = snapshot([{"character_id": "same", "presence": "mentioned"},
                      {"character_id": "added", "presence": "present"}])
    changes = store.compare(before, after).changes
    assert [(c.item_id, c.kind, c.character_id) for c in changes] == [
        ("scene", "association-removed", "removed"), ("scene", "association-added", "added"),
        ("scene", "association-changed", "same"),
    ]
    assert changes[2].changed_fields == ("presence",)
    assert '-  "presence": "present"' in changes[2].diff
    assert '+  "presence": "mentioned"' in changes[2].diff
    assert '-  "character_id": "removed"' in changes[0].diff
    assert '+  "character_id": "added"' in changes[1].diff
    reordered = snapshot(list(reversed(before.structure["ungrouped_scenes"][0]["character_associations"])))
    assert not store.compare(before, reordered).changes


def test_removing_scene_does_not_mark_later_scenes_as_moved(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    before = create_snapshot(
        store,
        order=["first", "removed", "last"],
        titles={"first": "First", "removed": "Removed", "last": "Last"},
        documents={"first": "1", "removed": "2", "last": "3"},
    )
    after = create_snapshot(
        store,
        order=["first", "last"],
        titles={"first": "First", "last": "Last"},
        documents={"first": "1", "last": "3"},
    )

    changes = store.compare(before, after).changes

    assert [(change.scene_id, change.kind) for change in changes] == [
        ("removed", "removed")
    ]


def test_comparison_reports_reference_note_content_titles_types_and_removal(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    before = store.create(
        "Before",
        structure={"notes": [
            {"id": "character", "title": "Mira", "type": "character"},
            {"id": "setting", "title": "Old House", "type": "setting"},
        ]},
        scene_order=[],
        scene_titles={},
        documents={"character": "She has dark hair.\n", "setting": "A cottage."},
    )
    after = store.create(
        "After",
        structure={"notes": [
            {"id": "character", "title": "Mira Venn", "type": "research"},
            {"id": "new-note", "title": "Timeline", "type": "timeline"},
        ]},
        scene_order=[],
        scene_titles={},
        documents={"character": "She has silver hair.\n", "new-note": "Winter, then spring."},
    )

    changes = store.compare(before, after).changes

    assert [(change.item_id, change.kind, change.item_type) for change in changes] == [
        ("setting", "removed", "note"),
        ("new-note", "added", "note"),
        ("character", "title-changed", "note"),
        ("character", "type-changed", "note"),
        ("character", "text-changed", "note"),
    ]
    type_change = next(change for change in changes if change.kind == "type-changed")
    assert (type_change.old_note_type, type_change.new_note_type) == ("character", "research")
    text_change = next(change for change in changes if change.kind == "text-changed")
    assert "-She has dark hair." in text_change.diff
    assert "+She has silver hair." in text_change.diff


def test_incomplete_snapshot_is_rejected_and_no_file_is_written(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")

    with pytest.raises(ValueError, match="incomplete"):
        create_snapshot(store, order=["missing"], titles={}, documents={})

    assert not store.root.exists()


def test_snapshot_rejects_reference_note_without_captured_text(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")

    with pytest.raises(ValueError, match="reference-note text is unavailable"):
        store.create(
            "Incomplete note snapshot",
            structure={"notes": [{"id": "note", "title": "Character", "type": "character"}]},
            scene_order=[],
            scene_titles={},
            documents={},
        )

    assert not store.root.exists()


def test_corrupt_snapshot_is_reported_not_loaded_or_deleted(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    snapshot = create_snapshot(
        store, order=["one"], titles={"one": "One"}, documents={"one": "text"}
    )
    payload = json.loads(snapshot.snapshot_path.read_text(encoding="utf-8"))
    payload["documents"]["one"] = "corrupted"
    snapshot.snapshot_path.write_text(json.dumps(payload), encoding="utf-8")

    snapshots, issues = store.list_snapshots()

    assert not snapshots
    assert len(issues) == 1
    assert snapshot.snapshot_path.exists()


def test_delete_requires_confirmation_and_only_removes_snapshot(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    snapshot = create_snapshot(
        store, order=["one"], titles={"one": "One"}, documents={"one": "text"}
    )

    with pytest.raises(PermissionError, match="confirmation"):
        store.delete(snapshot)
    store.delete(snapshot, confirmed=True)

    assert not snapshot.snapshot_path.exists()


def test_delete_rejects_snapshot_replaced_after_selection(tmp_path) -> None:
    store = RevisionStore(tmp_path / "revisions")
    selected = create_snapshot(store, order=["one"], titles={}, documents={"one": "first"})
    replacement = create_snapshot(store, order=["one"], titles={}, documents={"one": "second"})
    selected.snapshot_path.write_bytes(replacement.snapshot_path.read_bytes())

    with pytest.raises(ValueError, match="changed since"):
        store.delete(selected, confirmed=True)
    assert store.read(selected.snapshot_path).documents["one"] == "second"


def rewrite_snapshot_timestamp(store, snapshot, timestamp):
    payload = json.loads(snapshot.snapshot_path.read_text(encoding="utf-8"))
    payload["captured_at"] = timestamp
    payload["digest"] = store._digest(store._serialize({key: value for key, value in payload.items() if key != "digest"}))
    snapshot.snapshot_path.write_bytes(store._serialize(payload))


@pytest.mark.parametrize("timestamp", ["invalid", "2026-10-31T12:00:00"])
def test_invalid_revision_timestamp_is_diagnosed_without_hiding_valid_snapshot(tmp_path, timestamp):
    store = RevisionStore(tmp_path / "revisions")
    valid = create_snapshot(store, order=[], titles={}, documents={})
    damaged = create_snapshot(store, order=[], titles={}, documents={})
    rewrite_snapshot_timestamp(store, damaged, timestamp)
    snapshots, issues = store.list_snapshots()
    assert snapshots == (valid,)
    assert len(issues) == 1 and "timestamp" in issues[0].message
    assert damaged.snapshot_path.exists()


def test_revision_history_orders_capture_times_by_instant(tmp_path):
    store = RevisionStore(tmp_path / "revisions")
    earlier = create_snapshot(store, order=[], titles={}, documents={})
    later = create_snapshot(store, order=[], titles={}, documents={})
    rewrite_snapshot_timestamp(store, earlier, "2026-10-31T12:00:00+02:00")
    rewrite_snapshot_timestamp(store, later, "2026-10-31T11:00:00+00:00")
    snapshots, issues = store.list_snapshots()
    assert not issues
    assert [snapshot.snapshot_id for snapshot in snapshots] == [later.snapshot_id, earlier.snapshot_id]


def test_revision_directory_listing_failure_is_reported_and_preserves_snapshots(tmp_path, monkeypatch):
    from pathlib import Path
    store = RevisionStore(tmp_path / "revisions")
    snapshot = create_snapshot(store, order=[], titles={}, documents={})
    original = Path.iterdir

    def denied(path):
        if path == store.root:
            raise PermissionError("Cannot list revision directory")
        return original(path)

    monkeypatch.setattr(Path, "iterdir", denied)
    snapshots, issues = store.list_snapshots()
    assert not snapshots
    assert len(issues) == 1 and issues[0].snapshot_path == store.root
    assert "Cannot list" in issues[0].message
    assert snapshot.snapshot_path.exists()


def test_symbolic_link_revision_is_reported_without_hiding_valid_snapshot(tmp_path):
    store = RevisionStore(tmp_path / "revisions")
    valid = create_snapshot(store, order=[], titles={}, documents={})
    external = tmp_path / "external.json"
    external.write_bytes(valid.snapshot_path.read_bytes())
    linked = store.root / "linked.json"
    linked.symlink_to(external)
    snapshots, issues = store.list_snapshots()
    assert snapshots == (valid,)
    assert len(issues) == 1 and "symbolic link" in issues[0].message
    with pytest.raises(ValueError, match="symbolic link"):
        store.read(linked)
    assert linked.is_symlink() and external.exists()


def test_reference_note_reordering_ignores_additions_and_removals(tmp_path):
    store = RevisionStore(tmp_path / "revisions")

    def snapshot(ids):
        return store.create("Draft", structure={"notes": [
            {"id": item, "title": "Same title", "type": "general"} for item in ids
        ]}, scene_order=[], scene_titles={}, documents={item: "text" for item in ids})

    before = snapshot(["removed", "one", "two"])
    inserted = snapshot(["new", "one", "two"])
    assert not [change for change in store.compare(before, inserted).changes if change.kind == "moved"]
    reordered = snapshot(["new", "two", "one"])
    moved = [change for change in store.compare(before, reordered).changes if change.kind == "moved"]
    assert [(change.item_id, change.item_type) for change in moved] == [("one", "note"), ("two", "note")]


def test_comparison_preserves_order_across_all_changed_item_categories(tmp_path):
    store = RevisionStore(tmp_path / "revisions")

    def snapshot(label, note_type):
        return store.create(
            label,
            structure={
                "title": label,
                "chapters": [{"id": "chapter", "title": label, "scenes": [
                    {"id": "scene", "title": label, "path": "scene.txt"},
                ]}],
                "ungrouped_scenes": [],
                "notes": [{"id": "note", "title": label, "type": note_type, "path": "note.txt"}],
                "links": [] if label == "Before" else [{"source_id": "note", "target_id": "scene"}],
                "characters": [{"id": "character", "full_name": label}],
            },
            scene_order=["scene"], scene_titles={"scene": label},
            documents={"scene": label, "note": label},
        )

    before, after = snapshot("Before", "general"), snapshot("After", "research")
    changes = store.compare(before, after).changes

    assert [(change.item_type, change.kind) for change in changes] == [
        ("project", "title-changed"), ("chapter", "title-changed"),
        ("scene", "title-changed"), ("scene", "text-changed"),
        ("note", "title-changed"), ("note", "type-changed"), ("note", "text-changed"),
        ("link", "added"), ("character", "metadata-changed"),
    ]
    assert before.documents == {"scene": "Before", "note": "Before"}
    assert after.documents == {"scene": "After", "note": "After"}


@pytest.mark.parametrize("store_kind", ["revision", "recovery"])
@pytest.mark.parametrize("failure_step", ["fsync", "replace"])
def test_snapshot_write_failure_preserves_prior_snapshot_and_removes_staging(
    tmp_path, monkeypatch, store_kind, failure_step,
):
    from app.document.recovery import RecoveryStore

    store = RevisionStore(tmp_path / "snapshots") if store_kind == "revision" else RecoveryStore(tmp_path / "snapshots")

    def capture(text):
        if store_kind == "revision":
            return create_snapshot(store, order=["scene"], titles={"scene": "Scene"}, documents={"scene": text})
        return store.save("document", text)

    previous = capture("Original snapshot")
    original_bytes = previous.snapshot_path.read_bytes()

    def fail(*args):
        raise OSError("Injected snapshot write failure")

    monkeypatch.setattr(os, failure_step, fail)
    with pytest.raises(OSError, match="Injected snapshot write failure"):
        capture("New unsaved manuscript")

    assert previous.snapshot_path.read_bytes() == original_bytes
    assert list(store.root.rglob("*.json")) == [previous.snapshot_path]
    assert not list(store.root.rglob("*.tmp"))


def test_revision_listing_isolates_an_unreadable_nested_snapshot(tmp_path):
    store = RevisionStore(tmp_path / "revisions")
    valid = create_snapshot(store, order=[], titles={}, documents={})
    malformed = store.root / "too-deep.json"
    depth = 10_000
    malformed.write_text("[" * depth + "0" + "]" * depth, encoding="utf-8")
    snapshots, issues = store.list_snapshots()
    assert snapshots == (valid,)
    assert len(issues) == 1
    assert issues[0].snapshot_path == malformed
    assert "nesting" in issues[0].message
