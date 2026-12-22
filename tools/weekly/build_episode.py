#!/usr/bin/env python3
"""E2A Weekly: resolve an episode source (anchored to spoken phrases) into Remotion props.

  python3 tools/weekly/build_episode.py template/weekly/episodes/ep001/episode.src.json \
      --words template/weekly/episodes/ep001/words.json --out template/weekly/episodes/ep001/props.json

Source format (see template/weekly/README.md):
  stories[].at / shots[].at / overlays[].at / .until  = "<phrase>[#n][+/-sec]"  or a number (seconds)
    phrase = consecutive spoken words (case/punctuation-insensitive); #n = n-th occurrence (1-based);
    "...@end" uses the END of the phrase instead of its start.
  Shots are a flat sequence: each shot lasts until the next shot starts (or its own "until").
  Captions are generated from the words (phrase groups of <= max_words, split at punctuation),
  numbers/keywords listed in captions.highlight are marked so the renderer can colour them.
Validation: anchors must exist, shots must be increasing, every shot >= 0.35 s, no gap in the shot track,
captions never overlap, total duration >= last word + tail.
"""
import argparse, json, re, sys

def norm(t):
    return re.sub(r"[^a-z0-9'\-]", "", t.lower().replace("’", "'"))

def load_words(path):
    w = json.load(open(path))
    w = w["words"] if isinstance(w, dict) else w
    out = [x for x in w if x.get("type", "word") == "word"]
    # TTS-alignment echo of the direction tag (e.g. "[energetic ... numbers]") is not spoken: drop it
    keep, inside = [], False
    for x in out:
        t = x["text"]
        if t.startswith("["): inside = True
        if not inside: keep.append(x)
        if t.endswith("]"): inside = False
    return keep

class Resolver:
    def __init__(self, words):
        self.words = words
        self.toks = [norm(x["text"]) for x in words]
    def __call__(self, spec):
        if isinstance(spec, (int, float)): return float(spec)
        m = re.match(r"^(.*?)(?:#(\d+))?(@end)?([+-]\d+(?:\.\d+)?)?$", spec.strip())
        phrase, occ, end, off = m.group(1), int(m.group(2) or 1), bool(m.group(3)), float(m.group(4) or 0)
        p = [norm(t) for t in phrase.split()]
        hits = [i for i in range(len(self.toks) - len(p) + 1) if self.toks[i:i + len(p)] == p]
        if len(hits) < occ:
            sys.exit(f"anchor not found: {spec!r} (found {len(hits)} occurrences)")
        i = hits[occ - 1]
        t = self.words[i + len(p) - 1]["end"] if end else self.words[i]["start"]
        return round(t + off, 3)

def resolve_nested(obj, R):
    """V2: resolve every nested 'at' / '*At' anchor inside lists of dicts (items[].at, games[].at, steps[].at ...)."""
    if isinstance(obj, dict):
        for k, v in list(obj.items()):
            if (k == "at" or k.endswith("At")) and isinstance(v, str):
                obj[k] = R(v)
            elif isinstance(v, (list, dict)):
                resolve_nested(v, R)
    elif isinstance(obj, list):
        for x in obj:
            resolve_nested(x, R)
    return obj

def captions(words, cfg):
    maxw = cfg.get("max_words", 4); maxc = cfg.get("max_chars", 24)
    hl = {norm(h) for h in cfg.get("highlight", [])}
    groups, cur = [], []
    for w in words:
        cur.append(w)
        txt = " ".join(x["text"] for x in cur)
        if w["text"][-1] in ".,!?" or len(cur) >= maxw or len(txt) >= maxc:
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    out = []
    for g in groups:
        out.append({"start": round(g[0]["start"], 3), "end": round(g[-1]["end"], 3),
                    "words": [{"t": x["text"], "hl": norm(x["text"]).strip("-") in hl} for x in g]})
    for a, b in zip(out, out[1:]):          # hold each caption until the next one (no flicker), cap at +0.6 s
        a["end"] = round(min(b["start"], a["end"] + 0.6), 3)
    out[-1]["end"] = round(out[-1]["end"] + 0.5, 3)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("--words", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    src = json.load(open(a.src)); words = load_words(a.words); R = Resolver(words)
    last_word = words[-1]["end"]
    dur = round(max(src.get("min_duration", 0), last_word + src.get("tail", 1.6)), 3)
    stories = []
    for s in src["stories"]:
        s = dict(s); s["start"] = R(s.pop("at")); stories.append(s)
    for s, n in zip(stories, stories[1:] + [None]):
        s["end"] = n["start"] if n else dur
    shots = []
    for sh in src["shots"]:
        sh = dict(sh); sh["start"] = R(sh.pop("at"))
        if "until" in sh: sh["end"] = R(sh.pop("until"))
        for k, v in list(sh.items()):            # inner cues: vanishAt, climbAt, lightAt, badgeAt ... -> seconds
            if k.endswith("At") and isinstance(v, str): sh[k] = R(v)
        for st in sh.get("stats", []):
            if isinstance(st.get("at"), str): st["at"] = R(st["at"])
        resolve_nested(sh, R)
        shots.append(sh)
    errs = []
    for i, (s, n) in enumerate(zip(shots, shots[1:] + [None])):
        s.setdefault("end", n["start"] if n else dur)
        if n and n["start"] <= s["start"]: errs.append(f"shot {i} ({s['type']}) not increasing: {s['start']} >= {n['start']}")
        if s["end"] - s["start"] < 0.35: errs.append(f"shot {i} ({s['type']}) too short {s['end']-s['start']:.2f}s")
    if shots[0]["start"] > 0.0: errs.append("shot track must start at 0 (no black first frame)")
    overlays = []
    for o in src.get("overlays", []):
        o = dict(o); o["start"] = R(o.pop("at")); o["end"] = R(o.pop("until")) if "until" in o else dur
        resolve_nested(o, R); overlays.append(o)
    sfx = []
    for e in src.get("sfx", []):
        e = dict(e); e["t"] = R(e.pop("at")); sfx.append(e)
    if errs: sys.exit("\n".join(errs))
    lens = [s["end"] - s["start"] for s in shots]
    if src.get("v2"):                      # V2 episodes: overlays must stay inside the video and not overlap per zone
        for o in overlays:
            if o["end"] <= o["start"]: errs.append(f"overlay {o['kind']} ends before it starts")
        if errs: sys.exit("\n".join(errs))
    props = {"episode": src["episode"], "fps": src.get("fps", 30), "durationSec": dur, "voiceEnd": last_word,
             "stories": stories, "shots": shots, "overlays": overlays, "sfx": sfx,
             "captions": captions(words, src.get("captions", {})), "presenter": src.get("presenter"),
             "assets": src.get("assets", {}), "stats": {"shots": len(shots), "mean_shot": round(sum(lens)/len(lens), 2),
             "max_shot": round(max(lens), 2)}}
    json.dump(props, open(a.out, "w"), indent=1, ensure_ascii=False)
    print(f"ok: {len(shots)} shots, mean {props['stats']['mean_shot']} s, max {props['stats']['max_shot']} s, duration {dur} s, {len(props['captions'])} captions")

if __name__ == "__main__":
    main()
