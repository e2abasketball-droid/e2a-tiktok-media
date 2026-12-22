"""Experiment registry (data/experiments.json, schema `experiment`). Rules: one variable per experiment, ≥ 4 episodes per arm,
no conclusion from one week, DEMO data never counts."""
from __future__ import annotations
import json

from .models import DATA, validate

PATH = DATA / "experiments.json"


def load() -> list[dict]:
    return json.loads(PATH.read_text())["experiments"] if PATH.exists() else []


def errors() -> dict:
    return {e["experiment_id"]: validate("experiment", e) for e in load() if validate("experiment", e)}


def can_conclude(exp: dict, episodes_by_arm: dict, weeks: int) -> dict:
    need = exp["min_sample"]["episodes_per_arm"]
    short = {arm: n for arm, n in episodes_by_arm.items() if n < need}
    ok = not short and weeks >= 2 and len(episodes_by_arm) >= 2
    return {"ok": ok, "reason": "sample sufficient" if ok else f"need ≥{need} real episodes per arm over ≥2 weeks; have {episodes_by_arm}, {weeks} week(s)"}
