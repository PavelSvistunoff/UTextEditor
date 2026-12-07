from dataclasses import replace
from types import SimpleNamespace

import pytest

from app.project import Project, ProjectError, SceneCharacterAssociation
from app.project.rag_index import LexicalIndex, fts5_available
from app.project.rag_sources import BufferText, capture_project_sources
from app.project.scene_drafting import SceneDraftRequest, capture_scene_draft, generate_scene_draft


@pytest.fixture
def draft_project(tmp_path):
    project = Project.create(tmp_path / "project", "Novel")
    chapter = project.add_chapter("Chapter")
    earlier = project.add_scene("Earlier", chapter_id=chapter.id, content="A previous scene's amber key.")
    target = project.add_scene("Amber key", chapter_id=chapter.id, content="")
    note = project.add_note("Reference", content="Reference note exact text.")
    project.link_note(note.id, target.id)
    cast = project.add_character("Mara")
    project.associate_character(target.id, SceneCharacterAssociation(cast.id, "mentioned", "Absent guide"))
    index = LexicalIndex(tmp_path / "index", project.root, project.manifest.project_id)
    return project, earlier, target, cast, index


@pytest.mark.parametrize(("retrieval", "reference", "language"), [
    (False, False, "English"), (False, True, "Ukrainian"),
    (True, False, "Ukrainian"), (True, True, "English"),
])
def test_exact_capture_with_or_without_original(draft_project, retrieval, reference, language):
    project, earlier, target, cast, index = draft_project
    if retrieval and not fts5_available():
        pytest.skip("SQLite FTS5 unavailable")
    if retrieval:
        index.refresh(capture_project_sources(project))
    buffers = {target.id: BufferText("SECRET unsaved original prose", 2),
               earlier.id: BufferText("Amber key prior events edited onscreen.", 1)}
    request = SceneDraftRequest(target.id, True, reference, retrieval, "amber key", language, 24576)
    captured = capture_scene_draft(project, request, buffers, index=index if retrieval else None)
    sent = []
    provider = SimpleNamespace(generate_private=lambda prompt, **kwargs: sent.append((prompt, kwargs)) or "A complete new scene.")
    assert generate_scene_draft(provider, captured, buffers, temperature=.2) == "A complete new scene."
    prompt, options = sent[0]
    assert ("SECRET unsaved original prose" in prompt) is reference
    assert "Amber key prior events edited onscreen." in prompt
    assert "Reference note exact text." in prompt
    assert '"presence":"mentioned"' in prompt and "Absent guide" in prompt and cast.id in prompt
    assert f"material in {language}" in options["role"] and options["require_full_context"]
    assert project.read_scene(target.id) == ""


def test_generate_rejects_nonempty_or_missing_scene_and_result_bounds(draft_project):
    project, earlier, target, _cast, _index = draft_project
    request = SceneDraftRequest(target.id, False, False, False, "", "English", 0)
    with pytest.raises(ProjectError, match="empty scene"):
        capture_scene_draft(project, request, {target.id: BufferText("Author", 1)})
    with pytest.raises(ProjectError, match="empty scene"):
        capture_scene_draft(project, replace(request, scene_id=earlier.id), {})
    with pytest.raises(ProjectError, match="could not be captured"):
        capture_scene_draft(project, replace(request, scene_id="missing"), {})
    current = capture_scene_draft(project, request, {})
    for output in ("", "\x00 draft", 17, "a" * 18001):
        with pytest.raises((ValueError, ProjectError), match="invalid|too|text"):
            generate_scene_draft(SimpleNamespace(generate_private=lambda *_a, **_kw: output),
                                 current, {}, temperature=.2)
    with pytest.raises(ProjectError, match="explicit Ollama"):
        capture_scene_draft(project, replace(request, use_retrieval=True), {})


def test_late_scene_metadata_edit_discards_response(draft_project):
    project, _earlier, target, cast, _index = draft_project
    request = SceneDraftRequest(target.id, False, False, False, "", "English", 0)
    captured = capture_scene_draft(project, request, {})

    def provider(*_args, **_options):
        Project.open(project.root).associate_character(target.id, SceneCharacterAssociation(cast.id, "present"))
        return "Stale"

    with pytest.raises(ProjectError, match="context changed"):
        generate_scene_draft(SimpleNamespace(generate_private=provider), captured, {}, temperature=.2)
