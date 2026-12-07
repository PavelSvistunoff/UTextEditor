"""Editable story brief form used before generating a project outline."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QDialog,
    QCheckBox,
    QDialogButtonBox,
    QLabel,
    QPushButton,
    QPlainTextEdit,
    QVBoxLayout,
)


from app.ai.writing_language import PROJECT_BRIEF_TEMPLATE, resolve_writing_language

class ProjectBriefDialog(QDialog):
    suggest_requested = Signal(str)
    autopilot_requested = Signal(str)

    def __init__(self, parent=None, *, writing_language="Auto", interface_language="en") -> None:
        super().__init__(parent)
        self.autopilot_applied = False
        self.structured_setup = False
        self.setWindowTitle(self.tr("Set up writing project"))
        self.resize(680, 650)

        instructions = QLabel(
            self.tr("Edit this template with the details you know. Leave anything undecided as a prompt, or use Suggest to ask the configured AI to propose ideas for gaps. Review suggestions before continuing."),
            self,
        )
        instructions.setWordWrap(True)
        self.editor = QPlainTextEdit(self)
        self.editor.setPlainText(PROJECT_BRIEF_TEMPLATE)
        self.language_label = QLabel(self)
        self.editor.textChanged.connect(lambda: self.language_label.setText(
            self.language_caption(resolve_writing_language(writing_language, self.brief(), interface_language))))
        self.language_label.setText(self.language_caption(
            resolve_writing_language(writing_language, self.brief(), interface_language)))
        self.status = QLabel(self)
        self.status.setWordWrap(True)
        self.retrieval = QCheckBox(self.tr("Review retrieved project context for planning and Auto-pilot"), self)
        self.retrieval.setChecked(False)

        self.suggest_button = QPushButton(self.tr("Suggest"), self)
        self.suggest_button.clicked.connect(
            lambda: self.suggest_requested.emit(self.editor.toPlainText())
        )
        self.autopilot_button = QPushButton(self.tr("Auto-pilot: refine plan and write"), self)
        self.autopilot_button.clicked.connect(
            lambda: self.autopilot_requested.emit(self.editor.toPlainText())
        )
        self.buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            self,
        )
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText(self.tr("Continue to outline"))
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(self.tr("Cancel"))
        self.cancel_button = self.buttons.button(QDialogButtonBox.StandardButton.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(instructions)
        layout.addWidget(self.editor)
        layout.addWidget(self.language_label)
        layout.addWidget(self.retrieval)
        layout.addWidget(self.status)
        layout.addWidget(self.suggest_button)
        layout.addWidget(self.autopilot_button)
        layout.addWidget(self.buttons)

    @staticmethod
    def language_caption(language: str) -> str:
        display = ProjectBriefDialog.tr("Ukrainian") if language == "Ukrainian" else ProjectBriefDialog.tr("English")
        return ProjectBriefDialog.tr("Writing language: %1").replace("%1", display)

    def brief(self) -> str:
        return self.editor.toPlainText()

    def set_suggesting(self, suggesting: bool, message: str = "") -> None:
        self.retrieval.setEnabled(not suggesting)
        self.suggest_button.setEnabled(not suggesting)
        self.autopilot_button.setEnabled(not suggesting)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(not suggesting)
        self.status.setText(
            message or (self.tr("Asking the model for suggestions…") if suggesting else "")
        )

    def set_autopilot_running(self, running: bool, message: str = "") -> None:
        self.retrieval.setEnabled(not running)
        self.cancel_button.setEnabled(True)
        self.editor.setEnabled(not running)
        self.suggest_button.setEnabled(not running)
        self.autopilot_button.setEnabled(not running)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(not running)
        self.status.setText(
            message
            or (
                self.tr("Auto-pilot is refining the plan and drafting new scenes. Cancel leaves project files unchanged…")
                if running
                else ""
            )
        )

    def set_applying(self, message: str) -> None:
        self.set_autopilot_running(True, message)
        self.cancel_button.setEnabled(False)

    def apply_suggestion(self, text: str) -> None:
        self.editor.setPlainText(text)
        self.set_suggesting(
            False,
            self.tr("Suggestions added to the template. Review and edit them before continuing."),
        )
