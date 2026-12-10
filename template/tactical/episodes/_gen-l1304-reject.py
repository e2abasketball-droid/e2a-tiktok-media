#!/usr/bin/env python3
"""E2A Learn the European Way · Unit 05 · L13.04 REJECTING THE SCREEN (16:9 course video, Tactical3DLandscape).
Owner brief 2026-12-05. Visual continuity with the FBCV Spain PnR educational edition (_gen-fbcv-edu-web.py): same
engine, renderer v33, env cinema, calm stable cameras, one idea per visual, pins/chips/freeze/rewind graphics, but the
E2A identity (default E2A theme, E2A kits, E2A court logo) and English burned-in subtitles + a separate SRT.

  python3 tactical/episodes/_gen-l1304-reject.py [words.json]     -> l1304-reject.json (edit) + l1304-reject.props.json
words.json defaults to l1304/words.json (the real narration once recorded); the animatic uses l1304/words-scratch.json
(synthetic timings from l1304/script.txt, scripts/../l1304/_scratch_words.py). Shots are anchored to unique phrases, so
the same edit re-times itself on the real take.
Plays: A = l1304-r1 (reject, roll, help stays home, layup), B = l1304-r2 (help commits, skip to the corner),
       C = l1304-r3 (drop big, screener relocates), D = l1304-r4 (balanced defender, use the screen).
"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(D, '..', '..')


def orb(target, dist, pitch, yaw, fov=36):
    return {"type": "orbit", "target": target, "dist": dist, "pitch": pitch, "yaw": yaw, "fov": fov}


CAM = {
    'over': orb([-0.6, 5.6, 0], 17.0, 10, 0, 40),          # tactical overhead, basket up (5v5 + spacing)
    'over2': orb([-2.3, 7.3, 0], 10.5, 14, 0, 40),          # tactical overhead, tighter on the ball side
    'high': orb([-1.6, 6.2, 0], 14.5, 40, 0, 38),          # elevated 3/4 from behind the offence
    'close': orb([-2.55, 8.2, 0.7], 7.2, 60, -12, 38),     # close-up behind the handler: hips, feet, change of direction
    'closeX': orb([-2.45, 8.25, 0.6], 6.0, 64, 10, 36),    # close-up on X1 (hips / feet)
    'drive': orb([-2.6, 6.2, 0.6], 9.0, 56, -14, 38),      # behind the handler along the reject lane
    'fin': orb([-1.0, 4.2, 1.0], 11.5, 50, -6, 38),        # 3/4 with the rim and the glass in frame
}


def cam(*keys):
    out = []
    for k in keys:
        rig = CAM[k[1]] if isinstance(k[1], str) else k[1]
        d = {"at": k[0], "rig": rig}
        if len(k) > 2:
            d["ease"] = k[2]
        out.append(d)
    return out


def drift(name, dd=-0.8, dyaw=2, **kw):
    r = dict(CAM[name])
    r.update({"dist": r["dist"] + dd, "yaw": r["yaw"] + dyaw})
    r.update(kw)
    return r


marker = lambda p, f, t, team='attack': {"type": "marker", "player": p, "team": team, "from": f, "to": t}
ring = lambda p, f, t, pulse=False, color=None: {"type": "ring", "player": p, "from": f, "to": t, **({"pulse": True} if pulse else {}), **({"color": color} if color else {})}
pin = lambda p, text, f, t, tone=None, size=30: {"type": "pin", "player": p, "text": text, "from": f, "to": t, "dy": -90, "size": size, **({"tone": tone} if tone else {})}
route = lambda p, t0, t1, f, t, color=None, label=None: {"type": "route", "player": p, "t0": t0, "t1": t1, "from": f, "to": t, "trail": True,
                                                       **({"color": color} if color else {}), **({"label": label} if label else {})}
chip = lambda text, f, t, tone='gold', align='left', y=70, size=34: {"type": "chip", "text": text, "from": f, "to": t, "align": align, "y": y, "size": size, "tone": tone}
freeze = lambda f, t, label="PAUSE": {"type": "freeze", "label": label, "from": f, "to": t}
BLUE = "#8EC5F0"
LANE = [-3.75, 5.9]          # centre of the open reject lane (between X1's right hip and the right sideline area)

shots = []


def shot(id, name, at, play, remap, camera, ov3=(), screen=(), **kw):
    shots.append({"id": id, "name": name, "at": at, "play": play, "remap": remap, "camera": camera,
                  "ov3": list(ov3), "screen": list(screen), "sfx": [], **kw})


# ---------------------------------------------------------------- 01 INTRODUCTION: whole action at real speed, then the title
shot("s1_intro", "01 Introduction", 0, "A", [[0, 0.0], [5.4, 5.4], ["@end", 5.4]],
     cam((0, 'high'), (5.4, drift('high', -1.0, 3), "linear"), ("@end", drift('high', -1.4, 4), "linear")),
     screen=[{"type": "scrim", "opacity": 0.35, "from": "This is called rejecting-0.3", "to": "@end"},
             {"type": "title", "lines": ["REJECTING THE SCREEN"], "gold": [0], "from": "This is called rejecting-0.2", "to": "@end", "y": 380, "size": 96,
              "sub": "Read the defender. Attack the advantage."},
             chip("L13.04 · BALL SCREENS & PICK-AND-ROLL READS", "This is called rejecting-0.2", "@end", tone='gold', align='left', y=60, size=26)])

# ---------------------------------------------------------------- 02 READING THE DEFENDER: tactical replay, freeze on the advantage
shot("s2_read", "02 Reading the defender", "As the screener approaches-0.3", "A",
     [[0, 0.3], ["the ball handler must read>", "screen"], ["If the defender shifts", 1.72], ["shifts too early>", 1.98], ["@end", 1.98]],
     cam((0, 'over2'), ("shifts too early", 'over2'), ("turns their hips+0.3", 'closeX', "inOut"), ("they may leave-0.6", 'closeX'),
         ("the opposite side exposed+0.2", drift('over2', -0.5, 0), "inOut"), ("@end", drift('over2', -0.9, 0), "linear")),
     ov3=[{"type": "screen", "player": "O5", "n": 1, "facing": 0.0, "from": "the screener approaches>", "to": "If the defender shifts"},
          marker("X1", "the ball handler must read", "they may leave", 'defense'),
          {"type": "legLoad", "player": "X1", "leg": "auto", "from": "shifts too early", "to": "turns their hips"},
          {"type": "hipMark", "player": "X1", "from": "turns their hips", "to": "they may leave"},
          {"type": "openSpace", "at": LANE, "r": 1.0, "rx": 2.4, "angle": -1.35, "from": "the opposite side exposed-0.4", "to": "@end"}],
     screen=[freeze("shifts too early>", "@end"),
             chip("EARLY ANTICIPATION", "shifts too early", "turns their hips-0.1", tone='red'),
             chip("HIP POSITION", "turns their hips", "they may leave-0.1", tone='red'),
             chip("OPEN DRIVING LANE", "the opposite side exposed-0.3", "@end", tone='gold')])

# ---------------------------------------------------------------- 03 EXECUTING THE REJECT: real speed, then a slower replay
shot("s3_exec", "03 Execution, real speed", "The ball handler can sell-0.3", "A",
     [[0, 0.9], [2.6, 3.5], ["@end", 3.5]],
     cam((0, 'close'), (1.4, 'close'), (2.6, drift('drive', -0.4, 0), "inOut"), ("@end", drift('drive', -0.8, 0), "linear")),
     screen=[chip("REAL SPEED", 0.15, "@end", tone='gold', align='right', y=60, size=26)])
shot("s3b_slow", "03b Execution, slow replay", "with their eyes-0.2", "A",
     [[0, 1.05], ["controlled dribble>", 2.05], ["Then, with a sharp", 2.08], ["direction and pace>", 2.6], ["they attack the open lane", 2.62],
      ["before the defender can recover>", 3.35], ["@end", 3.45]],
     cam((0, 'close'), ("direction and pace>", 'close'), ("they attack the open lane+0.3", drift('drive', -0.6, 0), "inOut"), ("@end", drift('drive', -1.0, 0), "linear")),
     ov3=[{"type": "legLoad", "player": "O1", "leg": "auto", "from": "Then, with a sharp+0.2", "to": "direction and pace>"},
          route("O1", 2.6, 3.6, "they attack the open lane", "@end")],
     screen=[{"type": "rewind", "label": "REPLAY · 0.4×", "from": 0, "to": 0.6},
             chip("SELL THE SCREEN", 0.7, "controlled dribble>", tone='gold'),
             chip("CHANGE DIRECTION", "Then, with a sharp", "direction and pace>+0.2", tone='gold'),
             chip("EXPLODE INTO SPACE", "they attack the open lane", "@end", tone='gold')])

# ---------------------------------------------------------------- 04 THE SCREENER'S REACTION: two examples, wide
shot("s4_role", "04 Screener reaction", "The screener still has-0.3", "A",
     [[0, 1.5], ["Once the screen is rejected", 2.1], ["Once the screen is rejected", 2.1], ["maintain effective spacing-0.2", 4.3], ["@end", 4.3]],
     cam((0, 'high'), ("@end", drift('high', -0.8, 2), "linear")),
     ov3=[marker("O5", "an important role", "@end"), marker("X5", "an important role", "@end", 'defense'),
          route("O5", 2.62, 4.4, "Once the screen is rejected", "@end", color=BLUE, label="ROLL"),
          {"type": "openSpace", "at": [0.4, 5.0], "r": 1.2, "rx": 1.6, "angle": -0.9, "from": "Once the screen is rejected+0.6", "to": "@end", "color": BLUE}],
     screen=[chip("EXAMPLE A · ROLL INTO AVAILABLE SPACE", "Once the screen is rejected", "@end", tone='blue'),
             pin("X5", "UP ON THE SCREEN", "Once the screen is rejected+0.3", "@end", tone='white', size=26)])
shot("s4b_space", "04b Screener spacing", "maintain effective spacing-0.2", "C",
     [[0, 1.5], ["and relocate", 2.4], ["without interfering", 4.0], ["@end", 4.55]],
     cam((0, 'high'), ("@end", drift('high', -0.8, -2), "linear")),
     ov3=[marker("O5", 0, "@end"), marker("X5", 0, "@end", 'defense'),
          route("O5", 2.62, 3.7, "and relocate", "@end", color=BLUE, label="RELOCATE"),
          route("O1", 2.2, 3.85, "without interfering-0.6", "@end"),
          {"type": "passLane", "src": "O1", "dst": "O5", "from": "without interfering+0.2", "to": "@end"}],
     screen=[chip("EXAMPLE B · MAINTAIN SPACING", 0.1, "@end", tone='blue'),
             pin("X5", "DROP", 0.3, "and relocate", tone='white', size=26)])

# ---------------------------------------------------------------- 05 READING THE HELP DEFENCE: 5v5, two outcomes
shot("s5_ctx", "05 Help context", "But beating the first defender-0.3", "A",
     [[0, 1.9], ["is only the beginning>", 2.75], ["@end", 2.75]],
     cam((0, 'over'), ("@end", drift('over', -0.6, 0), "linear")),
     ov3=[marker(x, 0.2 + 0.15 * i, "@end", 'defense') for i, x in enumerate(["X1", "X2", "X3", "X4", "X5"])],
     screen=[{"type": "legend", "from": 0.2, "to": "@end", "y": 150}])
shot("s5a_home", "05a Help stays home", "If the help stays home-0.2", "A",
     [[0, 2.75], ["attack the rim>", 4.6], ["@end", 4.9]],
     cam((0, 'over'), ("attack the rim", drift('fin', 0.5, 0), "inOut"), ("@end", drift('fin', -0.3, 2), "linear")),
     ov3=[ring("X3", 0, "attack the rim"), ring("X4", 0, "attack the rim"), route("O1", 2.75, 3.9, 0, "@end")],
     screen=[chip("EXAMPLE A · HELP STAYS HOME → FINISH", 0.1, "@end", tone='gold')])
shot("s5b_help", "05b Help commits", "If a second defender commits-0.2", "B",
     [[0, 2.6], ["second defender commits>", 3.62], ["the next advantage", 3.7], ["a pass to an open teammate>", 5.35], ["@end", 5.9]],
     cam((0, 'over'), ("@end", drift('over', -0.8, 0), "linear")),
     ov3=[ring("X4", "second defender commits-0.2", "a pass to an open", True, color="#E0524A"),
          {"type": "passLane", "src": "O1", "dst": "O4", "from": "the next advantage", "to": "a pass to an open teammate>"},
          marker("O4", "a pass to an open", "@end")],
     screen=[chip("EXAMPLE B · HELP COMMITS → FIND THE OPEN PLAYER", 0.1, "@end", tone='gold'),
             pin("X4", "HELP", "second defender commits", "the next advantage+0.6", tone='red', size=28),
             freeze("second defender commits>", "the next advantage")])

# ---------------------------------------------------------------- 06 WHEN NOT TO REJECT: same start, different defence
shot("s6_no", "06 When not to reject", "Rejecting the screen is not always-0.3", "D",
     [[0, 0.3], ["If the defender remains balanced", 1.95], ["the better option-1.6", 2.05], ["the better option-1.55", 2.05], ["@end", 4.9]],
     cam((0, 'over2'), ("@end", drift('over2', -0.6, 0), "linear")),
     ov3=[marker("X1", "If the defender remains balanced", "using the original screen", 'defense'),
          marker("X3", "the opposite driving lane", "using the original screen", 'defense'),
          {"type": "deny", "player": "X3", "toward": LANE, "color": "#FFFFFF", "from": "the opposite driving lane", "to": "using the original screen"},
          route("O1", 2.05, 3.6, "using the original screen", "@end")],
     screen=[freeze("If the defender remains balanced+0.3", "using the original screen-0.1"),
             pin("X1", "BALANCED", "If the defender remains balanced+0.3", "using the original screen", tone='white', size=28),
             pin("X3", "LANE PROTECTED", "the opposite driving lane", "using the original screen", tone='white', size=26),
             chip("USE THE SCREEN", "using the original screen", "@end", tone='gold')])
# comparison: left the overplay (A frozen at the advantage), right the balanced defender (D frozen at the same moment)
CMP = orb([-3.0, 6.9, 0], 9.0, 16, 0, 44)
shot("s6b_cmp", "06b Compare", "the better option>+0.1", "A", [[0, 1.98], ["@end", 1.98]],
     cam((0, CMP), ("@end", CMP)),
     ov3=[{"type": "hipMark", "player": "X1", "from": 0.3, "to": "@end"}, {"type": "openSpace", "at": LANE, "r": 0.9, "rx": 2.2, "angle": -1.35, "from": 0.3, "to": "@end"}],
     split={"play": "D", "remap": [[0, 1.98], ["@end", 1.98]], "camera": cam((0, CMP), ("@end", CMP)),
            "ov3": [{"type": "deny", "player": "X3", "toward": LANE, "color": "#FFFFFF", "from": 0.3, "to": "@end"}], "ratio": 0.5, "dir": "h"},
     screen=[chip("DEFENDER OVERPLAYS → REJECT IF THE LANE IS OPEN", 0.2, "@end", tone='gold', align='left', y=900, size=26),
             chip("DEFENDER STAYS BALANCED → READ THE SCREEN", 0.2, "@end", tone='gold', align='right', y=900, size=26)])

# ---------------------------------------------------------------- 07 KEY TAKEAWAYS: brief images + four steps, final demo, clean end
STEPS = [("01", "READ THE DEFENDER", "Read the defender,"), ("02", "SELL THE SCREEN", "sell the screen,"),
         ("03", "ATTACK THE OPEN SPACE", "attack the open space"), ("04", "READ THE HELP", "and read the help")]
steps = [{"type": "step", "n": i + 1, "text": f"{t}", "from": a, "to": "@end", "y": 330 + 110 * i} for i, (_, t, a) in enumerate(STEPS)]
shot("s7a", "07 Takeaways 1", "Don't reject the screen-0.3", "A", [[0, 1.5], ["Read the defender,", 1.98], ["@end", 1.98]],
     cam((0, 'over2'), ("@end", drift('over2', -0.5, 0), "linear")),
     screen=[{"type": "scrim", "opacity": 0.4, "from": "Read the defender,", "to": "@end"}] + steps[:1])
shot("s7b", "07 Takeaways 2", "sell the screen,-0.1", "A", [[0, 1.2], ["@end", 2.15]], cam((0, 'close'), ("@end", 'close')),
     screen=[{"type": "scrim", "opacity": 0.4, "from": 0, "to": "@end"}] + [dict(s, **{"from": 0}) for s in steps[:1]] + steps[1:2])
shot("s7c", "07 Takeaways 3", "attack the open space-0.1", "A", [[0, 2.3], ["@end", 3.3]], cam((0, 'drive'), ("@end", drift('drive', -0.5, 0))),
     screen=[{"type": "scrim", "opacity": 0.4, "from": 0, "to": "@end"}] + [dict(s, **{"from": 0}) for s in steps[:2]] + steps[2:3])
shot("s7d", "07 Takeaways 4", "and read the help-0.1", "B", [[0, 3.1], ["@end", 3.9]], cam((0, 'over'), ("@end", drift('over', -0.4, 0))),
     screen=[{"type": "scrim", "opacity": 0.4, "from": 0, "to": "@end"}] + [dict(s, **{"from": 0}) for s in steps[:3]] + steps[3:4])
shot("s7e", "07 Final demonstration", "The screen is a tool-0.2", "A", [[0, 0.9], ["@end-2.4", 5.0], ["@end", 5.0]],
     cam((0, 'high'), ("@end", drift('high', -1.0, 3), "linear")),
     screen=[{"type": "scrim", "opacity": 0.8, "from": "@end-2.4", "to": "@end"},
             {"type": "title", "lines": ["E2A BASKETBALL"], "gold": [0], "from": "@end-2.3", "to": "@end", "y": 400, "size": 92, "sub": "LEARN THE EUROPEAN WAY", "noOut": True},
             {"type": "logo", "from": "@end-2.0", "to": "@end", "y": 720, "width": 200}])

GAPS = [("This is called rejecting the screen.", 1.6, "title holds over the finished action"),
        ("the opposite side exposed.", 1.2, "freeze: the open lane"),
        ("before the defender can recover.", 0.9, "the drive finishes"),
        ("the situation,", 0.6, "the roll plays out"),
        ("without interfering with the driving lane.", 0.9, "outlet pass"),
        ("is only the beginning.", 0.4, "the help structure"),
        ("can attack the rim.", 1.0, "the layup"),
        ("a pass to an open teammate.", 1.2, "the catch and the shot"),
        ("may be the better option.", 3.2, "side-by-side comparison"),
        ("and read the help.", 0.6, "steps on screen")]


def main():
    wfile = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, 'l1304', 'words.json')
    ep = {
        "id": "l1304-reject",
        "title": "E2A Learn the European Way · Unit 05 · L13.04 Rejecting the Screen (16:9 course video, not for publication)",
        "fps": 30,
        "voice": "tactical/l1304/voice.wav",
        "preroll": 0.4, "tail": 2.6,
        "gaps": [{"after": a, "sec": s, "why": w} for a, s, w in GAPS],
        "plays": {"A": "l1304-r1", "B": "l1304-r2", "C": "l1304-r3", "D": "l1304-r4"},
        "shots": shots,
        "keywords": [],
        "athleteRenderer": "v33", "env": "cinema", "pinV2": True, "autoSfx": False,
        "subtitleCase": "sentence", "subtitleSize": 40, "subtitleY": 985,
    }
    json.dump(ep, open(os.path.join(D, 'l1304-reject.json'), 'w'), ensure_ascii=False, indent=1)
    words = json.load(open(wfile))
    props = dict(ep)
    props["words"] = words
    props["plays"] = {k: json.load(open(os.path.join(D, '..', 'plays', f'{v}.json'))) for k, v in ep["plays"].items()}
    json.dump({"episode": props}, open(os.path.join(D, 'l1304', 'props.json'), 'w'))
    print('shots', len(shots), 'words', len(words), 'end', round(words[-1]['end'] + ep['tail'], 2))


main()
