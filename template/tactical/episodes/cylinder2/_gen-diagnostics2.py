#!/usr/bin/env python3
"""THE CYLINDER PRINCIPLE V2 - diagnostics reel (no voice, no subtitles, labelled chapters, cyl2-* plays).
  A LEGAL NO GRAPHICS     stable side camera (shooting-arm side), whole legal play, 1x then 0.5x around contact
  B ILLEGAL NO GRAPHICS   same camera, whole illegal play, 1x then 0.5x
  C SIDE BY SIDE          split, legal top / illegal bottom, same camera, play-time synced (shared base until 1.76 s)
  D CONTACT TRACKING      tight on the arm, 0.25x: red path of X1's left hand, marker on the measured contact point
  E CYLINDER STATES       V2 visualizer: REVEALING -> NEUTRAL -> LEGAL (legal play) / breach on the illegal play
  F CONTINUOUS            opening camera, no slow motion, no cuts inside each play
Numbers come from episodes/cylinder/contacts2-{legal,illegal}.json (scripts/qc-cylinder.mts).
  python3 tactical/episodes/cylinder2/_gen-diagnostics2.py --out props-diag.json"""
import argparse, json, math, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
PL = {k: json.load(open(os.path.join(T, "tactical", "plays", f"cyl2-{k}.json"))) for k in ("legal", "illegal")}
CT = {k: json.load(open(os.path.join(T, "tactical", "episodes", "cylinder", f"contacts2-{k}.json"))) for k in ("legal", "illegal")}
r3 = lambda x: round(x, 3)
yaw_from = lambda dx, dy: round(math.degrees(math.atan2(-dx, dy)), 2)
orb = lambda tg, dist, pitch, yaw, fov=40: {"type": "orbit", "target": [r3(v) for v in tg], "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
cyl = lambda pl, fr, to, role="defender", **k: {"type": "cylinder", "style": "v2", "player": pl, "role": role, "from": r3(fr), "to": r3(to), "fin": 0.0, **k}
contact = lambda at, tone, fr, to: {"type": "contact", "at": at, "tone": tone, "from": r3(fr), "to": r3(to), "fin": 0.0}
chip = lambda text, tone="gold", y=150, size=46: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "y": y, "from": 0, "to": 99}
micro = lambda text, y=1700: {"type": "micro", "text": text, "y": y, "from": 0, "to": 99}
SIDE = orb((0.25, 4.35, 1.3), 7.2, 86, yaw_from(-1, 0.15), 40)
TIGHT = orb((0.15, 4.45, 1.65), 3.6, 84, yaw_from(-1, 0.05), 40)
SPLITC = orb((0.25, 4.35, 1.4), 5.0, 86, yaw_from(-1, 0.15), 40)
OPEN = orb((0.25, 4.5, 1.3), 6.4, 82, yaw_from(-0.8, 1.0), 40)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice", default="cylinder2/silence-diag.wav")
    a = ap.parse_args()
    L, I = CT["legal"], CT["illegal"]
    shots, t = [], 0.0

    def add(sid, play, segs, cam, ov3, screen, split=None):
        """segs = [(p0, p1, speed), ...] play-time segments played back to back"""
        nonlocal t
        rm, lt = [], 0.0
        for p0, p1, sp in segs:
            if not rm or rm[-1][1] != r3(p0):
                rm.append([r3(lt), r3(p0)])
            lt += (p1 - p0) / sp
            rm.append([r3(lt), r3(p1)])
        d = r3(lt)
        s = {"id": sid, "name": sid, "at": r3(t), "play": play, "remap": rm, "camera": [{"at": 0, "rig": cam}], "ov3": ov3, "screen": screen}
        if split:
            s["split"] = {**split, "remap": rm}
        shots.append(s)
        t = r3(t + d)

    BR = {"at": 1.93, "z": round(I["contact"]["at"][2], 2), "span": 0.1}
    add("A_legal_no_graphics", "L", [(0.0, 1.8, 1.0), (1.8, 2.7, 0.5), (2.7, 4.2, 1.0)], SIDE, [],
        [chip("A · LEGAL BRANCH · NO GRAPHICS · 1X / 0.5X AROUND CONTACT"),
         micro(f"X1 SET {L['x1']['setFor_s']} S BEFORE CONTACT · TAKE-OFF {L['x1']['takeoff']} S · FIRST TOUCH {L['contact']['t']} S · CHEST {L['body']['t']} S")])
    add("B_illegal_no_graphics", "I", [(0.0, 1.8, 1.0), (1.8, 2.5, 0.5), (2.5, 3.6, 1.0)], SIDE, [],
        [chip("B · ILLEGAL BRANCH · SAME CAMERA · NO GRAPHICS", "red"),
         micro(f"X1 LEFT HAND ON THE SHOOTING FOREARM {I['contact']['t']} S · RELEASE {I['o1']['release']} S · NO JUMP")])
    add("C_side_by_side", "L", [(0.6, 1.7, 1.0), (1.7, 2.6, 0.4), (2.6, 3.4, 1.0)], SPLITC, [],
        [chip("C · LEGAL (TOP) VS ILLEGAL (BOTTOM) · SAME PLAY TIME", y=120, size=40),
         micro("IDENTICAL UNTIL 1.76 S (CONTACT_SCENARIO_BASE) · ONLY THE DEFENDER DIVERGES", 1850)],
        split={"play": "I", "camera": [{"at": 0, "rig": SPLITC}], "ov3": [], "ratio": 0.5, "seam": "brand"})
    cI = I["contact"]
    add("D_contact_tracking", "I", [(1.7, 2.25, 0.25)], TIGHT,
        [{"type": "limbTrail", "player": "X1", "joint": "hand", "side": 0, "t0": 1.7, "color": "#E5483A", "width": 0.02, "onTop": True, "from": 0, "to": 99, "fin": 0},
         {"type": "limbTrail", "player": "O1", "joint": "wrist", "side": 1, "t0": 1.7, "color": "#FFFFFF", "width": 0.012, "onTop": True, "from": 0, "to": 99, "fin": 0},
         contact(cI["at"], "red", (cI["t"] - 1.7) / 0.25, 99)],
        [chip("D · CONTACT TRACKING · 0.25X", "red"),
         micro(f"RED = X1 LEFT HAND PATH · WHITE = O1 SHOOTING WRIST · MARKER AT THE MEASURED CONTACT POINT ({cI['t']} S) · GEOMETRIC PROXIMITY, NOT PHYSICS")])
    add("E1_cylinder_legal", "L", [(0.0, 3.0, 0.8)], OPEN,
        [cyl("X1", 0, 99, states=[[0, "REVEALING"], [1.2, "NEUTRAL"], [2.0, "LEGAL_VERTICALITY"]], reveal=1.0),
         cyl("O1", 0, 99, role="withBall", state="NEUTRAL")],
        [chip("E · CYLINDER V2 · REVEAL > NEUTRAL > LEGAL"), micro("THIN CONTOUR · 4 VERTICAL LINES · LOW-OPACITY SURFACE · FOLLOWS FEET + HIPS")])
    add("E2_cylinder_illegal", "I", [(0.8, 2.6, 0.6)], OPEN, [cyl("X1", 0, 99, state="NEUTRAL", breach=BR), contact(cI["at"], "red", (cI["t"] - 0.8) / 0.6, 99)],
        [chip("E · ILLEGAL: CYLINDER STAYS WHITE, RED BREACH ONLY", "red"), micro("RED ARC + RING SEGMENT WHERE THE ARM LEAVES THE CYLINDER")])
    add("F1_continuous_legal", "L", [(0.0, 4.2, 1.0)], OPEN, [], [chip("F · CONTINUOUS · LEGAL · 1X")])
    add("F2_continuous_illegal", "I", [(0.0, 3.6, 1.0)], OPEN, [], [chip("F · CONTINUOUS · ILLEGAL · 1X", "red")])
    for s in shots:
        d = s["remap"][-1][0]
        for o in s["ov3"] + s["screen"]:
            o["to"] = r3(min(o["to"], d))
    ep = {"id": "e2a-cylinder-principle-v2-diagnostics", "title": "CYLINDER V2 DIAGNOSTICS", "fps": 30, "voice": a.voice,
          "tail": 0, "autoSfx": False, "pinV2": True, "env": "cinema", "athleteRenderer": "v33",
          "words": [{"text": "·", "start": 0.0, "end": t}], "subtitleHide": [[0, t + 1]], "shots": shots,
          "plays": {"L": PL["legal"], "I": PL["illegal"]}}
    json.dump({"episode": ep}, open(a.out, "w"))
    print(json.dumps({"duration": t, "chapters": {s["id"]: s["at"] for s in shots}}, indent=1))


if __name__ == "__main__":
    main()
