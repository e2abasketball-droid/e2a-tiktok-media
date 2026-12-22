"""Script engine: formats, word budgets, formulas A–H, claim-only line generation, TTS number wording, traceability.

Main API
    write(stories, fmt="STANDARD", episode_id="ep000", hook=None) -> Script dict (schema `script`)
    from_script_json(obj_or_path, stories=None)                      -> segments from an EP001-style script.json
    to_words(n) / score_words(a, b) / tts_numbers(text)              -> spoken English for TTS
    numbers_in(text) -> set[int]   (digits AND spoken number words; used by the traceability second review)
    trace_check(segments, stories) -> {"ok": bool, "violations": [...]}

`stories` are plain dicts (episode_plan.stories[]): {story_id, headline, competition, region, league, teams, players,
category, event_date, claims:[Claim dicts per schemas/claim.schema.json], sensitive_flags, rumor_label}.
A claim may carry an optional `spoken` field (short English sentence, digits allowed); otherwise `text` is used.
Only CONFIRMED claims become lines (RUMOR only when story.rumor_label is true and evidence category A–D; injury/legal
claims need CONFIRMED + a category-A source).
"""
from __future__ import annotations
import json, re
from functools import lru_cache
from pathlib import Path

from .models import DATA, ROOT

REPO = ROOT.parent
EP001_WORDS = REPO / "template/weekly/episodes/ep001/words.json"

# ───────────────────────────── numbers → spoken English
ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
        "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
SCALES = [(10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")]
ORD_IRREG = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth",
             "twelve": "twelfth"}


def to_words(n: int) -> str:
    """37 -> 'thirty-seven', 111 -> 'one hundred and eleven', 15000000 -> 'fifteen million'."""
    n = int(n)
    if n < 0:
        return "minus " + to_words(-n)
    if n < 20:
        return ONES[n]
    if n < 100:
        t, u = divmod(n, 10)
        return TENS[t] + ("-" + ONES[u] if u else "")
    if n < 1000:
        h, r = divmod(n, 100)
        return ONES[h] + " hundred" + (" and " + to_words(r) if r else "")
    for v, name in SCALES:
        if n >= v:
            q, r = divmod(n, v)
            tail = "" if not r else (" and " + to_words(r) if r < 100 else " " + to_words(r))
            return to_words(q) + " " + name + tail
    raise ValueError(n)


def ordinal_words(n: int) -> str:
    w = to_words(n)
    head, sep, last = w.rpartition("-") if "-" in w.split(" ")[-1] else w.rpartition(" ")
    if last in ORD_IRREG:
        last = ORD_IRREG[last]
    elif last.endswith("y"):
        last = last[:-1] + "ieth"
    else:
        last = last + "th"
    return head + sep + last


def score_part(n: int) -> str:
    """Score style: 113 -> 'one-thirteen', 105 -> 'one-oh-five', 100 -> 'one hundred', 73 -> 'seventy-three'."""
    if 100 <= n < 1000 and n % 100:
        h, r = divmod(n, 100)
        return f"{ONES[h]}-{to_words(r)}" if r >= 10 else f"{ONES[h]}-oh-{ONES[r]}"
    return to_words(n)


def score_words(a: int, b: int) -> str:
    return f"{score_part(int(a))} to {score_part(int(b))}"


_MULT = {"k": 1000, "thousand": 1000, "m": 10 ** 6, "million": 10 ** 6, "bn": 10 ** 9, "b": 10 ** 9, "billion": 10 ** 9}


def tts_numbers(text: str) -> str:
    """Rewrite digits as words for TTS. Years 1900–2099 stay digits (TTS reads them correctly, EP001 proven)."""
    def money(m):
        v = float(m.group(1).replace(",", "")); mult = (m.group(2) or "").lower()
        if mult in ("m", "million", "bn", "b", "billion", "k", "thousand"):
            word = {"m": "million", "million": "million", "bn": "billion", "b": "billion", "billion": "billion",
                    "k": "thousand", "thousand": "thousand"}[mult]
            num = to_words(int(v)) if v == int(v) else f"{to_words(int(v))} point {' '.join(ONES[int(d)] for d in str(v).split('.')[1])}"
            return f"{num} {word} dollars"
        return f"{to_words(int(v))} dollars"
    t = re.sub(r"\$\s?(\d[\d,]*(?:\.\d+)?)\s?(million|billion|thousand|bn|m|k|b)?\b", money, text, flags=re.I)
    t = re.sub(r"\b(\d{1,3})\s?[-–]\s?(\d{1,3})\b", lambda m: score_words(int(m.group(1)), int(m.group(2))), t)
    t = re.sub(r"\b(\d+)(st|nd|rd|th)\b", lambda m: ordinal_words(int(m.group(1))), t)
    t = re.sub(r"\b(\d+(?:\.\d+)?)\s?%", lambda m: _dec_words(m.group(1)) + " percent", t)
    t = re.sub(r"\b(\d+)\s?(million|billion|thousand)\b", lambda m: f"{to_words(int(m.group(1)))} {m.group(2)}", t)
    t = re.sub(r"\b\d[\d,]*(?:\.\d+)?\b", lambda m: m.group(0) if _is_year(m.group(0)) else _dec_words(m.group(0)), t)
    return t


def _is_year(s: str) -> bool:
    return bool(re.fullmatch(r"(19|20)\d\d", s))


def _dec_words(s: str) -> str:
    s = s.replace(",", "")
    if "." in s:
        a, b = s.split(".")
        return f"{to_words(int(a))} point {' '.join(ONES[int(d)] for d in b)}"
    return to_words(int(s))


# ───────────────────────────── spoken words / digits → numbers (second review)
_UNIT = {w: i for i, w in enumerate(ONES)}
_TEN = {w: i * 10 for i, w in enumerate(TENS) if w}
_ORD = {}
for _i in range(1, 100):
    _ORD[ordinal_words(_i)] = _i
_ORD_SIMPLE = {k: v for k, v in _ORD.items() if "-" not in k}


def _simple(tok: str):
    """Value of a single (non-hyphenated or tens-units) token, or None."""
    if tok in _UNIT: return _UNIT[tok]
    if tok in _TEN: return _TEN[tok]
    if tok in _ORD: return _ORD[tok]
    if "-" in tok:
        p = tok.split("-")
        if len(p) == 2 and p[0] in _TEN and (p[1] in _UNIT and 0 < _UNIT[p[1]] < 10): return _TEN[p[0]] + _UNIT[p[1]]
        if len(p) == 2 and p[0] in _TEN and p[1] in _ORD_SIMPLE and _ORD_SIMPLE[p[1]] < 10: return _TEN[p[0]] + _ORD_SIMPLE[p[1]]
        # score style 'one-thirteen' / 'one-oh-five'
        if len(p) == 2 and p[0] in _UNIT and 0 < _UNIT[p[0]] < 10:
            r = _simple(p[1])
            if r is not None and 10 <= r < 100: return _UNIT[p[0]] * 100 + r
        if len(p) == 3 and p[0] in _UNIT and p[1] == "oh" and p[2] in _UNIT and 0 < _UNIT[p[2]] < 10:
            return _UNIT[p[0]] * 100 + _UNIT[p[2]]
        if len(p) == 3 and p[0] in _TEN and p[1] in _UNIT:      # 'thirty-seven-point' etc. not supported
            return None
    return None


def _tok(text: str) -> list[str]:
    return [re.sub(r"[^a-z0-9\-$%.,]", "", t.lower().replace("’", "'")).strip(".,") for t in text.split()]


def spoken_number_spans(tokens: list[str]) -> list[tuple[int, int, int]]:
    """Find number expressions in a token list → [(start_idx, end_idx_exclusive, value)]. Handles digits ($15M, 113-73,
    15th, 2,000), number words (thirty-seven, one hundred and eleven, fifteen million, fifteenth, one-thirteen)."""
    out, i, n = [], 0, len(tokens)
    while i < n:
        t = tokens[i]
        d = _digits_value(t)
        if d is not None:
            j = i + 1
            if j < n and tokens[j] in _MULT and tokens[j] not in ("b", "k", "m"):
                d = [v * _MULT[tokens[j]] for v in d] if isinstance(d, list) else d * _MULT[tokens[j]]; j += 1
            for v in (d if isinstance(d, list) else [d]):
                out.append((i, j, v))
            i = j; continue
        v = _simple(t)
        if v is None:
            i += 1; continue
        total, cur, j, last_scale = 0, v, i + 1, False
        if t in _ORD or (v >= 100 and "-" in t):     # ordinal or score-style ends the expression
            out.append((i, j, v)); i = j; continue
        while j < n:
            nt = tokens[j]
            if nt == "hundred" and 0 < cur < 10:
                cur *= 100; j += 1; last_scale = True; continue
            if nt in ("thousand", "million", "billion"):
                total += max(cur, 1) * _MULT[nt]; cur = 0; j += 1; last_scale = True; continue
            if nt == "and" and last_scale and j + 1 < n and _simple(tokens[j + 1]) is not None and _simple(tokens[j + 1]) < 100:
                j += 1; continue
            sv = _simple(nt)
            if sv is not None and last_scale and sv < 100 and nt not in _ORD:
                cur += sv; j += 1; last_scale = False; continue
            if sv is not None and last_scale and nt in _ORD and sv < 100:
                cur += sv; j += 1; break
            break
        val = total + cur
        if j + 1 < n and tokens[j] == "point" and tokens[j + 1] in _UNIT and _UNIT[tokens[j + 1]] < 10:
            digs = ""; j += 1
            while j < n and tokens[j] in _UNIT and _UNIT[tokens[j]] < 10:
                digs += str(_UNIT[tokens[j]]); j += 1
            val = float(f"{val}.{digs}")
        out.append((i, j, val)); i = j
    return out


def _digits_value(t: str):
    t = t.replace("–", "-")
    m = re.fullmatch(r"\$?(\d[\d,]*(?:\.\d+)?)(m|k|bn|b)?%?", t)
    if m:
        v = float(m.group(1).replace(",", ""))
        if m.group(2): v *= _MULT[m.group(2)]
        base = int(v) if v == int(v) else v
        return [base, int(float(m.group(1).replace(",", "")))] if m.group(2) else base
    m = re.fullmatch(r"(\d+)(st|nd|rd|th)", t)
    if m: return int(m.group(1))
    m = re.fullmatch(r"(\d{1,3})-(\d{1,3})", t)
    if m: return [int(m.group(1)), int(m.group(2))]
    return None


def numbers_in(text: str) -> set:
    vals = set()
    for _, _, v in spoken_number_spans(_tok(text)):
        vals.add(v)
    return vals


IGNORED_NUMBERS = {1}   # standalone "one" is too ambiguous ("one short", "one of") → not traced


# ───────────────────────────── formats & speaking rate
FORMATS = {
    "FAST": {"min_sec": 45, "max_sec": 60, "stories": 6},
    "STANDARD": {"min_sec": 65, "max_sec": 85, "stories": 8},
    "EXTENDED": {"min_sec": 90, "max_sec": 120, "stories": 12},
    "DEEP": {"min_sec": 150, "max_sec": 180, "stories": 20},
}
HUMOUR_MAX = {"FAST": 1, "STANDARD": 1, "EXTENDED": 2, "DEEP": 3}
FALLBACK_RATE = 2.4


@lru_cache(None)
def speaking_rate(words_path: str | None = None) -> dict:
    """Measured words/second from a Scribe words.json (default EP001). Tag echo '[...]' excluded."""
    p = Path(words_path) if words_path else EP001_WORDS
    try:
        w = json.loads(p.read_text()); w = w["words"] if isinstance(w, dict) else w
        w = [x for x in w if x.get("type", "word") == "word"]
        keep, inside = [], False
        for x in w:
            if x["text"].startswith("["): inside = True
            if not inside: keep.append(x)
            if x["text"].endswith("]"): inside = False
        dur = keep[-1]["end"] - keep[0]["start"]
        return {"wps": round(len(keep) / dur, 3), "words": len(keep), "seconds": round(dur, 3), "source": f"measured:{p.name}",
                "basis": "measured"}
    except Exception:
        return {"wps": FALLBACK_RATE, "words": None, "seconds": None, "source": "fallback constant", "basis": "estimate"}


def budget(fmt: str, n_stories: int | None = None, rate: float | None = None) -> dict:
    f = FORMATS[fmt]; rate = rate or speaking_rate()["wps"]
    n = n_stories or f["stories"]
    target = (f["min_sec"] + f["max_sec"]) / 2
    total = int(target * rate)
    hook, close = int(6.5 * rate), int(5.5 * rate)
    per = max(8, (total - hook - close - 2 * n) // max(n, 1))
    return {"format": fmt, "target_sec": target, "min_sec": f["min_sec"], "max_sec": f["max_sec"], "rate_wps": rate,
            "total_words": total, "hook_words": hook, "close_words": close, "per_story_words": per, "stories": n}


# ───────────────────────────── formulas A–H
BUILTIN_FORMULAS = {
    "A": {"name": "Number first", "openers": []},
    "B": {"name": "Who + what", "openers": []},
    "C": {"name": "Context then punch", "openers": []},
    "D": {"name": "Here's the number", "openers": ["Here's the number."]},
    "E": {"name": "Turnaround", "openers": ["Big turnaround."]},
    "F": {"name": "Record chase", "openers": []},
    "G": {"name": "Streak", "openers": []},
    "H": {"name": "Quick fire", "openers": []},
}


def _load_optional(rel: str):
    p = DATA / rel
    try:
        return json.loads(p.read_text()) if p.exists() else None
    except Exception:
        return None


def formulas() -> dict:
    out = {k: dict(v) for k, v in BUILTIN_FORMULAS.items()}
    data = _load_optional("hooks/formulas.json")
    items = data.get("formulas", data) if isinstance(data, dict) else data
    if isinstance(items, dict):
        items = [dict(v, id=k) for k, v in items.items() if isinstance(v, dict)]
    for it in items or []:
        if not isinstance(it, dict): continue
        m = re.search(r"([A-H])$", str(it.get("letter") or it.get("id") or "").strip().upper())
        k = m.group(1) if m else ""
        if k in out:
            out[k]["name"] = it.get("name") or it.get("formula") or out[k]["name"]
            out[k]["source"] = "data/hooks/formulas.json"
            ops = it.get("openers") or []
            # openers must be fact-free (no digits, no number words, no capitalised names after the first word)
            safe = [o for o in ops if isinstance(o, str) and not numbers_in(o) and not _caps(o)]
            if safe: out[k]["openers"] = safe
    return out


def _caps(text: str) -> list[str]:
    toks = re.findall(r"[A-Za-z][\w'’\-]*", text)
    return [t for i, t in enumerate(toks) if i and t[0].isupper()]


def _claim_text(c: dict) -> str:
    return (c.get("spoken") or c["text"]).strip()


def _is_streak(text: str) -> bool:
    return bool(re.search(r"\bstraight\b|\bstreak\b|\bin a row\b", text, re.I))


def suitability(story: dict, claims: list[dict]) -> dict:
    kinds = [c.get("kind") for c in claims]; texts = " ".join(_claim_text(c) for c in claims)
    nums = [v for c in claims for v in numbers_in(_claim_text(c))]
    s = {k: 0.1 for k in BUILTIN_FORMULAS}
    if "record" in kinds or re.search(r"record|history|all-time", texts, re.I): s["F"] += 1.0
    if _is_streak(texts): s["G"] += 0.9
    if kinds.count("stat") >= 3: s["H"] += 0.9
    if nums and max(nums) >= 30: s["A"] += 0.7
    if (story.get("region") or "NBA") not in ("NBA",): s["C"] += 0.6
    if "transaction" in kinds or "legal" in kinds: s["B"] += 0.8
    if re.search(r"turnaround|bounce|back\b", texts + " " + story.get("headline", ""), re.I): s["E"] += 0.5
    if nums: s["D"] += 0.3
    return s


def pick_formulas(stories_claims: list[tuple[dict, list]]) -> list[str]:
    used, out, prev = {}, [], None
    for story, claims in stories_claims:
        s = suitability(story, claims)
        ranked = sorted(s, key=lambda k: (-(s[k] - 0.15 * used.get(k, 0)), k))
        k = next(x for x in ranked if x != prev)
        out.append(k); used[k] = used.get(k, 0) + 1; prev = k
    return out


# ───────────────────────────── claim selection & lines
SENSITIVE_KINDS = {"injury", "legal"}
SENSITIVE_CATS = {"injury", "injuries", "legal", "death", "health", "off_court", "off-court", "suspension_legal", "crime",
                  "discipline", "suspension", "penalty", "doping", "gambling"}


def usable_claims(story: dict) -> tuple[list[dict], list[str]]:
    keep, notes = [], []
    for c in story.get("claims", []):
        st, kind = c.get("status"), c.get("kind")
        cats = {e.get("source_category") for e in c.get("evidence", [])}
        if kind in SENSITIVE_KINDS:
            if st == "CONFIRMED" and "A" in cats:
                keep.append(c)
            else:
                notes.append(f"{c['claim_id']}: {kind} claim dropped (needs CONFIRMED + official category-A source)")
            continue
        if st == "CONFIRMED":
            keep.append(c)
        elif st == "RUMOR" and story.get("rumor_label") and cats & {"A", "B", "C", "D"}:
            keep.append(dict(c, _rumor=True))
        else:
            notes.append(f"{c['claim_id']}: status {st} not usable")
    return keep, notes


def _priority(c: dict) -> tuple:
    order = {"record": 0, "score": 1, "stat": 2, "transaction": 2, "legal": 2, "schedule": 3, "competition": 4}
    return (0 if c.get("on_screen") else 1, order.get(c.get("kind"), 5), -float(c.get("confidence", 0)))


_MON = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?"
_DATE_RES = [re.compile(r"\s*\((?:[^()]*\d{4}[^()]*)\)"),                                   # '(19 Dec 2026)' asides
             re.compile(r",?\s+on\s+(?:[A-Z][a-z]+day,?\s+)?" + _MON + r"\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s+\d{4})?", re.I),
             re.compile(r",?\s+on\s+(?:[A-Z][a-z]+day,?\s+)?\d{1,2}\s+" + _MON + r"(?:\s+\d{4})?", re.I)]


def strip_dates(text: str) -> str:
    """Calendar dates are not voiced (the episode window says 'this week'); event facts keep their numbers."""
    for r in _DATE_RES: text = r.sub("", text)
    return text


def _sentence(text: str) -> str:
    t = strip_dates(text).strip()
    t = tts_numbers(t)
    t = re.sub(r"\s+", " ", t).strip()
    if t and t[-1] not in ".!?": t += "."
    return t[0].upper() + t[1:] if t else t


def _intent_for(c: dict) -> str:
    k = c.get("kind")
    if k == "record": return "RECORD"
    if k in ("stat", "score"): return "STATISTIC"
    if k in ("transaction", "legal", "injury"): return "IMPORTANT_NEWS"
    return "STORY"


def _order(formula: str, claims: list[dict]) -> list[dict]:
    if formula == "A":
        return sorted(claims, key=lambda c: -max([v for v in numbers_in(_claim_text(c))] or [0]))
    if formula == "F":
        return sorted(claims, key=lambda c: 1 if c.get("kind") == "record" else 0)
    if formula == "G":
        return sorted(claims, key=lambda c: 0 if _is_streak(_claim_text(c)) else 1)
    if formula == "B":
        return sorted(claims, key=lambda c: 0 if c.get("kind") in ("identity", "transaction", "legal") else 1)
    if formula == "C":
        return sorted(claims, key=lambda c: {"competition": 0, "score": 1}.get(c.get("kind"), 2))
    return claims


CONNECTIVES = ("and ", "with ", "just ", "but ", "then ", "also ", "plus ", "he ", "she ", "they ", "it ")


def _present(formula: str, chosen: list[dict], original: list[dict]) -> list[dict]:
    """Presentation order: the story's lead claim (factcheck order) stays first; the formula orders the rest; if any claim
    depends on its predecessor (starts with a connective/pronoun) the natural order is kept."""
    nat = [c for c in sorted(chosen, key=lambda c: _nat_index(c, original))]
    if len(nat) < 2 or any(_claim_text(c).lower().startswith(CONNECTIVES) for c in nat):
        return nat
    return nat[:1] + _order(formula, nat[1:])


def _nat_index(c, original):
    ids = [x["claim_id"] for x in original]
    return ids.index(c["claim_id"]) if c["claim_id"] in ids else 999


BUILTIN_HUMOUR = [
    {"id": "HU01", "text": "Good luck getting to the rim.", "fits": ["block", "blocks", "rim", "defence", "defense"]},
    {"id": "HU02", "text": "Somebody check the scoreboard.", "fits": ["biggest win", "blowout", "by forty", "by fifty", "margin"]},
    {"id": "HU03", "text": "Not a typo.", "fits": ["record", "million", "all-time"]},
    {"id": "HU04", "text": "Mark your calendars.", "fits": ["schedule", "tip-off", "season opener"]},
    {"id": "HU05", "text": "Some players just keep going.", "fits": ["scoring list", "climbing", "all-time"]},
]


def humour_bank() -> tuple[list[dict], int | None]:
    data = _load_optional("hooks/humour.json")
    items = data.get("devices", data.get("humour", data.get("items"))) if isinstance(data, dict) else data
    cfg_max = data.get("max_per_episode") if isinstance(data, dict) else None
    if isinstance(items, list) and cfg_max is None:
        ms = [it.get("max_per_episode") for it in items if isinstance(it, dict) and isinstance(it.get("max_per_episode"), (int, float))]
        cfg_max = min(ms) if ms else None
    out = []
    for i, it in enumerate(items or []):
        if not isinstance(it, dict): continue
        text = it.get("text") or it.get("line")
        if not isinstance(text, str) or numbers_in(text) or _caps(text) or "{" in text: continue   # fact-free only
        fits = it.get("fits") or it.get("triggers") or it.get("tags") or []
        out.append({"id": it.get("id", f"HC{i:02d}"), "text": text.strip(), "fits": [str(f).lower() for f in fits],
                    "avoid": [str(a).lower() for a in it.get("avoid", [])]})
    return (out or BUILTIN_HUMOUR), (int(cfg_max) if isinstance(cfg_max, (int, float)) else None)


def humour_allowed(story: dict) -> bool:
    if story.get("sensitive_flags"): return False
    if {c.lower() for c in story.get("category", [])} & SENSITIVE_CATS: return False
    return not any(c.get("kind") in SENSITIVE_KINDS for c in story.get("claims", []))


NUMBER_WORD = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve",
               "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen", "Twenty"]


def index_line(i: int, n: int) -> str:
    w = NUMBER_WORD[i] if i < len(NUMBER_WORD) else to_words(i).capitalize()
    return f"And {w.lower()}." if i == n and n > 1 else f"{w}."


CLOSE_LINE = "That's your basketball update."
CTA_LINE = "Follow E2A, and never miss what's happening on the court."
TRANSITION_LINE = "Here's what you missed this week."
EUROPE_REGIONS = {"EUROPE"}


def _words(t: str) -> int:
    return len(t.split())


def connectives() -> list[dict]:
    try:
        return json.loads((DATA / "hooks" / "connectives.json").read_text())["connectives"]
    except Exception:
        return [{"id": "CN-01", "text": "Meanwhile, in Europe,", "when": "region_change_to:EUROPE", "lowercase_next": True},
                {"id": "CN-03", "text": "And finally, something you might have missed.", "when": "last_story", "lowercase_next": False}]


def _cats(s): return {c.lower() for c in s.get("category", [])}


def pick_connective(i: int, n: int, s: dict, prev: dict | None, used: set, since_direct: int) -> dict | None:
    """Choose an editorial connection for story i (1-based) or None = start directly with the name/fact.
    Owner rule (22 Dec 2026, V002 brief): never enumerate stories; connect them like a conversation, not forced."""
    if i == 1 or prev is None: return None
    reg, preg = s.get("region"), prev.get("region")
    kinds = lambda st: {c.get("kind") for c in st.get("claims", [])}
    def ok(w):
        if w == "last_story": return i == n and n > 2
        if w.startswith("region_change_to:"): return reg == w.split(":")[1] and preg != reg
        if w.startswith("prev_and_this_have:"):
            k = w.split(":")[1]; return k in kinds(s) and k in kinds(prev)
        if w.startswith("category:"):
            k = w.split(":")[1]; return any(k in c for c in _cats(s))
        if w == "same_region": return reg == preg
        if w == "same_event_date": return bool(s.get("event_date")) and s.get("event_date") == prev.get("event_date")
        if w.startswith("competition:"):
            a, _, b = w.split(":", 1)[1].partition("&")
            return s.get("competition", "").lower() == a.lower() and (not b or preg == b.split(":")[1])
        return False
    for c in connectives():
        if c["id"] in used: continue
        if c["when"] == "last_story" and ok("last_story"): return c
    for c in connectives():                      # orientation first: a league/region change must be announced
        if c["id"] not in used and c["when"].startswith("region_change_to:") and ok(c["when"]): return c
    if since_direct >= 2: return None             # rhythm: about one story in three opens cold on the name/fact
    for c in connectives():
        if c["id"] not in used and c["when"] != "last_story" and ok(c["when"]): return c
    return None


def write(stories: list[dict], fmt: str = "STANDARD", episode_id: str = "ep000", hook: dict | str | None = None,
          rate: float | None = None, humour: bool = True, budget_factor: float = 1.15, numbered: bool = False) -> dict:
    """Build a Script from verified stories. `hook` = hooks.candidates() item, plain text, or None (auto)."""
    if fmt not in FORMATS: raise ValueError(f"unknown format {fmt}")
    r = speaking_rate(); rate = rate or r["wps"]
    warnings: list[str] = []
    prepared = []
    for s in stories:
        cl, notes = usable_claims(s)
        warnings += [f"{s['story_id']}: {n}" for n in notes]
        if not cl:
            warnings.append(f"{s['story_id']}: no usable claims → story skipped"); continue
        prepared.append((s, sorted(cl, key=_priority)))
    B = budget(fmt, len(prepared), rate)
    fx = pick_formulas(prepared); F = formulas()
    segs: list[dict] = []
    def add(intent, text, story_id=None, claim_ids=(), formula=None):
        segs.append({"segment_id": f"S{len(segs) + 1:02d}", "story_id": story_id, "intent": intent, "text": text,
                     "claim_ids": list(claim_ids), "est_sec": round(_words(text) / rate, 2), "tag": None, "formula": formula})
    # hook
    if hook is None:
        try:
            from . import hooks as _h
            cands = _h.candidates([p[0] for p in prepared], n=1)
            hook = cands[0] if cands else None
        except Exception as e:  # pragma: no cover
            warnings.append(f"hook auto-selection failed: {e}")
    if isinstance(hook, dict):
        add("HOOK", hook["text"], None, hook.get("claim_ids", []))
    elif isinstance(hook, str):
        add("HOOK", hook)
    else:
        warnings.append("no hook available")
    if not any(s["intent"] == "HOOK" and "here's" in s["text"].lower() for s in segs):
        add("TRANSITION", TRANSITION_LINE)
    europe_done = False; dropped = 0
    hum_bank, cfg_max = humour_bank(); hum_max = min(HUMOUR_MAX[fmt], cfg_max) if cfg_max is not None else HUMOUR_MAX[fmt]
    hum_used: list[str] = []
    n = len(prepared); used_cn: set = set(); since_direct = 0; prev = None
    for i, ((s, cl), k) in enumerate(zip(prepared, fx), start=1):
        sid = s["story_id"]
        cn = None
        if numbered:                                   # legacy EP001 style ("One." … "And eight.")
            add("INDEX", index_line(i, n), sid, formula=k)
        else:
            cn = pick_connective(i, n, s, prev, used_cn, since_direct)
            if cn:
                used_cn.add(cn["id"]); since_direct += 1
                if cn["when"].startswith("region_change_to:EUROPE"): europe_done = True
            else:
                since_direct = 0
        prev = s
        chosen, words = [], 0
        for c in cl:                                   # selection by priority, presentation by formula
            w = _words(_sentence(_claim_text(c)))
            if chosen and words + w > B["per_story_words"] * budget_factor: dropped += 1; continue
            chosen.append(c); words += w
        chosen = _present(k, chosen, s.get("claims", []))
        first = True
        opener = F[k]["openers"][0] if F[k]["openers"] else None
        if opener and cn is None and numbered:
            add("TRANSITION", opener, sid, formula=k)
        for c in chosen:
            line = _sentence(_claim_text(c))
            if c.get("_rumor"): line = "Reportedly, " + line[0].lower() + line[1:]
            if first and not europe_done and i > 1 and (s.get("region") in EUROPE_REGIONS) and not line.lower().startswith("in europe"):
                line = "In Europe, " + line[0].lower() + line[1:] if not _starts_with_name(line, s) else "In Europe, " + line
                europe_done = True
            if cn is not None:
                line = (cn["text"] + " " + (line[0].lower() + line[1:] if cn.get("lowercase_next") and not _starts_with_name(line, s) else line))
                cn = None
            first = False
            add(_intent_for(c), line, sid, [c["claim_id"]], k)
        if humour and len(hum_used) < hum_max and humour_allowed(s):
            hay = (" ".join(_claim_text(c) for c in chosen) + " " + " ".join(s.get("category", []))).lower()
            for h in hum_bank:
                if h["id"] in hum_used or any(a in hay for a in h.get("avoid", [])): continue
                if any(re.search(r"\b" + re.escape(f) + r"\b", hay) for f in h["fits"]):
                    add("HUMOR", h["text"], sid); hum_used.append(h["id"]); break
    add("CONCLUSION", CLOSE_LINE)
    add("CTA", CTA_LINE)
    # trim to format max (drop lowest-priority non-first claim sentences, last stories first)
    def total(): return sum(_words(x["text"]) for x in segs)
    while total() / rate > B["max_sec"]:
        cands = [x for x in segs if x["intent"] in ("STORY", "STATISTIC", "RECORD", "IMPORTANT_NEWS")]
        per_story = {}
        for x in cands: per_story.setdefault(x["story_id"], []).append(x)
        drop = next((v[-1] for v in reversed(list(per_story.values())) if len(v) > 1), None)
        if not drop:
            hum = [x for x in segs if x["intent"] == "HUMOR"]
            if hum: segs.remove(hum[-1]); continue
            if len([x for x in segs if x["story_id"]]) > 4:     # still long: drop the weakest (last-ranked) whole story
                weakest = [x["story_id"] for x in segs if x["story_id"]][-1]
                if weakest == segs[-3]["story_id"] or True:
                    order = list(dict.fromkeys(x["story_id"] for x in segs if x["story_id"]))
                    victim = order[-2] if len(order) > 2 else order[-1]   # keep the closer story
                    segs[:] = [x for x in segs if x["story_id"] != victim]
                    warnings.append(f"story {victim} dropped to fit {fmt}"); continue
            warnings.append("over format max even at one line per story"); break
        segs.remove(drop)
    for j, x in enumerate(segs): x["segment_id"] = f"S{j + 1:02d}"
    wc = total(); est = round(wc / rate, 1)
    if est < B["min_sec"] and dropped and budget_factor < 3:
        return write(stories, fmt, episode_id, hook, rate, humour, budget_factor * 1.6, numbered)
    if est < B["min_sec"]: warnings.append(f"estimated {est}s < {fmt} minimum {B['min_sec']}s: add stories/claims")
    from . import voice as _v
    narration = _v.build_narration(segs)
    out = {"schema_version": 1, "episode_id": episode_id, "format": fmt, "speaking_rate_wps": rate,
           "rate_source": r["source"], "segments": segs, "narration": narration, "word_count": wc,
           "est_duration_sec": est, "budget": B, "humour_used": hum_used, "warnings": warnings}
    out["traceability"] = trace_check(segs, [p[0] for p in prepared])
    return out


def _starts_with_name(line: str, s: dict) -> bool:
    names = [*s.get("teams", []), *s.get("players", [])]
    return any(line.startswith(nm.split()[0]) for nm in names if nm)


# ───────────────────────────── traceability (second review)
NAME_STOP = {"In", "And", "The", "Just", "Here's", "That's", "Follow", "Good", "Big", "Not", "Some", "Somebody", "Mark",
             "Reportedly", "Seven", "One", "Two", "Three", "Four", "Five", "Six", "Eight", "Nine", "Ten", "Fifteen"}


def trace_check(segments: list[dict], stories: list[dict]) -> dict:
    """Every number in voice text ⊆ numbers in its claims; every capitalised name ⊆ claims/story metadata."""
    claims = {c["claim_id"]: c for s in stories for c in s.get("claims", [])}
    all_nums = set().union(*[numbers_in(_claim_text(c)) | numbers_in(c["text"]) | _value_nums(c) for c in claims.values()] or [set()])
    vocab = set()
    for s in stories:
        for f in [s.get("headline", ""), s.get("competition", ""), s.get("league", ""), *s.get("teams", []), *s.get("players", []),
                  *[_claim_text(c) + " " + c["text"] for c in s.get("claims", [])]]:
            vocab |= {w.strip(".,'’s").lower() for w in re.findall(r"[A-Za-z][\w'’\-]*", f or "")}
    REGION_VOCAB = {"EUROPE": {"europe", "european"}, "INTERNATIONAL": {"africa", "african", "asia", "fiba"},
                    "WOMEN": {"women", "women's"}, "NCAA": {"college"}}
    for s in stories:
        vocab |= REGION_VOCAB.get((s.get("region") or "").upper(), set())
    counts = set(range(1, len(stories) + 1)) | {len({(s.get("league") or s.get("competition") or "").upper() for s in stories})} | \
        {sum(any(c.get("kind") == "record" for c in s.get("claims", [])) for s in stories)}
    v = []
    for seg in segments:
        it = seg["intent"]
        if it in ("INDEX", "CONCLUSION", "CTA", "TRANSITION") and not seg.get("claim_ids"):
            continue
        nums = numbers_in(seg["text"]) - IGNORED_NUMBERS
        if it == "HUMOR":
            if nums or _caps(seg["text"]): v.append({"segment_id": seg["segment_id"], "problem": "humour line carries facts"})
            continue
        pool = (all_nums | counts) if it == "HOOK" else set().union(*[numbers_in(_claim_text(claims[c])) | numbers_in(claims[c]["text"]) |
                                                         _value_nums(claims[c]) for c in seg.get("claim_ids", []) if c in claims] or [set()])
        extra = nums - pool
        if extra: v.append({"segment_id": seg["segment_id"], "problem": "numbers not in claims", "numbers": sorted(extra)})
        missing = [c for c in seg.get("claim_ids", []) if c not in claims]
        if missing: v.append({"segment_id": seg["segment_id"], "problem": "unknown claim ids", "claim_ids": missing})
        names = [w for w in _caps(seg["text"]) if w not in NAME_STOP and w.strip(".,'’s").lower() not in vocab]
        if names: v.append({"segment_id": seg["segment_id"], "problem": "names not in claims", "names": names})
        if it not in ("HOOK",) and not seg.get("claim_ids"): v.append({"segment_id": seg["segment_id"], "problem": "factual line without claim_ids"})
    return {"ok": not v, "violations": v, "method": "numbers(text) ⊆ numbers(claims) + names ⊆ claims/story metadata"}


def _value_nums(c: dict) -> set:
    out, val = set(), c.get("value")
    def walk(x):
        if isinstance(x, bool): return
        if isinstance(x, (int, float)): out.add(int(x) if float(x) == int(x) else x)
        elif isinstance(x, str): out.update(numbers_in(x))
        elif isinstance(x, dict): [walk(y) for y in x.values()]
        elif isinstance(x, list): [walk(y) for y in x]
    walk(val)
    return out


# ───────────────────────────── EP001-style script.json → segments
def from_script_json(obj, stories: list[dict] | None = None, rate: float | None = None) -> list[dict]:
    if isinstance(obj, (str, Path)): obj = json.loads(Path(obj).read_text())
    rate = rate or speaking_rate()["wps"]
    lines = [l[1] if isinstance(l, list) else l for l in obj["lines"]]
    segs, story_i = [], 0
    def add(intent, text, sid=None):
        segs.append({"segment_id": f"S{len(segs) + 1:02d}", "story_id": sid, "intent": intent, "text": text.strip(),
                     "claim_ids": [], "est_sec": round(_words(text) / rate, 2), "tag": None, "formula": None})
    for li, line in enumerate(lines):
        sents = re.findall(r"[^.!?]+[.!?]?", line)
        sents = [x.strip() for x in sents if x.strip()]
        if li == 0:
            for s in sents: add("TRANSITION" if s.lower().startswith("here's what") else "HOOK", s)
            continue
        if li == len(lines) - 1 and sents and sents[0].lower().startswith("that's your"):
            add("CONCLUSION", sents[0]); [add("CTA", s) for s in sents[1:]]; continue
        story_i += 1
        sid = stories[story_i - 1]["story_id"] if stories and story_i <= len(stories) else f"story{story_i}"
        # 'And eight.' / 'One.' index
        if sents and re.fullmatch(r"(and\s+)?[a-z]+\.", sents[0].lower()):
            add("INDEX", sents[0], sid); sents = sents[1:]
        for s in sents: add("STORY", s, sid)
    return segs


def attach_claims(segments: list[dict], stories: list[dict]) -> list[dict]:
    """Link segments (e.g. from from_script_json) to the claims they voice: shared numbers first, then word overlap.
    Fact-free lines matching the humour bank become HUMOR. Returns the same list (mutated) for chaining."""
    S = {s["story_id"]: s for s in stories}
    hum = {h["text"].lower().rstrip(".") for h in humour_bank()[0]}
    for seg in segments:
        st = S.get(seg.get("story_id"))
        if not st or seg["intent"] == "INDEX": continue
        snums = numbers_in(seg["text"]) - IGNORED_NUMBERS
        stoks = {w.strip(".,'’").lower() for w in seg["text"].split() if len(w) > 3}
        best = []
        for c in st.get("claims", []):
            cn = numbers_in(_claim_text(c)) | numbers_in(c["text"]) | _value_nums(c)
            ct = {w.strip(".,'’").lower() for w in (_claim_text(c) + " " + c["text"]).split() if len(w) > 3}
            sc = 2 * len(snums & cn) + (len(stoks & ct) / max(len(stoks), 1))
            if snums and not (snums & cn): sc = 0
            if sc >= 0.5: best.append((sc, c))
        if best:
            best.sort(key=lambda x: -x[0])
            seg["claim_ids"] = [c["claim_id"] for sc, c in best if sc >= best[0][0] * 0.99 or (snums and (snums & (numbers_in(_claim_text(c)) | _value_nums(c))))]
            seg["intent"] = _intent_for(best[0][1])
        elif seg["text"].lower().rstrip(".!") in hum or (not snums and not _caps(seg["text"]) and len(seg["text"].split()) <= 7):
            seg["intent"] = "HUMOR"
    return segments
