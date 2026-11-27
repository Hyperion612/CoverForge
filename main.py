"""Точка входа CoverForge."""
from __future__ import annotations

import os
import sys


def _enable_hidpi():
    # Qt6 включает HiDPI автоматически; оставляем хук для старых сборок
    os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")


def main() -> int:
    _enable_hidpi()
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("CoverForge.Studio.1")
        except Exception:
            pass

    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QFontDatabase

    from coverforge.config import APP_NAME, APP_ORG, APP_VERSION
    from coverforge.fonts import FontManager
    from coverforge.mainwindow import MainWindow
    from coverforge.theme import apply_theme

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(APP_ORG)
    app.setApplicationVersion(APP_VERSION)
    apply_theme(app)

    # Сканируем шрифты (первый запуск ~1–2 с, дальше — кэш)
    fm = FontManager()
    fm.refresh()
    for entry in fm.entries:
        if entry.source == "custom":
            QFontDatabase.addApplicationFont(entry.path)

    win = MainWindow(fm)
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
