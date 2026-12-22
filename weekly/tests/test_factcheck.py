import json

import pytest

from e2aweekly import factcheck as fc
from e2aweekly.models import DATA, ROOT, validate

FX = DATA / "fixtures"
SCRIPT = ROOT.parent / "template" / "weekly" / "episodes" / "ep001" / "script.json"


@pytest.fixture(scope="module")
def ep():
    items = json.loads((FX / "ep001_items.json").read_text())
    claims = json.loads((FX / "ep001_claims.json").read_text())
    return {"items": items, "claims": claims, "by_key": {i["fixture_key"]: i for i in items},
            "cbi": {i["news_id"]: [c for c in claims if c["news_id"] == i["news_id"]] for i in items}}


@pytest.fixture(scope="module")
def neg():
    return json.loads((FX / "negative_cases.json").read_text())


def _script_text():
    if SCRIPT.exists():
        return " ".join(line[1] for line in json.loads(SCRIPT.read_text())["lines"])
    return ("Fifteen million dollars in fines, basketball history in Europe, and Curry climbing the all-time scoring list. "
            "One. Milwaukee just lost fifteen million dollars, and two first-round picks, after breaking the NBA's salary cap rules. "
            "Five. In Europe, Red Star destroyed Besiktas by forty, the biggest win in club history, with thirty-seven assists.")


@pytest.mark.parametrize("text,kind", [
    ("The NBA fined the Milwaukee Bucks $15M", "legal"), ("GM Jon Horst is suspended through Aug 31, 2027", "legal"),
    ("Star guard out with a torn ACL", "injury"), ("Kings acquire a wing in a trade", "transaction"),
    ("Each team plays a record 50 games", "record"), ("The WNBA released its 2027 schedule on Dec 14", "schedule"),
    ("Boston beat Detroit 118-115", "score"), ("Jayson Tatum scored 35 points", "stat"),
    ('The coach said "we were not ready"', "quote"), ("Played on Dec 18", "date"),
    ("Milan face Efes", "opponent"), ("The game was in the EuroLeague", "competition"),
    ("Luca Banchi is the coach", "identity"), ("nothing here", "other")])
def test_claim_kind(text, kind):
    assert fc.claim_kind(text) == kind


def test_sensitivity():
    assert "contract" in fc.sensitivity("Gary Trent Jr.'s contract", "transaction")
    assert "minors" in fc.sensitivity("the 16-year-old guard", "stat")
    assert fc.sensitivity("Tatum scored 35", "stat") == []


def test_claims_for_is_atomic_deterministic_and_valid(ep):
    item = ep["by_key"]["giannis"]
    cl = fc.claims_for(item)
    assert [c["text"] for c in cl] == item["key_facts"]
    assert fc.claims_for(item)[0]["claim_id"] == cl[0]["claim_id"]
    assert all(not validate("claim", c) for c in cl)
    assert all(c["status"] == "PENDING" for c in cl)
    split = fc.claims_for({"news_id": "nw_x", "key_facts": ["A beat B 90-80; C had 30 points"],
                           "statistics": [{"player": "C", "stat": "PTS", "value": 30, "game": "A 90-80 B"}]})
    assert [c["kind"] for c in split] == ["score", "stat", "stat"]
    assert split[2]["value"] == 30


def test_fixture_claims_match_extraction(ep):
    for item in ep["items"]:
        extracted = {c["claim_id"] for c in fc.claims_for(item)}
        stored = {c["claim_id"] for c in ep["cbi"][item["news_id"]]}
        assert extracted <= stored


def test_ep001_statuses_reproducible(ep):
    for c in ep["claims"]:
        assert not validate("claim", c)
        assert fc.check(c)["status"] == c["status"], c["text"]
    sts = {c["text"]: c["status"] for c in ep["claims"]}
    assert sts["Boston has won nine straight regular-season games"] == "PENDING"
    assert sts["The 40-point margin is the biggest margin in EuroLeague history"] == "DISPUTED"
    assert sts["The 40-point margin is the biggest winning margin in Crvena Zvezda club history"] == "CONFIRMED"
    assert sum(s == "CONFIRMED" for s in sts.values()) == len(sts) - 2
    # every confirmed claim cites at least one category A/B URL from the EP001 source register
    for c in ep["claims"]:
        if c["status"] == "CONFIRMED":
            assert any(e["source_category"] in "AB" and e["url"].startswith("https://www.") for e in c["evidence"])


def test_status_rules_matrix():
    base = fc.make_claim("nw_t", "Milan face Efes on Friday", kind="opponent")
    c1 = fc.attach(base, fc.evidence("https://a.test/1", "C"))
    assert fc.evaluate(c1)[0] == "PENDING"
    c2 = fc.attach(c1, fc.evidence("https://b.test/2", "C"))
    assert fc.evaluate(c2)[0] == "CONFIRMED"
    same_domain = fc.attach(c1, fc.evidence("https://a.test/other", "C"))
    assert fc.evaluate(same_domain)[0] == "PENDING"
    stat = fc.make_claim("nw_t", "Tatum scored 35 points")
    two_c = fc.attach(fc.attach(stat, fc.evidence("https://a.test/1", "C")), fc.evidence("https://b.test/2", "C"))
    assert fc.evaluate(two_c)[0] == "PENDING"                     # strict kind: needs A/B
    assert fc.evaluate(fc.attach(stat, fc.evidence("https://nba.test/box", "A")))[0] == "CONFIRMED"
    assert fc.evaluate(fc.attach(stat, fc.evidence("https://d.test/x", "D")))[0] == "RUMOR"
    assert fc.evaluate(stat)[0] == "PENDING"
    retracted = dict(fc.attach(stat, fc.evidence("https://nba.test/box", "A")), status="RETRACTED")
    assert fc.evaluate(retracted)[0] == "RETRACTED"
    outdated = dict(stat, status="OUTDATED")
    assert fc.evaluate(outdated)[0] == "OUTDATED"
    minors = fc.attach(fc.make_claim("nw_t", "The 16-year-old guard joined the club", kind="other"),
                       fc.evidence("https://a.test/1", "C"))
    minors = fc.attach(minors, fc.evidence("https://b.test/1", "C"))
    assert fc.evaluate(minors)[0] == "PENDING"                    # minors = sensitive → A/B only


def test_quote_needs_verbatim_primary():
    q = fc.make_claim("nw_q", 'Banchi said "we found our identity"')
    assert q["kind"] == "quote" and q["sensitive"]
    wrong = fc.attach(q, fc.evidence("https://club.test/pr", "B", quote="Banchi praised the team's identity"))
    assert fc.evaluate(wrong)[0] == "PENDING"
    right = fc.attach(q, fc.evidence("https://club.test/pr", "B", quote="Coach Banchi: “We found our identity.”"))
    assert fc.evaluate(right)[0] == "CONFIRMED"


def test_negative_fixtures(neg):
    st = {i["fixture_key"]: [c for c in neg["claims"] if c["news_id"] == i["news_id"]] for i in neg["items"]}
    assert [c["status"] for c in st["neg_rumour"]] == ["RUMOR"]
    assert [c["status"] for c in st["neg_injury"]] == ["RUMOR"] and st["neg_injury"][0]["sensitive"]
    assert [c["status"] for c in st["neg_quote"]] == ["PENDING"]
    for item in neg["items"]:
        ok, reasons = fc.gate(item, claims=st[item["fixture_key"]])
        assert not ok and reasons
    # even labelled as rumour, a category-F-only rumour cannot pass; a sensitive injury never runs as rumour
    rum = dict(neg["items"][0], rumor_label=True)
    assert not fc.gate(rum, claims=st["neg_rumour"])[0]
    inj = dict(neg["items"][1], rumor_label=True)
    assert not fc.gate(inj, claims=[dict(c, evidence=[fc.evidence("https://d.test/x", "D")])
                                    for c in st["neg_injury"]])[0]


def test_labelled_rumour_needs_two_independent_c_d_sources():
    one = fc.check(fc.attach(fc.make_claim("nw_r", "Real Madrid could sign a guard next summer", kind="other"),
                             fc.evidence("https://journalist-d.test/x", "D")))
    assert one["status"] == "RUMOR"
    item = {"news_id": "nw_r", "status": "READY", "event_date": "2026-12-19"}
    assert not fc.gate(item, claims=[one])[0]                       # not labelled
    assert not fc.gate(dict(item, rumor_label=True), claims=[one])[0]  # single D source
    two = fc.check(fc.attach(one, fc.evidence("https://other-d.test/y", "D")))
    assert two["status"] == "RUMOR"
    assert fc.gate(dict(item, rumor_label=True), claims=[two]) == (True, [])
    no_date = fc.gate(dict(item, rumor_label=True, event_date=None), claims=[two])
    assert not no_date[0] and "event_date" in no_date[1][0]
    assert fc.gate(dict(item, rumor_label=True, event_date=None), claims=[two], require_event_date=False)[0]


def test_gate_ep001(ep):
    for item in ep["items"]:
        ok, reasons = fc.gate(item, claims=ep["cbi"][item["news_id"]])
        assert ok, (item["fixture_key"], reasons)
    bos = ep["by_key"]["bos"]
    cl = ep["cbi"][bos["news_id"]]
    pending = next(c for c in cl if c["status"] == "PENDING")
    ok, reasons = fc.gate(bos, [c["claim_id"] for c in cl], claims=cl)
    assert not ok and any(pending["claim_id"] in r for r in reasons)
    assert not fc.gate(bos, ["cl_unknown"], claims=cl)[0]
    assert not fc.gate(bos, claims=[])[0]
    assert not fc.gate(dict(bos, sensitive_flags=["recycled_suspect"]), claims=cl)[0]
    assert fc.item_verification_status(cl) == "VERIFIED"
    assert fc.item_verification_status([dict(c, on_screen=True) for c in cl]) == "PARTIAL"


def test_link_evidence_by_numbers_and_explicit_ids(ep):
    item = ep["by_key"]["giannis"]
    cl = fc.claims_for(item)
    recs = [{"news_id": item["news_id"], "url": "https://www.nba.com/game/sac-vs-mia-0022600404/box-score",
             "source_category": "A", "quote": "Antetokounmpo: 33 PTS, 10 REB, 6 AST, 3 STL, 6 BLK. Final 119-107."}]
    linked = fc.check_all(fc.link_evidence(cl, recs))
    assert [c["status"] for c in linked] == ["CONFIRMED"] * 3
    one = fc.link_evidence(cl, [{"claim_id": cl[0]["claim_id"], "url": "https://x.test", "source_category": "C"}])
    assert len(one[0]["evidence"]) == 1 and not one[1]["evidence"]


def test_second_review_ep001_script_passes(ep):
    r = fc.second_review(_script_text(), ep["claims"], ep["items"])
    assert r["ok"], r
    assert 40 in r["checked_numbers"] and 15000000 in r["checked_numbers"]
    assert "Red Star" in r["checked_names"]


def test_second_review_flags_unsupported(ep):
    bad = ("Five. In Europe, Red Star destroyed Besiktas by forty with forty-two assists. "
           "LeBron James watched from Belgrade. Boston has won nine straight regular-season games, ten in total.")
    r = fc.second_review(bad, ep["claims"], ep["items"])
    assert not r["ok"]
    assert 42 in r["unsupported_numbers"] and 10 not in r["unsupported_numbers"]  # 10 rebounds is a confirmed number
    assert "LeBron James" in r["unsupported_names"]
    # numbers only present in a PENDING/DISPUTED claim are not support
    only_bos = [c for c in ep["claims"] if c["news_id"] == ep["by_key"]["bos"]["news_id"]]
    r2 = fc.second_review("Boston has won nine straight.", [c for c in only_bos if c["status"] != "CONFIRMED"])
    assert r2["unsupported_numbers"] == [9]
