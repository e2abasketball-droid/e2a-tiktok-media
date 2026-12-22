import itertools
import json

import pytest

from e2aweekly import dedup
from e2aweekly.models import DATA, new_id

FX = DATA / "fixtures"


@pytest.fixture(scope="module")
def items():
    rows = json.loads((FX / "dedup_headlines.json").read_text())["headlines"]
    out = []
    for r in rows:
        it = dict(r)
        it["news_id"] = new_id("nw", r["primary_source"])
        out.append(it)
    assert len(out) >= 25
    return out


@pytest.mark.parametrize("text,expected", [
    ("thirty-seven assists", [37]), ("37 assists", [37]), ("one hundred and eleven points", [111]),
    ("fifteen million dollars", [15000000]), ("$15M fine", [15000000]), ("$15 million", [15000000]),
    ("fifteenth all-time", [15]), ("15th all-time", [15]), ("twenty-first season", [21]),
    ("33 points, ten rebounds and six blocks", [33, 10, 6]), ("two first-round picks", [2, 1]),
    ("won 113-73", [113, 73]), ("3.5 per game", [3.5]), ("no numbers here", []),
])
def test_parse_numbers(text, expected):
    assert dedup.parse_numbers(text) == expected


def test_small_ordinals_can_be_ignored():
    assert dedup.parse_numbers("two first-round picks", small_ordinals=False) == [2]
    assert dedup.parse_numbers("the first time in ninth place", small_ordinals=False) == [9]


def test_normalise_headline_equivalences():
    a = dedup.normalise_headline("Crvena Zvezda dish thirty-seven assists")
    b = dedup.normalise_headline("CRVENA ZVEZDA DISH 37 ASSISTS!")
    assert a == b == "crvena zvezda dish 37 assists"
    assert dedup.normalise_headline("Red Star rout Beşiktaş by 40") == "red star rout besiktas 40"
    assert dedup.normalise_headline("The Bucks' penalty, explained") == "bucks penalty explained"


def test_entities_use_aliases():
    it = {"headline": "Red Star rout Beşiktaş", "summary": "Giannis and the Bucks", "teams": ["KK Crvena Zvezda"]}
    assert dedup.item_entities(it) == {"Crvena Zvezda", "Besiktas", "Giannis Antetokounmpo", "Milwaukee Bucks"}


def test_scores_in_ignores_records():
    assert dedup.scores_in("won 118-115, now 8-10") == {frozenset((118, 115))}


def test_same_story_pairs_are_similar(items):
    by = {}
    for it in items:
        by.setdefault(it["group"], []).append(it)
    # every same-story group must be connected by at least a spanning set of above-threshold pairs
    for g, members in by.items():
        if len(members) < 2:
            continue
        best = max(dedup.similarity(a, b).score for a, b in itertools.combinations(members, 2))
        assert best >= dedup.DEFAULT_THRESHOLD, g


def test_near_misses_stay_apart(items):
    for a, b in itertools.combinations(items, 2):
        if a["group"] != b["group"]:
            s = dedup.similarity(a, b)
            assert s.score < dedup.DEFAULT_THRESHOLD, (a["headline"], b["headline"], s)


def test_two_different_celtics_games_conflict():
    a = {"news_id": "nw_a", "headline": "Tatum scores 35 as Celtics beat Pistons for ninth straight win",
         "summary": "Boston won 118-115.", "event_date": "2026-12-20"}
    b = {"news_id": "nw_b", "headline": "Celtics fall to Knicks 105-99 as winning streak ends",
         "summary": "", "event_date": "2026-12-23"}
    s = dedup.similarity(a, b)
    assert "different_scores" in s.parts["penalties"] and "different_event_dates" in s.parts["penalties"]
    assert s.score < 0.2


def test_group_recovers_expected_clusters(items):
    groups = dedup.group(items)
    label = {it["news_id"]: it["group"] for it in items}
    got = sorted(sorted(label[m] for m in g["members"]) for g in groups)
    expected = {}
    for it in items:
        expected.setdefault(it["group"], []).append(it["group"])
    assert got == sorted(sorted(v) for v in expected.values())


def test_primary_is_best_category_then_earliest(items):
    groups = {g["primary"]: g for g in dedup.group(items)}
    by_id = {it["news_id"]: it for it in items}
    prim = {by_id[p]["group"]: by_id[p] for p in groups}
    assert prim["mil"]["source_category"] == "A" and "nba.com" in prim["mil"]["primary_source"]
    assert prim["curry_15"]["source_category"] == "B"
    # two category-A items in the Red Star group: earliest publication wins
    assert prim["czv"]["headline"].startswith("Crvena Zvezda destroy")
    g = groups[prim["mil"]["news_id"]]
    assert len(g["supporting_sources"]) == 3 and prim["mil"]["primary_source"] not in g["supporting_sources"]
    # later items are tracked as updates
    assert {u["publication_date"] for u in g["updates"]} == {"2026-12-20", "2026-12-21"}


def test_group_id_deterministic_and_consolidate(items):
    g1 = dedup.group(items)
    g2 = dedup.group(list(reversed(items)))
    assert {g["group_id"] for g in g1} == {g["group_id"] for g in g2}
    cons = dedup.consolidate(items, g1)
    assert all(c["duplicate_group"] for c in cons)
    prims = dedup.primaries(items, g1)
    assert len(prims) == len(g1)
    mil = next(p for p in prims if p["group"] == "mil")
    assert mil["status"] == "GROUPED" and len(mil["supporting_sources"]) == 3
    dup = next(c for c in cons if c["group"] == "mil" and c["news_id"] != mil["news_id"])
    assert f"duplicate of {mil['news_id']}" in dup["notes"]


def test_same_url_always_grouped():
    a = {"news_id": "nw_1", "headline": "Totally different words", "primary_source": "https://x.test/a?utm_source=rss"}
    b = {"news_id": "nw_2", "headline": "Nothing in common", "primary_source": "https://www.x.test/a/"}
    assert len(dedup.group([a, b])) == 1


def test_real_radar_names_outside_alias_table_group():
    """22 Dec 2026 live radar: three outlets, one story, names not in the alias table."""
    from e2aweekly import dedup
    mk = lambda i, h: {"news_id": f"nw_r{i}", "headline": h, "publication_date": "2026-12-19", "primary_source": f"https://x{i}.example/a"}
    items = [mk(1, "Five-time WNBA MVP A'ja Wilson announces pregnancy, engagement to Miami Heat star Bam Adebayo - CBS Sports"),
             mk(2, "WNBA star A’ja Wilson and NBA’s Bam Adebayo announce they are expecting first child - The Guardian"),
             mk(3, "Bucks fined $15m for Trent Jr salary cap breach")]
    groups = dedup.group(items)
    sizes = sorted(len(g["members"]) if "members" in g else len(g.get("news_ids", [])) for g in groups)
    assert sizes == [1, 2], groups
