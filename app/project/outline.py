"""Validation for the editable Markdown outline used by project setup."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from .model import ProjectError

if TYPE_CHECKING:
    from .service import Project

MAX_OUTLINE_CHAPTERS = 40
MAX_OUTLINE_SCENES = 200
MAX_OUTLINE_TITLE_LENGTH = 160


def parse_outline(text: str) -> tuple[tuple[str, tuple[str, ...]], ...]:
    """Parse ``# Chapter`` and ``- Scene`` lines, rejecting other content."""
    if not isinstance(text, str) or not text.strip():
        raise ProjectError("The outline is empty.")

    chapters: list[tuple[str, list[str]]] = []
    scene_count = 0
    for line_number, raw_line in enumerate(text.splitlines(), 1):
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("# "):
            title = line[2:].strip()
            _validate_outline_title(title, line_number)
            chapters.append((title, []))
            if len(chapters) > MAX_OUTLINE_CHAPTERS:
                raise ProjectError(f"An outline can contain at most {MAX_OUTLINE_CHAPTERS} chapters.")
        elif line.startswith("- "):
            if not chapters:
                raise ProjectError(f"Scene on line {line_number} must follow a chapter heading.")
            title = line[2:].strip()
            _validate_outline_title(title, line_number)
            chapters[-1][1].append(title)
            scene_count += 1
            if scene_count > MAX_OUTLINE_SCENES:
                raise ProjectError(f"An outline can contain at most {MAX_OUTLINE_SCENES} scenes.")
        else:
            raise ProjectError(
                f"Unsupported outline text on line {line_number}; use '# Chapter' "
                "and '- Scene' lines only."
            )

    if not chapters:
        raise ProjectError("Add at least one '# Chapter' heading.")
    return tuple((title, tuple(scenes)) for title, scenes in chapters)


def _validate_outline_title(title: str, line_number: int) -> None:
    if not title:
        raise ProjectError(f"Missing title on line {line_number}.")
    if len(title) > MAX_OUTLINE_TITLE_LENGTH:
        raise ProjectError(
            f"Titles must be no longer than {MAX_OUTLINE_TITLE_LENGTH} characters "
            f"(line {line_number})."
        )
    if any(ord(character) < 32 for character in title):
        raise ProjectError(f"Control characters are not allowed in titles (line {line_number}).")


def project_outline_metadata(project: Project, *, complete: bool = False) -> str:
    chapters = project.manifest.chapters
    ungrouped = project.manifest.ungrouped_scenes
    names = [note.title for note in project.manifest.notes if note.type == "character"]
    if complete:
        return json.dumps({
            "project": project.manifest.title,
            "chapters": [{"title": chapter.title, "scenes": [scene.title for scene in chapter.scenes]}
                         for chapter in chapters],
            "ungrouped_scenes": [scene.title for scene in ungrouped],
            "characters": names,
        }, ensure_ascii=False)

    return _bounded_outline_metadata(project.manifest.title, chapters, ungrouped, names)


def _bounded_outline_metadata(project_title: str, chapters, ungrouped, names: list[str]) -> str:
    # Drop whole entries, never half of a JSON string or structure.
    limit = 5000
    def render(data: object) -> str:
        return json.dumps(data, ensure_ascii=False)

    metadata = {"project": project_title, "chapters": [],
                "ungrouped_scenes": [], "characters": [], "truncated": True}
    spent = len(render(metadata))
    omitted = len(chapters) > 30 or len(ungrouped) > 50 or len(names) > 30
    if spent > limit:
        metadata["project"] = ""
        spent = len(render(metadata))
        omitted = True

    def append(items: list, value: object) -> bool:
        nonlocal spent, omitted
        cost = len(render(value)) + (2 if items else 0)
        if spent + cost > limit:
            omitted = True
            return False
        items.append(value)
        spent += cost
        return True

    _append_outline_entries(metadata, chapters, ungrouped, names, append)
    if not omitted:
        del metadata["truncated"]
    return render(metadata)



def _append_outline_entries(metadata, chapters, ungrouped, names, append):
    for chapter in chapters[:30]:
        entry = {"title": chapter.title, "scenes": []}
        if not append(metadata["chapters"], entry):
            break
        for scene in chapter.scenes:
            if not append(entry["scenes"], scene.title):
                break
    for values, key in (([scene.title for scene in ungrouped[:50]], "ungrouped_scenes"),
                        (names[:30], "characters")):
        for title in values:
            if not append(metadata[key], title):
                break
