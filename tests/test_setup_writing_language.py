import pytest

from app.ai.project_planning import generate_project_outline, suggest_project_brief
from app.ai.writing_language import PROJECT_BRIEF_TEMPLATE, resolve_writing_language
from app.project.autopilot import run_autopilot


@pytest.mark.parametrize(("mode", "brief", "interface", "expected"), [
    ("Ukrainian", "The story is about a storm.", "en", "Ukrainian"),
    ("English", "Марія йде до міста.", "uk", "English"),
    ("Auto", PROJECT_BRIEF_TEMPLATE, "uk", "Ukrainian"),
    ("Auto", PROJECT_BRIEF_TEMPLATE + "\nМарія йде до міста.", "en", "Ukrainian"),
    ("Auto", PROJECT_BRIEF_TEMPLATE + "\nThe story is about a storm.", "uk", "English"),
    ("Auto", "Story premise: The storm is near and the roads are closed.", "uk", "English"),
    ("Auto", "Марія", "en", "English"),
    ("Auto", "Марія йде. The storm is near.", "uk-UA", "Ukrainian"),
    ("Auto", "", "en", "English"),
    ("Auto", PROJECT_BRIEF_TEMPLATE + "\n[Suggestion: The sea is cold and there is a storm.]", "uk", "Ukrainian"),
])
def test_resolve_writing_language_from_author_text(mode, brief, interface, expected):
    assert resolve_writing_language(mode, brief, interface) == expected


@pytest.mark.parametrize("language", ["English", "Ukrainian"])
@pytest.mark.parametrize("reviewed", [False, True])
def test_all_workflows_name_output_language_and_keep_schema(language, reviewed):
    calls = []
    plan = '{"chapters":[{"title":"Proposed","scenes":[{"title":"Scene","purpose":"Conflict"}]}],"characters":[]}'
    responses = iter(("Story premise: draft", "# Part\n- Scene", plan, "Draft."))
    class Provider:
        def generate_private(self, prompt, **options):
            calls.append((prompt, options))
            return next(responses)
    class Review:
        steps = ()
        def generate(self, provider, title, prompt, **options):
            return provider.generate_private(prompt, **options)
        def verify(self):
            pass
    provider = Provider()
    retrieval = Review() if reviewed else None
    author = 'The author quotes "Ліс".'
    suggest_project_brief(provider, author, 1200, .2, language=language, retrieval=retrieval)
    generate_project_outline(provider, author, 1800, .2, language=language, retrieval=retrieval)
    run_autopilot(provider, author, "", maximum_tokens=600, temperature=.2,
                  is_cancelled=lambda: False, language=language, retrieval=retrieval)
    assert len(calls) == 4
    assert all(prompt.startswith(f"Write all new human-readable material in {language}.") and author in prompt
               for prompt, _ in calls)
    assert "[Suggestion: ...]" in calls[0][0]
    assert '"chapters":[{"title"' in calls[2][0]
    assert '"characters"' in calls[2][0]


def test_language_in_outline_and_review_and_stale_review_is_not_applied(scene_window, application, monkeypatch):
    from PySide6.QtWidgets import QDialog
    from app.ui.project_setup_dialog import ProjectSetupDialog

    window, project, _scene, _note, _editor = scene_window
    window.settings.language = "Ukrainian"
    window.settings.ai_context_consent_host = window.provider.host
    seen = []

    def generate(prompt, **_options):
        seen.append(prompt)
        return "# Розділ\n- Сцена"

    def review(dialog):
        assert "Ukrainian" in dialog.windowTitle()
        window.settings.language = "English"
        window._settings_generation += 1
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(window.provider, "generate_private", generate)
    monkeypatch.setattr(ProjectSetupDialog, "exec", review)
    window._start_project_outline_request(project, "The traveler is lost in the snow.")
    wait(lambda: bool(seen) and window._project_setup_worker is None, application)
    assert seen[0].startswith("Write all new human-readable material in Ukrainian.")
    assert not project.manifest.chapters


def test_old_suggestion_error_is_suppressed_after_brief_edit(scene_window, monkeypatch):
    from app.ui.project_brief_dialog import ProjectBriefDialog

    window, _project, _scene, _note, _editor = scene_window
    dialog = ProjectBriefDialog(window, writing_language="Auto", interface_language="en")
    window._project_setup_brief_dialog = dialog
    dialog.editor.setPlainText("Марія йде до міста.")
    assert "Ukrainian" in dialog.language_label.text()
    dialog.set_suggesting(True)
    window._project_brief_suggestion_failed(
        window._project_setup_generation, window._settings_generation, dialog,
        RuntimeError("old provider error"), submitted_brief="original",
        project_generation=window._project_generation,
    )
    assert dialog.suggest_button.isEnabled()
    assert "old provider error" not in dialog.status.text()
    assert dialog.brief() == "Марія йде до міста."


from test_rag_completion_ui import application, scene_window, wait
