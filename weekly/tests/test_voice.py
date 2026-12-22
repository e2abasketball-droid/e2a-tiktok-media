import copy, json
from pathlib import Path

import pytest

from e2aweekly import script, voice

HERE = Path(__file__).parent
EP = HERE.parent.parent / "template/weekly/episodes/ep001"
PLAN = json.loads((HERE / "fixtures/ep001_plan.json").read_text())


@pytest.fixture(scope="module")
def words():
    return voice.load_words(EP / "words.json")


@pytest.fixture(scope="module")
def segs():
    return script.from_script_json(EP / "script.json", PLAN["stories"])


def test_payload_is_nathaniel_one_take_no_settings():
    p = voice.tts_payload("[excited] One paragraph. Thirty-seven assists.")
    assert p == {"voice_id": "9rR45HW0vcBmpCbkc4m9", "model_id": "eleven_v4", "text": "[excited] One paragraph. Thirty-seven assists.",
                 "generations_count": 1, "estimate_only": True}
    assert voice.check_payload(p) == []
    assert voice.check_payload(dict(p, voice_settings={"stability": 0.5}))
    assert voice.check_payload(dict(p, generations_count=2))


@pytest.mark.parametrize("bad", ["No tag at start.", "[excited] line one\nline two", "[excited] a [b] [c] d",
                                 "[this tag is far far far too long to be a short audio tag for the voice model ok] x"])
def test_payload_rejects_bad_narration(bad):
    with pytest.raises(ValueError):
        voice.tts_payload(bad)


def test_intent_tags_are_bracket_tags():
    for k, v in voice.intent_tags().items():
        assert v is None or voice.TAG_RE.match(v)


def test_build_narration_tag_budget():
    st = copy.deepcopy(PLAN["stories"])
    sc = script.write(st, "STANDARD", "ep001")
    n = sc["narration"]
    assert n["paragraph"].count("[") <= voice.tag_budget()
    voice.tts_payload(n["paragraph"])        # must be a valid payload


def test_pronunciation_only_verified_entries_auto_applied():
    t, applied = voice.apply_pronunciation("Giannis Antetokounmpo had ten.", {"Antetokounmpo": "an-teh-toh-KOON-boh"})
    assert "KOON" in t and applied[0]["term"] == "Antetokounmpo"
    auto = voice.pronunciation_map()
    sugg = voice.pronunciation_suggestions("Giannis Antetokounmpo had ten.")
    assert "Giannis Antetokounmpo" not in auto or not sugg      # unverified glossary entries stay suggestions


def test_align_ep001_segments(words, segs):
    al = voice.align_segments(segs, words)
    assert all(a["matched_ratio"] == 1.0 for a in al)
    assert al[0]["start"] == pytest.approx(0.161)
    assert al[-1]["end"] == pytest.approx(75.841)
    starts = [a["start"] for a in al]
    assert starts == sorted(starts)


def test_number_times_exact(words):
    t = voice.time_of_number("thirty-seven assists", words)
    w = next(x for x in words if x["text"].startswith("thirty-seven"))
    assert t == w["start"]
    vals = {n["value"] for n in voice.number_times(words)}
    assert {15000000, 31, 35, 33, 10, 6, 37, 50, 111, 15} <= vals
    assert voice.time_of("Good luck", words) < voice.time_of("Five.", words)


def test_continuity_ep001_passes(words, segs):
    c = voice.continuity(segs, words)
    assert c["status"] == "PASS", c          # QC_REPORT: no restart, no missing line, no gap > 0.35 s
    assert c["gaps_over_0_35s"] == [] and c["restart_or_duplicate_phrases"] == [] and c["missing_segments"] == []


def test_continuity_detects_restart_and_gap(words, segs):
    w = copy.deepcopy(words)
    rep = [dict(x, start=x["start"] + 100, end=x["end"] + 100) for x in w[7:13]]        # restart of a phrase
    w2 = w + rep
    c = voice.continuity(segs, w2)
    assert c["status"] == "FAIL" and c["restart_or_duplicate_phrases"]
    assert any(g["gap"] > 2.9 for g in c["gaps_over_0_35s"])
    c2 = voice.continuity(segs, [x for x in w if not (40 < x["start"] < 49)])
    assert c2["missing_segments"]
