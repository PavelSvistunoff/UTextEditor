"""Validated, additive project proposals shared by setup and Auto-pilot."""

from __future__ import annotations

from dataclasses import dataclass
import json
import unicodedata
from uuid import UUID

from .model import NOTE_TYPES, ProjectError, character_from_mapping

MAX_CHAPTERS = 8
MAX_SCENES = 12
MAX_NOTES = 12
MAX_CHARACTERS = 8
MAX_PROPOSAL_BYTES = 65536
MAX_SETUP_PROMPT_BYTES = 114688
MAX_TITLE = 160
MAX_NOTE = 6000
MAX_PROFILE = 8192

SETUP_PROPOSAL_SCHEMA = (
    '{"chapters":[{"title":"...","scenes":[{"title":"...","purpose":"..."}]}],'
    '"notes":[{"type":"setting","title":"...","content":"..."}],'
    '"characters":[{"full_name":"...","role":"...","primary_motivation":"...",'
    '"goals":[{"description":"..."}],"background":{"history":"..."},'
    '"personality":{"traits":["..."]}}]}'
)
_CHARACTER_FIELDS = {"full_name", "display_name", "aliases", "role", "description",
                     "primary_motivation", "goals", "background", "personality", "internal_conflicts"}


@dataclass(frozen=True)
class ProposedScene:
    title: str
    purpose: str


@dataclass(frozen=True)
class ProposedChapter:
    title: str
    scenes: tuple[ProposedScene, ...]


@dataclass(frozen=True)
class ProposedNote:
    type: str
    title: str
    content: str


@dataclass(frozen=True)
class SetupProposal:
    chapters: tuple[ProposedChapter, ...]
    notes: tuple[ProposedNote, ...]
    # Store validated serialized fields, not mutable profile objects or IDs.
    character_records: tuple[str, ...]

    def to_json(self) -> str:
        return json.dumps({
            "chapters": [{"title": chapter.title,
                          "scenes": [{"title": scene.title, "purpose": scene.purpose} for scene in chapter.scenes]}
                         for chapter in self.chapters],
            "notes": [{"type": note.type, "title": note.title, "content": note.content} for note in self.notes],
            "characters": [json.loads(record) for record in self.character_records],
        }, ensure_ascii=False, indent=2)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ProjectError(f"The setup proposal repeats the field {key!r}.")
        result[key] = value
    return result


def _rows(value, limit, label):
    if not isinstance(value, list) or len(value) > limit:
        raise ProjectError(f"Setup {label} must be a list with at most {limit} entries.")
    return value


def _object(value, required, allowed=None):
    if not isinstance(value, dict) or not required <= value.keys() <= (required if allowed is None else allowed):
        raise ProjectError("The setup proposal contains a missing or unknown field.")
    return value


def _text(value, limit, label, *, allow_empty=False, preserve=False):
    if (not isinstance(value, str) or len(value) > limit or "\x00" in value
            or (not allow_empty and not value.strip())):
        raise ProjectError(f"Setup {label} must be text within {limit} characters.")
    return value if preserve else value.strip()


def normalized_setup_name(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def _check_unique(value, seen, label):
    normalized = normalized_setup_name(value)
    if normalized in seen:
        raise ProjectError(f"Duplicate {label} in setup proposal: {value!r}.")
    seen.add(normalized)


def parse_setup_proposal(raw: object, *, require_references: bool = True) -> SetupProposal:
    if not isinstance(raw, str) or not raw or len(raw.encode("utf-8")) > MAX_PROPOSAL_BYTES:
        raise ProjectError("The setup proposal is missing or exceeds the 64 KiB limit.")
    try:
        parsed = json.loads(raw, object_pairs_hook=_unique_object)
    except (json.JSONDecodeError, RecursionError) as exc:
        raise ProjectError("The setup proposal must be one valid JSON object.") from exc
    root = _object(parsed, {"chapters", "notes", "characters"})
    chapters = _parse_chapters(root["chapters"])
    notes = _parse_notes(root["notes"])
    characters = _parse_characters(root["characters"])
    if require_references and (not notes or not characters):
        raise ProjectError("The setup proposal needs reference notes and characters. Add brief details and try again.")
    return SetupProposal(tuple(chapters), tuple(notes), tuple(characters))


def _parse_chapters(rows: object) -> list[ProposedChapter]:
    chapters, chapter_names = [], set()
    scene_count = 0
    for raw_chapter in _rows(rows, MAX_CHAPTERS, "chapters"):
        entry = _object(raw_chapter, {"title", "scenes"})
        title = _text(entry["title"], MAX_TITLE, "chapter title")
        _check_unique(title, chapter_names, "chapter")
        scenes, scene_names = [], set()
        for raw_scene in _rows(entry["scenes"], MAX_SCENES, "scenes"):
            scene = _object(raw_scene, {"title"}, {"title", "purpose"})
            scene_title = _text(scene["title"], MAX_TITLE, "scene title")
            _check_unique(scene_title, scene_names, "scene")
            scenes.append(ProposedScene(scene_title, _text(scene.get("purpose", ""), 600, "scene purpose", allow_empty=True)))
            scene_count += 1
        if not scenes:
            raise ProjectError("Each proposed chapter needs at least one scene.")
        chapters.append(ProposedChapter(title, tuple(scenes)))
    if not 1 <= scene_count <= MAX_SCENES:
        raise ProjectError(f"The setup proposal needs 1 to {MAX_SCENES} scenes.")
    return chapters


def _parse_notes(rows: object) -> list[ProposedNote]:
    notes, note_names = [], set()
    for raw_note in _rows(rows, MAX_NOTES, "notes"):
        note = _object(raw_note, {"type", "title", "content"})
        kind = note["type"]
        if not isinstance(kind, str) or kind not in NOTE_TYPES:
            raise ProjectError("A proposed note has an unknown type.")
        title = _text(note["title"], MAX_TITLE, "note title")
        _check_unique(title, note_names, "note")
        notes.append(ProposedNote(kind, title, _text(note["content"], MAX_NOTE, "note content", preserve=True)))
    return notes


def _parse_characters(rows: object) -> list[str]:
    characters, names = [], set()
    for i, raw_character in enumerate(_rows(rows, MAX_CHARACTERS, "characters"), 1):
        record = _object(raw_character, {"full_name"}, _CHARACTER_FIELDS)
        record["full_name"] = _text(record["full_name"], MAX_TITLE, "character name")
        _check_unique(record["full_name"], names, "character")
        encoded = json.dumps(record, ensure_ascii=False, sort_keys=True)
        if len(encoded.encode("utf-8")) > MAX_PROFILE:
            raise ProjectError("A proposed character exceeds the 8 KiB profile limit.")
        # Schema validation only: temporary IDs are never retained or saved.
        character_from_mapping({"id": str(UUID(int=i)), **record})
        characters.append(encoded)
    return characters
