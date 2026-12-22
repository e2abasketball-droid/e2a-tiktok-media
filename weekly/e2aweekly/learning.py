"""Learning log (data/learning.json, schema `learning_entry`). Every entry carries an evidence class so a hypothesis is never
treated as a rule: CONFIRMED_BY_EVIDENCE | OBSERVATION | HYPOTHESIS | BRAND_PREFERENCE | PRODUCTION_RULE | TECHNICAL_ERROR."""
from __future__ import annotations
import json

from .models import DATA, validate, today

PATH = DATA / "learning.json"
CLASSES = ["CONFIRMED_BY_EVIDENCE", "OBSERVATION", "HYPOTHESIS", "BRAND_PREFERENCE", "PRODUCTION_RULE", "TECHNICAL_ERROR"]


def load() -> list[dict]:
    return json.loads(PATH.read_text())["entries"] if PATH.exists() else []


def add(entries: list[dict], statement: str, classification: str, evidence: str, **kw) -> dict:
    if classification not in CLASSES: raise ValueError(classification)
    if classification == "CONFIRMED_BY_EVIDENCE" and not evidence.strip(): raise ValueError("confirmed entries need evidence")
    e = {"schema_version": 1, "entry_id": f"LRN-{len(entries) + 1:03d}", "date": kw.pop("date", today()), "statement": statement,
         "classification": classification, "evidence": evidence, "status": "active", **kw}
    errs = validate("learning_entry", e)
    if errs: raise ValueError(errs)
    entries.append(e); return e


def rules(entries: list[dict] | None = None) -> list[dict]:
    """Entries the pipeline may enforce (never HYPOTHESIS/OBSERVATION)."""
    return [e for e in (entries if entries is not None else load())
            if e["status"] == "active" and e["classification"] in ("PRODUCTION_RULE", "BRAND_PREFERENCE", "CONFIRMED_BY_EVIDENCE", "TECHNICAL_ERROR")]
