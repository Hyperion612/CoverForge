"""Снимок интерфейса для проверки вёрстки."""
import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("COVERFORGE_NO_GPU", "1")

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

from coverforge.fonts import FontManager
from coverforge.mainwindow import MainWindow
from coverforge.theme import apply_theme


def main():
    app = QApplication([])
    apply_theme(app)
    fm = FontManager()
    fm.refresh()
    w = MainWindow(fm)
    w.resize(1500, 950)
    w.show()

    def shots():
        w.schedule_render(False)
        w._render_tick()
        app.processEvents()
        w.grab().save("shot_layers.png")
        w.tabs.setCurrentWidget(w.props_panel)
        app.processEvents()
        w.grab().save("shot_props.png")
        w.tabs.setCurrentWidget(w.fonts_panel)
        app.processEvents()
        w.grab().save("shot_fonts.png")
        w.tabs.setCurrentWidget(w.effects_panel)
        app.processEvents()
        w.grab().save("shot_effects.png")
        w._dirty = False
        app.quit()

    QTimer.singleShot(600, shots)
    app.exec()


if __name__ == "__main__":
    main()
