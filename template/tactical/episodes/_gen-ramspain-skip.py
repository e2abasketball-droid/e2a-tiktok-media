#!/usr/bin/env python3
"""E2A BASKETBALL IQ - RAM SPAIN PICK & ROLL: THE SKIP PASS TRAP (owner master prompt 2026-12-05 16:44Z). English, E2A only.
Plays: rs-a-help (READ 1) and rs-b-stay (READ 2), identical up to marks.decide (tactical/specs/_gen-ramspain-skip.py).
Camera family: sideline three-quarter, basket on the LEFT, weak-side corner (O2) in the NEAR corner (same orientation as
the source footage); never flips. Both reads use the SAME camera so the viewer sees they come from one action.
Storyboard (shots anchored to the narration words):
 01 HOOK    the decision frame: X2 (the low man) between two threats; thin gold fork X2->O5 (ROLL) / X2->O2 (CORNER)
 02 SETUP   rewind to the alignment: five attackers marked
 03 RAM     O2 screens X5, O5 runs to the top (RAM SCREEN), X5 late
 04 SPAIN   ball screen, O1 attacks right, O3 back-screens X5 (BACKSCREEN), roller ahead
 05 WEAK    the weak side: the help decision (ROLL / CORNER)
 06 READ 1  IF HE HELPS -> vacated corner -> skip lane -> catch-and-shoot three
 07 READ 2  back to the decision, same camera: IF HE STAYS -> rolling lane -> bounce pass -> layup
 08 LESSON  HELP -> THREE / STAY -> ROLL
 09 END     Basketball IQ + 2026 logo
  python3 tactical/episodes/_gen-ramspain-skip.py --words W.json --voice V --out props.json [--hook A|B|C] [--music M]
  python3 tactical/episodes/_gen-ramspain-skip.py --synthetic --out props.json --hook A   (silent preview timing)"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{v}.json'))) for k, v in (('A', 'rs-a-help'), ('B', 'rs-b-stay'))}
MA, MB = PL['A']['marks'], PL['B']['marks']
TD = MA['decide']
GOLD, WHITE, RED = '#C9A24D', '#FFFFFF', '#E5483A'

LINES = [('hook', 'ONE defender. TWO scoring options.'),
         ('setup', 'This is Ram Spain pick and roll.'),
         ('ram', 'First, the RAM screen frees the big to set the pick.'),
         ('spain', "As the ball handler attacks, a second player BACK-SCREENS the roller's defender."),
         ('weak', 'Now watch the WEAK SIDE.'),
         ('helpA', 'If the corner defender HELPS on the roll, the SKIP PASS finds the open shooter.'),
         ('payA', 'Catch. Shoot. Three.'),
         ('stayB', 'But if that defender STAYS HOME, the big rolls behind the defense.'),
         ('payB', 'Pass inside. Finish at the rim.'),
         ('lesson', 'Same action. TWO reads.'),
         ('iq', "That's Basketball IQ.")]
HOOKS = {'A': ('ONE defender. TWO scoring options.', 2, (['ONE DEFENDER.', 'TWO OPTIONS.'], [1]), 'OneDefender'),
         'B': ('Help on the roll? Watch the corner.', 4, (['HELP ON THE ROLL?', 'WATCH THE CORNER.'], [1]), 'WeakSide'),
         'C': ('Stop watching the ball screen. Watch the weak side.', 5, (['STOP WATCHING', 'THE BALL SCREEN.'], [1]), 'StopWatching')}
norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())


def line_words(words, lines):
    res, i = {}, 0
    for k, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['text']) for w in seg] == [norm(x) for x in text.split()], (k, [w['text'] for w in seg])
        res[k] = seg
        i += n
    return res, i


def synthetic(lines, wps=2.9, gap=0.35):
    """Silent-preview timing (no voice yet): ~2.9 words/s, 0.35 s between lines."""
    out, t = [], 0.15
    for _, text in lines:
        for w in text.split():
            d = 0.16 + 0.035 * len(w)
            out.append({'text': w, 'start': round(t, 3), 'end': round(t + d, 3)})
            t += max(d, 1 / wps)
        t += gap
    return out


orb = lambda tg, dist, pitch, yaw=-90, fov=46: {'type': 'orbit', 'target': tg, 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}
key = lambda at, rig, ease=None: {'at': round(at, 3), 'rig': rig, **({'ease': ease} if ease else {})}
r3 = lambda x: round(x, 3)

# cameras (engine coords: basket (0, 1.575); O2 corner (+7, 1.35); O1 attacks toward x -4.6; yaw -90 = basket on the LEFT)
CAM_WIDE = orb([1.6, 4.4, 0.5], 19.0, 60)           # all ten players, both corners, the rim
CAM_HOOK0 = orb([3.6, 3.3, 0.6], 16.2, 58)          # the decision: X2, O5, O2 (near corner), rim
CAM_HOOK1 = orb([3.5, 3.3, 0.6], 15.5, 58, -88)
CAM_SET = orb([0.2, 6.2, 0.6], 21.0, 62)
CAM_RAM0 = orb([2.4, 5.0, 0.6], 15.0, 58)
CAM_RAM1 = orb([1.2, 6.8, 0.6], 15.5, 58)
CAM_SPN0 = orb([-0.6, 7.6, 0.6], 15.5, 58)
CAM_SPN1 = orb([0.0, 6.6, 0.6], 16.0, 59)
CAM_WEAK = orb([2.6, 3.5, 0.5], 18.0, 60)
CAM_READ = orb([3.1, 3.9, 0.5], 19.0, 60)           # SAME framing for READ 1 and READ 2
CAM_READ2 = orb([4.7, 3.0, 0.8], 13.5, 56)          # READ 1 payoff: the corner shooter and the rim
CAM_READB2 = orb([0.6, 3.6, 0.8], 13.0, 57)         # READ 2 payoff: the roller and the rim


def mk(p, fr, to, focus=None):
    o = {'type': 'marker', 'player': p, 'from': r3(fr), 'to': r3(to)}
    if focus:
        o['focusKeys'] = focus
    return o


def ring(p, fr, to, color=GOLD, size=1.0, pulse=False):
    return {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': r3(fr), 'to': r3(to)}


ttl = lambda lines, gold, fr, to, y=250, size=104: {'type': 'title', 'lines': lines, 'gold': gold, 'reveal': 'mask', 'from': r3(fr), 'to': r3(to), 'y': y, 'size': size, 'noOut': False}
chip = lambda text, fr, to, tone='gold', y=330, size=50: {'type': 'chip', 'text': text, 'tone': tone, 'align': 'center', 'size': size, 'from': r3(fr), 'to': r3(to), 'y': y}
pin = lambda p, text, fr, to, tone='gold', size=42: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size}
lane = lambda a, b, fr, to, color=GOLD, w=1.0: {'type': 'passLane', 'src': a, 'dst': b, 'color': color, 'w': w, 'from': r3(fr), 'to': r3(to)}
route = lambda p, t0, t1, fr, to, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': t0, 't1': t1, 'color': color, 'dashed': dashed, 'consume': True, 'from': r3(fr), 'to': r3(to)}


def inv(remap, pt):
    for (a, pa, *_), (b, pb, *_) in zip(remap, remap[1:]):
        if pa <= pt <= pb and pb > pa:
            return a + (b - a) * (pt - pa) / (pb - pa)
    raise ValueError(pt)


def speeds(remap, lo=0.1, hi=1.25, tag=''):
    out = []
    for (a, pa, *_), (b, pb, *_) in zip(remap, remap[1:]):
        if pb != pa:
            sp = (pb - pa) / (b - a)
            assert lo <= sp <= hi, ('playback speed', tag, a, b, round(sp, 3))
            out.append(round(sp, 2))
    return out


def build(words, voice, music, hook='A', env='cinema', silent=False):
    htext, hsync, (title, gold), _ = HOOKS[hook]
    lines = [('hook', htext)] + LINES[1:]
    if words is None:
        words = synthetic(lines)
    W, n_main = line_words(words, lines)
    assert n_main == len(words), (n_main, len(words))
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    t_end = r3(e0('iq') + 1.6)
    cuts = {'hook': 0.0, 'setup': s0('setup') - 0.12, 'ram': s0('ram') - 0.1, 'spain': s0('spain') - 0.1, 'weak': s0('weak') - 0.1,
            'readA': s0('helpA') - 0.1, 'readB': s0('stayB') - 0.15, 'lesson': s0('lesson') - 0.1, 'iq': s0('iq') - 0.15}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: wd(k, i) - cuts[sh]
    shots, EV, SP = [], {}, {}

    # 01 HOOK: the decision frame. X2 between ROLL and CORNER; the fork is drawn, the finishes are not shown ----------------
    d = dur['hook']
    tsy = min(L('hook', hsync, 'hook'), d - 0.6)
    rm = [[0, TD - 0.25], [tsy, TD + 0.02], [d, TD + 0.12]]
    SP['hook'] = speeds(rm, 0.02, 1.25, 'hook')
    EV['hook_fork'] = tsy
    shots.append({'id': 'hook', 'name': f'01 HOOK {hook}: one defender, two threats', 'at': 0.0, 'play': 'A', 'remap': rm,
                  'camera': [key(0, CAM_HOOK0), key(d, CAM_HOOK1, 'inOut')],
                  'ov3': [ring('X2', 0.0, d, GOLD, 1.05, True),
                          lane('X2', 'O5', tsy, d, GOLD, 1.0), lane('X2', 'O2', tsy + 0.12, d, GOLD, 1.0)],
                  'screen': [ttl(title, gold, 0.0, d, 250, 100),
                             dict(pin('O5', 'ROLL', tsy + 0.05, d, 'white', 40), z=0.0, dy=40),
                             dict(pin('O2', 'CORNER', tsy + 0.17, d, 'white', 40), z=2.0, dy=-40)]})

    # 02 SETUP: rewind to the alignment, five attackers marked --------------------------------------------------------------
    d = dur['setup']
    rm = [[0, 0.0], [d, min(1.15, 0.15 + d * 0.45)]]
    SP['setup'] = speeds(rm, 0.1, 1.25, 'setup')
    shots.append({'id': 'setup', 'name': '02 SETUP: Ram Spain pick and roll', 'at': cuts['setup'], 'play': 'A', 'remap': rm,
                  'camera': [key(0, CAM_SET), key(d, CAM_RAM0, 'inOut')],
                  'ov3': [mk(p, 0.05 + 0.08 * i, d) for i, p in enumerate(['O1', 'O2', 'O3', 'O4', 'O5'])],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.3}, ttl(['RAM SPAIN', 'PICK & ROLL'], [0], 0.1, d, 250, 100)]})

    # 03 RAM: O2 screens X5, O5 runs to the top, X5 late ---------------------------------------------------------------------
    d = dur['ram']
    tr = L('ram', 2, 'ram')
    p0 = rm[-1][1]
    rm = [[0, p0], [tr, MA['ramhit'] - 0.05], [d, MA['ballscreen'] - 0.1]]
    SP['ram'] = speeds(rm, 0.1, 1.25, 'ram')
    thit = inv(rm, MA['ramhit'])
    shots.append({'id': 'ram', 'name': '03 RAM: the screen for the screener', 'at': cuts['ram'], 'play': 'A', 'remap': rm,
                  'camera': [key(0, CAM_RAM0), key(d, CAM_RAM1, 'inOut')],
                  'ov3': [mk('O2', 0.0, d), mk('O5', 0.0, d),
                          {'type': 'screen', 'player': 'O2', 'n': 1, 'from': r3(max(0.0, tr - 0.3)), 'to': r3(d)},
                          route('O5', MA['ram'], MA['ballscreen'], max(0.0, tr - 0.3), d, GOLD),
                          ring('X5', thit, d, RED, 0.95)],
                  'screen': [chip('RAM SCREEN', tr - 0.05, d, 'gold', 330, 52),
                             dict(pin('X5', 'LATE', thit + 0.1, d, 'red', 38), z=0.0, dy=36)]})

    # 04 SPAIN: ball screen, O1 attacks right, O3 back-screens X5 ----------------------------------------------------------
    d = dur['spain']
    tbs = L('spain', 8, 'spain')            # "BACK-SCREENS"
    rm = [[0, MA['ballscreen'] - 0.1], [tbs, MA['backhit'] - 0.2], [d, TD]]
    SP['spain'] = speeds(rm, 0.1, 1.25, 'spain')
    tbh = inv(rm, MA['backhit'])
    shots.append({'id': 'spain', 'name': '04 SPAIN: the back screen on the roller defender', 'at': cuts['spain'], 'play': 'A', 'remap': rm,
                  'camera': [key(0, CAM_SPN0), key(d, CAM_SPN1, 'inOut')],
                  'ov3': [mk('O1', 0.0, d), mk('O5', 0.0, d), mk('O3', tbs - 0.5, d),
                          {'type': 'screen', 'player': 'O5', 'n': 1, 'from': 0.0, 'to': r3(tbs - 0.4)},
                          route('O1', MA['ballscreen'], TD, 0.0, d, WHITE),
                          {'type': 'screen', 'player': 'O3', 'n': 2, 'from': r3(tbs - 0.15), 'to': r3(d)},
                          ring('X5', tbs - 0.15, d, RED, 0.95),
                          route('O5', MA['roll'], TD + 0.3, tbs, d, GOLD)],
                  'screen': [chip('BALL SCREEN', 0.05, tbs - 0.25, 'white', 330, 48),
                             chip('BACKSCREEN', tbs - 0.1, d, 'gold', 330, 52),
                             dict(pin('X5', 'DELAYED', tbh + 0.15, d, 'red', 38), z=0.0, dy=36)]})

    # 05 WEAK SIDE: the decision (ROLL / CORNER) ----------------------------------------------------------------------------
    d = dur['weak']
    tws = L('weak', 3, 'weak')
    rm = [[0, TD - 0.06], [d, TD + 0.06]]
    SP['weak'] = speeds(rm, 0.02, 1.25, 'weak')
    EV['decision'] = cuts['weak']
    shots.append({'id': 'weak', 'name': '05 WEAK SIDE: the help decision', 'at': cuts['weak'], 'play': 'A', 'remap': rm,
                  'camera': [key(0, CAM_SPN1), key(min(d, 1.0), CAM_WEAK, 'inOut'), key(d, CAM_WEAK)],
                  'ov3': [ring('X2', tws - 0.1, d, GOLD, 1.05, True), mk('O2', tws, d), mk('O5', 0.0, d),
                          lane('X2', 'O5', tws + 0.25, d, GOLD, 1.0), lane('X2', 'O2', tws + 0.37, d, GOLD, 1.0)],
                  'screen': [chip('WEAK SIDE', tws - 0.1, d, 'gold', 330, 52),
                             dict(pin('O5', 'ROLL', tws + 0.3, d, 'white', 38), z=0.0, dy=38),
                             dict(pin('O2', 'CORNER', tws + 0.42, d, 'white', 38), z=2.0, dy=-40)]})

    # 06 READ 1: IF HE HELPS -> corner opens -> skip -> three ---------------------------------------------------------------
    d = dur['readA']
    th, tsk, tcatch = L('helpA', 4, 'readA'), L('helpA', 10, 'readA'), L('payA', 0, 'readA')
    rm = [[0, TD], [th, MA['pass'] - 0.12], [tsk, MA['pass'] + 0.12], [tcatch, MA['catch']], [d, min(PL['A']['duration'] - 0.2, MA['make'] + 0.35, MA['catch'] + 1.2 * (d - tcatch))]]
    rm = [r for i, r in enumerate(rm) if i == 0 or r[0] > rm[i - 1][0] + 1e-3]
    SP['readA'] = speeds(rm, 0.1, 1.25, 'readA')
    tpass, trel = inv(rm, MA['pass']), inv(rm, MA['release'])
    EV.update(readA_pass=cuts['readA'] + tpass, readA_release=cuts['readA'] + trel)
    shots.append({'id': 'readA', 'name': '06 READ 1: help -> skip -> corner three', 'at': cuts['readA'], 'play': 'A', 'remap': rm,
                  'camera': [key(0, CAM_READ), key(tpass, CAM_READ, 'inOut'), key(min(d, tpass + 1.4), CAM_READ2, 'inOut'), key(d, CAM_READ2)],
                  'ov3': [ring('X2', 0.0, d, RED, 1.0), mk('O2', 0.0, d), mk('O1', 0.0, tpass + 0.4),
                          route('X2', TD, MA['tag'], 0.1, tpass + 0.5, RED),
                          {'type': 'openSpace', 'at': [6.3, 1.7], 'r': 1.05, 'rx': 1.35, 'angle': 0.3, 'color': GOLD, 'from': r3(th + 0.2), 'to': r3(trel)},
                          lane('O1', 'O2', tpass - 0.35, tpass + 0.9, GOLD, 1.2),
                          {'type': 'ballTrail', 'len': 0.5, 'color': GOLD, 'from': r3(tpass), 'to': r3(inv(rm, MA['catch']) + 0.1)}],
                  'screen': [chip('IF HE HELPS', 0.05, tpass, 'red', 330, 50),
                             dict(pin('X2', 'HELPS', th, tpass + 0.3, 'red', 38), z=0.0, dy=36),
                             chip('SKIP PASS', tpass - 0.05, tcatch, 'gold', 330, 52),
                             ttl(['CORNER THREE'], [0], tcatch + 0.1, d, 250, 100)]})

    # 07 READ 2: back to the decision, same camera: IF HE STAYS -> roller -> layup ------------------------------------------
    d = dur['readB']
    tst, tpi = L('stayB', 4, 'readB'), L('payB', 0, 'readB')
    rm = [[0, TD], [tst + 0.2, MB['pass'] - 0.05], [tpi + 0.3, MB['catch'] + 0.05], [d, min(PL['B']['duration'] - 0.2, MB['make'] + 0.6, MB['catch'] + 0.05 + 1.2 * (d - tpi - 0.3))]]
    SP['readB'] = speeds(rm, 0.1, 1.25, 'readB')
    tpass, tcat, trel = inv(rm, MB['pass']), inv(rm, MB['catch']), inv(rm, MB['release'])
    EV.update(readB_pass=cuts['readB'] + tpass, readB_release=cuts['readB'] + trel)
    shots.append({'id': 'readB', 'name': '07 READ 2: stay -> hit the roller -> layup', 'at': cuts['readB'], 'play': 'B', 'remap': rm,
                  'camera': [key(0, CAM_READ), key(tpass, CAM_READ, 'inOut'), key(min(d, tcat + 0.6), CAM_READB2, 'inOut'), key(d, CAM_READB2)],
                  'ov3': [ring('X2', 0.0, d, WHITE, 1.0), mk('O5', 0.0, d), mk('O2', 0.0, tpass),
                          {'type': 'separation', 'a': 'O5', 'b': 'X5', 'color': GOLD, 'from': r3(tst), 'to': r3(tcat)},
                          route('O5', TD, MB['takeoff'], 0.2, tcat + 0.3, GOLD),
                          lane('O1', 'O5', tpass - 0.3, tcat + 0.2, GOLD, 1.2)],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.3}, chip('IF HE STAYS', 0.05, tpass, 'white', 330, 50),
                             dict(pin('X2', 'STAYS', tst - 0.1, tpass + 0.4, 'white', 38), z=0.0, dy=36),
                             chip('HIT THE ROLLER', tpass - 0.05, tcat + 0.4, 'gold', 330, 52),
                             ttl(['FINISH AT THE RIM'], [0], tcat + 0.45, d, 250, 92)]})

    # 08 LESSON: same action, two reads ------------------------------------------------------------------------------------
    d = dur['lesson']
    rm = [[0, TD - 0.02], [d, TD + 0.04]]
    SP['lesson'] = speeds(rm, 0.005, 1.25, 'lesson')
    shots.append({'id': 'lesson', 'name': '08 LESSON: same action, two reads', 'at': cuts['lesson'], 'play': 'A', 'remap': rm,
                  'camera': [key(0, CAM_WEAK), key(d, orb([2.0, 4.2, 0.5], 17.0, 60), 'linear')],
                  'ov3': [ring('X2', 0.0, d, GOLD, 1.05), lane('X2', 'O5', 0.1, d, GOLD, 0.7), lane('X2', 'O2', 0.2, d, GOLD, 0.7)],
                  'screen': [ttl(['SAME ACTION.', 'TWO READS.'], [1], 0.05, d, 250, 100),
                             chip('HELP  >  THREE', 0.35, d, 'gold', 1180, 54), chip('STAY  >  ROLL', 0.55, d, 'gold', 1270, 54)]})

    # 09 END ---------------------------------------------------------------------------------------------------------------
    d = dur['iq']
    rm = [[0, TD + 0.04], [d, TD + 0.08]]
    shots.append({'id': 'iq', 'name': "09 END: That's Basketball IQ.", 'at': cuts['iq'], 'play': 'A', 'remap': rm,
                  'camera': [key(0, orb([2.0, 4.2, 0.5], 17.0, 60)), key(d, orb([2.0, 4.2, 0.5], 18.0, 61), 'linear')],
                  'ov3': [],
                  'screen': [{'type': 'scrim', 'opacity': 0.45, 'from': 0.0, 'to': r3(d)}, ttl(['BASKETBALL IQ'], [0], 0.05, d, 250, 104),
                             {'type': 'logo', 'big': True, 'y': 1180, 'from': 0.3, 'to': r3(d)}]})

    kw = ['ONE', 'TWO', 'RAM', 'Spain', 'BACK-SCREENS', 'WEAK', 'SIDE.', 'HELPS', 'SKIP', 'PASS', 'Three.', 'STAYS', 'HOME,', 'rim.', 'reads.', 'IQ.',
          'corner.', 'roll?', 'Stop']
    ep = {'id': f'e2a-ramspain-skip-v1-hook{hook}', 'title': 'RAM SPAIN PICK & ROLL: THE SKIP PASS TRAP', 'fps': 30, 'voice': voice,
          'tail': r3(t_end - e0('iq')), 'autoSfx': False, 'pinV2': True, 'env': env, 'athleteRenderer': 'v33',
          'words': [w for k, _ in lines for w in W[k]], 'subtitleGroups': [len(t.split()) for _, t in lines], 'subtitleBlock': True,
          'subtitleCommas': True, 'subtitleY': 1420, 'subtitleHide': [[r3(cuts['lesson']), t_end]] + ([[0.0, t_end]] if silent else []),
          'keywords': kw, 'gradeBottom': 0.3, 'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    return {'episode': ep}, {'duration': t_end, 'cuts': {k: r3(v) for k, v in cuts.items()}, 'dur': dur, 'speeds': SP,
                             'events': {k: r3(v) for k, v in EV.items()}}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words')
    ap.add_argument('--synthetic', action='store_true', help='silent preview: synthetic word timing, subtitles hidden')
    ap.add_argument('--voice', default='ramspain/silence.wav')
    ap.add_argument('--out', required=True)
    ap.add_argument('--hook', default='A', choices='ABC')
    ap.add_argument('--music')
    ap.add_argument('--env', default='cinema')
    ap.add_argument('--fit', help='also write an episode file with play ids + .words.json (frame-fit / qc-tactical3d)')
    a = ap.parse_args()
    words = None if a.synthetic else json.load(open(a.words))
    props, meta = build(words, a.voice, a.music, a.hook, a.env, silent=a.synthetic)
    json.dump(props, open(a.out, 'w'))
    if a.fit:
        ep = dict(props['episode'])
        ep['plays'] = {k: v['id'] for k, v in PL.items()}
        json.dump(ep, open(a.fit, 'w'))
        json.dump(ep['words'], open(a.fit.replace('.json', '.words.json'), 'w'))
    print(json.dumps(meta))
