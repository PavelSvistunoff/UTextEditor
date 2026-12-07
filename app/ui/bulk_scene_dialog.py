"""Review manifest-only scene batches before dispatching any writes."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLabel, QLineEdit,
    QListWidget, QListWidgetItem,
)


class BulkSceneDialog(QDialog):
    def __init__(self, manifest, *, scene_ids=(), mode, character_id=None, parent=None):
        super().__init__(parent)
        self.mode = mode
        self.selected_ids = frozenset(scene_ids)
        self.pick_scenes = character_id is not None
        self.groups = [(chapter.id, chapter.title, chapter.scenes) for chapter in manifest.chapters]
        self.groups.append((None, self.tr("Ungrouped scenes"), manifest.ungrouped_scenes))
        self.rows = [(group, scene) for _, group, scenes in self.groups for scene in scenes
                     if self.pick_scenes or scene.id in self.selected_ids]
        self.form = QFormLayout(self)
        self.primary = QComboBox(self)
        self.secondary = QComboBox(self)
        self.review = QListWidget(self)
        self.review.setAccessibleName(self.tr("Scenes and current status"))
        self.purpose = QLineEdit(self)
        self.update_presence = QCheckBox(self.tr("Change only presence on existing associations"), self)
        self.count = QLabel(self)
        self.count.setTextFormat(Qt.TextFormat.PlainText)
        if mode == "move":
            self.setWindowTitle(self.tr("Move Selected Scenes"))
            for key, name, _ in self.groups:
                self.primary.addItem(f"{name} [{key}]" if key else name, key)
            self.form.addRow(self.tr("Destination:"), self.primary)
            self.form.addRow(self.tr("Insertion position:"), self.secondary)
        else:
            self.setWindowTitle(self.tr("Assign Character to Scenes"))
            for character in manifest.characters:
                name = character.display_name or character.full_name
                self.primary.addItem(f"{name} [{character.id}]", character.id)
            if character_id is not None:
                self.primary.setCurrentIndex(self.primary.findData(character_id))
                self.primary.setEnabled(False)
            self.secondary.addItem(self.tr("Present"), "present")
            self.secondary.addItem(self.tr("Mentioned, not present"), "mentioned")
            self.form.addRow(QLabel(self.tr("These associations are author assertions, not inferred name matches."), self))
            self.form.addRow(self.tr("Character:"), self.primary)
            self.form.addRow(self.tr("Presence:"), self.secondary)
            self.form.addRow(self.tr("Purpose for new associations:"), self.purpose)
            self.form.addRow(self.update_presence)
        self.form.addRow(self.count)
        self.form.addRow(self.review)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, self)
        self.apply_button = buttons.button(QDialogButtonBox.StandardButton.Ok)
        self.apply_button.setText(self.tr("Apply batch"))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        self.form.addRow(buttons)
        self.primary.currentIndexChanged.connect(self._refresh)
        self.review.itemChanged.connect(self._update_count)
        self._refresh()
        self.resize(750, 450)

    def scene_ids(self):
        return tuple(item.data(Qt.ItemDataRole.UserRole) for i in range(self.review.count())
                     if (item := self.review.item(i)).checkState() == Qt.CheckState.Checked)

    def _update_count(self):
        total = len(self.scene_ids())
        self.count.setText(self.tr("Scenes selected: %1").replace("%1", str(total)))
        self.apply_button.setEnabled(total > 0 and self.primary.currentIndex() >= 0)

    def _refresh(self):
        checked = self.scene_ids() if self.pick_scenes else self.selected_ids
        self.review.clear()
        if self.mode == "move":
            target = next((scenes for key, _, scenes in self.groups if key == self.primary.currentData()), ())
            self.secondary.clear()
            self.secondary.addItem(self.tr("At end"), None)
            for scene in target:
                if scene.id not in self.selected_ids:
                    self.secondary.addItem(self.tr("Before %1").replace("%1", f"{scene.title} [{scene.id}]"), scene.id)
        for group, scene in self.rows:
            label = f"{group} / {scene.title} [{scene.id}]"
            if self.mode != "move":
                existing = next((link for link in scene.character_associations
                                 if link.character_id == self.primary.currentData()), None)
                status = (self.tr("Not associated") if existing is None else
                          self.tr("Present") if existing.presence == "present" else self.tr("Mentioned, not present"))
                label += f" — {status}"
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, scene.id)
            item.setCheckState(Qt.CheckState.Checked if scene.id in checked else Qt.CheckState.Unchecked)
            if not self.pick_scenes:
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsUserCheckable)
            self.review.addItem(item)
        self._update_count()
