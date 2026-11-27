"""Быстрый smoke-тест ядра (без Qt). Запуск: python -m tests.smoke_core"""
import time

import numpy as np

from coverforge.document import Document, FillLayer, RasterLayer, ShapeLayer, TextLayer
from coverforge.fonts import FontManager
from coverforge.textrender import default_font_path


def main():
    t0 = time.time()
    doc = Document(3000, 3000, (10, 10, 14, 255))
    bg = FillLayer((8, 8, 12, 255))
    bg.fill_type = "gradient"
    bg.color1 = (20, 16, 40, 255)
    bg.color2 = (70, 30, 90, 255)
    bg.angle = 130
    doc.add(bg)

    rng = np.random.default_rng(1)
    arr = rng.integers(0, 255, (1200, 1600, 4), dtype=np.uint8)
    arr[..., 3] = 255
    r = RasterLayer(arr, "Фото")
    doc.add(r)

    sh = ShapeLayer("rect", 200, 200, 800, 300)
    sh.radius = 40
    sh.fill_color = [124, 92, 255, 255]
    doc.add(sh)

    txt = TextLayer("ТВОЙ ТРЕК\n2026", 1500, 1500)
    txt.font_path = default_font_path()
    txt.font_family = "Arial"
    txt.font_size = 260
    txt.bold = True
    txt.shadow = True
    txt.shadow_blur = 25
    txt.letter_spacing = 6
    txt.rotation = -3
    doc.add(txt)

    assert default_font_path(), "Не найден системный шрифт"

    t = time.time()
    preview = doc.render(0.3)
    print("preview 900px:", preview.shape, "%.0f ms" % ((time.time() - t) * 1000))

    # коррекции и эффекты
    r.adjust["contrast"] = 25
    r.adjust["saturation"] = 30
    r.effects.append({"id": "e1", "type": "vignette", "enabled": True,
                      "amount": 40, "radius": 50, "softness": 50, "color": [0, 0, 0, 255]})
    r.effects.append({"id": "e2", "type": "grain", "enabled": True, "amount": 20, "size": 1})
    r.touch()
    t = time.time()
    preview = doc.render(0.3)
    print("with adjust+effects:", "%.0f ms" % ((time.time() - t) * 1000), "max", int(preview.max()))

    t = time.time()
    full = doc.render(1.0)
    print("full 3000px:", full.shape, "%.0f ms" % ((time.time() - t) * 1000))

    # операции с документом
    doc.crop(100, 100, 2000, 2000)
    assert doc.width == 2000 and doc.height == 2000
    doc.rotate90(True)
    assert (doc.width, doc.height) == (2000, 2000)
    d2 = doc.clone if False else None

    # слияние
    assert doc.merge_down(doc.layers[-1].id)
    # кисть через stamp_mask
    from PIL import Image
    from coverforge.utils import stamp_mask
    m = Image.new("L", (doc.width, doc.height), 0)
    stamp_mask(m, 500, 500, 120, 0.5)
    assert np.array(m).max() > 0

    # шрифты
    fm = FontManager()
    t = time.time()
    n = fm.refresh()
    print(f"fonts: {n} за {time.time() - t:.1f} c, семейств: {len(fm.families())}")
    e = fm.resolve("Arial", True, False)
    print("Arial bold ->", e.path if e else None)
    print("OK, всего %.1f c" % (time.time() - t0))


if __name__ == "__main__":
    main()
