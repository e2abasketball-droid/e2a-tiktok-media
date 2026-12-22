import json

import pytest

from e2aweekly import analytics as A, experiments, learning
from e2aweekly.models import validate


def snap(**kw):
    base = dict(platform="instagram", post_id="p1", captured_at="2026-12-23T09:00:00+11:00", hours_since_publish=24, views=10000,
                reach=8000, likes=500, comments=40, shares=120, saves=90, profile_visits=200, follows=50, followers_at_publish=5000,
                source="manual")
    base.update(kw)
    return A.snapshot(**base)


def test_snapshot_valid_and_bucketed():
    s = snap(hours_since_publish=20)
    assert s["hours_since_publish"] == 24 and validate("analytics_snapshot", s) == []
    with pytest.raises(ValueError):
        snap(source="guess")


def test_normalise():
    n = A.normalise(snap())
    assert n["shares_per_1k"] == 12.0 and n["follows_per_1k"] == 5.0
    assert n["profile_visit_to_follow"] == 0.25 and n["follower_growth_pct"] == 1.0
    assert n["demo"] is False
    assert A.normalise(snap(views=0))["shares_per_1k"] is None


def test_demo_data_labelled_and_excluded():
    d = snap(post_id="demo", source="DEMO", follows=999)
    assert A.normalise(d)["demo"] and "excluded" in A.normalise(d)["label"]
    assert A.conclusions_allowed([d, snap()]) == [snap()]
    acct = [snap(post_id=f"a{i}", follows=10 * i) for i in range(1, 6)] + [d]
    r = A.relative(snap(post_id="me", follows=60), acct)
    assert r["n"] == 5 and r["account_median"] == 3.0 and r["ratio"] == 2.0
    assert A.relative(d, acct)["ratio"] is None


def test_importer_json_and_csv(tmp_path):
    rows = [{"postId": "x1", "network": "Instagram", "videoViews": "1200", "shares": "6", "newFollowers": "3", "hoursSincePublish": "70",
             "date": "2026-12-25"}]
    s = A.import_rows(rows)
    assert s[0]["views"] == 1200 and s[0]["follows"] == 3 and s[0]["hours_since_publish"] == 72 and s[0]["source"] == "metricool"
    p = tmp_path / "m.csv"
    p.write_text("id,plays,likes,custom_follow\nt1,500,20,4\n")
    s = A.import_rows(p, mapping={"custom_follow": "follows"}, platform="tiktok", source="manual")
    assert s[0]["platform"] == "tiktok" and s[0]["follows"] == 4 and s[0]["views"] == 500


def test_experiments_registry():
    ex = experiments.load()
    assert [e["experiment_id"] for e in ex] == [f"EXP-{i:03d}" for i in range(1, 11)]
    assert experiments.errors() == {}
    for e in ex:
        assert e["status"] == "planned" and e["min_sample"]["episodes_per_arm"] >= 4
        assert e["primary_metric"] in ("follows_per_1k", "shares_per_1k", "completion", "saves_per_1k")
    r = experiments.can_conclude(ex[0], {"control": 4, "variant": 1}, weeks=1)
    assert not r["ok"]
    assert experiments.can_conclude(ex[0], {"control": 4, "variant": 4}, weeks=8)["ok"]


def test_learning_log():
    es = learning.load()
    assert len(es) >= 10 and all(validate("learning_entry", e) == [] for e in es)
    cls = {e["classification"] for e in es}
    assert {"TECHNICAL_ERROR", "PRODUCTION_RULE", "HYPOTHESIS", "CONFIRMED_BY_EVIDENCE", "OBSERVATION", "BRAND_PREFERENCE"} <= cls
    assert not any(e["classification"] in ("HYPOTHESIS", "OBSERVATION") for e in learning.rules(es))
    tmp = []
    learning.add(tmp, "x", "HYPOTHESIS", "none yet")
    with pytest.raises(ValueError):
        learning.add(tmp, "y", "CONFIRMED_BY_EVIDENCE", " ")
