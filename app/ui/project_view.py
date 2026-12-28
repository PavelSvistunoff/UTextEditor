"""Accessible project navigation tree with manuscript word-count summaries."""

from PySide6.QtCore import QItemSelectionModel, Qt, Signal
from PySide6.QtGui import QContextMenuEvent
from PySide6.QtWidgets import QAbstractItemView, QMenu, QTreeWidget, QTreeWidgetItem, QTreeWidgetItemIterator

from app.project import Project, WordCount


class ProjectView(QTreeWidget):
    open_requested = Signal(str, str)
    context_action_requested = Signal(str, str, str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setAccessibleName(self.tr("Project navigation"))
        self.setHeaderHidden(True)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setExpandsOnDoubleClick(True)
        self.itemActivated.connect(self._activate_item)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.DefaultContextMenu)
        self.character_filter = ""
        self._characters = ()
        self._project_root = None

    @staticmethod
    def _item_key(item: QTreeWidgetItem) -> tuple[str, str]:
        return (str(item.data(0, Qt.ItemDataRole.UserRole) or ""),
                str(item.data(0, Qt.ItemDataRole.UserRole + 1) or ""))

    def _items(self):
        iterator = QTreeWidgetItemIterator(self)
        while iterator.value() is not None:
            yield iterator.value()
            iterator += 1

    def show_project(
        self,
        project: Project,
        scene_counts: dict[str, WordCount],
        chapter_counts: dict[str, WordCount],
        project_count: WordCount,
        unavailable_ids: set[str] | None = None,
    ) -> None:
        same_project = self._project_root == project.root and self.topLevelItemCount() > 0
        old_items = list(self._items()) if same_project else []
        expanded = {self._item_key(item) for item in old_items if item.isExpanded()}
        known = {self._item_key(item) for item in old_items}
        selected = {self._item_key(item) for item in old_items if item.isSelected()}
        old_current = self.currentItem() if same_project else None
        current = self._item_key(old_current) if old_current else None
        old_parent = self._item_key(old_current.parent()) if old_current and old_current.parent() else None
        scroll = self.verticalScrollBar().value()
        self.clear()
        self._project_root = project.root
        self._characters = tuple(project.manifest.characters)
        unavailable_ids = unavailable_ids or set()
        root = QTreeWidgetItem([self._count_label(project.manifest.title, project_count)])
        root.setData(0, Qt.ItemDataRole.UserRole, "project")
        self.addTopLevelItem(root)

        self._render_chapters(root, project, scene_counts, chapter_counts, unavailable_ids)
        self._render_notes(root, project, unavailable_ids)
        self._render_characters(root, project)
        moved_current = None
        if same_project:
            for item in self._items():
                key = self._item_key(item)
                item.setExpanded(key in expanded or key not in known)
                if key == current:
                    self.setCurrentItem(item, 0, QItemSelectionModel.SelectionFlag.NoUpdate)
                    if item.parent() and self._item_key(item.parent()) != old_parent:
                        moved_current = item
                item.setSelected(key in selected)
            for item in self.selectedItems():
                ancestor = item.parent()
                while ancestor is not None:
                    ancestor.setExpanded(True)
                    ancestor = ancestor.parent()
        else:
            self.expandAll()
        self.filter_characters(self.character_filter)
        if moved_current is not None:
            self.scrollToItem(moved_current)
        elif same_project:
            self.verticalScrollBar().setValue(scroll)

    def _render_chapters(self, root: QTreeWidgetItem, project: Project, scene_counts: dict[str, WordCount],
                         chapter_counts: dict[str, WordCount], unavailable_ids: set[str]) -> None:
        for chapter in project.manifest.chapters:
            chapter_count = chapter_counts[chapter.id]
            chapter_item = QTreeWidgetItem([self._count_label(chapter.title, chapter_count)])
            chapter_item.setData(0, Qt.ItemDataRole.UserRole, "chapter")
            chapter_item.setData(0, Qt.ItemDataRole.UserRole + 1, chapter.id)
            root.addChild(chapter_item)
            for scene in chapter.scenes:
                self._add_scene(chapter_item, scene.id, scene.title, scene_counts[scene.id], scene.id in unavailable_ids)

        if project.manifest.ungrouped_scenes:
            ungrouped = QTreeWidgetItem([self.tr("Ungrouped scenes")])
            ungrouped.setData(0, Qt.ItemDataRole.UserRole, "group")
            ungrouped.setData(0, Qt.ItemDataRole.UserRole + 1, "ungrouped")
            root.addChild(ungrouped)
            for scene in project.manifest.ungrouped_scenes:
                self._add_scene(ungrouped, scene.id, scene.title, scene_counts[scene.id], scene.id in unavailable_ids)

    def _render_notes(self, root: QTreeWidgetItem, project: Project, unavailable_ids: set[str]) -> None:
        notes = QTreeWidgetItem([self.tr("Reference notes")])
        notes.setData(0, Qt.ItemDataRole.UserRole, "group")
        notes.setData(0, Qt.ItemDataRole.UserRole + 1, "notes")
        root.addChild(notes)
        titles = {
            scene.id: scene.title for scene in project.iter_scenes()
        }
        titles.update({note.id: note.title for note in project.manifest.notes})
        for note in project.manifest.notes:
            prefix = self.tr("Unavailable — ") if note.id in unavailable_ids else ""
            item = QTreeWidgetItem([f"{prefix}{note.title} ({note.type})"])
            item.setData(0, Qt.ItemDataRole.UserRole, "note")
            item.setData(0, Qt.ItemDataRole.UserRole + 1, note.id)
            linked = [
                f"→ {titles.get(link.target_id, self.tr('Missing target %1').replace('%1', link.target_id))}"
                for link in project.links_from(note.id)
            ]
            linked.extend(
                f"← {titles.get(link.source_id, self.tr('Missing source %1').replace('%1', link.source_id))}"
                for link in project.links_to(note.id)
            )
            if linked:
                item.setToolTip(0, self.tr("Links:") + "\n" + "\n".join(linked))
            notes.addChild(item)
    def _render_characters(self, root: QTreeWidgetItem, project: Project) -> None:
        characters = QTreeWidgetItem([self.tr("Characters (%1)").replace("%1", str(len(project.manifest.characters)))])
        characters.setData(0, Qt.ItemDataRole.UserRole, "group")
        characters.setData(0, Qt.ItemDataRole.UserRole + 1, "characters")
        root.addChild(characters)
        for character in project.manifest.characters:
            item = QTreeWidgetItem([character.display_name or character.full_name])
            item.setData(0, Qt.ItemDataRole.UserRole, "character")
            item.setData(0, Qt.ItemDataRole.UserRole + 1, character.id)
            item.setToolTip(0, self.tr("%1 — %2").replace("%1", character.role).replace("%2", character.primary_motivation).strip(" —"))
            characters.addChild(item)

    def filter_characters(self, query: str) -> None:
        """Filter the character section by identity and descriptive metadata."""
        self.character_filter = query.casefold().strip()
        root = self.topLevelItem(0)
        if root is None:
            return
        for index in range(root.childCount()):
            group = root.child(index)
            if group.data(0, Qt.ItemDataRole.UserRole + 1) == "characters":
                for child_index in range(group.childCount()):
                    item = group.child(child_index)
                    character = next((c for c in self._characters if c.id == item.data(0, Qt.ItemDataRole.UserRole + 1)), None)
                    searchable = " ".join((character.full_name, character.display_name, character.role, character.description, character.primary_motivation, *character.aliases)) if character else item.text(0)
                    item.setHidden(bool(self.character_filter) and self.character_filter not in searchable.casefold())
                group.setHidden(bool(self.character_filter) and not any(not group.child(i).isHidden() for i in range(group.childCount())))
                break

    def reveal_item(self, kind: str, identifier: str) -> bool:
        """Select a stable project item, opening only its ancestor branches."""
        item = next((item for item in self._items() if self._item_key(item) == (kind, identifier)), None)
        if item is None or item.isHidden():
            return False
        ancestor = item.parent()
        while ancestor is not None:
            ancestor.setExpanded(True)
            ancestor = ancestor.parent()
        self.clearSelection()
        self.setCurrentItem(item)
        self.scrollToItem(item)
        self.setFocus()
        return True

    def _count_label(self, title: str, count: WordCount) -> str:
        if count.complete:
            word_count = self.tr("%n words", None, count.count)
        else:
            word_count = self.tr("At least %n words", None, count.count)
        return f"{title} — {word_count}"

    def _add_scene(
        self, parent: QTreeWidgetItem, scene_id: str, title: str, count: WordCount, unavailable: bool
    ) -> None:
        prefix = self.tr("Unavailable — ") if unavailable else ""
        item = QTreeWidgetItem([prefix + self._count_label(title, count)])
        item.setData(0, Qt.ItemDataRole.UserRole, "scene")
        item.setData(0, Qt.ItemDataRole.UserRole + 1, scene_id)
        parent.addChild(item)

    def _activate_item(self, item: QTreeWidgetItem, _column: int) -> None:
        kind = item.data(0, Qt.ItemDataRole.UserRole)
        identifier = item.data(0, Qt.ItemDataRole.UserRole + 1)
        if kind in {"scene", "note", "character"} and isinstance(identifier, str):
            self.open_requested.emit(kind, identifier)

    def contextMenuEvent(self, event) -> None:
        item = (self.currentItem() if event.reason() == QContextMenuEvent.Reason.Keyboard
                else self.itemAt(event.pos()))
        if item is not None and not item.isSelected():
            self.clearSelection()
            self.setCurrentItem(item)

        kind = item.data(0, Qt.ItemDataRole.UserRole) if item is not None else None
        identifier = (
            item.data(0, Qt.ItemDataRole.UserRole + 1)
            if item is not None
            else ""
        )
        menu = QMenu(self)
        selected_keys = [self._item_key(row) for row in self.selectedItems()]
        actions = self.context_actions(str(kind or ""), len(selected_keys))
        for index, (label, action_id) in enumerate(actions):
            if index == 4:
                menu.addSeparator()
            self._add_context_action(menu, self._translate_context_action(label), action_id)
        selected = menu.exec(event.globalPos())
        if selected is not None:
            self.context_action_requested.emit(
                str(selected.data()), str(kind or ""), str(identifier or "")
            )

    @staticmethod
    def context_actions(kind: str, selected_count: int = 1) -> tuple[tuple[str, str], ...]:
        if selected_count > 1:
            return (("Move Selected Scenes…", "move_selected_scenes"),
                    ("Assign Character to Selected Scenes…", "assign_selected_scenes"))
        actions = [
            ("New Chapter", "new_chapter"),
            ("New Scene", "new_scene"),
            ("New Reference Note", "new_note"),
            ("New Character…", "new_character"),
        ]
        if kind == "character":
            actions.extend((
                ("Open", "open"),
                ("Open Associated Scene…", "open_associated_scene"),
                ("Assign to Scenes…", "assign_character_to_scenes"),
                ("Find Scenes Mentioning Character…", "find_character_scenes"),
                ("Import Character Profile…", "import_character"),
                ("Export Character Profile…", "export_character"),
                ("Add Relationship…", "add_relationship"),
                ("Manage Relationships…", "manage_relationships"),
                ("Duplicate", "duplicate"),
                ("Remove", "remove"),
            ))
        elif kind in {"scene", "note"}:
            actions.extend(
                (("Open", "open"), ("Rename", "rename"), ("Duplicate", "duplicate"))
            )
            if kind == "scene":
                actions.extend(
                    (
                        ("Move Up", "move_up"),
                        ("Move Down", "move_down"),
                        ("Move to Chapter…", "move_to_chapter"),
                        ("Move Selected Scenes…", "move_selected_scenes"),
                        ("Assign Character to Selected Scenes…", "assign_selected_scenes"),
                        ("Generate Selected Scene…", "generate_scene"),
                        ("Regenerate Selected Scene…", "regenerate_scene"),
                        ("Summarize Scene…", "summarize"),
                        ("Associate Characters…", "associate_character"),
                        ("Open Linked Item…", "open_linked"),
                    )
                )
            else:
                actions.extend(
                    (
                        ("Link Note…", "link_note"),
                        ("Unlink Note…", "unlink_note"),
                        ("Open Linked Item…", "open_linked"),
                        (
                            "Check Continuity with Selected Scene…",
                            "continuity",
                        ),
                    )
                )
            actions.append(("Remove", "remove"))
        elif kind == "chapter":
            actions.extend(
                (
                    ("Rename", "rename"),
                    ("Move Up", "move_up"),
                    ("Move Down", "move_down"),
                    ("Remove", "remove"),
                )
            )
        actions.append(("Import Scene…", "import_scene"))
        return tuple(actions)

    def _translate_context_action(self, label: str) -> str:
        labels = {
            "New Chapter": self.tr("New Chapter"),
            "New Scene": self.tr("New Scene"),
            "New Reference Note": self.tr("New Reference Note"),
            "New Character…": self.tr("New Character…"),
            "Open": self.tr("Open"),
            "Find Scenes Mentioning Character…": self.tr("Find Scenes Mentioning Character…"),
            "Open Associated Scene…": self.tr("Open Associated Scene…"),
            "Import Character Profile…": self.tr("Import Character Profile…"),
            "Export Character Profile…": self.tr("Export Character Profile…"),
            "Add Relationship…": self.tr("Add Relationship…"),
            "Manage Relationships…": self.tr("Manage Relationships…"),
            "Duplicate": self.tr("Duplicate"),
            "Remove": self.tr("Remove"),
            "Rename": self.tr("Rename"),
            "Move Up": self.tr("Move Up"),
            "Move Down": self.tr("Move Down"),
            "Move to Chapter…": self.tr("Move to Chapter…"),
            "Move Selected Scenes…": self.tr("Move Selected Scenes…"),
            "Assign Character to Selected Scenes…": self.tr("Assign Character to Selected Scenes…"),
            "Assign to Scenes…": self.tr("Assign to Scenes…"),
            "Generate Selected Scene…": self.tr("Generate Selected Scene…"),
            "Regenerate Selected Scene…": self.tr("Regenerate Selected Scene…"),
            "Summarize Scene…": self.tr("Summarize Scene…"),
            "Associate Characters…": self.tr("Associate Characters…"),
            "Link Note…": self.tr("Link Note…"),
            "Unlink Note…": self.tr("Unlink Note…"),
            "Open Linked Item…": self.tr("Open Linked Item…"),
            "Check Continuity with Selected Scene…": self.tr("Check Continuity with Selected Scene…"),
            "Import Scene…": self.tr("Import Scene…"),
        }
        return labels.get(label, label)

    @staticmethod
    def _add_context_action(menu: QMenu, label: str, action_id: str) -> None:
        action = menu.addAction(label)
        action.setData(action_id)
