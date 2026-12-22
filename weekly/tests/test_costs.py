import pytest

from e2aweekly import costs


def test_calibration_measured_from_ep001():
    c = costs.calibration()
    assert c["voice_credits_per_char"]["basis"] == "measured"
    assert 0.45 <= c["voice_credits_per_char"]["value"] <= 0.55
    assert c["music_credits_per_sec"]["value"] == pytest.approx(615 / 77, rel=1e-3)


def test_ep001_reproduces_measured_credits():
    e = costs.estimate(costs._ep001_chars(), 77.0)
    pe = e["per_episode"]
    assert abs(pe["voice_credits"]["value"] - 606) <= 2
    assert abs(pe["music_credits"]["value"] - 615) <= 2
    assert pe["stt_credits"]["value"] == pytest.approx(55, abs=1)
    assert all(v["basis"] in ("measured", "estimate", "unknown") for v in pe.values())


def test_unknowns_are_labelled():
    e = costs.estimate(1200, 75, avatar_sec=20)
    assert e["per_episode"]["avatar_usd"]["value"] is None and e["per_episode"]["avatar_usd"]["basis"] == "unknown"
    assert e["capacity"]["basis"] == "unknown"
    assert e["per_month"]["plan_usd"]["basis"] == "unknown"
    assert "unknown" in costs.table(e)


def test_capacity_with_budget_and_month_year():
    e = costs.estimate(1200, 75, episodes_per_month=4, plan_credit_budget=10000)
    per = e["per_episode"]["total_credits"]["value"]
    assert e["per_month"]["credits"]["value"] == 4 * per and e["per_year"]["credits"]["value"] == 48 * per
    assert e["capacity"]["remaining_after_weekly"]["value"] == 10000 - 4 * per
    assert e["capacity"]["episodes_affordable_per_month"]["value"] == 10000 // per


def test_reused_music_and_trial_hook():
    a = costs.estimate(1200, 75, new_music_per_episode=False, trial_hook_chars=100)
    assert a["per_episode"]["music_credits"]["value"] == 0
    assert a["per_episode"]["trial_hook_credits"]["value"] == round(100 * costs.calibration()["voice_credits_per_char"]["value"])
