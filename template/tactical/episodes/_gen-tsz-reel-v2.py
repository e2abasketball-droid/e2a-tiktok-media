#!/usr/bin/env python3
"""E2A BASKETBALL - TRIPLE SCREEN ZONE OVERLOAD **V2** (owner brief 2026-12-08 16:28Z). 9:16 reel, 1080x1920, 30 fps.
V1 (_gen-tsz-reel.py) and its master stay untouched; SAME validated plays (tsz-shoot / tsz-kick / tsz-cut, 73/73 + 80/80),
same characters, court, cameras system, helpers. What changes is the story and the graphics:
  hook  RECOGNISABLE PROBLEM -> SOLUTION PROMISE -> DEMONSTRATION: "Can't break a 2-3 zone? Run this."
        (the zone as protagonist -> preview of the 2v1 -> tactical rewind to the start on "Run this.")
  cause -> effect: SCREEN 1 / 2 / 3 each with its defensive consequence (late, detoured recovery), blind screen shown
        simultaneous with O3's drive in one wide, higher frame
  payoff: E2A DYNAMIC NUMERICAL ADVANTAGE (src/t3d/advantage3d.tsx + advCount): three screen marks -> O3, O2 green rings ->
        X3 red -> overload area -> "2 VS 1" on "two-on-one advantage" -> 0.5 s editorial freeze of the whole scene
  reads from the same frame and camera (rewinds), one graphic protagonist each: shot space / passing window / cutter path
  sequential comparison SHOOT -> KICK -> CUT, close 3 SCREENS / 2 VS 1 / 3 OPTIONS + CTA + logo.
AUDIO FIRST: ONE continuous Nathaniel take (tsz/v2/_voice-tsz2.py), never cut; only the play speed adapts (0.3-1.3x).

  python3 tactical/episodes/_gen-tsz-reel-v2.py --out props.json [--voice tsz2/mix.final.wav] [--adv area|triangle]
                                               [--hook A|B]  (B = hook B opening only, for the hook test)
"""
import argparse, importlib.util, json, os

D = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('tszv1', os.path.join(D, '_gen-tsz-reel.py'))
V = importlib.util.module_from_spec(spec); spec.loader.exec_module(V)
PL, MS, MK, MC, DEC = V.PL, V.MS, V.MK, V.MC, V.DEC
r3, key, pos, inv, speeds, still, tmc, RIM3 = V.r3, V.key, V.pos, V.inv, V.speeds, V.still, V.tmc, V.RIM3
dred, yel, lring, pring, lab, title, pin, links, pdash, facing = V.dred, V.yel, V.lring, V.pring, V.lab, V.title, V.pin, V.links, V.pdash, V.facing
GOLD, WHITE, RED, GREEN = V.GOLD, V.WHITE, V.RED, '#3DDC84'
ALL, SUB_Y = V.ALL, V.SUB_Y
WORDS = os.path.join(D, 'tsz', 'v2', 'tsz2.words.json')
ADV_PITCH = float(os.environ.get('TSZ2_ADV_PITCH', '38'))

LINES = [('hook', "Can't break a two-three zone? Run this."),
         ('setup', 'One passes to three, while two and four exchange positions.'),
         ('scr12', 'One and four screen both top defenders, and three uses both screens to attack the opposite side.'),
         ('scr3', 'At the same time, five screens the middle defender.'),
         ('adv', 'Those three screens create a two-on-one advantage on the opposite side.'),
         ('r1', 'If the defender stays with the corner, take the shot.'),
         ('r2', 'If he steps up, draw him in and find the corner.'),
         ('r3', 'If the baseline opens up, hit the cutter.'),
         ('sum', 'Three screens. Three options.'),
         ('ask', 'How would you guard it?'),
         ('close', 'Follow for more European basketball.')]
GROUPS = {'hook': [5, 2], 'setup': [4, 6], 'scr12': [4, 3, 4, 6], 'scr3': [4, 5], 'adv': [3, 4, 4], 'r1': [6, 4],
          'r2': [4, 3, 4], 'r3': [5, 3], 'sum': [2, 2], 'ask': [5], 'close': [3, 2]}
HOOKB = ('hookb', 'Stop forcing shots against the two-three zone. Do this instead.')


def line_words(words, lines):
    res, i = {}, 0
    for k, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [V.norm(w['text']) for w in seg] == [V.norm(x) for x in text.split()], (k, [w['text'] for w in seg])
        res[k] = seg; i += n
    assert i == len(words), (i, len(words))
    return res


def adv(fr, to, style, at, focus=None, helpers=('X2', 'X5', 'X1'), area_op=0.2):
    """E2A Dynamic Numerical Advantage, 2 attackers (O3 ball, O2 corner) vs 1 defender (X3); helpers still recovering"""
    o = {'type': 'numAdvantage', 'attackers': ['O3', 'O2'], 'defenders': ['X3'], 'helpers': list(helpers), 'style': style,
         'ball': False, 'pad': 0.85, 'areaOpacity': area_op, 'at': at, 'from': r3(fr), 'to': r3(to)}
    if focus:
        o['focus'] = focus
    return o


def count(fr, to, sub='NUMERICAL ADVANTAGE', dy=-330, size=150):
    return {'type': 'advCount', 'players': ['O3', 'O2', 'X3'], 'nA': 2, 'nD': 1, 'sub': sub, 'dy': dy, 'dx': -40, 'size': size, 'from': r3(fr), 'to': r3(to)}


def space(at, r, fr, to, rx=None, angle=0.0, color=GREEN):
    o = {'type': 'openSpace', 'at': [r3(at[0]), r3(at[1])], 'r': r, 'color': color, 'angle': angle, 'from': r3(fr), 'to': r3(to)}
    if rx:
        o['rx'] = rx
    return o


def lane(a, b, fr, to, w=1.2):
    return {'type': 'passLane', 'src': a, 'dst': b, 'color': WHITE, 'w': w, 'from': r3(fr), 'to': r3(to)}


def screens3(fr, to, pins=True):
    """the three screens as small numbered floor marks at their screeners (cause of the advantage)"""
    ov, sc = [], []
    for n, (s_, d_, bt) in enumerate([('O1', 'X1', MS['bump1']), ('O4', 'X2', MS['bump2']), ('O5', 'X5', MS['bump3'])], 1):
        ov.append({'type': 'screen', 'player': s_, 'n': n, 'facing': facing('shoot', s_, d_, bt), 'flat': True,
                   'from': r3(fr + 0.1 * (n - 1)), 'to': r3(to)})
        if pins:
            sc.append(pin(s_, str(n), fr + 0.1 * (n - 1), to, 'gold', 40))
    return ov, sc


def build(words, voice, style='area', hook='A', hookb_words=None):
    W = line_words(words, LINES)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    ws = lambda k, i: W[k][i]['start']
    we = lambda k, i: W[k][i]['end']
    t_end = r3(e0('close') + 1.25)
    cuts = {'hookP': 0.0, 'hookS': r3(we('hook', 4) - 0.2), 'run': r3(ws('hook', 5) - 0.04), 'setup': r3(s0('setup') - 0.12),
            'scr12': r3(s0('scr12') - 0.1), 'scr3': r3(s0('scr3') - 0.12), 'adv': r3(s0('adv') - 0.1), 'r1': r3(s0('r1') - 0.06),
            'r2': r3(s0('r2') - 0.06), 'r3': r3(s0('r3') + 0.3), 'cmp': r3(ws('sum', 2) - 0.3), 'close': r3(s0('close') - 0.1)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(ws(k, i) - cuts[sh])
    shots, SP = [], {}

    def add(sid, name, play, rm, cam, ov3, scr, lo=0.3, hi=1.3, rewind=False):
        SP[sid] = speeds(rm, lo, hi, sid, rewind)
        shots.append({'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': play, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': ov3, 'screen': scr, 'sfx': []})

    cam_all = still('shoot', [0.0, 1.2, 2.5], ALL, 0, 36, fov=52)
    cam_zone = still('shoot', [0.0, 0.4], V.DEF + ['O1', 'O3', 'O2'], 0, 36, fov=50, safe=(0.05, 0.05, 0.27, 0.12))
    # adv camera: stable, O3 + O2 + X3 + paint + rim + the recovering defenders; extra right margin (IG/TikTok right rail)
    cam_adv = still('shoot', [DEC - 1.0, DEC], ['O3', 'O2', 'X3', 'X2', 'X5'], 0, ADV_PITCH, fov=48, extra=RIM3[:1],
                    safe=(0.06, 0.15, 0.24, 0.24))

    # ------------------------------------------------ HOOK 1: PROBLEM - the zone (defenders are the protagonists), title on frame 0
    d = dur['hookP']
    rm = [[0, 0.0], [d, 0.25]]
    add('hookP', "01 HOOK PROBLEM: CAN'T BREAK A 2-3 ZONE? (connected zone, defenders lit)", 'shoot', rm, [key(0, cam_zone), key(d, cam_zone)],
        [links(-0.6, d, 1.0)] + [pring(x, -0.6, d, RED, 0.9) for x in V.DEF],
        [title(["CAN'T BREAK A", '2-3 ZONE?'], [1], -0.6, d, size=124, noOut=True)], lo=0.0)
    # ------------------------------------------------ HOOK 2: SOLUTION PREVIEW - match cut to the overload (no reads, no counter yet)
    d = dur['hookS']
    rm = [[0, DEC - 0.45], [d, DEC - 0.05]]
    add('hookS', '02 HOOK PREVIEW: O3 ball right side, O2 open corner, X3 caught between them', 'shoot', rm, [key(0, cam_adv), key(d, cam_adv)],
        [adv(0.0, d, style, {'rings': 0.0, 'def': 0.15, 'links': 0.2, 'area': 0.1, 'helpers': 9}, helpers=())],
        [title(["CAN'T BREAK A", '2-3 ZONE?'], [1], -0.6, d, size=124, noOut=True)], lo=0.0)
    # ------------------------------------------------ HOOK 3: RUN THIS. - tactical rewind back to the starting formation
    d = dur['run']
    rm = [[0, DEC - 0.05], [max(0.35, d - 0.35), 0.0], [d, 0.0]]
    add('run', '03 RUN THIS: fast tactical rewind to the start', 'shoot', rm,
        [key(0, cam_adv), key(max(0.35, d - 0.35), cam_all, 'inOut'), key(d, cam_all)], [],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(d)}, title(['RUN THIS.'], [0], 0.0, d, y=330, size=132)], lo=0.0, rewind=True)
    # ------------------------------------------------ SETUP: 1 -> 3, 2 and 4 exchange
    d = dur['setup']
    t_ex = L('setup', 4, 'setup')
    p_end = 2.55
    rm = [[0, 0.0], [d, p_end]]
    t_c1 = inv(rm, MS['catch1'])
    add('setup', '04 SETUP: O1 -> O3, O2/O4 exchange, the zone shifts', 'shoot', rm, [key(0, cam_all), key(d, cam_all)],
        [links(0.0, d, 0.5), pdash('O1', 'O3', MS['pass1'], MS['catch1'], 0.0, d), V.prev(V.DEF, MS['pass1'], p_end + 0.5, t_c1 - 0.1, d),
         yel('O2', MS['catch1'] - 0.2, MS['o2corner'], t_ex - 0.2, d, 1.2), yel('O4', MS['catch1'] - 0.2, MS['o2corner'], t_ex - 0.2, d, 1.2)],
        [lab('1 → 3', 0.05, t_ex - 0.1, 64), lab('2 & 4 EXCHANGE', t_ex - 0.1, d, 56)], lo=0.0)
    # ------------------------------------------------ SCREENS 1 + 2: each screen -> its consequence (detoured, late recovery)
    d = dur['scr12']
    p_u = MS['use2'] + 0.2
    rm = [[0, p_end], [d, p_u]]
    t_b1, t_b2 = inv(rm, MS['bump1']), inv(rm, MS['bump2'])
    t_s1, t_s2 = inv(rm, MS['scr1Set']), inv(rm, MS['scr2Set'])
    t_three = L('scr12', 8, 'scr12')
    camU = tmc('shoot', rm, 0.0, d, lambda pt: (['O3', 'O1', 'O4', 'X1', 'X2', 'O2'], []), 0, 42, fov=50)
    ov = [{'type': 'screen', 'player': 'O1', 'n': 1, 'facing': facing('shoot', 'O1', 'X1', MS['bump1']), 'flat': True, 'from': r3(t_s1 - 0.1), 'to': r3(d)},
          {'type': 'screen', 'player': 'O4', 'n': 2, 'facing': facing('shoot', 'O4', 'X2', MS['bump2']), 'flat': True, 'from': r3(t_s2 - 0.1), 'to': r3(d)},
          lring('O1', t_s1 - 0.1, t_b1 + 0.6), lring('X1', t_s1 - 0.1, t_b1 + 0.9, RED),
          lring('O4', t_s2 - 0.1, t_b2 + 0.6), lring('X2', t_s2 - 0.1, t_b2 + 0.9, RED),
          yel('O3', MS['o3go'], MS['decide'], t_three - 0.3, d, 1.6),
          dred('X1', MS['bump1'] - 0.2, MS['x1rec'], t_b1 - 0.1, d, 0.9), dred('X2', MS['bump2'] - 0.2, MS['x2rec'], t_b2 - 0.1, d, 0.9)]
    add('scr12', '05 SCREEN 1 (O1 on X1) + SCREEN 2 (O4 on X2): O3 uses both, X1 and X2 recover late', 'shoot', rm, camU, ov,
        [pin('O1', '1', t_s1 - 0.05, d, 'gold', 40), pin('O4', '2', t_s2 - 0.05, d, 'gold', 40),
         lab('SCREEN 1', max(0.05, min(t_s1, t_b1 - 1.0)), t_b1 + 0.5, 60), lab('SCREEN 2', t_b1 + 0.5, d, 60)], lo=0.0)
    # ------------------------------------------------ SCREEN 3 at the same time: short rewind, wide higher frame, O3 still driving
    d = dur['scr3']
    rw = 0.3
    p_s0 = MS['use1'] - 0.1
    p_s1 = MS['bump3'] + 0.15                # the blind-screen contact is seen inside this shot
    rm = [[0, p_u], [rw, p_s0], [d, p_s1]]
    t_b3, t_s3 = inv(rm, MS['bump3']), inv(rm, MS['scr3Set'])
    camW = tmc('shoot', rm, rw, d, lambda pt: (['O3', 'O4', 'O5', 'X5', 'X2', 'X3', 'O2'], RIM3[:1]), 0, 48, fov=50,
               safe=(0.05, 0.1, 0.2, 0.22))
    camW = [key(0, camU[-1]['rig'])] + camW
    camW[1]['ease'] = 'inOut'
    add('scr3', '06 SAME TIME: O5 blind screen on X5 while O3 drives (one wide frame)', 'shoot', rm, camW,
        [yel('O3', MS['o3go'], MS['decide'], rw, d, 1.4), yel('O5', MS['scr3Set'] - 1.2, MS['scr3Set'], rw, d, 1.0, 0.11),
         {'type': 'screen', 'player': 'O5', 'n': 3, 'facing': facing('shoot', 'O5', 'X5', MS['bump3']), 'flat': True, 'from': r3(max(rw, t_s3 - 0.1)), 'to': r3(d)},
         lring('O5', max(rw, t_s3 - 0.1), d), lring('X5', max(rw, t_s3 - 0.1), d, RED), dred('X5', MS['x5go'] - 0.2, MS['x5rec'], t_b3 - 0.2, d, 0.9)],
        [{'type': 'rewind', 'label': 'SAME TIME', 'from': 0.0, 'to': r3(rw + 0.15)},
         pin('O5', '3', max(rw, t_s3 - 0.05), d, 'gold', 40), lab('SCREEN 3 · BLIND', max(rw + 0.1, L('scr3', 4, 'scr3') - 0.1), d, 60)], lo=0.0, rewind=True)
    # ------------------------------------------------ PAYOFF: three screens -> 2 attackers -> 1 defender -> area -> 2 VS 1 -> freeze
    d = dur['adv']
    t_thr = L('adv', 1, 'adv')                    # "three screens"
    t_two = L('adv', 5, 'adv')                    # "two-on-one"
    t_adv = L('adv', 6, 'adv')                    # "advantage"
    FZ = 0.5
    p_fz = DEC - 0.45
    rm = [[0, p_s1], [t_adv, p_fz], [t_adv + FZ, p_fz], [d, DEC]]
    o_s, s_s = screens3(max(0.0, t_thr - 0.1), t_two + 0.2)
    add('adv', '07 PAYOFF: Dynamic Numerical Advantage 2 VS 1 (O3 + O2 vs X3), 0.5 s editorial freeze', 'shoot', rm, [key(0, cam_adv), key(d, cam_adv)],
        o_s + [adv(t_two - 0.35, d, style, {'rings': 0.0, 'def': 0.55, 'links': 0.7, 'area': 0.75, 'helpers': 0.75})],
        s_s + [count(t_adv - 0.05, d), {'type': 'freeze', 'label': 'PAUSE', 'from': r3(t_adv), 'to': r3(t_adv + FZ)},
               lab('THREE SCREENS', max(0.05, t_thr - 0.1), t_two - 0.3, 60)], lo=0.0)
    # ------------------------------------------------ READ 1: X3 stays with the corner -> O3 shot space -> pull-up (+2, inside the arc)
    d = dur['r1']
    rm = [[0, DEC], [d, min(PL['shoot']['duration'] - 0.05, MS['make'] + 0.55)]]
    t_rl, t_mk = inv(rm, MS['release']), inv(rm, MS['make'])
    t_take = L('r1', 7, 'r1')
    o3s = pos('shoot', 'O3', MS['release'])
    camS = tmc('shoot', rm, 0.0, d, lambda pt: (['O3', 'X3', 'O2', 'X2'], RIM3), 0, 42, fov=48, safe=(0.13, 0.1, 0.2, 0.22))
    add('r1', '08 READ 1: X3 stays -> O3 shot space -> SHOOT (+2 after the make)', 'shoot', rm, camS,
        [lring('X3', 0.0, t_rl + 0.3, RED), {'type': 'covLink', 'a': 'X3', 'b': 'O2', 'color': RED, 'from': 0.0, 'to': r3(t_take)},
         space(o3s, 0.75, max(0.2, t_take - 0.6), t_rl + 0.2), dred('X2', MS['decide'], MS['release'] + 0.3, 0.2, d, 0.8),
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.7, 'color': GOLD, 'from': r3(t_mk + 0.02), 'to': r3(d)}],
        [lab('HE STAYS', 0.0, t_take - 0.15, 60), lab('SHOOT', t_take - 0.15, d, 76),
         {'type': 'score', 'text': '+2', 'size': 120, 'y': 1280, 'from': r3(t_mk + 0.12), 'to': r3(d)}], lo=0.0)
    # ------------------------------------------------ READ 2: rewind -> O3 drives, X3 steps up -> corner space -> passing window -> three
    d = dur['r2']
    rw = 0.25
    p_r2e = min(PL['kick']['duration'] - 0.05, MK['make'] + 0.45)
    rm = [[0, rm[-1][1]], [rw, DEC], [d, p_r2e]]
    t_pa, t_ca, t_mk, t_up = inv(rm, MK['pass']), inv(rm, MK['catch']), inv(rm, MK['make']), inv(rm, MK['x3up'] - 0.4)
    o2c = pos('kick', 'O2', MK['catch'])
    camK = [key(0, camS[-1]['rig'])] + tmc('kick', rm, rw, d, lambda pt: (['O3', 'X3', 'O2'] + (['X2'] if pt < MK['pass'] else []), RIM3[:2]),
                                           0, 42, fov=48, look=(0.0, 0.4, 0.8), safe=(0.13, 0.12, 0.2, 0.22))
    camK[1]['ease'] = 'inOut'
    add('r2', '09 READ 2: X3 steps up to the drive -> corner space -> passing window -> O2 three', 'kick', rm, camK,
        [yel('O3', DEC, MK['pass'], rw, t_ca, 0.8), lring('X3', rw, t_ca, RED), dred('X3', DEC, MK['x3late'], rw, d, 0.9),
         space(o2c, 0.85, t_up, t_ca + 0.3), lane('O3', 'O2', t_pa - 0.35, t_ca + 0.05), pdash('O3', 'O2', MK['pass'], MK['catch'], rw, d),
         lring('O2', t_pa - 0.2, d),
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.7, 'color': GOLD, 'from': r3(t_mk + 0.02), 'to': r3(d)}],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)},
         lab('HE STEPS UP', rw, L('r2', 4, 'r2') - 0.15, 60), lab('DRIVE & KICK', L('r2', 4, 'r2') - 0.15, d, 70),
         {'type': 'score', 'text': '+3', 'size': 120, 'y': 1280, 'from': r3(t_mk + 0.12), 'to': r3(d)}], lo=0.0, rewind=True)
    # ------------------------------------------------ READ 3: rewind -> X3 jumps out -> space behind him -> O2 baseline cut -> bounce pass
    d = dur['r3']
    rw = 0.25
    p_r3s = DEC + 0.2
    p_r3e = min(PL['cut']['duration'] - 0.05, MC['make'] + 0.45)
    rm = [[0, p_r2e], [rw, p_r3s], [d, p_r3e]]
    t_pa, t_ca, t_mk, t_cut = inv(rm, MC['pass']), inv(rm, MC['catch']), inv(rm, MC['make']), max(rw, inv(rm, p_r3s))
    o2s, o2e = pos('cut', 'O2', MC['cut'] + 0.3), pos('cut', 'O2', MC['catch'])
    behind = [o2s[0] + (o2e[0] - o2s[0]) * 0.55, o2s[1] + (o2e[1] - o2s[1]) * 0.55]
    camC = [key(0, camK[-1]['rig'])] + tmc('cut', rm, rw, d, lambda pt: (['O2', 'O3', 'X3', 'X4', 'X5'], RIM3), 0, 42, fov=48,
                                           look=(0.0, 0.4, 0.8), safe=(0.08, 0.12, 0.2, 0.22))
    camC[1]['ease'] = 'inOut'
    add('r3', '10 READ 3: X3 jumps out -> space behind him -> O2 BASELINE CUT (yellow path) -> bounce pass -> layup', 'cut', rm, camC,
        [lring('X3', rw, t_ca, RED), dred('X3', p_r3s, MC['x3late'], rw, d, 0.9),
         space(behind, 0.55, rw + 0.1, t_ca), {'type': 'route', 'player': 'O2', 't0': r3(MC['cut']), 't1': r3(MC['catch'] + 0.2), 'color': GOLD,
                                              'dashed': False, 'trail': True, 'width': 0.14, 'from': r3(rw), 'to': r3(t_mk)},
         pdash('O3', 'O2', MC['pass'], MC['catch'], rw, d), dred('X4', MC['pass'] - 0.2, MC['make'], t_pa - 0.2, d, 0.8),
         dred('X5', MC['pass'] - 0.2, MC['make'], t_pa - 0.2, d, 0.8),
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.8, 'color': GOLD, 'from': r3(t_mk + 0.02), 'to': r3(d)}],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)}, lab('BASELINE CUT', rw + 0.05, d, 70),
         {'type': 'score', 'text': '+2', 'size': 120, 'y': 1280, 'from': r3(t_mk + 0.12), 'to': r3(d)}], lo=0.0, rewind=True)
    # ------------------------------------------------ COMPARISON: same 2v1 frame, SHOOT -> KICK -> CUT one at a time, then the question
    d = dur['cmp']
    t_ask = r3(s0('ask') - 0.1 - cuts['cmp'])
    step = 0.6                                # each option readable ~0.6 s; CUT overlaps the question start (pins, not chips)
    pS = pos('shoot', 'O3', DEC)
    shoot_pts = [[pS[0] + (0 - pS[0]) * u, pS[1] + (1.575 - pS[1]) * u] for u in [i / 14 * 0.8 for i in range(15)]]
    cut_pts = [pos('cut', 'O2', DEC + 0.05 + i * (MC['catch'] - DEC - 0.05) / 14) for i in range(15)]
    rm = [[0, DEC], [d, DEC]]
    rt = lambda p, pts, fr, to, dashed=False: {'type': 'route', 'player': p, 't0': 0, 't1': 0, 'pts': [[r3(a), r3(b)] for a, b in pts], 'color': GOLD,
                                               'dashed': dashed, 'width': 0.13, 'draw': 0.3, 'from': r3(fr), 'to': r3(to)}
    a0, a1, a2 = 0.05, 0.05 + step, 0.05 + 2 * step
    ov = [adv(0.0, d, style, {'rings': 0.0, 'def': 0.0, 'links': 9, 'area': 0.0, 'helpers': 9}, focus=['O3'], area_op=0.12),
          rt('O3', shoot_pts, a0, a1), pdash('O3', 'O2', DEC, DEC + 0.01, a1, a2), lane('O3', 'O2', a1, a2), rt('O2', cut_pts, a2, a2 + step)]
    # focus O3 -> O2 -> O2 (cut): same overlay, three focus windows
    ov[0]['to'] = r3(a1)
    ov.insert(1, dict(adv(a1, a2, style, {'rings': 0.0, 'def': 0.0, 'links': 9, 'area': 0.0, 'helpers': 9}, focus=['O2'], area_op=0.12)))
    ov.insert(2, dict(adv(a2, d, style, {'rings': 0.0, 'def': 0.0, 'links': 9, 'area': 0.0, 'helpers': 9}, focus=['O2'], area_op=0.12)))
    add('cmp', '11 COMPARISON on the same 2v1 frame: SHOOT -> KICK -> CUT (one at a time) -> HOW WOULD YOU GUARD IT?', 'shoot', rm,
        [key(0, cam_adv), key(d, cam_adv)], ov,
        [lab('SHOOT', a0, min(a1, t_ask), 76), lab('KICK', a1, min(a2, t_ask), 76), lab('CUT', a2, max(a2 + 0.1, t_ask), 76),
         pin('O3', 'SHOOT', a0, a1, 'gold', 44), pin('O2', 'KICK', a1, a2, 'gold', 44), pin('O2', 'CUT', a2, a2 + step, 'gold', 44),
         title(['HOW WOULD YOU', 'GUARD IT?'], [1], t_ask, d, size=104)], lo=0.0)
    # ------------------------------------------------ CLOSE: 3 SCREENS / 2 VS 1 / 3 OPTIONS progressively, CTA, logo
    d = dur['close']
    t_lg = max(0.6, d - 1.3)
    add('close', '12 CLOSE: 3 SCREENS / 2 VS 1 / 3 OPTIONS + FOLLOW + logo', 'shoot', [[0, DEC], [d, DEC]], [key(0, cam_adv), key(d, cam_adv)], [],
        [{'type': 'scrim', 'opacity': 0.84, 'from': 0.0, 'to': r3(d)},
         title(['3 SCREENS.'], [0], 0.0, d, y=430, size=110), title(['2 VS 1.'], [0], 0.3, d, y=560, size=110),
         title(['3 OPTIONS.'], [0], 0.6, d, y=690, size=110),
         lab('FOLLOW FOR MORE EUROPEAN BASKETBALL', 0.1, d, 44, 'white', 900),
         {'type': 'logo', 'big': True, 'y': 1120, 'from': r3(t_lg), 'to': r3(d)}], lo=0.0)

    if hook == 'B':
        shots, SP = hook_b(shots, SP, hookb_words, cam_zone, cam_adv, cam_all, style, cuts)
    groups = [n for k, _ in LINES for n in GROUPS[k]]
    assert sum(groups) == len(words)
    words_all = [dict(w, text=w['text'].replace('two-three', '2-3')) for w in words]
    hide = [[0.0, r3(cuts['setup'])], [r3(cuts['adv'] + L('adv', 5, 'adv') - 0.1), r3(cuts['r1'])], [r3(cuts['cmp']), t_end]]
    ep = {'id': 'e2a-triple-screen-zone-overload-v2', 'title': 'TRIPLE SCREEN ZONE OVERLOAD V2', 'fps': 30, 'voice': voice,
          'tail': r3(t_end - e0('close')), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': words_all, 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True, 'subtitlePlate': True,
          'subtitleY': SUB_Y, 'subtitleSize': 46, 'subtitleHide': hide,
          'keywords': ['break', '2-3', 'zone?', 'exchange', 'screen', 'both', 'opposite', 'five', 'middle', 'three', 'screens',
                       'two-on-one', 'advantage', 'stays', 'shot.', 'steps', 'corner.', 'baseline', 'cutter.'],
          'gradeBottom': 0.14, 'shots': shots, 'plays': {k: json.loads(json.dumps(PL[k])) for k in PL}}
    return {'episode': ep}, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': SP}


def hook_b(shots, SP, hw, cam_zone, cam_adv, cam_all, style, cuts):
    """HOOK B test: 'Stop forcing shots against the two-three zone. Do this instead.' over the SAME three hook pictures, timed on
    the hook B words (a separate preview episode: only these three shots + the start of the setup)."""
    t_do = hw[8]['start']                     # "Do"
    t_z = hw[7]['end']                        # "zone."
    d1, d2 = r3(t_z - 0.6), r3(t_do - 0.05)
    d3 = r3(hw[-1]['end'] + 0.25)
    out = [dict(shots[0], at=0.0, remap=[[0, 0.0], [d1, 0.25]], camera=[key(0, cam_zone), key(d1, cam_zone)],
                screen=[title(['STOP FORCING SHOTS', 'VS A 2-3 ZONE.'], [1], -0.6, d1, size=104, noOut=True)]),
           dict(shots[1], at=d1, remap=[[0, DEC - 0.45], [d2 - d1, DEC - 0.05]], camera=[key(0, cam_adv), key(d2 - d1, cam_adv)],
                screen=[title(['STOP FORCING SHOTS', 'VS A 2-3 ZONE.'], [1], -0.6, d2 - d1, size=104, noOut=True)]),
           dict(shots[2], at=d2, remap=[[0, DEC - 0.05], [max(0.35, d3 - d2 - 0.35), 0.0], [d3 - d2, 0.0]],
                camera=[key(0, cam_adv), key(max(0.35, d3 - d2 - 0.35), cam_all, 'inOut'), key(d3 - d2, cam_all)],
                screen=[{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(d3 - d2)}, title(['DO THIS', 'INSTEAD.'], [0], 0.0, d3 - d2, y=330, size=124)])]
    out[1]['ov3'] = [adv(0.0, d2 - d1, style, {'rings': 0.0, 'def': 0.15, 'links': 0.2, 'area': 0.1, 'helpers': 9}, helpers=())]
    for s in out:
        for o in s['ov3']:
            o['to'] = min(o['to'], s['remap'][-1][0])
    setup = dict(shots[3], at=d3)
    return out + [setup], SP


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='tsz2/mix.final.wav')
    ap.add_argument('--adv', default='area', choices=['area', 'triangle', 'both']); ap.add_argument('--hook', default='A', choices=['A', 'B'])
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    words = json.load(open(WORDS))
    hb = json.load(open(os.path.join(D, 'tsz', 'v2', 'tsz2-hookb.words.json'))) if a.hook == 'B' else None
    props, meta = build(words, a.voice, a.adv, a.hook, hb)
    if a.hook == 'B':
        ep = props['episode']
        ep['words'] = [dict(w, text=w['text'].replace('two-three', '2-3')) for w in hb]
        ep['subtitleGroups'] = [len(hb)]
        ep['subtitleHide'] = [[0.0, 99.0]]
        meta['duration'] = r3(ep['shots'][3]['at'] + 1.2)
        ep['tail'] = r3(meta['duration'] - hb[-1]['end'])
    if a.nosubs:
        props['episode']['noSubtitles'] = True
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta))
