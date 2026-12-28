"""Manual, opt-in project completion review and worker orchestration."""

from dataclasses import replace
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialogButtonBox, QListWidget, QListWidgetItem, QLabel, QPlainTextEdit, QMessageBox

from app.i18n import format_qt

from app.ai.captured_completion import generate_captured_completion
from app.ai.completion_service import STALE_PROJECT_CONTEXT, build_context
from app.ai.context_budget import ContextBudget
from app.ai.context_prompt import ContextPrompt
from app.ai.prompts import detect_language
from app.ai.ollama_client import OllamaClient
from app.document.encoding import qt_position_to_python_index
from app.project.rag_context import CapturedContext, ContextRequest, ProjectContextService, RetrievalPolicy
from app.project.rag_index import LexicalIndex
from app.project.rag_embeddings import SemanticRetriever
from app.project.rag_sources import BufferText
from app.settings.settings import AppSettings
from .ai_activity import AIActivityPanel
from .completion_context_dialog import CompletionContextDialog
from .workers import FunctionWorker


if TYPE_CHECKING:
    from .main_window import MainWindow


class RAGCompletionDialog(CompletionContextDialog):
    REBUILD = 2

    def __init__(self, destination: str, captured: CapturedContext,
                 excluded: frozenset[str], parent=None, *,
                 excludable_kinds: frozenset[str] = frozenset({"scene", "note"}),
                 extra_summary: str = "") -> None:
        summary = self.tr(
            "Review the exact prompt and source manifest below. Buffer revisions identify open "
            "text; null revisions identify disk text. Budget values are conservative token "
            "estimates, not exact tokenizer counts. Coverage notices and omitted sources are "
            "listed in the manifest. Check sources to exclude, then rebuild before sending."
        )
        budget = captured.budget
        summary += "\n" + format_qt(self.tr(
            "Token budget: window %1; output reserve %2; safety %3; message overhead %4; estimated remaining %5."
        ), budget.context_tokens, budget.output_tokens, budget.safety_tokens,
            budget.message_overhead_tokens, captured.manifest.estimated_remaining_tokens)
        summary += "\n" + format_qt(self.tr("Retrieval mode: %1"), captured.manifest.retrieval_method)
        if captured.manifest.notices:
            summary += "\n" + "\n".join(captured.manifest.notices)
        if extra_summary:
            summary += "\n" + extra_summary
        super().__init__(destination, captured.prompt, summary, parent)
        role = QPlainTextEdit(captured.role, self)
        role.setReadOnly(True)
        role.setMaximumHeight(80)
        role.setAccessibleName(self.tr("Captured role instructions"))
        self.layout().insertWidget(2, role)
        self.context.setPlainText(captured.prompt + "\n\n"
                                  + self.tr("--- SOURCE MANIFEST (not sent) ---")
                                  + "\n" + captured.manifest.to_json())
        self.sources = QListWidget(self)
        self.sources.setAccessibleName(self.tr("Sources to exclude"))
        mandatory = {item.source_id for item in captured.manifest.decisions
                     if item.disposition == "mandatory"}
        for source in captured.source_capture.sources:
            if source.kind not in excludable_kinds or source.id in mandatory:
                continue
            item = QListWidgetItem(f"{source.title} [{source.id}]", self.sources)
            item.setData(Qt.ItemDataRole.UserRole, source.id)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked if source.id in excluded else Qt.CheckState.Unchecked)
        self.layout().insertWidget(self.layout().count() - 1, QLabel(self.tr("Sources to exclude"), self))
        self.layout().insertWidget(self.layout().count() - 1, self.sources)
        buttons = self.findChild(QDialogButtonBox)
        self.send_button = next(button for button in buttons.buttons()
                                if buttons.buttonRole(button) == QDialogButtonBox.ButtonRole.AcceptRole)
        rebuild = buttons.addButton(self.tr("Rebuild context"), QDialogButtonBox.ButtonRole.ActionRole)
        rebuild.clicked.connect(lambda: self.done(self.REBUILD))
        self.sources.itemChanged.connect(lambda: self.send_button.setEnabled(self.excluded_ids() == excluded))
        self.setTabOrder(role, self.context)
        self.setTabOrder(self.context, self.sources)
        self.setTabOrder(self.sources, rebuild)
        self.setTabOrder(rebuild, self.send_button)
        self.resize(780, 720)

    def excluded_ids(self) -> frozenset[str]:
        return frozenset(self.sources.item(index).data(Qt.ItemDataRole.UserRole)
                         for index in range(self.sources.count())
                         if self.sources.item(index).checkState() == Qt.CheckState.Checked)


def request_rag_completion(window: "MainWindow") -> None:
    _ReviewedCompletion(window).begin()


class _ReviewedCompletion:
    """Own one reviewed request and its captured editor state."""

    def __init__(self, window: "MainWindow"):
        self.window = window

    def begin(self):
        if not self.confirm():
            return
        self.capture_state()
        self.submit_initial_request()

    def confirm(self) -> bool:
        self.window._inline_retrieval.forget_display()
        self.editor = self.window.tabs.current_editor()
        self.binding = self.window._project_documents.get(self.editor)
        if not self.editor or not self.window.settings.ai_enabled or not self.window.settings.completion_enabled:
            return False
        if not self.binding or self.binding.project is not self.window.project or self.binding.kind != "scene":
            self.window.statusBar().showMessage(RAGCompletionDialog.tr("RAG completion requires an open project scene."), 6000)
            return False
        if self.window.settings.ollama_context_length <= 0:
            self.window.statusBar().showMessage(RAGCompletionDialog.tr("Set an explicit Ollama token window in AI Settings before using RAG completion."), 6000)
            return False
        cursor = self.editor.textCursor()
        if cursor.hasSelection():
            return False
        text = self.editor.toPlainText()
        self.position, self.revision = cursor.position(), self.editor.revision
        self.passage = build_context(text, qt_position_to_python_index(text, self.position),
                                maximum_characters=self.window.settings.context_size)
        if not self.passage.strip():
            return False
        self.embedding_provider = None
        if self.window.settings.rag_embeddings_enabled:
            host, model = self.window.settings.embedding_host, self.window.settings.embedding_model
            consent = QMessageBox.question(self.window, RAGCompletionDialog.tr("Embedding destination"),
                format_qt(RAGCompletionDialog.tr(
                    "Send the query and eligible project passages (including unsaved text) to %1 using %2 "
                    "for embeddings? This destination may be remote. Requests appear in AI diagnostics. "
                    "Saved-source vectors are cached locally; unsaved vectors stay in memory. "
                    "Rebuilding can send newly included sources. No model is downloaded. "
                    "Generation requires its separate review afterwards."
                ), host, model), QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No)
            if consent != QMessageBox.StandardButton.Yes:
                return False
            self.embedding_provider = OllamaClient(host, model, interaction_observer=self.window._emit_ai_interaction)
        return True

    def capture_state(self):
        self.window._completion_timer.stop()
        self.window._completion_generation += 1
        self.generation = self.window._completion_generation
        if self.window._completion_worker:
            self.window._discard_ai_worker(self.window._completion_worker)
        self.editor.clear_completion()
        self.project = self.window.project
        self.project_generation = self.window._project_generation
        self.settings_generation = self.window._settings_generation
        self.provider = self.window.completion_service.provider
        self.temperature = self.window.settings.temperature
        self.destination = self.provider.host + " / " + self.provider.model
        self.cache_root = AppSettings._default_settings_path().parent

        self.buffers = self.open_buffers()

    def submit_initial_request(self):
        try:
            request = ContextRequest(
                layout=ContextPrompt(self.window.settings.ai_role, self.window.settings.completion_template,
                                     detect_language(self.passage) if self.window.settings.language == "Auto" else self.window.settings.language),
                budget=ContextBudget(self.window.settings.ollama_context_length, self.window.settings.maximum_suggestion_length),
                mandatory_text=self.passage, current_passage=self.passage, target_scene_id=self.binding.item_id,
                policy=RetrievalPolicy(excluded_source_ids=frozenset(self.window._completion_excluded_notes)),
            )
        except ValueError as error:
            self.window._completion_failed(error, self.generation, self.settings_generation)
            return

        self.capture(request)

    def open_buffers(self) -> dict[str, BufferText]:
        return {item.item_id: BufferText(tab.toPlainText(), tab.revision)
                for tab, item in self.window._project_documents.items()
                if item.project is self.project and item.kind in {"scene", "note"}
                and self.window.tabs.indexOf(tab) >= 0}

    def current(self) -> bool:
        cursor = self.editor.textCursor() if self.editor is self.window.tabs.current_editor() else None
        return (self.generation == self.window._completion_generation and cursor is not None
                and not cursor.hasSelection() and cursor.position() == self.position
                and self.editor.revision == self.revision and self.window.project is self.project
                and self.window._project_generation == self.project_generation
                and self.window._settings_generation == self.settings_generation and self.open_buffers() == self.buffers)

    def idle(self) -> None:
        if self.generation == self.window._completion_generation:
            self.window.ai_status = "AI: Connected" if self.window._connected else "AI: Offline"
            self.window._update_status()

    def failed(self, error):
        if self.current():
            self.window._completion_failed(error, self.generation, self.settings_generation)
        else:
            self.idle()

    def start(self, function, ready):
        # Worker predicates read captured/plain generations, never Qt widget state.
        def cancelled():
            return (worker.cancelled or self.generation != self.window._completion_generation
                    or self.settings_generation != self.window._settings_generation
                    or self.project_generation != self.window._project_generation
                    or self.window.project is not self.project)

        worker = FunctionWorker(lambda: function(cancelled))
        self.window._completion_worker = worker
        self.window._track_worker(worker)
        worker.signals.done.connect(lambda: self.window._clear_worker_reference("_completion_worker", worker), Qt.ConnectionType.QueuedConnection)
        worker.signals.finished.connect(ready, Qt.ConnectionType.QueuedConnection)
        worker.signals.failed.connect(self.failed, Qt.ConnectionType.QueuedConnection)
        self.window._track_ai_activity(worker, AIActivityPanel.tr("Text completion"),
                                 context=self.editor.document_state.display_name, current=self.current,
                                 cancel=lambda: self.window._cancel_activity_completion(worker))
        self.window.ai_status = "AI: Generating..."
        self.window._update_status()
        self.window.thread_pool.start(worker)

    def capture(self, request: ContextRequest) -> None:
        def work(cancelled):
            index = LexicalIndex(self.cache_root, self.project.root, self.project.manifest.project_id)
            semantic = SemanticRetriever(self.embedding_provider, index) if self.embedding_provider is not None else None
            return ProjectContextService(index, semantic=semantic).capture(self.project, request, open_buffers=self.buffers,
                                                        is_cancelled=cancelled)

        def review(captured: CapturedContext) -> None:
            if not self.current():
                self.idle()
                return
            self.idle()
            dialog = RAGCompletionDialog(self.destination, captured, request.policy.excluded_source_ids, self.window)
            result = dialog.exec()
            if not self.current():
                return
            if result == RAGCompletionDialog.REBUILD:
                self.capture(replace(request, policy=replace(request.policy, excluded_source_ids=dialog.excluded_ids())))
            elif result == dialog.DialogCode.Accepted:
                self.start(lambda cancelled: generate_captured_completion(
                    self.provider, captured, self.buffers, temperature=self.temperature, is_cancelled=cancelled), self.completed)

        self.start(work, review)

    def completed(self, result):
        if not self.current():
            self.idle()
            return
        if result is STALE_PROJECT_CONTEXT:
            self.idle()
            self.window.statusBar().showMessage(RAGCompletionDialog.tr("Project sources changed; review a new completion context."), 6000)
            return
        self.window._completion_finished(self.generation, self.editor, self.revision, self.position, result,
                                    (self.position, self.position), self.settings_generation)
