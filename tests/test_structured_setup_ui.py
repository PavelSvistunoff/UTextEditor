import faulthandler
import json
import sys

import pytest
from PySide6.QtWidgets import QDialog, QMessageBox

from app.document.revisions import RevisionStore
from app.project import Project
from app.ui.project_brief_dialog import ProjectBriefDialog
from app.ui.structured_setup import SetupDraftReview, SetupProposalReview, start_structured_setup
from test_rag_completion_ui import application, scene_window, wait
from test_structured_setup import proposal_data


@pytest.mark.parametrize("mode", ["default", "auto", "reject", "stale", "snapshot_failure", "draft_reject"])
def test_reviewed_setup_workflow_reopens_or_leaves_project_unchanged(scene_window, application, monkeypatch, mode):
    window, project, scene, _note, editor = scene_window
    window.settings.language = "Ukrainian"
    window.settings.ai_context_consent_host = window.provider.host
    editor.insertPlainText(" unsaved original")
    before = project.manifest.to_mapping()
    prompts, warnings = [], []
    auto = mode in {"auto", "draft_reject"}
    brief_dialog = ProjectBriefDialog(window) if auto else None
    brief = "Марія хоче повернутися додому."
    if brief_dialog is not None:
        brief_dialog.editor.setPlainText(brief)
        brief_dialog.structured_setup = True
        window._project_setup_brief_dialog = brief_dialog

    def provider(prompt, **_options):
        prompts.append(prompt)
        return json.dumps(proposal_data(), ensure_ascii=False) if len(prompts) == 1 else "Чернетка сцени."

    def review(dialog):
        data = json.loads(dialog.editor.toPlainText())
        data["chapters"][0]["scenes"][0]["title"] = "Вибрана назва"
        dialog.editor.setPlainText(json.dumps(data, ensure_ascii=False))
        if mode == "default":
            dialog.include_notes.setChecked(False)
        if mode == "stale":
            editor.insertPlainText(" newer")
        return QDialog.DialogCode.Rejected if mode == "reject" else QDialog.DialogCode.Accepted

    monkeypatch.setattr(window.provider, "generate_private", provider)
    monkeypatch.setattr(QMessageBox, "question", lambda *_args: QMessageBox.StandardButton.Yes)
    monkeypatch.setattr(QMessageBox, "warning", lambda *_args: warnings.append(_args[-1]))
    monkeypatch.setattr(SetupProposalReview, "exec", review)
    monkeypatch.setattr(SetupDraftReview, "exec", lambda _dialog:
                        QDialog.DialogCode.Rejected if mode == "draft_reject" else QDialog.DialogCode.Accepted)
    if mode == "snapshot_failure":
        monkeypatch.setattr(RevisionStore, "create", lambda *_args, **_kwargs:
                            (_ for _ in ()).throw(OSError("snapshot failed")))
    start_structured_setup(window, project, brief, auto=auto, brief_dialog=brief_dialog)
    wait(lambda: bool(prompts) and not window._project_busy, application)
    assert "material in Ukrainian" in prompts[0]
    saved = Project.open(project.root)
    if mode in {"default", "auto"}:
        assert saved.manifest.characters[0].full_name == "Марія"
        added_scene = saved.manifest.chapters[0].scenes[0]
        assert added_scene.title == "Вибрана назва"
        assert saved.read_scene(added_scene.id) == ("Чернетка сцени." if auto else "")
        assert len(saved.manifest.notes) == (2 if auto else 1)
        assert (project.root / ".utexteditor" / "revisions").is_dir()
    else:
        assert saved.manifest.to_mapping() == before
    assert saved.read_scene(scene.id) == "The hidden door was there"
    assert editor.document_state.dirty
    assert len(prompts) == (2 if auto else 1)
    assert bool(warnings) is (mode == "snapshot_failure")


def test_native_ukrainian_setup_review_and_reopen(scene_window, application, monkeypatch):
    from PySide6.QtCore import QTimer, Qt
    from PySide6.QtTest import QTest
    if application.platformName() in {"offscreen", "minimal"}:
        pytest.skip("Requires a native Qt window system")
    window, project, _scene, _note, _editor = scene_window
    window.show()
    window.settings.language = "Ukrainian"
    calls, errors = [], []
    monkeypatch.setattr(QMessageBox, "question", lambda *_args: QMessageBox.StandardButton.Yes)
    monkeypatch.setattr(window.provider, "generate_private", lambda prompt, **_options:
                        calls.append(prompt) or json.dumps(proposal_data(), ensure_ascii=False))
    original = SetupProposalReview.exec

    def review_with_keyboard(dialog):
        def approve():
            try:
                assert "Марія" in dialog.editor.toPlainText()
                assert "Старий Київ" in dialog.editor.toPlainText()
                dialog.accept_button.setFocus()
                QTest.keyClick(dialog.accept_button, Qt.Key.Key_Space)
            except BaseException as error:
                errors.append(error)
                dialog.reject()
        QTimer.singleShot(0, approve)
        return original(dialog)

    monkeypatch.setattr(SetupProposalReview, "exec", review_with_keyboard)
    start_structured_setup(window, project, "Марія йде додому.")
    wait(lambda: bool(calls) and not window._project_busy, application)
    assert not errors, errors
    saved = Project.open(project.root)
    assert saved.manifest.characters[0].full_name == "Марія"
    assert saved.read_note(saved.manifest.notes[-1].id) == "Історія міста.\n"


def test_structured_setup_with_retrieval_reviews_sent_prompt(scene_window, application, monkeypatch):
    from app.ui.rag_completion import RAGCompletionDialog

    window, project, _scene, _note, _editor = scene_window
    calls, reviews, errors = [], [], []
    monkeypatch.setattr(QMessageBox, "warning", lambda *_args: errors.append(_args[-1]))
    monkeypatch.setattr(QMessageBox, "question", lambda *_args: QMessageBox.StandardButton.Yes)
    monkeypatch.setattr(RAGCompletionDialog, "exec", lambda dialog:
                        reviews.append(dialog.context.toPlainText().split("\n\n--- SOURCE MANIFEST")[0])
                        or QDialog.DialogCode.Accepted)
    monkeypatch.setattr(SetupProposalReview, "exec", lambda _dialog: QDialog.DialogCode.Accepted)
    monkeypatch.setattr(window.provider, "generate_private", lambda prompt, **_options:
                        calls.append(prompt) or json.dumps(proposal_data(), ensure_ascii=False))
    start_structured_setup(window, project, "Зустріч біля дверей.", use_retrieval=True)
    wait(lambda: bool(reviews or errors) or not window._project_busy, application)
    assert not errors, errors
    assert reviews, "The worker exited before showing the retrieved context"
    try:
        wait(lambda: bool(errors) or not window._project_busy, application)
    except AssertionError:
        # Print live worker stacks; a second-stage timeout is not a missing
        # context review, and can occur before or after provider dispatch.
        faulthandler.dump_traceback(file=sys.__stderr__)
        pytest.fail(f"Reviewed setup did not finish after {len(calls)} provider calls; "
                    f"status: {window.statusBar().currentMessage()!r}")
    assert not errors, errors
    assert calls == reviews
    assert Project.open(project.root).manifest.characters[0].full_name == "Марія"


def test_cancel_while_structured_provider_is_running_leaves_manifest_unchanged(scene_window, application, monkeypatch):
    from threading import Event
    from PySide6.QtCore import QTimer

    window, project, _scene, _note, _editor = scene_window
    expected = project.manifest.to_mapping()
    cancelled = Event()

    def cancel():
        window.cancel_project_setup()
        cancelled.set()

    def provide(*_args, **_options):
        QTimer.singleShot(0, window, cancel)
        assert cancelled.wait(5), "GUI cancellation did not run"
        return json.dumps(proposal_data(), ensure_ascii=False)

    monkeypatch.setattr(window.provider, "generate_private", provide)
    monkeypatch.setattr(QMessageBox, "question", lambda *_args: QMessageBox.StandardButton.Yes)
    monkeypatch.setattr(SetupProposalReview, "exec", lambda _dialog: pytest.fail("Cancelled proposal must not be reviewed"))
    start_structured_setup(window, project, "Марія йде до Києва.")
    wait(lambda: cancelled.is_set() and not window._project_busy, application)
    assert Project.open(project.root).manifest.to_mapping() == expected
