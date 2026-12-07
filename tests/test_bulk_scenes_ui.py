from PySide6.QtCore import QItemSelectionModel, Qt
from PySide6.QtWidgets import QDialog

from app.project import Project, SceneCharacterAssociation
from app.ui.bulk_scene_dialog import BulkSceneDialog
from test_rag_completion_ui import application, scene_window, wait


def select(view, *keys):
    view.clearSelection()
    items = {view._item_key(item): item for item in view._items()}
    for key in keys:
        items[key].setSelected(True)
    view.setCurrentItem(items[keys[-1]], 0, QItemSelectionModel.SelectionFlag.NoUpdate)


def ready(window, application, *keys):
    window._refresh_project_view()
    wait(lambda: set(keys) <= {window.project_view._item_key(item) for item in window.project_view._items()}, application)


def test_move_review_keeps_dirty_tab_and_undo(scene_window, application, monkeypatch):
    window, project, scene, note, editor = scene_window
    chapter = project.add_chapter("Destination")
    other = project.add_scene("Other", content="second")
    anchor = project.add_scene("Anchor", chapter_id=chapter.id)
    project.link_note(note.id, scene.id)
    hero = project.add_character("Mara")
    project.associate_character(scene.id, SceneCharacterAssociation(hero.id, "mentioned"))
    ready(window, application, ("scene", other.id), ("chapter", chapter.id))
    select(window.project_view, ("scene", other.id), ("scene", scene.id))
    editor.insertPlainText(" edited")

    def confirm(dialog):
        assert dialog.scene_ids() == (scene.id, other.id)
        dialog.primary.setCurrentIndex(dialog.primary.findData(chapter.id))
        dialog.secondary.setCurrentIndex(dialog.secondary.findData(anchor.id))
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(BulkSceneDialog, "exec", confirm)
    window._handle_project_context_action("move_selected_scenes", "scene", scene.id)
    wait(lambda: not window._project_busy, application)
    saved = Project.open(project.root)
    assert [item.id for item in saved.manifest.chapters[0].scenes] == [scene.id, other.id, anchor.id]
    assert saved.manifest.links == project.manifest.links
    assert saved.get_scene(scene.id).character_associations[0].presence == "mentioned"
    assert editor.document_state.dirty and editor.toPlainText().endswith(" edited")
    assert not saved.read_scene(scene.id).endswith(" edited")
    wait(lambda: any(window.project_view._item_key(item) == ("scene", scene.id)
                     and item.parent().data(0, Qt.ItemDataRole.UserRole + 1) == chapter.id
                     for item in window.project_view._items()), application)
    assert {window.project_view._item_key(item) for item in window.project_view.selectedItems()} == {
        ("scene", other.id), ("scene", scene.id)}
    editor.undo()
    assert editor.toPlainText() == saved.read_scene(scene.id)


def test_assignment_from_both_entry_points(scene_window, application, monkeypatch):
    window, project, scene, _note, _editor = scene_window
    other = project.add_scene("Other", content="second")
    hero = project.add_character("Mara")
    ready(window, application, ("scene", other.id), ("character", hero.id))
    select(window.project_view, ("scene", scene.id))

    def from_scene(dialog):
        assert dialog.scene_ids() == (scene.id,)
        dialog.secondary.setCurrentIndex(dialog.secondary.findData("mentioned"))
        dialog.purpose.setText("First reason")
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(BulkSceneDialog, "exec", from_scene)
    window._handle_project_context_action("assign_selected_scenes", "scene", scene.id)
    wait(lambda: not window._project_busy, application)

    def from_character(dialog):
        assert not dialog.apply_button.isEnabled()
        for i in range(dialog.review.count()):
            dialog.review.item(i).setCheckState(Qt.CheckState.Checked)
        assert dialog.apply_button.isEnabled()
        assert "Mentioned, not present" in dialog.review.item(0).text()
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(BulkSceneDialog, "exec", from_character)
    window._handle_project_context_action("assign_character_to_scenes", "character", hero.id)
    wait(lambda: not window._project_busy, application)
    saved = Project.open(project.root)
    link, = saved.get_scene(scene.id).character_associations
    assert (link.presence, link.purpose) == ("mentioned", "First reason")
    assert saved.get_scene(other.id).character_associations[0].presence == "present"
    assert saved.read_scene(other.id) == "second"


def test_mixed_selection_cancel_and_project_switch_never_dispatch(scene_window, application, monkeypatch, tmp_path):
    window, project, scene, note, _editor = scene_window
    wait(lambda: any(window.project_view._item_key(item) == ("note", note.id)
                     for item in window.project_view._items()), application)
    select(window.project_view, ("scene", scene.id), ("note", note.id))
    calls = []
    monkeypatch.setattr(window, "_run_project_mutation", lambda *a, **k: calls.append(a))
    window._review_scene_batch("move")
    assert "Select only scenes" in window.statusBar().currentMessage()
    select(window.project_view, ("scene", scene.id))
    monkeypatch.setattr(BulkSceneDialog, "exec", lambda dialog: QDialog.DialogCode.Rejected)
    window._review_scene_batch("move")
    replacement = Project.create(tmp_path / "replacement", "Other")
    def switch(dialog):
        window._project_opened(replacement)
        return QDialog.DialogCode.Accepted
    monkeypatch.setattr(BulkSceneDialog, "exec", switch)
    window._review_scene_batch("move")
    assert not calls and window.project is replacement


def test_native_keyboard_range_and_assign_picker(scene_window, application):
    import pytest
    from PySide6.QtCore import QTimer
    from PySide6.QtTest import QTest

    if application.platformName() in {"offscreen", "minimal"}:
        pytest.skip("Requires a native Qt window system")
    window, project, scene, _note, _editor = scene_window
    source = project.add_chapter("Source")
    destination = project.add_chapter("Destination")
    other = project.add_scene("Second", chapter_id=source.id, content="second")
    project.move_scene(scene.id, chapter_id=source.id, index=0)
    hero = project.add_character("Mara")
    project.associate_character(scene.id, SceneCharacterAssociation(hero.id, "present", "Keep"))
    ready(window, application, ("scene", other.id), ("chapter", destination.id), ("character", hero.id))
    window.show()
    view = window.project_view
    view.setFocus()
    assert view.reveal_item("scene", scene.id)
    QTest.keyClick(view, Qt.Key.Key_Down, Qt.KeyboardModifier.ShiftModifier)
    assert {view._item_key(item) for item in view.selectedItems()} == {("scene", scene.id), ("scene", other.id)}

    failures = []

    def operate_dialog(handle):
        dialog = application.activeModalWidget()
        try:
            assert isinstance(dialog, BulkSceneDialog)
            handle(dialog)
            QTest.keyClick(dialog.apply_button, Qt.Key.Key_Space)
        except BaseException as exc:
            failures.append(exc)
        finally:
            if isinstance(dialog, BulkSceneDialog) and dialog.isVisible():
                dialog.reject()

    def move(dialog):
        assert dialog.scene_ids() == (scene.id, other.id)
        dialog.primary.setFocus()
        dialog.primary.setCurrentIndex(dialog.primary.findData(source.id))
        QTest.keyClick(dialog.primary, Qt.Key.Key_Down)
        assert dialog.primary.currentData() == destination.id

    QTimer.singleShot(0, lambda: operate_dialog(move))
    window._handle_project_context_action("move_selected_scenes", "scene", scene.id)
    assert not failures, failures
    wait(lambda: not window._project_busy, application)
    assert [item.id for item in Project.open(project.root).manifest.chapters[1].scenes] == [scene.id, other.id]
    assert view.reveal_item("character", hero.id)

    def assign(dialog):
        assert "Present" in dialog.review.item(0).text()
        dialog.review.setFocus()
        dialog.review.setCurrentRow(0)
        QTest.keyClick(dialog.review, Qt.Key.Key_Space)
        QTest.keyClick(dialog.review, Qt.Key.Key_Down)
        QTest.keyClick(dialog.review, Qt.Key.Key_Space)
        QTest.keyClick(dialog.secondary, Qt.Key.Key_Down)
        assert dialog.scene_ids() == (scene.id, other.id)
        assert dialog.secondary.currentData() == "mentioned"

    QTimer.singleShot(0, lambda: operate_dialog(assign))
    window._handle_project_context_action("assign_character_to_scenes", "character", hero.id)
    assert not failures, failures
    wait(lambda: not window._project_busy, application)
    saved = Project.open(project.root)
    assert saved.get_scene(scene.id).character_associations[0].purpose == "Keep"
    assert saved.get_scene(scene.id).character_associations[0].presence == "present"
    assert saved.get_scene(other.id).character_associations[0].presence == "mentioned"


def test_external_profile_change_after_assignment_review_refuses_batch(scene_window, application, monkeypatch):
    from dataclasses import replace
    from PySide6.QtWidgets import QMessageBox

    window, project, scene, _note, editor = scene_window
    other = project.add_scene("Other")
    hero = project.add_character("Mara")
    ready(window, application, ("scene", other.id), ("character", hero.id))
    select(window.project_view, ("scene", scene.id), ("scene", other.id))
    editor.insertPlainText(" unsaved")
    warnings = []

    def review(dialog):
        external = Project.open(project.root)
        external.update_character(hero.id, replace(hero, description="Externally edited"))
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(BulkSceneDialog, "exec", review)
    monkeypatch.setattr(QMessageBox, "warning", lambda *_args: warnings.append(_args[-1]))
    window._review_scene_batch("assign")
    wait(lambda: bool(warnings) and not window._project_busy, application)
    reopened = Project.open(project.root)
    assert "metadata changed" in warnings[0]
    assert not reopened.get_scene(scene.id).character_associations
    assert not reopened.get_scene(other.id).character_associations
    assert editor.document_state.dirty and editor.toPlainText().endswith(" unsaved")
