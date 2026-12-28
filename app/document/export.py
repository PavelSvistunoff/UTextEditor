"""Deterministic, non-destructive plain-text and Markdown manuscript export."""

from dataclasses import dataclass
import os
from pathlib import Path
import stat
from typing import Mapping, Sequence

from .encoding import normalize_line_endings
from .snapshot_write import create_file_stage


@dataclass(frozen=True)
class ExportScene:
    scene_id: str
    title: str


@dataclass(frozen=True)
class ExportChapter:
    title: str
    scenes: tuple[ExportScene, ...]


class ExportSourceError(ValueError):
    """The destination identifies a source belonging to the project."""


def ensure_destination_not_source(destination: str | Path, sources: Sequence[Path]) -> None:
    """Reject a destination naming a source path or an existing hard link to one."""
    target = Path(destination)
    resolved_target = target.resolve()
    for source in sources:
        if resolved_target == source.resolve():
            raise ExportSourceError("Export destination is a project source file.")
        try:
            same_file = target.samefile(source)
        except FileNotFoundError:
            same_file = False
        if same_file:
            raise ExportSourceError("Export destination is a project source file.")


def render_manuscript(
    chapters: Sequence[ExportChapter],
    ungrouped_scenes: Sequence[ExportScene],
    scene_texts: Mapping[str, str],
    *,
    format: str = "markdown",
    selected_scene_ids: set[str] | None = None,
    include_chapter_headings: bool = True,
    include_scene_headings: bool = True,
    separator: str = "\n\n",
) -> str:
    """Render one captured manuscript state; notes are never included implicitly."""
    if format not in {"markdown", "text"}:
        raise ValueError("Export format must be 'markdown' or 'text'.")
    if not isinstance(separator, str):
        raise TypeError("Export separator must be text.")
    _validate_export_selection(chapters, ungrouped_scenes, selected_scene_ids)
    if format == "markdown":
        chapter_prefix, scene_prefix = "# ", "## "
    else:
        chapter_prefix = scene_prefix = ""

    blocks: list[str] = []
    for chapter in chapters:
        selected = [
            scene for scene in chapter.scenes
            if selected_scene_ids is None or scene.scene_id in selected_scene_ids
        ]
        if not selected and not (include_chapter_headings and not chapter.scenes):
            continue
        if include_chapter_headings:
            blocks.append(f"{chapter_prefix}{chapter.title}")
        for scene in selected:
            _append_scene_block(blocks, scene, scene_texts, scene_prefix, include_scene_headings)

    for scene in ungrouped_scenes:
        if selected_scene_ids is None or scene.scene_id in selected_scene_ids:
            _append_scene_block(blocks, scene, scene_texts, scene_prefix, include_scene_headings)
    return separator.join(blocks)


def export_manuscript(
    destination: str | Path,
    chapters: Sequence[ExportChapter],
    ungrouped_scenes: Sequence[ExportScene],
    scene_texts: Mapping[str, str],
    *,
    format: str = "markdown",
    replace_existing: bool = False,
    selected_scene_ids: set[str] | None = None,
    include_chapter_headings: bool = True,
    include_scene_headings: bool = True,
    separator: str = "\n\n",
) -> Path:
    """Atomically write UTF-8 with LF newlines; existing files need explicit approval."""
    target = Path(destination)
    if target.exists() and not replace_existing:
        raise FileExistsError(f"Export destination already exists: {target}")
    content = render_manuscript(
        chapters,
        ungrouped_scenes,
        scene_texts,
        format=format,
        selected_scene_ids=selected_scene_ids,
        include_chapter_headings=include_chapter_headings,
        include_scene_headings=include_scene_headings,
        separator=separator,
    )
    return write_rendered_manuscript(target, content, replace_existing=replace_existing)


def write_rendered_manuscript(
    destination: str | Path, content: str, *, replace_existing: bool = False,
) -> Path:
    """Write an already captured/rendered export without reading source documents."""
    target = Path(destination)
    if target.exists() and not replace_existing:
        raise FileExistsError(f"Export destination already exists: {target}")
    content = normalize_line_endings(content)
    target.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = create_file_stage(target)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        commit_export(temporary, target, replace_existing=replace_existing)
    except BaseException:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        raise
    return target


def commit_export(temporary: Path, target: Path, *, replace_existing: bool) -> None:
    """Commit a completed export without replacing a directory or special file."""
    try:
        existing = target.stat() if replace_existing else None
    except FileNotFoundError:
        existing = None
    if existing is not None:
        if not stat.S_ISREG(existing.st_mode):
            raise OSError(f"Not a regular file: {target}")
        os.chmod(temporary, stat.S_IMODE(existing.st_mode))
        os.replace(temporary, target)
    else:
        os.link(temporary, target)
        temporary.unlink()


def _add_unique_scene(
    seen: set[str],
    scene: ExportScene,
) -> None:
    if not scene.scene_id or scene.scene_id in seen:
        raise ValueError(f"Duplicate or empty scene ID in manuscript: {scene.scene_id!r}")
    seen.add(scene.scene_id)


def _append_scene_block(
    blocks: list[str],
    scene: ExportScene,
    scene_texts: Mapping[str, str],
    scene_prefix: str,
    include_heading: bool,
) -> None:
    text = _scene_text(scene, scene_texts)
    content = f"{scene_prefix}{scene.title}\n\n{text}" if include_heading else text
    blocks.append(content)


def _scene_text(scene: ExportScene, scene_texts: Mapping[str, str]) -> str:
    if scene.scene_id not in scene_texts:
        raise ValueError(f"Text is unavailable for scene {scene.scene_id!r}.")
    text = scene_texts[scene.scene_id]
    if not isinstance(text, str):
        raise TypeError(f"Text for scene {scene.scene_id!r} must be a string.")
    return text


def _validate_export_selection(chapters: Sequence[ExportChapter], ungrouped_scenes: Sequence[ExportScene], selected_scene_ids: set[str] | None) -> None:
    seen: set[str] = set()
    for chapter in chapters:
        for scene in chapter.scenes:
            _add_unique_scene(seen, scene)
    for scene in ungrouped_scenes:
        _add_unique_scene(seen, scene)

    if selected_scene_ids is not None:
        unknown = selected_scene_ids - seen
        if unknown:
            raise ValueError(f"Selected scene IDs are not in the manuscript: {', '.join(sorted(unknown))}")
