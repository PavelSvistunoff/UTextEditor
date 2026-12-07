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
    language = window._project_writing_language(brief)
    settings_generation, project_generation = window._settings_generation, window._project_generation
    provider, temperature = window.provider, window.settings.temperature

    def unchanged():
        return (project is window.project and project_generation == window._project_generation
                and settings_generation == window._settings_generation and window.settings.ai_enabled
                and (brief_dialog is None or (brief_dialog is window._project_setup_brief_dialog
                                              and brief == brief_dialog.brief())))

    if use_retrieval and window.settings.ollama_context_length <= 0:
        window.statusBar().showMessage(ProjectBriefDialog.tr(
            "Set an explicit Ollama token window before using planning retrieval."), 8000)
        return
    confirm = ProjectBriefDialog.language_caption(language) + "\n\n" + format_qt(SetupProposalReview.tr(
        "Send the brief, outline and compact character summary to %1 using %2? "
        "Nothing is applied until you approve the additions."
    ), provider.host, provider.model)
    if use_retrieval:
        confirm += "\n\n" + SetupProposalReview.tr("Retrieved passages will be reviewed before every request.")
    if auto:
        confirm += "\n\n" + SetupProposalReview.tr("Auto-pilot drafts only the scenes you approve.")
    if QMessageBox.question(window, SetupProposalReview.tr("Confirm structured setup"), confirm,
                            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
                            QMessageBox.StandardButton.Cancel) != QMessageBox.StandardButton.Yes:
        return
    if not unchanged() or window._project_busy:
        return

    window._project_setup_generation += 1
    generation = window._project_setup_generation
    stop = Event()
    expected = deepcopy(project.manifest.to_mapping())

    def open_stamps():
        return {editor: (binding.item_id, editor.revision)
                for editor, binding in window._project_documents.items()
                if binding.project is project and binding.kind in {"scene", "note"}
                and window.tabs.indexOf(editor) >= 0}

    stamps = open_stamps()
    buffers = {item_id: BufferText(editor.toPlainText(), revision)
               for editor, (item_id, revision) in stamps.items()}

    def cancelled():
        return (stop.is_set() or generation != window._project_setup_generation
                or project is not window.project or project_generation != window._project_generation
                or settings_generation != window._settings_generation)

    def current():
        return not cancelled() and unchanged() and open_stamps() == stamps

    run = bridge = None
    if use_retrieval:
        bridge = AutoWriterContextReview(provider.host + " / " + provider.model, is_current=current,
            is_cancelled=cancelled, cancel=window.cancel_project_setup, parent=window,
            excludable_kinds=frozenset({"scene", "note"}),
            review_title=ProjectBriefDialog.tr("Review planning context"),
            extra_summary=ProjectBriefDialog.language_caption(language))
        run = PlanningRetrievalRun(project, AppSettings._default_settings_path().parent,
            window.settings.ollama_context_length, brief, buffers, review=bridge.review,
            is_cancelled=cancelled, require_complete=True)

    def release():
        if bridge is not None:
            bridge.deleteLater()
        if generation != window._project_setup_generation:
            return
        window._project_setup_worker = None
        window._project_setup_cancel_event = None
        window._set_project_busy(False)
        if window._project_setup_cancel_action is not None:
            window._project_setup_cancel_action.setEnabled(False)
        if brief_dialog is not None and not brief_dialog.autopilot_applied:
            brief_dialog.set_autopilot_running(False)

    def failed(error):
        show = current()
        release()
        if show:
            QMessageBox.warning(window, SetupProposalReview.tr("Setup additions were not applied"), str(error))

    def queue(work, completed):
        worker = FunctionWorker(work)
        window._project_setup_worker = worker
        window._track_worker(worker)

        def ready(result):
            if current():
                completed(result)
            else:
                release()

        worker.signals.finished.connect(ready, Qt.ConnectionType.QueuedConnection)
        worker.signals.failed.connect(failed, Qt.ConnectionType.QueuedConnection)
        window.thread_pool.start(worker)

    def verify(capture):
        capture.verify_current(buffers, is_cancelled=cancelled)
        if run is not None:
            run.verify()

    def persist(proposal, drafts, capture):
        if not current():
            release()
            return
        if window._project_setup_cancel_action is not None:
            window._project_setup_cancel_action.setEnabled(False)
        if brief_dialog is not None:
            brief_dialog.set_applying(SetupProposalReview.tr("Creating a snapshot and applying the reviewed setup…"))

        def snapshot_work():
            verify(capture)
            scenes = [source for source in capture.sources if source.kind == "scene"]
            documents = {source.id: source.text for source in capture.sources if source.kind in {"scene", "note"}}
            store = RevisionStore(project.root / ".utexteditor" / "revisions")
            store.create("Before reviewed project setup", structure=expected,
                         scene_order=[source.id for source in scenes],
                         scene_titles={source.id: source.title for source in scenes}, documents=documents)
            verify(capture)

        def apply_after_snapshot(_unused):
            def work():
                verify(capture)
                return project.apply_setup_proposal(proposal, expected, drafts=drafts)

            def applied(_result):
                if brief_dialog is not None:
                    brief_dialog.autopilot_applied = True
                    brief_dialog.accept()
                release()
                window._project_generation += 1
                window._refresh_project_view()
                window.statusBar().showMessage(SetupProposalReview.tr("Reviewed project additions saved."), 12000)

            # The additive transaction has committed when its callback arrives.
            # Do not misreport it as discarded just because an editor was typed in.
            worker = FunctionWorker(work)
            window._project_setup_worker = worker
            window._track_worker(worker)
            worker.signals.finished.connect(applied, Qt.ConnectionType.QueuedConnection)
            worker.signals.failed.connect(failed, Qt.ConnectionType.QueuedConnection)
            window.thread_pool.start(worker)

        queue(snapshot_work, apply_after_snapshot)

    def plan_ready(response):
        capture, proposal = response
        review = SetupProposalReview(proposal, language, window)
        accepted = review.exec() == QDialog.DialogCode.Accepted
        if not accepted or not current():
            review.deleteLater()
            release()
            return
        try:
            approved = review.approved()
        except ProjectError as error:
            failed(error)
            return
        finally:
            review.deleteLater()
        if not auto:
            persist(approved, None, capture)
            return

        def draft_work():
            verify(capture)
            try:
                return draft_reviewed_setup(provider, approved, brief, language=language, temperature=temperature,
                                            is_cancelled=cancelled, retrieval=run)
            finally:
                verify(capture)

        def drafts_ready(drafts):
            preview = SetupDraftReview(approved, drafts, window)
            use = preview.exec() == QDialog.DialogCode.Accepted
            preview.deleteLater()
            if not use or not current():
                release()
                return
            persist(approved, drafts, capture)

        window.statusBar().showMessage(SetupProposalReview.tr("Drafting the approved scenes…"))
        queue(draft_work, drafts_ready)

    def plan_work():
        capture = capture_project_sources(project, buffers, is_cancelled=cancelled)
        if not capture.complete:
            raise ProjectError("A complete project snapshot is required before applying setup proposals.")
        outline = window._project_outline_metadata(project, complete=True)
        try:
            proposal = generate_setup_proposal(provider, brief, temperature, language=language, outline=outline,
                                               character_context=project_planning_context(project), retrieval=run)
            return capture, proposal
        finally:
            verify(capture)

    window._project_setup_cancel_event = stop
    window._set_project_busy(True)
    if window._project_setup_cancel_action is not None:
        window._project_setup_cancel_action.setEnabled(True)
    if brief_dialog is not None:
        brief_dialog.set_autopilot_running(True)
    queue(plan_work, plan_ready)
