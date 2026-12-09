"""Smoke-test the installed editor, including the packaged icon and translators."""

import os
from importlib.metadata import distribution
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PySide6.QtCore import QTimer, QTranslator
from PySide6.QtWidgets import QApplication

from app import main
from app.settings.settings import AppSettings


def smoke() -> None:
    installed = distribution("utexteditor")
    entry = next(
        point for point in installed.entry_points
        if point.group == "console_scripts" and point.name == "utexteditor"
    )
    assert entry.load() is main.main
    resources = Path(main.__file__).resolve().parent / "resources"
    assert resources.joinpath("icon.svg").is_file()
    for language in ("en", "uk"):
        catalog = resources / "translations" / f"utexteditor_{language}.qm"
        assert QTranslator().load(str(catalog)), f"Could not load {catalog}"

    shown = False
    original_show = main.MainWindow.show

    def show_and_finish(window: main.MainWindow) -> None:
        nonlocal shown
        original_show(window)
        shown = window.isVisible()
        QTimer.singleShot(0, QApplication.instance().quit)

    with TemporaryDirectory(prefix="utexteditor-smoke-") as tmp:
        settings = Path(tmp) / "settings.yaml"
        settings.write_text("ai_enabled: false\n", encoding="utf-8")
        config = {"XDG_CONFIG_HOME": tmp, "XDG_DATA_HOME": tmp}
        with (
            patch.dict(os.environ, config),
            patch.object(AppSettings, "_default_settings_path", return_value=settings),
            patch.object(main.MainWindow, "show", show_and_finish),
        ):
            assert entry.load()() == 0
    assert shown, "The installed entry point did not show the main window"


if __name__ == "__main__":
    smoke()
