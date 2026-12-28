#!/usr/bin/env python3
"""THE CYLINDER PRINCIPLE - diagnostics reel (no voice, no subtitles, stable cameras, labelled chapters).
  A LEGAL POSITION   overhead: X1 sets (facing + both feet) long before the contact          legal play 1x
  B VERTICAL JUMP    exact side profile, 0.5x: take-off -> landing, cylinder stays gold         legal play
  C LEGAL CONTACT    close, 0.25x: first touch (hand-forearm) then chest-to-chest              legal play
  D ILLEGAL CONTACT  close from the shooting-arm side, 0.25x: X1's left hand on O1's forearm   illegal play
  E CYLINDER TRACK   high 3/4, both cylinders following the feet / heading                      legal play 1x
  F CONTACT TIMING   side, 1x then 0.5x: markers appear on the measured contact frames         both plays
  G CONTINUOUS       opening camera, no slow-motion, no cuts inside each play                   legal then illegal
Numbers on screen come from contacts-{legal,illegal}.json (scripts/qc-cylinder.mts).
  python3 tactical/episodes/cylinder/_gen-diagnostics.py --out props-diag.json"""
import argparse, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(D))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
PL = {k: json.load(open(os.path.join(T, "tactical", "plays", f"cyl-{k}.json"))) for k in ("legal", "illegal")}
CT = {k: json.load(open(os.path.join(D, f"contacts-{k}.json"))) for k in ("legal", "illegal")}
r3 = lambda x: round(x, 3)


def yaw_from(dx, dy):
    return round(math.degrees(math.atan2(-dx, dy)), 2)


orb = lambda tg, dist, pitch, yaw, fov=40: {"type": "orbit", "target": [r3(v) for v in tg], "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
cyl = lambda pl, fr, to, role="defender", **k: {"type": "cylinder", "player": pl, "role": role, "from": r3(fr), "to": r3(to), "fin": 0.0, **k}
contact = lambda at, tone, fr, to: {"type": "contact", "at": at, "tone": tone, "from": r3(fr), "to": r3(to), "fin": 0.0}
chip = lambda text, tone, fr, to, y=200, size=52: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "y": y, "from": r3(fr), "to": r3(to)}
micro = lambda text, fr, to, y=1700: {"type": "micro", "text": text, "y": y, "from": r3(fr), "to": r3(to)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    L, I = CT["legal"], CT["illegal"]
    mk = PL["legal"]["marks"]
    shots, t = [], 0.0

    def add(sid, play, p0, p1, speed, cam, ov3, screen):
        nonlocal t
        d = r3((p1 - p0) / speed)
        shots.append({"id": sid, "name": sid, "at": r3(t), "play": play, "remap": [[0, r3(p0)], [d, r3(p1)]],
                      "camera": [{"at": 0, "rig": cam}], "ov3": ov3, "screen": screen})
        t = r3(t + d)
        return d

    lb = lambda txt: chip(txt, "gold", 0, 99, 150, 46)
    # A legal position (overhead)
    d = add("A_legal_position", "L", 0.6, 2.4, 1.0, orb((0.3, 4.6, 0.9), 9.0, 18, yaw_from(1, 0), 40),
            [cyl("X1", 0, 9, states=[[0, "NEUTRAL"], [2.02, "LEGAL_VERTICALITY"]])],
            [lb("A · LEGAL GUARDING POSITION (ART. 33.3)"),
             micro(f"X1 FACING + BOTH FEET DOWN FOR {L['x1']['setFor_s']} S BEFORE THE FIRST CONTACT · FEET {L['minFootToBasket_m']} M FROM BASKET (OUTSIDE NO-CHARGE SEMICIRCLE)", 0, 99)])
    # B vertical jump (side profile, 0.5x)
    add("B_vertical_jump", "L", 1.8, 2.75, 0.5, orb((0.25, 4.2, 1.3), 6.6, 89, yaw_from(1, 0), 40),
        [cyl("X1", 0, 9, state="LEGAL_VERTICALITY")],
        [lb("B · VERTICAL JUMP (ART. 33.2) · 0.5X"),
         micro(f"TAKE-OFF {L['x1']['takeoff']} S · HORIZONTAL DRIFT TO CONTACT {L['x1']['driftToContact_cm']} CM · HANDS INSIDE THE CYLINDER", 0, 99)])
    # C legal contact (close, 0.25x)
    c0, c1 = L["contact"], L["body"]
    sp = 0.25
    add("C_legal_contact", "L", 2.0, 2.4, sp, orb((0.2, 4.2, 1.7), 4.2, 80, yaw_from(1.0, 0.45), 40),
        [cyl("X1", 0, 9, state="LEGAL_VERTICALITY"),
         contact(c0["at"], "white", (c0["t"] - 2.0) / sp, 9), contact(c1["at"], "gold", (c1["t"] - 2.0) / sp, 9)],
        [lb("C · LEGAL CONTACT · 0.25X"),
         micro(f"FIRST TOUCH {c0['t']} S ATTACKER HAND -> DEFENDER FOREARM (WHITE) · CHEST TO CHEST {c1['t']} S (GOLD) · ATTACKER MOVING INTO A SET, VERTICAL DEFENDER", 0, 99)])
    # D illegal contact (close, from the shooting-arm side, 0.25x)
    c = I["contact"]
    add("D_illegal_contact", "I", 1.75, 2.15, sp, orb((0.15, 4.5, 1.6), 4.2, 82, yaw_from(-1.0, 0.35), 40),
        [cyl("X1", 0, 9, states=[[0, "NEUTRAL"], [c["t"] - 0.02, "ILLEGAL_CONTACT"]]), contact(c["at"], "red", (c["t"] - 1.75) / sp, 9)],
        [{"type": "chip", "text": "D · ILLEGAL CONTACT · 0.25X", "tone": "red", "align": "center", "size": 46, "y": 150, "from": 0, "to": 99},
         micro(f"DEFENDER LEFT HAND ON SHOOTING FOREARM AT {c['t']} S (RELEASE {I['o1']['release']} S) · HAND {I['x1']['handOutside_cm'][0]} CM OUTSIDE HIS CYLINDER · NO VERTICAL JUMP", 0, 99)])
    # E cylinder tracking (high 3/4, both cylinders)
    add("E_cylinder_tracking", "L", 0.0, 3.0, 1.0, orb((0.3, 5.2, 0.9), 10.5, 45, yaw_from(1.0, 0.7), 40),
        [cyl("X1", 0, 9, state="NEUTRAL"), cyl("O1", 0, 9, role="withBall", state="NEUTRAL")],
        [lb("E · CYLINDER TRACKING (FEET + HEADING)"), micro("FOOTPRINT CENTRED ON THE MID-ANKLES, ORIENTED BY THE HIPS · FRONT 0.45 / REAR 0.20 / SIDE 0.42 M (SCALED BY HEIGHT)", 0, 99)])
    # F contact timing (side, 1x then 0.5x)
    for sid, pl, ct, tone in (("F1_timing_legal", "L", L["body"], "gold"), ("F2_timing_illegal", "I", I["contact"], "red")):
        sp2 = 0.5
        add(sid, pl, 1.5, 2.6, sp2, orb((0.25, 4.3, 1.3), 7.0, 85, yaw_from(1, 0), 40),
            [cyl("X1", 0, 9, state="LEGAL_VERTICALITY" if pl == "L" else "ILLEGAL_CONTACT"), contact(ct["at"], tone, (ct["t"] - 1.5) / sp2, 9)],
            [{"type": "chip", "text": f"F · CONTACT TIMING · {'LEGAL' if pl == 'L' else 'ILLEGAL'} · 0.5X", "tone": "gold" if pl == "L" else "red",
              "align": "center", "size": 46, "y": 150, "from": 0, "to": 99},
             micro(f"MARKER APPEARS ON THE MEASURED CONTACT FRAME: {ct['t']} S (PLAY TIME)", 0, 99)])
    # G continuous preview (opening camera, 1x, whole plays)
    cam_a = orb((0.27, 4.45, 1.05), 8.6, 72, yaw_from(1.0, 0.85), 40)
    add("G1_continuous_legal", "L", 0.0, 4.2, 1.0, cam_a, [cyl("X1", 0, 9, state="LEGAL_VERTICALITY")],
        [lb("G · CONTINUOUS PREVIEW · LEGAL · 1X")])
    add("G2_continuous_illegal", "I", 0.0, 3.6, 1.0, cam_a, [cyl("X1", 0, 9, state="ILLEGAL_CONTACT")],
        [{"type": "chip", "text": "G · CONTINUOUS PREVIEW · ILLEGAL · 1X", "tone": "red", "align": "center", "size": 46, "y": 150, "from": 0, "to": 99}])
    for s in shots:  # clamp the 'to' of every overlay to its shot
        d = s["remap"][-1][0]
        for o in s["ov3"] + s["screen"]:
            o["to"] = r3(min(o["to"], d))
    ep = {"id": "e2a-cylinder-principle-v1-diagnostics", "title": "CYLINDER DIAGNOSTICS", "fps": 30, "voice": "cylinder/silence-23.wav",
          "tail": 0, "autoSfx": False, "pinV2": True, "env": "cinema", "athleteRenderer": "v33",
          "words": [{"text": "·", "start": 0.0, "end": t}], "subtitleHide": [[0, t + 1]], "shots": shots,
          "plays": {"L": PL["legal"], "I": PL["illegal"]}}
    json.dump({"episode": ep}, open(a.out, "w"))
    print(json.dumps({"duration": t, "chapters": {s["id"]: s["at"] for s in shots}}, indent=1))


if __name__ == "__main__":
    main()
