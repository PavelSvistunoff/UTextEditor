"""Reviewed project setup: plan, optionally draft, snapshot, atomically apply."""

from copy import deepcopy
from dataclasses import replace
from threading import Event

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QDialog, QDialogButtonBox, QLabel, QMessageBox, QPlainTextEdit, QVBoxLayout,
)

from app.ai.project_planning import generate_setup_proposal
from app.document.revisions import RevisionStore
from app.i18n import format_qt
from app.project import ProjectError
from app.project.autopilot import draft_reviewed_setup
from app.project.character_context import project_planning_context
from app.project.planning_context import PlanningRetrievalRun
from app.project.rag_sources import BufferText, capture_project_sources
from app.project.setup_proposal import parse_setup_proposal
from app.settings.settings import AppSettings
from .auto_writer_context_review import AutoWriterContextReview
from .project_brief_dialog import ProjectBriefDialog
from .workers import FunctionWorker


class SetupProposalReview(QDialog):
    def __init__(self, proposal, language, parent=None):
        super().__init__(parent)
        self.setWindowTitle(self.tr("Review the proposed project additions"))
        self.resize(780, 630)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(ProjectBriefDialog.language_caption(language), self))
        instructions = QLabel(self.tr(
            "These are proposed additions only. Edit titles, notes, or character fields below. "
            "Remove individual entries to leave them out; keep at least one chapter and scene."
        ), self)
        instructions.setWordWrap(True)
        layout.addWidget(instructions)
        self.editor = QPlainTextEdit(proposal.to_json(), self)
        self.editor.setAccessibleName(self.tr("Editable project proposal"))
        layout.addWidget(self.editor)
        self.include_notes = QCheckBox(self.tr("Add the proposed notes"), self)
        self.include_characters = QCheckBox(self.tr("Add the proposed character profiles"), self)
        for option in (self.include_notes, self.include_characters):
            option.setChecked(True)
            layout.addWidget(option)
        self.validation = QLabel(self)
        self.validation.setTextFormat(Qt.TextFormat.PlainText)
        self.validation.setWordWrap(True)
        layout.addWidget(self.validation)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, self)
        self.accept_button = buttons.button(QDialogButtonBox.StandardButton.Ok)
        self.accept_button.setText(self.tr("Approve proposal"))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.editor.textChanged.connect(self._validate)
        self.include_notes.toggled.connect(self._validate)
        self.include_characters.toggled.connect(self._validate)
        self._validate()

    def approved(self):
        proposal = parse_setup_proposal(self.editor.toPlainText(), require_references=False)
        return replace(proposal, notes=proposal.notes if self.include_notes.isChecked() else (),
                       character_records=proposal.character_records if self.include_characters.isChecked() else ())

    def _validate(self):
        try:
            proposal = self.approved()
        except ProjectError as error:
            self.validation.setText(str(error))
            self.accept_button.setEnabled(False)
        else:
            self.validation.setText(format_qt(self.tr("%1 chapters, %2 scenes, %3 notes, %4 character profiles."),
                len(proposal.chapters), sum(len(chapter.scenes) for chapter in proposal.chapters),
                len(proposal.notes), len(proposal.character_records)))
            self.accept_button.setEnabled(True)


class SetupDraftReview(QDialog):
    def __init__(self, proposal, drafts, parent=None):
        super().__init__(parent)
        self.setWindowTitle(self.tr("Review Auto-pilot scene drafts"))
        layout = QVBoxLayout(self)
        content = []
        for chapter, outputs in zip(proposal.chapters, drafts, strict=True):
            for scene, text in zip(chapter.scenes, outputs, strict=True):
                content.append(f"{chapter.title} / {scene.title}\n\n{text}")
        drafts_edit = QPlainTextEdit("\n\n————————\n\n".join(content), self)
        drafts_edit.setReadOnly(True)
        layout.addWidget(drafts_edit)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, self)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(self.tr("Apply reviewed additions"))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.resize(760, 620)


def start_structured_setup(window, project, brief, *, auto=False, use_retrieval=False, brief_dialog=None):
    if project is not window.project or window._project_busy or not window.settings.ai_enabled:
        return
    _StructuredSetup(window, project, brief, auto, use_retrieval, brief_dialog).start()


class _StructuredSetup:
    """Own the captured generations and lifecycle for one reviewed setup."""

    def __init__(self, window, project, brief, auto, use_retrieval, brief_dialog):
        self.window = window
        self.project = project
        self.brief = brief
        self.auto = auto
        self.use_retrieval = use_retrieval
        self.brief_dialog = brief_dialog
        self.language = window._project_writing_language(brief)
        self.settings_generation = window._settings_generation
        self.project_generation = window._project_generation
        self.provider = window.provider
        self.temperature = window.settings.temperature

    def start(self):
        if not self.confirm():
            return
        self.capture()
        self.begin()

    def confirm(self) -> bool:
        if self.use_retrieval and self.window.settings.ollama_context_length <= 0:
            self.window.statusBar().showMessage(ProjectBriefDialog.tr(
                "Set an explicit Ollama token window before using planning retrieval."), 8000)
            return False
        confirm = ProjectBriefDialog.language_caption(self.language) + "\n\n" + format_qt(SetupProposalReview.tr(
            "Send the brief, outline and compact character summary to %1 using %2? "
            "Nothing is applied until you approve the additions."
        ), self.provider.host, self.provider.model)
        if self.use_retrieval:
            confirm += "\n\n" + SetupProposalReview.tr("Retrieved passages will be reviewed before every request.")
        if self.auto:
            confirm += "\n\n" + SetupProposalReview.tr("Auto-pilot drafts only the scenes you approve.")
        if QMessageBox.question(self.window, SetupProposalReview.tr("Confirm structured setup"), confirm,
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
                                QMessageBox.StandardButton.Cancel) != QMessageBox.StandardButton.Yes:
            return False
        if not self.unchanged() or self.window._project_busy:
            return False

        return True

    def capture(self):
        self.window._project_setup_generation += 1
        self.generation = self.window._project_setup_generation
        self.stop = Event()
        self.expected = deepcopy(self.project.manifest.to_mapping())

        self.stamps = self.open_stamps()
        self.buffers = {item_id: BufferText(editor.toPlainText(), revision)
                   for editor, (item_id, revision) in self.stamps.items()}

        self.run = self.bridge = None
        if self.use_retrieval:
            self.bridge = AutoWriterContextReview(self.provider.host + " / " + self.provider.model, is_current=self.current,
                is_cancelled=self.cancelled, cancel=self.window.cancel_project_setup, parent=self.window,
                excludable_kinds=frozenset({"scene", "note"}),
                review_title=ProjectBriefDialog.tr("Review planning context"),
                extra_summary=ProjectBriefDialog.language_caption(self.language))
            self.run = PlanningRetrievalRun(self.project, AppSettings._default_settings_path().parent,
                self.window.settings.ollama_context_length, self.brief, self.buffers, review=self.bridge.review,
                is_cancelled=self.cancelled, require_complete=True)

    def begin(self):
        self.window._project_setup_cancel_event = self.stop
        self.window._set_project_busy(True)
        if self.window._project_setup_cancel_action is not None:
            self.window._project_setup_cancel_action.setEnabled(True)
        if self.brief_dialog is not None:
            self.brief_dialog.set_autopilot_running(True)
        self.queue(self.plan_work, self.plan_ready)

    def unchanged(self):
        return (self.project is self.window.project and self.project_generation == self.window._project_generation
                and self.settings_generation == self.window._settings_generation and self.window.settings.ai_enabled
                and (self.brief_dialog is None or (self.brief_dialog is self.window._project_setup_brief_dialog
                                              and self.brief == self.brief_dialog.brief())))

    def open_stamps(self):
        return {editor: (binding.item_id, editor.revision)
                for editor, binding in self.window._project_documents.items()
                if binding.project is self.project and binding.kind in {"scene", "note"}
                and self.window.tabs.indexOf(editor) >= 0}

    def cancelled(self):
        return (self.stop.is_set() or self.generation != self.window._project_setup_generation
                or self.project is not self.window.project or self.project_generation != self.window._project_generation
                or self.settings_generation != self.window._settings_generation)

    def current(self):
        return not self.cancelled() and self.unchanged() and self.open_stamps() == self.stamps

    def release(self):
        if self.bridge is not None:
            self.bridge.deleteLater()
        if self.generation != self.window._project_setup_generation:
            return
        self.window._project_setup_worker = None
        self.window._project_setup_cancel_event = None
        self.window._set_project_busy(False)
        if self.window._project_setup_cancel_action is not None:
            self.window._project_setup_cancel_action.setEnabled(False)
        if self.brief_dialog is not None and not self.brief_dialog.autopilot_applied:
            self.brief_dialog.set_autopilot_running(False)

    def failed(self, error):
        show = self.current()
        self.release()
        if show:
            QMessageBox.warning(self.window, SetupProposalReview.tr("Setup additions were not applied"), str(error))

    def queue(self, work, completed):
        worker = FunctionWorker(work)
        self.window._project_setup_worker = worker
        self.window._track_worker(worker)

        def ready(result):
            if self.current():
                completed(result)
            else:
                self.release()

        worker.signals.finished.connect(ready, Qt.ConnectionType.QueuedConnection)
        worker.signals.failed.connect(self.failed, Qt.ConnectionType.QueuedConnection)
        self.window.thread_pool.start(worker)

    def verify(self, capture):
        capture.verify_current(self.buffers, is_cancelled=self.cancelled)
        if self.run is not None:
            self.run.verify()

    def persist(self, proposal, drafts, capture):
        if not self.current():
            self.release()
            return
        if self.window._project_setup_cancel_action is not None:
            self.window._project_setup_cancel_action.setEnabled(False)
        if self.brief_dialog is not None:
            self.brief_dialog.set_applying(SetupProposalReview.tr("Creating a snapshot and applying the reviewed setup…"))

        def snapshot_work():
            self.verify(capture)
            scenes = [source for source in capture.sources if source.kind == "scene"]
            documents = {source.id: source.text for source in capture.sources if source.kind in {"scene", "note"}}
            store = RevisionStore(self.project.root / ".utexteditor" / "revisions")
            store.create("Before reviewed project setup", structure=self.expected,
                         scene_order=[source.id for source in scenes],
                         scene_titles={source.id: source.title for source in scenes}, documents=documents)
            self.verify(capture)

        def apply_after_snapshot(_unused):
            def work():
                self.verify(capture)
                return self.project.apply_setup_proposal(proposal, self.expected, drafts=drafts)

            def applied(_result):
                if self.brief_dialog is not None:
                    self.brief_dialog.autopilot_applied = True
                    self.brief_dialog.accept()
                self.release()
                self.window._project_generation += 1
                self.window._refresh_project_view()
                self.window.statusBar().showMessage(SetupProposalReview.tr("Reviewed project additions saved."), 12000)

            # The additive transaction has committed when its callback arrives.
            # Do not misreport it as discarded just because an editor was typed in.
            worker = FunctionWorker(work)
            self.window._project_setup_worker = worker
            self.window._track_worker(worker)
            worker.signals.finished.connect(applied, Qt.ConnectionType.QueuedConnection)
            worker.signals.failed.connect(self.failed, Qt.ConnectionType.QueuedConnection)
            self.window.thread_pool.start(worker)

        self.queue(snapshot_work, apply_after_snapshot)

    def plan_ready(self, response):
        capture, proposal = response
        review = SetupProposalReview(proposal, self.language, self.window)
        accepted = review.exec() == QDialog.DialogCode.Accepted
        if not accepted or not self.current():
            review.deleteLater()
            self.release()
            return
        try:
            approved = review.approved()
        except ProjectError as error:
            self.failed(error)
            return
        finally:
            review.deleteLater()
        if not self.auto:
            self.persist(approved, None, capture)
            return

        def draft_work():
            self.verify(capture)
            try:
                return draft_reviewed_setup(self.provider, approved, self.brief, language=self.language, temperature=self.temperature,
                                            is_cancelled=self.cancelled, retrieval=self.run)
            finally:
                self.verify(capture)

        def drafts_ready(drafts):
            preview = SetupDraftReview(approved, drafts, self.window)
            use = preview.exec() == QDialog.DialogCode.Accepted
            preview.deleteLater()
            if not use or not self.current():
                self.release()
                return
            self.persist(approved, drafts, capture)

        self.window.statusBar().showMessage(SetupProposalReview.tr("Drafting the approved scenes…"))
        self.queue(draft_work, drafts_ready)

    def plan_work(self):
        capture = capture_project_sources(self.project, self.buffers, is_cancelled=self.cancelled)
        if not capture.complete:
            raise ProjectError("A complete project snapshot is required before applying setup proposals.")
        outline = self.window._project_outline_metadata(self.project, complete=True)
        try:
            proposal = generate_setup_proposal(self.provider, self.brief, self.temperature, language=self.language, outline=outline,
                                               character_context=project_planning_context(self.project), retrieval=self.run)
            return capture, proposal
        finally:
            self.verify(capture)
