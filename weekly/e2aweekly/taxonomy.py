"""Editorial taxonomy: 26 categories, competition→region map, entity aliases, emotion tagging.

All matching runs on *folded* text (lowercase, accents stripped, punctuation → spaces) so that
"Beşiktaş", "BESIKTAS" and "Besiktas" are the same token. Rules live in ``data/taxonomy.json``.
"""
from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

from .models import DATA

TAXONOMY_PATH = DATA / "taxonomy.json"
REGIONS = ("NBA", "EUROPE", "INTERNATIONAL", "WOMEN", "NCAA", "OTHER")
EMOTIONS = ("surprise", "admiration", "curiosity", "humour", "learning", "competitive", "pride", "human")

_POSSESSIVE = re.compile(r"(\w)['’]s\b")
_TOKEN = re.compile(r"\d+(?:\.\d+)?[a-z]*|[a-z]+")


def fold(text: str | None) -> str:
    """Lowercase, strip accents and possessive 's, keep word/number tokens separated by single spaces."""
    if not text:
        return ""
    t = unicodedata.normalize("NFKD", str(text))
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    t = t.replace("ı", "i").replace("ß", "ss").replace("ø", "o").replace("đ", "d").replace("ł", "l")
    t = _POSSESSIVE.sub(r"\1", t).lower()
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)          # 15,000,000 → 15000000
    return " ".join(_TOKEN.findall(t))


def tokens(text: str | None) -> list[str]:
    return fold(text).split()


@lru_cache(None)
def load(path: str | None = None) -> dict:
    return json.loads(Path(path or TAXONOMY_PATH).read_text(encoding="utf-8"))


def categories() -> list[dict]:
    return load()["categories"]


def category_ids() -> list[str]:
    return [c["id"] for c in categories()]


def _phrase_re(phrase: str) -> re.Pattern:
    return re.compile(r"(?<![a-z0-9])" + re.escape(fold(phrase)) + r"(?![a-z0-9])")


@lru_cache(None)
def _compiled_categories():
    out = []
    for c in categories():
        kws = [(k, _phrase_re(k)) for k in c.get("keywords", []) if fold(k)]
        pats = [re.compile(p) for p in c.get("patterns", [])]
        out.append((c["id"], kws, pats, tuple(c.get("emotions", []))))
    return tuple(out)


# ----------------------------------------------------------------------------------------- competitions
@lru_cache(None)
def _competition_aliases() -> tuple:
    rows = []
    for name, spec in load()["competitions"].items():
        for a in {name, *spec.get("aliases", [])}:
            f = fold(a)
            if f:
                rows.append((f, name, spec["region"]))
    rows.sort(key=lambda r: -len(r[0]))           # longest alias first ("fiba wbla" before "fiba")
    return tuple(rows)


def canonical_competition(name: str | None) -> str | None:
    """Exact (folded) alias lookup: 'Turkish Airlines EuroLeague' → 'EuroLeague'."""
    f = fold(name)
    for alias, canon, _ in _competition_aliases():
        if alias == f:
            return canon
    return None


def detect_competition(text: str | None) -> str | None:
    """First competition alias found in free text (longest alias wins)."""
    f = " " + fold(text) + " "
    for alias, canon, _ in _competition_aliases():
        if f" {alias} " in f:
            return canon
    return None


def region_for(competition: str | None) -> str:
    """Competition name/alias → region enum (NBA/EUROPE/INTERNATIONAL/WOMEN/NCAA/OTHER)."""
    if not competition:
        return "OTHER"
    canon = canonical_competition(competition) or detect_competition(competition)
    if canon:
        return load()["competitions"][canon]["region"]
    return "OTHER"


def region_label(region: str) -> str:
    return load().get("region_labels", {}).get(region, region.title())


# ----------------------------------------------------------------------------------------- entities
@lru_cache(None)
def entity_aliases() -> tuple:
    """(folded alias tokens tuple, canonical, type) sorted longest-first, for span-consuming matching."""
    ents = load()["entities"]
    rows = []
    for etype in ("teams", "players"):
        for canon, spec in ents[etype].items():
            for a in {canon, *spec.get("aliases", [])}:
                toks = tuple(fold(a).split())
                if toks:
                    rows.append((toks, canon, etype[:-1]))
    rows.sort(key=lambda r: (-len(r[0]), -sum(map(len, r[0]))))
    return tuple(rows)


def entity_info(canonical: str) -> dict:
    ents = load()["entities"]
    if canonical in ents["teams"]:
        return {"type": "team", **ents["teams"][canonical]}
    if canonical in ents["players"]:
        return {"type": "player", **ents["players"][canonical]}
    return {}


def find_entities(text: str | None) -> list[str]:
    """Canonical entities mentioned in text, in order of first appearance (longest alias wins)."""
    toks = tokens(text)
    used = [False] * len(toks)
    found: list[tuple[int, str]] = []
    for alias, canon, _ in entity_aliases():
        n = len(alias)
        for i in range(len(toks) - n + 1):
            if any(used[i:i + n]) or tuple(toks[i:i + n]) != alias:
                continue
            for k in range(i, i + n):
                used[k] = True
            found.append((i, canon))
    seen, out = set(), []
    for _, c in sorted(found):
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out


def canonical_entity(name: str | None) -> str | None:
    """Exact alias → canonical ('Red Star' → 'Crvena Zvezda'); None if unknown."""
    f = tuple(fold(name).split())
    for alias, canon, _ in entity_aliases():
        if alias == f:
            return canon
    return None


# ----------------------------------------------------------------------------------------- classify
def item_text(item: dict) -> str:
    parts = [item.get("headline", ""), item.get("summary", ""), " ".join(item.get("key_facts") or []),
             item.get("competition", ""), item.get("tactical_detail") or ""]
    return " ".join(p for p in parts if p)


def classify_scores(item: dict) -> dict[str, float]:
    """Score every category for an item (keyword hit = 1, regex hit = 2, structural rule = 3)."""
    text = fold(item_text(item))
    scores: dict[str, float] = {}
    for cid, kws, pats, _ in _compiled_categories():
        s = sum(1.0 for _, rx in kws if rx.search(text)) + sum(2.0 for p in pats if p.search(text))
        if s:
            scores[cid] = s
    region = item.get("region") or region_for(item.get("competition"))
    structural = {"EUROPE": "european_basketball", "WOMEN": "womens_basketball", "INTERNATIONAL": "international"}
    if region in structural:
        scores[structural[region]] = scores.get(structural[region], 0) + 3.0
    comp = canonical_competition(item.get("competition")) or ""
    if region == "WOMEN" and comp and region_for(comp) == "WOMEN" and ("FIBA" in comp or "Africa" in comp):
        scores["international"] = scores.get("international", 0) + 2.0
    if item.get("tactical_detail"):
        scores["tactical"] = scores.get("tactical", 0) + 3.0
    if any(f in (item.get("sensitive_flags") or []) for f in ("injury",)):
        scores["injuries"] = scores.get("injuries", 0) + 3.0
    return scores


def classify(item: dict, min_score: float = 1.0, max_labels: int = 6) -> list[str]:
    """Multi-label classification, strongest first; ties broken by taxonomy order."""
    order = {cid: i for i, cid in enumerate(category_ids())}
    sc = classify_scores(item)
    ranked = sorted((c for c, s in sc.items() if s >= min_score), key=lambda c: (-sc[c], order[c]))
    return ranked[:max_labels]


def emotions(item: dict, categories_: list[str] | None = None, max_n: int = 3) -> list[str]:
    """Heuristic emotion tags from keyword rules + category defaults."""
    text = " " + fold(item_text(item)) + " "
    score = {e: 0.0 for e in EMOTIONS}
    for emo, kws in load()["emotion_rules"].items():
        for k in kws:
            if _phrase_re(k).search(text):
                score[emo] += 1.0
    cat_emos = {cid: emos for cid, _, _, emos in _compiled_categories()}
    for i, cid in enumerate(categories_ if categories_ is not None else classify(item)):
        for e in cat_emos.get(cid, ()):
            score[e] += 0.5 / (1 + i)
    ranked = sorted((e for e in EMOTIONS if score[e] > 0), key=lambda e: (-score[e], EMOTIONS.index(e)))
    return ranked[:max_n]


def tag(item: dict) -> dict:
    """Return a copy with region, category and emotion filled (existing non-empty values kept)."""
    out = dict(item)
    if not out.get("region") or out["region"] == "OTHER":
        out["region"] = region_for(out.get("competition")) if out.get("competition") else (out.get("region") or "OTHER")
    if not out.get("category"):
        out["category"] = classify(out)
    if not out.get("emotion"):
        out["emotion"] = emotions(out, out["category"])
    return out
