import copy, json
from pathlib import Path

import pytest

from e2aweekly import script

HERE = Path(__file__).parent
PLAN = json.loads((HERE / "fixtures/ep001_plan.json").read_text())
EP001_SCRIPT = HERE.parent.parent / "template/weekly/episodes/ep001/script.json"


@pytest.fixture
def stories():
    return copy.deepcopy(PLAN["stories"])


@pytest.mark.parametrize("n,w", [(0, "zero"), (7, "seven"), (37, "thirty-seven"), (40, "forty"), (111, "one hundred and eleven"),
                                 (15000000, "fifteen million"), (2500, "two thousand five hundred")])
def test_to_words(n, w):
    assert script.to_words(n) == w


def test_score_and_tts_numbers():
    assert script.score_words(113, 73) == "one-thirteen to seventy-three"
    assert script.score_words(105, 99) == "one-oh-five to ninety-nine"
    assert script.tts_numbers("113-73") == "one-thirteen to seventy-three"
    assert script.tts_numbers("Fined $15M in 2026") == "Fined fifteen million dollars in 2026"   # years stay digits
    assert script.tts_numbers("moved to 15th") == "moved to fifteenth"
    assert script.tts_numbers("37 assists") == "thirty-seven assists"


@pytest.mark.parametrize("text,nums", [
    ("thirty-seven assists", {37}), ("one-thirteen to seventy-three", {113, 73}), ("fifteen million dollars", {15000000}),
    ("one hundred and eleven points", {111}), ("fifteenth on the list", {15}), ("$15M fine", {15, 15000000}),
    ("forty-eight point five percent", {48.5}), ("a 2027 schedule", {2027}),
])
def test_numbers_in(text, nums):
    assert script.numbers_in(text) == nums


def test_round_trip_numbers():
    for n in [3, 19, 21, 99, 100, 101, 113, 999, 1000, 2031, 15000000]:
        assert script.numbers_in(script.to_words(n)) == {n}


def test_speaking_rate_measured_from_ep001():
    r = script.speaking_rate()
    assert r["basis"] == "measured" and r["words"] == 182
    assert 2.35 <= r["wps"] <= 2.45


def test_budgets_scale_with_format():
    b = {f: script.budget(f) for f in script.FORMATS}
    assert b["FAST"]["total_words"] < b["STANDARD"]["total_words"] < b["EXTENDED"]["total_words"] < b["DEEP"]["total_words"]
    assert b["STANDARD"]["stories"] == 8 and b["DEEP"]["stories"] == 20


def test_write_standard(stories):
    sc = script.write(stories, "STANDARD", "ep001")
    from e2aweekly.models import validate
    assert validate("script", sc) == []
    assert sc["traceability"]["ok"], sc["traceability"]
    # default = connected stories (owner 22 Dec 2026): no enumeration at all
    assert not [s for s in sc["segments"] if s["intent"] == "INDEX"]
    import re as _re
    assert not _re.search(r"(^|[.!?\]] )(One|Two|Three|Number one|And eight)\.", sc["narration"]["paragraph"])
    legacy = script.write(stories, "STANDARD", "ep001", numbered=True)
    idx = [s["text"] for s in legacy["segments"] if s["intent"] == "INDEX"]
    assert idx[0] == "One." and idx[-1] == "And eight." and len(idx) == 8
    assert sc["segments"][-1]["intent"] == "CTA" and sc["segments"][-2]["intent"] == "CONCLUSION"
    assert 65 <= sc["est_duration_sec"] <= 85
    para = sc["narration"]["paragraph"]
    assert "\n" not in para and para.startswith("[") and para.count("[") <= 2
    assert not any(ch.isdigit() for ch in para.replace("2027", "").replace("E2A", "").split("]", 1)[1])     # numbers as words (years excepted)


def test_formulas_rotate(stories):
    sc = script.write(stories, "STANDARD", "ep001")
    seen, fx = set(), []
    for s in sc["segments"]:
        if s["story_id"] and s["story_id"] not in seen and s.get("formula"):
            seen.add(s["story_id"]); fx.append(s["formula"])
    assert all(a != b for a, b in zip(fx, fx[1:]))
    assert len(set(fx)) >= 3


def test_only_confirmed_claims_are_voiced(stories):
    stories[2]["claims"].append({"schema_version": 1, "claim_id": "cl_bad", "news_id": stories[2]["story_id"], "kind": "stat",
                                 "text": "Tatum scored 99 points", "status": "PENDING", "confidence": 0.3, "on_screen": True})
    sc = script.write(stories, "STANDARD", "ep001")
    assert "ninety-nine" not in sc["narration"]["paragraph"]
    assert any("cl_bad" in w for w in sc["warnings"])


def test_humour_never_on_injury_and_capped(stories):
    for s in stories:
        s["category"] = ["injury"] if s["key"] == "giannis" else s["category"]
    sc = script.write(stories, "STANDARD", "ep001")
    hum = [s for s in sc["segments"] if s["intent"] == "HUMOR"]
    assert len(hum) <= script.HUMOUR_MAX["STANDARD"]
    assert all(s["story_id"] != stories[3]["story_id"] for s in hum)
    assert all(s["story_id"] != stories[0]["story_id"] for s in hum)     # disciplinary story: no humour


def test_format_trimming(stories):
    fast = script.write(stories, "FAST", "ep001")
    assert fast["est_duration_sec"] <= script.FORMATS["FAST"]["max_sec"]


def test_trace_check_catches_invented_number(stories):
    segs = [{"segment_id": "S1", "story_id": stories[2]["story_id"], "intent": "STATISTIC",
             "text": "Boston has won twelve straight.", "claim_ids": ["cl_ep001_3a"], "est_sec": 1.0}]
    r = script.trace_check(segs, stories)
    assert not r["ok"] and r["violations"][0]["numbers"] == [12]
    segs[0]["text"] = "Boston has won nine straight, says Kobe."
    r = script.trace_check(segs, stories)
    assert any(v["problem"] == "names not in claims" for v in r["violations"])


def test_from_script_json_ep001(stories):
    segs = script.attach_claims(script.from_script_json(EP001_SCRIPT, stories), stories)
    assert len(segs) == 25
    assert [s["text"] for s in segs if s["intent"] == "INDEX"][-1] == "And eight."
    assert next(s for s in segs if s["text"].startswith("Good luck"))["intent"] == "HUMOR"
    assert script.trace_check(segs, stories)["ok"]
