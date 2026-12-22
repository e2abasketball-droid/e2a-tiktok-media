"""Auto-edit for E2AWeeklyV2: anchors come from the real spoken words, so they always resolve."""
import importlib.util, json, re
from pathlib import Path
import pytest
from e2aweekly import episode_v2 as V

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "template/weekly/episodes/ep001_v2"
pytestmark = pytest.mark.skipif(not (EP / "words.json").exists(), reason="EP001 V002 episode not on this branch")


def _resolver(words):
    spec = importlib.util.spec_from_file_location("be", ROOT / "tools/weekly/build_episode.py")
    be = importlib.util.module_from_spec(spec); spec.loader.exec_module(be)
    return be.Resolver(be.load_words(str(words)))


def _plan():
    items = json.loads((ROOT / "weekly/data/fixtures/ep001_items.json").read_text())
    K = {re.search(r"\((\w+)\)", it["notes"]).group(1): it for it in items}
    keys = ["mil", "curry", "bos", "giannis", "czv", "milan", "wnba", "ahly"]
    stories = [dict(K[k], story_id=K[k]["news_id"], key=k, league=K[k]["competition"]) for k in keys]
    lines = json.loads((EP / "script.json").read_text())["lines"][:10]
    return {"episode": {"number": "001"}, "stories": stories,
            "segments": V.segments_from_lines(lines, [s["story_id"] for s in stories])}


def test_every_anchor_resolves_in_order():
    src, rep = V.build(_plan(), json.loads((EP / "words.json").read_text()))
    R = _resolver(EP / "words.json")
    ts = [R(s["at"]) for s in src["shots"]]
    assert ts[0] == 0 and all(a < b for a, b in zip(ts, ts[1:])), ts
    for o in src["overlays"]:
        assert R(o["at"]) <= (R(o["until"]) if "until" in o else 1e9)
    assert src["v2"] is True and rep["shots"] >= 16


def test_no_numbering_and_placeholders_only():
    src, rep = V.build(_plan(), json.loads((EP / "words.json").read_text()))
    assert not [s for s in src["shots"] if s["type"] == "index"]
    assert all(p["status"] != "DOWNLOADED" for p in src["assets"]["photos"].values())
    assert rep["placeholders"] >= 8


def test_numbers_appear_when_spoken():
    src, _ = V.build(_plan(), json.loads((EP / "words.json").read_text()))
    R = _resolver(EP / "words.json")
    counts = {o["value"]: R(o["at"]) for o in src["overlays"] if o["kind"] == "count"}
    words = V.load_words(json.loads((EP / "words.json").read_text()))
    t31 = next(w["start"] for w in words if V.canon(w["text"]) == "31")
    assert abs(counts[31] - t31) < 0.01
