#!/usr/bin/env python3
"""Diagnostics for DESTROY THE 2-3 ZONE (owner brief Parts 71-72), built from the validated play only.
ONE render (diag/bsdive23-diagnostics.json) with stamped sections, cut afterwards into one file per diagnostic:
  G  full possession, 1.0x, one stable elevated camera, NO tactical graphics (continuous animation / no-graphics test)
  A  O1 and X5: the nail-gap threat and X5's reaction (x0.5)       B  O4 and X2: the pin (x0.5)
  C  O2, O5 and the back line: backscreen and the timed dive (x0.5) D  the final pass (x0.25)
  E  the finish: catch, gather, layup, landing (x0.5)              F  space reveal: X5's real spot vs the open pocket (x0.5)
  H  graphics tracking: markers, ghost of X5's previous spot, space ring and pass lane bound to the players (x0.5)
  python3 tactical/episodes/bsdive23/_diag-bsdive23.py
"""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
CAN = json.load(open(os.path.join(T, "tactical", "bsdive23", "e2a_bsdive23.json")))
PLAY = json.load(open(os.path.join(T, "tactical", "plays", "bsdive23.json")))
VAL = json.load(open(os.path.join(D, "validation", "bsdive23-validation.json")))
assert VAL["verdict"] == "PASS"
PRE = CAN["coordinates"]["engine_offset_s"]
M = CAN["timeline_owner_s"]
et = lambda t: round(t + PRE, 3)
r3 = lambda x: round(x, 3)
orb = lambda tg, dist, pitch, yaw=0, fov=52: {"type": "orbit", "target": [tg[0], tg[1], 0.6], "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}
WIDE = orb([-0.6, 5.6], 21.5, 56, 0, 56)
CAMS = {"A": orb([-2.4, 4.6], 11.0, 50, -14), "B": orb([-2.6, 6.6], 9.5, 48, -18), "C": orb([-1.6, 2.6], 10.5, 52, -8),
        "D": orb([-2.3, 3.8], 9.5, 55, -16), "E": orb([-0.6, 2.2], 7.5, 34, -14), "F": orb([-1.4, 3.8], 12.0, 60, -8), "H": orb([-1.6, 4.4], 14.0, 58, -10)}
stamp = lambda text, a, b, y=110: {"type": "stamp", "text": text, "tone": "gold", "y": y, "instant": True, "from": r3(a), "to": r3(b)}
pin = lambda p, text, a, b, tone="red": {"type": "pin", "player": p, "text": text, "tone": tone, "from": r3(a), "to": r3(b), "size": 40}
mk = lambda p, a, b: {"type": "marker", "player": p, "team": "attack" if p[0] == "O" else "defense", "from": r3(a), "to": r3(b)}
SECT = [("A", "O1 + X5 · THE TRIGGER", 4.20, 6.00, 0.5, [("O1", "O1", "gold"), ("X5", "X5", "red")]),
        ("B", "O4 + X2 · THE PIN", 3.00, 5.40, 0.5, [("O4", "O4", "gold"), ("X2", "X2", "red")]),
        ("C", "O2 + O5 · BACK LINE", 2.20, 6.40, 0.5, [("O2", "O2", "gold"), ("O5", "O5", "gold"), ("X4", "X4", "red"), ("X5", "X5", "red")]),
        ("D", "THE PASS", 5.30, 6.20, 0.25, [("O1", "O1", "gold"), ("O5", "O5", "gold"), ("X5", "X5", "red")]),
        ("E", "THE FINISH", 5.90, 7.60, 0.5, [("O5", "O5", "gold")]),
        ("F", "SPACE REVEAL", 4.60, 6.30, 0.5, [("X5", "X5", "red"), ("O5", "O5", "gold")]),
        ("H", "GRAPHICS TRACKING", 4.40, 6.40, 0.5, [])]


def main():
    shots, t, cuts = [], 0.0, []
    L = PLAY["duration"]
    shots.append({"id": "G", "name": "G full possession 1.0x", "at": 0.0, "play": "P", "remap": [[0, 0.0], [L, L]], "camera": [{"at": 0, "rig": WIDE}],
                  "ov3": [], "screen": [stamp("DIAG G · FULL POSSESSION · 1.0x · NO GRAPHICS", 0, L)], "neutral": False})
    cuts.append(("G", 0.0, L))
    t = L
    sx = PLAY["marks"]
    for k, lab, a, b, sp, pins in SECT:
        d = (b - a) / sp
        loc = lambda owner: (owner - a) / sp
        scr = [stamp(f"DIAG {k} · {lab} · x{sp}", 0, d)] + [pin(p, txt, 0, d, tone) for p, txt, tone in pins]
        ov = []
        if k == "F":
            ov = [{"type": "openSpace", "at": [-CAN_SPACE[0], CAN_SPACE[1]], "r": 1.0, "color": "#C9A24D", "from": r3(loc(VAL["truth_windows_owner_s"]["space_open"][0][0])), "to": r3(d)}]
        if k == "H":
            g0 = loc(M["x5"])
            ov = [mk("O1", 0, d), mk("X5", 0, d), mk("O5", 0, d), mk("X2", 0, d), mk("X4", 0, d),
                  {"type": "openSpace", "at": [-CAN_SPACE[0], CAN_SPACE[1]], "r": 1.0, "color": "#C9A24D", "from": r3(loc(VAL["truth_windows_owner_s"]["space_open"][0][0])), "to": r3(d)},
                  {"type": "passLane", "src": "O1", "dst": "O5", "color": "#C9A24D", "w": 1.6, "from": r3(loc(M["rel"] - 0.3)), "to": r3(d), "dstAt": et(M["catch"])}]
            scr.append(stamp(f"X5 GHOST FROM {g0:.2f}s", g0, d, 200))
        shots.append({"id": k, "name": f"{k} {lab}", "at": r3(t), "play": "P", "remap": [[0, et(a)], [r3(d), et(b)]], "camera": [{"at": 0, "rig": CAMS[k]}],
                      "ov3": ov, "screen": scr, "neutral": False})
        cuts.append((k, r3(t), r3(t + d)))
        t += d
    ep = {"episode": {"id": "bsdive23-diagnostics", "title": "bsdive23 diagnostics", "fps": 30, "voice": "iq02/voice.mix.wav", "tail": 0.0, "autoSfx": False,
                      "pinV2": True, "env": "cinema", "athleteRenderer": "v33", "words": [{"word": " ", "text": " ", "start": t - 0.05, "end": t - 0.02}],
                      "shots": shots, "plays": {"P": PLAY}}}
    os.makedirs(os.path.join(D, "diag"), exist_ok=True)
    json.dump(ep, open(os.path.join(D, "diag", "bsdive23-diagnostics.json"), "w"))
    json.dump({"cuts": cuts, "total": r3(t)}, open(os.path.join(D, "diag", "cuts.json"), "w"), indent=1)
    print(cuts, round(t, 2))


CAN_SPACE = VAL["space_point"]
if __name__ == "__main__":
    main()
