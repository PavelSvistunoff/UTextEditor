from copy import deepcopy

import pytest

from app.project import CharacterStateChange, Project, ProjectError, SceneCharacterAssociation
from app.project.rag_index import LexicalIndex
from app.project.rag_sources import capture_project_sources


@pytest.fixture
def story(tmp_path):
    project = Project.create(tmp_path / "book", "Book")
    first, second = project.add_chapter("First"), project.add_chapter("Second")
    a = project.add_scene("A", chapter_id=first.id, content="alpha")
    b = project.add_scene("B", chapter_id=first.id, content="beta")
    c = project.add_scene("C", chapter_id=second.id, content="gamma")
    d = project.add_scene("D", content="delta")
    hero = project.add_character("Mara")
    note = project.add_note("Reference")
    project.link_note(note.id, a.id)
    project.associate_character(a.id, SceneCharacterAssociation(
        hero.id, "present", "Keep purpose", ["goal"], ["note"],
        [CharacterStateChange("arc.current_state", "new", "old", "Evidence")],
    ))
    return project, first, second, a, b, c, d, hero


def test_move_is_atomic_manuscript_order_and_preserves_metadata(story, monkeypatch):
    project, first, second, a, b, c, d, _hero = story
    before = {item.id: (item.path, project.read_scene(item.id), deepcopy(item.character_associations))
              for item in project.iter_scenes()}
    links = deepcopy(project.manifest.links)
    calls = []
    write = project._write_manifest

    def save():
        calls.append(True)
        write()

    monkeypatch.setattr(project, "_write_manifest", save)
    assert project.move_scenes([d.id, b.id, a.id, b.id], chapter_id=second.id, before_scene_id=c.id)
    reopened = Project.open(project.root)
    assert [scene.id for scene in reopened.manifest.chapters[1].scenes] == [a.id, b.id, d.id, c.id]
    assert not reopened.manifest.chapters[0].scenes and not reopened.manifest.ungrouped_scenes
    assert reopened.manifest.links == links and len(calls) == 1
    assert {item.id: (item.path, reopened.read_scene(item.id), item.character_associations)
            for item in reopened.iter_scenes()} == before
    assert not project.move_scenes([d.id, a.id, b.id], chapter_id=second.id, before_scene_id=c.id)
    assert len(calls) == 1


@pytest.mark.parametrize("problem", ["missing_scene", "missing_chapter", "selected_anchor", "foreign_anchor", "stale", "save"])
def test_move_validation_and_failure_leave_all_groups_intact(story, monkeypatch, problem):
    project, first, second, a, b, c, d, _hero = story
    ids = [a.id, c.id]
    args = {"chapter_id": first.id, "before_scene_id": b.id, "expected_manifest": project.manifest.to_mapping()}
    if problem == "missing_scene":
        ids += ["missing"]
    elif problem == "missing_chapter":
        args["chapter_id"] = "missing"
    elif problem == "selected_anchor":
        args["before_scene_id"] = a.id
    elif problem == "foreign_anchor":
        args["before_scene_id"] = d.id
    elif problem == "stale":
        Project.open(project.root).rename_scene(a.id, "External")
    else:
        monkeypatch.setattr(project, "_write_manifest", lambda: (_ for _ in ()).throw(OSError("disk full")))
    before = deepcopy(project.manifest.to_mapping())
    disk = (project.root / "utexteditor.yaml").read_bytes()
    with pytest.raises((ProjectError, OSError)):
        project.move_scenes(ids, **args)
    assert project.manifest.to_mapping() == before
    assert (project.root / "utexteditor.yaml").read_bytes() == disk


def test_assign_preserves_existing_fields_idempotently_and_can_update_only_presence(story):
    project, _first, _second, a, b, c, d, hero = story
    initial = deepcopy(a.character_associations[0])
    result = project.assign_character_to_scenes(hero.id, [d.id, b.id, b.id, a.id],
                                                 presence="mentioned", purpose="New purpose")
    assert (result.added, result.unchanged, result.updated) == ((b.id, d.id), (a.id,), ())
    assert project.get_scene(a.id).character_associations == [initial]
    assert project.get_scene(b.id).character_associations == [
        SceneCharacterAssociation(hero.id, "mentioned", "New purpose")]
    disk = (project.root / "utexteditor.yaml").read_bytes()
    assert not project.assign_character_to_scenes(hero.id, [a.id, b.id], presence="mentioned").added
    assert (project.root / "utexteditor.yaml").read_bytes() == disk
    result = project.assign_character_to_scenes(hero.id, [a.id, b.id], presence="mentioned", purpose="Do not copy",
                                                update_existing_presence=True)
    assert result.updated == (a.id,) and result.unchanged == (b.id,)
    initial.presence = "mentioned"
    reopened = Project.open(project.root)
    assert reopened.get_scene(a.id).character_associations == [initial]
    assert [reopened.read_scene(item.id) for item in (a, b, c, d)] == ["alpha", "beta", "gamma", "delta"]


@pytest.mark.parametrize("problem", ["unknown_character", "unknown_scene", "invalid_presence", "stale", "save"])
def test_assignment_refuses_partial_update(story, monkeypatch, problem):
    project, _first, _second, a, b, _c, _d, hero = story
    ids, character, presence = [a.id, b.id], hero.id, "mentioned"
    if problem == "unknown_character":
        character = "missing"
    elif problem == "unknown_scene":
        ids += ["missing"]
    elif problem == "invalid_presence":
        presence = "assumed"
    elif problem == "stale":
        Project.open(project.root).remove_character(hero.id)
    else:
        monkeypatch.setattr(project, "_write_manifest", lambda: (_ for _ in ()).throw(OSError("disk full")))
    before = deepcopy(project.manifest.to_mapping())
    disk = (project.root / "utexteditor.yaml").read_bytes()
    with pytest.raises((ProjectError, OSError)):
        project.assign_character_to_scenes(character, ids, presence=presence, update_existing_presence=True)
    assert project.manifest.to_mapping() == before
    assert (project.root / "utexteditor.yaml").read_bytes() == disk


def test_bulk_changes_invalidate_rag_metadata_without_text_changes(story, tmp_path):
    project, first, second, a, b, c, _d, hero = story
    index = LexicalIndex(tmp_path / "cache", project.root, project.manifest.project_id)
    before = capture_project_sources(project)
    index.refresh(before)
    project.move_scenes([b.id, a.id], chapter_id=second.id, before_scene_id=c.id)
    project.assign_character_to_scenes(hero.id, [a.id, b.id], presence="mentioned",
                                       update_existing_presence=True)
    with pytest.raises(ProjectError, match="metadata changed"):
        before.verify_current()
    saved = capture_project_sources(project)
    old, new = ({item.id: item for item in capture.sources} for capture in (before, saved))
    for scene in (a, b, c):
        assert new[scene.id].content_digest == old[scene.id].content_digest
    for scene in (a, b):
        assert new[scene.id].metadata_digest != old[scene.id].metadata_digest
        assert '"presence":"mentioned"' in new[scene.id].metadata_json


@pytest.mark.parametrize("edit", ["bulk_assign", "bulk_move", "delete_character"])
def test_bulk_rag_payload_follows_current_manifest_and_rejects_late_reply(story, tmp_path, edit):
    from app.ai.captured_completion import generate_captured_completion
    from app.ai.completion_service import STALE_PROJECT_CONTEXT
    from app.ai.context_budget import ContextBudget
    from app.ai.context_prompt import ContextPrompt
    from app.project.inline_context import InlineContextService
    from app.project.rag_context import ContextRequest
    from app.project.rag_index import fts5_available

    if not fts5_available():
        pytest.skip("SQLite FTS5 unavailable")
    project, _first, second, a, b, c, _d, hero = story
    index = LexicalIndex(tmp_path / "cache", project.root, project.manifest.project_id)
    index.refresh(capture_project_sources(project))
    request = ContextRequest(
        ContextPrompt("Continue"), ContextBudget(16384, 200), "gamma", author_request="alpha", target_scene_id=c.id,
    )
    service = InlineContextService()
    old = service.capture(project, index, request, {}).captured
    assert "Keep purpose" in old.prompt and '"presence":"present"' in old.prompt

    class Provider:
        def generate_private(self, prompt, **kwargs):
            assert prompt == old.prompt
            if edit == "bulk_assign":
                project.assign_character_to_scenes(hero.id, (a.id, c.id), presence="mentioned",
                                                    update_existing_presence=True)
            elif edit == "bulk_move":
                project.move_scenes((a.id, b.id), chapter_id=second.id)
            else:
                project.remove_character(hero.id)
            return "Must never be applied"

    assert generate_captured_completion(Provider(), old, {}, temperature=.2) is STALE_PROJECT_CONTEXT
    fresh = service.capture(project, index, request, {})
    assert not fresh.cache_hit
    if edit == "bulk_assign":
        assert '"presence":"mentioned"' in fresh.captured.prompt
        links = {link.scene_id: link for link in fresh.captured.manifest.scene_links}
        assert links[c.id].character_ids == links[a.id].character_ids == (hero.id,)
        assert links[c.id].scope == "target" and links[a.id].scope == "background"
    elif edit == "bulk_move":
        assert "Keep purpose" not in fresh.captured.prompt
        assert any(item.source_id == a.id and item.reason == "chronology_later_in_manuscript"
                   for item in fresh.captured.manifest.decisions)
    else:
        assert hero.id not in fresh.captured.prompt
