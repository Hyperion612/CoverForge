"""Headless-проверка интерфейса CoverForge (offscreen)."""
import os
import tempfile
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("COVERFORGE_NO_GPU", "1")

import numpy as np
from PIL import Image
from PySide6.QtCore import QRectF
from PySide6.QtWidgets import QApplication

from coverforge.fonts import FontManager
from coverforge.mainwindow import MainWindow
from coverforge.project import load_project, save_project
from coverforge.theme import apply_theme


def main():
    app = QApplication([])
    apply_theme(app)
    fm = FontManager()
    t = time.time()
    fm.refresh()
    print("fonts:", len(fm.entries), "in %.2fs" % (time.time() - t))

    w = MainWindow(fm)
    w.resize(1400, 900)
    w.show()
    app.processEvents()
    print("layers:", [l.name for l in w.doc.layers])

    w._render_tick()
    app.processEvents()
    assert w.canvas._preview_arr is not None
    print("preview:", w.canvas._preview_arr.shape, "scale", round(w.canvas.preview_scale, 3))

    # инструменты
    for key, *_ in __import__("coverforge.canvas", fromlist=["TOOLS"]).TOOLS:
        w.set_tool(key)
        app.processEvents()
        assert w.canvas.tool == key
    w.set_tool("move")

    # текст
    n0 = len(w.doc.layers)
    w.add_text_at(900, 900)
    app.processEvents()
    w._render_tick()
    assert len(w.doc.layers) == n0 + 1
    w.update_layer(size=260, letter_spacing=8, shadow=True)
    w.update_layer(bold=True)
    app.processEvents()
    w._render_tick()

    # фигура
    w.add_shape("star", QRectF(200, 200, 600, 600))
    app.processEvents()
    w._render_tick()

    # кисть
    from PIL import Image as PImage
    mask = PImage.new("L", (w.doc.width, w.doc.height), 0)
    from coverforge.utils import stamp_mask
    stamp_mask(mask, 700, 1500, 160, 0.6)
    w.canvas.brush_opacity = 90
    w.apply_stroke(mask, "brush")
    app.processEvents()
    # ластик
    w.apply_stroke(mask, "eraser")
    app.processEvents()
    w._render_tick()

    # коррекция + эффекты
    w.set_adjust("contrast", 25)
    w.set_adjust("saturation", 20)
    w.schedule_render(False)
    w._render_tick()
    w.select_layer(w.doc.layers[1].id)
    w.effects_panel.add_combo.setCurrentIndex(6)
    w.effects_panel._add()
    app.processEvents()
    for e in w.doc.layers[1].effects:
        e["amount"] = 40
    w.doc.layers[1].touch()
    w.schedule_render(False)
    w._render_tick()

    # слои: дублировать/удалить/переместить/объединить
    w.duplicate_layer()
    w.move_layer(1)
    w.delete_layer()
    w.select_layer(w.doc.layers[-1].id)
    w.layers_panel.refresh()

    # обрезка
    w.set_tool("crop")
    w.canvas._crop_rect = QRectF(100, 100, 2200, 1800)
    w.canvas._crop_visible = True
    w._crop_ready_changed(w.canvas._crop_rect)
    w.apply_crop()
    app.processEvents()
    print("after crop:", w.doc.width, w.doc.height)
    assert (w.doc.width, w.doc.height) == (2200, 1800)

    # масштаб холста
    w.doc.resize(1500, 1500)
    w.canvas.refresh_doc_size(reset_view=True)
    w.refresh_ui()
    w.schedule_render(False)
    w._render_tick()

    # поворот/отражение
    w.rotate_doc(True)
    w.flip_doc(True)
    w._render_tick()

    # undo/redo
    before = len(w.doc.layers)
    w.undo(); w.undo(); w.redo()
    app.processEvents()
    w._render_tick()

    # проект
    tmp = tempfile.mkdtemp()
    path = os.path.join(tmp, "test.cfp")
    save_project(w.doc, path)
    doc2 = load_project(path)
    print("project loaded:", len(doc2.layers), "layers,", doc2.width, "x", doc2.height)
    assert len(doc2.layers) == len(w.doc.layers)

    # полный рендер и сохранение PNG
    t = time.time()
    arr = doc2.render(1.0)
    print("full render: %.0f ms" % ((time.time() - t) * 1000), arr.shape)
    out = os.path.join(tmp, "cover.png")
    Image.fromarray(arr, "RGBA").save(out)
    print("png:", os.path.getsize(out) // 1024, "KB")

    # диалоги создаются без ошибок
    from coverforge.dialogs import CanvasSizeDialog, ExportDialog, NewDocDialog
    d1 = NewDocDialog(w); print("new doc:", d1.values())
    d2 = ExportDialog(w.doc, tmp, w); print("export:", d2.values())
    d3 = CanvasSizeDialog(3000, 3000, w); print("canvas size:", d3.values())

    # панели
    w.tabs.setCurrentIndex(2)
    w.adjust_panel.refresh()
    w.tabs.setCurrentIndex(3)
    w.effects_panel.refresh()
    w.tabs.setCurrentIndex(4)
    w.fonts_panel.refresh()
    app.processEvents()
    print("fonts panel items:", w.fonts_panel.list.count())

    w._dirty = False
    w.close()
    print("UI OK")


if __name__ == "__main__":
    main()
