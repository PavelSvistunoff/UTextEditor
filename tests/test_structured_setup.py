import json

import pytest

from app.project import Project, ProjectError
from app.project.autopilot import draft_reviewed_setup
from app.project.setup_proposal import parse_setup_proposal


def proposal_data():
    return {
        "chapters": [{"title": "Повернення", "scenes": [{"title": "Ніч у Києві", "purpose": "Повернення додому"}]}],
        "notes": [{"type": "setting", "title": "Старий Київ", "content": "Історія міста.\n"}],
        "characters": [{"full_name": "Марія", "role": "Героїня", "primary_motivation": "Дістатися додому",
                        "goals": [{"description": "Знайти міст"}]}],
    }


def parse(data=None, **options):
    return parse_setup_proposal(json.dumps(proposal_data() if data is None else data, ensure_ascii=False), **options)


@pytest.mark.parametrize("field", ["notes", "characters"])
def test_require_generated_references_but_allow_reviewed_deselection(field):
    data = proposal_data()
    data[field] = []
    with pytest.raises(ProjectError, match="needs reference notes"):
        parse(data)
    assert parse(data, require_references=False).chapters


@pytest.mark.parametrize("problem", ["duplicate", "references", "wrong_type", "oversized", "multiple", "unknown"])
def test_reject_invalid_proposals(problem):
    data = proposal_data()
    if problem == "duplicate":
        data["characters"].append({"full_name": "МАРІЯ"})
    elif problem == "references":
        data["characters"][0]["scene_id"] = "foreign"
    elif problem == "wrong_type":
        data["notes"][0]["type"] = "fiction"
    elif problem == "oversized":
        data["notes"][0]["content"] = "x" * 6100
    elif problem == "multiple":
        data["chapters"] *= 9
    elif problem == "unknown":
        data["characters"][0]["portrait"] = "hidden"
    with pytest.raises(ProjectError):
        parse(data)


@pytest.mark.parametrize("mode", ["empty", "draft", "conflict", "save", "edited"])
def test_additive_apply_reopen_and_rollback(tmp_path, monkeypatch, mode):
    project = Project.create(tmp_path / "project", "Novel")
    original = project.add_scene("Existing", content="Author's text")
    if mode == "conflict":
        project.add_character("Марія")
    baseline = project.manifest.to_mapping()
    if mode == "edited":
        Project.open(project.root).add_note("External")
    if mode == "save":
        monkeypatch.setattr(project, "_write_manifest", lambda: (_ for _ in ()).throw(OSError("disk full")))
    before = (project.root / "utexteditor.yaml").read_bytes()
    if mode in {"conflict", "save", "edited"}:
        with pytest.raises((ProjectError, OSError)):
            project.apply_setup_proposal(parse(), baseline)
        assert (project.root / "utexteditor.yaml").read_bytes() == before
        assert sorted(path.name for path in (project.root / "manuscript").iterdir()) == ["existing.txt"]
    else:
        chapters, notes, profiles = project.apply_setup_proposal(parse(), baseline,
            drafts=(("Перший текст.",),) if mode == "draft" else None)
        reloaded = Project.open(project.root)
        assert reloaded.get_character(profiles[0].id).goals[0].description == "Знайти міст"
        assert reloaded.get_note(notes[0].id).type == "setting"
        assert reloaded.read_note(notes[0].id) == "Історія міста.\n"
        assert reloaded.read_scene(chapters[0].scenes[0].id) == ("Перший текст." if mode == "draft" else "")
        assert not reloaded.get_scene(chapters[0].scenes[0].id).character_associations
    assert Project.open(project.root).read_scene(original.id) == "Author's text"


def test_auto_drafts_only_reviewed_plan_and_refuses_bad_output():
    calls = []
    class Provider:
        def generate_private(self, prompt, **options):
            calls.append(prompt)
            return "Перший чернетковий текст."
    draft = draft_reviewed_setup(Provider(), parse(), "Короткий опис", language="Ukrainian", temperature=.2,
                                 is_cancelled=lambda: False)
    assert draft == (("Перший чернетковий текст.",),)
    assert "Ніч у Києві" in calls[0] and "material in Ukrainian" in calls[0]
    with pytest.raises(ProjectError, match="Invalid or empty draft"):
        draft_reviewed_setup(type("Invalid", (), {"generate_private": lambda *a, **k: ""})(),
                              parse(), "brief", language="Ukrainian", temperature=.2, is_cancelled=lambda: False)
