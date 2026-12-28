"""Explicit free-prompt project retrieval; all source I/O runs in workers."""

from dataclasses import replace
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QInputDialog, QMessageBox

from app.ai.captured_completion import generate_captured_completion
from app.ai.completion_service import STALE_PROJECT_CONTEXT
from app.ai.context_budget import ContextBudget
from app.ai.context_prompt import ContextPrompt
from app.project.rag_context import CapturedContext, ContextRequest, ProjectContextService, RetrievalPolicy
from app.project.rag_index import LexicalIndex
from app.project.rag_sources import BufferText
from app.settings.settings import AppSettings
from .ai_activity import AIActivityPanel
from .generated_text_dialog import GeneratedTextDialog
from .rag_completion import RAGCompletionDialog
from .workers import FunctionWorker, StreamingWorker

if TYPE_CHECKING:
    from .main_window import MainWindow


def request_project_generation(window: "MainWindow") -> None:
    _ProjectGeneration(window).begin()


class _ProjectGeneration:
    """Own one reviewed request and its captured editor state."""

    def __init__(self, window: "MainWindow"):
        self.window = window

    def begin(self):
        if not self.confirm():
            return
        self.capture_state()
        self.submit_initial_request()

    def confirm(self) -> bool:
        self.editor, self.project = self.window.tabs.current_editor(), self.window.project
        if self.editor is None or not self.window.settings.ai_enabled:
            return False
        if self.project is None or self.window.settings.ollama_context_length <= 0:
            self.window.statusBar().showMessage(RAGCompletionDialog.tr(
                "Project generation requires an open project and an explicit Ollama token window."
            ), 6000)
            return False
        self.prompt, accepted = QInputDialog.getMultiLineText(self.window, RAGCompletionDialog.tr("Generate with Project Context…"),
            RAGCompletionDialog.tr("Describe what you want the AI to write:"), "")
        if not accepted or not self.prompt.strip():
            return False
        self.target = None
        self.passage = ""
        binding = self.window._project_documents.get(self.editor)
        if binding is not None and binding.project is self.project and binding.kind == "scene":
            answer = QMessageBox.question(self.window, RAGCompletionDialog.tr("Current scene context"), RAGCompletionDialog.tr(
                "Include the selected text, or the whole current scene when nothing is selected, "
                "as required context? No uses only your prompt to search the project."
            ), QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.No)
            if answer == QMessageBox.StandardButton.Cancel:
                return False
            if answer == QMessageBox.StandardButton.Yes:
                cursor = self.editor.textCursor()
                self.passage = cursor.selectedText().replace("\u2029", "\n") if cursor.hasSelection() else self.editor.toPlainText()
                self.target = binding.item_id
        return True

    def capture_state(self):
        self.window.cancel_text_generation()
        self.window._generate_generation += 1
        self.generation = self.window._generate_generation
        self.project_generation, self.settings_generation = self.window._project_generation, self.window._settings_generation
        self.revision = self.editor.revision
        cursor = self.editor.textCursor()
        self.position = cursor.position()
        self.selection = (cursor.selectionStart(), cursor.selectionEnd())
        self.provider, self.temperature = self.window.provider, self.window.settings.temperature
        self.streaming = self.window.settings.streaming_preview
        self.destination = self.provider.host + " / " + self.provider.model
        self.cache_root = AppSettings._default_settings_path().parent

        self.buffers = self.open_buffers()

    def submit_initial_request(self):
        try:
            request = ContextRequest(ContextPrompt(self.window.settings.ai_role),
                ContextBudget(self.window.settings.ollama_context_length, self.window.settings.maximum_suggestion_length),
                mandatory_text=self.prompt.strip() + ("\n\nAuthor-selected scene context:\n" + self.passage if self.target else ""),
                author_request=self.prompt.strip(), current_passage=self.passage, target_scene_id=self.target,
                policy=RetrievalPolicy(chronology="earlier" if self.target else "all"))
        except ValueError as error:
            self.failed(error)
            return
        self.capture(request)

    def open_buffers(self) -> dict[str, BufferText]:
        return {item.item_id: BufferText(tab.toPlainText(), tab.revision)
                for tab, item in self.window._project_documents.items()
                if item.project is self.project and item.kind in {"scene", "note"}
                and self.window.tabs.indexOf(tab) >= 0}

    def current(self) -> bool:
        if (self.generation != self.window._generate_generation or self.project is not self.window.project
                or self.project_generation != self.window._project_generation
                or self.settings_generation != self.window._settings_generation
                or self.editor is not self.window.tabs.current_editor() or self.editor.revision != self.revision):
            return False
        cursor = self.editor.textCursor()
        return (cursor.position() == self.position and (cursor.selectionStart(), cursor.selectionEnd()) == self.selection
                and self.open_buffers() == self.buffers)

    def idle(self) -> None:
        if self.generation == self.window._generate_generation:
            self.window.ai_status = "AI: Connected" if self.window._connected else "AI: Offline"
            self.window._update_status()

    def failed(self, error):
        if self.current():
            self.window._generation_failed(error, self.generation, self.settings_generation)
        else:
            self.idle()

    def start(self, function, ready, *, preview=False):
        def cancelled():
            return (worker.cancelled or self.generation != self.window._generate_generation
                    or self.project_generation != self.window._project_generation
                    or self.settings_generation != self.window._settings_generation or self.project is not self.window.project)

        if preview:
            worker = StreamingWorker(lambda **kwargs: function(cancelled, kwargs["on_chunk"]))
        else:
            worker = FunctionWorker(lambda: function(cancelled))
        self.window._generate_worker = worker
        self.window._track_worker(worker)
        self.window._track_ai_activity(worker, AIActivityPanel.tr("Text generation"),
                                  context=self.editor.document_state.display_name, current=self.current,
                                  cancel=lambda: self.window.cancel_text_generation()
                                  if self.window._generate_worker is worker else worker.cancel())
        worker.signals.done.connect(lambda: self.window._generation_worker_done(worker), Qt.ConnectionType.QueuedConnection)
        worker.signals.finished.connect(ready, Qt.ConnectionType.QueuedConnection)
        worker.signals.failed.connect(self.failed, Qt.ConnectionType.QueuedConnection)
        if self.window._generate_cancel_action is not None:
            self.window._generate_cancel_action.setEnabled(True)
        if preview:
            self.window._show_streaming_preview(worker, self.generation, self.editor, self.revision, self.position, self.selection, self.settings_generation)
        self.window.ai_status = "AI: Generating..."
        self.window._update_status()
        self.window.thread_pool.start(worker)

    def capture(self, request: ContextRequest) -> None:
        def work(cancelled):
            index = LexicalIndex(self.cache_root, self.project.root, self.project.manifest.project_id)
            return ProjectContextService(index).capture(self.project, request, open_buffers=self.buffers,
                                                       is_cancelled=cancelled)

        def review(captured: CapturedContext) -> None:
            self.idle()
            if not self.current():
                return
            dialog = RAGCompletionDialog(self.destination, captured, request.policy.excluded_source_ids, self.window)
            decision = dialog.exec()
            excluded = dialog.excluded_ids()
            dialog.deleteLater()
            if not self.current():
                return
            if decision == RAGCompletionDialog.REBUILD:
                self.capture(replace(request, policy=replace(request.policy, excluded_source_ids=excluded)))
            elif decision == QDialog.DialogCode.Accepted:
                self.generate(captured)

        self.start(work, review)

    def generate(self, captured: CapturedContext) -> None:
        stale = [False]

        def work(cancelled, on_chunk=None):
            result = generate_captured_completion(self.provider, captured, self.buffers, temperature=self.temperature,
                                                 is_cancelled=cancelled, on_chunk=on_chunk)
            stale[0] = result is STALE_PROJECT_CONTEXT
            return "" if stale[0] else result

        def ready(text):
            self.idle()
            if not self.current():
                return
            if stale[0]:
                self.failed(ValueError("Project sources changed; capture and review a new request."))
                return
            dialog = GeneratedTextDialog(text, self.window)
            decision = dialog.exec()
            dialog.deleteLater()
            if decision != QDialog.DialogCode.Accepted or not self.current():
                return

            def verify(cancelled):
                if cancelled():
                    return False
                captured.verify_current(self.buffers)
                return not cancelled()

            def insert(verified):
                self.idle()
                if not verified or not self.current():
                    return
                cursor = self.editor.textCursor()
                cursor.beginEditBlock()
                cursor.insertText(text)
                cursor.endEditBlock()

            # Review may stay open while a closed source changes on disk.
            # Reverify in a worker after Insert, before touching the manuscript.
            self.start(verify, insert)

        self.start(work, ready, preview=self.streaming)
