#!/usr/bin/env python3
"""E2A MDS v1 — density / budget enforcer for a selector output (mds_select.py).

Applies the editing profile budget so restraint is automatic:
  * max simultaneous animated elements (1/3 rule; fewer inside complex explanations)
  * max tactical overlays at once (owner: 2)
  * max titles (ty.*) on screen at once
  * min gap between element entrances (scaled up inside emotional segments = slower)
  * transitions per minute (rolling 60 s window) + minimum spacing between transitions
  * same component back-to-back -> merged into one longer element instead of re-animating
Every kept / dropped / merged decision carries a readable reason. Kept items get motion hints from the profile
(ease token + duration token from template/src/mds/core/tokens.ts).

Usage:
  python3 tools/mds/mds_density.py selection.json --profile tactical [--out timeline.json]
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mds_profiles import load_profile  # noqa: E402

MERGE_WINDOW_S = 1.2  # same component re-triggered within this -> extend instead of re-animate


def _ov(a: dict, b: dict) -> bool:
    return a["t_start"] < b["t_end"] and b["t_start"] < a["t_end"]


def _seg_at(segs: list[dict], t: float, typ: str) -> dict | None:
    for s in segs:
        if s["type"] == typ and s["t_start"] <= t < s["t_end"]:
            return s
    return None


def _subject_key(c: dict):
    dt = c.get("data", {})
    for f in ("subject", "place", "value_text"):
        if dt.get(f):
            return (f, str(dt[f]).lower())
    return None


def _visible(c: dict) -> bool:
    return c["kind"] in ("element", "tactical")


def enforce(sel: dict, profile: dict) -> dict:
    d, tr, mo = profile["density"], profile["transitions"], profile["motion"]
    segs = sel.get("segments", [])
    dur = max(sel.get("duration_s", 0.0), 1.0)
    per_min = tr["per_minute_max"]
    total_tr_cap = max(1, math.ceil(per_min * dur / 60.0)) if dur < 60 else None
    tr_min_spacing = 0.5 * 60.0 / per_min
    kept: list[dict] = []
    dropped: list[dict] = []
    merged: list[dict] = []

    order = sorted(copy.deepcopy(sel["candidates"]), key=lambda c: (-c["priority"], c["t_start"]))
    for c in order:
        t = c["t_start"]
        emo = _seg_at(segs, t, "emotional")
        cpx = _seg_at(segs, t, "complex")
        reason_ctx = []
        if emo:
            reason_ctx.append("emotional segment")
        if cpx:
            reason_ctx.append("complex explanation")

        if c["kind"] == "transition":
            trs = [k for k in kept if k["kind"] == "transition"]
            if c["component_id"] in tr.get("forbidden", []):
                dropped.append({**c, "drop_reason": f"{c['component_id']} forbidden in profile '{profile['id']}'"})
                continue
            near = [k for k in trs if abs(k["t_start"] - t) < tr_min_spacing]
            if near:
                dropped.append({**c, "drop_reason": f"transition {near[0]['component_id']} at {near[0]['t_start']:.2f}s is closer than "
                                                    f"{tr_min_spacing:.1f}s (spacing from {per_min}/min budget)"})
                continue
            win = [k for k in trs if abs(k["t_start"] - t) < 60.0]
            if len(win) >= per_min:
                dropped.append({**c, "drop_reason": f"{per_min} transitions/min budget reached in the 60 s window"})
                continue
            if total_tr_cap is not None and len(trs) >= total_tr_cap:
                dropped.append({**c, "drop_reason": f"video is {dur:.0f}s: max {total_tr_cap} transitions ({per_min}/min pro rata)"})
                continue
            c["keep_reason"] = "within transition budget" + (f" ({', '.join(reason_ctx)})" if reason_ctx else "")
            kept.append(c)
            continue

        # --- visible elements
        # merge: same component, re-triggered shortly after an accepted one -> extend it
        twin = next((k for k in kept if k["component_id"] == c["component_id"] and k["kind"] == c["kind"]
                     and -0.01 <= c["t_start"] - k["t_start"] and c["t_start"] - k["t_end"] <= MERGE_WINDOW_S), None)
        if twin and c["trigger"] not in ("money", "percent", "score", "name"):
            twin["t_end"] = round(max(twin["t_end"], c["t_end"]), 2)
            twin.setdefault("merged_ids", []).append(c["id"])
            twin["text"] = twin["text"] + " / " + c["text"]
            merged.append({**c, "merged_into": twin["id"],
                           "merge_reason": f"same component {c['component_id']} within {MERGE_WINDOW_S}s: one element held longer, not re-animated"})
            continue

        key = _subject_key(c)
        rep_w = d.get("repeat_window_s", 0)
        again = next((k for k in kept if key and _subject_key(k) == key and abs(k["t_start"] - t) < rep_w), None)
        if again:
            dropped.append({**c, "drop_reason": f"'{key[1]}' already shown at {again['t_start']:.2f}s (repeat window {rep_w}s): "
                                                "second mention stays voice-only"})
            continue
        per10 = d.get("max_elements_per_10s")
        if per10:
            win = [k for k in kept if _visible(k) and abs(k["t_start"] - t) < 10.0 and k["trigger"] != "hook"]
            # rolling: count elements in any 10 s window containing t
            starts = sorted([k["t_start"] for k in win] + [t])
            worst = max(sum(1 for u in starts if s0 <= u < s0 + 10.0) for s0 in starts)
            if c["trigger"] != "hook" and worst > per10:
                dropped.append({**c, "drop_reason": f"{per10} graphics per 10 s budget reached (profile '{profile['id']}')"})
                continue
        vis = [k for k in kept if _visible(k) and _ov(k, c)]
        cap = d["max_elements_complex"] if cpx else d["max_simultaneous_animated"]
        if len(vis) >= cap:
            dropped.append({**c, "drop_reason": f"{len(vis)} elements already on screen (cap {cap}"
                                                + (" during a complex explanation" if cpx else ", 1/3 rule") + ")"})
            continue
        if c["kind"] == "tactical":
            tac = [k for k in vis if k["kind"] == "tactical"]
            if len(tac) >= d["max_tactical_overlays"]:
                dropped.append({**c, "drop_reason": f"max {d['max_tactical_overlays']} tactical overlays at once (owner rule)"})
                continue
        if c["component_id"].startswith("ty."):
            tys = [k for k in vis if k["component_id"].startswith("ty.")]
            if len(tys) >= d.get("max_titles_on_screen", 1):
                dropped.append({**c, "drop_reason": "a title is already on screen (one visual idea at a time)"})
                continue
        gap = d["min_gap_s"] * (d.get("emotional_gap_scale", 1.0) if emo else 1.0)
        close = [k for k in kept if _visible(k) and abs(k["t_start"] - t) < gap]
        if close:
            dropped.append({**c, "drop_reason": f"entrance {abs(close[0]['t_start'] - t):.2f}s after {close[0]['component_id']} "
                                                f"(min gap {gap:.2f}s" + (", slower in emotional segment" if emo else "") + ")"})
            continue
        c["keep_reason"] = f"fits budget ({len(vis) + 1}/{cap} on screen" + (f"; {', '.join(reason_ctx)}" if reason_ctx else "") + ")"
        kept.append(c)

    # motion hints from the profile (token names, resolved by the Remotion components)
    durs = mo.get("durations", ["quick", "std", "slow"])
    for k in kept:
        emo = _seg_at(segs, k["t_start"], "emotional")
        k["motion"] = {
            "ease_enter": "calm" if emo else mo["ease"].get("enter", "enter"),
            "ease_exit": mo["ease"].get("exit", "exit"),
            "dur": durs[-1] if (emo or k["trigger"] == "hook" or k["kind"] == "transition") else (durs[0] if k["kind"] == "tactical" else durs[1]),
            "dur_scale": round(mo.get("dur_scale", 1.0) * (1.2 if emo else 1.0), 2),
        }
    kept.sort(key=lambda c: c["t_start"])
    out = {k: v for k, v in sel.items() if k != "candidates"}
    out.update({"schema": "mds-timeline/1", "profile": profile["id"], "timeline": kept,
                "dropped": sorted(dropped, key=lambda c: c["t_start"]), "merged": merged,
                "stats": {"candidates": len(sel["candidates"]), "kept": len(kept), "dropped": len(dropped), "merged": len(merged),
                          "transitions": sum(1 for k in kept if k["kind"] == "transition"),
                          "transitions_per_min": round(60 * sum(1 for k in kept if k["kind"] == "transition") / dur, 2)},
                "violations": check(kept, profile, segs, dur)})
    return out


def check(timeline: list[dict], profile: dict, segs: list[dict], dur: float) -> list[str]:
    """Independent verification of a timeline against the profile (used by tests and by enforce())."""
    d, tr = profile["density"], profile["transitions"]
    V = []
    vis = [c for c in timeline if _visible(c)]
    pts = sorted({c["t_start"] for c in vis})
    for t in pts:
        on = [c for c in vis if c["t_start"] <= t < c["t_end"]]
        cpx = _seg_at(segs, t, "complex")
        cap = d["max_elements_complex"] if cpx else d["max_simultaneous_animated"]
        # entering elements are checked against the cap valid at their entrance
        if len(on) > d["max_simultaneous_animated"] or (cpx and sum(1 for c in on if c["t_start"] == t) and len(on) > cap):
            V.append(f"{t:.2f}s: {len(on)} elements on screen (cap {cap})")
        if sum(1 for c in on if c["kind"] == "tactical") > d["max_tactical_overlays"]:
            V.append(f"{t:.2f}s: > {d['max_tactical_overlays']} tactical overlays")
    trs = sorted(c["t_start"] for c in timeline if c["kind"] == "transition")
    for t in trs:
        if sum(1 for u in trs if t <= u < t + 60) > tr["per_minute_max"]:
            V.append(f"{t:.2f}s: > {tr['per_minute_max']} transitions in 60 s")
    for c in timeline:
        if c["component_id"] in tr.get("forbidden", []):
            V.append(f"{c['t_start']:.2f}s: forbidden {c['component_id']}")
    return V


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("selection")
    ap.add_argument("--profile", help="defaults to the profile recorded in the selection")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    sel = json.loads(pathlib.Path(a.selection).read_text())
    prof = load_profile(a.profile or sel["profile"])
    res = enforce(sel, prof)
    if a.out:
        pathlib.Path(a.out).write_text(json.dumps(res, indent=1, ensure_ascii=False))
    for c in res["timeline"]:
        print(f"KEEP {c['t_start']:6.2f}-{c['t_end']:6.2f} {c['component_id']:<20} {c['reason'][:70]} | {c['keep_reason']}")
    for c in res["dropped"]:
        print(f"DROP {c['t_start']:6.2f}        {c['component_id']:<20} {c['drop_reason']}")
    for c in res["merged"]:
        print(f"MERG {c['t_start']:6.2f}        {c['component_id']:<20} -> {c['merged_into']}")
    print(json.dumps(res["stats"]), "violations:", res["violations"] or "none")
    return 1 if res["violations"] else 0


if __name__ == "__main__":
    sys.exit(main())
