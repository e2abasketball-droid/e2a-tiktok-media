#!/usr/bin/env python3
"""2-1-2 zone DEFENSE V2 diagnostics (owner brief 2026-11-30 21:26Z: complete biomechanical reconstruction).
Built from the ONE validated V2 possession (tactical/plays/zone212def2.json). No narration, no music, no arrows, no
tactical graphics, no speed ramps inside a segment: only one small label stamp per segment so the reviewer knows the
speed and the angle. Real time first, then x0.5.

  continuous  e2a-defend-212-v2-continuous-possession: the whole possession, ONE stable tactical camera, real time
  A           first rotation (move on the pass): wide real time + x0.5 side view
  B           elite closeout (X1, left wing): overhead, side, low three-quarter, footwork close-up (x0.5 each)
  C           high-post denial (X3 vs O3's flash): real + x0.5
  D           defensive recovery (reversal: X2 steps out, X1 recovers, then the skip): real + x0.5
  E           rebound (shot, box-out, X4 jump + catch + land): continuous SIDE camera, real + x0.5
  corner      corner rotation (X5 closeout, X3 front, X4 rim): real + x0.5, no arrows
  compare-v1 / compare-v2   the same camera on V1 and V2 (1080x960 each, stacked by _compare.sh)
  probe       2-frame stills for the technical preview (stage A)

  python3 tactical/episodes/zone212def2/_diag-zone212def2.py [probe]
"""
import json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "zone212def2.json")))
PLAY1 = json.load(open(os.path.join(T, "tactical", "plays", "zone212def.json")))
PRE, HOLDS = PLAY["v2shift"]["pre"], PLAY["v2shift"]["holds"]
S1 = lambda t: round(t + sum(x for a, x in HOLDS if t >= a), 3)   # V1 engine time -> V2 engine time (spec twin)
END2 = PLAY["duration"]
TAC = {"type": "orbit", "target": [-0.4, 4.6, 0.6], "dist": 21.5, "pitch": 50, "yaw": 0, "fov": 56}     # the tactical view
cam = lambda tx, ty, tz, d, p, y, fov=50: {"type": "orbit", "target": [tx, ty, tz], "dist": d, "pitch": p, "yaw": y, "fov": fov}
# B: X1's closeout spot (4.05, 6.6), shooter O3 (5.2, 6.95)
B_OVER = cam(4.4, 6.6, 0.0, 9.5, 8, 0, 55)
B_SIDE = cam(4.5, 6.7, 0.9, 7.5, 84, -90, 50)
B_LOW = cam(4.4, 6.6, 0.8, 7.0, 76, -140, 52)
B_FEET = cam(4.2, 6.6, 0.25, 4.2, 80, -115, 50)
SIDE_E = cam(0.9, 2.2, 1.3, 8.0, 84, -90, 52)   # rebound: from the left sideline, the jump height reads true


def stamp(text, a, b):
    return {"type": "stamp", "text": text, "tone": "gold", "y": 110, "instant": True, "from": a, "to": b}


def seg(sid, at, a, b, rig, label, speed=1.0, play="P"):
    L = (b - a) / speed
    return {"id": sid, "name": sid, "at": at, "play": play, "remap": [[0, a], [L, b]], "camera": [{"at": 0, "rig": rig}], "ov3": [],
            "screen": [stamp(label, 0, L)] if label else [], "neutral": False}, L


def episode(name, parts, plays=None, stampless=False, v1=False):
    shots, at = [], 0.0
    for i, (a, b, rig, label, sp) in enumerate(parts):
        if not v1:
            # V1 times -> V2 (a segment that spans a V2 real-time hold plays the hold too)
            a, b = S1(a), (S1(b - 1e-6) if b < 19.1 else END2)
        s, L = seg(f"s{i}", at, a, b, rig, None if stampless else label, sp)
        shots.append(s)
        at += L
    return {"episode": {"id": name, "title": name, "fps": 30, "voice": "iq02/voice.mix.wav", "tail": 0.0, "autoSfx": False, "pinV2": True, "env": "cinema",
                        "athleteRenderer": "v33", "words": [{"word": " ", "text": " ", "start": at - 0.05, "end": at - 0.02}], "shots": shots,
                        "plays": plays or {"P": PLAY}}}, at


WIDE_A = cam(-0.8, 5.6, 0.5, 17, 52, 0, 56)
SIDE_A = cam(-0.6, 5.4, 0.9, 13.5, 76, -70, 54)
DIAGS = {
    "e2a-defend-212-v2-continuous-possession": [(-PRE, 19.15, TAC, "V2 · CONTINUOUS POSSESSION · 1.0x", 1.0)],
    "e2a-defend-212-v2-A-first-rotation": [(3.4, 5.95, WIDE_A, "A · FIRST ROTATION · 1.0x", 1.0), (3.8, 5.9, SIDE_A, "A · FIRST ROTATION · x0.5", 0.5)],
    "e2a-defend-212-v2-B-closeout": [(13.9, 16.2, TAC, "B · CLOSEOUT · 1.0x", 1.0), (14.2, 16.1, B_OVER, "B · OVERHEAD · x0.5", 0.5),
                                     (14.2, 16.1, B_SIDE, "B · SIDE · x0.5", 0.5), (14.2, 16.1, B_LOW, "B · LOW 3/4 · x0.5", 0.5),
                                     (14.6, 16.0, B_FEET, "B · FOOTWORK · x0.5", 0.5)],
    "e2a-defend-212-v2-C-high-post-denial": [(9.2, 12.4, cam(0.0, 5.6, 0.5, 13, 54, -20), "C · HIGH-POST DENIAL · 1.0x", 1.0),
                                             (10.4, 12.1, cam(0.0, 5.4, 1.0, 8.0, 74, -35), "C · DENIAL · x0.5", 0.5)],
    "e2a-defend-212-v2-D-recovery": [(12.2, 15.0, TAC, "D · RECOVERY · 1.0x", 1.0), (12.3, 14.4, cam(-0.4, 7.4, 0.8, 11, 66, 20), "D · RECOVERY · x0.5", 0.5)],
    "e2a-defend-212-v2-E-rebound": [(15.5, 18.8, SIDE_E, "E · SHOT · BOX OUT · REBOUND · 1.0x", 1.0), (15.6, 18.4, SIDE_E, "E · REBOUND · x0.5", 0.5)],
    "e2a-defend-212-v2-corner-rotation": [(6.2, 9.2, cam(-3.0, 3.2, 0.4, 14, 56, -40), "CORNER ROTATION · 1.0x", 1.0),
                                          (6.4, 8.6, cam(-3.6, 2.4, 0.8, 10, 70, -60), "CORNER ROTATION · x0.5", 0.5)],
}
CMP = cam(-0.4, 4.7, 0.6, 19.0, 50, 0, 60)


if __name__ == "__main__":
    out = os.path.join(D, "diag")
    os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["probe"]:
        # stage A: 2-frame stills at the moments that matter (engine t, camera)
        P = [(t, r) for t, r in [(4.55, SIDE_A), (4.65, WIDE_A), (7.5, cam(-3.6, 2.4, 0.8, 10, 70, -60)), (11.4, cam(0.0, 5.4, 1.0, 8.0, 74, -35)),
             (15.25, B_SIDE), (15.45, B_LOW), (15.75, B_SIDE), (17.0, SIDE_E), (17.42, SIDE_E), (17.6, SIDE_E), (17.9, SIDE_E), (17.3, TAC)]]
        parts = [(t, t + 2 / 30, rig, None, 1.0) for t, rig in P]
        e, L = episode("probe", parts, stampless=True)
        json.dump(e, open(os.path.join(out, "probe.json"), "w"))
        print("probe", len(P), "stills", round(L, 3))
        sys.exit()
    for name, parts in DIAGS.items():
        cont = name.endswith("continuous-possession")   # engine times already V2 (the whole possession)
        e, L = episode(name, [(0.0, END2, TAC, parts[0][3], 1.0)] if cont else parts, v1=cont)
        json.dump(e, open(os.path.join(out, f"{name}.json"), "w"))
        print(name, round(L, 2), "s")
    # V1 vs V2 on the SAME moments: V2 skips its two real-time holds (one hard cut at V1 6.0 s, both sides)
    bounds = [0.0] + [a for a, _ in HOLDS[1:]] + [19.15]
    for v, pl in (("v1", PLAY1), ("v2", PLAY)):
        parts = [((a if v == "v1" else S1(a)), (b if v == "v1" else S1(a) + (b - a)), CMP, None, 1.0) for a, b in zip(bounds, bounds[1:])]
        e, L = episode(f"compare-{v}", parts, plays={"P": pl}, stampless=True, v1=True)
        json.dump(e, open(os.path.join(out, f"compare-{v}.json"), "w"))
        print(f"compare-{v}", round(L, 2), "s")
    # close-up V1 vs V2 at the two worst V1 moments (V1 engine times): first rotation (split collapse) from the side at
    # x0.5, then shot / box-out / rebound from the side camera of diagnostic E at x0.5
    CLOSE = [(4.0, 5.9, SIDE_A), (15.6, 18.4, SIDE_E)]
    for v, pl in (("v1", PLAY1), ("v2", PLAY)):
        parts = [((a if v == "v1" else S1(a)), (b if v == "v1" else S1(a) + (b - a)), rig, None, 0.5) for a, b, rig in CLOSE]
        e, L = episode(f"compare-close-{v}", parts, plays={"P": pl}, stampless=True, v1=True)
        json.dump(e, open(os.path.join(out, f"compare-close-{v}.json"), "w"))
        print(f"compare-close-{v}", round(L, 2), "s")
