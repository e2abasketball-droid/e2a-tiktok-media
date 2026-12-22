import copy, json
from pathlib import Path

import pytest

from e2aweekly import hooks, script

PLAN = json.loads((Path(__file__).parent / "fixtures/ep001_plan.json").read_text())


@pytest.fixture
def stories():
    return copy.deepcopy(PLAN["stories"])


def test_facts_counts(stories):
    f = hooks.facts(stories)
    assert f["n_stories"] == 8
    assert f["n_records"] == 3            # Curry list, Red Star club record, WNBA 50 games
    assert f["biggest_number"] == 15000000
    assert f["biggest_number_phrase"].lower().startswith("fifteen million dollars")
    assert f["europe_team"] == "Crvena Zvezda"
    assert f["_claims"]["biggest_number"] == ["cl_ep001_1a"]


def test_render_fills_slots_and_skips_unfillable(stories):
    f = hooks.facts(stories)
    text, cids = hooks.render({"id": "x", "template": "{n_records} records fell this week."}, f)
    assert text == "Three records fell this week."
    assert hooks.render({"id": "y", "template": "Nobody had {surprise_event} coming."}, f) == (None, [])
    assert hooks.render({"id": "z", "template": "How does a team score {n} points and lose?"}, f) == (None, [])


@pytest.mark.parametrize("text,ok", [
    ("Three records fell this week.", True),
    ("Five records fell this week.", False),           # only 3 record stories
    ("History in Europe and Curry climbing.", True),
    ("Basketball history in Asia.", False),           # no Asian story / unknown name
    ("The craziest dunk of the year.", False),        # unsupported superlative
    ("Fifteen million dollars in fines.", True),
    ("Ninety-nine points in one night.", False),      # number not in any claim
    ("Eight stories, and one play we'll draw for you.", False),   # promises tactics, none planned
])
def test_promise_checker(stories, text, ok):
    assert hooks.check_promise(text, stories)["ok"] is ok


def test_promise_requires_european_story(stories):
    no_europe = [s for s in stories if s["region"] != "EUROPE"]
    r = hooks.check_promise("Big night in Europe.", no_europe)
    assert not r["ok"] and any("europe" in p for p in r["problems"])


def test_candidates_are_promise_checked_and_labelled(stories):
    c = hooks.candidates(stories, n=10)
    assert c, "at least one hook must survive the promise check"
    for h in c:
        assert h["promise"]["ok"]
        assert "HYPOTHESIS" in h["score"]["label"]
        assert script.numbers_in(h["text"]) - {1} <= ({8, 3, 4, 2, 15000000} | set(range(1, 9)))


def test_ab_variants_change_only_first_3s(stories):
    hook = hooks.candidates(stories, n=1)[0]["text"]
    assets = [{"story_id": s["story_id"], "file": f"img/{s['key']}.jpg"} for s in stories]
    base = hooks.default_opening(stories, hook, assets)
    vs = hooks.ab_variants(base, stories, assets)
    assert len(vs) >= 4
    changed = {v["changed"][0] for v in vs}
    assert changed <= set(hooks.FIRST_3S_FIELDS)
    for v in vs:
        assert len(v["changed"]) == 1 and v["scope"] == "first_3s"
        diff = [k for k in base if base[k] != v["opening"][k]]
        assert diff == v["changed"] and v["before"] == base[v["changed"][0]]


def test_apply_variant_keeps_episode_body(stories):
    sc = script.write(stories, "STANDARD", "ep001")
    hook = next(s["text"] for s in sc["segments"] if s["intent"] == "HOOK")
    base = hooks.default_opening(stories, hook)
    v = next(x for x in hooks.ab_variants(base, stories) if x["changed"] == ["hook_text"])
    new = hooks.apply_variant(sc, v)
    assert [s for s in new["segments"] if s["intent"] != "HOOK"] == [s for s in sc["segments"] if s["intent"] != "HOOK"]
    assert v["after"] in new["narration"]["paragraph"] and new["variant"]["changed"] == ["hook_text"]
