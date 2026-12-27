"""Tests for tools/mds/photo_layers.py — non-model parts only (synthetic image, GrabCut fallback path).
Run: python3 -I -m pytest tools/mds/tests/test_photo_layers.py   (or python3 -I tools/mds/tests/test_photo_layers.py)"""
import json
import sys
import tempfile
import types
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import photo_layers as pl  # noqa: E402


def synth(w=360, h=640):
    """Gradient 'wall' + 'floor' with a solid figure (ellipse head + rectangle body) in the middle."""
    y = np.linspace(0, 1, h)[:, None, None]
    img = np.zeros((h, w, 3), np.float32)
    img[:] = np.where(y < 0.5, [[[150, 150, 160]]], [[[190, 140, 90]]])
    mask = np.zeros((h, w), np.uint8)
    mask[260:560, 140:220] = 255
    yy, xx = np.ogrid[:h, :w]
    mask[((yy - 225) ** 2 / 35 ** 2 + (xx - 180) ** 2 / 28 ** 2) <= 1] = 255
    img[mask > 0] = [20, 25, 40]
    return img.astype(np.uint8), mask


def test_mask_bbox_and_empty():
    _, m = synth()
    x, y, w, h = pl.mask_bbox(m)
    assert (x, y) == (140, 190) and x + w == 220 and y + h == 560
    assert pl.mask_bbox(np.zeros((10, 10), np.uint8)) is None


def test_clean_mask_drops_speckles_and_keep1():
    _, m = synth()
    m2 = m.copy()
    m2[10:13, 10:13] = 255  # speckle
    m2[20:120, 300:340] = 255  # second big blob
    c = pl.clean_mask(m2)
    assert c[11, 11] == 0 and c[50, 320] == 255
    c1 = pl.clean_mask(m2, keep_largest=1)
    assert c1[50, 320] == 0 and c1[400, 180] == 255


def test_plate_removes_subject_and_keeps_background():
    img, m = synth()
    for method in ("inpaint", "blur"):
        plate = pl.make_plate(img, m, method)
        assert plate.shape == img.shape
        # subject (dark navy) replaced by something close to the surroundings
        assert plate[400, 180].mean() > 90, method
        # far background untouched
        assert np.abs(plate[20, 20].astype(int) - img[20, 20].astype(int)).max() <= 2


def test_depth_heuristic_monotonic_and_subject_lift():
    _, m = synth()
    d = pl.depth_heuristic(*m.shape, mask=m)
    assert d.shape == m.shape and d.dtype == np.uint8
    assert d[630, 20] > d[400, 20] > d[50, 20] - 1
    assert d[300, 180] > d[300, 20]  # subject nearer than the wall at the same height


def test_crop_and_fit():
    im = Image.new("RGB", (1920, 1080))
    c = pl.crop_9x16(im)
    assert abs(c.size[0] / c.size[1] - 9 / 16) < 0.01
    f = pl.fit_max_side(Image.new("RGB", (3000, 1500)), 1600)
    assert f.size == (1600, 800)


def test_layers_fallback_end_to_end():
    img, _ = synth()
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "s.png"
        Image.fromarray(img).save(src)
        a = types.SimpleNamespace(image=str(src), out=td, name="t", max_side=800, model="none", fallback=True,
                                  plate="inpaint", depth=True, crop_9x16=False, crop_cx=0.5, quality=80, source="synthetic",
                                  credit="test credit", keep=1)
        meta = pl.cmd_layers(a)
        for k in ("plate.jpg", "subject.webp", "mask.png", "depth.png"):
            assert (Path(td) / f"t_{k}").exists(), k
        sub = Image.open(Path(td) / "t_subject.webp")
        assert sub.mode == "RGBA" and sub.size == (360, 640)
        j = json.loads((Path(td) / "t.json").read_text())
        assert j["method"] == "grabcut-fallback" and j["credit"] == "test credit"
        bx, by, bw, bh = j["subject_bbox"]
        # GrabCut should find the figure roughly where it is
        assert 110 <= bx <= 160 and 150 <= by <= 240 and bw < 160 and bh > 250
        assert meta["head_box_est_norm"][3] > 0


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
            print("ok", n)
