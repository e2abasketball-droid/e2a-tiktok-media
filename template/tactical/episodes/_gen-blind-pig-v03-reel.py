#!/usr/bin/env python3
"""E2A SPORTS - BLIND PIG ACTION V03 (owner directive 2026-12-07 23:33Z, precision fix). = V02 generator with:
  * play blindpig-v03: O2 jabs up toward the ball after O4's catch (the read), X2 bites, plant, cut (+0.5 s of real action)
  * shot 05 CUT: one continuous slow-motion (0.42-0.5x) from the jab through the plant into the cut; the V02 shot ran a
    1.1 s cut at 0.22x and the cut only started at 13.1 s, so O2 looked frozen 12.7-14.5 s under a fully drawn arrow
  * shot 06 PAYOFF: starts on the exact play time and camera rig where 05 ends (no jump), then tracks round to the low
    finish angle while O2 keeps running; "One pass" lands on the ball in flight
  * arrow drawn from the moment O2 pushes off, tip just ahead of him, carried over the cut into the payoff
V02 (_gen-blind-pig-v02-reel.py) stays as delivered.
E2A SPORTS - BLIND PIG ACTION V02 (owner directive 2026-12-07 22:24Z, full cinematic + editorial overhaul).
V01b stays untouched (_gen-blind-pig-ref-reel.py). Play: tactical/plays/blindpig-v02.json (specs/_gen-blindpig-v02.py) =
the reference-accurate MSU-Duke possession + a 2.35 s FIGHT phase (O2 fights twice for the denied pass, X2 keeps the lane).
Story: PROBLEM -> DEFENSIVE READ -> SOLUTION -> EXECUTION -> REWARD -> TAKEAWAY, one idea per shot, graphics introduced
one at a time (defender -> denied lane -> open space -> high post -> cut -> pass). Camera grammar (all from the same half,
yaw within -45..+40 so left/right never flips): B medium on the wing, POV behind the ball handler, A tactical overview
(crane up for the read), C tracking the cutter, D low finish angle, E full-speed replay; last frame rewinds to frame 1 (loop).
Typography: primary = KineticTitle (hook / takeaway), secondary = editorial chips, tertiary = sentence-case phrase captions.
  python3 tactical/episodes/_gen-blind-pig-v02-reel.py --words W.json --voice blindpigv02/voice.wav --out props.json
"""
import argparse, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PLAY = json.load(open(os.path.join(T, 'tactical', 'plays', 'blindpig-v03.json')))
PL = {'A': PLAY}
M = PLAY['marks']
GOLD, WHITE, RED, GREEN = '#C9A24D', '#FFFFFF', '#E5483A', '#3FBF7F'
TITLE_Y, CHIP_Y, SUB_Y = 190, 330, 1610
LINES = [('hook', "Your defender won't let you catch the ball?"),
         ('perfect', 'Perfect.'),
         ('wrong', 'Stop fighting for the pass.'),
         ('read', 'Because the moment he overplays, he gives you something better.'),
         ('high', 'Move the ball to the high post.'),
         ('cut', 'Then attack the space behind him.'),
         ('payoff', 'One cut. One pass. An easy finish.'),
         ('lesson', "Don't fight the denial. Make it your advantage.")]
norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
r3 = lambda x: round(x, 3)
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, master_keys, body_pts  # noqa: E402

ASPECT = 1080 / 1920
SAFE = (0.05, 0.05, 0.17, 0.21)
RIM3 = [(0.0, 1.575, 3.05), (0.3, 1.575, 3.2), (-0.3, 1.575, 3.2), (0.0, 1.2, 3.6)]


def pos(pid, t):
    w = PLAY['tracks'][pid]
    if t <= w[0][0]:
        return w[0][1:3]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:3]


def pts_at(ids, pt, extra=()):
    out = []
    for i in ids:
        out += body_pts(pos(i, min(PLAY['duration'], max(0.0, pt))))
    return out + list(extra)


def remap_at(rm, lt):
    if lt <= rm[0][0]:
        return rm[0][1]
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return rm[-1][1]


def inv(rm, pt):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if pb > pa and pa - 1e-6 <= pt <= pb + 1e-6:
            return a + (b - a) * (pt - pa) / (pb - pa)
    return rm[-1][0] + 0.05


def speeds(rm, lo, hi, tag, rewind=False):
    out = []
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        assert b > a, ('remap', tag)
        sp = (pb - pa) / (b - a)
        if sp < 0 and rewind:
            out.append(round(sp, 2)); continue
        assert sp == 0 or lo - 1e-6 <= sp <= hi + 1e-6, ('playback speed', tag, a, b, round(sp, 3))
        out.append(round(sp, 2))
    return out


def tmc(rm, t0, t1, ids_fn, yaw, pitch, fov=50, safe=SAFE, step=0.2, look=(0.0, 0.3, 0.6), dmin=6.0, max_speed=1.6, max_zoom=0.12):
    """E2A Tactical Master Camera (scripts/tactical_framing.py), as in Box Elevator V3: solved framing + look-ahead + damping."""
    samples, lt = [], t0
    while lt <= t1 + 1e-6:
        pt = remap_at(rm, lt)
        P = []
        for la in look:
            ids, extra = ids_fn(pt + la)
            P += pts_at(ids, pt + la, extra)
        samples.append((round(lt, 3), fit_orbit(P, yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin, z=0.6)))
        if lt >= t1 - 1e-6:
            break
        lt = min(t1, lt + step)
    return master_keys(samples, max_speed=max_speed, max_zoom=max_zoom, widen_only=True)


def lring(p, fr, to, color=None, size=1.0):
    return {'type': 'ring', 'player': p, 'lite': True, 'size': size, **({'color': color} if color else {}), 'from': r3(fr), 'to': r3(to)}


def gold_route(p, t0, t1, fr, to, decay=1.0, width=0.13):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': GOLD, 'dashed': False, 'trail': True, 'width': width,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def red_route(p, t0, t1, fr, to, decay=0.9):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': RED, 'dashed': True, 'trail': True, 'width': 0.1,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


lane = lambda a, b, fr, to, color=WHITE, w=1.2: {'type': 'passLane', 'src': a, 'dst': b, 'color': color, 'w': w, 'from': r3(fr), 'to': r3(to)}


def lab(text, fr, to, size=60, tone='gold', y=CHIP_Y):
    return {'type': 'chip', 'text': text, 'tone': tone, 'align': 'center', 'size': size, 'look': 'editorial', 'from': r3(fr), 'to': r3(to), 'y': y}


def title(lines, gold, fr, to, y=TITLE_Y, size=104, **kw):
    return {'type': 'title', 'lines': lines, 'gold': gold, 'reveal': 'block', 'from': r3(fr), 'to': r3(to), 'y': y, 'size': size, **kw}


def line_words(words):
    res, i = {}, 0
    for k, text in LINES:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['text']) for w in seg] == [norm(x) for x in text.split()], (k, [w['text'] for w in seg])
        res[k] = seg; i += n
    assert i == len(words)
    return res




def orbit(ids, pt, yaw, pitch, fov, safe=SAFE, dmin=5.0, extra=()):
    return {'type': 'orbit', **fit_orbit(pts_at(ids, pt, extra), yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin, z=0.6)}


def scaled(rig, k):
    r = dict(rig); r['dist'] = r3(r['dist'] * k); return r


HIGHP = [-0.4, 5.8]
BEHIND = [-4.7, 3.3]      # the space behind X2 (where the backdoor goes)


def build(words, voice, music):
    W = line_words(words)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    TAIL = 2.2
    t_end = r3(e0('lesson') + TAIL)
    cuts = {'hook': 0.0, 'wrong': s0('wrong') - 0.12, 'read': s0('read') - 0.12, 'high': s0('high') - 0.12,
            'cut': s0('cut') - 0.12, 'payoff': s0('payoff') - 0.12, 'lesson': s0('lesson') - 0.15}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(wd(k, i) - cuts[sh])
    shots, SP = [], {}

    def add(sid, name, rm, cam, ov3, scr, lo=0.2, hi=1.3, rewind=False, **extra):
        SP[sid] = speeds(rm, lo, hi, sid, rewind)
        shots.append({'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': 'A', 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': ov3, 'screen': scr, 'sfx': [], **extra})

    F1 = 1.0                                           # O2's first pop: X2 already sits in the lane
    # ------------------------------------------------ 01 HOOK (B medium on the wing): denial, freeze on "Perfect."
    d = dur['hook']
    tp = r3(s0('perfect') - cuts['hook'])
    st0 = max(0.0, F1 - tp * 0.9)
    rm = [[0, st0], [tp, F1], [d, F1]]
    YB, PB = -34, 56
    rigB = orbit(['O2', 'X2'], F1, YB, PB, 40, safe=(0.10, 0.10, 0.30, 0.26), dmin=4.2, extra=[(-4.3, 6.0, 0.0)])
    rigB0 = scaled(rigB, 1.08)
    cam = [key(0, rigB0), key(tp, rigB, 'inOut'), key(min(d, tp + 0.7), scaled(rigB, 0.84), 'inOut'), key(d, scaled(rigB, 0.82))]
    add('hook', '01 HOOK: tight on the wing, X2 lives in the passing lane; freeze + push on "Perfect."', rm, cam,
        [lring('X2', 0.15, d, RED),
         lane('O1', 'O2', 0.9, d, RED, 1.2),
         {'type': 'spot', 'at': BEHIND, 'color': GOLD, 'strength': 0.55, 'from': r3(tp + 0.15), 'to': r3(d)}],
        [lab('DENIED', 0.35, d, 70, 'red'),
         {'type': 'focus', 'player': 'X2', 'r': 520, 'strength': 0.55, 'from': r3(tp), 'to': r3(d)},
         {'type': 'freeze', 'label': '', 'from': r3(tp), 'to': r3(d)}], lo=0.0)
    # ------------------------------------------------ 02 WRONG (POV behind the ball handler): O2 fights again, still denied
    d = dur['wrong']
    F2 = M['fight2'] + 0.25
    rm = [[0, F1], [d, F2]]
    if (F2 - F1) / d > 1.3:
        rm = [[0, F2 - 1.3 * d], [d, F2]]
    YP, PP = -40, 50
    rigP = orbit(['O1', 'O2', 'X2'], F2, YP, PP, 40, safe=(0.08, 0.08, 0.30, 0.24), dmin=5.0)
    cam = [key(0, scaled(rigP, 1.04)), key(d, rigP, 'inOut')]
    o1, o2 = pos('O1', F2), pos('O2', F2)
    xm = [r3(o1[0] + (o2[0] - o1[0]) * 0.62), r3(o1[1] + (o2[1] - o1[1]) * 0.62)]
    t_x = r3(min(d - 0.8, max(0.5, (M['fight2'] - 0.3 - rm[0][1]) / max(1e-6, (rm[1][1] - rm[0][1]) / d))))
    add('wrong', '02 WRONG DECISION: O2 pops for the same lane again, X2 keeps it, red X on the attempted pass', rm, cam,
        [lring('X2', 0.0, d, RED), lane('O1', 'O2', 0.0, d, RED, 1.2),
         {'type': 'blocked', 'at': xm, 'color': RED, 'from': t_x, 'to': r3(d)}],
        [title(['STOP FIGHTING', 'FOR THE PASS'], [0], 0.1, d, size=96)], lo=0.4)
    # ------------------------------------------------ 03 READ (crane up to the overview, frozen): what the overplay gives away
    d = dur['read']
    DZ = M['deny'] + 0.1
    rm = [[0, F2], [0.45, DZ], [d, DZ]] if DZ - F2 < 0.45 * 1.3 else [[0, DZ], [d, DZ]]
    t_mo, t_ov, t_sm = L('read', 2, 'read'), L('read', 5, 'read'), L('read', 8, 'read')
    YA, PA = -16, 38
    rigA = orbit(['O1', 'O2', 'X2', 'O4', 'X4'], DZ, YA, PA, 50, extra=RIM3[:1], dmin=7.0)
    rigR0 = orbit(['O1', 'O2', 'X2'], DZ, YP, PP - 4, 46, safe=(0.08, 0.08, 0.30, 0.24), dmin=5.0)
    cam = [key(0, rigR0), key(min(t_ov, 0.9), rigR0), key(min(d - 0.3, t_sm + 0.5), rigA, 'inOut'), key(d, scaled(rigA, 0.95))]   # V03: slow push instead of a dead hold
    add('read', '03 READ: frozen on the overplay; hips -> denied lane -> space behind him -> the high-post teammate', rm, cam,
        [lring('X2', 0.0, d, RED), {'type': 'hipMark', 'player': 'X2', 'color': RED, 'from': r3(t_mo - 0.05), 'to': r3(t_sm)},
         lane('O1', 'O2', r3(t_ov - 0.1), r3(t_sm + 0.4), RED, 1.1),
         {'type': 'openLane', 'anchor': 'X2', 'target': [-0.9, 1.9], 'width': 1.5, 'tip': 0.9, 'gap': 0.5, 'color': GOLD, 'draw': 0.9, 'from': r3(t_sm - 0.05), 'to': r3(d)},
         lring('O4', r3(min(d - 0.5, t_sm + 0.6)), d)],
        [{'type': 'freeze', 'label': '', 'from': 0.45, 'to': r3(d)},
         lab('OVERPLAY', r3(t_ov - 0.1), r3(t_sm - 0.05), 64, 'red'), lab('SPACE BEHIND', r3(t_sm - 0.05), d, 64)], lo=0.0)
    # ------------------------------------------------ 04 HIGH POST (A overview): the flash and the entry
    d = dur['high']
    rm = [[0, DZ], [d, M['catch4'] + 0.15]]
    t_en, t_c4 = inv(rm, M['entry']), inv(rm, M['catch4'])
    cam = tmc(rm, 0.0, d, lambda pt: (['O1', 'O4', 'O2', 'X2', 'X4'], RIM3[:1]), YA, PA + 2, fov=50, dmin=7.0)
    add('high', '04 SOLUTION 1: O4 flashes to the high post, O1 enters to him', rm, cam,
        [lring('X2', 0.0, d, RED), {'type': 'openLane', 'anchor': 'X2', 'target': [-0.9, 1.9], 'width': 1.5, 'tip': 0.9, 'gap': 0.5, 'color': GOLD, 'draw': 0.01, 'from': 0.0, 'to': r3(d)},
         {'type': 'arrow3d', 'player': 'O4', 't0': M['flash'], 't1': M['catch4'], 'color': GOLD, 'draw': r3(max(0.4, t_c4 - 0.2)), 'consume': True, 'width': 0.14, 'from': 0.05, 'to': r3(t_c4 + 0.3)},
         {'type': 'ballPath', 'src': 'O1', 'dst': 'O4', 'color': WHITE, 'draw': 0.35, 'from': r3(max(0.0, t_en - 0.3)), 'to': r3(min(d, t_c4 + 0.25))},
         lring('O4', 0.0, d)],
        [lab('HIGH POST', 0.15, d, 64)], lo=0.3)
    # ------------------------------------------------ 05 CUT (C tracking the cutter): jab (read) -> plant -> backdoor, continuous
    d = dur['cut']
    p0 = M['catch4'] + 0.15
    t_at = L('cut', 1, 'cut')
    P_END = r3(M['pass'] - 0.12)                       # the cut is ~60 % run when the shot ends; the pass is still in O4's hands
    t1 = max(0.6, t_at + 0.25)
    rm = [[0, p0], [t1, M['plant'] - 0.05], [t1 + 0.4, M['plant'] + 0.12], [d, P_END]]
    YC, PC = -22, 52
    cam = tmc(rm, 0.0, d, lambda pt: (['O2', 'X2'], [(-3.0, 2.6, 0.0)]), YC, PC, fov=42, dmin=4.6, look=(0.0, 0.25, 0.5),
              safe=(0.10, 0.10, 0.28, 0.25), max_speed=2.2)
    t_go = r3(inv(rm, M['cut']))
    add('cut', '05 SOLUTION 2: O2 jabs (sells the denial), plants the top foot and cuts behind X2 - one continuous slow motion', rm, cam,
        [lring('X2', 0.0, d, RED),
         {'type': 'arrow3d', 'player': 'O2', 't0': M['cut'] - 0.05, 't1': M['catch'], 'color': GOLD, 'draw': r3(d - t_go + 0.9), 'consume': True,
          'width': 0.14, 'from': r3(t_go - 0.12), 'to': r3(d)},
         red_route('X2', M['x2turn'], M['pass'], r3(inv(rm, M['x2turn'])), d, 0.8)],
        [lab('BACKDOOR', r3(max(0.1, t_at - 0.1)), d, 64)], lo=0.2)
    rig_cut_end = cam[-1]['rig']
    # ------------------------------------------------ 06 PAYOFF: same play time + same rig at the cut, tracks round to the finish angle
    d = dur['payoff']
    t_fin = L('payoff', 4, 'payoff')
    rm = [[0, P_END], [1.2, M['catch'] + 0.02], [t_fin + 0.95, M['make']], [d, min(PLAY['duration'] - 0.05, M['make'] + 0.5)]]
    t_pa, t_ca, t_mk = inv(rm, M['pass']), inv(rm, M['catch']), inv(rm, M['make'])
    YD, PD = 8, 64
    fin = tmc(rm, 1.7, d, lambda pt: (['O2', 'X2'] + (['O4'] if pt < M['catch'] else []), RIM3), YD, PD, fov=44, dmin=5.0,
              look=(0.0, 0.25, 0.5), safe=(0.08, 0.08, 0.26, 0.24), max_speed=2.0)
    cam = [key(0, rig_cut_end), key(0.1, rig_cut_end)] + [dict(fin[0], ease='inOut')] + fin[1:]
    add('payoff', '06 REWARD: continuous from the cut; camera tracks round to the low finish angle; pass in flight on "One pass", layup, rim glow', rm, cam,
        [lring('O2', 0.0, d),
         {'type': 'arrow3d', 'player': 'O2', 't0': M['cut'] - 0.05, 't1': M['catch'], 'color': GOLD, 'draw': 0.01, 'consume': True, 'width': 0.14, 'from': 0.0, 'to': r3(t_ca)},
         {'type': 'ballPath', 'src': 'O4', 'dst': 'O2', 'color': GOLD, 'draw': 0.3, 'from': r3(max(0.0, t_pa - 0.2)), 'to': r3(t_ca + 0.2)},
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.75, 'color': GOLD, 'from': r3(t_mk + 0.02), 'to': r3(d)}],
        [], lo=0.0)
    # ------------------------------------------------ 07 TAKEAWAY (E full-speed replay, minimal graphics) -> rewind to frame 1
    d = dur['lesson']
    t_den = L('lesson', 3, 'lesson')
    a0 = M['flash'] - 0.25
    RW = 0.55
    full = min(d - RW - 0.05, (M['make'] + 0.15) - a0)
    rm = [[0, a0], [full, a0 + full], [d - RW, a0 + full], [d, 0.0]] if full < d - RW - 0.06 else [[0, a0], [d - RW, a0 + full], [d, 0.0]]
    t_hp, t_bd = inv(rm[:2], M['catch4']), inv(rm[:2], M['cut'])
    rigE = orbit(['O1', 'O2', 'X2', 'O4', 'X4'], M['catch4'], YA, 40, 50, extra=RIM3[:1], dmin=7.0)
    rigE2 = orbit(['O2', 'X2', 'O4'], M['make'], YA, 40, 50, extra=RIM3[:1], dmin=7.0)
    cam = [key(0, rigE), key(d - RW - 0.05, rigE2, 'inOut'), key(d, rigB0, 'inOut')]
    add('lesson', '07 TAKEAWAY: the whole action at full speed, DENIAL -> HIGH POST -> BACKDOOR, rewind into frame 1 (loop)', rm, cam,
        [gold_route('O2', M['cut'] - 0.05, M['catch'], r3(t_bd - 0.1), r3(d - RW), 1.0)],
        [title(['DENIAL'], [], r3(min(t_den, t_hp - 0.6)), r3(d - RW), size=78, noOut=True),
         title(['DENIAL', 'HIGH POST'], [], r3(t_hp), r3(d - RW), size=78, hold=1, noOut=True),
         title(['DENIAL', 'HIGH POST', 'BACKDOOR'], [2], r3(t_bd), r3(d - RW), size=78, hold=2),
         {'type': 'logo', 'big': False, 'y': 1600, 'from': r3(max(0.0, d - RW - 1.3)), 'to': r3(d - RW)},
         {'type': 'rewind', 'label': '', 'from': r3(d - RW), 'to': r3(d)}], lo=0.0, rewind=True)

    kw = ["won't", 'Perfect.', 'Stop', 'overplays,', 'better.', 'high', 'post.', 'behind', 'One', 'cut.', 'pass.', 'easy', 'finish.', 'advantage.']
    groups = []
    for _, t in LINES:
        n = len(t.split()); k = -(-n // 5); base, extra = divmod(n, k)
        groups += [base + (1 if i < extra else 0) for i in range(k)]
    ep = {'id': 'e2a-blind-pig-v03', 'title': 'BLIND PIG ACTION V03', 'fps': 30, 'voice': voice,
          'tail': r3(t_end - e0('lesson')), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [w for k, _ in LINES for w in W[k]], 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True,
          'subtitleCase': 'sentence', 'subtitleY': SUB_Y, 'subtitleSize': 50, 'subtitleHide': [[r3(min(e0('lesson') + 0.3, cuts['lesson'] + dur['lesson'] - 0.55 - 1.3)), t_end]],
          'keywords': kw, 'gradeBottom': 0.15, 'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    return {'episode': ep}, {'duration': t_end, 'cuts': {k: r3(x) for k, x in cuts.items()}, 'dur': dur, 'speeds': SP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', required=True); ap.add_argument('--voice', default='tactical/blindpigv02/voice.wav')
    ap.add_argument('--music'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta))
