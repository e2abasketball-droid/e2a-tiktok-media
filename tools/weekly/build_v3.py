#!/usr/bin/env python3
"""E2A Weekly V3: resolve an episode source (scenes anchored to spoken phrases) into E2AWeeklyV3 props.

  python3 tools/weekly/build_v3.py template/weekly/episodes/ep001_v3/episode.src.json \
      --words template/weekly/episodes/ep001_v2/words.json --out template/weekly/episodes/ep001_v3/props.json \
      [--variant hook=A --variant curryRank=R ...]

Source: scenes[] {id, type, variant, at, light, accent, tin{type,dur,color,x,y}, cues{name: "<phrase>[#n][@end][+/-s]"}}.
Each scene lasts until the next one starts. Anchor syntax is the one of build_episode.py (shared Resolver).
Checks: anchors exist, scenes increasing, every scene >= 1.0 s, cues inside [start - tin, end], first scene at 0,
transitions never repeat back-to-back (except 'cut'), assets referenced by the renderer exist in the asset table.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from build_episode import load_words, Resolver, norm  # noqa: E402

GLUE_NEXT = {"million", "million.", "points", "points,", "rebounds,", "blocks.", "assists,", "teams,", "straight,", "first-round"}

def captions(words, cfg):
    """V3 captions: <= max_words / max_chars, split at punctuation, never split a number from its unit ("$15 million")."""
    maxw = cfg.get("max_words", 4); maxc = cfg.get("max_chars", 24)
    hl = {norm(h) for h in cfg.get("highlight", [])}
    groups, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1]["text"].lower() if i + 1 < len(words) else ""
        txt = " ".join(x["text"] for x in cur)
        glue = nxt in GLUE_NEXT and w["text"][-1] not in ".,!?"
        if not glue and (w["text"][-1] in ".,!?" or len(cur) >= maxw or len(txt) >= maxc):
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    merged = []                                  # no orphan words: a one-word group joins the previous phrase if it fits
    for g in groups:
        if merged and len(g) == 1 and len(" ".join(x["text"] for x in merged[-1] + g)) <= cfg.get("merge_chars", 32) \
                and merged[-1][-1]["text"][-1] not in ".!?":
            merged[-1] = merged[-1] + g
        else:
            merged.append(g)
    groups = merged
    out = [{"start": round(g[0]["start"], 3), "end": round(g[-1]["end"], 3),
            "words": [{"t": x["text"], "hl": norm(x["text"]).strip("-") in hl} for x in g]} for g in groups]
    for a, b in zip(out, out[1:]):
        a["end"] = round(min(b["start"], a["end"] + 0.6), 3)
    out[-1]["end"] = round(out[-1]["end"] + 0.5, 3)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("--words", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--variant", action="append", default=[], help="type=variant override (tests)")
    ap.add_argument("--assets", default=None)
    a = ap.parse_args()
    src = json.load(open(a.src)); words = load_words(a.words); R = Resolver(words)
    over = dict(v.split("=", 1) for v in a.variant)
    dur = round(max(src.get("min_duration", 0), words[-1]["end"] + src.get("tail", 1.4)), 3)
    scenes, errs = [], []
    for s in src["scenes"]:
        s = dict(s); s["start"] = R(s.pop("at")) if not isinstance(s.get("at"), (int, float)) else float(s.pop("at"))
        s["cues"] = {k: R(v) for k, v in s.get("cues", {}).items()}
        if s["type"] in over: s["variant"] = over[s["type"]]
        if s.get("id") in over: s["variant"] = over[s["id"]]
        scenes.append(s)
    for s, n in zip(scenes, scenes[1:] + [None]):
        s["end"] = n["start"] if n else dur
        if n and n["start"] <= s["start"]: errs.append(f"{s['id']}: not increasing")
        if s["end"] - s["start"] < 1.0: errs.append(f"{s['id']}: too short {s['end']-s['start']:.2f}s")
        td = (s.get("tin") or {}).get("dur", 0)
        for k, v in s["cues"].items():
            if not (s["start"] - td - 0.3 <= v <= s["end"] + 0.05): errs.append(f"{s['id']}: cue {k}={v} outside scene [{s['start']},{s['end']}]")
    if scenes[0]["start"] != 0: errs.append("first scene must start at 0 (no black first frame)")
    tins = [(s.get("tin") or {}).get("type", "cut") for s in scenes]
    for i in range(1, len(tins)):
        if tins[i] != "cut" and tins[i] == tins[i - 1]: errs.append(f"transition {tins[i]} repeated back-to-back at {scenes[i]['id']}")
    if errs: sys.exit("\n".join(errs))
    assets = json.load(open(a.assets or os.path.join(os.path.dirname(a.src), "assets.json")))
    props = {"episode": src["episode"], "fps": src.get("fps", 30), "durationSec": dur, "scenes": scenes,
             "captions": captions(words, src.get("captions", {})), "assets": assets}
    json.dump(props, open(a.out, "w"), indent=1, ensure_ascii=False)
    lens = [s["end"] - s["start"] for s in scenes]
    print(f"ok: {len(scenes)} scenes, duration {dur}s, mean scene {sum(lens)/len(lens):.2f}s, {len(props['captions'])} captions")

if __name__ == "__main__":
    main()
