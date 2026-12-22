import copy, importlib.util, json, subprocess, sys
from pathlib import Path

import pytest

from e2aweekly import assets, episode, script, voice

HERE = Path(__file__).parent
REPO = HERE.parent.parent
EP = REPO / "template/weekly/episodes/ep001"
PLAN = json.loads((HERE / "fixtures/ep001_plan.json").read_text())
PREFIX = {"mil_fiserv": "nw_ep001s1", "curry": "nw_ep001s2", "tatum": "nw_ep001s3", "giannis": "nw_ep001s4", "mia_": "nw_ep001s4",
          "czv": "nw_ep001s5", "mil_olimpia": "nw_ep001s6", "wnba": "nw_ep001s7", "hou": "nw_ep001s7", "mpm": "nw_ep001s8"}


def _bep():
    spec = importlib.util.spec_from_file_location("build_episode", REPO / "tools/weekly/build_episode.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def built():
    stories = copy.deepcopy(PLAN["stories"])
    segs = script.attach_claims(script.from_script_json(EP / "script.json", stories), stories)
    ev = {s["story_id"]: s["event_date"] for s in stories}
    reg = assets.parse_licenses_md((EP / "LICENSES.md").read_text(), lambda f: next((v for k, v in PREFIX.items() if k in f), None), ev)
    words = voice.load_words(EP / "words.json")
    src, rep = episode.build_src_with_report({"episode": {"number": "001", "period": "DEC 14–20, 2026", "slug": "ep001"},
                                              "stories": stories, "segments": segs, "assets": reg, "words": words})
    return src, rep


def test_every_anchor_resolves_against_ep001_words(built):
    src, _ = built
    bep = _bep()
    R = bep.Resolver(bep.load_words(str(EP / "words.json")))
    anchors = episode._all_anchors(src)
    assert len(anchors) > 50
    for a in anchors:
        try:
            t = R(a)
        except SystemExit as e:          # Resolver exits on a missing anchor
            pytest.fail(f"anchor does not resolve: {a!r} ({e})")
        assert 0 <= t <= 77.6


def test_anchors_are_unique_multiword_phrases(built):
    src, rep = built
    assert rep["non_unique_anchors"] == []
    for a in episode._all_anchors(src):
        if a == 0: continue
        phrase = a.split("#")[0].split("@")[0].rsplit("-0.", 1)[0]
        assert len(phrase.split()) >= 2, a


def test_full_build_episode_pipeline(built, tmp_path):
    src, rep = built
    p = tmp_path / "episode.src.json"; p.write_text(json.dumps(src, ensure_ascii=False))
    out = tmp_path / "props.json"
    r = subprocess.run([sys.executable, str(REPO / "tools/weekly/build_episode.py"), str(p), "--words", str(EP / "words.json"),
                        "--out", str(out)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    props = json.loads(out.read_text())
    assert props["shots"][0]["start"] == 0.0
    assert all(s["end"] - s["start"] >= 0.35 for s in props["shots"])
    assert [s["n"] for s in props["stories"]] == list(range(10))


def test_shot_plan_content(built):
    src, rep = built
    types = [s["type"] for s in src["shots"]]
    assert types[0] in ("counter", "bigNum", "photo") and types[-1] == "end" and "montage" in types
    assert types.count("index") == 8
    assert {"trio", "score", "streak", "ladder", "map", "stamp", "record", "picks"} <= set(types)
    shot_types = {"photo", "counter", "title", "index", "picks", "rule", "ladder", "headline", "statBig", "streak", "trio", "stamp",
                  "score", "passes", "record", "bigNum", "map", "montage", "end"}
    assert set(types) <= shot_types
    for s in src["shots"]:
        if s.get("img"): assert s.get("credit"), s
    trio = next(s for s in src["shots"] if s["type"] == "trio")
    assert [x["v"] for x in trio["stats"]] == [33, 10, 6]


def test_sfx_from_library_and_capped(built):
    src, rep = built
    lib = REPO / "template/public/sfx/e2a"
    for e in src["sfx"]:
        assert (lib / f"{e['id']}.flac").exists(), e["id"]
        assert -16 <= e["gain"] <= -11
    assert len(src["sfx"]) <= rep["sfx_cap"]
    assert not any("bounce" in e["id"] for e in src["sfx"])


def test_pacing_and_captions(built):
    src, rep = built
    assert rep["pacing"]["basis"] == "words.json"
    assert rep["pacing"]["mean_change_sec"] <= 2.2
    hl = src["captions"]["highlight"]
    assert {"thirty-seven", "fifteen", "million", "forty"} <= set(hl)


def test_build_from_generated_script_estimate_mode():
    stories = copy.deepcopy(PLAN["stories"])
    sc = script.write(stories, "STANDARD", "ep001")
    src, rep = episode.build_src_with_report({"episode": {"number": "002"}, "stories": stories, "script": sc, "assets": []})
    assert rep["non_unique_anchors"] == []
    assert src["shots"][0]["at"] == 0 and src["episode"]["total"] == 8
    T = episode.Tokens(sc["segments"])
    # every anchor phrase exists in the script text, so it will resolve once Scribe words of the same script exist
    for a in episode._all_anchors(src):
        if a == 0: continue
        assert episode._resolve_local(a, [{"text": t, "start": i, "end": i + 0.5} for i, t in enumerate(T.raw)]) is not None, a
