"""Review and stage a draft or regeneration of one explicit project scene."""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import (
    QCheckBox, QDialog, QDialogButtonBox, QLabel, QMessageBox, QPlainTextEdit, QSplitter, QVBoxLayout,
)

from app.project import ProjectError
from app.project.rag_index import LexicalIndex
from app.project.rag_sources import BufferText
from app.project.scene_drafting import (
    SceneDraftRequest, capture_scene_draft, generate_scene_draft, preserve_scene_original,
)
from app.settings.settings import AppSettings
from .ai_activity import AIActivityPanel
from .project_brief_dialog import ProjectBriefDialog
from .rag_completion import RAGCompletionDialog
from .workers import FunctionWorker


class SceneDraftOptions(QDialog):
    def __init__(self, scene, regenerate, parent=None):
        super().__init__(parent)
        self.setWindowTitle(self.tr("Regenerate scene") if regenerate else self.tr("Generate scene"))
        layout = QVBoxLayout(self)
        target = QLabel(f"{scene.title} [{scene.id}]", self)
        target.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(target)
        self.instructions = QPlainTextEdit(self)
        self.instructions.setPlaceholderText(self.tr("Optional instructions for this scene"))
        layout.addWidget(self.instructions)
        self.reference = QCheckBox(self.tr("Send the original scene as reference (unchecked: a fresh draft)"), self)
        self.reference.setVisible(regenerate)
        layout.addWidget(self.reference)
        self.retrieval = QCheckBox(self.tr("Review retrieved project passages"), self)
        layout.addWidget(self.retrieval)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, self)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(self.tr("Review context"))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.resize(600, 360)


class SceneDraftReview(QDialog):
    RETRY = 2

    def __init__(self, original, generated, scene_title, parent=None):
        super().__init__(parent)
        self.setWindowTitle(self.tr("Review one scene draft"))
        self.resize(920, 560)
        layout = QVBoxLayout(self)
        title = QLabel(scene_title, self)
        title.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(title)
        split = QSplitter(self)
        for value, label in [(original, self.tr("Original scene")), (generated, self.tr("Proposed scene"))]:
            box = QPlainTextEdit(value, split)
            box.setAccessibleName(label)
            box.setReadOnly(True)
            split.addWidget(box)
        layout.addWidget(split)
        instructions = QLabel(self.tr("The accepted draft stays unsaved until you save the scene."), self)
        layout.addWidget(instructions)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, self)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(self.tr("Replace in editor"))
        retry = buttons.addButton(self.tr("Generate again"), QDialogButtonBox.ButtonRole.ActionRole)
        retry.clicked.connect(lambda: self.done(self.RETRY))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)


def request_scene_draft(window, scene_id, *, regenerate):
    _SceneDraftWorkflow(window, scene_id, regenerate).begin()


class _SceneDraftWorkflow:
    """Keep one scene request, captured editor state and callbacks together."""

    def __init__(self, window, scene_id, regenerate):
        self.window = window
        self.scene_id = scene_id
        self.regenerate = regenerate

    def begin(self):
        if self.confirm():
            self.capture_state()
            self.capture()

    def confirm(self) -> bool:
        self.project = self.window.project
        if self.project is None or not self.scene_id or not self.window.settings.ai_enabled or self.window._project_busy:
            self.window.statusBar().showMessage(SceneDraftOptions.tr("Choose a project scene and enable AI first."), 7000)
            return False
        if not self.window._ensure_ai_context_consent():
            return False
        try:
            self.scene = self.project.get_scene(self.scene_id)
        except ProjectError:
            self.window.statusBar().showMessage(SceneDraftOptions.tr("The selected scene is no longer available."), 7000)
            return False
        self.project_generation, self.settings_generation = self.window._project_generation, self.window._settings_generation
        options = SceneDraftOptions(self.scene, self.regenerate, self.window)
        if options.exec() != QDialog.DialogCode.Accepted:
            options.deleteLater()
            return False
        self.instructions = options.instructions.toPlainText()
        self.use_original, self.use_retrieval = options.reference.isChecked(), options.retrieval.isChecked()
        options.deleteLater()
        if (self.window.project is not self.project or self.project_generation != self.window._project_generation
                or self.settings_generation != self.window._settings_generation or self.window._project_busy):
            return False
        if self.use_retrieval and self.window.settings.ollama_context_length <= 0:
            self.window.statusBar().showMessage(SceneDraftOptions.tr("Set an explicit Ollama token window before enabling scene retrieval."), 7000)
            return False

        return True

    def capture_state(self):
        self.window.cancel_text_generation()
        self.window._generate_generation += 1
        self.generation = self.window._generate_generation
        self.provider, self.temperature = self.window.provider, self.window.settings.temperature

        self.captured_stamps = self.stamps()
        self.buffers = {item_id: BufferText(editor.toPlainText(), revision)
                   for editor, (item_id, revision) in self.captured_stamps.items()}
        self.target_editor = next((editor for editor, (item_id, _) in self.captured_stamps.items() if item_id == self.scene_id), None)
        self.language = self.window._project_writing_language(self.instructions)
        self.request = SceneDraftRequest(self.scene_id, self.regenerate, self.use_original, self.use_retrieval, self.instructions, self.language,
                                    self.window.settings.ollama_context_length)

    def stamps(self):
        return {editor: (binding.item_id, editor.revision) for editor, binding in self.window._project_documents.items()
                if binding.project is self.project and binding.kind in {"scene", "note"}
                and self.window.tabs.indexOf(editor) >= 0}

    def superseded(self):
        return (self.generation != self.window._generate_generation or self.project is not self.window.project
                or self.project_generation != self.window._project_generation or self.settings_generation != self.window._settings_generation
                or self.window._closing_confirmed)

    def current(self):
        return (not self.superseded() and not self.window._project_busy and self.stamps() == self.captured_stamps
                and self.target_editor not in self.window._saving_editors)

    def start(self, work, completed):
        def cancelled():
            return worker.cancelled or self.superseded()

        worker = FunctionWorker(lambda: work(cancelled))
        self.window._generate_worker = worker
        self.window._track_worker(worker)
        self.window._track_ai_activity(worker, AIActivityPanel.tr("Text generation"), context=self.scene.title,
                                  current=self.current, cancel=self.window.cancel_text_generation)
        if self.window._generate_cancel_action is not None:
            self.window._generate_cancel_action.setEnabled(True)
        self.window.statusBar().showMessage(SceneDraftOptions.tr("Preparing the selected scene draft…"))

        def ready(result):
            if self.current():
                completed(result)

        def failed(error):
            if self.current():
                QMessageBox.warning(self.window, SceneDraftOptions.tr("Scene draft was not applied"), str(error))

        worker.signals.finished.connect(ready, Qt.ConnectionType.QueuedConnection)
        worker.signals.failed.connect(failed, Qt.ConnectionType.QueuedConnection)
        worker.signals.done.connect(lambda: self.window._generation_worker_done(worker), Qt.ConnectionType.QueuedConnection)
        self.window.thread_pool.start(worker)

    def stage(self, captured, generated):
        expected = captured.original.replace("\r\n", "\n").replace("\r", "\n")
        editor = self.target_editor
        if editor is None:
            path = self.project.root / Path(captured.relative_path)
            if path.resolve() in self.window._save_targets.values():
                return
            for i in range(self.window.tabs.count()):
                open_editor = self.window.tabs.widget(i)
                open_path = open_editor.document_state.path
                if open_path is not None and open_path.resolve() == path.resolve() and open_editor.document_state.dirty:
                    self.window.statusBar().showMessage(SceneDraftOptions.tr(
                        "The scene is open with unbound edits; no draft was inserted."), 8000)
                    return
            self.window._project_document_opened(self.project, "scene", self.scene_id, path, captured.disk_original)
            editor = next((tab for tab, binding in self.window._project_documents.items()
                           if binding.project is self.project and binding.item_id == self.scene_id), None)
        if editor is None or editor.toPlainText() != expected or editor in self.window._saving_editors:
            return
        self.window.tabs.setCurrentWidget(editor)
        editor.setProperty("requiresExplicitSceneSave", True)
        cursor = editor.textCursor()
        cursor.beginEditBlock()
        cursor.select(QTextCursor.SelectionType.Document)
        cursor.insertText(generated)
        cursor.endEditBlock()
        editor.setTextCursor(cursor)
        self.window._schedule_project_autosave(editor)
        self.window.statusBar().showMessage(SceneDraftOptions.tr("Scene draft staged. Save it explicitly when ready."), 9000)

    def draft(self, captured):
        def review_output(generated):
            dialog = SceneDraftReview(captured.original, generated, self.scene.title, self.window)
            response = dialog.exec()
            dialog.deleteLater()
            if not self.current():
                return
            if response == SceneDraftReview.RETRY:
                self.draft(captured)
            elif response == QDialog.DialogCode.Accepted:
                def preserve(cancelled):
                    if cancelled():
                        return
                    if captured.original.strip():
                        preserve_scene_original(self.project, f"Before regenerating {self.scene.title}", captured, self.buffers)
                    else:
                        captured.context.verify_current(self.buffers)
                self.start(preserve, lambda _unused: self.stage(captured, generated))
        self.start(lambda cancelled: generate_scene_draft(self.provider, captured, self.buffers, temperature=self.temperature,
                                                     is_cancelled=cancelled), review_output)

    def capture(self, excluded=frozenset()):
        def work(cancelled):
            index = LexicalIndex(AppSettings._default_settings_path().parent, self.project.root,
                                 self.project.manifest.project_id) if self.use_retrieval else None
            return capture_scene_draft(self.project, self.request, self.buffers, index=index,
                                       excluded=excluded, is_cancelled=cancelled)

        def review_context(captured):
            summary = ProjectBriefDialog.language_caption(self.language)
            if not self.use_retrieval:
                summary += "\n" + SceneDraftOptions.tr(
                    "Retrieval is off. Only bounded, explicitly captured scene context is included.")
            dialog = RAGCompletionDialog(self.provider.host + " / " + self.provider.model, captured.context,
                                         excluded, self.window, extra_summary=summary)
            result = dialog.exec()
            choices = dialog.excluded_ids()
            dialog.deleteLater()
            if not self.current():
                return
            if result == RAGCompletionDialog.REBUILD:
                self.capture(choices)
            elif result == QDialog.DialogCode.Accepted and choices == excluded:
                self.draft(captured)
        self.start(work, review_context)
