"""Structured companion to the frozen RAG-07 prose-retrieval corpus."""

import json
from pathlib import Path
from uuid import uuid4

import pytest

from app.ai.captured_completion import generate_captured_completion
from app.ai.context_budget import ContextBudget
from app.ai.context_prompt import ContextPrompt
from app.project import CharacterStateChange, Project, SceneCharacterAssociation
from app.project.model import CharacterRelationship
from app.project.rag_context import ContextRequest, ProjectContextService
from app.project.rag_index import LexicalIndex, fts5_available
from app.project.rag_sources import capture_project_sources

CORPUS = Path(__file__).resolve().parents[1] / "benchmarks/data/retrieval-scene-links-v1.json"
CASES = json.loads(CORPUS.read_text(encoding="utf-8"))["cases"]


@pytest.mark.parametrize("case", CASES, ids=[case["language"] for case in CASES])
def test_structured_scene_links_in_exact_provider_input(tmp_path, case):
    if not fts5_available():
        pytest.skip("SQLite FTS5 unavailable")
    project = Project.create(tmp_path / "book", "Novel")
    chapter = project.add_chapter("Part")
    background = project.add_scene("Earlier", chapter_id=chapter.id, content=case["background"])
    target = project.add_scene("Current", chapter_id=chapter.id)
    characters = [project.add_character(name) for name in case["names"]]
    for i, character in enumerate(characters):
        project.associate_character(background.id, SceneCharacterAssociation(
            character.id, case["background_presence"][i],
            state_changes=[CharacterStateChange("arc.current_state", "recorded", evidence=case["evidence"])],
        ))
        project.associate_character(target.id, SceneCharacterAssociation(character.id, case["target_presence"][i]))
    relation = CharacterRelationship(str(uuid4()), characters[0].id, characters[1].id, case["relationship"])
    project.add_character_relationship(relation)
    index = LexicalIndex(tmp_path / "index", project.root, project.manifest.project_id)
    index.refresh(capture_project_sources(project))
    request = ContextRequest(ContextPrompt("Continue"), ContextBudget(16384, 200), "",
                             author_request=case["query"], target_scene_id=target.id)
    capture = ProjectContextService(index).capture(project, request)

    class Provider:
        def generate_private(self, prompt, **kwargs):
            data = json.loads(prompt.split("<captured_context>\n", 1)[1].rsplit("\n</captured_context>", 1)[0])
            assert data["target_scene"]["id"] == target.id
            passage = next(item for item in data["passages"] if item["source_id"] == background.id)
            expected = [(data["target_scene"], case["target_presence"]),
                        (passage["scene_metadata"], case["background_presence"])]
            for scene, presence in expected:
                assert [(row["character_id"], row["presence"]) for row in scene["character_associations"]] == [
                    (character.id, status) for character, status in zip(characters, presence, strict=True)]
                assert [(row["source_id"], row["target_id"], row["relationship_type"])
                        for row in scene["character_relationships"]] == [
                    (characters[0].id, characters[1].id, case["relationship"])]
            assert not data["target_scene"]["character_associations"][0]["state_changes"]
            assert passage["scene_metadata"]["character_associations"][0]["state_changes"][0]["evidence"] == case["evidence"]
            return "Reviewed."

    assert generate_captured_completion(Provider(), capture, {}, temperature=.1) == "Reviewed."
