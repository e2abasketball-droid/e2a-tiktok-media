#!/usr/bin/env python3
"""E2A MDS v1 — effect selector: script / word-timed STT -> proposed motion-graphics timeline.

It reads what is SAID and proposes WHERE a graphic could help, with a readable reason for every proposal.
It never invents data: a money/percent/score card carries the exact spoken text, and the editor must attach a
`source` before rendering. Player/team photos are proposed only when the asset manifest holds an AUTHORISED asset;
otherwise a typographic name card is proposed.

The output is a CANDIDATE list. Run `mds_density.py` afterwards to apply the profile budget
(max simultaneous elements, min gaps, transitions/min, tactical overlay cap...).

Usage:
  python3 tools/mds/mds_select.py --stt template/tactical/episodes/twirl/voice/stt-words-raw.json --profile tactical
  python3 tools/mds/mds_select.py --text "Player A signed for 1.2 million euros in Madrid." --profile weekly \
      --manifest assets.json --names "Player A,Club B" --out sel.json
  (--text may also be a path to a .txt file)

Manifest (JSON): {"assets": [{"id": "a1", "kind": "photo|logo|cutout", "subject": "Player A", "file": "...",
                               "rights": "owned|licensed|club-provided|consented|unknown|pending|none"}]}
Only rights in AUTHORISED_RIGHTS count as authorised (or an explicit "authorised": true).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mds_profiles import ROOT, load_profile  # noqa: E402

PLACES = ROOT / "motion-system" / "data" / "places.json"
AUTHORISED_RIGHTS = {"owned", "licensed", "club-provided", "consented", "e2a"}
WPS_TEXT = 2.6  # words per second when only text is given (~155 wpm, Nathaniel's measured pace is 2.4-2.8)
HOOK_S = 3.0

MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec"
RX = {
    "money": re.compile(r"(?:A\$|AU\$|US\$|\$|€|£)\s?\d[\d,.]*\s?(?:k|K|m|M|bn|million|billion|thousand)?\b|"
                        r"\b\d[\d,.]*\s?(?:k|K|m|M|bn|million|billion|thousand)?\s?(?:euros?|dollars?|AUD|EUR|USD|pounds)\b|"
                        r"\b\d[\d,.]*\s?(?:million|billion)\b"),
    "percent": re.compile(r"\b\d+(?:[.,]\d+)?\s?(?:%|percent\b|per cent\b)"),
    "score": re.compile(r"\b\d{2,3}\s?(?:-|–|:)\s?\d{2,3}\b|\b\d{2,3} to \d{2,3}\b"),
    "date": re.compile(rf"\b(?:{MONTHS})\.?\s+\d{{1,2}}(?:st|nd|rd|th)?(?:,?\s+(?:19|20)\d{{2}})?\b|"
                       rf"\b\d{{1,2}}(?:st|nd|rd|th)?\s+(?:of\s+)?(?:{MONTHS})\b|\b(?:19|20)\d{{2}}(?:[-/]\d{{2}})?\b"),
    "record": re.compile(r"\b(?:record|all-time|all time|first ever|first-ever|career[- ]high|historic|history|"
                         r"most ever|highest|lowest|youngest|oldest|never before|unbeaten|streak)\b", re.I),
    "comparison": re.compile(r"\b(?:vs\.?|versus|compared (?:to|with)|than|twice as|half as|more|less|fewer|better|worse|"
                             r"faster|slower|bigger|smaller)\b", re.I),
}
TACTICAL = {  # word/phrase -> (component, what it shows)
    "screen": ("tc.screen-advantage", "screen"), "screens": ("tc.screen-advantage", "screen"), "screener": ("tc.screen-advantage", "screener"),
    "pick": ("tc.screen-advantage", "pick"), "stagger": ("tc.screen-advantage", "stagger screens"),
    "switch": ("tc.numbers-advantage", "switch"), "switches": ("tc.numbers-advantage", "switch"),
    "help": ("tc.defensive-positions", "help defence"), "helps": ("tc.defensive-positions", "help defence"), "rotation": ("tc.defensive-positions", "rotation"),
    "rotate": ("tc.defensive-positions", "rotation"), "rotates": ("tc.defensive-positions", "rotation"), "zone": ("tc.defensive-positions", "zone"),
    "open": ("tc.open-space", "open space"), "separation": ("tc.open-space", "separation"), "space": ("tc.open-space", "space"),
    "gap": ("tc.open-space", "gap"), "closeout": ("tc.reaction-pulse", "closeout"), "close out": ("tc.reaction-pulse", "closeout"),
    "drive": ("tc.drive-lane", "drive route"), "drives": ("tc.drive-lane", "drive route"), "cut": ("tc.drive-lane", "cut route"),
    "cuts": ("tc.drive-lane", "cut route"), "cutter": ("tc.drive-lane", "cut route"), "curls": ("tc.drive-lane", "curl route"),
    "curl": ("tc.drive-lane", "curl route"), "roll": ("tc.drive-lane", "roll"), "rolls": ("tc.drive-lane", "roll"),
    "kick": ("tc.passing-lane", "kick-out pass"), "skip": ("tc.passing-lane", "skip pass"), "pass": ("tc.passing-lane", "pass lane"),
    "2v1": ("tc.numbers-advantage", "2-on-1"), "2-on-1": ("tc.numbers-advantage", "2-on-1"), "3v2": ("tc.numbers-advantage", "3-on-2"),
    "defender": ("tc.numbers-advantage", "defender"), "defender's": ("tc.numbers-advantage", "defender"), "attack the rim": ("tc.drive-lane", "rim attack"),
}
EMOTION = {"dream", "dreams", "family", "home", "sacrifice", "believe", "believed", "heart", "proud", "pride", "tears", "cried",
           "lost", "loss", "journey", "love", "alone", "fight", "fought", "hope", "mother", "father", "mum", "dad", "never",
           "everything", "nothing", "remember", "fear", "afraid", "struggle", "pain", "injury", "comeback", "finally", "legacy",
           "grateful", "miss", "goodbye", "first time"}
STORY_CHANGE = re.compile(r"^(?:next|meanwhile|elsewhere|in other news|and finally|finally|now|but|then|later|back in|over in)\b", re.I)
REAL_CUE = re.compile(r"\b(?:real (?:NBA |EuroLeague )?game|real footage|in a real|live game)\b", re.I)
ABOVE_CUE = re.compile(r"\b(?:from above|overhead|bird'?s[- ]eye|one more time)\b", re.I)


# ----------------------------------------------------------------------------- input
def words_from_stt(path: str) -> list[dict]:
    d = json.loads(pathlib.Path(path).read_text())
    raw = d.get("words", d) if isinstance(d, dict) else d
    out = []
    for w in raw:
        if w.get("type", "word") != "word":
            continue
        t = (w.get("text") or w.get("word") or "").strip()
        if not t:
            continue
        out.append({"text": t, "start": float(w["start"]), "end": float(w["end"])})
    return out


def words_from_text(text: str, wps: float = WPS_TEXT) -> list[dict]:
    p = pathlib.Path(text)
    if len(text) < 300 and p.suffix in (".txt", ".md") and p.exists():
        text = p.read_text()
    text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("#"))  # '#' lines = fixture notes, not spoken
    out, t = [], 0.15
    for tok in text.split():
        dur = max(0.18, len(tok.strip(".,;:!?")) * 0.055) / (wps / WPS_TEXT)
        out.append({"text": tok, "start": round(t, 3), "end": round(t + dur, 3)})
        t += dur + 0.12
        if tok[-1:] in ".!?":
            t += 0.35  # sentence pause
        elif tok[-1:] in ",;:":
            t += 0.15
    return out


class Doc:
    """Words + one joined string with char->word mapping (so regexes give times)."""

    def __init__(self, words: list[dict]):
        self.words = words
        parts, self.cstart = [], []
        pos = 0
        for w in words:
            self.cstart.append(pos)
            parts.append(w["text"])
            pos += len(w["text"]) + 1
        self.text = " ".join(parts)
        self.duration = words[-1]["end"] if words else 0.0

    def widx(self, char: int) -> int:
        lo, hi = 0, len(self.cstart) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.cstart[mid] <= char:
                lo = mid
            else:
                hi = mid - 1
        return lo

    def span(self, a: int, b: int) -> tuple[int, int]:
        return self.widx(a), self.widx(max(a, b - 1))

    def sentences(self) -> list[tuple[int, int]]:
        out, s = [], 0
        for i, w in enumerate(self.words):
            if w["text"][-1:] in ".!?" or i == len(self.words) - 1:
                out.append((s, i))
                s = i + 1
        return out


def norm(s: str) -> str:
    return re.sub(r"[^\w$€£%'\- ]", "", s.lower())


# ----------------------------------------------------------------------------- manifest / names / places
def load_manifest(path: str | None) -> list[dict]:
    if not path:
        return []
    d = json.loads(pathlib.Path(path).read_text())
    return d.get("assets", d if isinstance(d, list) else [])


def authorised(a: dict) -> bool:
    if a.get("authorised") is False:
        return False
    return bool(a.get("authorised")) or str(a.get("rights", "")).lower() in AUTHORISED_RIGHTS


def load_places() -> list[dict]:
    return json.loads(PLACES.read_text())["places"]


# ----------------------------------------------------------------------------- detection
def item(doc: Doc, i0: int, i1: int, trigger: str, comp: str, reason: str, prio: int, kind: str = "element", hold: float = 1.6,
         **data) -> dict:
    t0 = doc.words[i0]["start"]
    t1 = max(doc.words[i1]["end"] + 0.5, t0 + hold)
    return {"t_start": round(t0, 2), "t_end": round(min(t1, doc.duration + 0.5), 2), "trigger": trigger,
            "text": " ".join(w["text"] for w in doc.words[i0:i1 + 1]), "component_id": comp, "reason": reason,
            "priority": prio, "kind": kind, "words": [i0, i1], "data": data}


def detect(doc: Doc, profile: dict, manifest: list[dict], names: list[str]) -> tuple[list[dict], list[dict], list[dict]]:
    """Return (candidates, segments, rejected)."""
    cands: list[dict] = []
    rejected: list[dict] = []
    comps = profile["components"]
    tr_allowed = set(profile["transitions"]["allowed"])
    tr_forbidden = set(profile["transitions"]["forbidden"])
    tactical_ok = profile["density"]["max_tactical_overlays"] > 0 and bool(comps.get("tc"))
    photo_ok = bool(profile["photo"].get("allowed"))
    used_spans: list[tuple[int, int, str]] = []

    def overlaps(i0, i1, kinds):
        return any(not (i1 < a or i0 > b) and k in kinds for a, b, k in used_spans)

    def add(c):
        cands.append(c)
        used_spans.append((c["words"][0], c["words"][1], c["trigger"]))

    # 1. hook (first ~3 s): one title over the hook phrase
    hook_end_i = max([i for i, w in enumerate(doc.words) if w["start"] < profile["pacing"].get("hook_s", HOOK_S)] or [0])
    for i in range(hook_end_i, min(hook_end_i + 6, len(doc.words))):  # extend to the end of the phrase
        if doc.words[i]["text"][-1:] in ".!?,":
            hook_end_i = i
            break
    hook_seg = {"type": "hook", "t_start": doc.words[0]["start"] if doc.words else 0, "t_end": doc.words[hook_end_i]["end"] if doc.words else 0,
                "reason": f"first {profile['pacing'].get('hook_s', HOOK_S)} s = hook window (3-s view % is the best early signal)"}
    if doc.words:
        add(item(doc, 0, hook_end_i, "hook", "ty.impact-title",
                 "hook window: one 2-5 word title so frame 0 already reads in the feed (PCD method)", 5,
                 hold=hook_seg["t_end"] - hook_seg["t_start"]))

    # 2. numbers: money > percent > score > date (most specific first, no double use of the same words)
    for trig, comp, prio, why in [
        ("money", "sp.money-magnitude", 4, "money figure spoken: show the exact amount as a number card (needs `source`)"),
        ("percent", "sp.stat-bars", 4, "percentage spoken: stat card with the exact value (needs `source`)"),
        ("score", "sp.result-card", 4, "score spoken: scoreboard card (needs `source`)"),
        ("date", "sp.timeline", 2, "date/year spoken: small date stamp anchors the story in time"),
    ]:
        for m in RX[trig].finditer(doc.text):
            i0, i1 = doc.span(m.start(), m.end())
            if overlaps(i0, i1, {"money", "percent", "score", "date"}):
                continue
            if trig == "date" and re.fullmatch(r"(?:19|20)\d{2}", m.group(0)) and i0 > 0 and doc.words[i0 - 1]["text"].lower() in ("the", "a"):
                continue
            c = item(doc, i0, i1, trig, comp, why, prio, value_text=m.group(0), source=None, needs_source=trig != "date")
            if not comps.get("sp"):
                c["component_id"] = "ty.count-up-number" if trig != "date" else "ty.lockup"
                c["reason"] += f"; profile '{profile['id']}' has no sports cards -> typographic number"
            add(c)

    # 3. records (only if a number or superlative context exists in the same sentence)
    for m in RX["record"].finditer(doc.text):
        i0, i1 = doc.span(m.start(), m.end())
        if overlaps(i0, i1, {"money", "percent", "score"}):
            continue
        add(item(doc, i0, i1, "record", "sp.record-badge" if comps.get("sp") else "ty.lockup",
                 f"record language ('{m.group(0)}'): highlight as a record card only with a verified source", 3, needs_source=True))

    # 4. places (gazetteer; multi-word first; ambiguous names need a context preposition)
    places = sorted(load_places(), key=lambda p: -len(p["name"]))
    last_place = None
    for p in places:
        for nm in [p["name"]] + p.get("aliases", []):
            for m in re.finditer(rf"(?<![\w-]){re.escape(nm)}(?![\w-])", doc.text):
                i0, i1 = doc.span(m.start(), m.end())
                if overlaps(i0, i1, {"place", "name"}):
                    continue
                prev = doc.words[i0 - 1]["text"].lower() if i0 > 0 else ""
                if p.get("ambiguous") and prev not in {"in", "at", "from", "to", "of", "into", "across"}:
                    rejected.append({"t_start": doc.words[i0]["start"], "text": m.group(0), "trigger": "place",
                                     "reason": f"'{nm}' is ambiguous (place or common word/name) and has no place preposition"})
                    continue
                if p["kind"] == "country" and nm != p["name"] and nm.endswith(("ish", "ian", "an", "ese", "ch")):
                    continue  # demonyms are adjectives ("Spanish basketball"): no map pin
                add(item(doc, i0, i1, "place", "sp.location-card" if comps.get("sp") else "ty.lockup",
                         f"place '{p['name']}' ({p['country']}): map pin at {p['lat']:.2f},{p['lon']:.2f}", 3,
                         place=p["name"], country=p["country"], lat=p["lat"], lon=p["lon"]))
    # place changes -> map-to-place transition
    pl = sorted([c for c in cands if c["trigger"] == "place"], key=lambda c: c["t_start"])
    for c in pl:
        if last_place and c["data"]["place"] != last_place:
            tid = "tr.map-to-place"
            if tid in tr_allowed:
                cands.append(dict(item(doc, c["words"][0], c["words"][0], "place-change", tid,
                                       f"story moves {last_place} -> {c['data']['place']}: map-to-place transition", 4, kind="transition", hold=0.6)))
            else:
                rejected.append({"t_start": c["t_start"], "trigger": "place-change", "component_id": tid,
                                 "reason": f"map-to-place is {'forbidden' if tid in tr_forbidden else 'not allowed'} in profile '{profile['id']}'"})
        last_place = c["data"]["place"]

    # 5. player / team names (manifest subjects + names list)
    subjects = {}
    for a in manifest:
        if a.get("subject"):
            subjects.setdefault(a["subject"], []).append(a)
    for n in names:
        subjects.setdefault(n, [])
    for subj in sorted(subjects, key=len, reverse=True):
        for m in re.finditer(rf"(?<!\w){re.escape(subj)}(?!\w)", doc.text, re.I):
            i0, i1 = doc.span(m.start(), m.end())
            if overlaps(i0, i1, {"name", "place"}):
                continue
            ok = [a for a in subjects[subj] if authorised(a) and a.get("kind", "photo") in ("photo", "cutout")]
            bad = [a for a in subjects[subj] if not authorised(a)]
            if ok and photo_ok:
                comp, why = "ph.parallax", f"'{subj}' has authorised asset {ok[0].get('id')} ({ok[0].get('rights')}): photo with layer parallax (no auto zoom)"
                data = {"subject": subj, "asset": ok[0].get("id")}
            else:
                comp = "ty.lockup"
                why = (f"'{subj}': " + ("photos not allowed in this profile" if ok and not photo_ok else
                       f"asset(s) {[a.get('id') for a in bad]} not authorised (rights {[a.get('rights') for a in bad]})" if bad else
                       "no authorised photo in the manifest") + " -> typographic name card")
                data = {"subject": subj, "asset": None}
            add(item(doc, i0, i1, "name", comp, why, 3, **data))

    # 6. comparisons (numbers nearby -> bars; else typographic A/B)
    for m in RX["comparison"].finditer(doc.text):
        i0, i1 = doc.span(m.start(), m.end())
        win = " ".join(w["text"] for w in doc.words[max(0, i0 - 8):i1 + 9])
        nums = re.findall(r"\d+(?:[.,]\d+)?", win)
        if not re.match(r"vs|versus|compared", m.group(0), re.I) and len(nums) < 2:
            continue  # bare comparatives ("more than a game") are too common to trigger without data
        comp = "sp.player-compare" if len(nums) >= 2 and comps.get("sp") else "sp.player-compare"
        add(item(doc, max(0, i0 - 2), min(len(doc.words) - 1, i1 + 3), "comparison", comp,
                 f"comparison ('{m.group(0)}'" + (f", numbers {nums[:4]}" if nums else "") + "): show both sides at once", 2,
                 numbers=nums[:4], needs_source=bool(nums)))

    # 7. tactical advantage words
    if tactical_ok:
        low = doc.text.lower()
        for phrase, (comp, what) in sorted(TACTICAL.items(), key=lambda kv: -len(kv[0])):
            for m in re.finditer(rf"(?<![\w-]){re.escape(phrase)}(?![\w-])", low):
                i0, i1 = doc.span(m.start(), m.end())
                if overlaps(i0, i1, {"tactical"}):
                    continue
                add(item(doc, i0, i1, "tactical", comp, f"tactical term '{phrase}': {what} overlay anchored to the play (world-space)",
                         4 if comp in ("tc.screen-advantage", "tc.open-space", "tc.defensive-positions") else 3, kind="tactical", hold=1.4, concept=what))
    else:
        if any(re.search(rf"\b{re.escape(k)}\b", doc.text.lower()) for k in ("screen", "help", "rotation", "closeout")):
            rejected.append({"t_start": 0, "trigger": "tactical", "reason": f"profile '{profile['id']}' has no tactical overlays budget"})

    # 8. editorial transitions on structural cues
    sents = doc.sentences()
    for k, (s0, s1) in enumerate(sents):
        sent = " ".join(w["text"] for w in doc.words[s0:s1 + 1])
        tid, why = None, None
        if REAL_CUE.search(sent):
            tid, why = "tr.tactical-to-real", "narration announces real footage: tactical-to-real transition"
        elif ABOVE_CUE.search(sent):
            tid, why = "tr.camera-3d", "narration asks for the overhead view: 3D camera move instead of a cut"
        elif k > 0 and STORY_CHANGE.match(sent):
            rec = [t for t in comps.get("tr", []) if t in tr_allowed]
            tid, why = (rec[0] if rec else None), f"story/section change ('{sent.split()[0]}'): profile default transition"
        if not tid:
            continue
        if tid in tr_allowed:
            cands.append(item(doc, s0, s0, "structure", tid, why, 3, kind="transition", hold=0.6))
        else:
            rejected.append({"t_start": doc.words[s0]["start"], "trigger": "structure", "component_id": tid,
                             "reason": f"{why}, but {tid} is {'forbidden' if tid in tr_forbidden else 'not allowed'} in '{profile['id']}'"})

    segments = [hook_seg] + emotional_segments(doc) + complex_segments(doc)
    return cands, segments, rejected


def emotional_segments(doc: Doc) -> list[dict]:
    """Sentence is emotional with >= 2 lexicon hits, or 1 hit + slower speech, or 1 hit next to another sentence with a hit.
    Adjacent emotional sentences merge into one segment."""
    sents = doc.sentences()
    rates, hits_all = [], []
    for s0, s1 in sents:
        dur = doc.words[s1]["end"] - doc.words[s0]["start"]
        rates.append((s1 - s0 + 1) / dur if dur > 0 else 0)
        ws = [norm(w["text"]).strip("'") for w in doc.words[s0:s1 + 1]]
        sent = " ".join(ws)
        hits_all.append(sorted({w for w in ws if w in EMOTION} | {e for e in EMOTION if " " in e and e in sent}))
    med = statistics.median(rates) if rates else 0
    flags = []
    for k, ((s0, s1), rate, hits) in enumerate(zip(sents, rates, hits_all)):
        slow = med > 0 and rate < 0.8 * med and (s1 - s0) >= 3
        neigh = (k > 0 and hits_all[k - 1]) or (k + 1 < len(sents) and hits_all[k + 1])
        why = None
        if len(hits) >= 2:
            why = f"emotional lexicon {hits}"
        elif hits and slow:
            why = f"emotional lexicon {hits} + slower speech ({rate:.2f} vs median {med:.2f} w/s)"
        elif hits and neigh:
            why = f"emotional lexicon {hits} in consecutive sentences"
        flags.append(why)
    out = []
    for k, why in enumerate(flags):
        if not why:
            continue
        s0, s1 = sents[k]
        seg = {"type": "emotional", "t_start": doc.words[s0]["start"], "t_end": doc.words[s1]["end"], "reason": why,
               "lexicon": hits_all[k], "rate_wps": round(rates[k], 2)}
        if out and k > 0 and flags[k - 1]:
            out[-1]["t_end"] = seg["t_end"]
            out[-1]["lexicon"] = sorted(set(out[-1]["lexicon"]) | set(seg["lexicon"]))
            out[-1]["reason"] = f"emotional passage, lexicon {out[-1]['lexicon']}"
        else:
            out.append(seg)
    return out


def complex_segments(doc: Doc) -> list[dict]:
    """Sentences dense in tactical terms / numbers per second = complex explanation (fewer graphics)."""
    out = []
    low_terms = set(TACTICAL)
    for s0, s1 in doc.sentences():
        ws = [norm(w["text"]).strip("'") for w in doc.words[s0:s1 + 1]]
        dur = max(0.5, doc.words[s1]["end"] - doc.words[s0]["start"])
        n_terms = sum(1 for w in ws if w in low_terms) + sum(1 for w in ws if re.search(r"\d", w))
        conds = sum(1 for w in ws if w in ("if", "when", "unless", "instead", "but", "while", "because"))
        score = (n_terms + conds) / dur
        if (n_terms + conds) >= 3 and score >= 0.45:
            out.append({"type": "complex", "t_start": doc.words[s0]["start"], "t_end": doc.words[s1]["end"],
                        "reason": f"{n_terms} terms/numbers + {conds} conditionals in {dur:.1f} s (density {score:.2f}/s): keep graphics minimal",
                        "density": round(score, 2)})
    return out


def select(words: list[dict], profile: dict, manifest: list[dict] | None = None, names: list[str] | None = None) -> dict:
    doc = Doc(words)
    cands, segs, rej = detect(doc, profile, manifest or [], names or [])
    cands.sort(key=lambda c: (c["t_start"], -c["priority"]))
    for k, c in enumerate(cands):
        c["id"] = f"c{k:03d}"
        c["in_segments"] = [s["type"] for s in segs if s["t_start"] <= c["t_start"] < s["t_end"]]
    return {"schema": "mds-selection/1", "profile": profile["id"], "duration_s": round(doc.duration, 2), "n_words": len(words),
            "candidates": cands, "segments": segs, "rejected": rej}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--stt", help="word-timed STT JSON ({'words':[{text,type,start,end}]})")
    src.add_argument("--text", help="script text or path to .txt (timing estimated)")
    ap.add_argument("--profile", required=True)
    ap.add_argument("--manifest")
    ap.add_argument("--names", default="", help="comma list or path to a file with one name per line")
    ap.add_argument("--out")
    ap.add_argument("--budget", action="store_true", help="also run mds_density and print the final timeline")
    a = ap.parse_args(argv)
    prof = load_profile(a.profile)
    words = words_from_stt(a.stt) if a.stt else words_from_text(a.text)
    names = a.names
    if names and pathlib.Path(names).exists():
        names = [x.strip() for x in pathlib.Path(names).read_text().splitlines() if x.strip()]
    else:
        names = [x.strip() for x in names.split(",") if x.strip()]
    res = select(words, prof, load_manifest(a.manifest), names)
    if a.budget:
        from mds_density import enforce
        res = enforce(res, prof)
    js = json.dumps(res, indent=1, ensure_ascii=False)
    if a.out:
        pathlib.Path(a.out).write_text(js)
    rows = res["timeline"] if "timeline" in res else res["candidates"]
    for c in rows:
        print(f"{c['t_start']:6.2f}-{c['t_end']:6.2f}  p{c['priority']}  {c['component_id']:<20} {c['trigger']:<12} {c['reason'][:90]}")
    for s in res["segments"]:
        print(f"[segment {s['type']}] {s['t_start']:.2f}-{s['t_end']:.2f} {s['reason'][:100]}")
    if "dropped" in res:
        print(f"{len(res['timeline'])} kept, {len(res['dropped'])} dropped, {len(res.get('merged', []))} merged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
