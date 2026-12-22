import json

import pytest

from e2aweekly import taxonomy as tx
from e2aweekly.models import DATA

FX = DATA / "fixtures"


@pytest.fixture(scope="module")
def ep001():
    return {it["fixture_key"]: it for it in json.loads((FX / "ep001_items.json").read_text())}


def test_26_categories_unique_with_rules():
    cats = tx.categories()
    assert len(cats) == 26
    ids = [c["id"] for c in cats]
    assert len(set(ids)) == 26
    for c in cats:
        assert c["keywords"] or c["patterns"], c["id"]
        assert set(c["emotions"]) <= set(tx.EMOTIONS)


def test_fold_accents_possessive_numbers():
    assert tx.fold("Beşiktaş's 113-73 win") == "besiktas 113 73 win"
    assert tx.fold("15,000,000 and 3.5") == "15000000 and 3.5"
    assert tx.fold("Ferroviário de Maputo") == "ferroviario de maputo"


@pytest.mark.parametrize("comp,region", [
    ("NBA", "NBA"), ("Turkish Airlines EuroLeague", "EUROPE"), ("Liga Endesa", "EUROPE"), ("EuroCup", "EUROPE"),
    ("Basketball Champions League", "EUROPE"), ("WNBA", "WOMEN"), ("FIBA WBLA", "WOMEN"), ("EuroLeague Women", "WOMEN"),
    ("NBL", "INTERNATIONAL"), ("B.League", "INTERNATIONAL"), ("BAL", "INTERNATIONAL"), ("Olympics", "INTERNATIONAL"),
    ("NCAA", "NCAA"), ("G League", "NBA"), ("Unknown Pub League", "OTHER"), (None, "OTHER")])
def test_region_map(comp, region):
    assert tx.region_for(comp) == region


def test_detect_competition_longest_alias_first():
    assert tx.detect_competition("Al Ahly win the FIBA WBLA title") == "FIBA Women's Basketball League Africa"
    assert tx.detect_competition("one shy of the EuroLeague record") == "EuroLeague"
    assert tx.detect_competition("a quiet night") is None


def test_entities_aliases_and_span_consumption():
    ents = tx.find_entities("Red Star beat Beşiktaş; Giannis for Miami; the Houston Comets are back; Steph Curry at the Bucks")
    assert ents == ["Crvena Zvezda", "Besiktas", "Giannis Antetokounmpo", "Miami Heat", "Houston Comets",
                    "Stephen Curry", "Milwaukee Bucks"]
    assert tx.canonical_entity("Red Star") == "Crvena Zvezda"
    assert tx.canonical_entity("Bucks") == "Milwaukee Bucks"
    assert tx.canonical_entity("Nobody Special") is None
    # minutes abbreviation must not become Minnesota
    assert tx.find_entities("31 points in 30 min") == []


def test_classify_ep001(ep001):
    c = {k: tx.classify(v) for k, v in ep001.items()}
    assert "institutional_decisions" in c["mil"] and "controversies" in c["mil"]
    assert c["curry"][0] == "records"
    assert "big_games" in c["bos"]
    assert "individual_performances" in c["giannis"]
    assert {"records", "european_basketball"} <= set(c["czv"])
    assert {"european_basketball", "comebacks", "great_coaches"} <= set(c["milan"])
    assert c["wnba"][0] == "womens_basketball" and "history" in c["wnba"]
    assert {"womens_basketball", "international"} <= set(c["ahly"])


def test_classify_other_categories():
    rumour = {"headline": "Real Madrid reportedly eyeing NBA guard, sources say", "competition": "Liga ACB"}
    assert "rumours" in tx.classify(rumour)
    inj = {"headline": "Star guard ruled out with torn ACL after surgery", "competition": "NBA"}
    assert tx.classify(inj)[0] == "injuries"
    trade = {"headline": "Kings acquire wing in three-team trade before deadline", "competition": "NBA"}
    assert "trades" in tx.classify(trade)
    rule = {"headline": "FIBA rules: new shot clock rule change explained", "competition": "FIBA"}
    assert "rule_changes" in tx.classify(rule)
    youth = {"headline": "17-year-old academy prospect debuts in Liga Endesa", "competition": "Liga ACB"}
    assert {"prospects", "european_basketball"} <= set(tx.classify(youth))
    tact = {"headline": "How Milan's zone defence stopped Efes", "competition": "EuroLeague", "tactical_detail": "2-3 zone"}
    assert "tactical" in tx.classify(tact)


def test_emotions_and_tag(ep001):
    assert "learning" in tx.emotions(ep001["mil"])
    assert "pride" in tx.emotions(ep001["ahly"])
    assert "surprise" in tx.emotions(ep001["czv"])
    t = tx.tag({k: v for k, v in ep001["wnba"].items() if k not in ("region", "category", "emotion")})
    assert t["region"] == "WOMEN" and t["category"] and set(t["emotion"]) <= set(tx.EMOTIONS)
