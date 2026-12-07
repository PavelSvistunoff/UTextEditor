import pytest
from PySide6.QtWidgets import QDialog, QMessageBox

from app.document.revisions import RevisionStore
from app.ui.rag_completion import RAGCompletionDialog
from app.ui.scene_drafting import SceneDraftOptions, SceneDraftReview
from test_rag_completion_ui import application, scene_window, wait


def setup_review(window, monkeypatch, *, choice=QDialog.DialogCode.Accepted, context=None):
    warnings, calls = [], []
    window.settings.ai_context_consent_host = window.provider.host
    monkeypatch.setattr(SceneDraftOptions, "exec", lambda _dialog: QDialog.DialogCode.Accepted)
    monkeypatch.setattr(RAGCompletionDialog, "exec", context or (lambda _dialog: QDialog.DialogCode.Accepted))
    monkeypatch.setattr(SceneDraftReview, "exec", choice if callable(choice) else lambda _dialog: choice)
    monkeypatch.setattr(QMessageBox, "warning", lambda *_args: warnings.append(_args[-1]))
    monkeypatch.setattr(window.provider, "generate_private", lambda prompt, **_kwargs:
                        calls.append(prompt) or "A new scene draft.")
    return calls, warnings


def test_tree_target_is_not_active_tab_and_does_not_autosave(scene_window, application, monkeypatch):
    window, project, scene, _note, original_editor = scene_window
    empty = project.add_scene("A separate scene")
    calls, warnings = setup_review(window, monkeypatch)
    window._handle_project_context_action("generate_scene", "scene", empty.id)
    wait(lambda: bool(calls) and window._generate_worker is None, application)
    editor = window.tabs.current_editor()
    assert window._project_documents[editor].item_id == empty.id and editor is not original_editor
    assert not warnings and editor.toPlainText() == "A new scene draft."
    assert editor.document_state.dirty and project.read_scene(empty.id) == ""
    window.settings.autosave_enabled = True
    window._autosave_project_document(editor)
    assert editor not in window._saving_editors and project.read_scene(empty.id) == ""
    before = original_editor.toPlainText()
    editor.undo()
    assert editor.toPlainText() == "" and original_editor.toPlainText() == before
    editor.redo()
    assert editor.toPlainText() == "A new scene draft."


@pytest.mark.parametrize("result", ["stage", "retry", "reject", "snapshot_failure", "edited"])
def test_regenerate_preserves_snapshot_and_original_undo(scene_window, application, monkeypatch, result):
    window, project, scene, _note, editor = scene_window
    before = editor.toPlainText()
    editor.insertPlainText(" author edit")
    unsaved = editor.toPlainText()
    reviews = []
    def review(_dialog):
        reviews.append(True)
        if result == "retry" and len(reviews) == 1:
            return SceneDraftReview.RETRY
        if result == "edited":
            editor.insertPlainText(" newer")
        return QDialog.DialogCode.Rejected if result == "reject" else QDialog.DialogCode.Accepted

    calls, warnings = setup_review(window, monkeypatch, choice=review)
    if result == "snapshot_failure":
        monkeypatch.setattr(RevisionStore, "create", lambda *_args, **_kwargs:
                            (_ for _ in ()).throw(OSError("snapshot failed")))
    window._draft_active_project_scene(True)
    wait(lambda: bool(reviews) and window._generate_worker is None, application)
    assert bool(warnings) is (result == "snapshot_failure")
    assert project.read_scene(scene.id) == before
    if result in {"stage", "retry"}:
        assert editor.toPlainText() == "A new scene draft." and len(calls) == (2 if result == "retry" else 1)
        snapshots, _issues = RevisionStore(project.root / ".utexteditor" / "revisions").list_snapshots()
        assert snapshots[0].documents[scene.id] == unsaved
        editor.undo()
        assert editor.toPlainText() == unsaved
        editor.undo()
        assert editor.toPlainText() == before
    elif result == "edited":
        assert editor.toPlainText().endswith(" newer")
    else:
        assert editor.toPlainText() == unsaved


def test_generate_refuses_unsaved_nonempty_scene(scene_window, application, monkeypatch):
    window, project, _scene, _note, _editor = scene_window
    target = project.add_scene("Empty on disk")
    window._open_project_document("scene", target.id)
    wait(lambda: window._project_documents.get(window.tabs.current_editor()).item_id == target.id, application)
    editor = window.tabs.current_editor()
    editor.insertPlainText("Unsaved text")
    calls, warnings = setup_review(window, monkeypatch)
    window._draft_active_project_scene(False)
    wait(lambda: bool(warnings) and window._generate_worker is None, application)
    assert not calls and editor.toPlainText() == "Unsaved text"


def test_scene_stays_staged_when_explicit_save_finds_external_change(scene_window, application, monkeypatch):
    window, project, scene, _note, editor = scene_window
    calls, warnings = setup_review(window, monkeypatch)
    window._draft_active_project_scene(True)
    wait(lambda: bool(calls) and window._generate_worker is None, application)
    (project.root / scene.path).write_text("External author edit", encoding="utf-8")
    saved = []
    window._save_editor(editor, callback=saved.append)
    wait(lambda: bool(saved), application)
    assert saved == [False] and warnings
    assert editor.document_state.dirty and editor.toPlainText() == "A new scene draft."
    assert project.read_scene(scene.id) == "External author edit"


def test_native_generate_regenerate_and_undo(scene_window, application, monkeypatch):
    from PySide6.QtCore import QTimer, Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QDialogButtonBox

    if application.platformName() in {"offscreen", "minimal"}:
        pytest.skip("Requires a native Qt window system")
    window, project, _scene, _note, _editor = scene_window
    window.show()
    window.settings.ai_context_consent_host = window.provider.host
    target = project.add_scene("Native empty")
    responses, calls = iter(("First native draft.", "Second native draft.")), []
    monkeypatch.setattr(window.provider, "generate_private", lambda prompt, **_kwargs:
                        calls.append(prompt) or next(responses))

    def native_accept(cls, button):
        original = cls.exec

        def run(dialog):
            def approve():
                handle = button(dialog)
                handle.setFocus()
                QTest.keyClick(handle, Qt.Key.Key_Space)
            QTimer.singleShot(0, approve)
            return original(dialog)

        monkeypatch.setattr(cls, "exec", run)

    native_accept(SceneDraftOptions, lambda dialog: dialog.findChild(QDialogButtonBox).button(
        QDialogButtonBox.StandardButton.Ok))
    native_accept(RAGCompletionDialog, lambda dialog: dialog.send_button)
    native_accept(SceneDraftReview, lambda dialog: dialog.findChild(QDialogButtonBox).button(
        QDialogButtonBox.StandardButton.Ok))

    window._handle_project_context_action("generate_scene", "scene", target.id)
    wait(lambda: len(calls) == 1 and window._generate_worker is None, application)
    editor = window.tabs.current_editor()
    assert editor.toPlainText() == "First native draft." and project.read_scene(target.id) == ""
    window._draft_active_project_scene(True)
    wait(lambda: len(calls) == 2 and window._generate_worker is None, application)
    assert editor.toPlainText() == "Second native draft."
    snapshots, errors = RevisionStore(project.root / ".utexteditor" / "revisions").list_snapshots()
    assert not errors and snapshots[0].documents[target.id] == "First native draft."
    editor.undo()
    assert editor.toPlainText() == "First native draft."
    assert project.read_scene(target.id) == ""
    saved = []
    window._save_editor(editor, callback=saved.append)
    wait(lambda: bool(saved), application)
    assert saved == [True] and project.read_scene(target.id) == "First native draft."


@pytest.mark.parametrize("change", ["buffer", "settings"])
def test_edits_after_snapshot_do_not_replace_original(scene_window, application, monkeypatch, change):
    from threading import Event
    from PySide6.QtCore import QTimer
    from app.ui import scene_drafting

    window, project, scene, _note, editor = scene_window
    before = editor.toPlainText()
    calls, warnings = setup_review(window, monkeypatch)
    original = scene_drafting.preserve_scene_original
    edited = Event()

    def edit():
        if change == "buffer":
            editor.insertPlainText(" new author edit")
        else:
            window._settings_generation += 1
        edited.set()

    def preserve(*args, **kwargs):
        original(*args, **kwargs)
        QTimer.singleShot(0, window, edit)
        assert edited.wait(5), "GUI edit did not follow snapshot"

    monkeypatch.setattr(scene_drafting, "preserve_scene_original", preserve)
    window._draft_active_project_scene(True)
    wait(lambda: edited.is_set() and window._generate_worker is None, application)
    assert calls and not warnings and project.read_scene(scene.id) == before
    assert editor.toPlainText() == before + (" new author edit" if change == "buffer" else "")
