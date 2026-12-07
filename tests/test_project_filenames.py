import unicodedata
from pathlib import Path

import pytest

from app.project import Project
from app.project.filenames import filename_for_slug, project_slug
from app.project.model import ProjectError


@pytest.mark.parametrize(("title", "slug"), [
    ("Ніч у Києві", "nich-u-kyievi"), ("Розділ 2 — Повернення", "rozdil-2-povernennia"),
    ("Scene 3: Зустріч", "scene-3-zustrich"), ("Єва Єнакієве", "yeva-yenakiieve"),
    ("Їжак Мар’їне", "yizhak-marine"), ("Йосип Край", "yosyp-krai"),
    ("Юрій Корюківка", "yurii-koriukivka"), ("Яків Киянка", "yakiv-kyianka"),
    ("Ганна Ґанок Згода Жук", "hanna-ganok-zghoda-zhuk"), ("Іван Щука Цап", "ivan-shchuka-tsap"),
    ("П'ять п’ять пʼять", "piat-piat-piat"), ("Сіль 303", "sil-303"),
    ("… 🌙 附録", "untitled"), ("Read 42! 附録", "read-42"),
    ("CON", "file-con"), ("nul", "file-nul"), ("Com9", "file-com9"), ("LPT1", "file-lpt1"),
    ("John's 42nd file", "john-s-42nd-file"),
])
def test_slug_rules_and_unicode_equivalence(title, slug):
    assert project_slug(title) == slug
    assert project_slug(unicodedata.normalize("NFD", title)) == slug


def test_all_nonpositional_letters():
    for char, expected in zip("абвгґдежзиіклмнопрстуфхцчшщь",
                            "a b v h g d e zh z y i k l m n o p r s t u f kh ts ch sh shch".split() + ["untitled"],
                            strict=True):
        assert project_slug(char.upper()) == expected


def test_long_collisions_and_occupied_disk_files_are_preserved(tmp_path):
    project = Project.create(tmp_path / "story", "Book")
    title = "Щ" * 400
    first = project.add_scene(title, content="first")
    file_path = project.root / "manuscript" / filename_for_slug(project_slug(title), 2)
    file_path.write_text("not tracked", encoding="utf-8")
    second = project.add_scene(title + " 2", content="second")
    assert len(Path(first.path).name) <= 240 and len(Path(second.path).name) <= 240
    assert second.path.endswith("-3.txt") and project.read_scene(second.id) == "second"
    assert file_path.read_text(encoding="utf-8") == "not tracked"
    assert second.title.endswith(" 2")


def test_manual_import_duplicate_autopilot_and_reserved_batch_paths(tmp_path):
    project = Project.create(tmp_path / "story", "Book")
    occupied = project.root / "manuscript" / "nich.txt"
    occupied.write_text("untouched", encoding="utf-8")
    original = project.add_scene("Ніч", content="scene")
    note = project.add_note("Ніч", content="reference")
    project.link_note(note.id, original.id)
    duplicate = project.duplicate_scene(original.id)
    source = tmp_path / "Ніч.txt"
    source.write_text("incoming", encoding="utf-8")
    imported = project.import_external_scene(source, confirmed=True)
    chapters, notes = project.add_autopilot_content(
        (("Розділ", (("Ніч", "generated"), ("Nich", "two"))),), (("Ніч", "profile"),))
    assert original.path == "manuscript/nich-2.txt"
    assert duplicate.path == "manuscript/nich-copy.txt"
    assert imported.path == "manuscript/nich-3.txt"
    assert [scene.path for scene in chapters[0].scenes] == ["manuscript/nich-4.txt", "manuscript/nich-5.txt"]
    assert note.path == "notes/nich.txt" and notes[0].path == "notes/nich-2.txt"
    reopened = Project.open(project.root)
    assert reopened.read_scene(original.id) == "scene" and original.title == "Ніч"
    assert reopened.read_scene(imported.id) == "incoming" and source.read_text(encoding="utf-8") == "incoming"
    assert reopened.links_from(note.id)[0].target_id == original.id
    assert occupied.read_text(encoding="utf-8") == "untouched"


def test_open_and_metadata_save_do_not_migrate_legacy_paths(tmp_path):
    project = Project.create(tmp_path / "story", "Novel")
    scene = project.add_scene("...", content="keep")
    assert scene.path == "manuscript/untitled.txt"
    Project.open(project.root).rename_scene(scene.id, "Зустріч")
    reopened = Project.open(project.root)
    assert reopened.get_scene(scene.id).path == scene.path
    assert reopened.get_scene(scene.id).title == "Зустріч"
    assert reopened.read_scene(scene.id) == "keep"
    with pytest.raises(ProjectError):
        reopened.add_scene("   ")
