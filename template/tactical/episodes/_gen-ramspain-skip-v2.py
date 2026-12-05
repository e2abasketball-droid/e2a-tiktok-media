#!/usr/bin/env python3
"""E2A BASKETBALL IQ - RAM SPAIN PICK & ROLL SKIP **V2** (owner brief 2026-12-05 18:39Z: camera first, tactical clarity
second, motion graphics third). Same plays as V1 (rs-a-help / rs-b-stay, identical up to marks.decide = the shared
RAM_SPAIN_COMMON_DECISION_POINT), same Nathaniel take and word timing as V1 (owner card 18:41Z: reuse, 0 credits).

CAMERA: ONE camera for the whole tactical story, E2A_HighMidcourt_TacticalCam (template/tactical/presets/
e2a-highmidcourt-tacticalcam.json): on the court's central axis, ~3 m behind the half-court line, ~13.5 m high, looking
at the attacking basket (yaw 0 = basket at the top). Chosen with scripts/hmc-camera-eval.mts (all ten players, ball,
rim and both corners inside the safe frame on every frame of both reads; best player size vs occlusion score).
No cuts to other angles, no orbits, no close-ups: graphics live in the top band (titles/chips) and the bottom band
(short subtitles), the court band in the middle is never covered.

Graphic system (one primary graphic per beat; everything anchored to the real 3D positions):
  PlayerMovementTracker = route (consume) ; ScreenVisualizer = screenTag (stencil + arrow to the screened defender +
  floor label, from the plant) ; HelpOrStay = gold ring on X2 + two thin lanes X2->O5 / X2->O2 ; help path = ghost at
  X2's decision spot linked to X2 + red route ; open corner = small openSpace ; rolling lane = openLane behind X5 ;
  passing windows = passLane.
  python3 tactical/episodes/_gen-ramspain-skip-v2.py --words W.json --voice V --out props.json [--hook A|B|C] [--graphics 0|1]
  --graphics 0 -> camera proof (no graphics, no titles, no subtitles) ; --proof -> graphics proof (no titles/subtitles)"""
import argparse, importlib.util, json, os

D = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('v1', os.path.join(D, '_gen-ramspain-skip.py'))
v1 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(v1)
PL, MA, MB, TD = v1.PL, v1.MA, v1.MB, v1.TD
GOLD, WHITE, RED = v1.GOLD, v1.WHITE, v1.RED
r3, key, orb, inv, speeds = v1.r3, v1.key, v1.orb, v1.inv, v1.speeds
mk, ring, ttl, chip, pin, lane, route = v1.mk, v1.ring, v1.ttl, v1.chip, v1.pin, v1.lane, v1.route
T = os.path.dirname(os.path.dirname(D))
PRESET = json.load(open(os.path.join(T, 'tactical', 'presets', 'e2a-highmidcourt-tacticalcam.json')))
HMC = {'type': 'orbit', **PRESET['rig']}
RIM = [0.0, 1.575]
TITLE_Y, CHIP_Y, SUB_Y = 150, 300, 1650


def build(words, voice, music, hook='A', env='cinema', silent=False, graphics=True, proof=False):
    htext, hsync, (title, gold), _ = v1.HOOKS[hook]
    lines = [('hook', htext)] + v1.LINES[1:]
    if words is None:
        words = v1.synthetic(lines)
    W, n_main = v1.line_words(words, lines)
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
    cam = lambda d: [key(0, HMC), key(d, HMC)]
    shots, EV, SP = [], {}, {}

    def add(sid, name, play, rm, d, ov3, scr):
        if not graphics:
            ov3, scr = [], [s for s in scr if s.get('type') == 'rewind']
        elif proof:
            scr = [s for s in scr if s.get('type') in ('rewind', 'pin', 'chip')]
        shots.append({'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': play, 'remap': rm, 'camera': cam(d), 'ov3': ov3, 'screen': scr})

    # 01 HOOK: the decision frame. X2 between the roller and the corner shooter (two thin connections) -----------------
    d = dur['hook']
    tsy = min(L('hook', hsync, 'hook'), d - 0.6)
    rm = [[0, TD - 0.25], [tsy, TD + 0.02], [d, TD + 0.12]]
    SP['hook'] = speeds(rm, 0.02, 1.25, 'hook')
    EV['hook_fork'] = tsy
    add('hook', f'01 HOOK {hook}: one defender, two threats', 'A', rm, d,
        [ring('X2', 0.0, d, GOLD, 1.1, True), mk('O5', 0.15, d), mk('O2', 0.25, d),
         lane('X2', 'O5', tsy, d, GOLD, 0.9), lane('X2', 'O2', tsy + 0.12, d, GOLD, 0.9)],
        [ttl(title, gold, 0.0, d, TITLE_Y, 96),
         dict(pin('O5', 'ROLL', tsy + 0.05, d, 'white', 38), z=2.0, dy=-36),
         dict(pin('O2', 'CORNER', tsy + 0.17, d, 'white', 38), z=2.0, dy=-36)])

    # 02 SETUP: back to the alignment (short rewind), attackers then defenders marked, three role labels ---------------
    d = dur['setup']
    rm = [[0, 0.0], [d, min(1.15, 0.15 + d * 0.45)]]
    SP['setup'] = speeds(rm, 0.1, 1.25, 'setup')
    att = [mk(p, 0.05 + 0.07 * i, dur['setup'] + dur['ram'] + dur['spain']) for i, p in enumerate(['O1', 'O2', 'O3', 'O4', 'O5'])]
    dfn = [dict(mk(p, 0.45 + 0.07 * i, d), team='defense') for i, p in enumerate(['X1', 'X2', 'X3', 'X4', 'X5'])]
    add('setup', '02 SETUP: who does what', 'A', rm, d, att + dfn,
        [{'type': 'rewind', 'from': 0.0, 'to': 0.3}, ttl(['RAM SPAIN', 'PICK & ROLL'], [0], 0.1, d, TITLE_Y, 96),
         dict(pin('O2', 'RAM', 0.55, d, 'gold', 34), z=2.0, dy=-34),
         dict(pin('O5', 'SCREEN + ROLL', 0.8, d, 'gold', 34), z=2.0, dy=-34),
         dict(pin('O3', 'BACKSCREEN', 1.05, d, 'gold', 34), z=2.0, dy=-34)])

    # 03 RAM: O2 screens X5 -> O5 free to go and set the ball screen; X5 held; O2 relocates -------------------------------
    d = dur['ram']
    tr = L('ram', 2, 'ram')
    p0 = rm[-1][1]
    rm = [[0, p0], [tr, MA['ramhit'] - 0.05], [d, MA['ballscreen'] - 0.1]]
    SP['ram'] = speeds(rm, 0.1, 1.25, 'ram')
    thit, toff = inv(rm, MA['ramhit']), inv(rm, MA['ramoff'])
    tplant = inv(rm, MA['ram'])
    add('ram', '03 RAM: the screen for the screener', 'A', rm, d,
        [{'type': 'screenTag', 'player': 'O2', 'vs': 'X5', 'n': 1, 'label': '', 'plantAt': MA['ram'], 'yaw': 0, 'size': 0.9,
          'from': r3(max(0.0, tplant - 0.05)), 'to': r3(min(d, toff + 0.6))},
         route('O5', MA['ram'], MA['ballscreen'], max(0.0, tplant), d, GOLD),
         ring('X5', thit, min(d, toff + 0.9), RED, 0.95),
         route('O2', MA['ramoff'], 3.8, toff, d, WHITE, True)],
        [chip('RAM SCREEN', max(0.0, tplant - 0.1), d, 'gold', CHIP_Y, 52),
         dict(pin('X5', 'HELD', thit + 0.1, min(d, toff + 0.9), 'red', 34), z=2.0, dy=-34)])

    # 04 SPAIN: ball screen (O5 on X1), O1 attacks right, O3 back-screens X5, O5 rolls -------------------------------------
    d = dur['spain']
    tbs = L('spain', 8, 'spain')            # "BACK-SCREENS"
    rm = [[0, MA['ballscreen'] - 0.1], [tbs, MA['backhit'] - 0.2], [d, TD]]
    SP['spain'] = speeds(rm, 0.1, 1.25, 'spain')
    tbh, tbp = inv(rm, MA['backhit']), inv(rm, MA['backscreen'])
    add('spain', '04 SPAIN: ball screen, then the back screen on the roller defender', 'A', rm, d,
        [{'type': 'screenTag', 'player': 'O5', 'vs': 'X1', 'n': 2, 'label': '', 'plantAt': MA['ballscreen'], 'yaw': 0, 'size': 0.9,
          'from': 0.0, 'to': r3(max(0.4, tbp - 0.15))},
         route('O1', MA['ballscreen'], TD, 0.0, r3(tbp + 0.3), WHITE),
         {'type': 'screenTag', 'player': 'O3', 'vs': 'X5', 'n': 3, 'label': '', 'plantAt': MA['backscreen'], 'yaw': 0, 'size': 0.9,
          'from': r3(max(0.0, tbp - 0.1)), 'to': r3(d)},
         ring('X5', tbp, d, RED, 0.95),
         route('O5', MA['roll'], TD + 0.35, max(0.0, tbp - 0.2), d, GOLD)],
        [chip('BALL SCREEN', 0.05, max(0.4, tbp - 0.15), 'gold', CHIP_Y, 50),
         chip('BACKSCREEN', max(0.0, tbp - 0.1), d, 'gold', CHIP_Y, 52),
         dict(pin('X5', 'DELAYED', tbh + 0.15, d, 'red', 34), z=2.0, dy=-34)])

    # 05 DECISION (E2A_HelpOrStay): the help defender, his two responsibilities ------------------------------------------
    d = dur['weak']
    tws = L('weak', 3, 'weak')
    rm = [[0, TD - 0.06], [d, TD + 0.06]]
    SP['weak'] = speeds(rm, 0.02, 1.25, 'weak')
    EV['decision'] = cuts['weak']
    add('weak', '05 DECISION: help or stay', 'A', rm, d,
        [ring('X2', 0.0, d, GOLD, 1.1, True), mk('O2', 0.0, d), mk('O5', 0.0, d),
         lane('X2', 'O5', tws + 0.2, d, GOLD, 0.9), lane('X2', 'O2', tws + 0.32, d, GOLD, 0.9)],
        [chip('HELP OR STAY?', 0.0, d, 'gold', CHIP_Y, 52),
         dict(pin('X2', 'HELP DEFENDER', 0.05, tws + 0.2, 'gold', 34), z=2.0, dy=-34),
         dict(pin('O5', 'ROLL', tws + 0.25, d, 'white', 34), z=2.0, dy=-34),
         dict(pin('O2', 'CORNER', tws + 0.37, d, 'white', 34), z=2.0, dy=-34)])

    # 06 READ 1: IF HE HELPS -> corner opens -> skip window -> catch and shoot three ------------------------------------
    d = dur['readA']
    th, tsk, tcatch = L('helpA', 4, 'readA'), L('helpA', 10, 'readA'), L('payA', 0, 'readA')
    rm = [[0, TD], [th, MA['pass'] - 0.12], [tsk, MA['pass'] + 0.12], [tcatch, MA['catch']], [d, min(PL['A']['duration'] - 0.2, MA['make'] + 0.35, MA['catch'] + 1.2 * (d - tcatch))]]
    rm = [r for i, r in enumerate(rm) if i == 0 or r[0] > rm[i - 1][0] + 1e-3]
    SP['readA'] = speeds(rm, 0.1, 1.25, 'readA')
    tpass, tcat, trel = inv(rm, MA['pass']), inv(rm, MA['catch']), inv(rm, MA['release'])
    EV.update(readA_pass=cuts['readA'] + tpass, readA_release=cuts['readA'] + trel)
    add('readA', '06 READ 1: help -> skip -> corner three', 'A', rm, d,
        [ring('X2', 0.0, trel + 0.4, RED, 1.0), mk('O2', 0.0, d), mk('O5', 0.0, tpass + 0.3),
         {'type': 'ghost', 'player': 'X2', 't': TD, 'link': True, 'from': 0.1, 'to': r3(tcat + 0.3)},
         route('X2', TD, MA['tag'], 0.1, tpass + 0.4, RED),
         {'type': 'openSpace', 'at': [6.4, 1.6], 'r': 0.9, 'rx': 1.15, 'angle': 0.3, 'color': GOLD, 'from': r3(th + 0.15), 'to': r3(trel)},
         lane('O1', 'O2', max(0.2, tpass - 0.45), tpass + 0.9, GOLD, 1.1),
         {'type': 'ballTrail', 'len': 0.5, 'color': GOLD, 'from': r3(tpass), 'to': r3(tcat + 0.1)}],
        [chip('IF HE HELPS', 0.05, tpass - 0.1, 'red', CHIP_Y, 50),
         dict(pin('X2', 'HELPS', th, tpass + 0.3, 'red', 34), z=2.0, dy=-34),
         dict(pin('O2', 'OPEN', th + 0.25, tcat, 'gold', 34), z=2.0, dy=-34),
         chip('HELP  >  SKIP', tpass - 0.1, tcat + 0.1, 'gold', CHIP_Y, 52),
         chip('OPEN THREE', tcat + 0.1, d, 'gold', CHIP_Y, 56)])

    # 07 READ 2: short reset to the SAME decision point: IF HE STAYS -> rolling lane -> pass -> finish ----------------------
    d = dur['readB']
    tst, tpi = L('stayB', 4, 'readB'), L('payB', 0, 'readB')
    rm = [[0, TD], [tst + 0.2, MB['pass'] - 0.05], [tpi + 0.3, MB['catch'] + 0.05], [d, min(PL['B']['duration'] - 0.2, MB['make'] + 0.6, MB['catch'] + 0.05 + 1.2 * (d - tpi - 0.3))]]
    SP['readB'] = speeds(rm, 0.1, 1.25, 'readB')
    tpass, tcat, trel = inv(rm, MB['pass']), inv(rm, MB['catch']), inv(rm, MB['release'])
    EV.update(readB_pass=cuts['readB'] + tpass, readB_release=cuts['readB'] + trel)
    add('readB', '07 READ 2: stay -> rolling lane -> finish', 'B', rm, d,
        [ring('X2', 0.0, d, WHITE, 1.0), mk('O5', 0.0, d), mk('O2', 0.0, tpass + 0.3), ring('X5', 0.0, tcat, RED, 0.9),
         {'type': 'openLane', 'anchor': 'X5', 'target': RIM, 'width': 1.3, 'tip': 0.7, 'gap': 0.5, 'color': GOLD, 'draw': 0.6, 'chevrons': True,
          'from': r3(tst - 0.2), 'to': r3(tcat + 0.2)},
         lane('O1', 'O5', max(0.2, tpass - 0.35), tcat + 0.2, GOLD, 1.1)],
        [{'type': 'rewind', 'from': 0.0, 'to': 0.3}, chip('IF HE STAYS', 0.05, tpass - 0.1, 'blue', CHIP_Y, 50),
         dict(pin('X2', 'STAYS', tst - 0.1, tpass + 0.4, 'white', 34), z=2.0, dy=-34),
         chip('STAY  >  ROLL', tpass - 0.1, tcat + 0.4, 'gold', CHIP_Y, 52),
         chip('FINISH', tcat + 0.4, d, 'gold', CHIP_Y, 56)])

    # 08 LESSON: the decision point again, both outcomes ----------------------------------------------------------------
    d = dur['lesson']
    rm = [[0, TD - 0.02], [d, TD + 0.04]]
    SP['lesson'] = speeds(rm, 0.005, 1.25, 'lesson')
    add('lesson', '08 LESSON: same action, two reads', 'A', rm, d,
        [ring('X2', 0.0, d, GOLD, 1.1), lane('X2', 'O5', 0.1, d, GOLD, 0.8), lane('X2', 'O2', 0.2, d, GOLD, 0.8)],
        [ttl(['SAME ACTION.', 'TWO READS.'], [1], 0.05, d, TITLE_Y, 96),
         chip('HELP  >  THREE', 0.35, d, 'gold', 1600, 54), chip('STAY  >  ROLL', 0.55, d, 'gold', 1700, 54)])

    # 09 END --------------------------------------------------------------------------------------------------------------
    d = dur['iq']
    rm = [[0, TD + 0.04], [d, TD + 0.08]]
    add('iq', "09 END: That's Basketball IQ.", 'A', rm, d, [],
        [{'type': 'scrim', 'opacity': 0.45, 'from': 0.0, 'to': r3(d)}, ttl(['BASKETBALL IQ'], [0], 0.05, d, TITLE_Y, 100),
         {'type': 'logo', 'big': True, 'y': 1180, 'from': 0.3, 'to': r3(d)}])

    # short subtitle bursts (<= 4 words), bottom band below the court action
    groups = []
    for _, t in lines:
        n = len(t.split())
        k = -(-n // 4)
        base, extra = divmod(n, k)
        groups += [base + (1 if i < extra else 0) for i in range(k)]
    kw = ['ONE', 'TWO', 'RAM', 'Spain', 'BACK-SCREENS', 'WEAK', 'SIDE.', 'HELPS', 'SKIP', 'PASS', 'Three.', 'STAYS', 'HOME,', 'rim.', 'reads.', 'IQ.',
          'corner.', 'roll?', 'Stop']
    hide = [[r3(cuts['lesson']), t_end]] + ([[0.0, t_end]] if (silent or not graphics or proof) else [])
    ep = {'id': f'e2a-ramspain-skip-v2-hook{hook}', 'title': 'RAM SPAIN PICK & ROLL: THE SKIP PASS TRAP (V2)', 'fps': 30, 'voice': voice,
          'tail': r3(t_end - e0('iq')), 'autoSfx': False, 'pinV2': True, 'env': env, 'athleteRenderer': 'v33',
          'words': [w for k, _ in lines for w in W[k]], 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True,
          'subtitleY': SUB_Y, 'subtitleSize': 50, 'subtitleHide': hide, 'keywords': kw, 'gradeBottom': 0.15, 'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    return {'episode': ep}, {'duration': t_end, 'cuts': {k: r3(v) for k, v in cuts.items()}, 'dur': dur, 'speeds': SP,
                             'events': {k: r3(v) for k, v in EV.items()}, 'camera': PRESET['rig']}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words')
    ap.add_argument('--synthetic', action='store_true')
    ap.add_argument('--voice', default='ramspain/silence.wav')
    ap.add_argument('--out', required=True)
    ap.add_argument('--hook', default='A', choices='ABC')
    ap.add_argument('--music')
    ap.add_argument('--env', default='cinema')
    ap.add_argument('--graphics', type=int, default=1)
    ap.add_argument('--proof', action='store_true', help='graphics proof: 3D graphics + pins/chips, no titles, no subtitles')
    ap.add_argument('--fit', help='also write an episode file with play ids + .words.json (frame-fit / qc-tactical3d)')
    a = ap.parse_args()
    words = None if a.synthetic else json.load(open(a.words))
    props, meta = build(words, a.voice, a.music, a.hook, a.env, silent=a.synthetic, graphics=bool(a.graphics), proof=a.proof)
    json.dump(props, open(a.out, 'w'))
    if a.fit:
        ep = dict(props['episode'])
        ep['plays'] = {k: v['id'] for k, v in PL.items()}
        json.dump(ep, open(a.fit, 'w'))
        json.dump(ep['words'], open(a.fit.replace('.json', '.words.json'), 'w'))
    print(json.dumps(meta))
