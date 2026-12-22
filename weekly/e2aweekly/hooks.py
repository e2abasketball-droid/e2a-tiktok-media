"""Hook bank: slot filling from selected stories, heuristic scores (HYPOTHESIS), promise check, first-3-s A/B variants.

    facts(stories)                 -> slot values (+ claim ids that back each slot)
    candidates(stories, n=5)       -> ranked [{hook_id, text, claim_ids, score, promise}]
    check_promise(text, stories)   -> {"ok", "problems"}: the episode must deliver what the hook promises
    ab_variants(opening, stories)  -> variants that change ONLY first-3-s elements, each recording what changed
    apply_variant(script, variant) -> script copy with only the opening changed (verified)
Bank: data/hooks/hooks.json (Team C) when present, else built-in defaults. Slots: {n_stories} {n_records} {n_upsets}
{n_leagues} {biggest_number} {biggest_number_phrase} {lead_player} {lead_team} {lead_league} {europe_team} ({{slot}} also accepted).
"""
from __future__ import annotations
import copy, json, re

from .models import DATA
from .script import numbers_in, to_words, tts_numbers, spoken_number_spans, _tok, _claim_text, _caps

SCORE_LABEL = "HYPOTHESIS: heuristic score, not validated by analytics (see EXPERIMENT_LOG.md)"
FIRST_3S_FIELDS = ("hook_text", "first_image", "headline", "opening_order", "opening_tag")

BUILTIN_HOOKS = [
    {"id": "HK_B01", "type": "multi", "template": "{biggest_number_phrase}, {n_leagues} leagues, and {n_stories} stories you need to know."},
    {"id": "HK_B02", "type": "multi", "template": "{n_records} records fell this week. Here's every one."},
    {"id": "HK_B03", "type": "single", "template": "{biggest_number_phrase}. That's where this week starts."},
    {"id": "HK_B04", "type": "multi", "template": "{lead_player}, {europe_team}, and {n_stories} stories you need to know."},
    {"id": "HK_B05", "type": "multi", "template": "{n_upsets} upsets, {n_records} records, one week of basketball."},
    {"id": "HK_B06", "type": "single", "template": "{lead_team} just made the biggest headline of the week."},
    {"id": "HK_B07", "type": "multi", "template": "From the {lead_league} to Europe: {n_stories} stories, fast."},
]
SLOT_RE = re.compile(r"\{\{?\s*([a-z_]+)\s*\}?\}")
SUPERLATIVES = {"biggest", "best", "most", "largest", "highest", "greatest", "worst", "fastest", "youngest", "oldest",
                "historic", "history", "record", "records", "ever", "first-ever", "unprecedented", "all-time", "craziest",
                "wildest", "insane"}
NOUN_COUNTERS = {"record": "n_records", "records": "n_records", "upset": "n_upsets", "upsets": "n_upsets",
                 "league": "n_leagues", "leagues": "n_leagues", "stories": "n_stories", "story": "n_stories",
                 "competitions": "n_leagues", "things": "n_stories", "biggest": "n_stories",
                 # counts the system cannot verify from the plan → a hook using them is rejected
                 "countries": None, "continents": None, "time": None, "teams": None, "times": None, "wins": None,
                 "losses": None, "surprises": None}
SLOT_ALIASES = {"n": "n_stories", "k": "k_story", "number": "biggest_number_phrase", "team": "lead_team", "league": "lead_league",
                "competition": "lead_competition", "player": "lead_player", "records": "n_records", "upsets": "n_upsets"}
REGION_WORDS = {"europe": "EUROPE", "european": "EUROPE", "euroleague": "EUROPE", "eurocup": "EUROPE", "nba": "NBA",
                "wnba": "WOMEN", "women": "WOMEN", "women's": "WOMEN", "africa": "INTERNATIONAL", "african": "INTERNATIONAL",
                "ncaa": "NCAA", "college": "NCAA"}


def load_bank() -> list[dict]:
    p = DATA / "hooks/hooks.json"
    try:
        data = json.loads(p.read_text()) if p.exists() else None
    except Exception:
        data = None
    items = data.get("hooks", data.get("items")) if isinstance(data, dict) else data
    out = []
    for i, h in enumerate(items or []):
        if not isinstance(h, dict): continue
        t = h.get("template") or h.get("text") or h.get("hook")
        if not isinstance(t, str) or not t.strip(): continue
        sc = h.get("scores") if isinstance(h.get("scores"), dict) else {}
        vals = [v for v in sc.values() if isinstance(v, (int, float))]
        out.append({"id": h.get("hook_id") or h.get("id") or f"HK_C{i:03d}", "type": h.get("type") or h.get("category_name") or "multi",
                    "template": t.strip(), "source": "data/hooks/hooks.json", "voice_direction": h.get("voice_direction"),
                    "bank_score": round(sum(vals) / (5 * len(vals)), 3) if vals else None, "max_words": h.get("max_words")})
    # series-standard built-ins always compete with the bank (BRAND_PREFERENCE: biggest number first)
    return out + [dict(h, source="builtin") for h in BUILTIN_HOOKS]


def _is_record(s: dict) -> bool:
    return any(c.get("kind") == "record" and c.get("status") == "CONFIRMED" for c in s.get("claims", [])) or \
        "record" in [x.lower() for x in s.get("category", [])]


def _is_upset(s: dict) -> bool:
    return "upset" in [x.lower() for x in s.get("category", [])]


def _region(s: dict) -> str:
    r = (s.get("region") or "").upper()
    if r: return r
    comp = (s.get("competition") or s.get("league") or "").lower()
    return "EUROPE" if "euro" in comp else ("WOMEN" if "wnba" in comp else "NBA" if "nba" in comp else "OTHER")


def _number_phrase(text: str, value) -> str:
    spoken = tts_numbers(text)
    toks = spoken.split(); nt = _tok(spoken)
    for a, b, v in spoken_number_spans(nt):
        if v == value:
            tail = toks[b] if b < len(toks) else ""
            tail_clean = re.sub(r"[^\w\-]", "", tail)
            ph = " ".join(re.sub(r"[,.;:]$", "", t) for t in toks[a:b])
            if tail_clean and tail_clean.lower() not in {"and", "in", "the", "to", "of", "for", "against", "with", "at", "on", "by"}:
                ph += " " + tail_clean
            return ph[0].upper() + ph[1:]
    return to_words(int(value)).capitalize()


def facts(stories: list[dict]) -> dict:
    confirmed = [(s, c) for s in stories for c in s.get("claims", []) if c.get("status") == "CONFIRMED"]
    big, big_c = None, None
    for s, c in confirmed:
        for v in numbers_in(_claim_text(c)):
            if (1900 <= v <= 2099 and float(v).is_integer()): continue      # years are not "big numbers"
            if big is None or v > big: big, big_c = v, c
    leagues = {(s.get("league") or s.get("competition") or "").upper() for s in stories} - {""}
    lead = stories[0] if stories else {}
    euro = next((s for s in stories if _region(s) == "EUROPE"), None)
    f = {
        "n_stories": len(stories), "n_records": sum(_is_record(s) for s in stories), "n_upsets": sum(_is_upset(s) for s in stories),
        "n_leagues": len(leagues), "biggest_number": big, "biggest_number_phrase": _number_phrase(_claim_text(big_c), big) if big_c else None,
        "lead_player": (lead.get("players") or [None])[0], "lead_team": (lead.get("teams") or [None])[0],
        "lead_league": lead.get("league") or lead.get("competition"), "europe_team": (euro.get("teams") or [None])[0] if euro else None,
        "lead_competition": lead.get("competition"),
        "k_story": next((i for i, s in enumerate(stories, 1) if _is_record(s)), None),
    }
    f["_claims"] = {"biggest_number": [big_c["claim_id"]] if big_c else [],
                    "biggest_number_phrase": [big_c["claim_id"]] if big_c else [],
                    "n_records": [c["claim_id"] for s, c in confirmed if c.get("kind") == "record"],
                    "europe_team": [c["claim_id"] for c in (euro or {}).get("claims", [])[:1]],
                    "lead_player": [c["claim_id"] for c in lead.get("claims", [])[:1]],
                    "lead_team": [c["claim_id"] for c in lead.get("claims", [])[:1]]}
    return f


def render(hook: dict, f: dict) -> tuple[str | None, list[str]]:
    # a story-count slot must be followed by a count noun ('{n} stories'), otherwise its meaning is unknown → skip
    for m in re.finditer(r"\{\{?\s*n\s*\}?\}\s+(\w+)", hook["template"]):
        if m.group(1).lower() not in ("stories", "things", "biggest", "basketball"): return None, []
    slots = [SLOT_ALIASES.get(s, s) for s in SLOT_RE.findall(hook["template"])]; claim_ids = []
    for s in slots:
        if f.get(s) in (None, 0, ""): return None, []
        claim_ids += f.get("_claims", {}).get(s, [])
    def sub(m):
        key = SLOT_ALIASES.get(m.group(1), m.group(1)); v = f[key]
        return to_words(v) if isinstance(v, int) and (key.startswith("n_") or key == "k_story") else str(v)
    text = SLOT_RE.sub(sub, hook["template"])
    text = tts_numbers(text)
    text = re.sub(r"([.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), text)
    return text[0].upper() + text[1:], sorted(set(claim_ids))


def score(text: str, f: dict, rate: float = 2.4) -> dict:
    words = len(text.split()); sec = words / rate
    s = {
        "specificity": 1.0 if (numbers_in(text) - {1}) else 0.3,
        "brevity": 1.0 if sec <= 3.0 else max(0.0, 1 - (sec - 3.0) / 4),
        "name_recognition": 1.0 if any(n and n.split()[-1] in text for n in [f.get("lead_player"), f.get("lead_team")]) else 0.4,
        "curiosity": 1.0 if re.search(r"\?|but|never|just|history|record", text, re.I) else 0.5,
        "multi_story_promise": 1.0 if re.search(r"stories|and\b|,", text) else 0.6,
    }
    w = {"specificity": 0.3, "brevity": 0.25, "name_recognition": 0.15, "curiosity": 0.15, "multi_story_promise": 0.15}
    s["total"] = round(sum(s[k] * w[k] for k in w), 3)
    s["est_sec"] = round(sec, 2); s["label"] = SCORE_LABEL
    return s


def check_promise(text: str, stories: list[dict]) -> dict:
    f = facts(stories); low = text.lower(); toks = _tok(text); problems = []
    spans = spoken_number_spans(toks); counted = set()
    for a, b, v in spans:
        nxt = [t for t in toks[b:b + 2]]
        for t in nxt:
            t = t.strip(".,!?")
            if t in NOUN_COUNTERS:
                key = NOUN_COUNTERS[t]; counted.add((a, b))
                if key is None: problems.append(f"count '{v} {t}' cannot be verified from the plan")
                elif (f.get(key) or 0) < v: problems.append(f"promises {v} {t} but episode has {f.get(key) or 0}")
                break
    claim_nums = set().union(*[numbers_in(_claim_text(c)) | numbers_in(c["text"]) for s in stories for c in s.get("claims", [])
                              if c.get("status") == "CONFIRMED"] or [set()])
    for a, b, v in spans:
        if (a, b) in counted or v in (1,): continue
        if v not in claim_nums: problems.append(f"number {v} not supported by any CONFIRMED claim")
    if re.search(r"draw (it )?for you|whiteboard|tactical|we'll draw|break(ing)? down the play", low) and \
            not any(s.get("tactical_detail") for s in stories):
        problems.append("promises a tactical breakdown but no story has tactical_detail")
    regions = {_region(s) for s in stories}
    for w, r in REGION_WORDS.items():
        if re.search(r"\b" + re.escape(w) + r"\b", low) and r not in regions:
            problems.append(f"mentions '{w}' but no {r} story selected")
    ctext = " ".join((_claim_text(c) + " " + c["text"]).lower() for s in stories for c in s.get("claims", [])
                     if c.get("status") == "CONFIRMED")
    has_record = any(_is_record(s) for s in stories)
    for t in set(re.findall(r"[a-z\-']+", low)):
        if t in SUPERLATIVES or (t.endswith("est") and len(t) > 5 and t not in {"interest", "latest", "honest", "contest", "request", "harvest", "modest"}):
            ok = t in ctext or (t in {"record", "records", "history", "historic", "all-time", "ever"} and has_record)
            if not ok and t not in NOUN_COUNTERS: problems.append(f"superlative '{t}' not supported by claims")
    vocab = {w.lower().strip(".,'’s") for s in stories for x in [*s.get("teams", []), *s.get("players", []),
             s.get("competition", ""), s.get("league", ""), s.get("headline", "")] for w in (x or "").split()}
    for n in _caps(text):
        if n.lower().strip(".,'’s") not in vocab and n.lower() not in REGION_WORDS and n not in {"Here's", "That's", "From"}:
            problems.append(f"name '{n}' not in selected stories")
    return {"ok": not problems, "problems": problems}


def candidates(stories: list[dict], n: int = 5) -> list[dict]:
    f = facts(stories); out = []
    for h in load_bank():
        text, cids = render(h, f)
        if not text: continue
        pr = check_promise(text, stories)
        sc = score(text, f)
        if h.get("bank_score") is not None:
            sc["bank_score"] = h["bank_score"]; sc["total"] = round(0.6 * sc["total"] + 0.4 * h["bank_score"], 3)
        if h.get("max_words") and len(text.split()) > h["max_words"] + 4:
            pr = {"ok": False, "problems": pr["problems"] + ["too long after slot filling"]}
        out.append({"hook_id": h["id"], "type": h["type"], "text": text, "claim_ids": cids, "score": sc,
                    "promise": pr, "source": h["source"], "voice_direction": h.get("voice_direction")})
    out.sort(key=lambda x: (not x["promise"]["ok"], -x["score"]["total"]))
    return [x for x in out if x["promise"]["ok"]][:n] or out[:0]


# ───────────────────────────── A/B (first 3 seconds only)
def default_opening(stories: list[dict], hook_text: str, assets: list[dict] | None = None) -> dict:
    first_img = next((a.get("file") for a in (assets or []) if a.get("story_id") == (stories[0]["story_id"] if stories else None)), None)
    return {"hook_text": hook_text, "first_image": first_img, "headline": stories[0].get("headline") if stories else None,
            "opening_order": [s["story_id"] for s in stories[:3]], "opening_tag": "[energetic sports creator, fast, playful, punchy numbers]"}


def ab_variants(opening: dict, stories: list[dict], assets: list[dict] | None = None, max_variants: int = 5) -> list[dict]:
    """One variable per variant (clean test). Everything after the first 3 s is untouched by construction."""
    out = []
    def mk(field, value, why):
        if value is None or value == opening.get(field): return
        v = copy.deepcopy(opening); v[field] = value
        out.append({"variant_id": f"V{len(out) + 1}", "scope": "first_3s", "changed": [field],
                    "before": opening.get(field), "after": value, "why": why, "opening": v})
    alts = [c for c in candidates(stories, n=6) if c["text"] != opening.get("hook_text")]
    if alts: mk("hook_text", alts[0]["text"], f"alternative hook {alts[0]['hook_id']} (promise-checked)")
    imgs = [a.get("file") for a in (assets or []) if a.get("file") and a.get("file") != opening.get("first_image")]
    if imgs: mk("first_image", imgs[0], "different first frame")
    heads = [s.get("headline") for s in stories if s.get("headline") and s.get("headline") != opening.get("headline")]
    if heads: mk("headline", heads[0], "different opening headline")
    order = list(opening.get("opening_order") or [])
    if len(order) > 1: mk("opening_order", order[1:] + order[:1], "rotate teaser order (strongest-story-first vs control)")
    mk("opening_tag", "[curious]" if opening.get("opening_tag") != "[curious]" else "[excited]", "opening intonation tag")
    return out[:max_variants]


def apply_variant(script: dict, variant: dict) -> dict:
    """Return a script copy where only HOOK text / opening tag change; raises if anything else would change."""
    new = copy.deepcopy(script)
    op = variant["opening"]
    for s in new["segments"]:
        if s["intent"] == "HOOK" and "hook_text" in variant["changed"]:
            s["text"] = op["hook_text"]
    if "opening_tag" in variant["changed"]:
        new["narration"] = dict(new["narration"], tag=op["opening_tag"],
                                paragraph=op["opening_tag"] + new["narration"]["paragraph"][len(new["narration"]["tag"]):])
    if "hook_text" in variant["changed"]:
        old_hook = next(s["text"] for s in script["segments"] if s["intent"] == "HOOK")
        new["narration"]["paragraph"] = new["narration"]["paragraph"].replace(old_hook, op["hook_text"], 1)
    rest_old = [s for s in script["segments"] if s["intent"] != "HOOK"]
    rest_new = [s for s in new["segments"] if s["intent"] != "HOOK"]
    if rest_old != rest_new: raise AssertionError("variant changed content after the opening")
    new["variant"] = {k: variant[k] for k in ("variant_id", "changed", "before", "after", "scope")}
    return new
