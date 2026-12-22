import json

import pytest

from e2aweekly import editorial as ed
from e2aweekly import factcheck as fc
from e2aweekly.models import DATA

FX = DATA / "fixtures"
WINDOW_END = "2026-12-20"


@pytest.fixture(scope="module")
def ep():
    items = json.loads((FX / "ep001_items.json").read_text())
    claims = json.loads((FX / "ep001_claims.json").read_text())
    cbi = {i["news_id"]: [c for c in claims if c["news_id"] == i["news_id"]] for i in items}
    key = {i["news_id"]: i["fixture_key"] for i in items}
    return items, cbi, key


@pytest.fixture(scope="module")
def neg():
    d = json.loads((FX / "negative_cases.json").read_text())
    cbi = {i["news_id"]: [c for c in d["claims"] if c["news_id"] == i["news_id"]] for i in d["items"]}
    return d["items"], cbi


def test_weights_file_is_labelled_hypothesis():
    cfg = ed.load_config()
    assert "HYPOTHES" in cfg["label"].upper()
    assert len(cfg["factors"]) == 14
    assert all(f["status"] == "hypothesis" for f in cfg["factors"].values())
    assert abs(sum(cfg["target_mix"]["shares"].values()) - 1.0) < 1e-9


def test_score_range_and_breakdown(ep):
    items, cbi, _ = ep
    for it in items:
        s = ed.score(it, cbi[it["news_id"]], window_end=WINDOW_END)
        assert 0 <= s["score"] <= 100
        assert abs(sum(s["contributions"].values()) - s["score"]) < 0.05
        assert all(0 <= v <= 1 for v in s["factors"].values())


def test_explicit_factor_override(ep):
    items, cbi, _ = ep
    it = dict(items[0], editorial_factors={"surprise": 0, "notoriety": 0})
    hi = ed.score(items[0], cbi[items[0]["news_id"]])["score"]
    lo = ed.score(it, cbi[items[0]["news_id"]])["score"]
    assert lo < hi


def test_gate_is_hard_whatever_the_score(ep, neg):
    items, cbi, _ = ep
    nitems, ncbi = neg
    boosted = [dict(n, editorial_factors={k: 1.0 for k in ed.load_config()["factors"]}) for n in nitems]
    ranked = ed.rank(items + boosted, {**cbi, **ncbi}, window_end=WINDOW_END)
    bad = [r for r in ranked if not r["eligible"]]
    assert len(bad) == 3 and all(r["score"] > 90 for r in bad)
    assert ranked[-3:] == bad                                      # ineligible sort last
    sel = ed.select(ranked, 8)
    assert {r["news_id"] for r in sel["selected"]} == {i["news_id"] for i in items}
    assert len(sel["rejected"]) == 3 and all(r["reasons"] for r in sel["rejected"])


def test_pending_claim_used_on_screen_blocks_story(ep):
    items, cbi, key = ep
    bos = next(i for i in items if key[i["news_id"]] == "bos")
    used_all = dict(bos, used_claim_ids=[c["claim_id"] for c in cbi[bos["news_id"]]])
    r = ed.rank([used_all], cbi)[0]
    assert not r["eligible"] and any("PENDING" in x for x in r["gate_reasons"])


def test_buckets(ep):
    items, _, key = ep
    b = {key[i["news_id"]]: ed.bucket(i) for i in items}
    assert b == {"mil": "NBA", "curry": "NBA", "bos": "NBA", "giannis": "NBA", "czv": "EUROPE", "milan": "EUROPE",
                 "wnba": "INTERNATIONAL_WOMEN", "ahly": "INTERNATIONAL_WOMEN"}
    tact = {"news_id": "nw_t", "headline": "How Milan's zone defence stopped Efes: the tactic explained",
            "competition": "EuroLeague", "tactical_detail": "2-3 zone", "category": ["tactical"]}
    assert ed.bucket(tact) == "CURIOSITIES_TACTICAL"


def _extra_nba(i):
    return {"schema_version": 1, "news_id": f"nw_extra{i}", "headline": f"NBA team {i} wins again by 30 with star scoring 40 points",
            "publication_date": "2026-12-20", "event_date": "2026-12-20", "competition": "NBA", "region": "NBA",
            "primary_source": f"https://www.nba.com/x{i}", "source_category": "A", "content_rights_status": "free_assets_found"}


def test_diversity_is_soft_and_exceptional_overrides(ep):
    items, cbi, key = ep
    extras = [_extra_nba(i) for i in range(4)]
    ecbi = {e["news_id"]: [fc.check(fc.attach(fc.make_claim(e["news_id"], "Team won by 30 points", kind="stat"),
                                              fc.evidence(e["primary_source"], "A")))] for e in extras}
    cfg = ed.load_config()
    ranked = ed.rank(items + extras, {**cbi, **ecbi}, cfg, WINDOW_END)
    sel = ed.select(ranked, 6, cfg)
    mix = sel["mix"]
    assert mix["NBA"]["count"] <= 3 and mix["EUROPE"]["count"] >= 1 and mix["INTERNATIONAL_WOMEN"]["count"] >= 1
    # exceptional week: very high NBA scores ignore the mix penalty
    cfg2 = ed.load_config()
    cfg2["selection"]["exceptional_score"] = 0.0
    sel2 = ed.select(ranked, 6, cfg2)
    assert sel2["mix"]["NBA"]["count"] >= mix["NBA"]["count"]
    assert all(l["exceptional"] for l in sel2["log"])


def test_duplicate_group_cap(ep):
    items, cbi, _ = ep
    twin = [dict(items[0], duplicate_group="dg_same"), dict(items[0], news_id="nw_twin", duplicate_group="dg_same")]
    ranked = ed.rank(twin, {"nw_twin": cbi[items[0]["news_id"]], items[0]["news_id"]: cbi[items[0]["news_id"]]})
    assert len(ed.select(ranked, 2)["selected"]) == 1


def test_ep001_plan_and_narrative_order(ep):
    items, cbi, key = ep
    p = ed.plan(items, 8, cbi, window_end=WINDOW_END)
    o = p["order"]
    assert o["method"] == "exact" and len(o["order"]) == 8
    seq = [key[n] for n in o["order"]]
    by = {i["news_id"]: i for i in items}
    scores = {r["news_id"]: r["score"] for r in p["ranked"]}
    top3 = sorted(scores, key=scores.get, reverse=True)[:3]
    assert o["order"][0] in top3                                   # strong opener
    assert seq[-1] == "ahly"                                       # champions story closes (pride, title)
    # no same-competition back-to-back unless the stories are linked (Bucks penalty ↔ Curry at Milwaukee)
    for a, b in zip(o["order"], o["order"][1:]):
        if ed._competition(by[a]) == ed._competition(by[b]):
            assert ed.linked(by[a], by[b]), (key[a], key[b])
    assert abs(seq.index("mil") - seq.index("curry")) == 1         # related stories adjacent
    assert abs(seq.index("czv") - seq.index("milan")) > 1
    # explainable breakdown sums to the objective
    b = o["breakdown"]
    total = b["opener"]["value"] + b["closer"]["value"] + b["density"] + sum(t["value"] for t in b["transitions"])
    assert abs(total - o["objective"]) < 0.01
    assert any("linked_adjacent" in t["terms"] for t in b["transitions"])
    text = ed.explain(o, p["ranked"])
    assert "opener:" in text and "closer:" in text and "Al Ahly" in text


def test_order_beam_for_large_n_and_determinism(ep):
    items, cbi, _ = ep
    ranked = ed.rank(items, cbi, window_end=WINDOW_END)
    cfg = ed.load_config()
    cfg["order"]["exact_search_max_n"] = 4
    beam = ed.order(ranked, cfg)
    exact = ed.order(ranked)
    assert beam["method"] == "beam" and sorted(beam["order"]) == sorted(exact["order"])
    assert beam["objective"] <= exact["objective"] + 1e-9
    assert exact["objective"] - beam["objective"] < 1.0
    assert ed.order(ranked)["order"] == exact["order"]
    assert ed.order([])["order"] == []
    single = ed.order(ranked[:1])
    assert single["order"] == [ranked[0]["news_id"]]


def test_order_accepts_plain_items(ep):
    items, _, _ = ep
    plain = [dict(i, score=50.0 + n) for n, i in enumerate(items[:4])]
    assert len(ed.order(plain)["order"]) == 4
