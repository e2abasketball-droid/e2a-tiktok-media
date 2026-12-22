"""Voice direction + TTS payload (never calls an API) + Scribe-words sync and continuity checks.

Owner rules (CLAUDE.md 1, 8): narrator Nathaniel 9rR45HW0vcBmpCbkc4m9, eleven_v4, ONE take (generations_count 1),
NO voice settings, ONE continuous paragraph with one short tag at the start and only short inline bracket tags.
Generation spends credits → the orchestrator only allows it with an approval record (VOICE_GENERATION).
"""
from __future__ import annotations
import difflib, json, re
from pathlib import Path

from .models import DATA
from .script import spoken_number_spans

VOICE_ID = "9rR45HW0vcBmpCbkc4m9"          # Nathaniel (owner rule 1)
MODEL_ID = "eleven_v4"
DEFAULT_OPENING_TAG = "[energetic sports creator, fast, playful, punchy numbers]"   # EP001, delivered take
TAG_RE = re.compile(r"^\[[a-z][a-z ,\-]{0,58}\]$")
DEFAULT_INTENT_TAGS = {
    "HOOK": None, "INDEX": None, "STORY": None, "RECORD": "[excited]", "STATISTIC": None, "TRANSITION": None,
    "HUMOR": "[laughs]", "IMPORTANT_NEWS": "[serious]", "CONCLUSION": None, "CTA": None,
}
MAX_TAGS_PER_TAKE = 2          # tools/narrator.py guard (opening tag + one inline); data/voice_styles.json may lower it
MAX_WORDS_PER_TAG = 12


def _load(rel: str):
    p = DATA / rel
    try:
        return json.loads(p.read_text()) if p.exists() else None
    except Exception:
        return None


def intent_tags() -> dict:
    """Intent → bracket tag. data/voice_styles.json (Team F) overrides when present and valid."""
    tags = dict(DEFAULT_INTENT_TAGS)
    data = _load("voice_styles.json")
    src = None
    if isinstance(data, dict):
        src = data.get("intent_tags") or data.get("intents") or data.get("intent_to_tag")
    if isinstance(src, dict):
        for k, v in src.items():
            k = k.upper()
            if isinstance(v, dict): v = v.get("tag") or v.get("audio_tag")
            if k in tags and (v is None or (isinstance(v, str) and TAG_RE.match(v.strip()))):
                tags[k] = v.strip() if isinstance(v, str) else None
    return tags


def tag_budget() -> int:
    data = _load("voice_styles.json")
    try:
        return int(data["house_rules"]["guards_from_tools_narrator_py"]["max_tags_per_take"])
    except Exception:
        return MAX_TAGS_PER_TAKE


def opening_tag() -> str:
    data = _load("voice_styles.json")
    t = data.get("opening_tag") if isinstance(data, dict) else None
    return t if isinstance(t, str) and TAG_RE.match(t) else DEFAULT_OPENING_TAG


# ───────────────────────────── pronunciation
def pronunciation_map(include_unverified: bool = False) -> dict:
    data = _load("glossary/pronunciation.json")
    out = {}
    items = data
    if isinstance(data, dict):
        items = data.get("entries") or data.get("terms") or data.get("pronunciations") or data
    if isinstance(items, dict):
        for k, v in items.items():
            if isinstance(v, str): out[k] = v
            elif isinstance(v, dict) and isinstance(v.get("say") or v.get("spoken") or v.get("alias"), str) and _approved(v):
                out[k] = v.get("say") or v.get("spoken") or v.get("alias")
    elif isinstance(items, list):
        for e in items:
            if not isinstance(e, dict): continue
            k = e.get("term") or e.get("written") or e.get("name")
            v = e.get("say") or e.get("spoken") or e.get("alias") or e.get("tts") or e.get("tts_respelling")
            if isinstance(k, str) and isinstance(v, str) and (_approved(e) or include_unverified): out[k] = v
    return out


def _approved(e: dict) -> bool:
    """Respellings are applied automatically only when the owner verified them (status approved/verified)."""
    st = str(e.get("status", "approved")).lower()
    return st in ("approved", "verified", "ok", "owner approved")


def pronunciation_suggestions(text: str) -> list[dict]:
    """Unverified glossary entries that appear in the text (for the editor; never auto-applied)."""
    allm = pronunciation_map(include_unverified=True); ok = pronunciation_map()
    return [{"term": k, "suggested": v} for k, v in allm.items() if k not in ok and re.search(r"(?<![\w])" + re.escape(k) + r"(?![\w])", text)]


def apply_pronunciation(text: str, mapping: dict | None = None) -> tuple[str, list[dict]]:
    mapping = pronunciation_map() if mapping is None else mapping
    applied = []
    for term in sorted(mapping, key=len, reverse=True):
        pat = re.compile(r"(?<![\w])" + re.escape(term) + r"(?![\w])")
        if pat.search(text):
            text = pat.sub(mapping[term], text); applied.append({"term": term, "say": mapping[term]})
    return text, applied


# ───────────────────────────── narration paragraph + payload
def build_narration(segments: list[dict], tag: str | None = None, inline: bool = True,
                    pronunciation: dict | None = None) -> dict:
    tags = intent_tags(); tag = tag or opening_tag(); used = 0; parts = []
    max_inline = max(0, tag_budget() - 1)
    for s in segments:
        t = s["text"].strip()
        it = tags.get(s["intent"]) if inline else None
        if it and used < max_inline and s["intent"] != "HOOK":
            t = f"{it} {t}"; used += 1; s["tag"] = it
        parts.append(t)
    para = re.sub(r"\s+", " ", " ".join(parts)).strip()
    para, applied = apply_pronunciation(para, pronunciation)
    return {"paragraph": f"{tag} {para}", "tag": tag, "inline_tags": used, "pronunciation_applied": applied,
            "pronunciation_suggestions": pronunciation_suggestions(para),
            "characters": len(f"{tag} {para}")}


def tts_payload(paragraph: str, estimate_only: bool = True) -> dict:
    """Request body for the ElevenLabs connector (creative_generate_speech). Built only; never sent from here."""
    problems = []
    if "\n" in paragraph: problems.append("narration must be ONE paragraph (no line breaks)")
    if not paragraph.startswith("["): problems.append("narration must start with one short bracket tag")
    tags = re.findall(r"\[[^\]]*\]", paragraph)
    for t in tags:
        if not TAG_RE.match(t) or len(t.strip("[]").split()) > MAX_WORDS_PER_TAG: problems.append(f"tag not allowed/too long: {t}")
    if len(tags) > tag_budget(): problems.append(f"{len(tags)} tags > {tag_budget()} per take")
    if problems: raise ValueError("; ".join(problems))
    return {"voice_id": VOICE_ID, "model_id": MODEL_ID, "text": paragraph, "generations_count": 1,
            "estimate_only": estimate_only}


def check_payload(p: dict) -> list[str]:
    e = []
    if p.get("voice_id") != VOICE_ID: e.append("voice must be Nathaniel (owner rule 1)")
    if p.get("model_id") != MODEL_ID: e.append("model must be eleven_v4")
    if p.get("generations_count") != 1: e.append("exactly one take")
    for k in ("voice_settings", "stability", "similarity_boost", "style", "speed"):
        if k in p: e.append(f"no voice settings allowed ({k})")
    return e


# ───────────────────────────── words.json sync
def norm(t: str) -> str:            # identical to tools/weekly/build_episode.py
    return re.sub(r"[^a-z0-9'\-]", "", t.lower().replace("’", "'"))


def load_words(src) -> list[dict]:
    if isinstance(src, (str, Path)): src = json.loads(Path(src).read_text())
    w = src["words"] if isinstance(src, dict) else src
    out = [x for x in w if x.get("type", "word") == "word"]
    keep, inside = [], False
    for x in out:
        t = x["text"]
        if t.startswith("["): inside = True
        if not inside: keep.append(x)
        if t.endswith("]"): inside = False
    return keep


def _strip_tags(t: str) -> str:
    return re.sub(r"\[[^\]]*\]", " ", t)


def align_segments(segments: list[dict], words: list[dict], pronunciation: dict | None = None) -> list[dict]:
    seq, owner = [], []
    for i, s in enumerate(segments):
        txt, _ = apply_pronunciation(_strip_tags(s["text"]), pronunciation if pronunciation is not None else {})
        for tok in txt.split():
            n = norm(tok)
            if n: seq.append(n); owner.append(i)
    wt = [norm(w["text"]) for w in words]
    sm = difflib.SequenceMatcher(None, seq, wt, autojunk=False)
    hit = {}
    for a, b, size in sm.get_matching_blocks():
        for k in range(size): hit[a + k] = b + k
    out = []
    for i, s in enumerate(segments):
        idx = [j for j, o in enumerate(owner) if o == i]
        m = [hit[j] for j in idx if j in hit]
        ratio = len(m) / len(idx) if idx else 0.0
        out.append({"segment_id": s["segment_id"], "intent": s["intent"], "matched_ratio": round(ratio, 3),
                    "start": round(words[min(m)]["start"], 3) if m else None, "end": round(words[max(m)]["end"], 3) if m else None})
    return out


def time_of(phrase: str, words: list[dict], occurrence: int = 1, at_end: bool = False) -> float | None:
    p = [norm(t) for t in phrase.split() if norm(t)]
    toks = [norm(w["text"]) for w in words]
    hits = [i for i in range(len(toks) - len(p) + 1) if toks[i:i + len(p)] == p]
    if len(hits) < occurrence: return None
    i = hits[occurrence - 1]
    return words[i + len(p) - 1]["end"] if at_end else words[i]["start"]


def number_times(words: list[dict]) -> list[dict]:
    """Every spoken number with its exact time: graphics appear when the number is said."""
    toks = [norm(w["text"]).strip("'") for w in words]
    return [{"value": v, "text": " ".join(w["text"] for w in words[a:b]), "start": words[a]["start"], "end": words[b - 1]["end"],
             "index": a} for a, b, v in spoken_number_spans(toks)]


def time_of_number(phrase: str, words: list[dict]) -> float | None:
    """'thirty-seven assists' → start time of the word 'thirty-seven' (first number inside the phrase)."""
    t = time_of(phrase, words)
    if t is None: return None
    p = [norm(x) for x in phrase.split()]
    toks = [norm(w["text"]) for w in words]
    i = next(i for i in range(len(toks)) if toks[i:i + len(p)] == p)
    for n in number_times(words):
        if i <= n["index"] < i + len(p): return n["start"]
    return t


def continuity(segments: list[dict], words: list[dict], gap_warn: float = 0.35, gap_fail: float = 2.9) -> dict:
    gaps = [{"after": a["text"], "before": b["text"], "at": round(a["end"], 3), "gap": round(b["start"] - a["end"], 3)}
            for a, b in zip(words, words[1:]) if b["start"] - a["end"] > gap_warn]
    script_toks = [norm(t) for s in segments for t in _strip_tags(s["text"]).split() if norm(t)]
    wt = [norm(w["text"]) for w in words]
    def grams(seq, n=4):
        c = {}
        for i in range(len(seq) - n + 1): c[tuple(seq[i:i + n])] = c.get(tuple(seq[i:i + n]), 0) + 1
        return c
    gs, gw = grams(script_toks), grams(wt)
    dup = [" ".join(g) for g, k in gw.items() if k > gs.get(g, 0)]
    al = align_segments(segments, words)
    missing = [a["segment_id"] for a in al if a["matched_ratio"] < 0.6]
    status = "FAIL" if (missing or dup or any(g["gap"] > gap_fail for g in gaps)) else ("WARN" if gaps else "PASS")
    return {"status": status, "gaps_over_0_35s": gaps, "restart_or_duplicate_phrases": dup, "missing_segments": missing,
            "alignment": al, "words": len(words), "script_tokens": len(script_toks)}
