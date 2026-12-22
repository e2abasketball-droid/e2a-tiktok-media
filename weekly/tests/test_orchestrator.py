import json

import pytest

from e2aweekly import orchestrator as O
from e2aweekly.models import ROOT

TS = "2026-12-27T09:00:00+11:00"


@pytest.fixture
def ep(tmp_path):
    return O.Episode("ep002", base=tmp_path / "episodes", jobs_log=tmp_path / "jobs.jsonl")


def walk(ep, states):
    for s in states: ep.transition(s, "test")


def test_happy_path_requires_human_gates(ep, tmp_path):
    walk(ep, ["COLLECTING", "DEDUPLICATING", "VERIFYING", "READY_FOR_EDITORIAL"])
    with pytest.raises(O.GateError, match="approval record"):
        ep.transition("EDITORIAL_APPROVED")
    ep.approve("EDITORIAL_APPROVED", "owner", TS)
    walk(ep, ["EDITORIAL_APPROVED", "SCRIPTING", "SCRIPT_READY", "ASSET_PREPARATION", "READY_FOR_RENDER", "RENDERING", "QA",
              "AWAITING_APPROVAL"])
    with pytest.raises(O.GateError):
        ep.transition("APPROVED")
    ep.approve("APPROVED", "owner", TS)
    walk(ep, ["APPROVED", "ARCHIVED"])
    st = json.loads((tmp_path / "episodes/ep002/state.json").read_text())
    assert st["state"] == "ARCHIVED"
    gated = [h for h in st["history"] if h["to"] in ("EDITORIAL_APPROVED", "APPROVED")]
    assert all(h["approval_id"] for h in gated)


def test_illegal_transitions_and_block(ep):
    with pytest.raises(O.GateError):
        ep.transition("RENDERING")
    ep.transition("COLLECTING"); ep.block("source outage")
    assert ep.current == "BLOCKED"
    ep.transition("COLLECTING")
    with pytest.raises(ValueError):
        ep.transition("PUBLISHED")


@pytest.mark.parametrize("approver,ts", [("", TS), ("owner", ""), ("owner", "yesterday")])
def test_approval_needs_approver_and_timestamp(ep, approver, ts):
    with pytest.raises(O.GateError):
        ep.approve("EDITORIAL_APPROVED", approver, ts)


def test_state_persists_and_reloads(ep, tmp_path):
    ep.transition("COLLECTING")
    again = O.Episode.load("ep002", base=tmp_path / "episodes", jobs_log=tmp_path / "jobs.jsonl")
    assert again.current == "COLLECTING"


def test_idempotent_step(ep):
    calls = []
    fn = lambda inp: calls.append(inp) or {"words": 171}
    a = ep.run_step("script", {"stories": [1, 2]}, fn)
    b = ep.run_step("script", {"stories": [1, 2]}, fn)
    assert a == b and len(calls) == 1
    ep.run_step("script", {"stories": [1, 2, 3]}, fn)          # different input hash → runs
    assert len(calls) == 2


def test_credit_step_needs_approval_and_is_never_respent(ep):
    calls = []
    gen = lambda inp: calls.append(1) or {"generation_id": "g1"}
    with pytest.raises(O.GateError, match="VOICE_GENERATION"):
        ep.run_step("voice", {"text": "[excited] hi"}, gen)
    ep.approve("VOICE_GENERATION", "owner", TS, "approved 610 credits")
    ep.run_step("voice", {"text": "[excited] hi"}, gen, cost={"item": "voice", "quantity": 610})
    ep.run_step("voice", {"text": "[excited] hi"}, gen, cost={"item": "voice", "quantity": 610})
    assert len(calls) == 1
    assert len(ep.state["costs"]) == 1 and ep.state["costs"][0]["approval_ref"]
    from e2aweekly.models import validate
    assert validate("cost_record", ep.state["costs"][0]) == []


def test_retries_limited_with_backoff(ep, tmp_path):
    calls, sleeps = [], []
    def boom(inp):
        calls.append(1); raise IOError("feed down")
    with pytest.raises(RuntimeError):
        ep.run_step("collect", {"w": 1}, boom, sleep=sleeps.append)
    assert len(calls) == O.MAX_RETRIES + 1 and sleeps == [1.0, 2.0]
    lines = [json.loads(l) for l in (tmp_path / "jobs.jsonl").read_text().splitlines()]
    assert sum(l["event"] == "step_error" for l in lines) == 3


def test_failed_credit_step_is_not_auto_retried(ep):
    ep.approve("VOICE_GENERATION", "owner", TS)
    calls = []
    def boom(inp):
        calls.append(1); raise IOError("timeout")
    with pytest.raises(RuntimeError):
        ep.run_step("voice", {"t": 1}, boom, sleep=lambda s: None)
    assert len(calls) == 1


def test_schedule_prepared_only():
    s = json.loads((ROOT / "data/schedule.json").read_text())
    assert s["enabled"] is False
    assert s["timezones"] == {"primary": "Australia/Sydney", "secondary": "Europe/Madrid"}
    assert {d for w in s["week"] for d in w["days"]} == {"Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"}
