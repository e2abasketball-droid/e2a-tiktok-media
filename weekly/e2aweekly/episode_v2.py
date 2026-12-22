"""Auto-edit for the E2AWeeklyV2 composition (photo-first, no numbering; EP001 V002 format, 22 Dec 2026).

Input: verified stories + script segments (story_id, intent, text) + the REAL word timings (Scribe STT words.json).
Output: an episode.src.json with `"v2": true` for tools/weekly/build_episode.py → props → E2AWeeklyV2.

Design rule: every anchor is copied from the words that were actually spoken (words.json), never from the script text,
so it always resolves (TTS changes "$15 million", "thirty-one" → "31", etc.). Photos are slots with status PLACEHOLDER
unless the owner supplied an approved file (owner rule 22 Dec 2026: no photos searched or downloaded from the internet).
"""
from __future__ import annotations
import re
from urllib.parse import urlparse

TRANSITIONS = ["whip", "slice", "iris", "push", "wipe", "zoom"]      # 'cut'/'flash' kept for manual use
MOVES = ["left", "right", "up", "push", "none"]
NUM_WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                         "fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
UNIT_LABELS = {"points": "POINTS", "rebounds": "REBOUNDS", "assists": "ASSISTS", "blocks": "BLOCKS", "steals": "STEALS",
               "threes": "THREES", "teams": "TEAMS", "games": "GAMES", "wins": "WINS", "straight": "STRAIGHT WINS",
               "million": "MILLION", "picks": "PICKS"}


def norm(t: str) -> str:                       # identical to tools/weekly/build_episode.py
    return re.sub(r"[^a-z0-9'\-]", "", t.lower().replace("’", "'"))


def canon(tok: str) -> str:
    """Comparison form: number words → digits, '$15' → '15', ordinals '15th' → '15'."""
    t = norm(tok).strip("-'")
    if t in NUM_WORDS: return str(NUM_WORDS[t])
    if t in TENS: return str(TENS[t])
    if "-" in t:
        a, _, b = t.partition("-")
        if a in TENS and b in NUM_WORDS: return str(TENS[a] + NUM_WORDS[b])
    m = re.fullmatch(r"(\d+)(st|nd|rd|th)?", t)
    if m: return m.group(1)
    if t in ("fifteenth",): return "15"
    return t


def number_value(tok: str):
    c = canon(tok)
    return int(c) if c.isdigit() else None


def norm_text(t: str) -> str:
    return " ".join(norm(x) for x in t.split())


def load_words(words) -> list[dict]:
    w = words["words"] if isinstance(words, dict) else words
    out, inside = [], False
    for x in w:
        if x.get("type", "word") != "word": continue
        t = x["text"]
        if t.startswith("["): inside = True
        if not inside: out.append(x)
        if t.endswith("]"): inside = False
    return out


class Spoken:
    def __init__(self, words):
        self.w = load_words(words)
        self.n = [norm(x["text"]) for x in self.w]
        self.c = [canon(x["text"]) for x in self.w]

    def occurrences(self, i: int, L: int) -> int:
        p = self.n[i:i + L]
        return sum(1 for j in range(0, i + 1) if self.n[j:j + L] == p)

    def total(self, i: int, L: int) -> int:
        p = self.n[i:i + L]
        return sum(1 for j in range(len(self.n) - L + 1) if self.n[j:j + L] == p)

    def anchor(self, i: int, min_len: int = 2, max_len: int = 4, end: bool = False) -> str:
        """Shortest phrase of spoken words starting at i that is unique; else add #occurrence."""
        if end:                                   # phrase ending at i
            for L in range(min_len, max_len + 1):
                s = max(0, i - L + 1)
                if self.total(s, i - s + 1) == 1:
                    return " ".join(x["text"] for x in self.w[s:i + 1]) + "@end"
            s = max(0, i - max_len + 1)
            return " ".join(x["text"] for x in self.w[s:i + 1]) + f"#{self.occurrences(s, i - s + 1)}@end"
        L = min_len
        while L <= max_len and i + L <= len(self.w):
            if self.total(i, L) == 1:
                return " ".join(x["text"] for x in self.w[i:i + L])
            L += 1
        L = min(max_len, len(self.w) - i)
        k = self.occurrences(i, L)
        phrase = " ".join(x["text"] for x in self.w[i:i + L])
        return phrase if self.total(i, L) == 1 else f"{phrase}#{k}"

    def t(self, i: int) -> float:
        return float(self.w[min(i, len(self.w) - 1)]["start"])


def align(segments: list[dict], S: Spoken) -> list[tuple[int, int]]:
    """Map each script segment to [start, end) word indices, in order (greedy, tolerant to TTS rewording)."""
    spans, cur = [], 0
    for seg in segments:
        toks = [canon(t) for t in seg["text"].split() if canon(t)]
        best, best_i = -1, cur
        for i in range(cur, min(len(S.c), cur + 60)):
            score = sum(1 for k, t in enumerate(toks[:5]) if i + k < len(S.c) and S.c[i + k] == t)
            if score > best: best, best_i = score, i
            if score == min(5, len(toks)): break
        start = best_i if best > 0 else cur
        spans.append([start, None]); cur = start + max(1, len(toks) - 2)
    for k in range(len(spans)):
        spans[k][1] = spans[k + 1][0] if k + 1 < len(spans) else len(S.w)
        if spans[k][1] <= spans[k][0]: spans[k][1] = spans[k][0] + 1
    return [tuple(s) for s in spans]


def _source_text(story: dict) -> str:
    url = story.get("primary_source") or ""
    host = urlparse(url).netloc.replace("www.", "")
    nice = {"nba.com": "NBA.com", "euroleaguebasketball.com": "EuroLeague", "wnba.com": "WNBA.com",
            "fiba.basketball": "FIBA"}.get(host, host)
    d = (story.get("event_date") or story.get("publication_date") or "")[:10]
    return f"Source: {nice}" + (f", {d}" if d else "") if nice else ""


def _label(story: dict) -> str:
    comp = (story.get("league") or story.get("competition") or "").upper()
    team = (story.get("teams") or [""])[0].upper() if story.get("teams") else (story.get("team") or "").upper()
    return " · ".join(x for x in [comp, team] if x)[:42]


def build(plan: dict, words) -> tuple[dict, dict]:
    """plan = {episode, stories:[...], segments:[{story_id, intent, text}], photos?: {slot: {...}}}."""
    S = Spoken(words)
    segs = plan["segments"]
    spans = align(segs, S)
    stories = {s["story_id"]: s for s in plan["stories"]}
    order = list(dict.fromkeys(sg["story_id"] for sg in segs if sg.get("story_id")))
    photos = dict(plan.get("photos") or {})
    slot_of: dict[str, list[str]] = {}
    for k, sid in enumerate(order):
        st = stories.get(sid, {})
        base = f"P{2 * k + 1:02d}"; alt = f"P{2 * k + 2:02d}"
        slot_of[sid] = [base, alt]
        who = ", ".join((st.get("players") or [])[:1] + (st.get("teams") or [])[:1]) or st.get("headline", sid)
        photos.setdefault(base, {"label": f"{who} (current season, vertical)", "status": "PLACEHOLDER"})
        photos.setdefault(alt, {"label": f"{st.get('headline', sid)[:60]} (context / venue)", "status": "PLACEHOLDER"})
    shots, overlays, warnings = [], [], []
    # story start index = first segment of the story
    first_seg = {}
    for k, sg in enumerate(segs):
        if sg.get("story_id") and sg["story_id"] not in first_seg: first_seg[sg["story_id"]] = k
    story_rows = [{"id": "hook", "at": 0, "accent": "#C9A24D"}]
    lead = order[0] if order else None
    hook_txt = " " + norm_text(segs[0]["text"]) + " " if segs and segs[0]["intent"] == "HOOK" else ""
    def first_mention(sid):
        st = stories.get(sid, {}); names = [n.split()[-1] for n in (st.get("players") or [])] + [t.split()[-1] for t in (st.get("teams") or [])]
        pos = [hook_txt.find(" " + norm(n) + " ") for n in names if n and hook_txt.find(" " + norm(n) + " ") >= 0]
        return min(pos) if pos else 10 ** 6
    opener = min(order, key=first_mention) if order and hook_txt else lead
    shots.append({"type": "photo", "at": 0, "photo": {"slot": slot_of[opener][0] if opener else "P01", "focus": [0.5, 0.2],
                                                        "move": "push", "dim": 0.4}})
    hook_end = spans[first_seg[lead]][0] if lead else len(S.w)
    hook_teasers = [sid for sid in sorted(order, key=first_mention) if sid != opener][:2]
    def mention_idx(sid):
        st = stories.get(sid, {}); names = {norm(n.split()[-1]) for n in (st.get("players") or []) + (st.get("teams") or []) if n}
        names |= {norm(t.split()[0]) for t in (st.get("teams") or []) if t}
        return next((i for i in range(spans[0][0] + 1, hook_end) if S.n[i].strip(".,") in names), None)
    for j, sid in enumerate(hook_teasers):
        wi = mention_idx(sid)
        if wi is not None:
            shots.append({"type": "photo", "at": S.anchor(wi), "tr": TRANSITIONS[j % 6], "td": 0.22,
                          "photo": {"slot": slot_of[sid][0], "focus": [0.5, 0.3], "move": MOVES[j % 5], "dim": 0.45}})
    if hook_end - spans[0][0] > 6:
        wi = max(spans[0][0] + 1, hook_end - 5)
        shots.append({"type": "ident", "at": S.anchor(wi), "tr": "slice", "td": 0.26, "ids": [slot_of[s][0] for s in order[:6]]})
    for k, sid in enumerate(order):
        st = stories.get(sid, {})
        si = first_seg[sid]; a, _ = spans[si]
        nxt = spans[first_seg[order[k + 1]]][0] if k + 1 < len(order) else next(
            (spans[j][0] for j, sg in enumerate(segs) if sg["intent"] in ("CONCLUSION", "CTA")), len(S.w))
        at = S.anchor(a); until = S.anchor(nxt) if nxt < len(S.w) else None
        story_rows.append({"id": st.get("key") or sid, "at": at, "accent": st.get("accent", "#C9A24D"),
                           "league": st.get("league") or st.get("competition")})
        shots.append({"type": "photo", "at": at, "tr": TRANSITIONS[(k + 2) % 6], "td": 0.26,
                      "photo": {"slot": slot_of[sid][0], "focus": [0.5, 0.3], "move": MOVES[k % 5], "dim": 0.48}})
        mid = a + (nxt - a) // 2
        if S.t(nxt - 1) - S.t(a) > 4.0 and mid > a + 2:
            shots.append({"type": "photo", "at": S.anchor(mid), "tr": TRANSITIONS[(k + 4) % 6], "td": 0.24,
                          "photo": {"slot": slot_of[sid][1], "focus": [0.5, 0.45], "move": MOVES[(k + 2) % 5], "dim": 0.5}})
        lab = _label(st)
        if lab: overlays.append({"kind": "label", "at": at, **({"until": until} if until else {}), "text": lab})
        src = _source_text(st)
        if src: overlays.append({"kind": "source", "at": at, **({"until": until} if until else {}), "text": src})
        # numbers spoken inside this story → count overlays, one at a time (max 2 graphics on screen with the label)
        nums = []
        for wi in range(a, nxt):
            v = number_value(S.w[wi]["text"])
            if v is None or v in (1,) or (1900 <= v <= 2100): continue
            nxt_word = norm(S.w[wi + 1]["text"]) if wi + 1 < len(S.w) else ""
            if nxt_word == "million": v_disp, suf = v, "M"; nxt_word = ""
            else: v_disp, suf = v, ""
            label = UNIT_LABELS.get(nxt_word, "") if nxt_word else ""
            if nxt_word and not label: label = UNIT_LABELS.get(norm(S.w[wi + 2]["text"]) if wi + 2 < len(S.w) else "", "")
            prev_word = norm(S.w[wi - 1]["text"]) if wi else ""
            if not label and prev_word == "by": label = "POINT WIN"
            if not label: label = ((st.get("teams") or [""])[0] or (st.get("league") or "")).upper()[:24]
            nums.append((wi, v_disp, suf, label))
        for j, (wi, v, suf, label) in enumerate(nums[:3]):
            end = nums[j + 1][0] if j + 1 < min(3, len(nums)) else nxt
            o = {"kind": "count", "at": S.anchor(wi), "y": 380 if j % 2 == 0 else 700, "value": v, "size": 300 if v < 1000 else 180,
                 "dur": 0.45, "label": label or (st.get("headline") or "")[:24].upper()}
            if suf: o["suffix"] = suf
            prev = norm(S.w[wi - 1]["text"]) if wi else ""
            if "$" in S.w[wi]["text"] or prev in ("$",): o["prefix"] = "$"
            if end < len(S.w): o["until"] = S.anchor(end)
            overlays.append(o)
    close_i = next((spans[j][0] for j, sg in enumerate(segs) if sg["intent"] in ("CONCLUSION", "CTA")), None)
    if close_i is not None and close_i < len(S.w):
        cta_i = next((spans[j][0] for j, sg in enumerate(segs) if sg["intent"] == "CTA"), close_i)
        shots.append({"type": "close", "at": S.anchor(close_i), "tr": "whip", "td": 0.24, "ctaAt": S.anchor(cta_i),
                      "ids": [slot_of[s][0] for s in order]})
        story_rows.append({"id": "close", "at": S.anchor(close_i), "accent": "#C9A24D"})
    highlight = sorted({w["text"].strip(".,!?") for w in S.w if number_value(w["text"]) is not None} |
                       {p.split()[-1] for s in plan["stories"] for p in (s.get("players") or [])})
    src = {"v2": True, "episode": plan.get("episode", {}), "fps": 30, "tail": 1.4,
           "captions": {"max_words": 4, "max_chars": 24, "highlight": highlight[:40]},
           "stories": story_rows, "shots": shots, "overlays": overlays,
           "assets": {"photos": photos, "base": plan.get("assets_base", "")}}
    # pacing report
    times = sorted(S.t(0) if s["at"] == 0 else _t_of(S, s["at"]) for s in shots)
    gaps = [round(b - a, 2) for a, b in zip(times, times[1:])]
    rep = {"shots": len(shots), "overlays": len(overlays), "placeholders": sum(1 for p in photos.values() if p.get("status") == "PLACEHOLDER"),
           "max_shot_gap_s": max(gaps) if gaps else None, "mean_shot_s": round(sum(gaps) / len(gaps), 2) if gaps else None,
           "warnings": warnings + ([f"longest shot {max(gaps)} s > 4.5 s: add an alternate photo"] if gaps and max(gaps) > 4.5 else [])}
    return src, rep


def _t_of(S: Spoken, spec: str) -> float:
    m = re.match(r"^(.*?)(?:#(\d+))?(@end)?$", spec)
    p = [norm(t) for t in m.group(1).split()]; occ = int(m.group(2) or 1)
    hits = [i for i in range(len(S.n) - len(p) + 1) if S.n[i:i + len(p)] == p]
    return S.t(hits[occ - 1]) if len(hits) >= occ else 0.0


def segments_from_lines(lines: list, story_ids: list[str]) -> list[dict]:
    """EP001 V002 script.json 'lines' → segments: first line = HOOK, then one story per line, last = CTA."""
    body = [ln[1] if isinstance(ln, list) else ln for ln in lines]
    segs = [{"story_id": None, "intent": "HOOK", "text": body[0]}]
    for sid, txt in zip(story_ids, body[1:1 + len(story_ids)]):
        segs.append({"story_id": sid, "intent": "STORY", "text": txt})
    if len(body) > 1 + len(story_ids):
        segs.append({"story_id": None, "intent": "CTA", "text": body[1 + len(story_ids)]})
    return segs
