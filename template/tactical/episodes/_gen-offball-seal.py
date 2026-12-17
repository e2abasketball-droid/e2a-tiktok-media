#!/usr/bin/env python3
"""E2A BASKETBALL LIBRARY - OFF-BALL SCREEN TO SEAL: Reading and Punishing the Defensive Switch (owner brief 2026-12-05 20:21Z).
Premium 16:9 educational episode (composition Tactical3DLandscape, 1920x1080, 30 fps). English, Nathaniel narrator.

Plays (tactical/specs/_gen-offball-seal.py, reconstructed from the tracked reference diagram):
  A obs-a-switch    OPTION 1 = the reference: X4 switches onto the cutter, X3 takes O4, O4 seals, catches, finishes.
  B obs-b-noswitch  OPTION 2 = E2A addition (labelled as such): X3 caught on the screen, X4 stays, O1 hits O3 on the cut.
  Both are identical (0.00 cm) up to marks.decide.

Court geography never changes (the reference orientation): basket on the RIGHT, the initial O2/O4 side at the TOP.
Engine: +x = the O2/O4 side, orbit yaw +90 = camera on the O3/O5 sideline looking across (basket right, +x far).
Cameras: A elevated full half court (all ten players) - B overhead (spacing, trajectories) - C elevated diagonal (screen)
         - D medium close (interior position + finish). Comparison: both options side by side, same camera and lens.
Graphics follow the brief's VFX system: progressive routes, distinct pass lanes, markers/rings, screen indicator on the
reference line, temporary assignment lines (covLink) that change at the switch, passing window, advantage zone, freezes,
0.5x slow motion, ghost of the previous spot, light de-emphasis of uninvolved players (markers only on the involved ones).

  python3 tactical/episodes/_gen-offball-seal.py --synthetic --out /tmp/obs/props-preview.json      (silent preview timing)
  python3 tactical/episodes/_gen-offball-seal.py --words W.json --voice V --music M --out props.json   (final)
"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{v}.json'))) for k, v in (('A', 'obs-a-switch'), ('B', 'obs-b-noswitch'))}
MA, MB = PL['A']['marks'], PL['B']['marks']
TD = MA['decide']
GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
SCREEN_FACING = 2.41          # rad, engine frame: O4's chest towards X3, bar along the reference screen line (42 deg)

# ---------------------------------------------------------------------------------------------------------- narration
LINES = [
    ('hook', 'tag:confident, intriguing, measured', 'One off-ball screen. Two defensive reactions. And two ways to create an advantage at the rim.'),
    ('title', 'tag:calm, clear coaching tone', 'This is the off-ball screen to seal.'),
    ('setup', 'tag:calm, clear coaching tone', 'The action begins with five players spaced around the perimeter. Every movement has a purpose: clearing space, moving the defence, and preparing the off-ball screen.'),
    ('cut', 'tag:calm, clear coaching tone', 'Player two cuts towards the basket, taking his defender with him and opening the side for player one.'),
    ('advance', 'tag:calm, clear coaching tone', 'One advances into that space, passes to four in the corner, and continues towards the baseline.'),
    ('fill', 'tag:calm, clear coaching tone', 'Meanwhile, three fills the top and five lifts on the opposite side to maintain spacing.'),
    ('ret', 'tag:calm, clear coaching tone', 'Four returns the ball to one and immediately moves away to set an off-ball screen for three.'),
    ('clear2', 'tag:calm, clear coaching tone', 'As two clears towards the opposite corner, the paint opens up.'),
    ('decision', 'tag:calm, clear coaching tone', 'Three must use the screen tightly, forcing the defence to make a decision.'),
    ('opt1', 'tag:clear, emphatic', 'Option one: the switch.'),
    ('sw1', 'tag:calm, clear coaching tone', "If the defence switches, four's defender follows three towards the basket."),
    ('sw2', 'tag:calm, clear coaching tone', "Three's original defender is now responsible for four."),
    ('seal', 'tag:calm, clear coaching tone', 'Instead of remaining on the perimeter, four establishes inside position and presents a target in the paint.'),
    ('feed', 'tag:calm, clear coaching tone', 'One recognises the advantage and delivers the pass.'),
    ('cutrole', 'tag:calm, clear coaching tone', 'The cut from three is essential, because it moves the other defender away from the receiving space.'),
    ('replay', 'tag:calm, clear coaching tone', 'Watch it again. Four keeps his defender on his back, protects the passing window, and finishes at the rim.'),
    ('opt2', 'tag:clear, emphatic', 'Option two: no switch.'),
    ('ns1', 'tag:calm, clear coaching tone', 'But what happens if the defence stays with its original assignments?'),
    ('ns2', 'tag:calm, clear coaching tone', "If three's defender gets caught behind the screen, and four's defender stays attached to four, the cutting lane can open."),
    ('ns3', 'tag:calm, clear coaching tone', 'This time, one looks directly for three, moving towards the basket.'),
    ('ns4', 'tag:calm, clear coaching tone', 'The same action creates a different advantage.'),
    ('ns5', 'tag:calm, clear coaching tone', 'And if a help defender rotates in time, that pass disappears, and the read changes again.'),
    ('cmp1', 'tag:calm, clear coaching tone', 'Notice that the offence does not need to change the initial action.'),
    ('cmp2', 'tag:calm, clear coaching tone', 'The difference is the defensive reaction.'),
    ('cmp3', 'tag:calm, clear coaching tone', 'If the switch creates inside position for four, find four.'),
    ('cmp4', 'tag:calm, clear coaching tone', 'If three gains an advantage on the cut, find three.'),
    ('cmp5', 'tag:calm, clear coaching tone', 'The passer must identify which player has the better scoring opportunity.'),
    ('key', 'tag:slower, confident teaching', 'Clear the space. Maintain your spacing. Set the screen at the right angle. And most importantly, read the defence.'),
    ('close', 'tag:warm, conclusive', 'The goal is not to memorise the play. It is to understand where the advantage appears.'),
]
norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())


def line_words(words):
    res, i = {}, 0
    for k, _, text in LINES:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['text']) for w in seg] == [norm(x) for x in text.split()], (k, [w['text'] for w in seg])
        res[k] = seg
        i += n
    return res, i


def synthetic(wps=2.55, gap=0.45):
    """Silent-preview timing (no voice yet): calm coaching pace ~2.55 words/s, sentence pauses, 0.45 s between lines."""
    out, t = [], 0.3
    for _, _, text in LINES:
        for w in text.split():
            d = 0.16 + 0.035 * len(w)
            out.append({'text': w, 'start': round(t, 3), 'end': round(t + d, 3)})
            t += max(d, 1 / wps) + (0.28 if w.endswith(('.', '?', ':')) else 0.12 if w.endswith(',') else 0)
        t += gap
    return out


def script_json():
    return {'lines': [[tag, text] for _, tag, text in LINES]}


# ------------------------------------------------------------------------------------------------------------ helpers
r3 = lambda x: round(x, 3)
orb = lambda tg, dist, pitch, yaw=90, fov=40: {'type': 'orbit', 'target': tg, 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}


def mk(p, fr, to):
    return {'type': 'marker', 'player': p, 'from': r3(fr), 'to': r3(to)}


def ring(p, fr, to, color=GOLD, size=0.9, pulse=False):
    return {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': r3(fr), 'to': r3(to)}


def route(p, t0, t1, fr, to, color=GOLD, dashed=False, width=None):
    o = {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed, 'consume': True, 'from': r3(fr), 'to': r3(to)}
    if width:
        o['width'] = width
    return o


lane = lambda a, b, fr, to, color=WHITE, w=1.0, travel=None, dstAt=None: {'type': 'passLane', 'src': a, 'dst': b, 'color': color, 'w': w, 'from': r3(fr), 'to': r3(to), **({'travel': travel, 'dstAt': r3(dstAt)} if travel else {})}
link = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': r3(fr), 'to': r3(to)}
chip = lambda text, fr, to, tone='gold', y=64, size=40, align='left': {'type': 'chip', 'text': text, 'tone': tone, 'align': align, 'size': size, 'from': r3(fr), 'to': r3(to), 'y': y}
pin = lambda p, text, fr, to, tone='white', size=30: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'dy': -70}
freeze = lambda fr, to, label='PAUSE': {'type': 'freeze', 'label': label, 'from': r3(fr), 'to': r3(to)}


def inv(remap, pt, last=False):
    hits = []
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        if pa - 1e-6 <= pt <= pb + 1e-6 and pb > pa:
            hits.append(a + (b - a) * (pt - pa) / (pb - pa))
        elif abs(pb - pa) < 1e-9 and abs(pa - pt) < 1e-6:
            hits.append(a)
    if not hits:
        raise ValueError(pt)
    return hits[-1] if last else hits[0]


def speeds(remap, lo=0.25, hi=1.15, tag=''):
    out = []
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        assert b > a, ('remap not increasing', tag, a, b)
        if pb != pa:
            sp = (pb - pa) / (b - a)
            assert lo <= sp <= hi, ('playback speed', tag, a, b, round(sp, 3))
            out.append(round(sp, 2))
        else:
            out.append(0)
    return out


# --------------------------------------------------------------------------------------------------------- cameras
# engine frame: rim (0, 1.575); +x = top of the picture (O2/O4 side); yaw +90 = basket on the RIGHT
CAM_A = orb([-0.9, 4.9, 0.0], 23.0, 38, 90, 38)        # A elevated full half court: all ten players, both corners
CAM_A2 = orb([-0.8, 4.8, 0.0], 22.2, 38, 91, 38)       # same, slow push
CAM_B = orb([0.0, 5.6, 0.0], 15.0, 4, 90, 58)        # B overhead (near top-down, same orientation)
CAM_C = orb([3.0, 6.4, 0.8], 12.5, 46, 112, 40)       # C elevated diagonal on the screen (from the O3/O5 side, half court)
CAM_C2 = orb([2.2, 5.6, 0.8], 13.5, 46, 104, 40)
CAM_D = orb([0.9, 3.0, 1.0], 9.2, 52, 64, 40)         # D medium close: seal, catch, finish (baseline-side diagonal)
CAM_D2 = orb([0.8, 2.4, 1.1], 8.4, 54, 58, 40)
CAM_H = orb([2.2, 4.6, 0.8], 13.0, 44, 100, 40)       # hook: the decisive moment, elevated
CAM_H2 = orb([1.6, 3.4, 0.9], 11.0, 48, 84, 40)
CAM_SPLIT = orb([0.0, 5.0, 0.0], 15.2, 8, 90, 58)     # comparison: identical camera and lens in both panels


def build(words, voice, music, silent=False):
    if words is None:
        words = synthetic()
    W, n = line_words(words)
    assert n == len(words), (n, len(words))
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    t_end = r3(e0('close') + 3.6)
    cuts = {'hook': 0.0, 'setup': s0('title') - 0.35, 'clear': s0('cut') - 0.3, 'fill': s0('fill') - 0.3, 'prep': s0('ret') - 0.3, 'opt1': s0('opt1') - 0.35,
            'replay': s0('replay') - 0.3, 'opt2': s0('opt2') - 0.4, 'cmp': s0('cmp1') - 0.35, 'key': s0('key') - 0.4}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(wd(k, i) - cuts[sh])
    LE = lambda k, sh: r3(e0(k) - cuts[sh])
    shots, SP, EV = [], {}, {}

    def add(sid, name, play, rm, cam, ov3, scr, lo=0.25, hi=1.15, split=None):
        SP[sid] = speeds(rm, lo, hi, sid)
        s = {'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': play, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
             'ov3': ov3, 'screen': scr, 'sfx': []}
        if split:
            s['split'] = split
        shots.append(s)

    # 01 HOOK: the decisive moment of the reference (screen used -> switch -> seal -> catch) under the title -------------
    d = dur['hook']
    p0, p1 = TD - 0.2, MA['catch'] + 0.35
    rm = [[0, p0], [d, p1]]
    th_c = inv(rm, MA['catch'])
    add('hook', '01 HOOK: one off-ball screen, two reactions', 'A', rm, [key(0, CAM_H), key(d, CAM_H2, 'inOut')],
        [mk('O3', 0.0, d), mk('O4', 0.0, d), ring('O4', inv(rm, MA['sealGo']), d, GOLD, 0.95),
         lane('O1', 'O4', inv(rm, MA['pass']) - 0.5, th_c + 0.2, WHITE, 1.1)],
        [{'type': 'title', 'lines': ['OFF-BALL SCREEN TO SEAL'], 'gold': [0], 'reveal': 'mask', 'from': 0.25, 'to': r3(d - 0.1), 'y': 96, 'size': 78,
          'sub': 'Reading and Punishing the Defensive Switch', 'noOut': False},
         {'type': 'logo', 'y': 1000, 'from': 0.4, 'to': r3(d - 0.1)}], lo=0.2)

    # 02 SETUP: the opening formation, frozen; attackers numbered one by one, then the five defenders -------------------
    d = dur['setup']
    rm = [[0, 0.0], [d, 0.0]]
    ts = L('setup', 0, 'setup')
    att = [L('setup', 4, 'setup') + 0.12 * i for i in range(5)]
    ov = [mk(p, att[i], d) for i, p in enumerate(['O1', 'O2', 'O3', 'O4', 'O5'])]
    ov += [link(f'X{i}', f'O{i}', L('setup', 8, 'setup') + 0.1 * i, d, WHITE) for i in range(1, 6)]
    add('setup', '02 SETUP: five-out spacing', 'A', rm, [key(0, CAM_A), key(d, CAM_A2, 'linear')], ov,
        [{'type': 'rewind', 'from': 0.0, 'to': 0.3}, chip('INITIAL SPACING', ts, d),
         *[pin(p, p[1], att[i], d, 'gold', 30) for i, p in enumerate(['O1', 'O2', 'O3', 'O4', 'O5'])]], lo=0.0)

    # 03 CLEAR THE SIDE + PASS & RELOCATE: O2 cut (ghost of his spot, vacated side), then O1 advance + pass + relocation
    d = dur['clear']
    t_cut, t_adv = L('cut', 0, 'clear'), L('advance', 0, 'clear')
    o2arr = MA['o2arrive']
    rm = [[0, 0.45], [t_cut + 0.1, 0.6], [t_cut + 0.1 + (o2arr - 0.6) / 0.62, o2arr], [t_adv - 0.25, o2arr],
          [d - 0.6, MA['o1baseline'] + 0.05], [d, MA['o1baseline'] + 0.1]]
    tA = inv(rm, o2arr)
    t_p1 = inv(rm, MA['pass1'])
    ghost_o2 = {'type': 'ghost', 'player': 'O2', 't': 0.62, 'color': GOLD, 'link': True, 'from': r3(tA - 0.2), 'to': r3(t_adv + 0.6)}
    vac = {'type': 'openSpace', 'at': [4.6, 6.7], 'r': 1.2, 'rx': 1.6, 'angle': 0.6, 'color': GOLD, 'from': r3(tA - 0.1), 'to': r3(t_adv + 0.9)}
    add('clear', '03 CLEAR THE SIDE / PASS & RELOCATE', 'A', rm, [key(0, CAM_A2), key(t_cut, CAM_B, 'inOut'), key(d, CAM_B)],
        [mk('O2', t_cut - 0.1, t_adv), ring('X2', t_cut + 0.4, tA + 0.5, WHITE, 0.8),
         route('O2', 0.6, o2arr, t_cut, tA + 0.4, GOLD, True), route('X2', 0.6, o2arr, t_cut + 0.3, tA + 0.4, WHITE, True),
         ghost_o2, vac,
         mk('O1', t_adv - 0.2, d), route('O1', o2arr, MA['o1baseline'], t_adv - 0.15, d, GOLD, False),
         lane('O1', 'O4', t_p1 - 0.45, inv(rm, MA['catch1']) + 0.5, WHITE, 1.0), mk('O4', t_p1 - 0.3, d)],
        [chip('CLEAR THE SIDE', t_cut + 0.2, t_adv - 0.2), chip('PASS & RELOCATE', t_adv, d)], lo=0.0)

    # 03b the SAME seconds again for the simultaneous O3 fill / O5 lift (short rewind, nothing animated sequentially)
    d = dur['fill']
    rm = [[0, 2.9], [d - 0.4, MA['o1baseline'] + 0.25], [d, MA['o1baseline'] + 0.25]]
    add('fill', '03b SAME MOMENT: three fills the top, five lifts', 'A', rm, [key(0, CAM_B), key(d, CAM_A, 'inOut')],
        [mk('O3', 0.1, d), mk('O5', 0.1, d), mk('O1', 0.1, d),
         route('O3', 2.9, MA['o1baseline'] + 0.2, 0.15, d, GOLD, True), route('O5', 2.9, MA['o1baseline'] + 0.2, 0.15, d, GOLD, True),
         {'type': 'openSpace', 'at': [1.7, 9.4], 'r': 0.9, 'color': GOLD, 'from': r3(d * 0.55), 'to': r3(d)},
         {'type': 'openSpace', 'at': [-6.0, 7.4], 'r': 0.9, 'color': GOLD, 'from': r3(d * 0.6), 'to': r3(d)}],
        [{'type': 'rewind', 'label': 'SAME MOMENT', 'from': 0.0, 'to': 0.45}, chip('PASS & RELOCATE', 0.0, d)], lo=0.0)

    # 04 SCREEN PREPARATION: return pass, O4 to the screen spot, O2 empties, freeze on the screen ------------------------
    d = dur['prep']
    t_ret, t_c2, t_dec = L('ret', 0, 'prep'), L('clear2', 0, 'prep'), L('decision', 0, 'prep')
    pa = MA['o1baseline'] + 0.25
    rm = [[0, pa], [t_ret + 0.2, MA['pass2'] - 0.05], [t_c2 + 0.6, MA['screenSet'] + 0.05], [t_dec - 0.2, TD - 0.06], [d - 0.6, TD - 0.06], [d, TD - 0.02]]
    tss = inv(rm, MA['screenSet'])
    tfz = t_dec - 0.2
    ov = [mk('O4', 0.0, d), mk('O1', 0.0, t_ret + 1.6), mk('O3', t_c2, d),
          lane('O4', 'O1', inv(rm, MA['pass2']) - 0.35, inv(rm, MA['catch2']) + 0.4, WHITE, 1.0),
          route('O4', MA['catch2'] - 0.4, MA['screenSet'], t_ret + 0.6, tss + 0.6, GOLD, False),
          route('O2', MA['pass2'], MA['screenSet'] + 0.2, t_c2 - 0.2, tss + 0.8, GOLD, True),
          {'type': 'screen', 'player': 'O4', 'n': 1, 'facing': SCREEN_FACING, 'from': r3(tss - 0.2), 'to': r3(d)},
          ring('X3', tss - 0.1, d, RED, 0.85),
          {'type': 'openLane', 'from_': 'O3', 'from': r3(tfz), 'to': r3(d)} if False else
          {'type': 'openSpace', 'at': [1.2, 4.4], 'r': 0.8, 'rx': 2.4, 'angle': 0.86, 'color': GOLD, 'from': r3(tfz + 0.3), 'to': r3(d)},
          link('X3', 'O3', tfz + 0.6, d, WHITE), link('X4', 'O4', tfz + 0.75, d, WHITE)]
    add('prep', '04 OFF-BALL SCREEN: preparation', 'A', rm, [key(0, CAM_A), key(t_ret + 1.0, CAM_A), key(tss, CAM_C, 'inOut'), key(d, CAM_C2, 'linear')], ov,
        [chip('OFF-BALL SCREEN', tss - 0.2, d), freeze(tfz, d), pin('X3', 'TARGET', tss + 0.1, d, 'red', 28)], lo=0.0)

    # 05 OPTION 1 — SWITCH: pause before the switch with the assignments, 0.5x through the switch, the lines change,
    #    seal, freeze before the pass (inside position, passing window), slow pass, catch, finish ----------------------
    d = dur['opt1']
    t_o, t_s1, t_s2, t_se, t_fd, t_cr = (L('opt1', 0, 'opt1'), L('sw1', 0, 'opt1'), L('sw2', 0, 'opt1'), L('seal', 0, 'opt1'),
                                         L('feed', 0, 'opt1'), L('cutrole', 0, 'opt1'))
    sw = MA['switch']
    rm = [[0, TD - 0.02], [t_s1 + 0.3, TD], [t_s2 - 0.1, MA['o3low']], [t_se + 0.2, MA['o3low'] + 0.15], [t_fd - 0.3, MA['pass'] - 0.02],
          [t_fd + 0.9, MA['pass'] - 0.02], [t_cr - 0.2, MA['catch'] + 0.3], [d, MA['make'] + 0.4]]
    # the switch itself runs at about half speed between t_s1+0.3 and t_s2-0.1 (asserted below)
    tsw = inv(rm, sw)
    tpz = t_fd - 0.3
    ov = [mk('O3', 0.0, d), mk('O4', 0.0, d), mk('X3', t_s1, d), mk('X4', t_s1, d),
          link('X3', 'O3', 0.0, tsw), link('X4', 'O4', 0.0, tsw),
          link('X4', 'O3', tsw + 0.15, t_se + 1.2, GOLD), link('X3', 'O4', tsw + 0.15, t_se + 1.2, GOLD),
          route('O3', TD, MA['o3low'], t_s1 + 0.2, t_s2 + 0.3, GOLD, False), route('X4', TD + 0.2, MA['o3low'], t_s1 + 0.4, t_s2 + 0.3, WHITE, True),
          ring('O4', t_se, d, GOLD, 0.95), ring('X3', t_se, t_cr, WHITE, 0.8),
          route('O4', MA['sealGo'] - 0.2, MA['catch'], t_se + 0.2, tpz, GOLD, False),
          {'type': 'openSpace', 'at': [1.05, 3.35], 'r': 0.7, 'rx': 1.0, 'angle': 0.4, 'color': GOLD, 'from': r3(tpz + 0.2), 'to': r3(inv(rm, MA['catch']) + 0.2)},
          lane('O1', 'O4', tpz + 0.4, inv(rm, MA['catch']) + 0.3, WHITE, 1.2),
          ring('O3', t_cr, d, GOLD, 0.8), ring('X4', t_cr + 0.15, d, WHITE, 0.8)]
    add('opt1', '05 OPTION 1: the switch -> seal -> pass inside', 'A', rm,
        [key(0, CAM_A), key(t_se, CAM_A, 'inOut'), key(tpz, CAM_D, 'inOut'), key(d, CAM_D2, 'linear')], ov,
        [chip('OPTION 1 — SWITCH', t_o, d, 'gold', 64, 40), freeze(0.0, t_s1 + 0.3),
         chip('DEFENSIVE SWITCH', tsw - 0.2, t_se - 0.1, 'white', 132, 34), freeze(tpz, t_fd + 0.9),
         chip('INSIDE POSITION', t_se + 0.4, t_fd + 1.0, 'white', 132, 34), chip('PASSING WINDOW', t_fd + 0.05, inv(rm, MA['catch']) + 0.6, 'white', 196, 30),
         pin('X4', 'X4 -> 3', tsw + 0.3, t_se + 1.0, 'white', 26), pin('X3', 'X3 -> 4', tsw + 0.45, t_se + 1.0, 'white', 26),
         {'type': 'micro', 'text': 'SLOW MOTION 0.5x', 'y': 980, 'from': r3(t_s1 + 0.3), 'to': r3(t_s2 - 0.1)}], lo=0.0)
    sp_sw = (MA['o3low'] - TD) / ((t_s2 - 0.1) - (t_s1 + 0.3))
    EV['switch_speed'] = r3(sp_sw)

    # 06 REPLAY: medium close from the baseline side, 0.5x on the seal and the catch, normal on the finish -------------
    d = dur['replay']
    tw, tk = L('replay', 3, 'replay'), L('replay', 10, 'replay')
    rm = [[0, MA['sealGo'] - 0.4], [d * 0.62, MA['catch'] + 0.2], [d, min(PL['A']['duration'] - 0.05, MA['make'] + 0.55)]]
    add('replay', '06 REPLAY: inside position, the passing window, the finish', 'A', rm, [key(0, CAM_D2), key(d, orb([0.6, 2.6, 1.1], 8.0, 56, 50, 40), 'linear')],
        [ring('O4', 0.0, d, GOLD, 0.95), ring('X3', 0.0, d * 0.62, WHITE, 0.8),
         {'type': 'openSpace', 'at': [1.05, 3.35], 'r': 0.7, 'rx': 1.0, 'angle': 0.4, 'color': GOLD, 'from': 0.3, 'to': r3(inv(rm, MA['catch']))},
         lane('O1', 'O4', inv(rm, MA['pass']) - 0.4, inv(rm, MA['catch']) + 0.2, WHITE, 1.2)],
        [{'type': 'rewind', 'label': 'REPLAY 0.5x', 'from': 0.0, 'to': 0.4}, chip('CREATE INSIDE POSITION', 0.3, d)], lo=0.3)

    # 07 OPTION 2 — NO SWITCH: back to the identical pre-screen state (same camera A), X3 trails, X4 stays, O1 -> O3 -----
    d = dur['opt2']
    t_o2, t_n1, t_n2, t_n3, t_n4, t_n5 = (L('opt2', 0, 'opt2'), L('ns1', 0, 'opt2'), L('ns2', 0, 'opt2'), L('ns3', 0, 'opt2'),
                                          L('ns4', 0, 'opt2'), L('ns5', 0, 'opt2'))
    rm = [[0, TD - 0.6], [t_n1, TD - 0.02], [t_n2 + 0.2, TD], [t_n3 - 0.2, MB['trail']], [t_n3 + 0.4, MB['pass'] - 0.02],
          [t_n3 + 1.4, MB['pass'] - 0.02], [t_n4 + 0.6, MB['catch'] + 0.2], [t_n5 - 0.2, MB['make'] + 0.6], [d, MB['make'] + 0.6]]
    tpz2 = t_n3 + 0.4
    ov = [mk('O3', 0.0, d), mk('O4', 0.0, d), mk('X3', t_n2, d), mk('X4', t_n2, d),
          link('X3', 'O3', t_n1 + 0.2, t_n4), link('X4', 'O4', t_n1 + 0.3, t_n4),
          route('O3', TD, MB['catch'], t_n2 + 0.2, t_n4 + 0.6, GOLD, False), route('X3', TD, MB['catch'], t_n2 + 0.4, t_n4 + 0.6, RED, True),
          {'type': 'openSpace', 'at': [-0.3, 3.9], 'r': 0.7, 'rx': 1.3, 'angle': 0.9, 'color': GOLD, 'from': r3(t_n3 - 0.3), 'to': r3(inv(rm, MB['catch']))},
          lane('O1', 'O3', tpz2 + 0.1, inv(rm, MB['catch']) + 0.2, WHITE, 1.2),
          ring('X5', t_n5, d, WHITE, 0.8)]
    add('opt2', '07 OPTION 2: no switch -> trailing defender -> hit the cutter', 'B', rm,
        [key(0, CAM_A), key(t_n3, CAM_A, 'inOut'), key(d, orb([0.4, 3.6, 0.8], 12.5, 48, 82, 40), 'inOut')], ov,
        [{'type': 'rewind', 'label': 'SAME ACTION', 'from': 0.0, 'to': 0.35}, chip('OPTION 2 — NO SWITCH', t_o2, d),
         freeze(t_n1, t_n2 + 0.2), chip('ATTACK THE CUTTING LANE', t_n2 + 0.4, d, 'white', 132, 34),
         pin('X3', 'TRAILS', inv(rm, MB['trail']), t_n4, 'red', 26), pin('X4', 'STAYS', t_n2 + 0.6, t_n4, 'white', 26),
         freeze(tpz2, t_n3 + 1.4), chip('PASSING WINDOW', tpz2 + 0.1, inv(rm, MB['catch']) + 0.5, 'white', 196, 30),
         chip('IF HELP ARRIVES IN TIME, THE READ CHANGES', t_n5, d, 'white', 1000, 28, 'center')], lo=0.0)

    # 08 COMPARISON: the two options side by side, same camera and lens, synchronised; pause where the defence differs --
    d = dur['cmp']
    tc2, tc3, tc4 = L('cmp2', 0, 'cmp'), L('cmp3', 0, 'cmp'), L('cmp4', 0, 'cmp')
    fk = TD + 0.55
    rmA = [[0, TD - 1.2], [tc2 - 0.3, fk], [tc3 - 0.1, fk], [tc4 - 0.2, MA['o3low'] + 0.4], [d - 0.4, MA['catch'] + 0.2], [d, MA['catch'] + 0.3]]
    rmB = [[0, TD - 1.2], [tc2 - 0.3, fk], [tc3 - 0.1, fk], [tc4 - 0.2, MB['catch'] + 0.1], [d - 0.4, MB['make'] + 0.3], [d, MB['make'] + 0.35]]
    speeds(rmB, 0.0, 1.15, 'cmpB')
    split = {'play': 'B', 'remap': [[r3(a), r3(b)] for a, b in rmB], 'camera': [key(0, CAM_SPLIT), key(d, CAM_SPLIT)], 'dir': 'h', 'ratio': 0.5, 'seam': 'brand',
             'ov3': [link('X3', 'O3', tc2 - 0.3, tc4), link('X4', 'O4', tc2 - 0.3, tc4), ring('O3', tc4 - 0.3, d, GOLD, 0.95),
                     lane('O1', 'O3', inv(rmB, MB['pass']) - 0.3, inv(rmB, MB['catch']) + 0.3, WHITE, 1.3)]}
    add('cmp', '08 COMPARISON: switch vs no switch (same camera, synchronised)', 'A', rmA, [key(0, CAM_SPLIT), key(d, CAM_SPLIT)],
        [link('X4', 'O3', tc2 - 0.3, tc4, GOLD), link('X3', 'O4', tc2 - 0.3, tc4, GOLD), ring('O4', tc3, d, GOLD, 0.95),
         lane('O1', 'O4', inv(rmA, MA['pass']) - 0.3, inv(rmA, MA['catch']) + 0.3, WHITE, 1.3) if MA['pass'] < rmA[-1][1] else ring('O4', 0, 0.01)],
        [chip('SWITCH', 0.2, d, 'gold', 104, 36), chip('NO SWITCH', 0.2, d, 'gold', 104, 36, 'right'), freeze(tc2 - 0.3, tc3 - 0.1),
         chip('FIND FOUR', tc3, d, 'white', 160, 30), chip('FIND THREE', tc4, d, 'white', 160, 30, 'right')], lo=0.0, split=split)

    # 09 KEY TAKEAWAYS + END: clean replay of the action, four coaching points, E2A brand ----------------------------------
    d = dur['key']
    kw = [L('key', i, 'key') for i in (0, 3, 6, 15)]
    rm = [[0, 0.6], [d - 4.2, min(MA['catch'] + 0.6, 0.6 + (d - 4.2) * 1.0)], [d, min(MA['catch'] + 0.6, 0.6 + (d - 4.2) * 1.0) + 0.6]]
    add('key', '09 KEY TAKEAWAYS + E2A end card', 'A', rm, [key(0, CAM_A), key(d, CAM_A2, 'linear')], [],
        [{'type': 'scrim', 'opacity': 0.5, 'from': 0.0, 'to': r3(d)},
         {'type': 'step', 'n': 1, 'text': 'CLEAR THE SPACE', 'from': r3(kw[0]), 'to': r3(d - 4.4), 'y': 300},
         {'type': 'step', 'n': 2, 'text': 'MAINTAIN OFFENSIVE SPACING', 'from': r3(kw[1]), 'to': r3(d - 4.4), 'y': 420},
         {'type': 'step', 'n': 3, 'text': 'SET THE SCREEN AT THE RIGHT ANGLE', 'from': r3(kw[2]), 'to': r3(d - 4.4), 'y': 540},
         {'type': 'step', 'n': 4, 'text': 'READ THE DEFENSIVE REACTION', 'from': r3(kw[3]), 'to': r3(d - 4.4), 'y': 660},
         {'type': 'title', 'lines': ['E2A BASKETBALL'], 'gold': [0], 'reveal': 'mask', 'from': r3(d - 4.0), 'to': r3(d), 'y': 380, 'size': 96,
          'sub': 'Learn the European Way.', 'noOut': True},
         {'type': 'logo', 'big': True, 'y': 640, 'from': r3(d - 3.6), 'to': r3(d)}], lo=0.0)

    ep = {'id': 'e2a-offball-screen-to-seal-v1', 'title': 'OFF-BALL SCREEN TO SEAL: Reading and Punishing the Defensive Switch', 'fps': 30,
          'voice': voice, 'tail': r3(t_end - e0('close')), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [w for k, _, _ in LINES for w in W[k]], 'noSubtitles': True, 'noCourtLogo': False, 'gradeBottom': 0.0,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    meta = {'duration': t_end, 'cuts': {k: r3(v) for k, v in cuts.items()}, 'dur': dur, 'speeds': SP, 'events': EV}
    return {'episode': ep}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words'); ap.add_argument('--synthetic', action='store_true')
    ap.add_argument('--voice', default='offball-seal/silence.wav'); ap.add_argument('--music'); ap.add_argument('--out', required=True)
    ap.add_argument('--script', help='write the narration script.json (tools/narrator.py params) here')
    ap.add_argument('--fit', help='also write an episode file with play ids + .words.json (qc-tactical3d / frame-fit)')
    a = ap.parse_args()
    if a.script:
        json.dump(script_json(), open(a.script, 'w'), indent=1, ensure_ascii=False)
    words = None if a.synthetic else json.load(open(a.words))
    props, meta = build(words, a.voice, a.music, silent=a.synthetic)
    json.dump(props, open(a.out, 'w'))
    if a.fit:
        ep = dict(props['episode']); ep['plays'] = {k: v['id'] for k, v in PL.items()}
        json.dump(ep, open(a.fit, 'w')); json.dump(ep['words'], open(a.fit.replace('.json', '.words.json'), 'w'))
    print(json.dumps(meta, indent=0)[:3000])
