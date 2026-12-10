#!/usr/bin/env python3
"""PROJECT ZONE BREAKER (2-1-2 Weak-Side Pin & Skip) - shared edit library (E2A_212_ZONE_BREAKER_MASTER, 2026-12-10).

The three versions (A Aggressive Zone Killer = normal Reel, B Impossible Decision = Trial 1, C Hidden Weakness = Trial 2)
are three INDEPENDENT edit generators (_gen-zb212-{a,b,c}.py) over the SAME validated plays:
  tactical/specs/_gen-zb212.py -> tactical/plays/zb212-three.json / zb212-inside.json (identical until decide = skip)
  tools/zb212_validate.py (61/61) + scripts/test-play.mts (28/28, 31/31).
This module reuses the Triple Impact edit grammar (ti_lib + VISUAL SYSTEM V2 v2_lib) by pointing its play registry at the
zb212 plays, and adds the words loader, the decision-state facts and the version-specific helpers.
Engine coordinates: +x = picture LEFT for yaw 0 (plays are emitted already flipped): O3's corner is engine (+6.85, 1.05)."""
import json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(D, '..', '..', '..'))
TI = os.path.join(D, '..', 'ti')
sys.path.insert(0, TI); sys.path.insert(0, os.path.join(TI, 'v2'))
import ti_lib  # noqa: E402
from ti_lib import (CYAN, GOLD, GREEN, RED, WHITE, YEL, DEF, OFF, ALL, Edit, area, chip, cta, key, logo, pdash, prev, r3, title,  # noqa: E402,F401
                    yroute, glow, trail, ftext, sep, pin, links, pos, dist)

ti_lib.PL.clear(); ti_lib.M.clear()
for k in ('three', 'inside'):
    ti_lib.PL[k] = json.load(open(os.path.join(T, 'tactical', 'plays', f'zb212-{k}.json')))
    ti_lib.M[k] = ti_lib.PL[k]['marks']
PL, M = ti_lib.PL, ti_lib.M
import v2_lib as V  # noqa: E402
from v2_lib import cells, corner_zone, count_ov, droute, mcam, pass_win, ring, shot_space, sub_groups, threat, widx  # noqa: E402,F401

STATE = json.load(open(os.path.join(D, 'PIN_SKIP_DECISION_STATE.json')))
RIM = (0.0, 1.575)
CORNER = (6.85, 1.05)                     # O3's corner (engine)
PIN = (2.403, 2.061)                      # O5's pin spot (engine)
WEAK = (5.2, 2.2)                         # the space behind the zone (weak-side short corner / corner lane)
TY, TS, CY = 135, 92, 245
TIGHT = (0.03, 0.10, 0.15, 0.17)
CHAIN212 = {'groups': [(['X1', 'X2'], '2'), (['X5'], '1'), (['X3', 'X4'], '2')]}


def words(v):
    """the REAL spoken words (Scribe transcript of the uploaded take), shifted by the voice lead (see _voice-zb212.py)"""
    return json.load(open(os.path.join(D, f'zb212{v}.words.json')))


def score(text, fr, to, y=600, size=150):
    return {'type': 'score', 'text': text, 'size': size, 'y': y, 'from': r3(fr), 'to': r3(to)}


def sub_groups3(W):
    """V2 blocks (max 4 words, break at punctuation); a lone word is merged into the previous block (max 5)"""
    g = []
    for k in sub_groups(W):
        if k == 1 and g and g[-1] <= 4:
            g[-1] += 1
        else:
            g.append(k)
    return g


def form212(fr, to, t_b=None, t_c=None, size=2.0):
    """2-1-2 COUNTING: gold bands + floor numbers 2 / 1 / 2 (top pair, the high middle man, the low pair), staggered"""
    groups = [{'ids': ['X1', 'X2'], 'label': '2', 'labelOffset': [0.0, 1.5]},
              {'ids': ['X5'], 'label': '1', 'labelOffset': [1.25, 0.0]},
              {'ids': ['X3', 'X4'], 'label': '2', 'labelOffset': [0.0, -1.25]}]
    st = r3(((t_b or fr + 0.3) - fr))
    return {'type': 'formation', 'groups': groups, 'stagger': st, 'yaw': 0, 'color': GOLD, 'band': 1.2, 'labelSize': size,
            'from': r3(fr), 'to': r3(to)}


def screen_hit(fr, to, color=GOLD):
    """PIN SCREEN IMPACT: a short ring burst on the screener + the defender at the contact (two rings, the defender's red)"""
    return [ring('O5', fr, to, color, False, 1.25), ring('X4', fr, to, RED, False, 1.2)]


def blocked_path(fr, to, color=RED, x4=(1.35, 2.3)):
    """BLOCKED RECOVERY PATH: X4's straight line to the corner (dashed red, predicted), cut by the pin (red X at the screen)"""
    return [{'type': 'route', 'player': 'X4', 't0': 0.0, 't1': 0.1, 'pts': [list(x4), [PIN[0] + 0.1, PIN[1] - 0.05], [CORNER[0] - 0.7, CORNER[1] + 0.3]],
             'color': color, 'dashed': True, 'width': 0.1, 'from': r3(fr), 'to': r3(to)},
            {'type': 'blocked', 'at': [r3(PIN[0] + 0.6), r3(PIN[1] - 0.15)], 'color': color, 'from': r3(fr + 0.25), 'to': r3(to)}]


CORN3 = list(ti_lib.RIM3) + [(7.25, 0.45, 0.0), (7.25, 1.7, 0.0), (7.25, 1.05, 2.0)]   # rim + O3's corner (shooter fully in frame)
