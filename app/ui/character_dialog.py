"""Small structured editor for first-class project characters."""

from copy import deepcopy
from uuid import uuid4

from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QFormLayout, QLineEdit, QPlainTextEdit,
    QTabWidget, QVBoxLayout, QWidget,
    QMessageBox, QListWidget, QListWidgetItem, QPushButton, QHBoxLayout, QInputDialog,
    QFileDialog, QLabel, QScrollArea, QCheckBox,
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap

from app.project.character_development import format_arc_fields, parse_arc_fields
from app.project.model import (
    CHARACTER_GOAL_STATES, CHARACTER_KNOWLEDGE_KINDS, ProjectError,
    Character, CharacterGoal, CharacterKnowledge, CharacterRelationship,
)
from .character_relationship_dialog import CharacterRelationshipDialog


class CharacterDialog(QDialog):
    """Edit an author's character profile with explicit Save/Cancel controls."""
    fill_requested = Signal()
    development_requested = Signal()
    portrait_requested = Signal(str)
    scene_requested = Signal()

    def __init__(
        self,
        character: Character,
        timeline: list[str] | None = None,
        parent=None,
        *,
        project_characters: list[Character] | None = None,
        project_relationships: list[CharacterRelationship] | None = None,
        save_guard=None,
    ):
        super().__init__(parent)
        self.setWindowTitle(self.tr("Character Profile"))
        self.setMinimumSize(360, 360)
        self.character = deepcopy(character)
        self.save_guard = save_guard
        self.portrait_revision = 0
        tabs = QTabWidget(self)
        identity = QWidget(tabs)
        identity_form = QFormLayout(identity)
        self.full_name = QLineEdit(character.full_name)
        self.display_name = QLineEdit(character.display_name)
        self.aliases = QPlainTextEdit("\n".join(character.aliases))
        self.role = QLineEdit(character.role)
        self.description = QPlainTextEdit(character.description)
        self.portrait_label = QLabel(self.tr("No portrait") if not character.portrait else self.tr("Loading portrait…"))
        self.portrait_label.setAccessibleName(self.tr("Character portrait"))
        self.portrait_label.setMinimumHeight(110)
        portrait_controls = QWidget(identity)
        portrait_layout = QHBoxLayout(portrait_controls)
        portrait_layout.setContentsMargins(0, 0, 0, 0)
        self.portrait_button = QPushButton(self.tr("Choose Portrait…"))
        self.remove_portrait_button = QPushButton(self.tr("Remove Portrait"))
        self.portrait_button.clicked.connect(self._choose_portrait)
        self.remove_portrait_button.clicked.connect(self._remove_portrait)
        portrait_layout.addWidget(self.portrait_button)
        portrait_layout.addWidget(self.remove_portrait_button)
        identity_form.addRow(self.tr("Full name"), self.full_name)
        identity_form.addRow(self.tr("Display name"), self.display_name)
        identity_form.addRow(self.tr("Aliases (one per line)"), self.aliases)
        identity_form.addRow(self.tr("Role"), self.role)
        identity_form.addRow(self.tr("Description"), self.description)
        tabs.addTab(identity, self.tr("Identity"))
        portrait_page = QWidget(tabs)
        portrait_page_layout = QVBoxLayout(portrait_page)
        portrait_page_layout.addWidget(self.portrait_label)
        portrait_page_layout.addWidget(portrait_controls)
        portrait_page_layout.addStretch()
        tabs.addTab(portrait_page, self.tr("Portrait"))

        story = QWidget(tabs)
        story_form = QFormLayout(story)
        self.motivation = QPlainTextEdit(character.primary_motivation)
        self.goals = QPlainTextEdit("\n".join(f"{g.description} | {g.status} | {g.priority} | {g.notes}".rstrip(" | ") for g in character.goals))
        self.goals.setToolTip(self.tr("One goal per line: description | active/completed/abandoned/blocked | priority 1–5 | notes"))
        self.traits = QPlainTextEdit("\n".join(character.personality.get("traits", [])))
        self.knowledge = QPlainTextEdit("\n".join(f"{k.kind}: {k.statement}" for k in character.knowledge))
        self.arc = QPlainTextEdit(format_arc_fields(character.arc))
        story_form.addRow(self.tr("Primary motivation"), self.motivation)
        story_form.addRow(self.tr("Goals (one per line)"), self.goals)
        story_form.addRow(self.tr("Personality traits"), self.traits)
        story_form.addRow(self.tr("Knowledge and secrets (kind: statement)"), self.knowledge)
        story_form.addRow(self.tr("Arc notes (field: value)"), self.arc)
        self.secondary = QPlainTextEdit("\n".join(character.secondary_motivations))
        self.desires = QPlainTextEdit("\n".join(character.desires))
        self.needs = QPlainTextEdit("\n".join(character.needs))
        self.obstacles = QPlainTextEdit("\n".join(character.obstacles))
        self.accepted_risks = QPlainTextEdit("\n".join(character.accepted_risks))
        self.refusals = QPlainTextEdit("\n".join(character.refusals))
        self.conflicts = QPlainTextEdit("\n".join(character.internal_conflicts))
        story_form.addRow(self.tr("Secondary motivations"), self.secondary)
        story_form.addRow(self.tr("Desires"), self.desires)
        story_form.addRow(self.tr("Needs"), self.needs)
        story_form.addRow(self.tr("Obstacles"), self.obstacles)
        story_form.addRow(self.tr("Risks they accept"), self.accepted_risks)
        story_form.addRow(self.tr("Things they refuse to do"), self.refusals)
        story_form.addRow(self.tr("Internal conflicts"), self.conflicts)
        story_scroll = QScrollArea(tabs)
        story_scroll.setWidgetResizable(True)
        story_scroll.setWidget(story)
        tabs.addTab(story_scroll, self.tr("Story"))

        context = QWidget(tabs)
        context_form = QFormLayout(context)
        self.background_fields = {}
        labels = {
            "Age": self.tr("Age"), "Occupation": self.tr("Occupation"),
            "Origin and culture": self.tr("Origin and culture"),
            "Appearance": self.tr("Appearance"), "Formative history": self.tr("Formative history"),
            "Status and affiliations": self.tr("Status and affiliations"),
            "Strengths": self.tr("Strengths"), "Weaknesses": self.tr("Weaknesses"),
            "Fears": self.tr("Fears"), "Values and beliefs": self.tr("Values and beliefs"),
            "Habits": self.tr("Habits"), "Emotional triggers": self.tr("Emotional triggers"),
            "Contradictions": self.tr("Contradictions"), "Speech patterns": self.tr("Speech patterns"),
            "Attitudes": self.tr("Attitudes"),
        }
        for field, label in (("age", "Age"), ("occupation", "Occupation"), ("origin", "Origin and culture"), ("appearance", "Appearance"), ("history", "Formative history"), ("social_status", "Status and affiliations")):
            widget = QPlainTextEdit(character.background.get(field, ""))
            self.background_fields[field] = widget
            context_form.addRow(labels[label], widget)
        self.personality_fields = {}
        for field, label in (("strengths", "Strengths"), ("weaknesses", "Weaknesses"), ("fears", "Fears"), ("values", "Values and beliefs"), ("habits", "Habits"), ("emotional_triggers", "Emotional triggers"), ("contradictions", "Contradictions"), ("speech_patterns", "Speech patterns"), ("attitudes", "Attitudes")):
            widget = QPlainTextEdit("\n".join(character.personality.get(field, [])))
            self.personality_fields[field] = widget
            context_form.addRow(labels[label], widget)
        context_scroll = QScrollArea(tabs)
        context_scroll.setWidgetResizable(True)
        context_scroll.setWidget(context)
        tabs.addTab(context_scroll, self.tr("Background and personality"))

        self.project_characters = {item.id: deepcopy(item) for item in (project_characters or [])}
        self.relationships = deepcopy(project_relationships or [])
        relation_page = QWidget(tabs)
        relation_layout = QVBoxLayout(relation_page)
        self.relationship_list = QListWidget(relation_page)
        self.relationship_list.setAccessibleName(self.tr("Relationships"))
        relation_layout.addWidget(self.relationship_list)
        controls = QHBoxLayout()
        self.add_relationship_button = QPushButton(self.tr("Add Relationship…"))
        self.edit_relationship_button = QPushButton(self.tr("Edit Relationship…"))
        self.remove_relationship_button = QPushButton(self.tr("Remove Relationship"))
        for button in (self.add_relationship_button, self.edit_relationship_button, self.remove_relationship_button):
            controls.addWidget(button)
        relation_layout.addLayout(controls)
        self.add_relationship_button.clicked.connect(self._add_relationship)
        self.edit_relationship_button.clicked.connect(self._edit_relationship)
        self.remove_relationship_button.clicked.connect(self._remove_relationship)
        self.relationship_list.itemDoubleClicked.connect(lambda _: self._edit_relationship())
        self.relationship_list.currentRowChanged.connect(self._update_relationship_buttons)
        self._refresh_relationships()
        tabs.addTab(relation_page, self.tr("Relationships"))
        timeline_page = QPlainTextEdit("\n".join(timeline or ()))
        timeline_page.setReadOnly(True)
        tabs.addTab(timeline_page, self.tr("Scene development"))
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        buttons.button(QDialogButtonBox.StandardButton.Save).setText(self.tr("Save"))
        self.save_button = buttons.button(QDialogButtonBox.StandardButton.Save)
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(self.tr("Cancel"))
        layout = QVBoxLayout(self)
        layout.addWidget(tabs)
        self.retrieval = QCheckBox(self.tr("Review retrieved context for character AI"), self)
        layout.addWidget(self.retrieval)
        self.ai_button = QPushButton(self.tr("Fill Empty Fields with AI…"), self)
        self.ai_button.clicked.connect(self.fill_requested.emit)
        layout.addWidget(self.ai_button)
        self.development_button = QPushButton(self.tr("Suggest Scene Development with AI…"), self)
        self.development_button.clicked.connect(self.development_requested.emit)
        layout.addWidget(self.development_button)
        self.scene_button = QPushButton(self.tr("Open Associated Scene…"), self)
        self.scene_button.clicked.connect(self.scene_requested.emit)
        layout.addWidget(self.scene_button)
        layout.addWidget(buttons)
        for widget in self._profile_widgets().values():
            if isinstance(widget, QPlainTextEdit):
                widget.setTabChangesFocus(True)
        self._original_character = deepcopy(character)
        self._initial_fields = self.profile_fields()

    def profile_fields(self) -> dict[str, str]:
        return {key: (widget.text() if isinstance(widget, QLineEdit) else widget.toPlainText())
                for key, widget in self._profile_widgets().items()}

    def _choose_portrait(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, self.tr("Choose portrait"), "", self.tr("Images (*.png *.jpg *.jpeg)"))
        if path:
            self.portrait_revision += 1
            self.portrait_requested.emit(path)

    def _remove_portrait(self) -> None:
        self.portrait_revision += 1
        self.character.portrait = ""
        self.portrait_label.clear()
        self.portrait_label.setText(self.tr("No portrait"))

    def show_portrait(self, image) -> None:
        self.portrait_label.setPixmap(QPixmap.fromImage(image).scaled(160, 110, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

    def _profile_widgets(self) -> dict:
        return {
            "full_name": self.full_name, "display_name": self.display_name, "aliases": self.aliases,
            "role": self.role, "description": self.description, "primary_motivation": self.motivation,
            "goals": self.goals, "traits": self.traits, "knowledge": self.knowledge, "arc": self.arc,
            "secondary_motivations": self.secondary, "desires": self.desires, "needs": self.needs,
            "obstacles": self.obstacles, "accepted_risks": self.accepted_risks, "refusals": self.refusals,
            "internal_conflicts": self.conflicts,
            **{f"background_{key}": widget for key, widget in self.background_fields.items()},
            **{f"personality_{key}": widget for key, widget in self.personality_fields.items()},
        }

    def apply_profile_suggestions(self, suggestions: dict[str, str]) -> None:
        for key, value in suggestions.items():
            widget = self._profile_widgets()[key]
            if isinstance(widget, QLineEdit):
                if not widget.text().strip():
                    widget.setText(value)
            elif not widget.toPlainText().strip():
                widget.setPlainText(value)

    def apply_development_proposals(self, proposals) -> None:
        replacements = {proposal.field: proposal.value for proposal in proposals}
        if not replacements:
            return
        try:
            arc = parse_arc_fields(self.arc.toPlainText())
        except ProjectError:
            QMessageBox.warning(self, self.tr("Invalid arc note"),
                                self.tr("Use a supported arc field followed by ': ' and a value."))
            return
        arc.update(replacements)
        self.arc.setPlainText(format_arc_fields(arc))

    def _refresh_relationships(self) -> None:
        self.relationship_list.clear()
        for relation in self.relationships:
            other_id = relation.target_id if relation.source_id == self.character.id else relation.source_id
            other = self.project_characters.get(other_id)
            name = (other.display_name or other.full_name) if other else other_id
            arrow = "→" if relation.source_id == self.character.id else "←"
            item = QListWidgetItem(f"{arrow} {name}: {relation.relationship_type} — {relation.description}")
            item.setData(Qt.ItemDataRole.UserRole, relation.id)
            self.relationship_list.addItem(item)
        self._update_relationship_buttons()

    def _update_relationship_buttons(self, *_args) -> None:
        selected = self.relationship_list.currentItem() is not None
        self.add_relationship_button.setEnabled(any(key != self.character.id for key in self.project_characters))
        self.edit_relationship_button.setEnabled(selected)
        self.remove_relationship_button.setEnabled(selected)

    def _selected_relationship(self):
        item = self.relationship_list.currentItem()
        return next((relation for relation in self.relationships if item and relation.id == item.data(Qt.ItemDataRole.UserRole)), None)

    def _add_relationship(self) -> None:
        choices = {f"{c.display_name or c.full_name} — {c.role} [{c.id}]": c for c in self.project_characters.values() if c.id != self.character.id}
        if not choices:
            return
        label, accepted = QInputDialog.getItem(self, self.tr("Character relationship"), self.tr("Related character:"), list(choices), 0, False)
        if not accepted or label not in choices:
            return
        dialog = CharacterRelationshipDialog(CharacterRelationship(str(uuid4()), self.character.id, choices[label].id), self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.relationships.append(dialog.relationship)
            self._refresh_relationships()

    def _edit_relationship(self) -> None:
        relation = self._selected_relationship()
        if relation is None:
            return
        dialog = CharacterRelationshipDialog(relation, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.relationships[self.relationships.index(relation)] = dialog.relationship
            self._refresh_relationships()

    def _remove_relationship(self) -> None:
        relation = self._selected_relationship()
        if relation is not None and QMessageBox.question(self, self.tr("Remove relationship"), self.tr("Remove this directed relationship?")) == QMessageBox.StandardButton.Yes:
            self.relationships.remove(relation)
            self._refresh_relationships()

    def _accept(self) -> None:
        if self.save_guard is not None and not self.save_guard():
            return
        name = self.full_name.text().strip()
        if not name:
            self.full_name.setFocus()
            return
        self.character.full_name = name
        self.character.display_name = self.display_name.text().strip()
        self.character.aliases = _lines(self.aliases.toPlainText())
        self.character.role = self.role.text().strip() or "supporting character"
        self.character.description = self.description.toPlainText().strip()
        self.character.primary_motivation = self.motivation.toPlainText().strip()
        self.character.secondary_motivations = _lines(self.secondary.toPlainText())
        self.character.desires = _lines(self.desires.toPlainText())
        self.character.needs = _lines(self.needs.toPlainText())
        self.character.obstacles = _lines(self.obstacles.toPlainText())
        self.character.accepted_risks = _lines(self.accepted_risks.toPlainText())
        self.character.refusals = _lines(self.refusals.toPlainText())
        self.character.internal_conflicts = _lines(self.conflicts.toPlainText())
        self.character.background = {key: widget.toPlainText().strip() for key, widget in self.background_fields.items() if widget.toPlainText().strip()}
        self.character.personality = {
            key: values
            for key, widget in self.personality_fields.items()
            if (values := _lines(widget.toPlainText()))
        }
        self.character.goals = []
        for line in self._changed_lines("goals", self.goals):
            parts = [part.strip() for part in line.split("|", 3)]
            status = parts[1] if len(parts) > 1 and parts[1] else "active"
            try:
                priority = int(parts[2]) if len(parts) > 2 and parts[2] else 3
            except ValueError:
                priority = 0
            if status not in CHARACTER_GOAL_STATES or not 1 <= priority <= 5:
                QMessageBox.warning(self, self.tr("Invalid goal"), self.tr("Use a supported goal status and a priority from 1 to 5."))
                self.goals.setFocus()
                return
            notes = parts[3] if len(parts) > 3 else ""
            self.character.goals.append(CharacterGoal(parts[0], status, priority, notes))
        self.character.personality["traits"] = _lines(self.traits.toPlainText())
        self.character.knowledge = []
        for line in self._changed_lines("knowledge", self.knowledge):
            kind, separator, statement = line.partition(":")
            if not separator or kind.strip() not in CHARACTER_KNOWLEDGE_KINDS or not statement.strip():
                QMessageBox.warning(self, self.tr("Invalid knowledge entry"), self.tr("Use a supported category followed by ': ' and a statement."))
                self.knowledge.setFocus()
                return
            self.character.knowledge.append(CharacterKnowledge(kind.strip(), statement.strip()))
        if self.arc.toPlainText() != self._initial_fields["arc"]:
            try:
                self.character.arc = parse_arc_fields(self.arc.toPlainText())
            except ProjectError:
                QMessageBox.warning(self, self.tr("Invalid arc note"),
                                    self.tr("Use a supported arc field followed by ': ' and a value."))
                self.arc.setFocus()
                return
        self._preserve_unchanged_fields()
        self.accept()

    def _changed_lines(self, key: str, widget: QPlainTextEdit) -> list[str]:
        text = widget.toPlainText()
        return _lines(text) if text != self._initial_fields[key] else []

    def _preserve_unchanged_fields(self) -> None:
        """Do not normalize or reparse captured values the author did not edit."""
        for key, text in self.profile_fields().items():
            if text != self._initial_fields[key]:
                continue
            if key == "traits" or key.startswith(("background_", "personality_")):
                group, field = ("personality", "traits") if key == "traits" else key.split("_", 1)
                captured = getattr(self._original_character, group)
                target = getattr(self.character, group)
                if field in captured:
                    target[field] = deepcopy(captured[field])
                else:
                    target.pop(field, None)
            else:
                setattr(self.character, key, deepcopy(getattr(self._original_character, key)))


def _lines(value: str) -> list[str]:
    return [line.strip() for line in value.splitlines() if line.strip()]
