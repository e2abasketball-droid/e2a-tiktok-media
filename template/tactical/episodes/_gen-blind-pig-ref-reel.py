#!/usr/bin/env python3
"""E2A SPORTS - BLIND PIG ACTION, REFERENCE-ACCURATE V01 (owner brief 2026-12-07 00:16Z). Independent of the 2026-11-19
Blind Pig (blind-pig*.json, untouched). Play: tactical/plays/blindpig-ref-a.json (specs/_gen-blindpig-ref.py), the MSU vs Duke
master possession of the owner's reference (ref 16.0-25.9 s; sheet in /mnt/project-files/.../01_REFERENCE/). No screens.
Voice: ONE Nathaniel take (549 cr) re-timed at zero cost by blind-pig-ref/_voice-bpr.py.

Story (owner sec. 4-5): HOOK (O2 fights for the pass, freeze, red X, STOP FIGHTING FOR THE PASS) -> REWIND (0.6 s) ->
SETUP (positions, DENIAL) -> HIGH POST (flash + entry) -> BACKDOOR (slow plant + change of direction, gold route, footprint)
-> PASS + FINISH (open lane, pass lane, rim glow) -> RECAP (replay of the cut, DENIAL -> HIGH POST -> BACKDOOR) -> logo.
Rule: first the position, then the decision, then the movement; max 2 tactical overlays + labels at a time.
  python3 tactical/episodes/_gen-blind-pig-ref-reel.py --words W.json --voice blindpigref/voice.wav --music M --out props.json
"""
import argparse, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PLAY = json.load(open(os.path.join(T, 'tactical', 'plays', 'blindpig-ref-a.json')))
PL = {'A': PLAY}
M = PLAY['marks']
GOLD, WHITE, RED, GREEN = '#C9A24D', '#FFFFFF', '#E5483A', '#3FBF7F'
TITLE_Y, CHIP_Y, SUB_Y = 190, 330, 1610
LINES = [('hook', 'STOP fighting for the pass!'),
         ('setup', 'When your defender denies you, punish him with this.'),
         ('name', 'This is the Blind Pig Action. Watch the defender denying the wing.'),
         ('high', 'Instead of forcing the pass, move the ball to the high post.'),
         ('cut', 'Now watch the cutter. He plants, changes direction, and attacks behind his defender.'),
         ('reveal', 'The high post reads the cut and finds him at the rim. Wide open.'),
         ('lesson', "Don't fight the denial. Read it."),
         ('close', 'Go backdoor.')]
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


YAW, PITCH = -16, 40          # ball side (x < 0) slightly toward camera; elevated three-quarter tactical view, never rotated mid-action


def build(words, voice, music):
    W = line_words(words)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    t_end = r3(e0('close') + 1.25)
    cuts = {'hook': 0.0, 'name': wd('setup', 5) - 0.15, 'high': s0('high') - 0.15, 'cut': s0('cut') - 0.1, 'reveal': s0('reveal') - 0.1,
            'lesson': s0('lesson') - 0.1, 'close': r3(e0('close') + 0.05)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(wd(k, i) - cuts[sh])
    shots, SP = [], {}

    def add(sid, name, rm, cam, ov3, scr, lo=0.2, hi=1.25, rewind=False, **extra):
        SP[sid] = speeds(rm, lo, hi, sid, rewind)
        shots.append({'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': 'A', 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': ov3, 'screen': scr, 'sfx': [], **extra})

    deny_pt = M['deny'] + 0.1
    # ---------------------------------------------------------------- 01 HOOK: O2 fights for the pass; freeze on the denial; red X
    d = dur['hook']
    t_fz = 1.0                                      # freeze from here (STOP lands at 0.16 s)
    rm = [[0, deny_pt - 0.55], [t_fz, deny_pt], [d, deny_pt]]
    o1, o2 = pos('O1', deny_pt), pos('O2', deny_pt)
    xmark = [r3(o1[0] + (o2[0] - o1[0]) * 0.55), r3(o1[1] + (o2[1] - o1[1]) * 0.55)]
    cam = tmc(rm, 0.0, t_fz, lambda pt: (['O1', 'O2', 'X2', 'X1'], RIM3[:1]), YAW, PITCH, fov=48, safe=(0.06, 0.06, 0.26, 0.21))
    push = dict(cam[-1]['rig']); push['dist'] = r3(push['dist'] * 0.86)
    cam = cam + [key(d, push, 'inOut')]
    add('hook', '01 HOOK: O2 fights for the pass, X2 denies; freeze, red X on the lane', rm, cam,
        [lring('X2', 0.0, d, RED), lring('O2', 0.0, d), lane('O1', 'O2', 0.25, d, RED, 1.3), {'type': 'blocked', 'at': xmark, 'color': RED, 'from': r3(t_fz), 'to': r3(d)}],
        [{'type': 'freeze', 'label': '', 'from': r3(t_fz), 'to': r3(d)},
         title(['STOP FIGHTING', 'FOR THE PASS'], [0], 0.12, d, size=100, noOut=True)], lo=0.0)
    # ---------------------------------------------------------------- 02 REWIND + SETUP: positions first, then the denial
    d = dur['name']
    rw = 0.6
    t_this, t_watch, t_wing = r3(wd('name', 0) - cuts['name']), L('name', 6, 'name'), L('name', 11, 'name')
    rm = [[0, deny_pt], [rw, 0.0], [t_this + 0.9, 0.0], [d, M['deny']]]
    ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
    wide = fit_orbit(pts_at(ALL, 0.0), YAW, PITCH, 52, ASPECT, safe=SAFE)
    cam = [key(0, {'type': 'orbit', **wide}), key(d, {'type': 'orbit', **wide})]
    add('name', '02 REWIND -> SETUP: all ten players, then the denial on the right wing', rm, cam,
        [lring('O2', t_watch - 0.2, d), lring('X2', t_watch - 0.2, d, RED), red_route('X2', 0.0, M['deny'], t_watch, d, 0.9),
         lane('O1', 'O2', t_wing - 0.1, d, RED, 1.1)],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)},
         lab('BLIND PIG ACTION', t_this - 0.05, t_watch - 0.1, 58), lab('DENIAL', t_watch - 0.1, d, 64, 'red')], lo=0.0, rewind=True)
    # ---------------------------------------------------------------- 03 HIGH POST: flash + entry (real speed-ish, slow on the catch)
    d = dur['high']
    t_move, t_post = L('high', 5, 'high'), L('high', 10, 'high')
    rm = [[0, M['deny']], [t_post + 0.25, M['entry'] + 0.05], [d, M['catch4'] + 0.1]]
    t_en, t_c4 = inv(rm, M['entry']), inv(rm, M['catch4'])
    cam = tmc(rm, 0.0, d, lambda pt: (['O1', 'O4', 'O2', 'X2', 'X4'], []), YAW, PITCH, fov=50)
    add('high', '03 HIGH POST: O4 flashes from the lane, O1 enters to him', rm, cam,
        [lring('X2', 0.0, t_move, RED), gold_route('O4', M['flash'], M['catch4'], 0.2, d, 0.9), lring('O4', t_move - 0.1, d),
         lane('O1', 'O4', t_en - 0.35, t_c4 + 0.1, WHITE, 1.1)],
        [lab('HIGH POST', t_move - 0.1, d, 64)], lo=0.2)
    # ---------------------------------------------------------------- 04 BACKDOOR: slow plant + change of direction, X2 beaten
    d = dur['cut']
    t_pl, t_ch, t_at = L('cut', 5, 'cut'), L('cut', 6, 'cut'), L('cut', 9, 'cut')
    rm = [[0, M['catch4'] + 0.1], [t_pl - 0.2, M['catch4'] + 0.1], [t_pl - 0.1, M['plant']], [t_at, M['cut'] + 0.22], [d, M['pass'] - 0.15]]
    t_cut = inv(rm, M['cut'])
    o2p = pos('O2', M['plant'] + 0.05)
    cam = tmc(rm, 0.0, d, lambda pt: (['O2', 'X2'], [(-2.0, 2.7, 0.0)]), YAW, PITCH + 4, fov=46, dmin=5.0, look=(0.0, 0.25, 0.5), safe=(0.08, 0.08, 0.22, 0.24))
    add('cut', '04 BACKDOOR: O2 sells, plants, turns the hips and cuts behind X2 (slow motion)', rm, cam,
        [lring('O2', 0.0, d),
         {'type': 'glow', 'at': [r3(o2p[0]), r3(o2p[1])], 'r': 0.45, 'color': GOLD, 'from': r3(t_pl - 0.1), 'to': r3(t_cut + 0.3)},
         gold_route('O2', M['cut'] - 0.05, M['pass'], t_cut - 0.1, d, 1.0), red_route('X2', M['x2turn'], M['pass'], t_cut + 0.4, d, 0.8)],
        [lab('PLANT', t_pl - 0.15, t_at - 0.1, 60), lab('BACKDOOR', t_at - 0.1, d, 64)], lo=0.15)
    # ---------------------------------------------------------------- 05 READ + PASS + FINISH: open lane, pass, layup, rim glow
    d = dur['reveal']
    t_rd, t_fd, t_rim, t_wide = L('reveal', 3, 'reveal'), L('reveal', 7, 'reveal'), L('reveal', 11, 'reveal'), L('reveal', 12, 'reveal')
    rm = [[0, M['pass'] - 0.15], [t_rd, M['pass'] - 0.15], [t_rd + 0.45, M['pass']], [t_rim + 0.15, M['catch'] + 0.25], [t_wide + 0.2, M['make']],
          [d, min(PLAY['duration'] - 0.05, M['make'] + 0.6)]]
    t_pa, t_ca, t_mk = inv(rm, M['pass']), inv(rm, M['catch']), inv(rm, M['make'])
    c2 = pos('O2', M['catch'])
    gap = [r3(c2[0] * 0.75 + pos('O2', M['pass'])[0] * 0.25), r3(c2[1] * 0.75 + pos('O2', M['pass'])[1] * 0.25)]

    def ids_rv(pt):
        if pt < M['catch']:
            return (['O4', 'O2', 'X2'], RIM3[:1])
        return (['O2', 'X2'], RIM3)
    cam = tmc(rm, 0.0, d, ids_rv, YAW, PITCH, fov=48, look=(0.0, 0.4, 0.8))
    add('reveal', '05 READ: O4 sees the cut, bounce pass, catch in stride, layup', rm, cam,
        [lring('O2', 0.0, d), {'type': 'openSpace', 'at': gap, 'r': 0.7, 'color': GOLD, 'from': 0.0, 'to': r3(t_pa + 0.1)},
         lane('O4', 'O2', t_pa - 0.25, t_ca + 0.05, GOLD, 1.2), red_route('X2', M['x2turn'], M['catch'], 0.0, t_ca + 0.3, 0.8),
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.75, 'color': GOLD, 'from': r3(t_mk + 0.02), 'to': r3(d)}],
        [lab('OPEN LANE', 0.0, t_pa + 0.05, 60), lab('WIDE OPEN', t_ca, d, 64, 'gold')], lo=0.2)
    # ---------------------------------------------------------------- 06 RECAP: replay of the decisive cut, closer, same court side
    d = dur['lesson']
    rm = [[0, M['flash'] + 0.9], [d, min(M['catch'] + 0.2, M['flash'] + 0.9 + d * 0.85)]]
    cam = tmc(rm, 0.0, d, lambda pt: (['O4', 'O2', 'X2'], RIM3[:1]), YAW + 6, PITCH - 4, fov=48)
    add('lesson', '06 RECAP: DENIAL -> HIGH POST -> BACKDOOR (replay)', rm, cam,
        [lring('O4', 0.0, d), gold_route('O2', M['cut'] - 0.05, M['catch'], 0.0, d, 1.0), red_route('X2', M['x2turn'], M['catch'], 0.0, d, 0.8)],
        [{'type': 'rewind', 'label': 'REPLAY', 'from': 0.0, 'to': 0.35},
         title(['DENIAL → HIGH POST', '→ BACKDOOR'], [1], 0.1, d, size=78)], lo=0.2, hi=1.0)
    # ---------------------------------------------------------------- 07 CLOSE: "Go backdoor." on the last frame, then 1.2 s logo
    d = dur['close']
    endp = rm[-1][1]
    add('close', '07 CLOSE: E2A logo', [[0, endp], [d, endp]], [key(0, cam[-1]['rig']), key(d, cam[-1]['rig'])], [],
        [{'type': 'scrim', 'opacity': 0.86, 'from': 0.0, 'to': r3(d)},
         title(['BLIND PIG', 'GO BACKDOOR'], [1], 0.0, d, y=600, size=96),
         {'type': 'logo', 'big': True, 'y': 1120, 'from': 0.0, 'to': r3(d)}], lo=0.0)

    kw = ['STOP', 'denies', 'Blind', 'Pig', 'denying', 'high', 'post.', 'plants,', 'behind', 'rim.', 'open.', 'denial.', 'backdoor.']
    groups = []
    for _, t in LINES:
        n = len(t.split()); k = -(-n // 4); base, extra = divmod(n, k)
        groups += [base + (1 if i < extra else 0) for i in range(k)]
    hide = [[0.0, r3(s0('setup') - 0.05)], [r3(cuts['lesson']), r3(s0('lesson') + 0.01)], [r3(cuts['close']), t_end]]
    ep = {'id': 'e2a-blind-pig-reference-accurate-v01', 'title': 'BLIND PIG ACTION (reference-accurate) V01', 'fps': 30, 'voice': voice,
          'tail': r3(t_end - e0('close')), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [w for k, _ in LINES for w in W[k]], 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True,
          'subtitleY': SUB_Y, 'subtitleSize': 48, 'subtitleHide': hide, 'keywords': kw, 'gradeBottom': 0.15, 'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    return {'episode': ep}, {'duration': t_end, 'cuts': {k: r3(x) for k, x in cuts.items()}, 'dur': dur, 'speeds': SP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', required=True); ap.add_argument('--voice', default='tactical/blindpigref/voice.wav')
    ap.add_argument('--music'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta))
