"""Filesystem-backed project operations, independent of the Qt interface."""

from __future__ import annotations

import json
import os
import re
import hashlib
import logging
from collections.abc import Iterable
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

import yaml
from yaml.constructor import ConstructorError
from yaml.nodes import MappingNode

from .model import (
    MANIFEST_NAME,
    CHARACTER_PRESENCE,
    NOTE_TYPES,
    Chapter,
    Link,
    Manifest,
    Note,
    ProjectError,
    ProjectFormatError,
    ProjectPathError,
    Scene,
    Character,
    CharacterRelationship,
    CharacterStateChange,
    SceneCharacterAssociation,
    character_from_mapping,
)
from .character_export import write_character_profile
from .character_development import StateProjection, project_character_states
from .character_translation import FieldPath, apply_character_translations
from .filenames import filename_for_slug, project_slug
from .paths import validate_project_path, validate_project_text_path
from .setup_proposal import SetupProposal, normalized_setup_name, parse_setup_proposal
from app.document.encoding import detect_line_ending, normalize_line_endings
from app.document.encoding import has_binary_controls
from app.document.file_manager import read_regular_file
from app.document.write_lock import TEXT_WRITE_LOCK
from app.document.word_count import count_words

_PROJECT_TEXT_WRITE_LOCK = TEXT_WRITE_LOCK
logger = logging.getLogger("utexteditor.project")


class _UniqueKeyLoader(yaml.SafeLoader):
    pass


def _construct_unique_mapping(loader: _UniqueKeyLoader, node: MappingNode, deep=False):
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            duplicate = key in mapping
        except TypeError as exc:
            raise ConstructorError("while constructing a mapping", node.start_mark,
                                   "found an unhashable key", key_node.start_mark) from exc
        if duplicate:
            raise ConstructorError("while constructing a mapping", node.start_mark,
                                   f"found duplicate key {key!r}", key_node.start_mark)
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


_UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_unique_mapping
)


@dataclass(frozen=True)
class WordCount:
    """A partial count is explicitly marked incomplete when files are missing."""

    count: int
    complete: bool



@dataclass(frozen=True)
class SceneAssignmentResult:
    added: tuple[str, ...]
    unchanged: tuple[str, ...]
    updated: tuple[str, ...]


class Project:
    """A validated project and its on-disk manifest.

    Mutating methods persist organization metadata immediately. Manuscript and
    note text is always stored in ordinary UTF-8 files separate from YAML.
    """

    def __init__(self, root: Path, manifest: Manifest, *, manifest_digest: bytes | None = None):
        self.root = root.resolve()
        self.manifest = manifest
        self._manifest_digest = manifest_digest

    @classmethod
    def create(cls, root: Path | str, title: str) -> Project:
        """Create a project only in a new or empty directory, rolling back on error."""
        project_root = Path(root).expanduser()
        if project_root.exists() and not project_root.is_dir():
            raise ProjectError(f"Project location is not a directory: {project_root}")
        existed = project_root.exists()
        if existed and any(project_root.iterdir()):
            raise ProjectError("Project can only be created in a new or empty directory")
        try:
            project_root.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise ProjectError(f"Cannot create project directory: {exc}") from exc
        project_root = project_root.resolve()
        manifest_path = project_root / MANIFEST_NAME
        if manifest_path.exists() or manifest_path.is_symlink():
            raise ProjectError(f"Project manifest already exists: {manifest_path}")
        created: list[Path] = []
        manifest = Manifest(project_id=str(uuid4()), title=title)
        try:
            for directory in (project_root / "manuscript", project_root / "notes"):
                directory.mkdir()
                created.append(directory)
            project = cls(project_root, manifest)
            project._write_manifest()
            created.append(manifest_path)
            return project
        except Exception:
            cls._rollback_creation(project_root, created, existed)
            raise

    @staticmethod
    def _rollback_creation(project_root: Path, created: list[Path], existed: bool) -> None:
        for path in reversed(created):
            try:
                if path.is_dir() and not path.is_symlink():
                    path.rmdir()
                else:
                    path.unlink(missing_ok=True)
            except OSError:
                pass
        if not existed:
            try:
                project_root.rmdir()
            except OSError:
                pass

    @classmethod
    def open(cls, root: Path | str) -> Project:
        """Validate a project manifest and its referenced paths without rewriting it."""
        project_root = Path(root).expanduser().resolve()
        if not project_root.is_dir():
            raise ProjectError(f"Project directory does not exist: {project_root}")
        manifest_path = validate_project_path(project_root, MANIFEST_NAME)
        if not manifest_path.is_file():
            raise ProjectError(f"Project manifest is missing: {manifest_path}")
        if (project_root / MANIFEST_NAME).is_symlink():
            raise ProjectPathError("Project manifest must not be a symbolic link")
        try:
            raw_bytes = read_regular_file(manifest_path)
            raw = raw_bytes.decode("utf-8")
        except UnicodeError as exc:
            raise ProjectFormatError("Project manifest is not valid UTF-8") from exc
        except OSError as exc:
            raise ProjectError(f"Cannot read project manifest: {exc}") from exc
        try:
            data = yaml.load(raw, Loader=_UniqueKeyLoader)
        except yaml.YAMLError as exc:
            raise ProjectFormatError(f"Malformed project manifest: {exc}") from exc
        manifest = Manifest.from_mapping(data)
        project = cls(project_root, manifest, manifest_digest=hashlib.sha256(raw_bytes).digest())
        project._validate_manifest_paths()
        return project

    @property
    def manifest_path(self) -> Path:
        return self.root / MANIFEST_NAME

    def save(self) -> None:
        self._write_manifest()

    def add_chapter(self, title: str, index: int | None = None) -> Chapter:
        chapter = Chapter(id=str(uuid4()), title=title)

        def change() -> None:
            self.manifest.chapters.insert(_index(index, len(self.manifest.chapters)), chapter)

        self._update(change)
        return chapter

    def add_outline(
        self, outline: tuple[tuple[str, tuple[str, ...]], ...]
    ) -> tuple[Chapter, ...]:
        """Atomically add an author-approved chapter/scene outline."""
        chapters = tuple(
            (chapter_title, tuple((scene_title, "") for scene_title in scene_titles))
            for chapter_title, scene_titles in outline
        )
        created_chapters, _created_notes = self.add_autopilot_content(chapters, ())
        return created_chapters

    def add_autopilot_content(
        self,
        chapters: tuple[tuple[str, tuple[tuple[str, str], ...]], ...],
        characters: tuple[tuple[str, str], ...],
    ) -> tuple[tuple[Chapter, ...], tuple[Note, ...]]:
        """Apply legacy drafts without migrating existing character notes."""
        new_chapters, new_notes, _ = self._add_setup_entries(
            chapters, tuple(("character", title, content) for title, content in characters), ())
        return new_chapters, new_notes

    def apply_setup_proposal(
        self, proposal: SetupProposal, expected_manifest: dict[str, object], *,
        drafts: tuple[tuple[str, ...], ...] | None = None,
    ) -> tuple[tuple[Chapter, ...], tuple[Note, ...], tuple[Character, ...]]:
        """Apply an entire reviewed proposal after the caller captures a snapshot."""
        checked = parse_setup_proposal(proposal.to_json(), require_references=False)
        fresh = Project.open(self.root)
        if (self.manifest.to_mapping() != expected_manifest or fresh._manifest_digest != self._manifest_digest):
            raise ProjectError("Project metadata changed during setup review.")
        if drafts is None:
            drafts = tuple(tuple("" for _ in chapter.scenes) for chapter in checked.chapters)
        if len(drafts) != len(checked.chapters) or any(
            len(bodies) != len(chapter.scenes) for chapter, bodies in zip(checked.chapters, drafts, strict=True)
        ):
            raise ProjectError("Reviewed scenes and generated drafts do not match.")
        chapters = tuple((chapter.title, tuple((scene.title, body)
                        for scene, body in zip(chapter.scenes, bodies, strict=True)))
                         for chapter, bodies in zip(checked.chapters, drafts, strict=True))
        notes = tuple((note.type, note.title, note.content) for note in checked.notes)
        names = {normalized_setup_name(name) for character in self.manifest.characters
                 for name in (character.full_name, character.display_name, *character.aliases) if name.strip()}
        profiles = []
        for record in checked.character_records:
            profile = character_from_mapping({"id": str(uuid4()), **json.loads(record)})
            aliases = {normalized_setup_name(name) for name in
                       (profile.full_name, profile.display_name, *profile.aliases) if name.strip()}
            if names & aliases:
                raise ProjectError(f"Proposed character {profile.full_name!r} conflicts with an existing or proposed profile.")
            names.update(aliases)
            profiles.append(profile)
        return self._add_setup_entries(chapters, notes, tuple(profiles))

    def _add_setup_entries(
        self, chapters: tuple[tuple[str, tuple[tuple[str, str], ...]], ...],
        notes: tuple[tuple[str, str, str], ...], profiles: tuple[Character, ...],
    ) -> tuple[tuple[Chapter, ...], tuple[Note, ...], tuple[Character, ...]]:
        if not chapters and not notes and not profiles:
            raise ProjectError("Generated content must include at least one chapter, note or character.")

        reserved_paths = {
            entry.path for entry in (*tuple(self.iter_scenes()), *self.manifest.notes)
        }
        created_paths: list[Path] = []
        new_chapters, new_notes = self._prepare_setup_entries(chapters, notes, reserved_paths)

        original_manifest = self.manifest
        candidate = deepcopy(original_manifest)
        candidate.chapters.extend(new_chapters)
        candidate.notes.extend(new_notes)
        candidate.characters.extend(profiles)
        candidate.validate()
        file_contents = {
            scene.path: content
            for (_chapter_title, scene_contents), chapter in zip(chapters, new_chapters)
            for (_scene_title, content), scene in zip(scene_contents, chapter.scenes)
        }
        file_contents.update(
            {
                note.path: content
                for (_, _, content), note in zip(notes, new_notes, strict=True)
            }
        )

        try:
            for relative_path, content in file_contents.items():
                target = validate_project_text_path(self.root, relative_path)
                try:
                    with target.open("x", encoding="utf-8", newline="") as stream:
                        created_paths.append(target)
                        stream.write(content)
                        stream.flush()
                        os.fsync(stream.fileno())
                except FileExistsError as exc:
                    raise ProjectError(
                        f"Refusing to overwrite existing file: {relative_path}"
                    ) from exc
                except OSError as exc:
                    raise ProjectError(
                        f"Cannot create project text file {relative_path!r}: {exc}"
                    ) from exc
            self.manifest = candidate
            self._write_manifest()
        except Exception as exc:
            self.manifest = original_manifest
            cleanup_failures: list[str] = []
            for path in reversed(created_paths):
                try:
                    path.unlink(missing_ok=True)
                except OSError:
                    cleanup_failures.append(str(path.relative_to(self.root)))
            if cleanup_failures:
                raise ProjectError(
                    f"Could not finish adding generated content ({exc}); these unreferenced files "
                    f"remain: {', '.join(cleanup_failures)}"
                ) from exc
            raise
        return tuple(new_chapters), tuple(new_notes), profiles

    def _prepare_setup_entries(
        self, chapters: tuple[tuple[str, tuple[tuple[str, str], ...]], ...],
        notes: tuple[tuple[str, str, str], ...], reserved_paths: set[str],
    ) -> tuple[list[Chapter], list[Note]]:
        new_chapters: list[Chapter] = []
        new_notes: list[Note] = []
        for chapter_title, scene_contents in chapters:
            _validate_title(chapter_title)
            chapter = Chapter(id=str(uuid4()), title=chapter_title)
            for scene_title, content in scene_contents:
                _validate_title(scene_title)
                _validate_project_text(content)
                relative_path = self._unique_new_path(
                    scene_title, reserved_paths, folder="manuscript"
                )
                reserved_paths.add(relative_path)
                chapter.scenes.append(
                    Scene(id=str(uuid4()), title=scene_title, path=relative_path)
                )
            new_chapters.append(chapter)

        for note_type, title, content in notes:
            _validate_title(title)
            _validate_project_text(content)
            relative_path = self._unique_new_path(
                title, reserved_paths, folder="notes"
            )
            reserved_paths.add(relative_path)
            new_notes.append(
                Note(
                    id=str(uuid4()),
                    type=note_type,
                    title=title,
                    path=relative_path,
                )
            )

        return new_chapters, new_notes

    def rename_chapter(self, chapter_id: str, title: str) -> None:
        chapter = self._chapter(chapter_id)
        self._update(lambda: setattr(chapter, "title", title))

    def reorder_chapter(self, chapter_id: str, index: int) -> None:
        chapter = self._chapter(chapter_id)

        def change() -> None:
            self.manifest.chapters.remove(chapter)
            self.manifest.chapters.insert(_index(index, len(self.manifest.chapters)), chapter)

        self._update(change)

    def remove_chapter(
        self,
        chapter_id: str,
        *,
        move_scenes_to: str | None = None,
        move_to_ungrouped: bool = False,
    ) -> None:
        """Remove an empty chapter or explicitly move its scenes before removal.

        A non-empty chapter requires exactly one explicit destination.
        """
        chapter = self._chapter(chapter_id)
        if move_to_ungrouped and move_scenes_to is not None:
            raise ProjectError("Choose either a destination chapter or the ungrouped list")
        if chapter.scenes and move_scenes_to is None and not move_to_ungrouped:
            raise ProjectError(
                "Chapter contains scenes; choose a destination chapter or the ungrouped list"
            )
        destination = (
            self.manifest.ungrouped_scenes
            if move_to_ungrouped
            else self._chapter(move_scenes_to).scenes
            if move_scenes_to is not None
            else []
        )
        if move_scenes_to == chapter_id:
            raise ProjectError("A chapter cannot be its own removal destination")

        def change() -> None:
            destination.extend(chapter.scenes)
            chapter.scenes.clear()
            self.manifest.chapters.remove(chapter)

        self._update(change)

    def add_scene(
        self,
        title: str,
        *,
        chapter_id: str | None = None,
        index: int | None = None,
        content: str = "",
    ) -> Scene:
        scene = Scene(id=str(uuid4()), title=title, path=self._new_path(title, "manuscript"))
        self._create_text_entry(
            scene, content, lambda: self._scene_list(chapter_id).insert(
                _index(index, len(self._scene_list(chapter_id))), scene
            )
        )
        return scene

    def import_scene(
        self,
        source_path: str,
        *,
        title: str | None = None,
        chapter_id: str | None = None,
        index: int | None = None,
    ) -> Scene:
        source = validate_project_text_path(self.root, source_path)
        if (self.root / source_path).is_symlink():
            raise ProjectPathError("Import through a symbolic link is not allowed")
        if not source.is_file():
            raise ProjectError(f"Import source is not a file: {source_path}")
        if any(scene.path == source_path for scene in self.iter_scenes()):
            raise ProjectError("That file is already included as a scene")
        try:
            content = read_regular_file(source).decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ProjectError("Imported scene is not valid UTF-8 text") from exc
        except OSError as exc:
            raise ProjectError(f"Cannot read imported scene: {exc}") from exc
        if has_binary_controls(content):
            raise ProjectError("Imported file appears to be binary (contains binary control characters)")
        scene = Scene(
            id=str(uuid4()),
            title=title if title is not None else source.stem,
            path=self._new_path(title if title is not None else source.stem, "manuscript"),
        )
        self._create_text_entry(
            scene,
            content,
            lambda: self._scene_list(chapter_id).insert(
                _index(index, len(self._scene_list(chapter_id))), scene
            ),
        )
        return scene

    def import_external_scene(
        self,
        source_path: Path | str,
        *,
        confirmed: bool = False,
        title: str | None = None,
        chapter_id: str | None = None,
        index: int | None = None,
    ) -> Scene:
        """Copy a UTF-8 text file from outside the project after explicit confirmation."""
        if not confirmed:
            raise ProjectError("Importing an external file requires explicit confirmation")
        source = Path(source_path).expanduser()
        if source.is_symlink() or not source.is_file():
            raise ProjectError("External import source must be a regular, non-symlink file")
        try:
            content = read_regular_file(source).decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ProjectError("Imported scene is not valid UTF-8 text") from exc
        except OSError as exc:
            raise ProjectError(f"Cannot read imported scene: {exc}") from exc
        if has_binary_controls(content):
            raise ProjectError("Imported file appears to be binary (contains binary control characters)")
        scene_title = title if title is not None else source.stem
        scene = Scene(
            id=str(uuid4()),
            title=scene_title,
            path=self._new_path(scene_title, "manuscript"),
        )
        self._create_text_entry(
            scene,
            content,
            lambda: self._scene_list(chapter_id).insert(
                _index(index, len(self._scene_list(chapter_id))), scene
            ),
        )
        return scene

    def duplicate_scene(
        self,
        scene_id: str,
        *,
        chapter_id: str | None = None,
        index: int | None = None,
        title: str | None = None,
    ) -> Scene:
        original = self.get_scene(scene_id)
        content = self.read_scene(scene_id)
        copy_title = title if title is not None else f"{original.title} copy"
        duplicate = Scene(
            id=str(uuid4()),
            title=copy_title,
            path=self._new_path(copy_title, "manuscript"),
        )
        self._create_text_entry(
            duplicate,
            content,
            lambda: self._scene_list(chapter_id).insert(
                _index(index, len(self._scene_list(chapter_id))), duplicate
            ),
        )
        return duplicate

    def move_scene(
        self, scene_id: str, *, chapter_id: str | None, index: int | None = None
    ) -> None:
        scene = self.get_scene(scene_id)

        def change() -> None:
            old_list = self._scene_list_containing(scene)
            old_list.remove(scene)
            new_list = self._scene_list(chapter_id)
            new_list.insert(_index(index, len(new_list)), scene)

        self._update(change)

    def _batch_scenes(self, scene_ids: Iterable[str]) -> tuple[Scene, ...]:
        ids = set(scene_ids)
        if not ids:
            raise ProjectError("Select at least one scene.")
        scenes = tuple(scene for scene in self.iter_scenes() if scene.id in ids)
        if len(scenes) != len(ids):
            raise ProjectError("One or more selected scenes no longer exist.")
        return scenes

    def _verify_batch_manifest(self, expected_manifest: dict[str, object] | None) -> None:
        fresh = Project.open(self.root)
        if (fresh._manifest_digest != self._manifest_digest
                or (expected_manifest is not None and self.manifest.to_mapping() != expected_manifest)):
            raise ProjectError("Project metadata changed during review. Reopen or review the batch again.")

    def move_scenes(self, scene_ids: Iterable[str], *, chapter_id: str | None,
                    before_scene_id: str | None = None,
                    expected_manifest: dict[str, object] | None = None) -> bool:
        """Move in manuscript order, before an unselected anchor or to the end."""
        self._verify_batch_manifest(expected_manifest)
        scenes = self._batch_scenes(scene_ids)
        selected = {scene.id for scene in scenes}
        target = self._scene_list(chapter_id)
        if before_scene_id in selected:
            raise ProjectError("The insertion anchor cannot be a selected scene.")
        groups = [chapter.scenes for chapter in self.manifest.chapters]
        groups.append(self.manifest.ungrouped_scenes)
        changes = []
        for group in groups:
            remaining = [scene for scene in group if scene.id not in selected]
            if group is target:
                insertion = len(remaining)
                if before_scene_id is not None:
                    insertion = next((i for i, scene in enumerate(remaining)
                                      if scene.id == before_scene_id), -1)
                    if insertion < 0:
                        raise ProjectError("The insertion anchor is not in the destination.")
                remaining[insertion:insertion] = scenes
            if remaining != group:
                changes.append((group, remaining))
        if not changes:
            return False

        def change() -> None:
            for group, remaining in changes:
                group[:] = remaining

        self._update(change)
        return True

    def reorder_scene(self, scene_id: str, index: int) -> None:
        scene = self.get_scene(scene_id)

        def change() -> None:
            items = self._scene_list_containing(scene)
            items.remove(scene)
            items.insert(_index(index, len(items)), scene)

        self._update(change)

    def rename_scene(self, scene_id: str, title: str, *, rename_file: bool = False) -> None:
        scene = self.get_scene(scene_id)
        if not rename_file:
            self._update(lambda: setattr(scene, "title", title))
            return
        target_relative = self._new_path(title, "manuscript", excluding=scene.path)
        self._rename_entry_file(scene, target_relative, title)

    def relink_scene(self, scene_id: str, path: str) -> None:
        self._relink_entry(self.get_scene(scene_id), path)

    def recreate_scene(self, scene_id: str, *, confirmed: bool = False) -> None:
        self._recreate_entry(self.get_scene(scene_id), confirmed=confirmed)

    def remove_scene(
        self,
        scene_id: str,
        *,
        delete_file: bool = False,
        remove_links: bool = False,
        keep_orphan_links: bool = False,
        cleanup_warnings: list[str] | None = None,
    ) -> None:
        scene = self.get_scene(scene_id)
        incoming = self.links_to(scene_id)
        if incoming and not (remove_links or keep_orphan_links):
            raise ProjectError(
                f"Scene has {len(incoming)} note link(s); explicitly remove or preserve them"
            )
        self._remove_entry(
            scene,
            self._scene_list_containing(scene),
            delete_file=delete_file,
            cleanup_warnings=cleanup_warnings,
            retained_links=incoming if keep_orphan_links and not remove_links else (),
        )

    def add_note(
        self, title: str, note_type: str = "general", *, content: str = ""
    ) -> Note:
        if note_type not in NOTE_TYPES:
            raise ProjectFormatError(f"Unsupported note type: {note_type!r}")
        note = Note(
            id=str(uuid4()), type=note_type, title=title, path=self._new_path(title, "notes")
        )
        self._create_text_entry(note, content, lambda: self.manifest.notes.append(note))
        return note

    def add_character(self, full_name: str) -> Character:
        _validate_title(full_name)
        character = Character(id=str(uuid4()), full_name=full_name)
        self._update(lambda: self.manifest.characters.append(character))
        return deepcopy(character)

    def get_character(self, character_id: str) -> Character:
        for character in self.manifest.characters:
            if character.id == character_id:
                return deepcopy(character)
        raise ProjectError(f"Unknown character ID: {character_id}")

    def update_character(self, character_id: str, updated: Character) -> None:
        current = next((item for item in self.manifest.characters if item.id == character_id), None)
        if current is None:
            raise ProjectError(f"Unknown character ID: {character_id}")
        if updated.id != character_id:
            raise ProjectError("A character ID cannot be changed")
        index = self.manifest.characters.index(current)
        self._update(lambda: self.manifest.characters.__setitem__(index, deepcopy(updated)))

    def update_character_with_relationships(
        self, character_id: str, updated: Character, relationships: list[CharacterRelationship]
    ) -> None:
        """Save a profile and its staged relationships as one manifest update."""
        current = self.get_character(character_id)
        if updated.id != character_id:
            raise ProjectError("A character ID cannot be changed")
        if any(character_id not in (item.source_id, item.target_id) for item in relationships):
            raise ProjectError("Each relationship must involve the edited character")
        index = next(i for i, item in enumerate(self.manifest.characters) if item.id == current.id)

        def change() -> None:
            self.manifest.characters[index] = deepcopy(updated)
            self.manifest.character_relationships = [
                item for item in self.manifest.character_relationships
                if character_id not in (item.source_id, item.target_id)
            ] + deepcopy(relationships)

        self._update(change)

    def duplicate_character(self, character_id: str) -> Character:
        original = self.get_character(character_id)
        duplicate = deepcopy(original)
        duplicate.id = str(uuid4())
        duplicate.full_name = f"{original.full_name} copy"
        duplicate.display_name = ""
        self._update(lambda: self.manifest.characters.append(duplicate))
        return deepcopy(duplicate)

    def remove_character(self, character_id: str) -> None:
        self.get_character(character_id)  # validate that the ID exists before mutation

        def change() -> None:
            self.manifest.characters = [item for item in self.manifest.characters if item.id != character_id]
            self.manifest.character_relationships = [
                relation for relation in self.manifest.character_relationships
                if character_id not in (relation.source_id, relation.target_id)
            ]
            for scene in self.iter_scenes():
                scene.character_associations = [
                    association for association in scene.character_associations
                    if association.character_id != character_id
                ]

        self._update(change)

    def add_character_relationship(self, relationship: CharacterRelationship) -> None:
        self._update(lambda: self.manifest.character_relationships.append(relationship))

    def associate_character(self, scene_id: str, association: SceneCharacterAssociation) -> None:
        scene = self.get_scene(scene_id)

        def change() -> None:
            scene.character_associations = [
                item for item in scene.character_associations
                if item.character_id != association.character_id
            ]
            scene.character_associations.append(deepcopy(association))

        self._update(change)

    def assign_character_to_scenes(
        self, character_id: str, scene_ids: Iterable[str], *, presence: str, purpose: str = "",
        update_existing_presence: bool = False, expected_manifest: dict[str, object] | None = None,
    ) -> SceneAssignmentResult:
        """Add missing links; an explicit update changes only existing presence."""
        self._verify_batch_manifest(expected_manifest)
        self.get_character(character_id)
        if (not isinstance(presence, str) or presence not in CHARACTER_PRESENCE
                or not isinstance(purpose, str) or "\x00" in purpose):
            raise ProjectError("Invalid shared character association fields.")
        if type(update_existing_presence) is not bool:
            raise ProjectError("Updating existing presence requires an explicit option.")
        added, updated, unchanged = [], [], []
        for scene in self._batch_scenes(scene_ids):
            existing = next((item for item in scene.character_associations
                             if item.character_id == character_id), None)
            if existing is None:
                added.append(scene)
            elif update_existing_presence and existing.presence != presence:
                updated.append((scene, existing))
            else:
                unchanged.append(scene.id)

        def change() -> None:
            for scene in added:
                scene.character_associations.append(SceneCharacterAssociation(character_id, presence, purpose))
            for _, association in updated:
                association.presence = presence

        if added or updated:
            self._update(change)
        return SceneAssignmentResult(tuple(scene.id for scene in added), tuple(unchanged),
                                     tuple(scene.id for scene, _ in updated))

    def unassociate_character(self, scene_id: str, character_id: str) -> None:
        scene = self.get_scene(scene_id)
        if not any(item.character_id == character_id for item in scene.character_associations):
            raise ProjectError("That character is not associated with the scene")
        self._update(lambda: setattr(
            scene,
            "character_associations",
            [item for item in scene.character_associations if item.character_id != character_id],
        ))

    def character_state_history(self, character_id: str) -> tuple[tuple[Scene, CharacterStateChange], ...]:
        self.get_character(character_id)
        return tuple(
            (deepcopy(scene), deepcopy(change))
            for scene in self.iter_scenes()
            for association in scene.character_associations
            if association.character_id == character_id
            for change in association.state_changes
        )

    def character_state_projection(self, character_id: str) -> StateProjection:
        self.get_character(character_id)
        return project_character_states(self, (character_id,))[character_id]

    def character_current_state(self, character_id: str) -> dict[str, str]:
        """Project the recorded history in manuscript order, not world chronology."""
        return self.character_state_projection(character_id).values

    def verify_character_development_manifest(self, expected_manifest: dict[str, object]) -> None:
        """Reject reviewed association/profile results against obsolete metadata."""
        self._verify_batch_manifest(expected_manifest)

    def search_characters(self, query: str) -> tuple[Character, ...]:
        needle = query.casefold().strip()
        if not needle:
            return tuple(deepcopy(self.manifest.characters))
        return tuple(deepcopy(c) for c in self.manifest.characters if needle in c.full_name.casefold() or needle in c.display_name.casefold() or any(needle in alias.casefold() for alias in c.aliases))

    def update_character_relationship(
        self, relationship_id: str, updated: CharacterRelationship
    ) -> None:
        current = next(
            (item for item in self.manifest.character_relationships if item.id == relationship_id),
            None,
        )
        if current is None:
            raise ProjectError(f"Unknown character relationship ID: {relationship_id}")
        if updated.id != relationship_id:
            raise ProjectError("A character relationship ID cannot be changed")
        index = self.manifest.character_relationships.index(current)
        self._update(lambda: self.manifest.character_relationships.__setitem__(index, deepcopy(updated)))

    def remove_character_relationship(self, relationship_id: str) -> None:
        if not any(item.id == relationship_id for item in self.manifest.character_relationships):
            raise ProjectError(f"Unknown character relationship ID: {relationship_id}")
        self._update(lambda: setattr(
            self.manifest,
            "character_relationships",
            [item for item in self.manifest.character_relationships if item.id != relationship_id],
        ))

    def find_scenes_mentioning_character(
        self, character_id: str, *, scene_texts: dict[str, str] | None = None
    ) -> tuple[tuple[Scene, str], ...]:
        """Find manuscript scenes containing a profile name or alias, with an excerpt."""
        character = self.get_character(character_id)
        names = sorted(
            {
                name.strip()
                for name in (character.full_name, character.display_name, *character.aliases)
                if name.strip()
            },
            key=len,
            reverse=True,
        )
        if not names:
            return ()
        pattern = re.compile(
            r"(?<!\w)(?:" + "|".join(re.escape(name) for name in names) + r")(?!\w)",
            re.IGNORECASE,
        )
        matches = []
        for scene in self.iter_scenes():
            content = scene_texts.get(scene.id) if scene_texts and scene.id in scene_texts else self.read_scene(scene.id)
            found = pattern.search(content)
            if found:
                start = max(0, found.start() - 70)
                end = min(len(content), found.end() + 90)
                excerpt = " ".join(content[start:end].split())
                matches.append((deepcopy(scene), excerpt))
        return tuple(matches)

    def export_character(
        self,
        character_id: str,
        destination: Path | str,
        *,
        replace_existing: bool = False,
    ) -> Path:
        """Export one portable YAML profile without its project relationships."""
        return write_character_profile(
            lambda: self.get_character(character_id), destination, replace_existing=replace_existing
        )

    def import_character(self, source: Path | str) -> Character:
        """Import a validated portable profile as a new project identity."""
        path = Path(source)
        try:
            with path.open("rb") as stream:
                raw = stream.read(1_000_001)
        except OSError as exc:
            raise ProjectError(f"Cannot read character profile: {exc}") from exc
        if len(raw) > 1_000_000:
            raise ProjectFormatError("Character profile file exceeds the 1 MB import limit")
        try:
            data = yaml.load(raw.decode("utf-8"), Loader=_UniqueKeyLoader)
        except (UnicodeError, yaml.YAMLError) as exc:
            raise ProjectFormatError(f"Malformed character profile: {exc}") from exc
        if (
            not isinstance(data, dict)
            or set(data) != {"character_format_version", "character"}
            or type(data.get("character_format_version")) is not int
            or data["character_format_version"] != 1
        ):
            raise ProjectFormatError("Unsupported or malformed character profile format")
        character = character_from_mapping(data["character"])
        character.id = str(uuid4())
        self._update(lambda: self.manifest.characters.append(character))
        return deepcopy(character)

    def rename_note(self, note_id: str, title: str, *, rename_file: bool = False) -> None:
        note = self.get_note(note_id)
        if not rename_file:
            self._update(lambda: setattr(note, "title", title))
            return
        target_relative = self._new_path(title, "notes", excluding=note.path)
        self._rename_entry_file(note, target_relative, title)

    def relink_note(self, note_id: str, path: str) -> None:
        self._relink_entry(self.get_note(note_id), path)

    def recreate_note(self, note_id: str, *, confirmed: bool = False) -> None:
        self._recreate_entry(self.get_note(note_id), confirmed=confirmed)

    def retype_note(self, note_id: str, note_type: str) -> None:
        if note_type not in NOTE_TYPES:
            raise ProjectFormatError(f"Unsupported note type: {note_type!r}")
        note = self.get_note(note_id)
        self._update(lambda: setattr(note, "type", note_type))

    def duplicate_note(self, note_id: str, *, copy_links: bool = False) -> Note:
        original = self.get_note(note_id)
        content = self.read_note(note_id)
        duplicate = Note(
            id=str(uuid4()),
            type=original.type,
            title=f"{original.title} copy",
            path=self._new_path(f"{original.title} copy", "notes"),
        )

        def change() -> None:
            self.manifest.notes.append(duplicate)
            if copy_links:
                self.manifest.links.extend(
                    Link(duplicate.id, link.target_id)
                    for link in self.manifest.links
                    if link.source_id == note_id
                )

        self._create_text_entry(duplicate, content, change)
        return duplicate

    def remove_note(
        self,
        note_id: str,
        *,
        delete_file: bool = False,
        remove_links: bool = False,
        keep_orphan_links: bool = False,
        cleanup_warnings: list[str] | None = None,
    ) -> None:
        note = self.get_note(note_id)
        affected = [link for link in self.manifest.links if note_id in (link.source_id, link.target_id)]
        incoming = [link for link in affected if link.target_id == note_id]
        if affected and not (remove_links or keep_orphan_links):
            raise ProjectError(
                f"Note has {len(affected)} link(s); explicitly remove or preserve incoming links"
            )
        self._remove_entry(
            note,
            self.manifest.notes,
            delete_file=delete_file,
            cleanup_warnings=cleanup_warnings,
            retained_links=incoming if keep_orphan_links and not remove_links else (),
        )

    def link_note(self, note_id: str, target_id: str) -> Link:
        self.get_note(note_id)
        if target_id not in {scene.id for scene in self.iter_scenes()} | {
            note.id for note in self.manifest.notes
        }:
            raise ProjectError(f"Unknown link target: {target_id}")
        link = Link(note_id, target_id)
        if link in self.manifest.links:
            raise ProjectError("That note link already exists")
        self._update(lambda: self.manifest.links.append(link))
        return link

    def unlink_note(self, note_id: str, target_id: str) -> None:
        link = Link(note_id, target_id)
        if link not in self.manifest.links:
            raise ProjectError("That note link does not exist")
        self._update(lambda: self.manifest.links.remove(link))

    def links_from(self, item_id: str) -> tuple[Link, ...]:
        return tuple(link for link in self.manifest.links if link.source_id == item_id)

    def links_to(self, item_id: str) -> tuple[Link, ...]:
        return tuple(link for link in self.manifest.links if link.target_id == item_id)

    def iter_scenes(self):
        for chapter in self.manifest.chapters:
            yield from chapter.scenes
        yield from self.manifest.ungrouped_scenes

    def get_scene(self, scene_id: str) -> Scene:
        for scene in self.iter_scenes():
            if scene.id == scene_id:
                return scene
        raise ProjectError(f"Unknown scene ID: {scene_id}")

    def get_note(self, note_id: str) -> Note:
        for note in self.manifest.notes:
            if note.id == note_id:
                return note
        raise ProjectError(f"Unknown note ID: {note_id}")

    def read_scene(self, scene_id: str) -> str:
        return self._read_text(self.get_scene(scene_id).path)

    def read_note(self, note_id: str) -> str:
        return self._read_text(self.get_note(note_id).path)

    def write_scene(self, scene_id: str, content: str, *, expected_content: str) -> None:
        """Atomically save a scene only if disk still matches the caller's snapshot."""
        self._write_text(
            self.get_scene(scene_id).path, content, expected_content=expected_content
        )

    def write_note(self, note_id: str, content: str, *, expected_content: str) -> None:
        """Atomically save a note only if disk still matches the caller's snapshot."""
        self._write_text(
            self.get_note(note_id).path, content, expected_content=expected_content
        )

    def replace_scenes_transactionally(
        self,
        replacements: dict[str, str],
        *,
        expected_contents: dict[str, str],
        expected_contexts: dict[str, str] | None = None,
        cleanup_warnings: list[str] | None = None,
    ) -> dict[str, str]:
        with _PROJECT_TEXT_WRITE_LOCK:
            return self._replace_scenes_transactionally(
                replacements,
                expected_contents=expected_contents,
                expected_contexts=expected_contexts,
                cleanup_warnings=cleanup_warnings,
            )

    def apply_translation_transactionally(
        self,
        project_title: str,
        item_titles: dict[str, str],
        translated_contents: dict[str, str],
        *,
        expected_contents: dict[str, str],
        expected_manifest: dict[str, object],
        translated_character_fields: dict[FieldPath, str] | None = None,
        cleanup_warnings: list[str] | None = None,
    ) -> dict[str, str]:
        """Commit all translated project text and titles, or roll the batch back."""
        with _PROJECT_TEXT_WRITE_LOCK:
            fresh = Project.open(self.root)
            if fresh.manifest.to_mapping() != expected_manifest:
                raise ProjectError(
                    "Project structure changed during translation; no changes were applied."
                )
            if not isinstance(project_title, str) or not project_title.strip() or "\x00" in project_title:
                raise ProjectError("Translated project title is invalid.")

            if translated_character_fields is not None:
                fresh.manifest = apply_character_translations(fresh.manifest, translated_character_fields)

            documents = {
                item.id: item
                for item in (*tuple(fresh.iter_scenes()), *fresh.manifest.notes)
            }
            title_items = {
                item.id: item
                for item in (
                    *fresh.manifest.chapters,
                    *tuple(fresh.iter_scenes()),
                    *fresh.manifest.notes,
                )
            }
            _validate_translation_inputs(documents, title_items, translated_contents, expected_contents, item_titles)

            targets, expected_bytes, persisted = self._capture_translation_files(documents, expected_contents, translated_contents)

            for item_id, title in item_titles.items():
                item = title_items[item_id]
                item.title = title
            fresh.manifest.title = project_title
            fresh.manifest.validate()
            fresh._validate_manifest_paths()
            manifest_path = validate_project_path(self.root, MANIFEST_NAME)
            if manifest_path.is_symlink():
                raise ProjectPathError("Project manifest must not be a symbolic link")
            try:
                expected_bytes["__manifest__"] = manifest_path.read_bytes()
                current_manifest = yaml.safe_load(
                    expected_bytes["__manifest__"].decode("utf-8")
                )
            except (OSError, UnicodeError, yaml.YAMLError) as exc:
                raise ProjectError(f"Cannot verify project manifest before translation: {exc}") from exc
            if current_manifest != expected_manifest:
                raise ProjectError(
                    "Project manifest changed during translation; no changes were applied."
                )
            targets["__manifest__"] = manifest_path
            persisted["__manifest__"] = yaml.safe_dump(
                fresh.manifest.to_mapping(),
                allow_unicode=True,
                sort_keys=False,
                default_flow_style=False,
            )

            backups = self._commit_translation_files(targets, expected_bytes, persisted)

            self.manifest = fresh.manifest
            self._manifest_digest = hashlib.sha256(persisted["__manifest__"].encode("utf-8")).digest()
            self._cleanup_committed_backups(backups, cleanup_warnings)
            return {key: value for key, value in persisted.items() if key != "__manifest__"}

    def _capture_translation_files(self, documents: dict, expected_contents: dict[str, str], translated_contents: dict[str, str]) -> tuple[dict[str, Path], dict[str, bytes], dict[str, str]]:
        targets: dict[str, Path] = {}
        expected_bytes: dict[str, bytes] = {}
        persisted: dict[str, str] = {}
        for item_id, item in documents.items():
            path = validate_project_text_path(self.root, item.path)
            if (self.root / item.path).is_symlink() or not path.is_file():
                raise ProjectError(f"Project text is missing or unsafe: {item.path}")
            try:
                original_bytes = path.read_bytes()
                disk_text = original_bytes.decode("utf-8")
            except (OSError, UnicodeError) as exc:
                raise ProjectError(
                    f"Cannot verify project text before translation: {item.path}: {exc}"
                ) from exc
            if has_binary_controls(disk_text) or disk_text != expected_contents[item_id]:
                raise ProjectError(
                    f"Project text changed during translation: {item.path}; "
                    "no translated text was applied."
                )
            targets[item_id] = path
            expected_bytes[item_id] = original_bytes
            persisted[item_id] = normalize_line_endings(
                translated_contents[item_id], detect_line_ending(disk_text)
            )

        return targets, expected_bytes, persisted

    def _commit_translation_files(self, targets: dict[str, Path], expected_bytes: dict[str, bytes], persisted: dict[str, str]) -> dict[str, Path]:
        staged: dict[str, Path] = {}
        backups: dict[str, Path] = {}
        try:
            for key, target in targets.items():
                temporary = target.with_name(f".{target.name}.{uuid4().hex}.tmp")
                staged[key] = temporary
                with temporary.open("xb") as stream:
                    stream.write(persisted[key].encode("utf-8"))
                    stream.flush()
                    os.fsync(stream.fileno())
                os.chmod(temporary, target.stat().st_mode)

            for key, target in targets.items():
                if target.is_symlink() or target.read_bytes() != expected_bytes[key]:
                    raise ProjectError(
                        f"Project file changed during translation: {target.name}; "
                        "no translated text was applied."
                    )
                backup = target.with_name(f".{target.name}.{uuid4().hex}.bak")
                target.rename(backup)
                backups[key] = backup
                staged[key].rename(target)
                _fsync_directory(target.parent)
        except Exception as exc:
            self._rollback_translation_files(targets, backups, staged, exc)
            if isinstance(exc, ProjectError):
                raise
            raise ProjectError(f"Could not apply project translation: {exc}") from exc

        return backups

    def _rollback_translation_files(self, targets: dict[str, Path], backups: dict[str, Path],
                                    staged: dict[str, Path], exc: Exception) -> None:
        rollback_failures: list[str] = []
        for key in reversed(tuple(backups)):
            target = targets[key]
            backup = backups[key]
            try:
                if target.exists() or target.is_symlink():
                    target.unlink()
                if backup.exists():
                    backup.rename(target)
                _fsync_directory(target.parent)
            except OSError:
                rollback_failures.append(str(target.relative_to(self.root)))
        for temporary in staged.values():
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                rollback_failures.append(temporary.name)
        if rollback_failures:
            raise ProjectError(
                "Translation failed and rollback/temporary cleanup also failed for "
                f"{', '.join(rollback_failures)}."
            ) from exc

    def _replace_scenes_transactionally(
        self,
        replacements: dict[str, str],
        *,
        expected_contents: dict[str, str],
        expected_contexts: dict[str, str] | None,
        cleanup_warnings: list[str] | None,
    ) -> dict[str, str]:
        """Replace a set of scenes only if all disk versions still match.

        This is a transactional update: we validate a fresh project snapshot,
        stage all replacements next to their files, and roll back any partial
        write if a later verification step fails.
        """
        self._validate_transaction_inputs(replacements, expected_contents)
        fresh = Project.open(self.root)
        self._validate_transaction_context(fresh, expected_contexts)

        targets, persisted, expected_bytes = self._prepare_scene_replacements(
            fresh, replacements, expected_contents
        )
        temporary_files = self._stage_scene_replacements(targets, persisted)
        backups: dict[str, Path] = {}
        try:
            self._apply_staged_scene_replacements(targets, backups, temporary_files, expected_bytes)
        except Exception as exc:
            try:
                self._rollback_scene_replacements(targets, backups, temporary_files)
            except ProjectError:
                raise
            if isinstance(exc, ProjectError):
                raise
            raise ProjectError(f"Auto-writer could not replace project scenes: {exc}") from exc

        self._cleanup_committed_backups(backups, cleanup_warnings)
        return persisted

    def _validate_transaction_inputs(
        self, replacements: dict[str, str], expected_contents: dict[str, str]
    ) -> None:
        if not replacements or set(replacements) != set(expected_contents):
            raise ProjectError("Auto-writer replacements require matching scene snapshots.")

    def _validate_transaction_context(
        self, fresh: "Project", expected_contexts: dict[str, str] | None
    ) -> None:
        if fresh.manifest.to_mapping() != self.manifest.to_mapping():
            raise ProjectError(
                "The project structure changed; Auto-writer results were not applied."
            )
        for item_id, expected_text in (expected_contexts or {}).items():
            try:
                item = fresh.get_scene(item_id)
                current_text = fresh.read_scene(item_id)
            except ProjectError:
                try:
                    item = fresh.get_note(item_id)
                    current_text = fresh.read_note(item_id)
                except ProjectError as exc:
                    raise ProjectError(
                        f"Project context item {item_id} disappeared during Auto-writer."
                    ) from exc
            if not isinstance(expected_text, str) or current_text != expected_text:
                raise ProjectError(
                    f"Project context changed during Auto-writer: {item.title}; "
                    "generated text was not applied."
                )

    def _prepare_scene_replacements(
        self,
        fresh: "Project",
        replacements: dict[str, str],
        expected_contents: dict[str, str],
    ) -> tuple[dict[str, Path], dict[str, str], dict[str, bytes]]:
        targets: dict[str, Path] = {}
        persisted: dict[str, str] = {}
        expected_bytes: dict[str, bytes] = {}
        for scene_id, generated in replacements.items():
            if not isinstance(generated, str) or has_binary_controls(generated):
                raise ProjectError(f"Auto-writer returned invalid text for scene {scene_id}.")
            try:
                original_scene = self.get_scene(scene_id)
                current_scene = fresh.get_scene(scene_id)
            except ProjectError as exc:
                raise ProjectError(f"Scene {scene_id} changed while Auto-writer was running.") from exc
            if current_scene.path != original_scene.path:
                raise ProjectError(f"Scene {scene_id} moved while Auto-writer was running.")
            target = validate_project_path(self.root, current_scene.path)
            if (self.root / current_scene.path).is_symlink() or not target.is_file():
                raise ProjectError(f"Scene file is missing or unsafe: {current_scene.path}")
            try:
                original_bytes = read_regular_file(target)
                current_text = original_bytes.decode("utf-8")
            except (OSError, UnicodeError) as exc:
                raise ProjectError(f"Cannot verify scene file {current_scene.path}: {exc}") from exc
            if has_binary_controls(current_text):
                raise ProjectError(f"Scene file appears to be binary: {current_scene.path}")
            expected_text = expected_contents[scene_id]
            if current_text != expected_text:
                raise ProjectError(
                    f"Scene changed on disk during Auto-writer: {current_scene.path}; "
                    "no generated text was applied."
                )
            persisted_text = normalize_line_endings(generated, detect_line_ending(expected_text))
            targets[scene_id] = target
            persisted[scene_id] = persisted_text
            expected_bytes[scene_id] = original_bytes
        return targets, persisted, expected_bytes

    def _stage_scene_replacements(
        self, targets: dict[str, Path], persisted: dict[str, str]
    ) -> dict[str, Path]:
        """Write replacement payloads to temporary files beside the target files."""
        temporary_files: dict[str, Path] = {}
        try:
            for scene_id, target in targets.items():
                temporary = target.with_name(f".{target.name}.{uuid4().hex}.tmp")
                temporary_files[scene_id] = temporary
                with temporary.open("xb") as stream:
                    stream.write(persisted[scene_id].encode("utf-8"))
                    stream.flush()
                    os.fsync(stream.fileno())
                os.chmod(temporary, target.stat().st_mode)
        except Exception as exc:
            cleanup_failures: list[str] = []
            for temporary in temporary_files.values():
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    cleanup_failures.append(temporary.name)
            if cleanup_failures:
                raise ProjectError(
                    f"Could not stage Auto-writer replacements ({exc}); temporary files "
                    f"remain: {', '.join(cleanup_failures)}"
                ) from exc
            if isinstance(exc, OSError):
                raise ProjectError(f"Cannot stage Auto-writer replacements: {exc}") from exc
            raise
        return temporary_files

    def _apply_staged_scene_replacements(
        self,
        targets: dict[str, Path],
        backups: dict[str, Path],
        temporary_files: dict[str, Path],
        expected_bytes: dict[str, bytes],
    ) -> None:
        for scene_id, target in targets.items():
            if target.is_symlink() or target.read_bytes() != expected_bytes[scene_id]:
                raise ProjectError(
                    f"Scene changed on disk during Auto-writer: {target.name}; "
                    "no generated text was applied."
                )
            backup = target.with_name(f".{target.name}.{uuid4().hex}.bak")
            target.rename(backup)
            backups[scene_id] = backup
            temporary_files[scene_id].rename(target)
            _fsync_directory(target.parent)

    def _rollback_scene_replacements(
        self,
        targets: dict[str, Path],
        backups: dict[str, Path],
        temporary_files: dict[str, Path],
    ) -> None:
        rollback_failures: list[str] = []
        for scene_id in reversed(tuple(backups)):
            target = targets[scene_id]
            backup = backups[scene_id]
            try:
                if target.exists() or target.is_symlink():
                    target.unlink()
                if backup.exists():
                    backup.rename(target)
                _fsync_directory(target.parent)
            except OSError:
                rollback_failures.append(str(target.relative_to(self.root)))
        cleanup_failures: list[str] = []
        for temporary in temporary_files.values():
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                cleanup_failures.append(temporary.name)
        if rollback_failures:
            cleanup_detail = (
                f" Temporary files remain: {', '.join(cleanup_failures)}."
                if cleanup_failures else ""
            )
            raise ProjectError(
                f"Auto-writer replacement failed and rollback also failed for "
                f"{', '.join(rollback_failures)}. The pre-run revision snapshot is available."
                f"{cleanup_detail}"
            )
        if cleanup_failures:
            raise ProjectError(
                "Auto-writer replacement failed; temporary files remain: "
                + ", ".join(cleanup_failures)
            )

    @staticmethod
    def _cleanup_committed_backups(backups: dict[str, Path], warnings: list[str] | None) -> None:
        for backup in backups.values():
            try:
                backup.unlink()
            except OSError as exc:
                message = f"Changes were saved, but a temporary original remains at {backup}: {exc}"
                if warnings is not None:
                    warnings.append(message)
                else:
                    logger.warning("%s", message)

    def scene_word_count(self, scene_id: str) -> WordCount:
        return self._word_count((self.get_scene(scene_id),))

    def chapter_word_count(self, chapter_id: str) -> WordCount:
        chapter = self._chapter(chapter_id)
        return self._word_count(chapter.scenes)

    def project_word_count(self) -> WordCount:
        return self._word_count(tuple(self.iter_scenes()))

    def _word_count(self, scenes) -> WordCount:
        total = 0
        complete = True
        for scene in scenes:
            try:
                total += count_words(self._read_text(scene.path))
            except (OSError, UnicodeError, ProjectError):
                complete = False
        return WordCount(total, complete)

    def _read_text(self, relative_path: str) -> str:
        path = validate_project_text_path(self.root, relative_path)
        try:
            content = read_regular_file(path).decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ProjectError(f"Referenced file is not valid UTF-8 text: {relative_path}") from exc
        except OSError as exc:
            raise ProjectError(f"Cannot read referenced file {relative_path!r}: {exc}") from exc
        if has_binary_controls(content):
            raise ProjectError(f"Referenced file appears to be binary: {relative_path}")
        return content

    def _write_text(
        self, relative_path: str, content: str, *, expected_content: str
    ) -> None:
        with _PROJECT_TEXT_WRITE_LOCK:
            self._write_text_locked(
                relative_path, content, expected_content=expected_content
            )

    def _write_text_locked(
        self, relative_path: str, content: str, *, expected_content: str
    ) -> None:
        if not isinstance(content, str) or has_binary_controls(content):
            raise ProjectError("Text content must be ordinary UTF-8 text without binary controls")
        if not isinstance(expected_content, str):
            raise ProjectError("An on-disk text snapshot is required before saving")
        target = validate_project_text_path(self.root, relative_path)
        lexical_target = self.root / relative_path
        if lexical_target.is_symlink():
            raise ProjectPathError("Saving through a symbolic link is not supported")
        try:
            original_bytes = read_regular_file(target)
            current = original_bytes.decode("utf-8")
            original_mode = target.stat().st_mode
        except (OSError, UnicodeError) as exc:
            raise ProjectError(f"Cannot verify the current file before saving: {exc}") from exc
        if has_binary_controls(current):
            raise ProjectError("Referenced file appears to be binary")
        if current != expected_content:
            raise ProjectError(
                f"File changed on disk since it was read: {relative_path}; reload or compare first"
            )
        temporary = target.with_name(f".{target.name}.{uuid4().hex}.tmp")
        try:
            with temporary.open("x", encoding="utf-8", newline="") as stream:
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())
            os.chmod(temporary, original_mode)
            self._verify_text_save(relative_path, target, lexical_target, original_bytes)
            os.replace(temporary, target)
            try:
                directory_fd = os.open(target.parent, os.O_RDONLY)
                try:
                    os.fsync(directory_fd)
                finally:
                    os.close(directory_fd)
            except OSError:
                pass
        except OSError as exc:
            raise ProjectError(f"Cannot atomically save project text file: {exc}") from exc
        finally:
            temporary.unlink(missing_ok=True)

    def _verify_text_save(self, relative_path: str, target: Path,
                          lexical_target: Path, original_bytes: bytes) -> None:
        if (self.manifest_path.is_symlink()
                or hashlib.sha256(read_regular_file(self.manifest_path)).digest() != self._manifest_digest):
            raise ProjectError("The project manifest changed outside UTextEditor during saving. "
                               "Reopen the project before saving the document.")
        if (lexical_target.is_symlink() or validate_project_text_path(self.root, relative_path) != target
                or read_regular_file(target) != original_bytes):
            raise ProjectError(
                f"File changed on disk during saving: {relative_path}; reload or compare first"
            )

    def _relink_entry(self, entry, relative_path: str) -> None:
        target = validate_project_text_path(self.root, relative_path)
        lexical_target = self.root / relative_path
        if lexical_target.is_symlink():
            raise ProjectPathError("Relinking through a symbolic link is not supported")
        if not target.is_file():
            raise ProjectError(f"Relink target is not a regular file: {relative_path}")
        try:
            content = target.read_bytes().decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ProjectError("Relink target is not valid UTF-8 text") from exc
        except OSError as exc:
            raise ProjectError(f"Cannot read relink target: {exc}") from exc
        if has_binary_controls(content):
            raise ProjectError("Relink target appears to be binary (contains binary control characters)")
        old_path = entry.path
        self._update(lambda: setattr(entry, "path", relative_path))
        if entry.path == old_path:
            return

    def _recreate_entry(self, entry, *, confirmed: bool) -> None:
        if not confirmed:
            raise ProjectError("Recreating a missing project file requires explicit confirmation")
        target = validate_project_text_path(self.root, entry.path)
        lexical_target = self.root / entry.path
        if lexical_target.is_symlink():
            raise ProjectPathError("Cannot recreate a symbolic-link entry")
        if target.exists():
            raise ProjectError(f"Refusing to overwrite existing file: {entry.path}")
        if not target.parent.is_dir():
            raise ProjectError(f"Cannot recreate file because its directory is missing: {entry.path}")
        try:
            with target.open("x", encoding="utf-8", newline="") as stream:
                stream.flush()
                os.fsync(stream.fileno())
        except FileExistsError as exc:
            raise ProjectError(f"Refusing to overwrite existing file: {entry.path}") from exc
        except OSError as exc:
            raise ProjectError(f"Cannot recreate project file {entry.path!r}: {exc}") from exc

    def _chapter(self, chapter_id: str) -> Chapter:
        for chapter in self.manifest.chapters:
            if chapter.id == chapter_id:
                return chapter
        raise ProjectError(f"Unknown chapter ID: {chapter_id}")

    def _scene_list(self, chapter_id: str | None) -> list[Scene]:
        return self.manifest.ungrouped_scenes if chapter_id is None else self._chapter(chapter_id).scenes

    def _scene_list_containing(self, scene: Scene) -> list[Scene]:
        for chapter in self.manifest.chapters:
            if scene in chapter.scenes:
                return chapter.scenes
        if scene in self.manifest.ungrouped_scenes:
            return self.manifest.ungrouped_scenes
        raise ProjectError(f"Scene is not in the project: {scene.id}")

    _slug_for_title = staticmethod(project_slug)

    def _new_path(self, title: str, folder: str, *, excluding: str | None = None) -> str:
        existing = {
            entry.path
            for entry in (*tuple(self.iter_scenes()), *self.manifest.notes)
            if entry.path != excluding
        }
        return self._unique_new_path(title, existing, folder=folder)

    def _unique_new_path(
        self, title: str, reserved_paths: set[str], *, folder: str = "manuscript"
    ) -> str:
        _validate_title(title)
        slug = self._slug_for_title(title)
        number = 1
        while True:
            candidate = f"{folder}/{filename_for_slug(slug, number)}"
            if candidate not in reserved_paths and not validate_project_path(self.root, candidate).exists():
                return candidate
            number += 1

    def _create_text_entry(self, entry, content: str, add_to_manifest) -> None:
        _validate_title(entry.title)
        if not isinstance(content, str) or has_binary_controls(content):
            raise ProjectError("Text content must be ordinary UTF-8 text without binary controls")
        path = validate_project_text_path(self.root, entry.path)
        created = False
        try:
            with path.open("x", encoding="utf-8", newline="") as stream:
                created = True
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())
            self._update(add_to_manifest)
        except Exception as exc:
            if created:
                try:
                    path.unlink(missing_ok=True)
                except OSError as rollback_error:
                    raise ProjectError(
                        f"Project text creation failed and a partial new file remains at "
                        f"{entry.path!r}: {rollback_error}"
                    ) from exc
            if isinstance(exc, FileExistsError) and not created:
                raise ProjectError(f"Refusing to overwrite existing file: {entry.path}") from exc
            if isinstance(exc, (OSError, UnicodeError)):
                raise ProjectError(f"Cannot create project text file {entry.path!r}: {exc}") from exc
            raise

    def _rename_entry_file(self, entry, target_relative: str, new_title: str) -> None:
        source = validate_project_text_path(self.root, entry.path)
        target = validate_project_path(self.root, target_relative)
        source_lexical = self.root / entry.path
        if source_lexical.is_symlink():
            raise ProjectPathError("Renaming a symbolic-link entry is not supported")
        if not source.is_file():
            raise ProjectError(f"Referenced file is missing or unavailable: {entry.path}")
        if target.exists():
            raise ProjectError(f"Refusing to overwrite existing file: {target_relative}")
        old_path, old_title = entry.path, entry.title
        try:
            _move_file_without_replacing(source_lexical, target)
        except OSError as exc:
            raise ProjectError(f"Cannot rename project file: {exc}") from exc
        try:
            self._update(lambda: (setattr(entry, "path", target_relative), setattr(entry, "title", new_title)))
        except Exception:
            try:
                _move_file_without_replacing(target, source_lexical)
            except OSError as rollback_error:
                raise ProjectError(
                    f"Manifest update failed and file rollback failed; file remains at "
                    f"{target_relative!r}: {rollback_error}"
                )
            entry.path, entry.title = old_path, old_title
            raise

    def _remove_entry(
        self, entry, collection: list, *, delete_file: bool, retained_links=(),
        cleanup_warnings: list[str] | None = None,
    ) -> None:
        source, staged = self._stage_entry_removal(entry, delete_file)
        links = list(self.manifest.links)
        try:
            def change() -> None:
                collection.remove(entry)
                self.manifest.links = [
                    link
                    for link in self.manifest.links
                    if link.source_id != entry.id
                    and (link.target_id != entry.id or link in retained_links)
                ]

            self._update(change)
        except Exception:
            if staged is not None:
                try:
                    _move_file_without_replacing(staged, source)
                except OSError as rollback_error:
                    raise ProjectError(
                        f"Manifest update failed and original file remains staged at "
                        f"{staged.relative_to(self.root).as_posix()!r}: {rollback_error}"
                    )
            self.manifest.links = links
            raise
        if staged is not None:
            try:
                staged.unlink()
            except OSError as exc:
                message = f"Project entry was removed, but its original remains at {staged}: {exc}"
                if cleanup_warnings is not None:
                    cleanup_warnings.append(message)
                else:
                    logger.warning("%s", message)

    def _stage_entry_removal(self, entry, delete_file: bool) -> tuple[Path, Path | None]:
        staged: Path | None = None
        source = self.root / entry.path
        validate_project_text_path(self.root, entry.path)
        if delete_file and source.exists():
            if source.is_symlink():
                raise ProjectPathError("Deleting a symbolic-link entry is not supported")
            if not source.is_file():
                raise ProjectError(f"Referenced path is not a regular file: {entry.path}")
            staged = source.with_name(f".{source.name}.remove-{uuid4().hex}")
            try:
                source.rename(staged)
            except OSError as exc:
                raise ProjectError(f"Cannot stage file for removal: {exc}") from exc
        return source, staged

    def _update(self, change) -> None:
        before = deepcopy(self.manifest)
        try:
            change()
            self._write_manifest()
        except Exception:
            self.manifest = before
            raise

    def _validate_manifest_paths(self) -> None:
        validate_project_path(self.root, MANIFEST_NAME)
        if (self.root / MANIFEST_NAME).is_symlink():
            raise ProjectPathError("Project manifest must not be a symbolic link")
        resolved_paths: dict[Path, str] = {}
        for entry in (*tuple(self.iter_scenes()), *self.manifest.notes):
            path = validate_project_text_path(self.root, entry.path)
            previous = resolved_paths.get(path)
            if previous is not None:
                raise ProjectFormatError(
                    f"Entries {previous!r} and {entry.path!r} resolve to the same file"
                )
            resolved_paths[path] = entry.path
            if path.exists() and not path.is_file():
                raise ProjectFormatError(f"Referenced path is not a regular file: {entry.path}")

    def _write_manifest(self) -> None:
        with TEXT_WRITE_LOCK:
            self._write_manifest_locked()

    def _write_manifest_locked(self) -> None:
        self.manifest.validate()
        self._validate_manifest_paths()
        destination = validate_project_path(self.root, MANIFEST_NAME)
        if destination.is_symlink():
            raise ProjectPathError("Project manifest must not be a symbolic link")
        try:
            current_digest = hashlib.sha256(read_regular_file(destination)).digest()
        except FileNotFoundError:
            current_digest = None
        except OSError as exc:
            raise ProjectError(f"Cannot check project manifest for external changes: {exc}") from exc
        if current_digest != self._manifest_digest:
            raise ProjectError(
                "The project manifest changed outside UTextEditor. Reopen the project "
                "before saving further project changes."
            )
        encoded = yaml.safe_dump(
            self.manifest.to_mapping(),
            allow_unicode=True,
            sort_keys=False,
            default_flow_style=False,
        ).encode("utf-8")
        temporary = self.root / f".{MANIFEST_NAME}.{uuid4().hex}.tmp"
        try:
            with temporary.open("xb") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
            try:
                latest_digest = hashlib.sha256(read_regular_file(destination)).digest()
            except FileNotFoundError:
                latest_digest = None
            if destination.is_symlink() or latest_digest != self._manifest_digest:
                raise ProjectError(
                    "The project manifest changed outside UTextEditor during saving. "
                    "Reopen the project before saving further project changes."
                )
            os.replace(temporary, destination)
            self._manifest_digest = hashlib.sha256(encoded).digest()
            try:
                directory_fd = os.open(self.root, os.O_RDONLY)
                try:
                    os.fsync(directory_fd)
                finally:
                    os.close(directory_fd)
            except OSError:
                pass
        except OSError as exc:
            raise ProjectError(f"Cannot atomically write project manifest: {exc}") from exc
        finally:
            temporary.unlink(missing_ok=True)


def _move_file_without_replacing(source: Path, target: Path) -> None:
    os.link(source, target, follow_symlinks=False)
    try:
        source.unlink()
    except OSError:
        target.unlink(missing_ok=True)
        raise


def _index(index: int | None, length: int) -> int:
    value = length if index is None else index
    if not isinstance(value, int) or isinstance(value, bool) or value < 0 or value > length:
        raise ProjectError(f"Index must be between 0 and {length}")
    return value


def _validate_title(title: object) -> None:
    if (
        not isinstance(title, str)
        or not title.strip()
        or "\x00" in title
        or any(ord(char) < 32 for char in title)
    ):
        raise ProjectFormatError("Title must contain visible text without control characters")


def _validate_project_text(content: object) -> None:
    if (
        not isinstance(content, str)
        or has_binary_controls(content)
        or any(ord(character) < 32 and character not in "\n\r\t" for character in content)
    ):
        raise ProjectError("Generated content must be ordinary UTF-8 text.")


def _fsync_directory(directory: Path) -> None:
    try:
        directory_fd = os.open(directory, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(directory_fd)
    except OSError:
        pass
    finally:
        os.close(directory_fd)


def _validate_translation_inputs(documents: dict, title_items: dict, translated_contents: dict[str, str], expected_contents: dict[str, str], item_titles: dict[str, str]) -> None:
    if (
        set(translated_contents) != set(documents)
        or set(expected_contents) != set(documents)
        or set(item_titles) != set(title_items)
    ):
        raise ProjectError(
            "Translation does not contain every project document and title."
        )
    if any(
        not isinstance(text, str) or has_binary_controls(text)
        for text in translated_contents.values()
    ):
        raise ProjectError("Translated project text is invalid.")
    if any(
        not isinstance(title, str) or not title.strip() or "\x00" in title
        for title in item_titles.values()
    ):
        raise ProjectError("A translated project item title is invalid.")
    if any(not isinstance(text, str) for text in expected_contents.values()):
        raise ProjectError("Translation is missing an original disk snapshot.")
