"""Reviewed project planning orchestration; provider and file I/O stay in workers."""

from threading import Event
from typing import TYPE_CHECKING, Literal

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QMessageBox

from app.ai.project_planning import generate_project_outline, suggest_project_brief
from app.i18n import format_qt
from app.project import Project, ProjectError
from app.project.autopilot import run_autopilot
from app.project.character_context import project_planning_context
from app.project.planning_context import PlanningRetrievalRun
from app.project.rag_sources import BufferText
from app.settings.settings import AppSettings
from .ai_activity import AIActivityPanel
from .auto_writer_context_review import AutoWriterContextReview
from .project_brief_dialog import ProjectBriefDialog
from .project_setup_dialog import ProjectSetupDialog
from .workers import FunctionWorker

if TYPE_CHECKING:
    from .main_window import MainWindow


def start_planning_retrieval(window: "MainWindow", project: Project,
                             mode: Literal["brief", "outline", "autopilot"], brief: str,
                             dialog: ProjectBriefDialog | None = None) -> None:
    _PlanningWorkflow(window, project, mode, brief, dialog).begin()


class _PlanningWorkflow:
    """Lifecycle of one reviewed brief, outline or Auto-pilot run."""

    def __init__(self, window, project, mode, brief, dialog):
        self.window = window
        self.project = project
        self.mode = mode
        self.brief = brief
        self.dialog = dialog

    def begin(self):
        if self.confirm():
            self.capture()
            self.launch()

    def confirm(self) -> bool:
        if self.project is not self.window.project or not self.window.settings.ai_enabled or self.window._project_busy:
            return False
        if self.window.settings.ollama_context_length <= 0:
            self.window.statusBar().showMessage(ProjectBriefDialog.tr(
                "Set an explicit Ollama token window before using planning retrieval."
            ), 8000)
            return False
        self.language = self.window._project_writing_language(self.brief)
        self.original_settings, self.original_project = self.window._settings_generation, self.window._project_generation
        if self.mode == "autopilot":
            answer = QMessageBox.question(self.window, ProjectBriefDialog.tr("Confirm retrieved Auto-pilot"),
                ProjectBriefDialog.language_caption(self.language) + "\n\n" + ProjectBriefDialog.tr(
                    "Auto-pilot will review project passages before planning and each new scene. "
                    "After all requests succeed, it automatically appends the complete plan, scene drafts "
                    "and character notes without a final draft approval. Existing files are preserved. "
                    "Cancel or failure before application adds nothing. Continue?"
                ), QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Cancel)
            if answer != QMessageBox.StandardButton.Yes:
                return False
            if (self.project is not self.window.project or not self.window.settings.ai_enabled or self.window._project_busy
                    or self.original_settings != self.window._settings_generation or self.original_project != self.window._project_generation
                    or (self.dialog is not None and self.dialog.brief() != self.brief)):
                return False
        return True

    def capture(self):
        self.window._project_setup_generation += 1
        self.generation = self.window._project_setup_generation
        self.settings_generation, self.project_generation = self.window._settings_generation, self.window._project_generation
        self.provider, self.temperature = self.window.provider, self.window.settings.temperature
        self.event = Event()

        self.stamps = self.open_stamps()
        self.buffers = {item_id: BufferText(tab.toPlainText(), revision)
                   for tab, (item_id, revision) in self.stamps.items()}

        self.bridge = AutoWriterContextReview(self.provider.host + " / " + self.provider.model,
            is_current=self.current, is_cancelled=self.cancelled, cancel=self.cancel, parent=self.window,
            excludable_kinds=frozenset({"scene", "note"}),
            review_title=ProjectBriefDialog.tr("Review planning context"),
            extra_summary=ProjectBriefDialog.language_caption(self.language) + "\n" + ProjectBriefDialog.tr(
                "The brief and compact character motivations are required. Retrieved passages are partial "
                "project records; invented plans and earlier generated drafts are provisional. "
                "No embeddings are sent. Source exclusions require rebuilding before Send."
            ))
        self.run = PlanningRetrievalRun(self.project, AppSettings._default_settings_path().parent,
            self.window.settings.ollama_context_length, self.brief, self.buffers, review=self.bridge.review,
            is_cancelled=self.cancelled, require_complete=self.mode == "autopilot")
        self.motivation = project_planning_context(self.project)
        self.outline = self.window._project_outline_metadata(self.project, complete=True)
        self.window._planning_retrieval_evidence = ()

    def launch(self):
        worker = FunctionWorker(self.work)
        self.window._project_setup_worker = worker
        if self.mode == "autopilot":
            self.window._project_setup_cancel_event = self.event
        self.window._track_worker(worker)
        activity_name = {"brief": AIActivityPanel.tr("Story suggestions"),
                         "outline": AIActivityPanel.tr("Project outline"),
                         "autopilot": AIActivityPanel.tr("Auto-pilot generation")}[self.mode]
        activity = self.window._track_ai_activity(worker, activity_name,
                                             context=self.project.manifest.title, current=self.current, cancel=self.cancel)
        if self.mode == "autopilot":
            self.window._autopilot_activity = activity
        worker.signals.finished.connect(self.completed, Qt.ConnectionType.QueuedConnection)
        worker.signals.failed.connect(self.failed, Qt.ConnectionType.QueuedConnection)
        worker.signals.done.connect(self.bridge.deleteLater, Qt.ConnectionType.QueuedConnection)
        self.window._set_project_busy(True)
        if self.dialog is not None:
            if self.mode == "autopilot":
                self.dialog.set_autopilot_running(True)
            else:
                self.dialog.set_suggesting(True)
        if self.window._project_setup_cancel_action is not None:
            self.window._project_setup_cancel_action.setEnabled(True)
        self.window.thread_pool.start(worker)

    def open_stamps(self):
        return {tab: (item.item_id, tab.revision) for tab, item in self.window._project_documents.items()
                if item.project is self.project and item.kind in {"scene", "note"}
                and self.window.tabs.indexOf(tab) >= 0}

    def cancelled(self) -> bool:
        # Worker predicate: plain captured generations only, no Qt access.
        return (self.event.is_set() or self.generation != self.window._project_setup_generation
                or self.settings_generation != self.window._settings_generation
                or self.project_generation != self.window._project_generation or self.project is not self.window.project)

    def current(self) -> bool:
        return (not self.cancelled() and self.window.settings.ai_enabled and self.open_stamps() == self.stamps
                and (self.dialog is None or (self.dialog is self.window._project_setup_brief_dialog and self.dialog.brief() == self.brief)))

    def cancel(self) -> None:
        self.event.set()
        if self.generation == self.window._project_setup_generation:
            self.window.cancel_project_setup()

    def work(self):
        if self.mode == "brief":
            result = suggest_project_brief(self.provider, self.brief, 1400, self.temperature, language=self.language, retrieval=self.run)
        elif self.mode == "outline":
            result = generate_project_outline(self.provider, self.brief, 1800, self.temperature,
                                               character_context=self.motivation, language=self.language, retrieval=self.run)
        else:
            result = run_autopilot(self.provider, self.brief, self.outline, character_context=self.motivation,
                maximum_tokens=900, temperature=self.temperature, language=self.language, is_cancelled=self.cancelled,
                progress=lambda done_count, total, title: self.window.project_autopilot_progress.emit(
                    self.generation, done_count, total, title), retrieval=self.run)
        self.run.verify()
        return result

    def finish(self) -> None:
        if self.generation != self.window._project_setup_generation:
            return
        self.window._project_setup_worker = None
        self.window._project_setup_cancel_event = None
        self.window._set_project_busy(False)
        if self.window._project_setup_cancel_action is not None:
            self.window._project_setup_cancel_action.setEnabled(False)

    def failed(self, error) -> None:
        valid = self.current()
        self.finish()
        if not valid:
            if (self.generation == self.window._project_setup_generation
                    and self.dialog is self.window._project_setup_brief_dialog and self.dialog is not None):
                self.dialog.set_autopilot_running(False)
            return
        message = format_qt(ProjectBriefDialog.tr(
            "Planning retrieval failed; no generated changes were applied: %1"
        ), error)
        if self.dialog is not None:
            self.dialog.set_autopilot_running(False, message)
        self.window.statusBar().showMessage(message, 12000)

    def completed(self, result) -> None:
        valid = self.current()
        self.finish()
        if not valid:
            if (self.generation == self.window._project_setup_generation
                    and self.dialog is self.window._project_setup_brief_dialog and self.dialog is not None):
                self.dialog.set_autopilot_running(False)
            return
        self.window._planning_retrieval_evidence = tuple(self.run.steps)
        if self.mode == "brief":
            self.dialog.apply_suggestion(result)
            return
        if self.mode == "autopilot":
            count = sum(len(scenes) for _, scenes in result.chapters)
            self.dialog.set_applying(ProjectBriefDialog.tr("Applying the complete retrieved Auto-pilot batch…"))
            self.window._run_project_mutation(self.run.apply_autopilot, result.chapters, result.characters,
                on_success=lambda: self.window._project_autopilot_applied(self.dialog, count), on_failure=self.failed)
            return
        review = ProjectSetupDialog(result, self.window)
        review.setWindowTitle(review.windowTitle() + " • " + ProjectBriefDialog.language_caption(self.language))
        decision = review.exec()
        try:
            approved = review.outline() if decision == QDialog.DialogCode.Accepted else None
        except ProjectError as error:
            self.failed(error)
            return
        finally:
            review.deleteLater()
        if approved is None or not self.current():
            return
        self.window._run_project_mutation(self.run.apply_outline, approved,
            on_success=lambda: self.window.statusBar().showMessage(
                ProjectBriefDialog.tr("Approved retrieved outline added; existing manuscript text was preserved."), 8000),
            on_failure=self.failed)
