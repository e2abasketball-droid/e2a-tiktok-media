"""Episode builder: stories + script segments + rights-checked assets → episode.src.json (EP001 format) for
tools/weekly/build_episode.py (which resolves the anchors against the real words.json).

    build_src(plan) -> src dict            plan = {"episode": {...}, "stories": [...], "segments": [...] | "script": {...},
                                                   "assets": [...], "words": optional Scribe words for exact pacing}
    build_src_with_report(plan) -> (src, report)
Anchors are unique multi-word spoken phrases taken from the script text (uniqueness verified over the whole script; `#n`
added only when no unique phrase of ≤ 6 words exists). Shot types = template/src/weekly/shots.tsx.
"""
from __future__ import annotations
import re
from urllib.parse import urlparse

from .script import spoken_number_spans, speaking_rate, _tok
from .assets import rights_gate, credit_line

SFX_LIB = "template/public/sfx/e2a"
INDEX_WHOOSH = ["04_deep_whooshes/whoosh_deep_a", "04_deep_whooshes/whoosh_deep_b", "03_quick_whooshes/whoosh_quick_a",
                "03_quick_whooshes/whoosh_quick_air", "03_quick_whooshes/whoosh_quick_b", "08_subtle_transitions/transition_air_pass"]
STOP = {"the", "a", "an", "and", "of", "in", "to", "for", "with", "at", "on", "by", "is", "are", "has", "have", "just", "now",
        "this", "week", "its", "his", "after", "again", "from", "it", "that", "you", "what"}
MIN_GAP_TOKENS = 2


def norm(t: str) -> str:          # identical to tools/weekly/build_episode.py
    return re.sub(r"[^a-z0-9'\-]", "", t.lower().replace("’", "'"))


class Tokens:
    def __init__(self, segments):
        self.raw, self.n, self.seg = [], [], []
        for si, s in enumerate(segments):
            for tok in re.sub(r"\[[^\]]*\]", " ", s["text"]).split():
                if norm(tok):
                    self.raw.append(tok); self.n.append(norm(tok)); self.seg.append(si)

    def count(self, i, L):
        p = self.n[i:i + L]
        return sum(1 for k in range(len(self.n) - L + 1) if self.n[k:k + L] == p)

    def occurrence(self, i, L):
        p = self.n[i:i + L]
        return sum(1 for k in range(0, i + 1) if self.n[k:k + L] == p)

    def anchor(self, i, end=False, min_len=2):
        """Shortest unique phrase starting at token i (or ending at i when end=True)."""
        for L in range(min_len, 7):
            s = i - L + 1 if end else i
            if s < 0 or s + L > len(self.n): continue
            if self.count(s, L) == 1:
                return " ".join(self.raw[s:s + L]) + ("@end" if end else "")
        L = min(3, len(self.n) - i); s = i - L + 1 if end else i
        return " ".join(self.raw[s:s + L]) + f"#{self.occurrence(s, L)}" + ("@end" if end else "")


def _resolve_local(spec, words):
    """Same semantics as build_episode.Resolver, returning None instead of exiting."""
    if isinstance(spec, (int, float)): return float(spec)
    m = re.match(r"^(.*?)(?:#(\d+))?(@end)?([+-]\d+(?:\.\d+)?)?$", spec.strip())
    phrase, occ, end, off = m.group(1), int(m.group(2) or 1), bool(m.group(3)), float(m.group(4) or 0)
    p = [norm(t) for t in phrase.split()]; toks = [norm(w["text"]) for w in words]
    hits = [i for i in range(len(toks) - len(p) + 1) if toks[i:i + len(p)] == p]
    if len(hits) < occ: return None
    i = hits[occ - 1]
    return round((words[i + len(p) - 1]["end"] if end else words[i]["start"]) + off, 3)


def _num_positions(T: Tokens, seg_idx: int) -> list[tuple[int, int, float]]:
    idx = [k for k, s in enumerate(T.seg) if s == seg_idx]
    if not idx: return []
    toks = [T.n[k].strip("'") for k in idx]
    return [(idx[a], idx[b - 1], v) for a, b, v in spoken_number_spans(toks)]


def _usable_assets(assets, stories):
    ev = {s["story_id"]: s.get("event_date") for s in stories}
    by_story, rejected = {}, []
    for a in assets or []:
        if a.get("kind", "photo") not in ("photo", "cutout") or not a.get("file"): continue
        g = rights_gate(a, ev.get(a.get("story_id")))
        if g["publishable"]: by_story.setdefault(a.get("story_id"), []).append(a)
        else: rejected.append({"file": a.get("file"), "reasons": g["reasons"]})
    return by_story, rejected


def _img(a):
    return a["file"] if a else None


def _upper_short(t: str, n: int = 3) -> str:
    return " ".join(t.upper().split()[:n])


def _source_line(story):
    for c in story.get("claims", []):
        u = c.get("primary_source") or (c.get("evidence") or [{}])[0].get("url")
        if u:
            host = urlparse(u).netloc.replace("www.", "")
            return f"{host} · {story.get('event_date') or ''}".strip(" ·")
    return "source register"


def build_src_with_report(plan: dict):
    stories = plan["stories"]
    segs = plan.get("segments") or plan["script"]["segments"]
    ep = dict(plan.get("episode") or {})
    rate = (plan.get("script") or {}).get("speaking_rate_wps") or speaking_rate()["wps"]
    T = Tokens(segs)
    S = {s["story_id"]: s for s in stories}
    order = []
    for sg in segs:
        if sg.get("story_id") in S and sg["story_id"] not in order: order.append(sg["story_id"])
    imgs, rejected = _usable_assets(plan.get("assets"), stories)
    used_img = set()
    def take(sid, exclude=()):
        for a in imgs.get(sid, []):
            if a["file"] not in exclude and a["file"] not in used_img:
                used_img.add(a["file"]); return a
        return (imgs.get(sid) or [None])[0]
    seg_first = {}
    for k, si in enumerate(T.seg): seg_first.setdefault(si, k)
    shots, sfx, warnings = [], [], []    # shots carry "_i" (token index) for ordering/pacing
    def shot(i, d, at=None):
        d = dict(d); d["_i"] = i; d["at"] = at if at is not None else T.anchor(i); shots.append(d); return d
    # ── hook
    hook_si = next((k for k, s in enumerate(segs) if s["intent"] == "HOOK"), None)
    first_story = S[order[0]] if order else {}
    if hook_si is not None:
        nums = _num_positions(T, hook_si)
        big = max(nums, key=lambda x: x[2]) if nums else None
        a0 = take(order[0]) if order else None
        if big and big[2] >= 1000:
            d = {"type": "counter", "prefix": "$" if any("dollar" in T.n[k] for k in range(big[0], min(big[1] + 2, len(T.n)))) else "",
                 "from": 0, "to": int(big[2]), "countEnd": 1.45, "label": _upper_short(" ".join(T.raw[big[1] + 1:big[1] + 3]).strip(",."), 2),
                 "accent": "#C9A24D"}
        elif big:
            d = {"type": "bigNum", "value": big[2], "unit": T.raw[big[1] + 1].strip(",.").upper() if big[1] + 1 < len(T.raw) else "",
                 "sub": first_story.get("headline", ""), "accent": "#C9A24D"}
        else:
            d = {"type": "photo", "title": first_story.get("headline", ""), "kicker": first_story.get("league", ""), "drift": "left",
                 "accent": "#C9A24D"}
        if a0: d.update(img=_img(a0), focus=[0.5, 0.5], credit=credit_line(a0))
        if d["type"] == "photo" and not a0: d = {"type": "bigNum", "value": len(order), "unit": "STORIES", "sub": "THIS WEEK", "accent": "#C9A24D"}
        shot(seg_first[hook_si], d, at=0)
        sfx.append({"at": 0, "id": "01_impacts/impact_hook_sub_a", "gain": -11})
        # teaser clauses
        idx = [k for k, s in enumerate(T.seg) if s == hook_si]
        clause_starts = [idx[j + 1] for j in range(len(idx) - 1) if T.raw[idx[j]].endswith(",")]
        for cs in clause_starts:
            clause = set(T.n[cs:cs + 5]) - STOP
            best, score_ = None, 0
            for sid in order:
                st = S[sid]
                vocab = {norm(w) for x in [*st.get("teams", []), *st.get("players", []), st.get("competition", ""), st.get("league", ""),
                         st.get("headline", "")] for w in x.split()}
                vocab |= {norm(w) for c in st.get("claims", []) for w in (c.get("spoken") or c["text"]).split() if len(w) > 4}
                sc = len(clause & vocab)
                if sc > score_: best, score_ = sid, sc
            if not best: continue
            a = take(best)
            st = S[best]
            if a:
                start = cs + (1 if T.n[cs] in STOP else 0)
                shot(start, {"type": "photo", "img": _img(a), "focus": [0.5, 0.5], "drift": "left" if len(shots) % 2 else "up",
                             "title": _upper_short(st.get("headline", ""), 2), "kicker": (st.get("league") or "").upper(),
                             "accent": st.get("accent", "#C9A24D"), "credit": credit_line(a)})
                sfx.append({"at": shots[-1]["at"] + "-0.08", "id": f"03_quick_whooshes/whoosh_quick_{'a' if len(sfx) % 2 else 'b'}", "gain": -15})
    tr = next((k for k, s in enumerate(segs) if s["intent"] == "TRANSITION" and not s.get("story_id")), None)
    if tr is not None:
        strip = [_img((imgs.get(sid) or [None])[0]) for sid in order]
        shot(seg_first[tr], {"type": "title", "accent": "#C9A24D", "strip": [x for x in strip if x]})
        sfx.append({"at": shots[-1]["at"] + "-0.15", "id": "07_reveals/reveal_bloom", "gain": -13})
    # ── stories
    headers = [{"n": 0, "at": 0, "key": "hook", "accent": "#C9A24D"}]
    impact_budget = 2
    for n, sid in enumerate(order, start=1):
        st = S[sid]; acc = st.get("accent", "#C9A24D")
        sids = [k for k, s in enumerate(segs) if s.get("story_id") == sid]
        index_si = next((k for k in sids if segs[k]["intent"] == "INDEX"), None)
        content = [k for k in sids if segs[k]["intent"] not in ("INDEX", "TRANSITION")]
        if index_si is not None:
            i0 = seg_first[index_si]; anc = T.anchor(i0)
            headers.append({"n": n, "at": anc, "key": st.get("key", f"s{n}"), "league": (st.get("league") or st.get("competition") or "").upper(),
                            "team": (st.get("teams") or [""])[0].upper(), "accent": acc, "headline": st.get("headline", "").upper()})
            shot(i0, {"type": "index", "story": n}, at=anc + "-0.12")
            sfx.append({"at": anc + "-0.15", "id": INDEX_WHOOSH[(n - 1) % len(INDEX_WHOOSH)], "gain": -15 if n % 6 else -14})
        if not content: continue
        c0 = seg_first[content[0]]
        a = take(sid)
        if st.get("map"):
            m = st["map"]
            shot(c0, {"type": "map", "from": m["from"], "to": m["to"], "fromCity": m.get("fromCity", ""), "toCity": m.get("toCity", ""),
                      "title": st.get("headline", "").upper(), "kicker": (st.get("league") or "").upper(), "accent": acc})
        elif a:
            shot(c0, {"type": "photo", "img": _img(a), "focus": [0.5, 0.45], "drift": ["left", "right", "up"][n % 3],
                      "title": _upper_short((st.get("teams") or [st.get("headline", "")])[0], 2), "kicker": st.get("headline", "").upper(),
                      "accent": acc, "credit": credit_line(a), "_open": True})
        else:
            shot(c0, {"type": "rule", "title": st.get("headline", "").upper(), "kicker": (st.get("teams") or [""])[0].upper(),
                      "lines": [], "source": _source_line(st), "accent": acc, "_open": True})
            warnings.append(f"{sid}: no publishable image → text card")
        claims = {c["claim_id"]: c for c in st.get("claims", [])}
        for k in content:
            sg = segs[k]; first_tok = seg_first[k]
            if sg["intent"] == "HUMOR":
                words = sg["text"].rstrip(".!?").upper().split()
                d = {"type": "stamp", "text": " ".join(words[:2]), "sub": " ".join(words[2:]), "accent": acc}
                ai = take(sid, exclude={x.get("img") for x in shots})
                if ai: d.update(img=_img(ai), credit=credit_line(ai))
                shot(first_tok, d)
                sfx.append({"at": shots[-1]["at"], "id": "09_decision_accents/accent_option_2", "gain": -16})
                continue
            nums = [x for x in _num_positions(T, k) if not (1900 <= x[2] <= 2099)]
            val = {}
            for cid in sg.get("claim_ids", []):
                if isinstance(claims.get(cid, {}).get("value"), dict): val.update(claims[cid]["value"])
            kinds = {claims[c].get("kind") for c in sg.get("claim_ids", []) if c in claims}
            def at_num(v):
                for s_, e_, vv in nums:
                    if vv == v: return s_
                return None
            if {"as", "bs"} <= val.keys():
                d = {"type": "score", "a": val.get("a", (st.get("teams") or ["HOME"])[0].upper()), "as": val["as"],
                     "b": val.get("b", (st.get("teams") or ["", "AWAY"])[-1].upper()), "bs": val["bs"], "note": f"{(st.get('league') or '').upper()}",
                     "accent": acc}
                if "margin" in val and at_num(val["margin"]) is not None:
                    d.update(badge=f"+{val['margin']}", badgeAt=T.anchor(at_num(val["margin"]) - 1) if at_num(val["margin"]) > 0 else T.anchor(at_num(val["margin"])))
                if "title" in " ".join(st.get("category", [])) or "champion" in " ".join(st.get("category", [])): d["trophy"] = True
                ai = take(sid, exclude={x.get("img") for x in shots})
                if ai: d.update(img=_img(ai), credit=credit_line(ai))
                target = first_tok
                if first_tok == c0 and st.get("map") and nums: target = max(c0 + 3, nums[0][0] - 1)
                shot(target, d)
            if "fine_usd" in val and at_num(val["fine_usd"]) is not None:
                i = at_num(val["fine_usd"])
                shot(i, {"type": "counter", "prefix": "$", "from": 0, "to": val["fine_usd"], "countEnd": 1.35,
                         "label": st.get("headline", "").upper(), "accent": acc})
                if "picks" in val and at_num(val.get("n_picks", 2)) is not None:
                    j = at_num(val.get("n_picks", 2))
                    later = next((x for x in range(j + 4, len(T.n)) if T.seg[x] == k and T.raw[x].endswith(",")), None)
                    d = {"type": "picks", "years": val["picks"], "accent": acc}
                    if later: d["vanishAt"] = T.anchor(later, end=True) + "-0.05"
                    shot(j, d); sfx.append({"at": shots[-1]["at"], "id": "02_clicks/click_tag_on", "gain": -14})
                    if later: sfx.append({"at": d["vanishAt"], "id": "09_decision_accents/accent_threat", "gain": -16})
                if kinds & {"transaction", "legal"}:
                    tail = [x for x in range(j + 6 if "picks" in val else i + 4, len(T.n)) if T.seg[x] == k and T.n[x] not in STOP]
                    if tail:
                        lines = [claims[c]["text"] for c in sg.get("claim_ids", []) if c in claims][:2]
                        shot(tail[0], {"type": "rule", "title": _upper_short(st.get("headline", ""), 3), "kicker": (st.get("teams") or [""])[0].upper(),
                                       "lines": lines, "source": _source_line(st), "accent": acc})
            if {"rank"} <= val.keys():
                i = at_num(val["rank"])
                d = {"type": "ladder", "name": (st.get("players") or [""])[0].upper(), "from": val.get("from", val["rank"] + 4), "to": val["rank"],
                     "big": f"{val['rank']}TH", "accent": acc}
                ai = (imgs.get(sid) or [None])[0]
                if ai: d.update(img=_img(ai), credit=credit_line(ai))
                if i is not None: d["climbAt"] = T.anchor(i)
                shot(first_tok, d)
                if i is not None: sfx.append({"at": d["climbAt"], "id": "10_musical_resolutions/resolve_hit_a", "gain": -15})
            stat_keys = [x for x in ("pts", "reb", "ast", "blk", "stl") if x in val]
            if len(stat_keys) >= 3:
                stats = []
                for key in stat_keys[:3]:
                    i = at_num(val[key])
                    if i is None: continue
                    stats.append({"v": val[key], "u": key.upper(), "at": T.anchor(i)})
                if stats:
                    stats[-1]["impact"] = True
                    d = {"type": "trio", "stats": stats, "tag": (st.get("teams") or [""])[0].upper(), "accent": acc}
                    ai = (imgs.get(sid) or [None])[0]
                    if ai: d.update(img=_img(ai), credit=credit_line(ai))
                    shot(first_tok, d)
                    if impact_budget: sfx.append({"at": stats[-1]["at"], "id": "01_impacts/impact_hook_sub_b", "gain": -13}); impact_budget -= 1
            elif "pts" in val and at_num(val["pts"]) is not None and "streak" not in val:
                i = at_num(val["pts"])
                shot(i, {"type": "statBig", "value": val["pts"], "unit": "PTS", "sub": (st.get("players") or [""])[0].upper(), "accent": acc})
            if "streak" in val and at_num(val["streak"]) is not None:
                i = at_num(val["streak"])
                start = first_tok if first_tok != c0 and i - first_tok >= MIN_GAP_TOKENS else i
                shot(start, {"type": "streak", "n": val["streak"], "label": "STRAIGHT WINS", "lightAt": T.anchor(i), "accent": acc})
                if "pts" in val and at_num(val["pts"]) is not None:
                    j = at_num(val["pts"]); nm = next((x for x in range(i + 1, j) if T.raw[x][:1].isupper()), j)
                    d = {"type": "statBig", "value": val["pts"], "unit": "PTS", "sub": (st.get("players") or [""])[0].upper(), "accent": acc}
                    ai = (imgs.get(sid) or [None])[0]
                    if ai: d.update(img=_img(ai), credit=credit_line(ai))
                    shot(nm, d)
            if {"value", "record"} <= val.keys():
                i = at_num(val["value"])
                if i is not None:
                    shot(i, {"type": "bigNum", "value": val["value"], "unit": T.raw[i + 1].strip(",.").upper() if i + 1 < len(T.raw) else "",
                             "sub": st.get("headline", "").upper(), "accent": acc})
                rec_seg = next((x for x in range(i + 2 if i is not None else first_tok, len(T.n)) if T.n[x] == "record" and T.seg[x] in sids), None)
                if rec_seg is not None:
                    s0 = next((x for x in range(rec_seg, -1, -1) if x == seg_first.get(T.seg[x])), rec_seg)
                    shot(s0, {"type": "record", "value": val["value"], "record": val["record"], "player": (st.get("players") or [""])[0].upper(),
                              "line": st.get("headline", "").upper(), "accent": acc})
                    sfx.append({"at": shots[-1]["at"], "id": "02_clicks/click_double_select", "gain": -15})
            for key in ("teams", "games"):
                if key in val and at_num(val[key]) is not None:
                    i = at_num(val[key])
                    shot(i, {"type": "bigNum", "value": val[key], "unit": T.raw[i + 1].strip(",.").upper() if i + 1 < len(T.raw) else "",
                             "sub": st.get("headline", "").upper(), "accent": acc})
            if not val and first_tok != c0 and a is not None:
                ai = take(sid, exclude={x.get("img") for x in shots})
                if ai:
                    shot(first_tok, {"type": "photo", "img": _img(ai), "focus": [0.5, 0.4], "drift": "up", "title": _upper_short(st.get("headline", ""), 3),
                                     "accent": acc, "credit": credit_line(ai)})
    # ── close
    cl = next((k for k, s in enumerate(segs) if s["intent"] == "CONCLUSION"), None)
    cta = next((k for k, s in enumerate(segs) if s["intent"] == "CTA"), None)
    if cl is not None:
        anc = T.anchor(seg_first[cl])
        headers.append({"n": len(order) + 1, "at": anc, "key": "close", "accent": "#C9A24D"})
        shot(seg_first[cl], {"type": "montage", "imgs": [_img((imgs.get(sid) or [None])[0]) for sid in order if imgs.get(sid)], "accent": "#C9A24D"}, at=anc)
    if cta is not None:
        shot(seg_first[cta], {"type": "end", "accent": "#C9A24D"})
        sfx.append({"at": shots[-1]["at"], "id": "10_musical_resolutions/resolve_sting_final", "gain": -14})
    # ── order + spacing
    shots.sort(key=lambda d: (d["_i"], 0 if d["type"] == "index" else 1))
    kept, seen = [], set()
    for d in shots:
        if (d["type"], d["at"]) in seen: continue
        seen.add((d["type"], d["at"]))
        if kept and d["at"] != 0:
            gap = d["_i"] - kept[-1]["_i"]
            if kept[-1].get("_open") and d["type"] != "index" and gap <= 2:
                # a specialised shot replaces the generic opener and starts where the opener started
                old = kept.pop(); d["_i"], d["at"] = old["_i"], old["at"]
                warnings.append(f"opener {old['type']} replaced by {d['type']} at '{d['at']}'"); kept.append(d); continue
            if gap < (1 if kept[-1]["type"] == "index" else MIN_GAP_TOKENS):
                warnings.append(f"dropped {d['type']} at '{d['at']}' (too close to {kept[-1]['type']})"); continue
        kept.append(d)
    def base(a):
        return re.match(r"^(.*?)([+-]\d+(?:\.\d+)?)?$", str(a)).group(1)
    valid = {base(h["at"]) for h in headers}
    for d in kept:
        valid.add(base(d["at"]))
        valid |= {base(v) for k, v in d.items() if k.endswith("At") and isinstance(v, str)}
        valid |= {base(x["at"]) for x in d.get("stats", [])}
    sfx = [e for e in sfx if e["at"] == 0 or base(e["at"]) in valid]
    words = plan.get("words")
    times = []
    for d in kept:
        t = _resolve_local(d["at"], words) if words else (0.0 if d["at"] == 0 else d["_i"] / rate)
        times.append(t)
    est_dur = (len(T.n) / rate) + 1.7
    max_sfx = max(8, round(est_dur / 40 * 10))
    if len(sfx) > max_sfx:
        mandatory = [e for e in sfx if e["at"] == 0 or "whoosh_deep" in e["id"] or "resolve_sting" in e["id"]]
        rest = [e for e in sfx if e not in mandatory]
        sfx = mandatory + rest[:max(0, max_sfx - len(mandatory))]
    # captions highlight = every number word spoken
    hl = []
    for a_, b_, v in spoken_number_spans([x.strip("'") for x in T.n]):
        for k in range(a_, b_):
            w = T.n[k].strip("-")
            if w not in hl and w not in ("and",) and not re.fullmatch(r"\d{4}", w): hl.append(w)
    for d in kept: d.pop("_i", None); d.pop("_open", None)
    sfx = [e for k, e in enumerate(sfx) if (e["at"], e["id"]) not in {(x["at"], x["id"]) for x in sfx[:k]}]
    src = {"episode": {"series": "E2A WEEKLY", "number": ep.get("number", "000"), "period": ep.get("period", ""),
                       "slug": ep.get("slug", f"ep{ep.get('number', '000')}"), "handle": ep.get("handle", "@e2a_basketball"), "total": len(order)},
           "fps": 30, "tail": 1.7, "assets": {"base": f"weekly/{ep.get('slug', 'ep' + ep.get('number', '000'))}/"}, "presenter": None,
           "captions": {"max_words": 4, "max_chars": 22, "highlight": hl}, "stories": headers, "shots": kept,
           "sfx": sorted(sfx, key=lambda e: (0 if e["at"] == 0 else 1)), "generator": "e2aweekly.episode v1"}
    # pacing (visual events: shot starts + inner cues)
    ev = sorted(set([t for t in times if t is not None]))
    if words:
        for d in kept:
            for k, v in d.items():
                if k.endswith("At") and isinstance(v, str):
                    t = _resolve_local(v, words); ev.append(t) if t is not None else None
            for s_ in d.get("stats", []):
                t = _resolve_local(s_["at"], words); ev.append(t) if t is not None else None
        ev = sorted(set(ev))
    iv = [round(b - a, 3) for a, b in zip(ev, ev[1:])]
    lens = [round(b - a, 3) for a, b in zip(times, times[1:]) if a is not None and b is not None]
    pacing = {"basis": "words.json" if words else f"estimate @ {rate} wps", "shots": len(kept),
              "mean_shot_sec": round(sum(lens) / len(lens), 2) if lens else None, "max_shot_sec": max(lens) if lens else None,
              "visual_events": len(ev), "mean_change_sec": round(sum(iv) / len(iv), 2) if iv else None,
              "share_changes_0_7_to_1_8": round(sum(0.7 <= x <= 1.8 for x in iv) / len(iv), 2) if iv else None,
              "target": "visual change every 0.7–1.8 s"}
    pacing["status"] = "PASS" if iv and pacing["mean_change_sec"] <= 2.2 and max(iv) <= 4.5 else "WARN"
    anchors = _all_anchors(src)
    uniq = [a for a in anchors if isinstance(a, str) and "#" not in a and not _unique(T, a)]
    report = {"anchors": len(anchors), "non_unique_anchors": uniq, "rejected_assets": rejected, "warnings": warnings,
              "pacing": pacing, "sfx_events": len(sfx), "sfx_cap": max_sfx}
    return src, report


def build_src(plan: dict) -> dict:
    return build_src_with_report(plan)[0]


def _all_anchors(src):
    out = [s["at"] for s in src["stories"]] + [e["at"] for e in src["sfx"]]
    for d in src["shots"]:
        out.append(d["at"])
        out += [v for k, v in d.items() if k.endswith("At")]
        out += [s["at"] for s in d.get("stats", [])]
    return out


def _unique(T: Tokens, spec: str) -> bool:
    m = re.match(r"^(.*?)(?:#(\d+))?(@end)?([+-]\d+(?:\.\d+)?)?$", spec.strip())
    p = [norm(t) for t in m.group(1).split()]
    return sum(1 for k in range(len(T.n) - len(p) + 1) if T.n[k:k + len(p)] == p) == 1
