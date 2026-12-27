"""Tests for tools/mds/mds_select.py + tools/mds/mds_density.py on three fixtures:
the real Twirl STT (tactical), a FICTIONAL weekly paragraph and a Stories paragraph."""
import pathlib
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import mds_density as dn  # noqa: E402
import mds_select as ms  # noqa: E402
from mds_profiles import ROOT, load_profile  # noqa: E402

TWIRL = ROOT / "template/tactical/episodes/twirl/voice/stt-words-raw.json"
FIX = HERE / "fixtures"


def run(words, pid, manifest=None, names=None):
    prof = load_profile(pid)
    sel = ms.select(words, prof, manifest or [], names or [])
    return sel, dn.enforce(sel, prof), prof


@pytest.fixture(scope="module")
def twirl():
    if not TWIRL.exists():
        pytest.skip("twirl STT not in this checkout")
    return run(ms.words_from_stt(str(TWIRL)), "tactical")


@pytest.fixture(scope="module")
def weekly():
    return run(ms.words_from_text(str(FIX / "weekly_fictional.txt")), "weekly",
               ms.load_manifest(str(FIX / "weekly_manifest.json")), ["Club B", "Club C", "Club D"])


@pytest.fixture(scope="module")
def stories():
    return run(ms.words_from_text(str(FIX / "stories.txt")), "stories")


def comps(items):
    return [c["component_id"] for c in items]


# ---------------------------------------------------------------- twirl (tactical)
def test_twirl_hook_and_tactical(twirl):
    sel, tl, _ = twirl
    assert sel["candidates"][0]["trigger"] == "hook" and sel["candidates"][0]["t_start"] < 0.5
    tc = [c for c in sel["candidates"] if c["kind"] == "tactical"]
    assert {"tc.screen-advantage", "tc.defensive-positions", "tc.drive-lane", "tc.open-space"} <= set(comps(tc))
    assert "tr.tactical-to-real" in comps(sel["candidates"])  # "Now watch it happen in a real NBA game"
    assert "tr.camera-3d" in comps(sel["candidates"])  # "one more time from above"
    assert any(s["type"] == "complex" for s in sel["segments"])


def test_twirl_budget(twirl):
    sel, tl, prof = twirl
    assert tl["violations"] == []
    assert tl["stats"]["kept"] < tl["stats"]["candidates"]  # restraint happened
    assert tl["merged"], "repeated 'screen' mentions must merge instead of re-animating"
    for t in [c["t_start"] for c in tl["timeline"]]:
        on = [c for c in tl["timeline"] if c["kind"] == "tactical" and c["t_start"] <= t < c["t_end"]]
        assert len(on) <= 2
    for c in tl["dropped"]:
        assert c["drop_reason"]
    for c in tl["timeline"]:
        assert c["reason"] and c["keep_reason"] and c["motion"]["ease_enter"]
    assert not any(c["component_id"].startswith(("ph.", "sp.money")) for c in tl["timeline"])


# ---------------------------------------------------------------- weekly (fictional)
def test_weekly_detectors(weekly):
    sel, _, _ = weekly
    trig = {c["trigger"] for c in sel["candidates"]}
    assert {"money", "score", "percent", "place", "name", "record", "comparison", "date"} <= trig
    money = next(c for c in sel["candidates"] if c["trigger"] == "money")
    assert "1.2 million euros" in money["data"]["value_text"] and money["data"]["needs_source"] is True
    assert next(c for c in sel["candidates"] if c["trigger"] == "score")["data"]["value_text"] == "88-79"
    places = {c["data"]["place"] for c in sel["candidates"] if c["trigger"] == "place"}
    assert {"Madrid", "Melbourne", "Valencia"} <= places
    assert "Spain" not in places  # "Spanish basketball" is an adjective, no map pin
    assert "tr.map-to-place" in comps(sel["candidates"])


def test_weekly_photo_only_with_authorised_asset(weekly):
    sel, _, _ = weekly
    names = [c for c in sel["candidates"] if c["trigger"] == "name"]
    pa = [c for c in names if c["data"]["subject"] == "Player A"]
    cc = [c for c in names if c["data"]["subject"] == "Club C"]
    assert pa and all(c["component_id"] == "ph.parallax" and c["data"]["asset"] == "pa-photo" for c in pa)
    assert cc and all(c["component_id"] == "ty.lockup" and "not authorised" in c["reason"] for c in cc)
    cb = [c for c in names if c["data"]["subject"] == "Club B"]
    assert cb and all(c["component_id"] == "ty.lockup" for c in cb)  # a logo asset is not a photo


def test_weekly_budget(weekly):
    _, tl, prof = weekly
    assert tl["violations"] == []
    starts = sorted(c["t_start"] for c in tl["timeline"] if c["kind"] != "transition" and c["trigger"] != "hook")
    for s in starts:
        assert sum(1 for u in starts if s <= u < s + 10) <= prof["density"]["max_elements_per_10s"]
    assert any("already shown" in c["drop_reason"] for c in tl["dropped"])
    assert tl["stats"]["transitions_per_min"] <= prof["transitions"]["per_minute_max"]


# ---------------------------------------------------------------- stories
def test_stories_emotional_and_sparse(stories):
    sel, tl, prof = stories
    emo = [s for s in sel["segments"] if s["type"] == "emotional"]
    assert emo, "stories paragraph must contain an emotional segment"
    assert any("alone" in s["lexicon"] for s in emo)
    assert tl["violations"] == []
    assert len(tl["timeline"]) <= 4  # documentary restraint
    assert not any(c["component_id"] == "sp.player-compare" for c in sel["candidates"])  # "More than a game" is not a comparison
    for c in tl["timeline"]:
        if any(s["t_start"] <= c["t_start"] < s["t_end"] for s in emo):
            assert c["motion"]["ease_enter"] == "calm"


def test_forbidden_transition_rejected_with_reason():
    words = ms.words_from_text("Now watch it happen in a real NBA game. One player cuts inside.")
    sel = ms.select(words, load_profile("stories"))
    assert any(r.get("component_id") == "tr.tactical-to-real" and "not allowed" in r["reason"] for r in sel["rejected"])


def test_text_timing_monotonic():
    w = ms.words_from_text("One two three. Four, five six.")
    assert all(a["end"] <= b["start"] for a, b in zip(w, w[1:]))


def test_cli_budget(capsys, tmp_path):
    out = tmp_path / "t.json"
    rc = ms.main(["--text", str(FIX / "stories.txt"), "--profile", "stories", "--budget", "--out", str(out)])
    assert rc == 0 and out.exists()
    assert "kept" in capsys.readouterr().out
