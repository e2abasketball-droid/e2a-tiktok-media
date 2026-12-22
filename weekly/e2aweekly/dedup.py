"""Duplicate detection: normalised headlines, entity keys, numbers, date proximity → union-find groups.

Similarity (0–1) = 0.30·token-Jaccard + 0.10·char-trigram-Jaccard + 0.35·shared-entities
                 + 0.15·shared-numbers + 0.10·date-proximity − conflict penalties
(conflicts: different final scores in both texts = different games; event dates > 2 days apart).
Weights are explicit in ``SIM_WEIGHTS`` and covered by realistic fixtures in tests/test_dedup.py.
"""
from __future__ import annotations

import datetime as _dt
import re
from dataclasses import dataclass, field

from . import taxonomy
from .models import new_id

# ----------------------------------------------------------------------------------------- numbers
UNITS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
    "seventeen eighteen nineteen".split())}
TENS = {w: 10 * (i + 2) for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}
SCALES = {"hundred": 100, "thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
ORD_UNITS = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8,
             "ninth": 9, "tenth": 10, "eleventh": 11, "twelfth": 12, "thirteenth": 13, "fourteenth": 14,
             "fifteenth": 15, "sixteenth": 16, "seventeenth": 17, "eighteenth": 18, "nineteenth": 19}
ORD_TENS = {"twentieth": 20, "thirtieth": 30, "fortieth": 40, "fiftieth": 50, "sixtieth": 60, "seventieth": 70,
            "eightieth": 80, "ninetieth": 90}
SMALL_ORDINAL_WORDS = {"first", "second", "third"}       # usually not numeric claims ("first time")
_DIGIT_TOKEN = re.compile(r"^(\d+(?:\.\d+)?)(st|nd|rd|th|k|m|bn|b)?$")
_SUFFIX_MULT = {"k": 1_000, "m": 1_000_000, "bn": 1_000_000_000, "b": 1_000_000_000}


def _num(v: float):
    return int(v) if float(v).is_integer() else v


def _number_word_run(toks: list[str], i: int):
    """Parse an English number-word run starting at toks[i]; return (value, next_index, is_ordinal) or None."""
    total, current, j, last, consumed, ordinal = 0, 0, i, None, False, False
    while j < len(toks):
        t = toks[j]
        if t in UNITS or t in ORD_UNITS:
            v = UNITS.get(t, ORD_UNITS.get(t))
            if last == "unit" or (last == "tens" and v >= 10):
                break
            current += v
            last, consumed = "unit", True
            j += 1
            if t in ORD_UNITS:
                ordinal = True
                break
        elif t in TENS or t in ORD_TENS:
            if last in ("unit", "tens"):
                break
            current += TENS.get(t, ORD_TENS.get(t))
            last, consumed = "tens", True
            j += 1
            if t in ORD_TENS:
                ordinal = True
                break
        elif t in SCALES and consumed:
            s = SCALES[t]
            if s == 100:
                current = (current or 1) * 100
            else:
                total += (current or 1) * s
                current = 0
            last = "scale"
            j += 1
        elif t == "and" and consumed and last == "scale" and j + 1 < len(toks) and (
                toks[j + 1] in UNITS or toks[j + 1] in TENS):
            j += 1
        else:
            break
    if not consumed:
        return None
    return total + current, j, ordinal


def words_to_digits(text: str, small_ordinals: bool = True) -> list[str]:
    """Folded tokens with number words / suffixed digits turned into plain digit tokens.

    'thirty-seven assists' → ['37', 'assists']; '$15M' and 'fifteen million' → ['15000000'];
    'fifteenth' / '15th' → ['15']; 'one hundred and eleven' → ['111'].
    """
    toks = taxonomy.tokens(text)
    out: list[str] = []
    i = 0
    while i < len(toks):
        t = toks[i]
        m = _DIGIT_TOKEN.match(t)
        if m:
            v = float(m.group(1))
            suf = m.group(2)
            if suf in _SUFFIX_MULT:
                v *= _SUFFIX_MULT[suf]
            elif i + 1 < len(toks) and toks[i + 1] in SCALES and toks[i + 1] != "hundred":
                v *= SCALES[toks[i + 1]]
                i += 1
            out.append(str(_num(v)))
            i += 1
            continue
        if not small_ordinals and t in SMALL_ORDINAL_WORDS:
            out.append(t)
            i += 1
            continue
        run = _number_word_run(toks, i)
        if run:
            v, j, _ = run
            out.append(str(_num(v)))
            i = j
            continue
        out.append(t)
        i += 1
    return out


_MONTHS = ("jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec|january|february|march|april|june|july|"
           "august|september|october|november|december")
_DATE_EXPR = re.compile(
    rf"\b\d{{4}}-\d{{2}}-\d{{2}}\b|\b(?:{_MONTHS})\.? \d{{1,2}}(?:st|nd|rd|th)?(?:,? \d{{4}})?\b|"
    rf"\b\d{{1,2}}(?:st|nd|rd|th)? (?:{_MONTHS})\.?(?:,? \d{{4}})?\b", re.I)


def strip_dates(text: str) -> str:
    return _DATE_EXPR.sub(" ", text or "")


def parse_numbers(text: str, small_ordinals: bool = True, drop_dates: bool = False) -> list:
    """All numbers in text (digits and English number words), as int/float, in order."""
    src = strip_dates(text) if drop_dates else (text or "")
    out = []
    for t in words_to_digits(src, small_ordinals=small_ordinals):
        if re.fullmatch(r"\d+(?:\.\d+)?", t):
            out.append(_num(float(t)))
    return out


_SCORE = re.compile(r"\b(\d{2,3})\s*[-–—:]\s*(\d{2,3})\b")


def scores_in(text: str) -> set[frozenset]:
    """Final-score pairs like 118-115 (order-insensitive); W-L records (both < 40 and small) excluded."""
    out = set()
    for a, b in _SCORE.findall(text or ""):
        a, b = int(a), int(b)
        if max(a, b) >= 40 and a != b:
            out.add(frozenset((a, b)))
    return out


# ----------------------------------------------------------------------------------------- headlines
STOPWORDS = set("""a an the of in on at to for and or with by as is are was were be been after before vs v versus from
his her their its this that it he she they has have had just now over into than then up down out new s says said
will can could would amid while""".split())


def normalise_headline(text: str) -> str:
    """Accents/case/punctuation folded, number words → digits, stopwords removed."""
    return " ".join(t for t in words_to_digits(text) if t not in STOPWORDS)


def _trigrams(s: str) -> set[str]:
    s = f"  {s} "
    return {s[i:i + 3] for i in range(len(s) - 2)}


def _jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def _overlap(a: set, b: set, floor: int = 1) -> float:
    """|A∩B| / max(floor, min(|A|, |B|)); floor=2 stops one shared name from counting as a full match."""
    return len(a & b) / max(floor, min(len(a), len(b))) if a and b else 0.0


def _parse_day(s: str | None):
    if not s:
        return None
    try:
        return _dt.date.fromisoformat(str(s)[:10])
    except ValueError:
        return None


_OUTLET_SUFFIX = re.compile(r"\s+[-|–]\s+[^-|–]{2,60}$")
_PROPER = re.compile(r"\b([A-Z][a-zA-Z'’\.]+(?:\s+(?:de|van|der|da|di|le)?\s*[A-Z][a-zA-Z'’\-]+){1,2})\b")
_NOT_NAMES = {"Round", "Highlights", "Game", "Live", "Breaking", "Sources", "Report", "Watch", "Big", "News", "Five", "Time"}


def strip_outlet(headline: str) -> str:
    """Aggregator feeds append ' - Outlet'; keep the story text only."""
    return _OUTLET_SUFFIX.sub("", headline or "").strip()


def proper_names(text: str) -> set[str]:
    """Fallback entity extraction for names missing from the alias table (e.g. 'A'ja Wilson', 'Bam Adebayo')."""
    out = set()
    for m in _PROPER.finditer(text or ""):
        words = [re.sub(r"['’]s$", "", w) for w in m.group(1).split()]
        words = [w for w in words if w not in _NOT_NAMES and not (len(w) > 1 and w.isupper())]
        if len(words) >= 2:
            name = " ".join(words[-2:])
            if not taxonomy.canonical_entity(name):
                out.add(name.lower().replace("’", "'"))
    return out


def item_entities(item: dict) -> set[str]:
    text = " ".join([strip_outlet(item.get("headline", "")), item.get("summary", "")])
    ents = set(taxonomy.find_entities(text))
    known = {e.lower() for e in ents}
    ents |= {n for n in proper_names(strip_outlet(item.get("headline", ""))) if not any(n in k or k in n for k in known)}
    for name in (item.get("teams") or []) + (item.get("players") or []):
        ents.add(taxonomy.canonical_entity(name) or name)
    return ents


def item_numbers(item: dict) -> set:
    text = " ".join([item.get("headline", ""), item.get("summary", ""), " ".join(item.get("key_facts") or [])])
    return {n for n in parse_numbers(text, small_ordinals=False, drop_dates=True)
            if n >= 2 and not (isinstance(n, int) and 1900 <= n <= 2100)}   # years: date proximity covers time


SIM_WEIGHTS = {"tokens": 0.30, "trigrams": 0.10, "entities": 0.35, "numbers": 0.15, "date": 0.10}
SCORE_CONFLICT_PENALTY = 0.35
DATE_CONFLICT_PENALTY = 0.30


@dataclass
class Similarity:
    score: float
    parts: dict = field(default_factory=dict)


def _features(item: dict) -> dict:
    h = normalise_headline(strip_outlet(item.get("headline", "")))
    return {"tokens": set(h.split()), "tri": _trigrams(h), "ents": {e.lower().replace("’", "'") for e in item_entities(item)}, "nums": item_numbers(item),
            "scores": scores_in(" ".join([item.get("headline", ""), item.get("summary", "")])),
            "event": _parse_day(item.get("event_date")),
            "day": _parse_day(item.get("event_date")) or _parse_day(item.get("publication_date"))}


def _date_prox(a, b) -> float:
    if not a or not b:
        return 0.5
    d = abs((a - b).days)
    return 1.0 if d <= 1 else 0.5 if d <= 3 else 0.2 if d <= 7 else 0.0


def similarity(a: dict, b: dict, _fa: dict | None = None, _fb: dict | None = None) -> Similarity:
    fa, fb = _fa or _features(a), _fb or _features(b)
    parts = {"tokens": _jaccard(fa["tokens"], fb["tokens"]), "trigrams": _jaccard(fa["tri"], fb["tri"]),
             "entities": _overlap(fa["ents"], fb["ents"], floor=2), "numbers": _overlap(fa["nums"], fb["nums"]),
             "date": _date_prox(fa["day"], fb["day"])}
    score = sum(SIM_WEIGHTS[k] * v for k, v in parts.items())
    penalties = []
    if fa["scores"] and fb["scores"] and not (fa["scores"] & fb["scores"]):
        score -= SCORE_CONFLICT_PENALTY
        penalties.append("different_scores")
    if fa["event"] and fb["event"] and abs((fa["event"] - fb["event"]).days) > 2:
        score -= DATE_CONFLICT_PENALTY
        penalties.append("different_event_dates")
    parts["penalties"] = penalties
    parts["shared_entities"] = sorted(fa["ents"] & fb["ents"])
    parts["shared_numbers"] = sorted(fa["nums"] & fb["nums"])
    return Similarity(round(max(0.0, min(1.0, score)), 4), parts)


# ----------------------------------------------------------------------------------------- grouping
class _UF:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[max(ra, rb)] = min(ra, rb)


DEFAULT_THRESHOLD = 0.45
_CAT_RANK = {c: i for i, c in enumerate("ABCDEF")}


def source_category(item: dict, sources: dict | None = None) -> str:
    """Category letter of the item's source: explicit field, then sources registry, else 'F' (unknown)."""
    if item.get("source_category") in _CAT_RANK:
        return item["source_category"]
    if sources and item.get("source_id") in sources:
        return sources[item["source_id"]].get("category", "F")
    return "F"


def _canon_url(u: str) -> str:
    from .collect import canonical_url  # local import: collect depends on taxonomy only
    return canonical_url(u)


def group(items: list[dict], threshold: float = DEFAULT_THRESHOLD, sources: dict | None = None) -> list[dict]:
    """Group duplicate items. Returns one dict per group (singletons included), ordered by primary date.

    Group = {group_id, primary, members, supporting_sources, updates, pairs}.
    Primary = lowest source category letter (A best), then earliest publication_date, then news_id.
    """
    n = len(items)
    feats = [_features(it) for it in items]
    uf = _UF(n)
    pairs = []
    urls: dict[str, int] = {}
    for i, it in enumerate(items):
        u = _canon_url(it.get("primary_source", "")) if it.get("primary_source", "").startswith("http") else ""
        if u:
            if u in urls:
                uf.union(urls[u], i)
                pairs.append((items[urls[u]]["news_id"], it["news_id"], 1.0))
            else:
                urls[u] = i
    for i in range(n):
        for j in range(i + 1, n):
            s = similarity(items[i], items[j], feats[i], feats[j])
            if s.score >= threshold:
                uf.union(i, j)
                pairs.append((items[i]["news_id"], items[j]["news_id"], s.score))
    clusters: dict[int, list[int]] = {}
    for i in range(n):
        clusters.setdefault(uf.find(i), []).append(i)
    groups = []
    for idx in clusters.values():
        members = [items[i] for i in idx]
        primary = min(members, key=lambda m: (_CAT_RANK.get(source_category(m, sources), 9),
                                              m.get("publication_date") or "9999", m["news_id"]))
        ids = {m["news_id"] for m in members}
        supporting = []
        for m in members:
            for u in [m.get("primary_source")] + list(m.get("supporting_sources") or []):
                if u and u != primary.get("primary_source") and u not in supporting:
                    supporting.append(u)
        p_nums = item_numbers(primary)
        updates = []
        for m in sorted(members, key=lambda m: (m.get("publication_date") or "", m["news_id"])):
            if m is primary:
                continue
            if (m.get("publication_date") or "") > (primary.get("publication_date") or ""):
                updates.append({"news_id": m["news_id"], "publication_date": m.get("publication_date"),
                                "new_numbers": sorted(item_numbers(m) - p_nums)})
        groups.append({
            "group_id": new_id("dg", primary["news_id"]),
            "primary": primary["news_id"],
            "members": sorted(ids, key=lambda x: [m["news_id"] for m in members].index(x)),
            "supporting_sources": supporting,
            "updates": updates,
            "pairs": [p for p in pairs if p[0] in ids],
        })
    groups.sort(key=lambda g: (next(it.get("publication_date") or "" for it in items if it["news_id"] == g["primary"]),
                               g["primary"]))
    return groups


def consolidate(items: list[dict], groups: list[dict]) -> list[dict]:
    """Return copies of every item with duplicate_group set; primaries get merged supporting_sources and
    status GROUPED (multi-member groups), non-primaries get status GROUPED and a note pointing to the primary."""
    by_id = {it["news_id"]: dict(it) for it in items}
    for g in groups:
        multi = len(g["members"]) > 1
        for nid in g["members"]:
            it = by_id[nid]
            it["duplicate_group"] = g["group_id"]
            if not multi:
                continue
            it["status"] = "GROUPED" if it.get("status", "NEW") == "NEW" else it["status"]
            if nid == g["primary"]:
                merged = list(it.get("supporting_sources") or [])
                for u in g["supporting_sources"]:
                    if u not in merged:
                        merged.append(u)
                it["supporting_sources"] = merged
            else:
                note = f"duplicate of {g['primary']}"
                if note not in (it.get("notes") or ""):
                    it["notes"] = ((it.get("notes") or "") + ("; " if it.get("notes") else "") + note)
    return [by_id[it["news_id"]] for it in items]


def primaries(items: list[dict], groups: list[dict]) -> list[dict]:
    """Consolidated primary item of each group (the ones that go to fact-checking/editorial)."""
    cons = {it["news_id"]: it for it in consolidate(items, groups)}
    return [cons[g["primary"]] for g in groups]
