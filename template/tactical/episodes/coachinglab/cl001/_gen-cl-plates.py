#!/usr/bin/env python3
"""E2A COACHING LAB 001 (Continuous 3v2) - 3D plates. Engine, characters, arena and palette of ZONE OVERLOAD V002 (Tactical3D,
v33 athletes, look2, stable overlay keys). Plays cl-hook / cl-3v2 / cl-2v1 (plays_cl001.py, tools/cl001_validate.py PASS).
Colour code (series standard, coaching-lab/README.md): WHITE = ball handler / context, GOLD = the attacker who gets the
advantage and the correct action, soft BLUE = the defender whose choice creates the read, CORAL = the mistake (never red).
Cameras: A = overhead tactical (full court, main), B = elevated behind the attack (yaw -15..-20), no close-ups needed.
Orientation: the 3v2 attacks UP the screen (basket A at the top); the 2v1 phase starts with the same real-world view
(mirror_cam), then the camera turns 180 deg so the new attack also goes up the screen (the reveal of the other basket).

Beats (edit time, cl_edit):
  h1  0.00- 2.95  HOOK: the mistake at game speed (elevated): #1 drives into both defenders
  h2  2.95- 4.05  freeze on the forced shot: #2 OPEN (gold ring + ghost pass line), forced shot (coral)  MISSED ADVANTAGE
  h3  4.05- 4.95  the contested shot misses
  st  4.95-13.25  SOLUTION title + SETUP (overhead, frozen): 3 OFFENSE / 2 DEFENSE in tandem (TOP / RIM), coach, next group
  ln 13.25-16.95  fill three lanes (overhead tracking)
  dm 16.95-25.95  DEMO (elevated, slow): stop the ball -> pass -> back defender leaves -> extra pass -> layup
  k0 25.95-27.70  COACH 3 THINGS (overhead freeze)
  k1 27.70-32.35  1 SPACING: wide lanes, one defender cannot guard two
  k2 32.35-36.85  2 FIX THE DEFENDER: #4 commits, then the pass
  k3 36.85-43.60  3 READ THE BACK DEFENDER: rim protected -> shot option; he jumps out -> extra pass
  p1 43.60-44.40  continuous: the layup goes in (overhead)
  p2 44.40-50.95  coach feed, the two defenders attack the other way, #1 sprints back alone (camera turns 180)
  q  50.95-57.00  2-ON-1: same read, make him commit -> pass or finish
  z  57.00-59.80  CTA: the finish + reset (overhead)
  python3 tactical/episodes/coachinglab/cl001/_gen-cl-plates.py --out /tmp/cl/plates.json --meta-out /tmp/cl/plates-meta.json
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))      # template/
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(T, 'scripts'))
sys.path.insert(0, os.path.join(T, 'tactical', 'episodes', 'pointguard', 'v3'))
from tactical_framing import fit_orbit, master_keys, body_pts  # noqa: E402
from cl_play import mirror_cam  # noqa: E402
import pg3_fx as FX  # noqa: E402
import cl_edit as ED  # noqa: E402

_NAMES = (('H', 'cl-hook'), ('A', 'cl-3v2'), ('B', 'cl-2v1'))
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{n}.json'))) for k, n in _NAMES}
M = {k: v['marks'] for k, v in PL.items()}
HIDE = {k: list(v.get('clHidden', [])) for k, v in PL.items()}
GOLD, WHITE, CORAL, BLUE, NAVY = '#C9A24D', '#FFFFFF', '#FF6B57', '#8DB2F0', '#0B1C3D'
LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.97, 'fog': [60, 150]}
ASPECT = 1080 / 1920
SAFE = (0.06, 0.06, 0.2, 0.24)        # titles above, subtitles below
SAFE_O = (0.05, 0.05, 0.27, 0.25)       # V002: the attacked basket clear of the top title band
RIM = (0.0, 1.575, 3.05)
CORNERS = [(-7.5, 0.0, 0.0), (7.5, 0.0, 0.0), (-7.5, 28.0, 0.0), (7.5, 28.0, 0.0)]
r3 = lambda x: round(x, 3)
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}
W = ED.wt
ON3 = ['O1', 'O2', 'O3', 'X1', 'X2']


def pos(pk, pid, t):
    w = PL[pk]['tracks'][pid]
    t = min(PL[pk]['duration'], max(0.0, t))
    if t <= w[0][0]:
        return w[0][1:3]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:3]


def pts(pk, ids, times, extra=()):
    P = []
    for t in times:
        for i in ids:
            P += body_pts(pos(pk, i, t))
    return P + list(extra)


def cam(pk, ids, times, yaw=0, pitch=42, fov=40, safe=SAFE, dmin=7.0, extra=(RIM,)):
    return {'type': 'orbit', **fit_orbit(pts(pk, ids, times, extra), yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin, dmax=80.0)}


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
    return None


def tmc(pk, rm, t0, t1, ids, yaw, pitch, fov=40, safe=SAFE, step=0.2, look=(0.0, 0.4), dmin=6.0, max_speed=2.2, max_zoom=0.12,
        extra=(RIM,), widen_only=True):
    samples, lt = [], t0
    while True:
        pt = remap_at(rm, lt)
        P = []
        for la in look:
            P += pts(pk, ids, [pt + la])
        samples.append((r3(lt), fit_orbit(P + list(extra), yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin, dmax=80.0)))
        if lt >= t1 - 1e-6:
            break
        lt = min(t1, lt + step)
    return master_keys(samples, max_speed=max_speed, max_zoom=max_zoom, widen_only=widen_only)


def scaled(c, k):
    return dict(c, dist=r3(c['dist'] * k))


# ---------------------------------------------------------------- overlay builders (engine overlay dicts)
def ring(p, a, b, color, size=0.9, edge=True):
    return {'type': 'ring', 'player': p, 'size': size, 'color': color, 'edge': edge, 'from': r3(max(0.0, a)), 'to': r3(b)}


def run(p, t0, t1, a, b, color, w=0.2, consume=True):
    """short route drawn ahead of the player and eaten as he runs it"""
    return {'type': 'arrow3d', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'width': w, 'draw': 0.3, 'consume': consume,
            'from': r3(max(0.0, a)), 'to': r3(b)}


def line(p, p0, p1, a, b, color=WHITE, dashed=True, width=0.08, draw=0.35):
    return {'type': 'route', 'player': p, 't0': 0.0, 't1': 0.01, 'pts': [[r3(p0[0]), r3(p0[1])], [r3(p1[0]), r3(p1[1])]],
            'dashed': dashed, 'color': color, 'width': width, 'draw': draw, 'from': r3(max(0.0, a)), 'to': r3(b)}


def pass_arrow(pk, src, dst, t_rel, t_catch, a, b, color=WHITE, trim=0.55):
    s, d = pos(pk, src, t_rel), pos(pk, dst, t_catch)
    dx, dy = d[0] - s[0], d[1] - s[1]
    L = max(1e-6, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / L, dy / L
    return {'type': 'route', 'player': src, 't0': r3(t_rel), 't1': r3(t_catch),
            'pts': [[r3(s[0] + ux * trim), r3(s[1] + uy * trim)], [r3(d[0] - ux * trim), r3(d[1] - uy * trim)]], 'dashed': True,
            'color': color, 'width': 0.075, 'draw': 0.3, 'from': r3(max(0.0, a)), 'to': r3(b)}


def to_rim(pk, p, t, a, b, color=GOLD, trim=0.6):
    s = pos(pk, p, t)
    dx, dy = RIM[0] - s[0], RIM[1] - s[1]
    L = max(1e-6, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / L, dy / L
    return line(p, (s[0] + ux * trim, s[1] + uy * trim), (RIM[0] - ux * 0.7, RIM[1] - uy * 0.7), a, b, color, dashed=False, width=0.11)


def pin(p, text, a, b, tone='gold', size=32, dy=-46, z=2.0):
    return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(max(0.0, a)), 'to': r3(b), 'size': size, 'z': z, 'dy': dy}


def vision(p, targets, a, b, color=GOLD):
    return {'type': 'focusArc', 'player': p, 'targets': [[r3(x), y] for x, y in targets], 'color': color, 'from': r3(max(0.0, a)),
            'to': r3(b)}


def episode(shots, dur, look=None):
    ep = {'id': 'e2a-cl001-plates', 'title': 'E2A COACHING LAB 001 (3D plates)', 'fps': 30, 'voice': 'cl/silence.wav', 'tail': 0.0,
          'autoSfx': False, 'pinV2': True, 'env': 'game', 'athleteRenderer': 'v33', 'subtitleStyle': 'white', 'noSubtitles': True,
          'words': [{'text': '', 'start': 0.0, 'end': dur}], 'subtitleGroups': [1], 'subtitleHide': [[0.0, dur]], 'keywords': [],
          'gradeBottom': 0.1, 'shots': shots, 'plays': PL, 'stableOvKeys': True}
    if look:
        ep['look2'] = look
        ep['plays'] = {k: dict(v, look2=look) for k, v in PL.items()}
    return ep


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
        assert rm[-1][1] <= PL[pk]['duration'] + 1e-6, ('past the play end', sid, rm[-1][1])
        rm[-1][0] = d
        ov = [o for o in ov3 if o is not None and o['to'] > o['from'] + 0.05]
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': camk,
                      'ov3': ov, 'screen': list(scr), 'sfx': [], 'hide': HIDE[pk]})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'play': pk, 'remap': rm, 'speeds': spd,
                    'fx': [o['type'] for o in ov]})
        cur[0] = r3(cur[0] + d)

    L = lambda rm, pt: r3(inv(rm, pt))
    mH, mA, mB = M['H'], M['A'], M['B']
    # ---------------------------------------------------------------- cameras
    cFullA = cam('A', ['O1', 'O2', 'O3', 'X1', 'X2', 'X3'], [0.0], pitch=24, fov=50, safe=SAFE_O, extra=CORNERS)
    cTitle = dict(scaled(cFullA, 1.22), pitch=14)
    cK0 = cam('A', ON3 + ['X3'], [2.4], pitch=30, fov=50, safe=SAFE_O, extra=(RIM, (0, 0, 0)))
    cSpace = cam('A', ON3, [2.2, 3.0], pitch=34, fov=50, safe=SAFE_O, extra=())
    cFix = cam('A', ['O1', 'O2', 'X1'], [3.4, 4.2, 4.9], yaw=-12, pitch=48, safe=SAFE_O, extra=())
    cRead = cam('A', ['O2', 'X2', 'O3'], [5.0, 6.0, 6.9, 7.55], yaw=-15, pitch=48, safe=SAFE_O)
    cEndA = cam('A', ['O1', 'O2', 'O3', 'X1', 'X2', 'X3'], [8.0, 8.84], pitch=24, fov=50, safe=SAFE_O, extra=CORNERS)
    cB0 = scaled(mirror_cam(cEndA), 1.06)                                       # same real-world view, a touch wider
    cBup = cam('B', ['O1', 'O2', 'X1', 'X3', 'O4', 'O5'], [2.6, 3.2, 3.8], pitch=30, fov=50, safe=SAFE_O)      # turned 180: attack goes up
    cZ = cam('B', ['O1', 'O2', 'X1', 'X3'], [8.2, 9.2], pitch=28, fov=50, safe=SAFE_O, extra=(RIM, (0, 0, 0), (0, 14, 0)))
    # ================================================ h1 HOOK: the mistake at game speed
    e0, e1 = 0.0, 2.95
    d = r3(e1 - e0)
    rm = [[0, 2.75], [d, mH['FORCED']]]
    k = tmc('H', rm, 0, d, ['O1', 'O2', 'X1', 'X2'], yaw=-20, pitch=50, look=(0.0, 0.3), extra=(), max_speed=6.0, max_zoom=0.35,
            widen_only=False)
    add('h1', 'HOOK (elevated, game speed): #1 keeps driving into the two defenders, #2 open on the wing', e0, e1, 'H', rm, k,
        [ring('O2', W('transition') - 0.25, d, GOLD, 0.9)])
    camF = k[-1]['rig']
    # ================================================ h2 freeze on the forced shot
    e0, e1 = 2.95, 4.05
    d = r3(e1 - e0)
    add('h2', 'FREEZE (subtle push-in): forced contested shot (coral) while #2 is open (gold ring + ghost pass line)', e0, e1, 'H',
        [[0, mH['FORCED']], [d, mH['FORCED']]], [key(0, camF), key(d, scaled(camF, 0.95), 'inOut')],
        [ring('O2', 0.0, d, GOLD, 0.9), ring('O1', 0.1, d, CORAL, 0.85),
         pass_arrow('H', 'O1', 'O2', mH['FORCED'], mH['FORCED'], 0.2, d, color=GOLD)],
        scr=[pin('O2', 'OPEN', 0.25, d, tone='gold', size=30)])
    # ================================================ h3 the miss
    e0, e1 = 4.05, 4.95
    d = r3(e1 - e0)
    add('h3', 'THE MISS (contested shot off the rim)', e0, e1, 'H', [[0, mH['FORCED']], [d, mH['FORCED'] + 0.99]],
        [key(0, scaled(camF, 0.95)), key(d, scaled(camF, 0.93), 'inOut')], [])
    # ================================================ st SOLUTION title + SETUP (overhead, frozen)
    e0, e1 = 4.95, r3(W('fill') - 0.1)
    d = r3(e1 - e0)
    tA, t2, tTop, tRim = W('three', 1) - e0, W('two') - e0, W('top') - e0, W('rim', 1) - e0
    add('st', 'SOLUTION + SETUP (overhead A, frozen at the start): 3 attackers (white), 2 defenders in tandem (blue): TOP / RIM; '
        'coach out of bounds with the ball rack side, next group waiting at the far baseline', e0, e1, 'A', [[0, 0.0], [d, 0.0]],
        [key(0, cTitle), key(3.0, cFullA, 'inOut'), key(d, scaled(cFullA, 0.98), 'inOut')],
        [ring('O1', tA, d, WHITE, 1.5), ring('O2', tA + 0.12, d, WHITE, 1.5), ring('O3', tA + 0.24, d, WHITE, 1.5),
         ring('X1', t2, d, BLUE, 1.5), ring('X2', t2 + 0.12, d, BLUE, 1.5)],
        scr=[pin('X1', 'TOP', tTop - 0.1, d, tone='white', size=30), pin('X2', 'RIM', tRim - 0.1, d, tone='white', size=30),
             pin('X3', 'COACH', 0.9, 3.4, tone='white', size=26), pin('O4', 'NEXT GROUP', 0.9, 3.4, tone='white', size=26)])
    # ================================================ ln fill three lanes
    e0, e1 = r3(W('fill') - 0.1), ED.AT['demo']
    d = r3(e1 - e0)
    rm = [[0, 0.0], [d, 3.55]]
    k = tmc('A', rm, 0, d, ON3, yaw=0, pitch=30, fov=50, safe=SAFE_O, look=(0.0, 1.4), max_speed=4.5)
    add('ln', 'FILL THREE LANES (overhead tracking): wide lanes, ball in the middle', e0, e1, 'A', rm, [dict(x) for x in k],
        [run('O1', 0.0, 3.6, 0.0, d, WHITE, 0.26), run('O2', 0.0, 3.6, 0.0, d, GOLD, 0.26), run('O3', 0.0, 3.6, 0.0, d, GOLD, 0.26),
         ring('X1', 0.0, d, BLUE, 1.4), ring('X2', 0.0, d, BLUE, 1.4)])
    # ================================================ dm DEMO (elevated, slow)
    e0, e1 = ED.AT['demo'], ED.AT['coach3']
    d = r3(e1 - e0)
    rm = [[0, 3.55], [W('stops') - e0, 4.55], [W('pass', 1) - e0, mA['pass1']], [W('back', 1) - e0, mA['X2_LEAVES']],
          [W('one', 3) - e0, mA['pass2']], [W('layup') - e0, 7.95], [d, 8.75]]
    k = tmc('A', rm, 0, d, ON3, yaw=-18, pitch=46, look=(0.0, 0.3), max_zoom=0.2, widen_only=False)
    add('dm', 'DEMO (elevated B, slow): #1 attacks the top defender until he stops the ball, pass; the back defender leaves the rim, '
        'extra pass, layup', e0, e1, 'A', rm, k,
        [ring('O1', 0.0, L(rm, mA['pass1']), WHITE, 0.85), ring('X1', W('top', 2) - e0 - 0.3, L(rm, mA['pass1']) + 0.3, BLUE, 0.85),
         pass_arrow('A', 'O1', 'O2', mA['pass1'], mA['pass1_c'], L(rm, mA['pass1']) - 0.15, L(rm, mA['pass1_c']) + 0.5),
         ring('X2', W('back', 1) - e0 - 0.2, L(rm, mA['pass2']), BLUE, 0.85),
         run('X2', mA['X2_LEAVES'], mA['X2_SET'], W('back', 1) - e0 - 0.1, L(rm, mA['X2_SET']) + 0.2, BLUE, 0.16),
         pass_arrow('A', 'O2', 'O3', mA['pass2'], mA['pass2_c'], L(rm, mA['pass2']) - 0.15, L(rm, mA['pass2_c']) + 0.4, color=GOLD),
         ring('O3', L(rm, mA['pass2']) - 0.1, L(rm, mA['layup']), GOLD, 0.9), FX.hoop(L(rm, mA['layup_in']) - 0.05, d)])
    # ================================================ k0 COACH 3 THINGS (overhead freeze)
    e0, e1 = ED.AT['coach3'], ED.AT['spacing']
    d = r3(e1 - e0)
    add('k0', 'COACH 3 THINGS (overhead freeze, the three lanes)', e0, e1, 'A', [[0, 2.4], [d, 2.4]],
        [key(0, scaled(cK0, 1.04)), key(d, cK0, 'inOut')], [])
    # ================================================ k1 SPACING
    e0, e1 = ED.AT['spacing'], ED.AT['fix']
    d = r3(e1 - e0)
    rm = [[0, 2.0], [d, 3.5]]
    lanes = []
    for p in ('O2', 'O1', 'O3'):
        a, b = pos('A', p, 1.8), pos('A', p, 4.3)
        lanes.append(line(p, (a[0], a[1]), (a[0] + 0.0 * (b[0] - a[0]), 9.0), 0.25, d, GOLD if p != 'O1' else WHITE, True, 0.2, 0.5))
    add('k1', '1 SPACING (overhead, slow): three wide lanes; one defender cannot guard two players', e0, e1, 'A', rm,
        [key(0, cSpace), key(d, scaled(cSpace, 0.97), 'inOut')],
        lanes + [vision('X1', [(0.0, 'O1'), (0.0, 'O2')], W('defender', 3) - e0 - 0.2, d, color=BLUE)])
    # ================================================ k2 FIX THE DEFENDER
    e0, e1 = ED.AT['fix'], ED.AT['read']
    d = r3(e1 - e0)
    t_com = W('commits') - e0
    rm = [[0, 3.0], [t_com, mA['X1_SET']], [t_com + 0.63, 4.25], [W('pass', 3) - e0, mA['pass1']], [d, 5.4]]
    add('k2', '2 FIX THE DEFENDER (elevated): #1 attacks #4 until he commits (blue ring, COMMITS), then the pass', e0, e1, 'A', rm,
        [key(0, scaled(cFix, 1.03)), key(d, cFix, 'inOut')],
        [ring('X1', 0.2, d, BLUE, 0.85), ring('O1', 0.2, L(rm, mA['pass1']), WHITE, 0.8),
         pass_arrow('A', 'O1', 'O2', mA['pass1'], mA['pass1_c'], L(rm, mA['pass1']) - 0.25, d)],
        scr=[pin('X1', 'COMMITS', t_com - 0.2, L(rm, mA['pass1']) + 0.2, tone='white', size=30)])
    # ================================================ k3 READ THE BACK DEFENDER
    e0, e1 = ED.AT['read'], ED.AT['prog']
    d = r3(e1 - e0)
    t_fr = 3.1
    rm = [[0, mA['pass1']], [1.0, 5.02], [t_fr, 5.02], [ED.AT['read2'] + 0.55 - e0, mA['X2_SET']], [W('extra') - e0, mA['pass2']],
          [d, mA['pass2_c']]]
    t_if, t_out = W('if', 1) - e0, W('if', 2) - e0
    add('k3', '3 READ THE BACK DEFENDER (elevated): rim protected -> the shot is there (gold arrow); he jumps out -> extra pass',
        e0, e1, 'A', rm, [key(0, cRead), key(d, scaled(cRead, 0.98), 'inOut')],
        [ring('X2', 0.0, d, BLUE, 0.9),
         to_rim('A', 'O2', mA['pass1_c'], t_if - 0.1, t_fr + 0.15),
         run('X2', mA['X2_LEAVES'], mA['X2_SET'], t_out - 0.1, L(rm, mA['X2_SET']) + 0.3, BLUE, 0.16),
         pass_arrow('A', 'O2', 'O3', mA['pass2'], mA['pass2_c'], L(rm, mA['pass2']) - 0.3, d, color=GOLD)],
        scr=[pin('O2', 'SHOT', t_if + 0.3, t_fr + 0.15, tone='gold', size=30)])
    # ================================================ p1 continuous: the layup goes in
    e0, e1 = ED.AT['prog'], 44.4
    d = r3(e1 - e0)
    add('p1', 'CONTINUOUS (overhead A): the layup goes in, #1 turns to sprint back', e0, e1, 'A', [[0, 7.95], [d, mA['CUT_TO_2V1']]],
        [key(0, cEndA), key(d, cEndA)], [])
    # ================================================ p2 coach feed, other way, lone defender (camera turns 180)
    e0, e1 = 44.4, ED.AT['twoone']
    d = r3(e1 - e0)
    rm = [[0, 0.0], [W('feeds') - e0, mB['feed']], [W('feeds') - e0 + 0.65, mB['FEED_C']], [W('attack', 3) - e0, 2.6],
          [W('alone') - e0, 3.6], [d, 3.85]]
    t_two = W('defenders', 2) - e0
    add('p2', 'MAKE IT CONTINUOUS (overhead, then the camera turns 180 deg): coach feeds #5, #5 and #4 attack the other basket, '
        '#2 and #3 exit to the corners (next defenders), #1 sprints back alone', e0, e1, 'B', rm,
        [key(0, cB0), key(t_two - 0.6, cB0), key(t_two + 1.6, cBup, 'inOut'), key(d, scaled(cBup, 0.97), 'inOut')],
        [ring('X3', 0.4, L(rm, mB['FEED_C']) + 0.3, WHITE, 1.4),
         pass_arrow('B', 'X3', 'O1', mB['feed'], mB['FEED_C'], L(rm, mB['feed']) - 0.3, L(rm, mB['FEED_C']) + 0.3),
         ring('O1', t_two - 0.2, d, WHITE, 1.4), ring('O2', t_two - 0.1, d, GOLD, 1.4),
         ring('X1', W('middle') - e0 - 0.2, d, BLUE, 1.5)],
        scr=[pin('X3', 'COACH FEED', 0.4, L(rm, mB['FEED_C']) + 0.3, tone='white', size=28),
             pin('O1', 'NEW ATTACK', t_two - 0.2, W('middle') - e0 - 0.2, tone='gold', size=28),
             pin('O4', 'NEXT DEFENDERS', t_two + 0.3, W('middle') - e0 - 0.2, tone='white', size=24),
             pin('X1', 'LONE DEFENDER', W('middle') - e0 - 0.1, d, tone='white', size=30)])
    # ================================================ q 2-ON-1: same read
    e0, e1 = ED.AT['twoone'], 57.0
    d = r3(e1 - e0)
    rm = [[0, 3.85], [W('commit') - e0, mB['X1_SET']], [W('pass', 5) - e0, mB['pass']], [W('finish') - e0, mB['CATCH']], [d, 7.9]]
    k = tmc('B', rm, 0, d, ['O1', 'O2', 'X1'], yaw=-15, pitch=46, safe=SAFE_O, look=(0.0, 0.4), max_zoom=0.2, widen_only=False)
    t_mk = W('make', 3) - e0
    add('q', '2-ON-1 (elevated, same read): #1 alone; make him commit -> pass (dashed) or finish (gold arrow); he commits -> pass, '
        'layup', e0, e1, 'B', rm, k,
        [ring('X1', 0.0, L(rm, mB['pass']) + 0.2, BLUE, 0.9), ring('O1', 0.0, L(rm, mB['pass']), WHITE, 0.85),
         to_rim('B', 'O1', mB['X1_SET'] - 0.25, t_mk - 0.1, L(rm, mB['pass']) + 0.1),
         pass_arrow('B', 'O1', 'O2', mB['pass'], mB['CATCH'], t_mk - 0.1, L(rm, mB['CATCH']) + 0.4, color=GOLD),
         ring('O2', L(rm, mB['pass']) - 0.1, d, GOLD, 0.9)],
        scr=[pin('X1', '2 v 1', 0.15, W('same') - e0, tone='white', size=30)])
    # ================================================ z CTA: finish + reset
    e0, e1 = 57.0, ED.DUR
    d = r3(e1 - e0)
    rm = [[0, 7.9], [d, PL['B']['duration']]]
    add('z', 'CTA (camera rises to the overhead): the layup goes in, the next group is ready', e0, e1, 'B', rm,
        [key(0, k[-1]['rig']), key(1.6, cZ, 'inOut'), key(d, scaled(cZ, 1.02), 'inOut')],
        [FX.hoop(L(rm, mB['layup_in']) - 0.05 if mB['layup_in'] > 7.9 else 0.0, 1.6)])
    dur = r3(cur[0])
    assert abs(dur - ED.DUR) < 0.02, dur
    props = {'episode': episode(shots, dur, look=look)}
    return props, {'duration': dur, 'map': MAP}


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
