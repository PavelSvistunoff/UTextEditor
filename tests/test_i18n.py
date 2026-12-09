import os
import re
from pathlib import Path
import xml.etree.ElementTree as ET
from unittest.mock import patch

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import QApplication, QDialog, QDialogButtonBox

from app.i18n import format_qt, install_translation, resolve_ui_language
from app.settings.settings import AppSettings
from app.ui.settings_dialog import SettingsDialog
from app.project import Project, WordCount
from app.document.writing_goals import WritingGoalStore
from app.document.file_manager import BinaryTextError
from app.ui.project_view import ProjectView
from app.ui.main_window import MainWindow
from app.ui.revision_history_dialog import RevisionHistoryDialog
from app.ui.writing_goal_dialog import WritingGoalDialog
from app.ui.ai_context_disclosure import AIContextDisclosure


@pytest.fixture(scope="module")
def application():
    return QApplication.instance() or QApplication([])


@pytest.mark.parametrize(
    ("selection", "system", "expected"),
    [
        ("en", ["uk_UA"], "en"),
        ("uk", ["en_US"], "uk"),
        ("system", ["uk_UA"], "uk"),
        ("system", ["en-GB"], "en"),
        ("system", ["fr_FR"], "en"),
        ("invalid", ["uk"], "uk"),
        ("invalid", ["fr"], "en"),
        (["uk"], ["fr"], "en"),
    ],
)
def test_ui_language_resolution(selection, system, expected):
    assert resolve_ui_language(selection, system) == expected


def test_interface_translator_includes_standard_qt_buttons_and_resets_them_for_english(application):
    language, translator = install_translation(application, "uk")
    try:
        assert language == "uk"
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel | QDialogButtonBox.StandardButton.Close)
        assert "Скасувати" in buttons.button(QDialogButtonBox.StandardButton.Cancel).text().replace("&", "")
        assert "Закрити" in buttons.button(QDialogButtonBox.StandardButton.Close).text().replace("&", "")
    finally:
        application.removeTranslator(translator)
    _, english = install_translation(application, "en")
    try:
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
        assert buttons.button(QDialogButtonBox.StandardButton.Cancel).text().replace("&", "") == "Cancel"
    finally:
        application.removeTranslator(english)


def test_document_open_errors_are_translated_without_masking_other_errors(application):
    language, translator = install_translation(application, "uk")
    assert language == "uk"
    class Context:
        tr = staticmethod(MainWindow.tr)

    try:
        binary_error = BinaryTextError("binary detail %1")
        decode_error = UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid")
        binary = MainWindow._document_open_error_message(Context(), binary_error)
        invalid = MainWindow._document_open_error_message(Context(), decode_error)
        assert "двійкові дані" in binary
        assert "коректним текстом UTF-8" in invalid
        assert str(binary_error) in binary
        assert str(decode_error) in invalid
        assert MainWindow._document_open_error_message(Context(), OSError("disk detail")) == "disk detail"
    finally:
        application.removeTranslator(translator)


def test_missing_document_error_includes_translated_category_and_original_details(application, tmp_path):
    from app.document.file_manager import FileManager

    path = tmp_path / "missing %1.txt"
    with pytest.raises(FileNotFoundError) as raised:
        FileManager().open(path)
    language, translator = install_translation(application, "uk")
    assert language == "uk"
    try:
        class Context:
            tr = staticmethod(MainWindow.tr)

        message = MainWindow._document_open_error_message(Context(), raised.value)
        assert "Файл не знайдено" in message
        assert str(raised.value) in message
        assert Path(raised.value.filename) == path
        # FileNotFoundError displays a repr; Windows path separators are escaped.
        assert repr(raised.value.filename) in message
    finally:
        application.removeTranslator(translator)


def test_ukrainian_catalog_translations_and_placeholders_are_complete():
    catalog = Path(__file__).parents[1] / "translations" / "utexteditor_uk.ts"
    root = ET.parse(catalog).getroot()
    placeholders = re.compile(r"%n|%[1-9]\d*|\{[A-Za-z_][A-Za-z0-9_]*\}")

    for message in root.findall(".//message"):
        source = message.findtext("source", "")
        translation = message.find("translation")
        assert translation is not None
        if translation.get("type") in {"vanished", "obsolete"}:
            continue
        assert translation.get("type") != "unfinished"
        expected = sorted(placeholders.findall(source))
        forms = translation.findall("numerusform") or [translation]
        for form in forms:
            assert sorted(placeholders.findall(form.text or "")) == expected, source


def test_qt_placeholder_formatting_preserves_placeholder_like_user_text():
    assert format_qt("%1 — %2", "%2 manuscript", 3) == "%2 manuscript — 3"


@pytest.mark.parametrize("button,result", [
    (QDialogButtonBox.StandardButton.Yes, QDialog.DialogCode.Accepted),
    (QDialogButtonBox.StandardButton.No, QDialog.DialogCode.Rejected),
])
def test_ai_disclosure_shows_destination_and_explicit_choice(application, button, result):
    dialog = AIContextDisclosure("https://remote.example:11434")
    assert not dialog.isModal()
    assert "https://remote.example:11434" in dialog.message.text()
    assert "document text" in dialog.message.text()
    assert "reference notes" in dialog.message.text()
    dialog.buttons.button(button).click()
    assert dialog.result() == result


def test_translation_catalog_loads_and_translates_interface(application):
    language, translator = install_translation(application, "uk")
    try:
        assert language == "uk"
        assert translator is not None
        assert QCoreApplication.translate("MainWindow", "Project") == "Проєкт"
        assert QCoreApplication.translate("MainWindow", "Reveal Current Document in Project") == "Показати поточний документ у проєкті"
        assert QCoreApplication.translate("AIActivityPanel", "AI activity") == "Активність ШІ"
        assert QCoreApplication.translate("AIActivityPanel", "Discarded: context changed") == "Відхилено: контекст змінився"
        assert QCoreApplication.translate("MainWindow", "Uncatalogued text") == "Uncatalogued text"
        view = ProjectView()
        assert view._count_label("Сцена", WordCount(1, True)) == "Сцена — 1 слово"
        assert view._count_label("Сцена", WordCount(3, True)) == "Сцена — 3 слова"
        assert view._count_label("Сцена", WordCount(5, True)) == "Сцена — 5 слів"
        assert view._translate_context_action("Find Scenes Mentioning Character…") == "Знайти сцени зі згадкою персонажа…"
        assert view._translate_context_action("New Character…") == "Новий персонаж…"
        view.close()
    finally:
        application.removeTranslator(translator)


def test_english_catalog_provides_correct_numerus_forms(application):
    language, translator = install_translation(application, "en")
    try:
        view = ProjectView()
        assert language == "en"
        assert view._count_label("Scene", WordCount(1, True)) == "Scene — 1 word"
        assert view._count_label("Scene", WordCount(2, True)) == "Scene — 2 words"
        view.close()
    finally:
        if translator is not None:
            application.removeTranslator(translator)


@pytest.mark.parametrize("language", ["en", "uk"])
def test_character_filter_uses_identity_in_each_language(application, tmp_path, language):
    _, translator = install_translation(application, language)
    try:
        project = Project.create(tmp_path / "novel", "Novel")
        project.add_character("Mara")
        project.add_character("Ivo")
        view = ProjectView()
        count = WordCount(0, True)
        view.show_project(project, {}, {}, count)
        group = view.topLevelItem(0).child(view.topLevelItem(0).childCount() - 1)
        view.filter_characters("mara")
        assert not group.child(0).isHidden() and group.child(1).isHidden()
        view.filter_characters("missing")
        assert group.isHidden()
        view.show_project(project, {}, {}, count)
        group = view.topLevelItem(0).child(view.topLevelItem(0).childCount() - 1)
        assert group.isHidden()
        view.filter_characters("")
        assert not group.isHidden() and all(not group.child(i).isHidden() for i in range(2))
        view.close()
    finally:
        if translator is not None:
            application.removeTranslator(translator)


def test_window_recovers_from_invalid_writing_goal_progress(application, tmp_path, monkeypatch):
    path = tmp_path / "writing-goals.json"
    path.write_text('{"progress": [1]}', encoding="utf-8")
    monkeypatch.setattr(AppSettings, "load", classmethod(lambda cls: cls()))
    window = MainWindow(writing_goal_store=WritingGoalStore(path))
    assert window.writing_goals.target == 0
    assert "progress" in window._writing_goal_load_error
    assert path.read_text(encoding="utf-8") == '{"progress": [1]}'
    window.close()


def test_missing_translation_resource_falls_back_to_english(application, monkeypatch, tmp_path):
    import app.i18n as i18n

    _, previous = install_translation(application, "uk")
    application.removeTranslator(previous)
    monkeypatch.setattr(i18n, "TRANSLATION_DIR", tmp_path)
    language, translator = install_translation(application, "uk")
    assert language == "en"
    assert translator is None
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
    assert buttons.button(QDialogButtonBox.StandardButton.Cancel).text().replace("&", "") == "Cancel"


def test_settings_dialog_persists_language_code_separately(application):
    settings = AppSettings(language="English", ui_language="uk")
    dialog = SettingsDialog(settings)
    dialog.ui_language.setCurrentIndex(dialog.ui_language.findData("en"))
    dialog.language.setCurrentIndex(dialog.language.findData("Ukrainian"))

    dialog.accept()

    assert settings.ui_language == "en"
    assert settings.language == "Ukrainian"
    assert dialog.ui_language.itemData(0) == "system"
    assert dialog.ui_language.itemText(1) == "English"
    assert dialog.ui_language.itemText(2) == "Українська"
    dialog.close()


def test_settings_dialog_uses_loaded_ukrainian_catalog(application):
    language, translator = install_translation(application, "uk")
    try:
        dialog = SettingsDialog(AppSettings())
        assert language == "uk"
        assert dialog.windowTitle() == "Налаштування ШІ"
        assert dialog.ui_language.itemText(0) == "Мова системи"
        assert dialog.ollama_context_length.text() == "Типове значення сервера"
        dialog.close()
    finally:
        application.removeTranslator(translator)


def test_settings_context_window_accept_cancel_and_reset(application):
    settings = AppSettings(ollama_context_length=4096)
    dialog = SettingsDialog(settings)
    dialog.ollama_context_length.setValue(8192)
    dialog.reject()
    assert settings.ollama_context_length == 4096
    dialog = SettingsDialog(settings)
    dialog.ollama_context_length.setValue(8192)
    dialog.accept()
    assert settings.ollama_context_length == 8192
    dialog = SettingsDialog(settings)
    dialog._reset_to_defaults()
    assert dialog.ollama_context_length.value() == 0
    assert settings.ollama_context_length == 8192
    dialog.accept()
    assert settings.ollama_context_length == 0
    dialog.close()


def test_retrieval_maintenance_controls_are_localized(application, tmp_path):
    from app.ui.retrieval_index_dialog import RetrievalIndexDialog

    project = Project.create(tmp_path / "novel", "Novel")
    _, translator = install_translation(application, "uk")
    try:
        dialog = RetrievalIndexDialog(project, tmp_path / "cache", is_current=lambda: True)
        assert dialog.windowTitle() == "Індекс пошуку контексту"
        assert dialog.refresh_button.text() == "Оновити"
        assert dialog.delete_button.text() == "Видалити кеш"
        assert MainWindow.tr("Retrieval Index…") == "Індекс пошуку контексту…"
        dialog.close()
    finally:
        application.removeTranslator(translator)


def test_goal_and_revision_workflows_use_ukrainian_catalog(application):
    _, translator = install_translation(application, "uk")
    try:
        goal = WritingGoalDialog(100, "new_words")
        assert goal.scope.currentText() == "Слова, написані сьогодні"
        assert goal.values() == (100, "new_words")
        history = RevisionHistoryDialog()
        history.set_snapshots((), ())
        assert history.status.text() == "Знімків редакцій ще немає."
        goal.close()
        history.close()
    finally:
        application.removeTranslator(translator)


def test_main_window_installs_saved_language_before_building_menus(
    application, monkeypatch, tmp_path
):
    settings_path = tmp_path / "settings.yaml"
    AppSettings(ui_language="uk").save(settings_path)
    monkeypatch.setattr(
        AppSettings,
        "_default_settings_path",
        staticmethod(lambda: settings_path),
    )
    with patch("app.ui.main_window.OllamaClient.check_connection", return_value=True):
        window = MainWindow()
    try:
        assert window.menuBar().actions()[0].text() == "Файл"
        assert window.menuBar().actions()[4].text() == "Проєкт"
        assert window.menuBar().actions()[-1].text() == "Налаштування"
        language_menu = window.menuBar().actions()[-1].menu().actions()[0].menu()
        assert [action.text() for action in language_menu.actions()] == [
            "Мова системи", "English", "Українська"
        ]
    finally:
        translator = window._ui_translator
        window.close()
        if translator is not None:
            application.removeTranslator(translator)
        assert QCoreApplication.translate("MainWindow", "Project") == "Project"


def test_settings_menu_persists_language_choice_and_requires_restart(
    application, monkeypatch, tmp_path
):
    settings_path = tmp_path / "settings.yaml"
    AppSettings(ui_language="en").save(settings_path)
    monkeypatch.setattr(
        AppSettings,
        "_default_settings_path",
        staticmethod(lambda: settings_path),
    )
    with patch("app.ui.main_window.OllamaClient.check_connection", return_value=True):
        window = MainWindow()
    with patch("app.ui.main_window.QMessageBox.information") as show_information:
        window._ui_language_actions["uk"].trigger()
    try:
        assert AppSettings.load(settings_path).ui_language == "uk"
        assert window.settings.ui_language == "uk"
        assert window._ui_language_actions["uk"].isChecked()
        show_information.assert_called_once()
        assert "restart" in show_information.call_args.args[2].lower()
    finally:
        translator = window._ui_translator
        window.close()
        if translator is not None:
            application.removeTranslator(translator)


def test_settings_menu_restores_selection_when_language_cannot_be_saved(
    application, monkeypatch, tmp_path
):
    monkeypatch.setattr(
        AppSettings,
        "_default_settings_path",
        staticmethod(lambda: tmp_path / "settings.yaml"),
    )
    AppSettings(ui_language="en").save(tmp_path / "settings.yaml")
    with patch("app.ui.main_window.OllamaClient.check_connection", return_value=True):
        window = MainWindow()

    def fail_save():
        raise OSError("read only")

    monkeypatch.setattr(window.settings, "save", fail_save)
    with patch("app.ui.main_window.QMessageBox.warning") as show_warning:
        window._ui_language_actions["uk"].trigger()
    try:
        assert window.settings.ui_language == "en"
        assert window._ui_language_actions["en"].isChecked()
        assert not window._ui_language_actions["uk"].isChecked()
        show_warning.assert_called_once()
    finally:
        translator = window._ui_translator
        window.close()
        if translator is not None:
            application.removeTranslator(translator)
