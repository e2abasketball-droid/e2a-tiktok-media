#!/usr/bin/env python3
"""E2A BASKETBALL - HOW THE 2-3 ZONE REALLY WORKS (owner brief 2026-12-07 00:08Z). 9:16 reel, 1080x1920, 30 fps, ~38 s.

MAXIMUM CLARITY, MINIMUM VISUAL NOISE. One fixed court orientation for the whole reel (basket at the TOP, O3/O5 LEFT,
O2/O4 RIGHT = the reference rotated 90 deg counter-clockwise), ONE Tactical Master Camera (solved once over every
player of the whole play, elevated near-overhead; scripts/tactical_framing.py) from the formation to the end, a moderate
punch-in only for the hook (same camera for WRONG and RIGHT).
Content framework: COMMON MISTAKE (hook A: WRONG one defender / RIGHT all five) -> KNOWLEDGE GAP -> SIMPLE RULES (2 up top,
3 behind; wing; corner) -> VISUAL DEMONSTRATION (reversal, other side) -> SATISFYING PAYOFF (fast reversals) -> takeaway + CTA
over the animation, which ends in the starting 2-3 (loop).

Plays (tactical/specs/_gen-z23.py): z23-wrong (hook only, E2A teaching example), z23-right, z23-main (the reference's 11 passes).
Graphics (one protagonist per moment): E2A Connected Defensive Structure (zoneLinks), Active Defender ring with
Responsibility Transfer (activeRing), white dashed pass line (passDash), ball side / weak side (sideTint, wing + corner only),
discreet red decaying trails (route decay), red open space only in the WRONG hook.

  python3 tactical/episodes/_gen-z23-reel.py --words tactical/episodes/z23/z23.words.json --voice z23/voice.wav --out props.json
      [--music z23/music.mp3] [--hook A|B] [--nographics] [--pitch 24] [--preview-hooks]
"""
import argparse, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, body_pts  # noqa: E402

PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'z23-{k}.json'))) for k in ('main', 'wrong', 'right')}
M = PL['main']['marks']
EV = json.load(open(os.path.join(T, 'tactical', 'z23', 'E2A_Z23_ReferenceTable.json')))['events']
GOLD, WHITE, RED = '#C9A24D', '#FFFFFF', '#E5483A'
CHIP_Y, SUB_Y = 250, 1560
ASPECT = 1080 / 1920
DEF = ['X1', 'X2', 'X3', 'X4', 'X5']
ALL = ['O1', 'O2', 'O3', 'O4', 'O5'] + DEF
RIM3 = [(0.0, 1.575, 3.05), (0.0, 1.2, 3.6), (0.9, 1.2, 3.6), (-0.9, 1.2, 3.6)]

LINES = [('hook', 'If only ONE defender moves, your two-three zone is already in trouble.'),
         ('form', 'Two defenders up top. Three behind.'),
         ('wing', 'When the ball moves to the wing, the nearest top defender steps out. The other four adjust to protect the space behind him.'),
         ('corner', 'In the corner, the low defender takes the ball, while the rest shift to protect the middle and the rim.'),
         ('rev', 'Reverse the ball, and the entire defence adjusts again.'),
         ('watch', 'Watch all five defenders. Every pass changes their positions.'),
         ('five', 'Five defenders. One connected defence.'),
         ('close', 'Follow for more European basketball.')]
r3 = lambda x: round(x, 3)
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}


def pos(play, pid, t):
    w = PL[play]['tracks'][pid]
    if t <= w[0][0]:
        return w[0][1:3]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:3]


def line_words(words, lines):
    res, i = {}, 0
    for k, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [w['text'] for w in seg] == text.split(), (k, [w['text'] for w in seg])
        res[k] = seg; i += n
    assert i == len(words)
    return res


def speeds(rm, lo, hi, tag):
    out = []
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        assert b > a, ('remap not increasing', tag, a, b)
        sp = (pb - pa) / (b - a)
        assert sp < 0 or sp == 0 or lo <= sp <= hi, ('playback speed', tag, a, b, round(sp, 3))
        out.append(round(sp, 2))
    return out


def inv(rm, pt):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if pb > pa and pa - 1e-6 <= pt <= pb + 1e-6:
            return a + (b - a) * (pt - pa) / (pb - pa)
    return None


# ------------------------------------------------------------------------------------------------ graphics vocabulary
def links(fr, to, l2=False, opacity=1.0):
    o = {'type': 'zoneLinks', 'chains': [['X1', 'X2'], ['X3', 'X5', 'X4']], 'color': '#E9C46A', 'width': 0.11, 'gap': 0.48,
         'opacity': opacity, 'from': r3(fr), 'to': r3(to)}
    if l2:
        o['links2'] = [['X1', 'X3'], ['X2', 'X4']]
    return o


def ring_keys(play='main'):
    if play != 'main':
        return [[PL[play]['marks']['c01'] - 0.05, 'X1']]
    return [[r3(e['catch'] - 0.05), e['active_defender'] or ''] for e in EV]


def aring(fr, to, play='main'):
    return {'type': 'activeRing', 'keys': ring_keys(play), 'color': GOLD, 'r': 0.58, 'from': r3(fr), 'to': r3(to)}


def pdash(e, fr, to):
    return {'type': 'passDash', 'src': e['from'], 'dst': e['to'], 't0': e['release'], 't1': e['catch'], 'hold': 0.2, 'from': r3(fr), 'to': r3(to)}


def dred(p, t0, t1, fr, to, decay=0.8):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': RED, 'dashed': True, 'trail': True, 'width': 0.085,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def side(s, fr, to):
    return {'type': 'sideTint', 'side': s, 'tint': 0.06, 'dim': 0.14, 'from': r3(fr), 'to': r3(to)}


def lab(text, fr, to, size=58, tone='gold', y=CHIP_Y):
    return {'type': 'chip', 'text': text, 'tone': tone, 'align': 'center', 'size': size, 'look': 'editorial', 'from': r3(fr), 'to': r3(to), 'y': y}


def title(lines, gold, fr, to, y=150, size=96, **kw):
    return {'type': 'title', 'lines': lines, 'gold': gold, 'reveal': 'block', 'from': r3(fr), 'to': r3(to), 'y': y, 'size': size, **kw}


def ftext(text, at, fr, to, size=1.1):
    return {'type': 'floorText', 'text': text, 'at': at, 'yaw': 0, 'size': size, 'color': GOLD, 'plate': True, 'from': r3(fr), 'to': r3(to)}


# ------------------------------------------------------------------------------------------------ cameras
PITCH = float(os.environ.get('Z23_PITCH', '40'))
FOV = float(os.environ.get('Z23_FOV', '50'))
SAFE = (0.035, 0.035, 0.165, 0.215)


def master_cam(pitch=None):
    P = []
    pl = PL['main']
    t = 0.0
    while t <= pl['duration']:
        for i in ALL:
            P += body_pts(pos('main', i, t))
        t += 0.25
    P += RIM3
    return fit_orbit(P, 0, pitch if pitch is not None else PITCH, FOV, ASPECT, safe=SAFE, dmax=60)


def hook_cam(pitch=None):
    P = []
    for play in ('wrong', 'right'):
        for t in (0.1, 1.0, 2.0, 3.0):
            for i in ['O1', 'O3', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']:
                P += body_pts(pos(play, i, t))
    P += RIM3
    return fit_orbit(P, 0, pitch if pitch is not None else PITCH + 4, FOV, ASPECT, safe=(0.06, 0.06, 0.2, 0.2), dmax=60)


def build(words, voice, music, hook='A', pitch=None):
    W = line_words(words, LINES)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    we = lambda k, i: W[k][i]['end']
    t_end = r3(e0('close') + 0.75)
    cuts = {'hookW': 0.0, 'hookR': r3(we('hook', 4) + 0.05), 'form': r3(s0('form') - 0.12), 'wing': r3(s0('wing') - 0.1),
            'corner': r3(s0('corner') - 0.12), 'rev': r3(s0('rev') - 0.25), 'pay': r3(s0('watch') - 0.15), 'close': r3(s0('close') - 0.1)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(wd(k, i) - cuts[sh])
    shots, SPD = [], {}
    MC = {'type': 'orbit', **master_cam(pitch)}
    HC = {'type': 'orbit', **hook_cam(pitch)}

    def add(sid, name, play, rm, cam, ov3, scr, lo=0.3, hi=1.3, **extra):
        SPD[sid] = speeds(rm, lo, hi, sid)
        shots.append({'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': play, 'remap': [[r3(a), r3(b)] for a, b in rm],
                      'camera': cam, 'ov3': ov3, 'screen': scr, 'sfx': [], **extra})

    still = lambda d: [key(0, MC), key(d, MC)]
    # ---------------------------------------------------------------- 01 HOOK WRONG: only the nearest top defender moves
    d = dur['hookW']
    w = PL['wrong']['marks']
    rm = [[0, 0.12], [d, 0.12 + d]]
    o3 = pos('wrong', 'O3', 1.0)
    gap_at = [r3((pos('wrong', 'X2', 1.5)[0] + o3[0]) * 0.33), 5.6]
    add('hookW', '01 HOOK - WRONG: only X1 moves, the middle is left open', 'wrong', rm, [key(0, HC), key(d, HC)],
        [{'type': 'passDash', 'src': 'O1', 'dst': 'O3', 't0': w['p01'], 't1': w['c01'], 'hold': 0.2, 'from': 0.0, 'to': r3(d)},
         aring(0.0, d, 'wrong'), dred('X1', w['p01'], w['c01'] + 0.6, 0.0, d),
         {'type': 'openSpace', 'at': gap_at, 'r': 1.25, 'rx': 1.7, 'color': RED, 'from': r3(inv(rm, w['c01'] + 0.1)), 'to': r3(d)}],
        [title(['YOUR ZONE IS', 'IN TROUBLE.'], [1], -0.3, dur['hookW'] + dur['hookR'], noOut=True),
         lab('WRONG', 0.35, d, 64, 'red', 1120)], lo=0.0)
    # ---------------------------------------------------------------- 02 HOOK RIGHT: same pass, same camera, all five adjust
    d = dur['hookR']
    rr = PL['right']['marks']
    rm = [[0, 0.12], [d, min(PL['right']['duration'], 0.12 + d)]]
    add('hookR', '02 HOOK - RIGHT: same pass, all five adjust (MOVE AS ONE)', 'right', rm, [key(0, HC), key(d, HC)],
        [{'type': 'passDash', 'src': 'O1', 'dst': 'O3', 't0': rr['p01'], 't1': rr['c01'], 'hold': 0.2, 'from': 0.0, 'to': r3(d)},
         links(0.05, d, l2=False), aring(0.0, d, 'right')],
        [lab('MOVE AS ONE', 0.35, d, 64, 'gold', 1120)], lo=0.0)
    # ---------------------------------------------------------------- 03 FORMATION: 2 up top, 3 behind (main play, ball at O1)
    d = dur['form']
    t_ball_w = L('wing', 2, 'wing')
    rm = [[0, 0.0], [d, max(0.3, M['p01'] - t_ball_w * 0.9)]]
    t_three = L('form', 4, 'form')
    x1, x2 = pos('main', 'X1', 0), pos('main', 'X2', 0)
    add('form', '03 FORMATION: 2 UP TOP, 3 BEHIND', 'main', rm, still(d),
        [links(0.15, d, l2=False), ftext('2', [0.0, r3((x1[1] + 9.45) / 2 + 0.05)], 0.2, d, 1.0), ftext('3', [0.0, 1.05], t_three - 0.1, d, 1.0)],
        [lab('2 UP TOP', 0.15, d, 60), lab('3 BEHIND', t_three - 0.1, d, 60, 'gold', CHIP_Y + 80)], lo=0.0)
    # ---------------------------------------------------------------- 04 WING: X1 steps out (slow), then replay: the other four adjust
    d = dur['wing']
    e1 = EV[0]
    t_ball, t_oth = L('wing', 2, 'wing'), L('wing', 11, 'wing')
    p_set = max(m['end'] for m in e1['defender_moves'].values()) + 0.05
    rm = [[0, rm[-1][1]], [t_ball, e1['release']], [t_oth - 0.15, p_set], [t_oth + 0.2, e1['release'] + 0.05], [d - 0.15, p_set + 0.1], [d, p_set + 0.15]]
    sp1 = (p_set - e1['release']) / (t_oth - 0.15 - t_ball)
    assert 0.3 <= sp1 <= 1.0, sp1
    four = [dred(x, e1['release'], e1['defender_moves'][x]['end'], t_oth + 0.15, d, 1.2) for x in ('X2', 'X3', 'X4', 'X5') if x in e1['defender_moves']]
    t_c1 = inv(rm, e1['catch'])
    add('wing', '04 BALL TO THE WING: X1 steps out, the other four adjust (replay)', 'main', rm, still(d),
        [links(0.0, d, l2=False), pdash(e1, 0.0, t_oth), aring(0.0, d), dred('X1', e1['release'], e1['defender_moves']['X1']['end'], t_ball, t_oth, 1.0),
         side(1, t_c1, d)] + four,
        [lab('BALL TO THE WING', t_ball - 0.1, t_oth, 58), lab('EVERYONE ADJUSTS', t_oth, d, 58)], lo=0.0, hi=1.3)
    # ---------------------------------------------------------------- 05 CORNER: responsibility transfer X1 -> X3, the back line rotates
    d = dur['corner']
    e2 = EV[1]
    t_cor, t_rest = r3(W['corner'][2]['end'] - cuts['corner'] - 0.05), L('corner', 8, 'corner')
    p_set2 = max(m['end'] for m in e2['defender_moves'].values()) + 0.1
    p0 = rm[-1][1]
    rm = [[0, p0], [t_cor, e2['release']], [t_cor + (p_set2 - e2['release']) / 0.55, p_set2], [d, max(p_set2 + 0.2, EV[2]['release'] - (r3(s0('rev') - cuts['rev']) + 0.1) * 0.9)]]
    if rm[1][1] - rm[0][1] < 0.1 * (rm[1][0] - rm[0][0]):
        rm[0][1] = rm[1][1] - 0.1 * (rm[1][0] - rm[0][0])
    moved = [x for x in ('X5', 'X4') if x in e2['defender_moves']]
    add('corner', '05 BALL TO THE CORNER: X3 takes the ball (ring X1 -> X3), the back line rotates', 'main', rm, still(d),
        [links(0.0, d), pdash(e2, 0.0, d), aring(0.0, d), side(1, 0.0, d)] +
        [dred(x, e2['release'], e2['defender_moves'][x]['end'], t_rest - 0.2, d, 1.2) for x in moved],
        [lab('BALL TO THE CORNER', t_cor - 0.1, t_rest - 0.2, 58), lab('THE BACK LINE ROTATES', t_rest - 0.2, d, 58)], lo=0.0, hi=1.3)
    # ---------------------------------------------------------------- 06 REVERSE: back to the wing, the top, then SAME RULES, OTHER SIDE
    d = dur['rev']
    e3, e5, e6 = EV[2], EV[4], EV[5]
    t_rv = L('rev', 0, 'rev')
    p_end = max(m['end'] for m in e6['defender_moves'].values()) + 0.15
    rm = [[0, rm[-1][1]], [t_rv + 0.1, e3['release']], [d, p_end]]
    t_c5 = inv(rm, e5['catch'])
    add('rev', '06 REVERSE: O5-O3-O1-O2-O4, continuous recovery, same rules other side', 'main', rm, still(d),
        [links(0.0, d), aring(0.0, d)] + [pdash(e, 0.0, d) for e in EV[2:6]],
        [lab('REVERSE THE BALL', t_rv, t_c5 - 0.2, 58), lab('SAME RULES. OTHER SIDE.', t_c5 - 0.2, d, 58)], lo=0.3, hi=1.3)
    # ---------------------------------------------------------------- 07 PAYOFF: the five fast reversals, nothing but ball, players, structure, ring
    d = dur['pay']
    e11 = EV[10]
    p_fin = max(m['end'] for m in e11['defender_moves'].values()) + 0.2
    rm = [[0, rm[-1][1]], [d - 0.6, p_fin], [d, p_fin + 0.4]]
    t_five = L('five', 0, 'pay') if False else r3(s0('five') - cuts['pay'])
    add('pay', '07 PAYOFF: O4-O3-O2-O5-O4-O1 skips, the whole zone reorganises', 'main', rm, still(d),
        [links(0.0, d), aring(0.0, d)],
        [title(['FIVE DEFENDERS.', 'ONE CONNECTED DEFENCE.'], [1], t_five - 0.05, d + dur['close'], y=150, size=84, noOut=True)], lo=0.3, hi=1.3)
    # ---------------------------------------------------------------- 08 CLOSE: CTA over the settled 2-3 (loop to the first frame) + small logo
    d = dur['close']
    p0 = rm[-1][1]
    rm = [[0, p0], [d, min(PL['main']['duration'], p0 + d)]]
    add('close', '08 CTA over the animation (2-3 set again = loop), small logo', 'main', rm, still(d),
        [links(0.0, d)],
        [lab('FOLLOW FOR MORE EUROPEAN BASKETBALL', 0.05, d, 44, 'white', 1450),
         {'type': 'logo', 'y': 1290, 'from': r3(max(0.0, d - 1.8)), 'to': r3(d)}], lo=0.0)

    kw = ['ONE', 'trouble.', 'Two', 'Three', 'wing,', 'corner,', 'Reverse', 'five', 'connected', 'Five']
    groups = []
    for _, t in LINES:
        n = len(t.split()); k = -(-n // 4); base, extra = divmod(n, k)
        groups += [base + (1 if i < extra else 0) for i in range(k)]
    words_all = [dict(w) for k, _ in LINES for w in W[k]]
    for w_ in words_all:
        w_['text'] = w_['text'].replace('two-three', '2-3')
    hide = [[r3(s0('five') - 0.05), t_end]]
    ep = {'id': 'e2a-z23-reel-v1', 'title': 'HOW THE 2-3 ZONE REALLY WORKS', 'fps': 30, 'voice': voice, 'tail': r3(t_end - e0('close')),
          'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': words_all, 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True,
          'subtitleY': SUB_Y, 'subtitleSize': 46, 'subtitleHide': hide,
          'keywords': kw, 'gradeBottom': 0.12, 'shots': shots, 'plays': {k: PL[k] for k in ('main', 'wrong', 'right')}}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    return {'episode': ep}, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': SPD, 'master_cam': MC, 'hook_cam': HC}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', required=True); ap.add_argument('--voice', default='z23/voice.wav')
    ap.add_argument('--music'); ap.add_argument('--out', required=True); ap.add_argument('--nosubs', action='store_true')
    ap.add_argument('--nographics', action='store_true'); ap.add_argument('--pitch', type=float)
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music, pitch=a.pitch)
    if a.nosubs:
        props['episode']['noSubtitles'] = True
    if a.nographics:
        for s in props['episode']['shots']:
            s['ov3'], s['screen'] = [], []
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta))
