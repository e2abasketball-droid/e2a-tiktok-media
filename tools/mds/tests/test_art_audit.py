"""Tests for tools/mds/mds_art_audit.py on synthetic stills (and one sampled video)."""
import pathlib
import subprocess
import sys

import numpy as np
import pytest
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import mds_art_audit as aa  # noqa: E402

FONTS = aa.pathlib.Path(__file__).resolve().parents[3] / "template/public/fonts/e2a"


def font(size, name="BarlowCondensed-800.woff2"):
    try:
        return ImageFont.truetype(str(FONTS / name), size)
    except Exception:
        return ImageFont.load_default()


@pytest.fixture(scope="module")
def stills(tmp_path_factory):
    d = tmp_path_factory.mktemp("art")
    out = {}
    im = Image.new("RGB", (1080, 1920), "#0B1C3D")
    g = ImageDraw.Draw(im)
    g.text((100, 320), "SECOND READ", font=font(120), fill="#FFFFFF")
    g.rectangle((100, 470, 300, 478), fill="#C9A24D")
    g.text((100, 1300), "The defender helps inside", font=font(60, "BarlowSemiCondensed-600.woff2"), fill="#FFFFFF")
    im.save(d / "clean.png")
    out["clean"] = str(d / "clean.png")
    im = Image.new("RGB", (1080, 1920), "#111111")
    g = ImageDraw.Draw(im)
    for i, c in enumerate(["#00FFEE", "#FF00FF", "#39FF14", "#FF2D2D"]):
        g.rectangle((50 + i * 250, 300, 250 + i * 250, 1700), fill=c)
    im.save(d / "neon.png")
    out["neon"] = str(d / "neon.png")
    x = np.arange(1080)
    v = (20 + (x // 60) * 3).astype(np.uint8)
    arr = np.zeros((1920, 1080, 3), np.uint8)
    arr[...] = v[None, :, None]
    arr[..., 2] = np.clip(v.astype(int) + 25, 0, 255)
    Image.fromarray(arr).save(d / "band.png")
    out["band"] = str(d / "band.png")
    rng = np.random.default_rng(1)
    im = Image.new("RGB", (1080, 1920), "#0B1C3D")
    g = ImageDraw.Draw(im)
    for i in range(45):
        g.text((int(rng.integers(0, 900)), int(rng.integers(0, 1850))), f"STAT {i}", font=font(60, "BarlowSemiCondensed-600.woff2"), fill="#FFFFFF")
    for i in range(30):
        x0, y0 = int(rng.integers(0, 900)), int(rng.integers(0, 1800))
        g.rectangle((x0, y0, x0 + int(rng.integers(50, 400)), y0 + int(rng.integers(50, 400))), outline="#FFFFFF", width=3)
    im.save(d / "clutter.png")
    out["clutter"] = str(d / "clutter.png")
    return out


def crit(rep, k):
    return rep["frames"][0]["criteria"][k]["score"]


def test_clean_frame_passes(stills):
    r = aa.audit([stills["clean"]])
    assert r["summary"]["status"] == "PASS", r["summary"]
    for k in ("palette", "neon", "banding", "saturation", "clutter"):
        assert crit(r, k) >= 85, k


def test_neon_offbrand_fails(stills):
    r = aa.audit([stills["neon"]])
    assert r["summary"]["status"] == "FAIL"
    assert crit(r, "palette") < 30 and crit(r, "neon") < 30 and crit(r, "saturation") < 50
    assert any("red" in x for x in r["frames"][0]["criteria"]["palette"]["reasons"])


def test_banding_detected(stills):
    r = aa.audit([stills["band"]])
    assert crit(r, "banding") < 40
    assert aa.audit([stills["clean"]])["frames"][0]["criteria"]["banding"]["score"] == 100


def test_clutter_detected(stills):
    r = aa.audit([stills["clutter"]])
    assert crit(r, "clutter") < 60
    assert crit(r, "safe_zone") < 80  # text-like marks in the platform UI bands (estimate)


def test_layout_checks(stills):
    lay = {"boxes": [
        {"id": "title", "kind": "title", "x": 100, "y": 320, "w": 700, "h": 150, "fg": "#FFFFFF", "bg": "#0B1C3D"},
        {"id": "low", "kind": "text", "x": 100, "y": 1700, "w": 600, "h": 60, "fg": "#A9842F", "bg": "#C9A24D"},
        {"id": "logo", "kind": "logo", "x": 800, "y": 300, "w": 200, "h": 200},
        {"id": "ball", "kind": "ball", "x": 150, "y": 340, "w": 80, "h": 80}]}
    r = aa.audit([stills["clean"]], lay)
    c = r["frames"][0]["criteria"]
    assert c["safe_zone"]["score"] < 100 and "low" in c["safe_zone"]["reasons"][0]
    assert c["contrast"]["metrics"]["fails"] == 1
    assert c["logo"]["metrics"]["distorted"] == 1
    assert c["overlap"]["metrics"]["overlaps"] == 1
    ok = {"boxes": [{"id": "logo", "kind": "logo", "x": 400, "y": 1300, "w": 873 / 4, "h": 759 / 4}]}
    assert aa.audit([stills["clean"]], ok)["frames"][0]["criteria"]["logo"]["score"] == 100


def test_estimated_contrast_from_pixels(stills):
    r = aa.audit([stills["clean"]], {"boxes": [{"id": "t", "kind": "title", "x": 90, "y": 310, "w": 760, "h": 160}]})
    m = r["frames"][0]["criteria"]["contrast"]
    assert m["metrics"]["fails"] == 0 and "estimated" in m["reasons"][0]


def test_contrast_ratio_reference():
    assert abs(aa.contrast_ratio(aa.hex_rgb("#FFFFFF"), aa.hex_rgb("#000000")) - 21) < 0.1
    assert aa.contrast_ratio(aa.hex_rgb("#FFFFFF"), aa.hex_rgb("#0B1C3D")) > 15


def test_markdown_has_checklist(stills, tmp_path):
    r = aa.audit([stills["clean"]])
    md = aa.to_markdown(r)
    assert "Template look?" in md and "- [ ]" in md


def test_video_sampling(tmp_path):
    v = tmp_path / "v.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x0B1C3D:s=540x960:r=30:d=2", "-c:v", "libx264",
                    "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(v)], check=True)
    r = aa.audit([str(v)], n_frames=3)
    assert len(r["frames"]) == 3 and r["frames"][0]["size"] == [540, 960]
