"""Lossless manual edit codecs and manuscript-order state projection."""

from dataclasses import asdict, dataclass
import json

from .model import CHARACTER_ARC_FIELDS, CharacterStateChange, ProjectError

_ARC_CURRENT = "arc.current_state"


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ProjectError(f"Duplicate field: {key}")
        result[key] = value
    return result


def strict_development_json(text: str):
    try:
        return json.loads(text, object_pairs_hook=_unique_object)
    except (ValueError, RecursionError) as exc:
        raise ProjectError("Development data must be valid JSON.") from exc


def format_state_changes(changes) -> str:
    if any(any("|" in value or "\n" in value or "\r" in value or value != value.strip()
               for value in asdict(change).values()) for change in changes):
        return json.dumps([asdict(change) for change in changes], ensure_ascii=False, indent=2)
    return "\n".join(" | ".join(asdict(change).values()).rstrip(" |") for change in changes)


def parse_state_changes(text: str) -> list[CharacterStateChange]:
    if text.lstrip().startswith("["):
        rows = strict_development_json(text)
        if not isinstance(rows, list):
            raise ProjectError("State changes must be an array.")
        fields = {"field", "value", "previous_value", "evidence"}
        if any(not isinstance(row, dict) or not {"field", "value"} <= row.keys() <= fields for row in rows):
            raise ProjectError("Each state change needs a field and value.")
        changes = [CharacterStateChange(**row) for row in rows]
    else:
        changes = []
        for line in (line for line in text.splitlines() if line.strip()):
            parts = [part.strip() for part in line.split("|", 3)]
            if len(parts) < 2:
                raise ProjectError("Each state change needs a field and value.")
            changes.append(CharacterStateChange(*parts))
    seen = set()
    for change in changes:
        values = tuple(asdict(change).values())
        if (any(not isinstance(value, str) or "\x00" in value for value in values)
                or not change.field.strip() or not change.value.strip()):
            raise ProjectError("Each state change needs a nonempty field and value.")
        if values in seen:
            raise ProjectError("A state change is repeated exactly.")
        seen.add(values)
    return changes


def format_arc_fields(values: dict[str, str]) -> str:
    if any("\n" in value or "\r" in value or value != value.strip() for value in values.values()):
        return json.dumps(values, ensure_ascii=False, indent=2)
    return "\n".join(f"{field}: {value}" for field, value in values.items())


def parse_arc_fields(text: str) -> dict[str, str]:
    if text.lstrip().startswith("{"):
        arc = strict_development_json(text)
        if not isinstance(arc, dict):
            raise ProjectError("Arc notes must be an object.")
    else:
        arc = {}
        for line in (line for line in text.splitlines() if line.strip()):
            key, separator, value = line.partition(":")
            key = key.strip()
            if not separator or key in arc:
                raise ProjectError("Use one arc note per field.")
            arc[key] = value.strip()
    if any(field not in CHARACTER_ARC_FIELDS or not isinstance(value, str)
           or not value.strip() or "\x00" in value for field, value in arc.items()):
        raise ProjectError("Use supported, nonempty arc notes.")
    return arc


@dataclass(frozen=True)
class StateConflict:
    scene_id: str
    scene_title: str
    field: str
    expected_previous: str
    projected_previous: str


@dataclass(frozen=True)
class StateProjection:
    values: dict[str, str]
    conflicts: tuple[StateConflict, ...]
    has_ungrouped_history: bool
    origins: dict[str, str | None]


def project_character_states(project, character_ids, *, before_scene_id=None, excluded_scene_ids=frozenset()) -> dict[str, StateProjection]:
    """Read earlier grouped events only when a scene is the projection anchor.

    A global projection can display ungrouped records in manifest order, but
    the caller must disclose the ambiguity. A known previous-value conflict
    preserves the preceding value instead of silently choosing a new state.
    """
    values = {key: {} for key in character_ids}
    origins = {key: {} for key in values}
    conflicts = {key: [] for key in values}
    ungrouped = {key: False for key in values}
    _seed_initial_states(project, values, origins)
    if before_scene_id is not None:
        project.get_scene(before_scene_id)
    grouped_ids = {scene.id for chapter in project.manifest.chapters for scene in chapter.scenes}
    anchored = before_scene_id in grouped_ids and before_scene_id not in excluded_scene_ids
    for scene in project.iter_scenes():
        if scene.id == before_scene_id:
            break
        if scene.id in excluded_scene_ids:
            continue
        is_grouped = scene.id in grouped_ids
        if before_scene_id is not None and (not anchored or not is_grouped):
            continue
        for association in scene.character_associations:
            key = association.character_id
            if key not in values:
                continue
            if association.state_changes and not is_grouped:
                ungrouped[key] = True
            _apply_recorded_changes(scene, association, values[key], origins[key], conflicts[key])
    return {key: StateProjection(value, tuple(conflicts[key]), ungrouped[key], origins[key])
            for key, value in values.items()}


def _apply_recorded_changes(scene, association, values: dict[str, str], origins: dict[str, str | None], conflicts: list[StateConflict]) -> None:
    for change in association.state_changes:
        field = _ARC_CURRENT if change.field == "current_state" else change.field
        previous = values.get(field)
        if change.previous_value and previous is not None and change.previous_value != previous:
            conflicts.append(StateConflict(scene.id, scene.title, change.field,
                                                change.previous_value, previous))
            continue
        values[field] = change.value
        origins[field] = scene.id


def _seed_initial_states(project, values: dict, origins: dict) -> None:
    for character in project.manifest.characters:
        if character.id in values and character.arc.get("initial_state"):
            values[character.id][_ARC_CURRENT] = character.arc["initial_state"]
            origins[character.id][_ARC_CURRENT] = None
