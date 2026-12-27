"""Tests for tools/mds/mds_qc.py on synthetic ffmpeg lavfi clips (540x960, 5-6 s, fast).
Each detector must fire on its defect and stay quiet on the clean clip."""
import json
import pathlib
import subprocess
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import mds_qc  # noqa: E402

BG = "0x0B1C3D"


def make(path, vf_extra="", af="volume=1.68,afade=t=out:st=4.6:d=0.4", dur=5, bg=None, audio=None, pix="yuv420p", acodec="aac"):
    """Navy background + a gold box moving 60 px/s + 1 kHz tone at ~-14 LUFS with a fade-out tail."""
    bgsrc = bg or f"color=c={BG}:s=540x960:r=30:d={dur}"
    asrc = audio or f"sine=f=1000:sample_rate=48000:d={dur}"
    vf = "[0:v][1:v]overlay=x='60+60*t':y=400" + (("," + vf_extra) if vf_extra else "") + f",format={pix}[v]"
    fc = f"{vf};[2:a]{af},pan=stereo|c0=c0|c1=c0[a]"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", bgsrc, "-f", "lavfi", "-i", f"color=c=0xC9A24D:s=160x160:r=30:d={dur + 4}",
           "-f", "lavfi", "-i", asrc, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "ultrafast",
           "-crf", "18", "-c:a", acodec, "-shortest", str(path)]
    if acodec == "aac":
        cmd[-2:-2] = ["-b:a", "192k"]
    subprocess.run(cmd, check=True)
    return str(path)


def st(rep, cid):
    return next(c for c in rep["checks"] if c["id"] == cid)["status"]


@pytest.fixture(scope="module")
def clips(tmp_path_factory):
    d = tmp_path_factory.mktemp("qc")
    c = {}
    c["clean"] = make(d / "clean.mp4")
    c["clean2"] = make(d / "clean2.mp4")
    c["black"] = make(d / "black.mp4", "drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='between(n,60,61)'")
    c["frozen"] = make(d / "frozen.mp4", "loop=loop=100:size=1:start=40", af="volume=1.68,afade=t=out:st=7.9:d=0.4", audio="sine=f=1000:sample_rate=48000:d=8.4")
    c["block_flicker"] = make(d / "bflick.mp4", "drawbox=x=300:y=1200/2:w=110:h=110:color=white:t=fill:enable='mod(n,2)*between(n,30,90)'")
    c["luma_flicker"] = make(d / "lflick.mp4", "eq=brightness=0.035:enable='between(n,30,100)*eq(mod(n,4),0)'")
    c["artefact"] = make(d / "art.mp4", "drawbox=x=0:y=0:w=iw:h=ih:color=white:t=fill:enable='eq(n,80)'")
    c["quiet"] = make(d / "quiet.mp4", af="volume=0.2,afade=t=out:st=4.6:d=0.4")
    c["clip"] = make(d / "clip.mov", af="volume=12,afade=t=out:st=4.6:d=0.4", acodec="pcm_s16le")
    c["silence"] = make(d / "sil.mp4", af="afade=t=out:st=5.6:d=0.4", dur=6,
                        audio="aevalsrc='0.21*sin(2*PI*1000*t)*(lt(t\\,1)+gt(t\\,4.5))':s=48000:d=6")
    c["cutoff"] = make(d / "cut.mp4", af="volume=1.68")
    c["drift"] = make(d / "drift.mp4", bg="color=c=0x0B1C3D:s=540x960:r=30:d=2.5[a];color=c=0xD9822B:s=540x960:r=30:d=2.5[b];[a][b]concat=n=2:v=1:a=0")
    c["trial"] = make(d / "trial.mp4", "crop=iw*0.93:ih*0.93,scale=540:960,eq=contrast=1.25:saturation=1.4:gamma=0.85,noise=alls=12:allf=t")
    c["yuv444"] = make(d / "y444.mp4", pix="yuv444p")
    return c


def test_clean_clip_passes_everything(clips):
    r = mds_qc.qc(clips["clean"], expect="540x960")
    bad = [c for c in r["checks"] if c["status"] != "PASS"]
    assert r["status"] == "PASS", bad


def test_resolution_and_pix_fmt(clips):
    r = mds_qc.qc(clips["clean"], expect="1080x1920")
    assert st(r, "format.resolution") == "FAIL"
    r = mds_qc.qc(clips["yuv444"], expect="540x960")
    assert st(r, "format.pix_fmt") == "FAIL"


def test_profile_duration_range(clips):
    from mds_profiles import load_profile
    r = mds_qc.qc(clips["clean"], profile=load_profile("tactical"), expect="540x960")
    assert st(r, "format.duration") == "WARN"  # 5 s < 28 s


def test_black_frames(clips):
    r = mds_qc.qc(clips["black"], expect="540x960")
    assert st(r, "black") == "FAIL"


def test_frozen_span_and_declared_freeze(clips):
    r = mds_qc.qc(clips["frozen"], expect="540x960")
    assert st(r, "frozen") == "FAIL"
    r = mds_qc.qc(clips["frozen"], layout={"freezes": [[1.3, 4.7]]}, expect="540x960")
    assert st(r, "frozen") == "PASS"


def test_local_block_flicker(clips):
    r = mds_qc.qc(clips["block_flicker"], expect="540x960")
    assert st(r, "flicker") == "FAIL"
    assert st(r, "artefact.single_frame") == "PASS"


def test_global_luma_flicker(clips):
    r = mds_qc.qc(clips["luma_flicker"], expect="540x960")
    assert st(r, "flicker") in ("WARN", "FAIL")


def test_single_frame_artefact(clips):
    r = mds_qc.qc(clips["artefact"], expect="540x960")
    assert st(r, "artefact.single_frame") == "FAIL"
    art = next(c for c in r["checks"] if c["id"] == "artefact.single_frame")
    assert 80 in art["frames"]


def test_loudness_low(clips):
    r = mds_qc.qc(clips["quiet"], expect="540x960")
    assert st(r, "loudness.integrated") == "FAIL"


def test_clipping(clips):
    r = mds_qc.qc(clips["clip"], expect="540x960")
    assert st(r, "audio.clipping") == "FAIL"
    assert st(r, "loudness.true_peak") == "FAIL"


def test_silence(clips):
    r = mds_qc.qc(clips["silence"], expect="540x960")
    assert st(r, "audio.silence") == "FAIL"


def test_cutoff_ending(clips):
    r = mds_qc.qc(clips["cutoff"], expect="540x960")
    assert st(r, "ending.audio") == "WARN"


def test_colour_drift_between_shots(clips):
    r = mds_qc.qc(clips["drift"], expect="540x960")
    assert st(r, "colour.shot_drift") == "WARN"


def test_compare_identical_renders(clips):
    r = mds_qc.qc(clips["clean"], compare=clips["clean2"], expect="540x960")
    assert st(r, "compare.similarity") == "PASS"
    sim = next(c for c in r["checks"] if c["id"] == "compare.similarity")["value"]
    assert sim["identical_frames"] == sim["frames"]


def test_compare_detects_inconsistent_render(clips):
    r = mds_qc.qc(clips["clean"], compare=clips["artefact"], expect="540x960")
    assert st(r, "compare.similarity") in ("WARN", "FAIL")


def test_compare_trial_variant(clips):
    r = mds_qc.qc(clips["clean"], compare=clips["trial"], expect_same=False, expect="540x960")
    assert st(r, "compare.similarity") == "PASS"
    r = mds_qc.qc(clips["clean"], compare=clips["clean2"], expect_same=False, expect="540x960")
    assert st(r, "compare.similarity") == "FAIL"


GOOD_LAYOUT = {"boxes": [
    {"id": "title", "kind": "title", "x": 80, "y": 300, "w": 700, "h": 120, "t_start": 0.5, "t_end": 3.0, "text": "SECOND READ",
     "anim_in_frames": 11, "anim_out_frames": 8, "travel_px": 60},
    {"id": "sub", "kind": "subtitle", "x": 80, "y": 1290, "w": 800, "h": 140, "t_start": 0.5, "t_end": 2.5, "text": "The defender helps inside"},
    {"id": "ball", "kind": "ball", "x": 500, "y": 800, "w": 60, "h": 60, "t_start": 0, "t_end": 5}]}


def _layout_clip(tmp_path):
    return make(tmp_path / "hd.mp4", bg="color=c=0x0B1C3D:s=1080x1920:r=30:d=3", dur=3, af="volume=1.68,afade=t=out:st=2.6:d=0.4")


def test_layout_clean(tmp_path):
    v = _layout_clip(tmp_path)
    r = mds_qc.qc(v, layout=GOOD_LAYOUT)
    for cid in ("layout.offscreen", "layout.safe_zone", "layout.text_over_subject", "layout.reading_time", "layout.animation_speed"):
        assert st(r, cid) == "PASS", cid


def test_layout_defects(tmp_path):
    v = _layout_clip(tmp_path)
    bad = {"boxes": [
        {"id": "top", "kind": "title", "x": 80, "y": 120, "w": 700, "h": 100, "t_start": 0, "t_end": 2, "text": "TOO HIGH"},
        {"id": "off", "kind": "label", "x": 1000, "y": 900, "w": 200, "h": 60, "t_start": 0, "t_end": 2, "text": "OFF"},
        {"id": "sub", "kind": "subtitle", "x": 80, "y": 780, "w": 800, "h": 120, "t_start": 0, "t_end": 0.6,
         "text": "If he helps inside the screener turns and shoots"},
        {"id": "zip", "kind": "chip", "x": 100, "y": 600, "w": 200, "h": 60, "t_start": 0, "t_end": 2, "text": "OPEN",
         "anim_in_frames": 2, "travel_px": 700},
        {"id": "ball", "kind": "ball", "x": 500, "y": 800, "w": 60, "h": 60, "t_start": 0, "t_end": 3}]}
    r = mds_qc.qc(v, layout=bad)
    assert st(r, "layout.safe_zone") == "FAIL"
    assert st(r, "layout.offscreen") == "FAIL"
    assert st(r, "layout.text_over_subject") == "FAIL"
    assert st(r, "layout.reading_time") == "WARN"
    assert st(r, "layout.animation_speed") == "WARN"


def test_cli_json_and_markdown(clips, tmp_path):
    js, md = tmp_path / "r.json", tmp_path / "r.md"
    rc = mds_qc.main([clips["clean"], "--expect", "540x960", "--json", str(js), "--md", str(md)])
    assert rc == 0
    assert json.loads(js.read_text())["status"] == "PASS"
    assert "| check | status |" in md.read_text()
    assert mds_qc.main([clips["black"], "--expect", "540x960"]) == 2
