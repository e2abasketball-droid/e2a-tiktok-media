#!/usr/bin/env python3
"""E2A - HOW THE 2-3 ZONE REALLY WORKS **V2** (owner brief 2026-12-07 10:36Z). 9:16 reel, 1080x1920, 30 fps.

AUDIO FIRST: the edit is built on ONE continuous Nathaniel take (tactical/episodes/z23/v2/_voice-z23v2.py), never cut.
Every shot boundary, play remap, label and effect is placed from the Scribe word timings of that take; the play speed
adapts (0.3-1.3x, holds allowed), the voice is never moved. Same plays, sequence, rotations and orientation as V1
(tactical/specs/_gen-z23.py, validator 48/48), V1 untouched.
SHOW THE MOVEMENT. EXPLAIN THE PURPOSE. Graphic grammar (zonelinks3d.tsx, max one protagonist per moment):
  pass = ballTrack (ring under the real ball + short dashed trail behind it)   defender move = prevMarks arrows
  previous position = prevMarks rings   ball responsibility = activeRing   structure = zoneLinks (+ hull = ball-side
  compression)   protected space = protect (middle disc + rim ring)   hook open space = red openSpace.
Camera: Tactical Master Camera B (pitch 28, FOV 46, all 10 players + rim over the whole play), chosen from tests A/B/C.

  python3 tactical/episodes/_gen-z23-reel-v2.py --out props.json [--voice z23v2/mix.final.wav] [--cam A|B|C] [--nosubs]
"""
import argparse, importlib.util, json, os

D = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('z23v1', os.path.join(D, '_gen-z23-reel.py'))
V1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(V1)
from tactical_framing import fit_orbit  # noqa: E402  (path set by V1)

PL, EV, r3, key, pos, inv, speeds = V1.PL, V1.EV, V1.r3, V1.key, V1.pos, V1.inv, V1.speeds
GOLD, RED, WHITE = V1.GOLD, V1.RED, V1.WHITE
CHIP_Y = 250
SUB_Y = int(os.environ.get('Z23V2_SUBY', '1640'))
WORDS = os.path.join(D, 'z23', 'v2', 'z23v2.words.json')
LINES = [('hook', 'If only ONE DEFENDER moves, your two-three zone is already IN TROUBLE.'),
         ('form', 'Two defenders up top, three behind.'),
         ('wing', 'When the ball moves to the wing, the nearest top defender steps out, while the other four adjust behind him.'),
         ('corner', 'When it goes to the corner, the low defender takes over, and the rest protect the middle and the rim.'),
         ('rev', 'Reverse the ball, and the whole defence shifts again.'),
         ('watch', 'Watch all five defenders. Every pass changes their positions.'),
         ('five', 'Five defenders. One connected defence.'),
         ('close', 'Follow for more European basketball.')]
# natural sense units (never split a grammatical group to sync a graphic)
GROUPS = {'hook': [5, 3, 4], 'form': [4, 2], 'wing': [4, 3, 4, 2, 4, 3], 'corner': [3, 3, 3, 2, 4, 5], 'rev': [3, 4, 2],
          'watch': [4, 3, 2], 'five': [2, 3], 'close': [3, 2]}
CAMS = {'A': (40, 50), 'B': (28, 46), 'C': (10, 40)}
PAINT = 'rgba(11,28,61,0.45)'   # lighter translucent navy key: navy defenders separate from the paint (identity kept)
DEF = V1.DEF


def master_cam(cam):
    V1.FOV = CAMS[cam][1]
    return V1.master_cam(CAMS[cam][0])


def hook_cam(cam):
    V1.FOV = CAMS[cam][1]
    return V1.hook_cam(CAMS[cam][0] + 4)


# ------------------------------------------------------------------------------------------------ V2 graphics
def links(fr, to, hull=False, hop=0.07):
    o = V1.links(fr, to)
    o.update({'width': 0.13, 'opacity': 1.0})
    if hull:
        o.update({'hull': True, 'hullOpacity': hop})
    return o


def prev(ids, at, t1, fr, to):
    return {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'from': r3(fr), 'to': r3(to)}


def btrack(evs, fr, to):
    return {'type': 'ballTrack', 'passes': [[e['release'], e['catch']] for e in evs], 'from': r3(fr), 'to': r3(to)}


def band(ids, fr, to, op=0.32):
    return {'type': 'groupBand', 'ids': ids, 'color': GOLD, 'w': 1.5, 'opacity': op, 'from': r3(fr), 'to': r3(to)}


def protect(fr, to):
    return {'type': 'protect', 'ids': ['X1', 'X2', 'X3', 'X4', 'X5'], 'r': 1.25, 'rim': True, 'rimR': 1.45, 'from': r3(fr), 'to': r3(to)}


def ring(fr, to, play='main'):
    return V1.aring(fr, to, play)


lab, title, ftext = V1.lab, V1.title, V1.ftext


def build(words, voice, cam='B', nosubs=False):
    W = V1.line_words(words, LINES)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    ws = lambda k, i: W[k][i]['start']
    we = lambda k, i: W[k][i]['end']
    t_end = r3(e0('close') + 1.3)
    cuts = {'hookW': 0.0, 'hookR': r3(we('hook', 4) + 0.05), 'form': r3(s0('form') - 0.12), 'wing': r3(s0('wing') - 0.1),
            'corner': r3(s0('corner') - 0.12), 'rev': r3(s0('rev') - 0.12), 'pay': r3(s0('watch') - 0.1), 'close': r3(s0('close') - 0.1)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(ws(k, i) - cuts[sh])
    shots, SPD = [], {}
    MC = {'type': 'orbit', **master_cam(cam)}
    HC = {'type': 'orbit', **hook_cam(cam)}

    def add(sid, name, play, rm, camr, ov3, scr, lo=0.3, hi=1.3):
        SPD[sid] = speeds(rm, lo, hi, sid)
        shots.append({'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': play, 'remap': [[r3(a), r3(b)] for a, b in rm],
                      'camera': camr, 'ov3': ov3, 'screen': scr, 'sfx': []})
    still = lambda d, c=MC: [key(0, c), key(d, c)]

    # 01 HOOK WRONG: same pass, only X1 moves, the space behind him opens (red)
    d = dur['hookW']; w = PL['wrong']['marks']
    rm = [[0, 0.12], [d, 0.12 + d]]
    o3 = pos('wrong', 'O3', 1.0)
    gap_at = [r3((pos('wrong', 'X2', 1.5)[0] + o3[0]) * 0.33), 5.6]
    add('hookW', '01 HOOK WRONG: only X1 moves', 'wrong', rm, still(d),
        [btrack([{'release': w['p01'], 'catch': w['c01']}], 0, d), ring(0, d, 'wrong'),
         V1.dred('X1', w['p01'], w['c01'] + 0.6, 0.0, d),
         {'type': 'openSpace', 'at': gap_at, 'r': 1.25, 'rx': 1.7, 'color': RED, 'from': r3(inv(rm, w['c01'] + 0.1)), 'to': r3(d)}],
        [title(['YOUR ZONE IS', 'IN TROUBLE.'], [1], -0.3, dur['hookW'] + dur['hookR'], noOut=True),
         lab('WRONG', 0.3, d, 64, 'red', 1120)], lo=0.0)
    # 02 HOOK RIGHT: exactly the same start, same camera, same pass; all five adjust (previous positions + structure)
    d = dur['hookR']; rr = PL['right']['marks']
    rm = [[0, 0.12], [d, min(PL['right']['duration'], 0.12 + d)]]
    add('hookR', '02 HOOK RIGHT: MOVE AS ONE', 'right', rm, still(d),
        [btrack([{'release': rr['p01'], 'catch': rr['c01']}], 0, d), links(0.05, d), ring(0, d, 'right'),
         prev(DEF, rr['p01'], rr['c01'] + 1.4, 0.0, d)],
        [lab('MOVE AS ONE', 0.3, d, 64, 'gold', 1120)], lo=0.0)
    # 03 FORMATION: the two lines grouped (bands + numbers beside their own line), then bands go, structure stays
    d = dur['form']
    rm = [[0, 0.0], [d, 1.3]]
    t3 = L('form', 4, 'form')
    x1, x2 = pos('main', 'X1', 0.5), pos('main', 'X2', 0.5)
    x3, x4, x5 = pos('main', 'X3', 0.5), pos('main', 'X4', 0.5), pos('main', 'X5', 0.5)
    # numbers sit ON their own band, in the empty middle of each line (never next to an attacker)
    n2 = [r3((x1[0] + x2[0]) / 2), r3((x1[1] + x2[1]) / 2)]
    n3 = [r3((x3[0] + x5[0]) / 2), r3((x3[1] + x5[1]) / 2)]
    add('form', '03 FORMATION: 2 UP TOP, 3 BEHIND', 'main', rm, still(d),
        [band(['X1', 'X2'], 0.1, d - 0.05), band(['X3', 'X5', 'X4'], t3 - 0.1, d - 0.05), links(0.1, d),
         ftext('2', n2, 0.15, d - 0.05, 0.95), ftext('3', n3, t3 - 0.05, d - 0.05, 0.95)],
        [lab('2 UP TOP', 0.1, d, 60), lab('3 BEHIND', t3 - 0.1, d, 60, 'gold', CHIP_Y + 80)], lo=0.0)
    # 04 WING: ball leaves the top -> X1 out (ring) -> the other four adjust (previous positions + short arrows)
    d = dur['wing']; e = EV[0]
    t_rel = L('wing', 3, 'wing')                 # "moves"
    t_four = L('wing', 13, 'wing')               # "while"
    p_set = max(m['end'] for m in e['defender_moves'].values()) + 0.1
    rm = [[0, 1.3], [t_rel, e['release']], [t_four + 1.0, p_set], [d, p_set + 0.35]]
    add('wing', '04 BALL TO THE WING: X1 steps out, the other four adjust', 'main', rm, still(d),
        [links(0.0, d), ring(0.0, d), btrack([e], 0.0, d), prev(DEF, e['release'], p_set + 0.25, 0.0, d)],
        [lab('BALL TO THE WING', t_rel - 0.15, t_four, 58), lab('EVERYONE ADJUSTS', t_four, d, 58)], lo=0.0)
    # 05 CORNER: Defensive Responsibility Transfer X1 -> X3, back line adjusts, then protect the middle and the rim
    d = dur['corner']; e2 = EV[1]
    t_rel2 = L('corner', 2, 'corner')            # "goes"
    t_over = L('corner', 9, 'corner')            # "over,"
    t_prot = L('corner', 13, 'corner')           # "protect"
    p_set2 = max(m['end'] for m in e2['defender_moves'].values()) + 0.15
    p0 = rm[-1][1]
    rm = [[0, p0], [t_rel2, e2['release']], [t_over + 0.4, p_set2], [d, min(EV[2]['release'] - 0.15, p_set2 + 0.6)]]
    add('corner', '05 BALL TO THE CORNER: X3 takes over (transfer), the rest protect the middle and the rim', 'main', rm, still(d),
        [links(0.0, d), ring(0.0, d), btrack([e2], 0.0, d), prev(DEF, e2['release'], p_set2 + 0.15, 0.0, t_prot), protect(t_prot - 0.1, d)],
        [lab('BALL TO THE CORNER', t_rel2 - 0.15, t_over - 0.05, 58), lab('LOW DEFENDER TAKES OVER', t_over - 0.05, t_prot - 0.1, 54),
         lab('PROTECT THE MIDDLE AND THE RIM', t_prot - 0.1, d, 50)], lo=0.0)
    # 06-07 REVERSALS (one continuous play section across the 'rev' and 'pay' cuts): ball tracker, structure, ring.
    p_rev0 = rm[-1][1]
    e10 = EV[10]
    p_fin = e10['release'] - 0.05            # the last pass (O4 -> O1, back to the top) plays under the CTA = loop
    T0 = cuts['rev']; T1 = cuts['close']
    sp = (p_fin - p_rev0) / (T1 - T0)
    assert 0.3 <= sp <= 1.3, ('reversal speed', sp)
    pt = lambda tv: p_rev0 + (tv - T0) * sp
    d = dur['rev']
    rm = [[0, p_rev0], [d, pt(cuts['pay'])]]
    t_c5 = inv([[T0, p_rev0], [T1, p_fin]], EV[5]['catch']) - T0
    t_lab2 = min(t_c5 - 0.15, d - 0.6)
    add('rev', '06 REVERSE THE BALL: same rules other side (ball-side compression)', 'main', rm, still(d),
        [links(0.0, d, hull=True), ring(0.0, d), btrack(EV[2:11], 0.0, d)],
        [lab('REVERSE THE BALL', 0.05, t_lab2, 58), lab('SAME RULES. OTHER SIDE.', t_lab2, d + 1.2, 58)])
    d = dur['pay']
    rm = [[0, pt(cuts['pay'])], [d, p_fin]]
    t_five = r3(s0('five') - cuts['pay'])
    add('pay', '07 PAYOFF: fast reversals, essential graphics only', 'main', rm, still(d),
        [links(0.0, d), ring(0.0, d), btrack(EV[2:11], 0.0, d)],
        [title(['FIVE DEFENDERS.', 'ONE CONNECTED DEFENCE.'], [1], t_five - 0.05, d + dur['close'], y=150, size=84, noOut=True)])
    # 08 CLOSE: the zone resets to the starting 2-3 with the ball back at the top (loop), CTA over the animation
    d = dur['close']
    rm = [[0, p_fin], [d, min(PL['main']['duration'], p_fin + d * 0.9)]]
    add('close', '08 CTA over the reset 2-3 (loop), small logo', 'main', rm, still(d),
        [links(0.0, d), ring(0.0, d), btrack([e10], 0.0, d)],
        [lab('FOLLOW FOR MORE EUROPEAN BASKETBALL', 0.05, d, 44, 'white', SUB_Y - 10),
         {'type': 'logo', 'y': SUB_Y + 85, 'width': 120, 'from': r3(max(0.0, d - 1.8)), 'to': r3(d)}], lo=0.0)

    groups = [n for k, _ in LINES for n in GROUPS[k]]
    assert sum(groups) == len(words)
    words_all = [dict(w, text=w['text'].replace('two-three', '2-3')) for w in words]
    plays = {k: json.loads(json.dumps(PL[k])) for k in ('main', 'wrong', 'right')}
    for p in plays.values():
        p['courtLook'] = {**p.get('courtLook', {}), 'paint': PAINT}
        # V2 biomechanics (opt-in engine V4 pivots): capped hip turn also during the first steps of a move + earlier pivot steps
        p['turnStepsThr'] = 0.3
        p['turnStepsAccel'] = 1.2
    ep = {'id': 'e2a-z23-reel-v2', 'title': 'HOW THE 2-3 ZONE REALLY WORKS V2', 'fps': 30, 'voice': voice, 'tail': r3(t_end - e0('close')),
          'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': words_all, 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True, 'subtitlePlate': True,
          'subtitleY': SUB_Y, 'subtitleSize': 46, 'subtitleHide': [[r3(s0('five') - 0.05), t_end]],
          'keywords': ['ONE', 'DEFENDER', 'TROUBLE.', 'wing,', 'corner,', 'middle', 'rim.', 'Reverse', 'five', 'connected'],
          'gradeBottom': 0.12, 'shots': shots, 'plays': plays}
    if nosubs:
        ep['noSubtitles'] = True
    return {'episode': ep}, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': SPD, 'reversal_speed': round(sp, 3),
                             'master_cam': MC, 'hook_cam': HC}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='z23v2/mix.final.wav')
    ap.add_argument('--cam', default='B', choices=list(CAMS)); ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    props, meta = build(json.load(open(WORDS)), a.voice, a.cam, a.nosubs)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta))
