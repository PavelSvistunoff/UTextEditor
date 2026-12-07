"""Review and stage a draft or regeneration of one explicit project scene."""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import (
    QCheckBox, QDialog, QDialogButtonBox, QLabel, QMessageBox, QPlainTextEdit, QSplitter, QVBoxLayout,
)

from app.i18n import format_qt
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
    project = window.project
    if project is None or not scene_id or not window.settings.ai_enabled or window._project_busy:
        window.statusBar().showMessage(SceneDraftOptions.tr("Choose a project scene and enable AI first."), 7000)
        return
    if not window._ensure_ai_context_consent():
        return
    try:
        scene = project.get_scene(scene_id)
    except ProjectError:
        window.statusBar().showMessage(SceneDraftOptions.tr("The selected scene is no longer available."), 7000)
        return
    project_generation, settings_generation = window._project_generation, window._settings_generation
    options = SceneDraftOptions(scene, regenerate, window)
    if options.exec() != QDialog.DialogCode.Accepted:
        options.deleteLater()
        return
    instructions = options.instructions.toPlainText()
    use_original, use_retrieval = options.reference.isChecked(), options.retrieval.isChecked()
    options.deleteLater()
    if (window.project is not project or project_generation != window._project_generation
            or settings_generation != window._settings_generation or window._project_busy):
        return
    if use_retrieval and window.settings.ollama_context_length <= 0:
        window.statusBar().showMessage(SceneDraftOptions.tr("Set an explicit Ollama token window before enabling scene retrieval."), 7000)
        return

    window.cancel_text_generation()
    window._generate_generation += 1
    generation = window._generate_generation
    provider, temperature = window.provider, window.settings.temperature

    def stamps():
        return {editor: (binding.item_id, editor.revision) for editor, binding in window._project_documents.items()
                if binding.project is project and binding.kind in {"scene", "note"}
                and window.tabs.indexOf(editor) >= 0}

    captured_stamps = stamps()
    buffers = {item_id: BufferText(editor.toPlainText(), revision)
               for editor, (item_id, revision) in captured_stamps.items()}
    target_editor = next((editor for editor, (item_id, _) in captured_stamps.items() if item_id == scene_id), None)
    language = window._project_writing_language(instructions)
    request = SceneDraftRequest(scene_id, regenerate, use_original, use_retrieval, instructions, language,
                                window.settings.ollama_context_length)

    def superseded():
        return (generation != window._generate_generation or project is not window.project
                or project_generation != window._project_generation or settings_generation != window._settings_generation
                or window._closing_confirmed)

    def current():
        return (not superseded() and not window._project_busy and stamps() == captured_stamps
                and target_editor not in window._saving_editors)

    def start(work, completed):
        def cancelled():
            return worker.cancelled or superseded()

        worker = FunctionWorker(lambda: work(cancelled))
        window._generate_worker = worker
        window._track_worker(worker)
        window._track_ai_activity(worker, AIActivityPanel.tr("Text generation"), context=scene.title,
                                  current=current, cancel=window.cancel_text_generation)
        if window._generate_cancel_action is not None:
            window._generate_cancel_action.setEnabled(True)
        window.statusBar().showMessage(SceneDraftOptions.tr("Preparing the selected scene draft…"))

        def ready(result):
            if current():
                completed(result)

        def failed(error):
            if current():
                QMessageBox.warning(window, SceneDraftOptions.tr("Scene draft was not applied"), str(error))

        worker.signals.finished.connect(ready, Qt.ConnectionType.QueuedConnection)
        worker.signals.failed.connect(failed, Qt.ConnectionType.QueuedConnection)
        worker.signals.done.connect(lambda: window._generation_worker_done(worker), Qt.ConnectionType.QueuedConnection)
        window.thread_pool.start(worker)

    def stage(captured, generated):
        expected = captured.original.replace("\r\n", "\n").replace("\r", "\n")
        editor = target_editor
        if editor is None:
            path = project.root / Path(captured.relative_path)
            if path.resolve() in window._save_targets.values():
                return
            for i in range(window.tabs.count()):
                open_editor = window.tabs.widget(i)
                open_path = open_editor.document_state.path
                if open_path is not None and open_path.resolve() == path.resolve() and open_editor.document_state.dirty:
                    window.statusBar().showMessage(SceneDraftOptions.tr(
                        "The scene is open with unbound edits; no draft was inserted."), 8000)
                    return
            window._project_document_opened(project, "scene", scene_id, path, captured.disk_original)
            editor = next((tab for tab, binding in window._project_documents.items()
                           if binding.project is project and binding.item_id == scene_id), None)
        if editor is None or editor.toPlainText() != expected or editor in window._saving_editors:
            return
        window.tabs.setCurrentWidget(editor)
        editor.setProperty("requiresExplicitSceneSave", True)
        cursor = editor.textCursor()
        cursor.beginEditBlock()
        cursor.select(QTextCursor.SelectionType.Document)
        cursor.insertText(generated)
        cursor.endEditBlock()
        editor.setTextCursor(cursor)
        window._schedule_project_autosave(editor)
        window.statusBar().showMessage(SceneDraftOptions.tr("Scene draft staged. Save it explicitly when ready."), 9000)

    def draft(captured):
        def review_output(generated):
            dialog = SceneDraftReview(captured.original, generated, scene.title, window)
            response = dialog.exec()
            dialog.deleteLater()
            if not current():
                return
            if response == SceneDraftReview.RETRY:
                draft(captured)
            elif response == QDialog.DialogCode.Accepted:
                def preserve(cancelled):
                    if cancelled():
                        return
                    if captured.original.strip():
                        preserve_scene_original(project, f"Before regenerating {scene.title}", captured, buffers)
                    else:
                        captured.context.verify_current(buffers)
                start(preserve, lambda _unused: stage(captured, generated))
        start(lambda cancelled: generate_scene_draft(provider, captured, buffers, temperature=temperature,
                                                     is_cancelled=cancelled), review_output)

    def capture(excluded=frozenset()):
        def work(cancelled):
            index = LexicalIndex(AppSettings._default_settings_path().parent, project.root,
                                 project.manifest.project_id) if use_retrieval else None
            return capture_scene_draft(project, request, buffers, index=index,
                                       excluded=excluded, is_cancelled=cancelled)

        def review_context(captured):
            summary = ProjectBriefDialog.language_caption(language)
            if not use_retrieval:
                summary += "\n" + SceneDraftOptions.tr(
                    "Retrieval is off. Only bounded, explicitly captured scene context is included.")
            dialog = RAGCompletionDialog(provider.host + " / " + provider.model, captured.context,
                                         excluded, window, extra_summary=summary)
            result = dialog.exec()
            choices = dialog.excluded_ids()
            dialog.deleteLater()
            if not current():
                return
            if result == RAGCompletionDialog.REBUILD:
                capture(choices)
            elif result == QDialog.DialogCode.Accepted and choices == excluded:
                draft(captured)
        start(work, review_context)

    capture()
