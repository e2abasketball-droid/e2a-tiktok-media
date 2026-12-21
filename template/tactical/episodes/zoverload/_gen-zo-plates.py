#!/usr/bin/env python3
"""ZONE OVERLOAD V001 - 3D plates (owner brief 21 Dec 2026). Engine, characters, arena and palette of THE LAST MAN V003 (Tactical3D,
v33 athletes, look2, stable overlay keys). Plays zo-main / zo-stay (plays_zo.py, tools/zo_validate.py PASS).
One visual idea at a time (E2A Visual Standard v1, max 2 tactical overlays per beat). Colour code: GOLD = the attackers who
create the advantage (screeners, runner); WHITE = the ball handler / context; CYAN = the low defender whose choice creates the
read; CORAL = a defender beaten by a screen (never red: red is only for defensive errors); soft BLUE = zone coverage.
Constant orientation: always seen from half court looking at the basket (yaw 0 +- 25), left = left of the board.

Beats (edit time of the master, hook A; zo_edit.BODY_AT):
  h1  0.00-2.55  HOOK: the 2-3 perfectly organised (frozen), five defenders lit one by one, live zone structure lines
  h2  2.55-5.25  HOOK: cut to a preview of the free finish (rim cam), the three-point line traced on "single three", then the
                 finish INSIDE lit (no movement that creates it is shown yet)
  s1  5.25-9.78  STEP-UP: O2 sets on the top-left defender, O1 comes off it to the outside, X1 hits the screen (coral)
  s2  9.78-11.68 FORCE THE HELP: push-in + slow motion on the low defender X3 (cyan) leaving his spot
  s3 11.68-17.60 DOUBLE PIN: X3 arrives on the ball, his spot opens (gap), the bigs pin X5 and X4 (two independent pulses),
                 the low-line coverage (soft blue) stretches away from the rim
  s4 17.60-19.30 THE DETAIL: low baseline camera, O3 out of the defence's focus (everybody looks at the ball)
  s5 19.30-23.90 ATTACK BEHIND THE ZONE: the runner's route under both pins, open space lit near the rim, the pass
  s6 23.90-27.30 WIDE OPEN: freeze on the catch (space + distances), then the finish from a rim camera
  s7 27.30-31.80 READ 2: the low defender stays home -> the guard keeps attacking the gap (pull-up two)
  s8 31.80-34.78 BEFORE / AFTER: the organised 2-3, then the same defenders after three screens and a cut (where they stood)
  s9 34.78-38.60 LOOP: back to the organised 2-3 with the hook camera (last frame = first frame)
  python3 tactical/episodes/zoverload/_gen-zo-plates.py --out /tmp/zo/plates.json --meta-out /tmp/zo/plates-meta.json
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pointguard', 'v3'))
from zo_lib import M, PL, ALL, r3, key, fixed, inv, episode, ring, pass_arrow, WHITE, GOLD  # noqa: E402
import pg3_fx as FX  # noqa: E402
import zo_edit as ED  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.97, 'fog': [44, 120]}
RIM = (0.0, 1.575, 3.05)
SAFE_W = (0.03, 0.03, 0.17, 0.16)
SAFE_T = (0.05, 0.05, 0.16, 0.2)
CYAN, NAVY, CORAL, BLUE = '#5FD3E6', '#0B1C3D', '#FF6B57', '#6EC6F2'
Mm, Ms = M['M'], M['S']
W = ED.wt
assert ED.HOOK == 'A', 'plates are built on the master timeline (hook A); B / C re-time the cinematic layer'
E = lambda p: [r3(-p[0]), r3(p[1])]          # coach frame -> engine frame (x mirrored)
DEFS = ['X1', 'X2', 'X3', 'X4', 'X5']
LOW = ['X3', 'X5', 'X4']
PW = float(os.environ.get('ZO_PW', '40'))


def cam(pk, ids, pts, yaw=0, pitch=42, fov=40, safe=SAFE_W, dmin=7.0):
    return fixed(pk, ids, pts, yaw=yaw, pitch=pitch, fov=fov, safe=safe, dmin=dmin, dmax=60.0, extra=[RIM])


def remap(anchors):
    return [[r3(a), r3(b)] for a, b in anchors]


def gold(p, a, b, size=0.9):
    return dict(ring(p, a, b, color=GOLD, size=size), edge=True, lite=False)


def cyan(p, a, b):
    return dict(ring(p, a, b, color=CYAN, size=0.9), edge=True, lite=False)


def coral(p, a, b):
    return dict(ring(p, a, b, color=CORAL, size=0.85), edge=True, lite=False)


def white(p, a, b, size=0.85):
    return FX.def_mark(p, a, b, white=True, size=size)


def pulse(p, a, b):
    return {'type': 'ring', 'player': p, 'size': 0.95, 'color': GOLD, 'edge': True, 'pulse': True, 'from': r3(max(0.0, a)), 'to': r3(b)}


def run(p, t0, t1, fr, to, color, w=0.2, consume=True):
    """SHORT route drawn ahead of the player and eaten as he runs it (never left across the floor)"""
    return {'type': 'arrow3d', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'width': w, 'draw': 0.3, 'consume': consume,
            'from': r3(max(0.0, fr)), 'to': r3(to)}


def links(a, b, opacity=0.9, hull=False):
    return {'type': 'zoneLinks', 'chains': [['X1', 'X2'], ['X3', 'X5', 'X4']], 'links2': [['X1', 'X3'], ['X2', 'X4']], 'color': WHITE,
            'width': 0.06, 'gap': 0.5, 'opacity': opacity, **({'hull': True, 'hullIds': ['X1', 'X2', 'X4', 'X5', 'X3']} if hull else {}),
            'from': r3(max(0.0, a)), 'to': r3(b)}


def cells(a, b, ids=LOW, stagger=0.0, opacity=0.32):
    return {'type': 'respCells', 'ids': ids, 'color': BLUE, 'opacity': opacity, 'stagger': stagger, 'gap': 0.12,
            'from': r3(max(0.0, a)), 'to': r3(b)}


def screen_mk(p, a, b):
    return dict(FX.screen(p, a, b))


def pinS(p, text, a, b, tone='gold', size=34, dy=-46, z=2.0):
    return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(max(0.0, a)), 'to': r3(b), 'size': size, 'z': z, 'dy': dy}


def build(look=None):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, rm, camk, ov3, scr=()):
        d = r3(e1 - e0)
        assert abs(cur[0] - e0) < 0.02, ('timeline gap', sid, cur[0], e0)
        spd = []
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or 0.2 - 1e-6 <= s <= 1.2 + 1e-6, ('speed', sid, round(s, 3), a, b)
            spd.append(r3(s))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        assert rm[-1][1] <= PL[pk]['duration'] + 1e-6, ('past the play end', sid, rm[-1][1], PL[pk]['duration'])
        rm[-1][0] = d
        ov = [o for o in ov3 if o is not None and o['to'] > o['from'] + 0.05]
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': camk,
                      'ov3': ov, 'screen': list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'play': pk, 'remap': rm, 'speeds': spd,
                    'fx': [o['type'] for o in ov]})
        cur[0] = r3(cur[0] + d)

    L = lambda rm, pt: r3(inv(rm, pt))
    # ---------------------------------------------------------------- cameras (yaw 0 = from half court, constant orientation)
    cMaster = cam('M', ALL, [0.0, 2.4, 3.6, 4.6, 5.6], pitch=40)
    cHookA = dict(cam('M', ALL, [0.0], yaw=-22, pitch=48), dist=r3(cam('M', ALL, [0.0], yaw=-22, pitch=48)['dist'] * 1.04))
    cHookB = cam('M', ALL, [0.0], yaw=-10, pitch=40)
    cTop = cam('M', ['O1', 'O2', 'X1', 'X2', 'X3'], [0.6, 1.6, 2.4, 3.1], pitch=44, safe=SAFE_T)
    cLeft = cam('M', ['O1', 'X1', 'X3', 'O4', 'X5', 'O2'], [2.5, 3.0, 3.5], yaw=-8, pitch=44, safe=SAFE_T)
    cPaint = cam('M', ['O1', 'X3', 'O4', 'X5', 'O5', 'X4', 'O3'], [3.2, 3.9, 4.6], pitch=PW, safe=SAFE_T)
    cCut = cam('M', ['O1', 'X3', 'O4', 'X5', 'O5', 'X4', 'O3', 'O2', 'X1'], [3.9, 4.8, 5.6], pitch=PW)
    cBase = {'type': 'orbit', 'target': [r3(-0.6), 2.4, 0.9], 'dist': 10.5, 'pitch': 74, 'yaw': 168, 'fov': 46}   # low, from behind the right baseline corner
    cRim = {'type': 'orbit', 'target': [r3(0.35), 1.6, 1.4], 'dist': 7.6, 'pitch': 62, 'yaw': -90, 'fov': 46}   # side-on from the left: the open space reads (yaw -150 put X5 visually on the cutter)
    cWideH = cam('M', ALL, [5.15, 5.6], pitch=44)
    cCatch = cam('M', ['O3', 'O4', 'X5', 'O5', 'X4', 'X3', 'O1'], [Mm['CATCH']], pitch=46, safe=SAFE_T)
    cStay = cam('S', ['O1', 'X1', 'X3', 'X2', 'O2', 'X5'], [2.4, 3.6, 4.4], pitch=42, safe=SAFE_T)
    # ================================================ h1 HOOK: the organised 2-3, defenders lit one by one, live structure lines
    e0, e1 = 0.0, 2.55
    d = r3(e1 - e0)
    t_des = W('destroy') - e0
    add('h1', 'HOOK (cinematic tactical, frozen organised 2-3): the five defenders lit one by one, the zone structure drawn on '
        '"destroy", slow orbit into the tactical angle', e0, e1, 'M', remap([(0, 0.0), (d, 0.0)]),
        [key(0, cHookA), key(d, cHookB, 'inOut')],
        [white('X1', 0.15, d), white('X2', 0.3, d), white('X3', 0.45, d), white('X5', 0.6, d), white('X4', 0.75, d),
         links(t_des - 0.05, d)])
    # ================================================ h2 HOOK: preview of the free finish, three-point line, the finish inside
    e0, e1 = 2.55, 5.25
    d = r3(e1 - e0)
    t_single = W('single') - e0
    rm = remap([(0, 5.15), (1.4, 5.45), (d, Mm['layup_in'] + 0.15)])
    add('h2', 'HOOK PREVIEW (rim cam): the runner already alone under the basket, the three-point line traced on "single three", '
        'then the inside finish lit (no build-up shown)', e0, e1, 'M', rm,
        [key(0, cWideH), key(t_single + 0.45, dict(cWideH, dist=r3(cWideH['dist'] * 0.96)), 'inOut'),
         key(t_single + 0.95, cRim, 'inOut'), key(d, dict(cRim, dist=r3(cRim['dist'] * 0.94)), 'inOut')],
        [{'type': 'arc3', 'color': '#E0B455', 'width': 0.12, 'draw': 0.4, 'from': r3(t_single - 0.4), 'to': r3(t_single + 1.0)},
         FX.lock('O3', L(rm, Mm['CATCH']) - 0.2, d), FX.hoop(L(rm, Mm['layup_in']) - 0.05, d)])
    # ================================================ s1 STEP-UP: O2 sets, O1 uses it to the outside, X1 hits the screen
    e0, e1 = 5.25, 9.78
    d = r3(e1 - e0)
    t_step, t_att = W('step-up') - e0, W('attack') - e0
    rm = remap([(0, 0.55), (t_step, Mm['STEPUP_SET']), (t_att, Mm['stepup_hit']), (d, 3.05)])
    add('s1', 'SCREEN THE TOP (tactical): O2 (gold) steps up and SETS on the top-left defender, O1 comes off his shoulder to the '
        'outside (route eaten as he runs), X1 runs into the screen (coral), the space he cannot close', e0, e1, 'M', rm,
        [key(0, dict(cTop, dist=r3(cTop['dist'] * 1.05))), key(d, cTop, 'inOut')],
        [gold('O2', 0.0, L(rm, Mm['stepup_hit']) + 0.9), run('O2', 0.55, Mm['STEPUP_SET'], 0.0, L(rm, Mm['STEPUP_SET']) + 0.1, GOLD),
         screen_mk('O2', L(rm, Mm['STEPUP_SET']) - 0.05, L(rm, Mm['stepup_hit']) + 1.0),
         run('O1', Mm['USE_SCREEN'], 3.05, L(rm, Mm['USE_SCREEN']) - 0.25, d, WHITE, w=0.18),
         coral('X1', L(rm, Mm['stepup_hit']) - 0.1, d)],
        scr=[pinS('O2', 'STEP-UP', L(rm, Mm['STEPUP_SET']) - 0.1, L(rm, Mm['stepup_hit']) + 0.8)])
    # ================================================ s2 FORCE THE HELP: push-in + slow motion on the low defender
    e0, e1 = 9.78, 11.68
    d = r3(e1 - e0)
    rm = remap([(0, 2.62), (d, Mm['X3_STEP'] + 0.23)])   # V002: X3 reacts to O1's downhill drive and steps FORWARD (visible here)
    add('s2', 'FORCE THE HELP (push-in, slow 0.25): the low defender X3 (cyan) sees the ball beat the top line and leaves his spot',
        e0, e1, 'M', rm, [key(0, cTop), key(d, cLeft, 'inOut')],
        [cyan('X3', 0.0, d), white('O1', 0.0, d, size=0.8),
         run('X3', Mm['X3_STEP'], Mm['X3_SET'], L(rm, Mm['X3_STEP']) - 0.1, d, CYAN, w=0.18)],
        scr=[pinS('X3', 'LOW DEFENDER', 0.25, d, tone='white', dy=78, z=0.0, size=30)])
    # ================================================ s3 DOUBLE PIN
    e0, e1 = 11.68, 17.6
    d = r3(e1 - e0)
    t_ball, t_scr, t_def = W('ball') - e0, W('screen', 2) - e0, W('defenders') - e0
    s3a = Mm['X3_STEP'] + 0.23
    rm = remap([(0, s3a), (t_ball, Mm['X3_SET']), (t_def, Mm['pinLow_hit']), (d - 1.2, 4.7), (d, 4.7)])
    add('s3', 'DOUBLE PIN (tactical, paint): X3 reaches the ball, his spot is now EMPTY (gap), O4 pins the middle defender and O5 '
        'the weak low defender (two independent gold pulses, coral on the pinned men), the low-line coverage stretches away from '
        'the rim; short hold on the result', e0, e1, 'M', rm, [key(0, cLeft), key(t_ball + 0.4, cPaint, 'inOut'), key(d, cPaint)],
        [cyan('X3', 0.0, d),
         {'type': 'gapReveal', 'at': E((-2.8, 2.25)), 'r': 0.95, 'trigger': {'id': 'X3', 'dist': 1.0}, 'color': GOLD,
          'from': r3(t_ball - 0.6), 'to': r3(t_scr + 0.2)},
         cells(t_ball - 0.2, d, opacity=0.26),
         pulse('O4', L(rm, Mm['pinMid_hit']) - 0.15, d), coral('X5', L(rm, Mm['pinMid_hit']) - 0.05, d),
         pulse('O5', L(rm, Mm['pinLow_hit']) - 0.15, d), coral('X4', L(rm, Mm['pinLow_hit']) - 0.05, d)],
        scr=[pinS('O4', 'PIN', L(rm, Mm['pinMid_hit']) - 0.1, d, size=28, dy=-40),
             pinS('O5', 'PIN', L(rm, Mm['pinLow_hit']) - 0.1, d, size=28, dy=-40)])
    # ================================================ s4 THE DETAIL: low baseline view, O3 outside the defence's focus
    e0, e1 = 17.6, 19.3
    d = r3(e1 - e0)
    add('s4', 'THE DETAIL (low baseline camera behind the zone, frozen): every defender faces the ball; O3 (gold) alone in the '
        'short corner, behind them', e0, e1, 'M', remap([(0, 3.96), (d, 3.96)]),
        [key(0, cBase), key(d, dict(cBase, dist=r3(cBase['dist'] * 0.93)), 'inOut')],
        [FX.lock('O3', 0.15, d), pulse('O4', 0.0, d), pulse('O5', 0.0, d)])
    # ================================================ s5 ATTACK BEHIND THE ZONE: the cut, the space, the pass
    e0, e1 = 19.3, 23.9
    d = r3(e1 - e0)
    t_cuts = W('cuts') - e0
    rm = remap([(0, 3.96), (t_cuts - 0.6, 4.2), (3.6, Mm['pass']), (d, Mm['CATCH'])])
    add('s5', 'ATTACK BEHIND THE ZONE (tactical): O3 runs the baseline under both pins (route eaten as he runs), the free space near '
        'the rim lights up progressively, O1 finds him (dashed pass)', e0, e1, 'M', rm,
        [key(0, cPaint), key(d, cCut, 'inOut')],
        [gold('O3', 0.0, d), run('O3', Mm['CUT'], Mm['CATCH'], 0.0, d, GOLD, w=0.22),
         dict(ring('O4', 0.0, d, color=GOLD, size=0.8), edge=True), dict(ring('O5', 0.0, d, color=GOLD, size=0.8), edge=True),
         FX.space('O3', DEFS, r3(t_cuts + 0.4), d, minFree=1.3, maxR=1.5),
         pass_arrow('M', 'O1', 'O3', Mm['pass'], Mm['CATCH'], L(rm, Mm['pass']) - 0.1, d), FX.trail(L(rm, Mm['pass']), d)])
    # ================================================ s6 WIDE OPEN: freeze on the catch, then the finish from the rim cam
    e0, e1 = 23.9, 24.95
    d = r3(e1 - e0)
    add('s6a', 'WIDE OPEN (freeze on the catch): lock on O3, free space sized by the REAL nearest-defender distance', e0, e1, 'M',
        remap([(0, Mm['CATCH']), (d, Mm['CATCH'])]), [key(0, cCut), key(0.45, cCatch, 'inOut'), key(d, dict(cCatch, dist=r3(cCatch['dist'] * 0.96)), 'inOut')],
        [FX.lock('O3', 0.0, d), FX.space('O3', DEFS, 0.0, d, minFree=1.3, maxR=1.6), coral('X5', 0.0, d), coral('X4', 0.0, d)])
    e0, e1 = 24.95, 27.3
    d = r3(e1 - e0)
    rm = remap([(0, Mm['CATCH']), (d, Mm['CATCH'] + 0.62 * d)])
    add('s6b', 'THE FINISH (rim cam, 0.62): catch, gather, legal two-foot reverse layup on the left side, nobody there',
        e0, e1, 'M', rm, [key(0, cRim), key(d, dict(cRim, dist=r3(cRim['dist'] * 1.08)), 'inOut')],
        [gold('O3', 0.0, L(rm, Mm['layup'])), FX.hoop(L(rm, Mm['layup_in']) - 0.05, d)])
    # ================================================ s7 READ 2: the low defender stays home -> keep attacking
    e0, e1 = 27.3, 31.8
    d = r3(e1 - e0)
    t_stays, t_atk = W('stays') - e0, W('attacking') - e0
    rm = remap([(0, 2.35), (t_stays, Ms['X3_STAY']), (t_atk, Ms['pullup']), (t_atk + 0.9, Ms['pullup_in']), (d, Ms['pullup_in'] + 0.4)])
    add('s7', 'READ 2 (tactical, other branch): X3 stays home on the block (cyan), the gap between the top and the low line stays '
        'open, O1 keeps attacking it: pull-up two (inside the arc)', e0, e1, 'S', rm, [key(0, cStay), key(d, cStay)],
        [cyan('X3', 0.0, d), white('O1', 0.0, L(rm, Ms['pullup'])),
         run('O1', 2.35, Ms['PULLUP_SET'], 0.0, L(rm, Ms['pullup']), WHITE, w=0.18),
         {'type': 'gapReveal', 'at': E((-3.45, 4.95)), 'r': 1.0, 'trigger': {'id': 'O1', 'dist': 0.6}, 'color': GOLD,
          'from': r3(t_stays - 0.2), 'to': r3(L(rm, Ms['pullup']))},
         FX.hoop(L(rm, Ms['pullup_in']) - 0.05, d)],
        scr=[pinS('X3', 'STAYS', t_stays - 0.1, L(rm, Ms['pullup']), tone='white', dy=78, z=0.0, size=30)])
    # ================================================ s8 BEFORE / AFTER
    e0, e1 = 31.8, 33.1
    d = r3(e1 - e0)
    add('s8a', 'BEFORE (frozen, organised 2-3): structure lines + low-line coverage', e0, e1, 'M', remap([(0, 0.0), (d, 0.0)]),
        [key(0, cMaster), key(d, cMaster)], [links(0.0, d), cells(0.0, d, opacity=0.24)])
    e0, e1 = 33.1, 34.78
    d = r3(e1 - e0)
    add('s8b', 'AFTER (frozen on the catch): the same five defenders, where they stood (rings) and where three screens and one '
        'cut moved them (arrows); the structure lines now stretched', e0, e1, 'M', remap([(0, Mm['CATCH']), (d, Mm['CATCH'])]),
        [key(0, cMaster), key(d, cMaster)],
        [links(0.0, d), {'type': 'prevMarks', 'ids': DEFS, 'at': 0.0, 't1': 99.0, 'color': WHITE, 'arrows': True, 'minMove': 0.5,
                         'from': 0.0, 'to': d}, FX.lock('O3', 0.2, d)])
    # ================================================ s9 LOOP: back to the organised 2-3 with the hook camera
    e0, e1 = 34.78, ED.DUR
    d = r3(e1 - e0)
    add('s9', 'LOOP (frozen organised 2-3, camera eases back to the hook camera = frame 0): CTA', e0, e1, 'M',
        remap([(0, 0.0), (d, 0.0)]), [key(0, cMaster), key(d - 0.9, cHookA, 'inOut'), key(d, cHookA)],
        [links(0.0, d - 0.9)])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-zo-plates', 'ZONE OVERLOAD V001 (3D plates)', look=look)}
    props['episode']['stableOvKeys'] = True
    return props, {'duration': dur, 'map': MAP, 'cams': {'hook': cHookA, 'master': cMaster}}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--flat', action='store_true', help='no look2 (fast previews)')
    a = ap.parse_args()
    props, meta = build(None if a.flat else LOOK2)
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'])
    for m in meta['map']:
        print(f"{m['id']:4s} {m['edit'][0]:6.2f}-{m['edit'][1]:6.2f} speeds {m['speeds']}")
