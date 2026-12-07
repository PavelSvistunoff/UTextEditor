from dataclasses import replace
import json

import pytest

from app.ai.character_development import CharacterProposal, suggest_character_development
from app.ai.context_budget import ContextBudget
from app.ai.context_prompt import ContextPrompt
from app.project import CharacterStateChange, Project, ProjectError, SceneCharacterAssociation
from app.project.character_context import scene_character_context
from app.project.character_development import (
    format_arc_fields, format_state_changes, parse_arc_fields, parse_state_changes, project_character_states,
)
from app.project.rag_context import ContextRequest, ProjectContextService, RetrievalPolicy


@pytest.fixture
def history(tmp_path):
    project = Project.create(tmp_path / "book", "Novel")
    chapter = project.add_chapter("Part")
    scenes = [project.add_scene(title, chapter_id=chapter.id) for title in ("First", "Conflict", "Target", "Future")]
    unordered = project.add_scene("Unplaced")
    mara = project.add_character("Mara")
    project.update_character(mara.id, replace(mara, arc={"initial_state": "Unknown", "current_state": "GLOBAL_FUTURE"}))
    project.add_character("Ivo")
    for scene, presence, changes in (
        (scenes[0], "present", [CharacterStateChange("arc.current_state", "Trusted", "Unknown", "First clue")]),
        (scenes[1], "present", [CharacterStateChange("arc.current_state", "DISPUTED", "Not trusted", "Disputed clue")]),
        (scenes[2], "mentioned", [CharacterStateChange("arc.current_state", "TARGET_LATER", "Trusted", "Target clue")]),
        (scenes[3], "present", [CharacterStateChange("arc.current_state", "AFTER_TARGET", "TARGET_LATER", "Future clue")]),
        (unordered, "mentioned", [CharacterStateChange("arc.current_state", "UNPLACED_STATE")]),
    ):
        project.associate_character(scene.id, SceneCharacterAssociation(mara.id, presence=presence,
                                                                         state_changes=changes))
    return project, mara, *scenes, unordered


def test_projection_before_scene_reports_conflicts_without_future_state(history):
    project, mara, first, conflict, target, future, unordered = history
    state = project_character_states(project, [mara.id], before_scene_id=target.id)[mara.id]
    assert state.values == {"arc.current_state": "Trusted"}
    assert state.origins == {"arc.current_state": first.id}
    assert [(item.scene_id, item.expected_previous, item.projected_previous)
            for item in state.conflicts] == [(conflict.id, "Not trusted", "Trusted")]
    assert project.character_state_projection(mara.id).has_ungrouped_history
    assert project_character_states(project, [mara.id], before_scene_id=unordered.id)[mara.id].values == {
        "arc.current_state": "Unknown"}
    bounded = scene_character_context(project, target.id)
    assert "Trusted" in bounded and "not physically present" in bounded
    assert "Prior recorded changes conflict" in bounded
    assert not any(text in bounded for text in ("GLOBAL_FUTURE", "AFTER_TARGET", "DISPUTED", "UNPLACED_STATE"))
    assert "TARGET_LATER" in bounded  # Explicit event in the target, not a prior event.
    assert Project.open(project.root).get_character(mara.id).arc["current_state"] == "GLOBAL_FUTURE"


def test_rag_required_profiles_do_not_reintroduce_global_state_and_exclusions_apply(history):
    project, mara, first, _conflict, target, _future, _unordered = history
    request = ContextRequest(ContextPrompt("Continue"), ContextBudget(24576, 100), "",
        target_scene_id=target.id, mandatory_source_ids=frozenset({mara.id}))
    service = ProjectContextService()
    captured = service.capture(project, request)
    data = json.loads(captured.context.split("<captured_context>\n")[1].split("\n</captured_context>")[0])
    profile = data["target_character_profiles"][0]
    assert profile["recorded_state_origins"]["arc.current_state"] == first.id
    assert profile["recorded_state_before_target"]["arc.current_state"] == "Trusted"
    assert "GLOBAL_FUTURE" not in captured.prompt and "AFTER_TARGET" not in captured.prompt
    excluded = service.capture(project, replace(request, policy=RetrievalPolicy(excluded_source_ids=frozenset({first.id}))))
    assert '"recorded_state_before_target":{"arc.current_state":"Unknown"}' in excluded.prompt
    project.remove_scene(first.id)
    with pytest.raises(ProjectError, match="changed"):
        captured.verify_current()


def test_manual_state_codec_and_arc_codec_preserve_unusual_evidence_quotes():
    changes = [CharacterStateChange(" arc | tags ", "first\nsecond", "", " clue | ")]
    assert parse_state_changes(format_state_changes(changes)) == changes
    assert parse_state_changes("knowledge | learned | unknown | evidence | fragment")[0].evidence == "evidence | fragment"
    with pytest.raises(ProjectError, match="repeated"):
        parse_state_changes("arc | a\narc | a")
    with pytest.raises(ProjectError, match="field"):
        parse_state_changes("arc")
    arc = {"initial_state": "first\nsecond | ", "turning_points": "Third"}
    assert parse_arc_fields(format_arc_fields(arc)) == arc


def test_duplicate_response_keys_are_rejected():
    class Provider:
        def generate_private(self, *_args, **_options):
            return '{"proposals":[],"proposals":[{"field":"current_state","value":"New","evidence":"door"}]}'
    with pytest.raises(ValueError, match="valid proposal JSON"):
        suggest_character_development(Provider(), {}, "door", "English", .2)


def test_manual_reassociation_keeps_goals_notes_and_multiline_evidence(scene_window, application, monkeypatch):
    from PySide6.QtWidgets import QInputDialog
    from app.ui.character_dialog import CharacterDialog
    window, project, scene, _note, _editor = scene_window
    mara = project.add_character("Mara")
    old = SceneCharacterAssociation(mara.id, "mentioned", "Purpose", ["A supported goal"], ["  Exact note  "],
                                   [CharacterStateChange("field", "first\nsecond", "old", "clue | ")])
    project.associate_character(scene.id, old)
    wait(lambda: window.project_view.reveal_item("scene", scene.id), application)
    monkeypatch.setattr(QInputDialog, "getItem", lambda _w, _t, _label, options, idx, *_a:
        (options[1 if options[0].startswith("Remove") else idx], True))
    monkeypatch.setattr(QInputDialog, "getText", lambda *_a, **kw: (kw.get("text", ""), True))
    monkeypatch.setattr(QInputDialog, "getMultiLineText", lambda _w, _t, _label, default: (default, True))
    window.associate_project_character()
    wait(lambda: not window._project_busy, application)
    assert Project.open(project.root).get_scene(scene.id).character_associations == [old]
    dialog = CharacterDialog(replace(mara, arc={"initial_state": "first\nsecond"}))
    dialog.apply_development_proposals([CharacterProposal("current_state", "Changed", "clue")])
    dialog._accept()
    assert dialog.character.arc == {"initial_state": "first\nsecond", "current_state": "Changed"}


from test_rag_completion_ui import application, scene_window, wait


def test_confirmation_edit_does_not_send_obsolete_excerpt(scene_window, application, monkeypatch):
    from PySide6.QtWidgets import QInputDialog, QMessageBox
    from app.ui.character_dialog import CharacterDialog

    window, project, scene, _note, editor = scene_window
    mara = project.add_character("Mara")
    project.associate_character(scene.id, SceneCharacterAssociation(mara.id))
    window.settings.ai_context_consent_host = window.provider.host
    dialog = CharacterDialog(mara, parent=window)
    monkeypatch.setattr(QInputDialog, "getItem", lambda _w, _t, _l, items, *_args: (items[0], True))
    calls = []
    monkeypatch.setattr(window.provider, "generate_private", lambda *_args, **_options: calls.append(True))

    def confirm(_w, _t, text, *_args):
        assert "Excerpt sent:" in text
        editor.insertPlainText(" newer")
        return QMessageBox.StandardButton.Yes

    monkeypatch.setattr(QMessageBox, "question", confirm)
    window._suggest_scene_development(dialog, project)
    assert not calls and dialog.arc.toPlainText() == ""
    dialog.reject()


def test_native_edit_development_review_save_and_scene_navigation(scene_window, application, monkeypatch):
    from PySide6.QtCore import QTimer, Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QCheckBox, QDialog, QDialogButtonBox, QInputDialog, QMessageBox

    if application.platformName() in {"offscreen", "minimal"}:
        pytest.skip("Requires a native Qt window system")
    window, project, scene, _note, editor = scene_window
    window.show()
    mara = project.add_character("Mara")
    project.associate_character(scene.id, SceneCharacterAssociation(mara.id, presence="mentioned"))
    wait(lambda: window.project_view.reveal_item("scene", scene.id), application)
    input_exceptions = []

    def dialog_input(method, update):
        original = getattr(QInputDialog, method)
        def wrapped(*args, **kwargs):
            def accept():
                dialog = application.activeModalWidget()
                try:
                    assert isinstance(dialog, QInputDialog)
                    update(dialog)
                    box = dialog.findChild(QDialogButtonBox)
                    QTest.keyClick(box.button(QDialogButtonBox.StandardButton.Ok), Qt.Key.Key_Space)
                except BaseException as error:
                    input_exceptions.append(error)
                    if isinstance(dialog, QInputDialog):
                        dialog.reject()
            QTimer.singleShot(0, accept)
            return original(*args, **kwargs)
        monkeypatch.setattr(QInputDialog, method, wrapped)

    dialog_input("getItem", lambda dialog: dialog.setTextValue(dialog.comboBoxItems()[-1]))
    dialog_input("getText", lambda dialog: dialog.setTextValue("Remember the door"))
    dialog_input("getMultiLineText", lambda dialog: dialog.setTextValue(
        "knowledge | notices the door | | hidden door" if dialog.windowTitle() == "Character state changes"
        else "Recorded in the scene"))
    window.associate_project_character()
    assert not input_exceptions, input_exceptions
    wait(lambda: not window._project_busy, application)
    link = Project.open(project.root).get_scene(scene.id).character_associations[0]
    assert link.presence == "mentioned" and link.state_changes[0].evidence == "hidden door"

    window.settings.ai_context_consent_host = window.provider.host
    monkeypatch.setattr(QMessageBox, "question", lambda *_a: QMessageBox.StandardButton.Yes)
    monkeypatch.setattr(window.provider, "generate_private", lambda *_a, **_kw: json.dumps({"proposals": [
        {"field": "current_state", "value": "Alert", "evidence": "hidden door"},
        {"field": "lessons", "value": "Rejected idea", "evidence": "hidden door"},
    ]}))
    original_exec = QDialog.exec

    def native_review(dialog):
        if dialog.windowTitle() == "Review character development":
            def approve():
                choices = dialog.findChildren(QCheckBox)
                choices[0].setFocus()
                QTest.keyClick(choices[0], Qt.Key.Key_Space)
                button = dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Ok)
                QTest.keyClick(button, Qt.Key.Key_Space)
            QTimer.singleShot(0, approve)
        return original_exec(dialog)

    monkeypatch.setattr(QDialog, "exec", native_review)
    window._edit_character(project.get_character(mara.id))
    profile = window._active_character_dialog
    profile.development_button.click()
    wait(lambda: "Alert" in profile.arc.toPlainText(), application)
    assert "Rejected idea" not in profile.arc.toPlainText()
    assert not Project.open(project.root).get_character(mara.id).arc
    profile.scene_button.click()
    wait(lambda: window.tabs.current_editor() is editor, application)
    window._return_to_character_profile()
    QTest.keyClick(profile.save_button, Qt.Key.Key_Space)
    wait(lambda: not window._character_profile_saving, application)
    saved = Project.open(project.root)
    assert saved.get_character(mara.id).arc == {"current_state": "Alert"}
    assert saved.get_scene(scene.id).character_associations[0].state_changes[0].evidence == "hidden door"
    window._edit_character(saved.get_character(mara.id))
    reopened = window._active_character_dialog
    reopened.arc.setPlainText("current_state: Discard this")
    cancel = reopened.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Cancel)
    QTest.keyClick(cancel, Qt.Key.Key_Space)
    assert Project.open(project.root).get_character(mara.id).arc == {"current_state": "Alert"}


def test_history_reordering_and_duplication_do_not_invent_state_events(history):
    project, mara, first, _conflict, target, _future, _unordered = history
    character_copy = project.duplicate_character(mara.id)
    scene_copy = project.duplicate_scene(first.id)
    assert not project.character_state_history(character_copy.id)
    assert not scene_copy.character_associations
    assert project.character_state_history(mara.id)[0][0].id == first.id
    project.reorder_scene(first.id, 3)
    projection = project_character_states(project, [mara.id], before_scene_id=target.id)[mara.id]
    assert projection.values == {"arc.current_state": "Unknown"}
    assert projection.conflicts
    project.remove_character(mara.id)
    reopened = Project.open(project.root)
    assert all(item.character_id != mara.id for scene in reopened.iter_scenes()
               for item in scene.character_associations)
    assert not reopened.character_state_history(character_copy.id)
