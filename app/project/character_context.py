"""Bounded character context for scene-focused local AI requests."""

from .character_development import project_character_states
from app.project.model import Character, SceneCharacterAssociation

MAX_CHARACTER_CONTEXT = 5000


def project_planning_context(project, *, limit: int = MAX_CHARACTER_CONTEXT) -> str:
    """Compact, relevant profiles for outline planning; bounds breadth and depth."""
    lines = []
    relevant = [
        character for character in project.manifest.characters
        if character.primary_motivation
        or any(goal.status == "active" for goal in character.goals)
        or character.internal_conflicts
    ]
    selected = relevant[:24]
    selected_ids = {character.id for character in selected}
    for character in selected:
        name = character.display_name or character.full_name
        details = [f"{name} ({character.role})"]
        if character.primary_motivation:
            details.append(f"motivation: {character.primary_motivation}")
        active = [goal.description for goal in character.goals if goal.status == "active"]
        if active:
            details.append("goals: " + "; ".join(active[:3]))
        if character.internal_conflicts:
            details.append("internal conflict: " + "; ".join(character.internal_conflicts[:2]))
        lines.append(" — ".join(details))
    characters = {character.id: character for character in selected}
    for relationship in project.manifest.character_relationships:
        if relationship.source_id not in selected_ids or relationship.target_id not in selected_ids:
            continue
        source = characters[relationship.source_id]
        target = characters[relationship.target_id]
        description = f" — {relationship.description}" if relationship.description else ""
        attitude = f"; attitude: {relationship.attitude}" if relationship.attitude else ""
        trust = f"; trust: {relationship.trust}" if relationship.trust is not None else ""
        lines.append(
            f"Directed relationship: {source.display_name or source.full_name} → "
            f"{target.display_name or target.full_name}: "
            f"{relationship.relationship_type}{description}{attitude}{trust}"
        )
    if len(relevant) > len(selected):
        lines.append(f"[{len(relevant) - len(selected)} additional relevant profiles omitted by the planning context limit.]")
    return "\n".join(lines)[:max(0, limit)]


def scene_character_context(project, scene_id: str, *, limit: int = MAX_CHARACTER_CONTEXT) -> str:
    """Render profiles explicitly associated with a scene and adjacent relationships only."""
    return capture_scene_character_context(project, scene_id, limit=limit)[0]


def capture_scene_character_context(project, scene_id: str, *, limit: int = MAX_CHARACTER_CONTEXT) -> tuple[str, bool]:
    """Return the rendered context and whether its character details were limited."""
    scene = project.get_scene(scene_id)
    associations = scene.character_associations
    if not associations:
        return "", False
    selected = {item.character_id for item in associations}
    projected = project_character_states(project, selected, before_scene_id=scene_id)
    characters = {character.id: character for character in project.manifest.characters}
    lines: list[str] = []
    omitted = False
    for association in associations:
        character = characters.get(association.character_id)
        if character is None:
            continue
        profile, limited = _profile(character, association)
        lines.append(profile)
        state = projected[character.id]
        if state.values:
            lines.append("Projected before this scene (manuscript order, not verified story time): "
                         + "; ".join(f"{field} = {value}" for field, value in state.values.items()))
        if state.conflicts:
            lines.append("Prior recorded changes conflict; do not treat disputed updates as established.")
        omitted |= limited
        for relationship in project.manifest.character_relationships:
            if relationship.source_id == character.id and relationship.target_id in selected:
                other = characters[relationship.target_id]
                lines.append(f"Relationship: {character.full_name} → {other.full_name}: {relationship.relationship_type}; {relationship.description}; attitude={relationship.attitude}; trust={relationship.trust}")
    rendered = "\n".join(lines)
    return rendered[:max(0, limit)], omitted or len(rendered) > max(0, limit)


def _profile(character: Character, association: SceneCharacterAssociation) -> tuple[str, bool]:
    lines = _profile_heading(character, association)
    omitted = False

    def bounded(items, maximum):
        nonlocal omitted
        omitted |= len(items) > maximum
        return items[:maximum]
    goals = [goal.description for goal in character.goals if goal.status == "active"]
    traits = character.personality.get("traits", [])
    for label, items, maximum in (("Active goals", goals, 5), ("Traits", traits, 8)):
        if items:
            lines.append(label + ": " + "; ".join(bounded(items, maximum)))
    for kind in ("knows", "believes", "suspects", "does_not_know", "conceals"):
        statements = [item.statement for item in character.knowledge if item.kind == kind]
        if statements:
            lines.append(f"{kind.replace('_', ' ').title()}: " + "; ".join(bounded(statements, 5)))
    for label, items in (("Scene-relevant goals", association.relevant_goals),
                         ("Development notes", association.development_notes)):
        if items:
            lines.append(label + ": " + "; ".join(bounded(items, 5)))
    lines.extend(_state_change_line(change) for change in bounded(association.state_changes, 8))
    return "\n".join(lines), omitted


def _profile_heading(character: Character, association: SceneCharacterAssociation) -> list[str]:
    lines = [f"Character: {character.display_name or character.full_name} ({character.role})"]
    if association.presence == "mentioned":
        lines.append("Scene status: mentioned, not physically present.")
    for label, value in (("Scene purpose", association.purpose),
                         ("Primary motivation", character.primary_motivation)):
        if value:
            lines.append(f"{label}: {value}")
    return lines


def _state_change_line(change) -> str:
    previous = f" (previously: {change.previous_value})" if change.previous_value else ""
    evidence = f"; evidence: {change.evidence}" if change.evidence else ""
    return f"Scene state change: {change.field} → {change.value}{previous}{evidence}"


def complete_project_character_context(project) -> str:
    """Full textual profiles, relationships and recorded scene development.

    Auto-writer explicitly shares the whole cast as background. Other scene AI
    workflows retain the associated-only, bounded context above. Image data is
    not text context and is deliberately excluded.
    """
    import json
    from copy import deepcopy

    mapping = deepcopy(project.manifest.to_mapping())
    characters = mapping.get("characters", [])
    for character in characters:
        character.pop("portrait", None)
    scenes = [scene for chapter in mapping["chapters"] for scene in chapter["scenes"]]
    scenes.extend(mapping["ungrouped_scenes"])
    return json.dumps({
        "characters": characters,
        "relationships": mapping.get("character_relationships", []),
        "scene_development": [
            {"scene_id": scene["id"], "title": scene["title"],
             "character_associations": scene["character_associations"]}
            for scene in scenes if scene.get("character_associations")
        ],
    }, ensure_ascii=False)
