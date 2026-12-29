#!/usr/bin/env python3
"""E2A LEARN 006 - Breaking a 1-2-1-1 Diamond Press (E2AL-006). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D full court (court 'full', far basket) + the E2A Learn graphic layer.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words
(e2al006.fit.words.json, produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/pressbreak.py on
E2AL-005's fullcourt.py / press.py). Edit kit: learn/lib/fcedit.py (E2AL-005, shared): side camera, the offense
inbounds on the LEFT of the screen and attacks to the RIGHT.

  python3 learn/episodes/E2AL-006/_gen-e2al006.py --voice e2al006/mix.final.wav --out /tmp/e2al6/props.json [--meta M.json]
"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fcedit import (Edit, CAMS, GOLD, WHITE, RED, OFF, DEF, r3, norm, key, push, cam_of, markers, ring, route, dash,  # noqa: E402
                    space, ftext, cov, pin, lane, trap_area, job_pins)
from pressbreak import triangle  # noqa: E402

IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al6-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
CHAPTERS = ['What the defense wants', 'The initial alignment', 'Securing the first pass', 'Passing triangles',
            'Attacking through the middle', 'Escaping traps', 'Ball reversal', 'Pass or dribble', 'Numerical advantages',
            'Common mistakes', 'Three complete possessions', 'The six principles']
C = CAMS
C['CORNER_FAR'] = cam_of((-7.6, -0.6, 20.0, 29.2))
C['TRAP'] = cam_of((2.2, 7.6, 20.6, 27.4))             # close-up on the right-side trap (nearest the camera)
C['TRAP_L'] = cam_of((-7.6, -2.2, 20.6, 27.4))
C['RIGHT'] = cam_of((-1.0, 7.6, 14.0, 29.2))            # ball side + middle, backcourt
C['MIDLANE'] = cam_of((-6.0, 7.6, 11.0, 27.0))


def tri(play, t, fr, to, labels=True, ids=None, names=None):
    """the passing triangle of the ball handler at play time t: spokes to forward / middle / behind (+ pins)"""
    tr = ids or triangle(PL[play], t)
    out, pins = [], []
    for role, txt in (('forward', 'FORWARD'), ('middle', 'MIDDLE'), ('back', 'BEHIND')):
        o = tr.get(role)
        txt = (names or {}).get(role, txt)
        if o:
            out.append(cov(tr['ball'], o, fr, to, GOLD))
            out.append(lane(tr['ball'], o, fr, to, GOLD))
            if labels:
                pins.append(pin(o, txt, fr, to, 'gold', 24))
    return out, pins


def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    S = lambda k: L[k][0]['start']
    Ee = lambda k: L[k][-1]['end']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in L[k]])
        return hits[n]

    END = r3(words[-1]['end'] + 4.0)
    ed = Edit(PL)
    clip, item = ed.clip, ed.item
    std = lambda fr, to: markers(fr, to)
    passes = ed.passes
    cut = {}

    # =========================================================================================== 00 INTRO
    cut['ch1'] = r3(S(1) - 0.6)
    t0, t1 = 0.0, cut['ch1']
    gN = W(0, 'Not')
    clip('00-intro', t0, t1, 'p1-middle', [(0.0, 0.0), (gN - 0.4, 1.4), (t1, 1.4 + (t1 - gN + 0.4) * 0.8)],
         [key(0, C['INTRO']), key(gN - 0.5, C['FULL_L']), key(t1, push(C['FULL_L'], 0.97), 'linear')], std(gN - 0.6, t1), maxv=0.8)
    item('intro', 0, gN - 0.1, kicker='E2A LEARN  ·  OFFENSE  ·  BREAKING THE PRESS', title=['BREAKING A 1-2-1-1', 'DIAMOND PRESS'],
         sub='A coaching masterclass: principles for all five players.', code='E2AL-006')
    item('point', gN + 0.05, t1 + 0.2, heading='Not a set play', items=[
        {'text': 'Principles', 'at': r3(W(0, 'principles'))}, {'text': 'For all five players', 'at': r3(W(0, 'all')), 'tone': 'white'}])

    # =========================================================================================== CH1 WHAT THE DEFENSE WANTS
    t0 = cut['ch1']
    item('chapter', t0, Ee(1) + 0.7, n=1, total=12, title='WHAT THE DEFENSE WANTS')
    cut['c1b'] = r3(S(3) - 0.2)
    t1 = cut['c1b']
    g0 = Ee(1) + 0.4
    gO = W(2, 'One')
    clip('01-diamond', t0, t1, 'c1-wants', [(t0, 0.2), (gO - 0.2, 0.9), (t1, 0.95)],
         [key(t0, C['FULL']), key(gO - 0.4, C['BACK']), key(t1, push(C['BACK'], 0.96), 'linear')],
         std(t0, t1) + [space(5.0, 23.0, W(2, 'sideline') - 0.2, gO - 0.1, 1.4, 2.4, color=RED), space(0.0, 19.0, W(2, 'middle') - 0.2, gO - 0.1, 1.5, color=WHITE),
                        ring('X1', W(2, 'One'), t1, GOLD, 1.0), ring('X2', W(2, 'two'), t1, GOLD, 1.0), ring('X3', W(2, 'two'), t1, GOLD, 1.0),
                        ring('X4', W(2, 'interceptor'), t1, GOLD, 1.0), ring('X5', W(2, 'safety'), t1, GOLD, 1.0, True)],
         [pin('X1', 'ON THE INBOUNDER', W(2, 'One'), t1, 'gold'), pin('X2', 'WING', W(2, 'two'), t1, 'gold'), pin('X3', 'WING', W(2, 'two') + 0.1, t1, 'gold'),
          pin('X4', 'INTERCEPTOR', W(2, 'interceptor'), t1, 'gold'), pin('X5', 'SAFETY', W(2, 'safety'), t1, 'gold')])
    item('name', g0 - 0.2, gO - 0.1, text='1-2-1-1', sub='The diamond press', kicker='FULL-COURT ZONE PRESS')
    item('caption', W(2, 'first'), gO - 0.15, text='FIRST PASS ON THE SIDELINE · MIDDLE CLOSED', tone='red')
    t0 = cut['c1b']
    cut['ch2'] = r3(S(4) - 0.6)
    t1 = cut['ch2']
    gR = W(3, 'Read')
    m = M['c1-wants']
    clip('01-traps', t0, t1, 'c1-wants', [(t0, 0.95), (W(3, 'traps') + 0.2, m['catch']), (W(3, 'rush') + 0.2, m['trap'] + 0.4), (gR - 0.2, DUR['c1-wants'] - 0.6), (t1, DUR['c1-wants'])],
         [key(t0, C['BACK']), key(W(3, 'traps') - 0.2, C['CORNER']), key(t1, C['CORNER'])],
         std(t0, t1) + passes('c1-wants', 0, 99, t0, t1, GOLD) + [trap_area('corner_r', S(3), t1, RED), trap_area('sideline_r', S(3) + 0.3, t1, RED),
                                                                 ring('O1', W(3, 'rush'), t1, RED, 1.0, True)],
         [pin('O1', 'TRAPPED', W(3, 'rush') + 0.3, t1, 'red')])
    item('caption', S(3), W(3, 'rush') - 0.1, text='CORNERS AND SIDELINES = TRAPS', tone='red')
    item('caption', W(3, 'rush'), gR - 0.1, text='RUSH YOU · HURRIED PASS · TURNOVER', tone='red')
    item('badge', gR, t1, text='READ IT FIRST')

    # =========================================================================================== CH2 ALIGNMENT
    t0 = cut['ch2']
    item('chapter', t0, Ee(4) + 0.7, n=2, total=12, title='THE INITIAL ALIGNMENT')
    cut['c2b'] = r3(S(6) - 0.2)
    t1 = cut['c2b']
    clip('02-balanced', t0, t1, 'c2-balanced', [(t0, 0.0), (W(5, 'Two') - 0.3, 0.3), (t1, DUR['c2-balanced'])],
         [key(t0, C['BACK']), key(Ee(4) + 0.3, C['BACK_L']), key(t1, push(C['BACK_L'], 0.97), 'linear')],
         std(t0, t1) + [ring('O4', W(5, 'inbounder'), t1, GOLD), ring('O1', W(5, 'Two'), t1, GOLD), ring('O2', W(5, 'Two'), t1, GOLD),
                        ring('O3', W(5, 'middle') - 0.3, t1, GOLD), ring('O5', W(5, 'deep') - 0.3, t1, GOLD, 1.0, True)],
         [pin('O4', 'INBOUNDER', W(5, 'inbounder'), t1, 'gold'), pin('O1', 'RECEIVER', W(5, 'Two'), t1, 'gold'), pin('O2', 'RECEIVER', W(5, 'Two') + 0.1, t1, 'gold'),
          pin('O3', 'MIDDLE', W(5, 'middle') - 0.2, t1, 'gold'), pin('O5', 'DEEP', W(5, 'deep') - 0.2, t1, 'gold')])
    item('point', S(5), t1 + 0.2, side='left', heading='One balanced structure', items=[
        {'text': 'Inbounder: out quickly', 'at': r3(W(5, 'inbounder'))}, {'text': '2 receivers: FT line extended', 'at': r3(W(5, 'Two'))},
        {'text': '1 in the middle', 'at': r3(W(5, 'middle') - 0.3)}, {'text': '1 deep: stretch the safety', 'at': r3(W(5, 'deep') - 0.3)}])
    t0 = cut['c2b']
    cut['c2c'] = r3(S(7) - 0.2)
    t1 = cut['c2c']
    clip('02-spacing', t0, t1, 'c2-balanced', [(t0, DUR['c2-balanced'] - 0.4), (t1, DUR['c2-balanced'])], [key(t0, C['BACK']), key(t1, push(C['BACK'], 0.95), 'linear')],
         std(t0, t1) + [cov('O1', 'O3', S(6), t1, GOLD), cov('O2', 'O3', S(6), t1, GOLD), cov('O4', 'O1', S(6) + 0.2, t1, GOLD), cov('O4', 'O2', S(6) + 0.2, t1, GOLD),
                        cov('O3', 'O5', S(6) + 0.4, t1, GOLD), ftext('4-5 M', 2.4, 20.2, S(6) + 0.3, t1, 0.8, GOLD),
                        ring('X2', W(6, 'guard') - 0.1, t1, WHITE), ring('X3', W(6, 'guard') - 0.1, t1, WHITE)])
    item('caption', S(6), W(6, 'press') - 0.1, text='4-5 METERS APART', sub='no defender can guard two players')
    item('caption', W(6, 'press'), t1, text='THE PRESS MUST STRETCH TO HALF COURT')
    t0 = cut['c2c']
    cut['c2d'] = r3(S(8) - 0.2)
    t1 = cut['c2d']
    clip('02-bunched', t0, t1, 'c2-bunched', [(t0, 0.0), (W(7, 'empty'), 1.9), (t1, DUR['c2-bunched'])], [key(t0, C['BACK']), key(t1, C['BACK'])],
         std(t0, t1) + [space(0.0, 18.2, W(7, 'empty') - 0.2, t1, 1.6, color=RED), ftext('EMPTY', 0.0, 18.2, W(7, 'empty'), t1, 0.8, RED),
                        ring('X2', W(7, 'Two') - 0.1, t1, RED, 1.0, True), ring('X3', W(7, 'Two') - 0.1, t1, RED, 1.0, True)],
         [pin('X2', 'GUARDS TWO', W(7, 'Two'), t1, 'red'), pin('X3', 'GUARDS TWO', W(7, 'Two') + 0.1, t1, 'red')])
    item('badge', S(7), t1, text='INCORRECT', tone='red')
    item('caption', S(7), W(7, 'Two') - 0.1, text='EVERYONE NEAR THE BALL · EMPTY MIDDLE', tone='red')
    item('caption', W(7, 'Two'), t1, text='TWO DEFENDERS GUARD THREE PLAYERS', tone='red')
    t0 = cut['c2d']
    cut['ch3'] = r3(S(9) - 0.6)
    t1 = cut['ch3']
    clip('02-one', t0, t1, 'c2-balanced', [(t0, DUR['c2-balanced'] - 0.2), (t1, DUR['c2-balanced'])], [key(t0, C['FULL']), key(t1, push(C['FULL'], 0.97), 'linear')], std(t0, t1))
    item('badge', t0 + 0.1, t1, text='CORRECT')
    item('caption', S(8), t1, text='ONE POSSIBLE STRUCTURE', sub='not the only one', tone='white')

    # =========================================================================================== CH3 FIRST PASS
    t0 = cut['ch3']
    item('chapter', t0, Ee(9) + 0.7, n=3, total=12, title='SECURING THE FIRST PASS')
    gB, gL = W(10, 'backdoor'), W(10, 'legal')
    cut['c3b'] = r3(gB - 0.3)
    t1 = cut['c3b']
    m = M['c3-vcut']
    clip('03-vcut', t0, t1, 'c3-vcut', [(t0, 0.0), (W(10, 'Vcut'), 0.6), (t1, m['catch'] + 0.4)], [key(t0, C['BACK']), key(W(10, 'Vcut') - 0.2, C['RIGHT']), key(t1, C['RIGHT'])],
         std(t0, t1) + [route('O1', 0.15, m['catch'], W(10, 'Vcut') - 0.3, t1)] + passes('c3-vcut', 0, 99, t0, t1, GOLD),
         [pin('O1', 'V-CUT', W(10, 'Vcut'), t1, 'gold')])
    item('caption', S(10), W(10, 'direction') - 0.1, text='CHANGE SPEED · CHANGE DIRECTION')
    item('name', W(10, 'direction') - 0.1, t1 + 0.05, text='V-CUT', kicker='GET OPEN')   # V3 S-READ: 0.68 s -> 1.5 s, no sub
    t0 = cut['c3b']
    cut['c3c'] = r3(gL - 0.3)
    t1 = cut['c3c']
    m = M['c3-backdoor']
    clip('03-backdoor', t0, t1, 'c3-backdoor', [(t0, 0.6), (t1, m['catch'] + 0.3)], [key(t0, C['RIGHT']), key(t1, C['MIDLANE'])],
         std(t0, t1) + [route('O1', 0.95, m['catch'], t0, t1), ring('X2', t0, t1, RED, 1.0)] + passes('c3-backdoor', 0, 99, t0, t1, GOLD),
         [pin('X2', 'OVERPLAYS', t0 + 0.1, t1, 'red'), pin('O1', 'BACKDOOR', gB + 0.4, t1, 'gold')])
    item('name', t0 + 0.1, t1, text='BACKDOOR', sub='Against the overplay')   # SYS-7: no kicker
    t0 = cut['c3c']
    cut['c3d'] = r3(S(12) - 0.2)
    t1 = cut['c3d']
    m = M['c3-screen']
    gF = W(11, 'Five')
    clip('03-screen', t0, t1, 'c3-screen', [(t0, 0.0), (W(11, 'inbounder') - 0.2, 1.6), (W(11, 'fixed') + 0.3, 2.9), (gF, m['catch'] + 0.3), (t1, DUR['c3-screen'])],
         [key(t0, C['BACK']), key(t1, C['BACK'])],
         std(t0, t1) + [route('O4', 0.2, 1.6, t0 + 0.2, t1, GOLD), {'type': 'screen', 'player': 'O3', 'n': 1, 'flat': True, 'pfrom': 1.85, 'pto': 2.85},
                        route('O2', 1.75, m['catch'], t0 + 0.4, t1)] + passes('c3-screen', 0, 99, t0, t1, GOLD),
         [pin('O3', 'LEGAL SCREEN', t0 + 0.2, W(11, 'inbounder') - 0.1, 'gold'), pin('O4', 'READS THE DEFENSE', W(11, 'inbounder'), gF - 0.1, 'gold'),
          pin('O4', 'RUNS THE BASELINE', W(11, 'run'), t1, 'gold')])
    item('caption', t0 + 0.05, W(11, 'inbounder') - 0.1, text='LEGAL SCREEN', sub='set, still, no contact')
    item('caption', W(11, 'inbounder'), gF - 0.1, text='READ THE DEFENSE · NOT A FIXED PLAYER')
    item('caption', gF, t1, text='5 SECONDS TO RELEASE', sub='made basket: run the baseline (FIBA Art. 17)', tone='white')
    t0 = cut['c3d']
    gC = W(12, 'Catch', 1)
    cut['c3e'] = r3(gC - 0.2)
    t1 = cut['c3e']
    m = M['c1-wants']
    clip('03-corner', t0, t1, 'c1-wants', [(t0, 0.6), (W(12, 'trap') + 0.2, m['trap'] + 0.3), (t1, m['trap'] + 1.2)], [key(t0, C['CORNER']), key(t1, C['CORNER'])],
         std(t0, t1) + [trap_area('corner_r', t0, t1, RED), ring('O1', t0 + 0.2, t1, RED, 1.0, True)] + passes('c1-wants', 0, 99, t0, t1, RED),
         [pin('O1', 'CORNER CATCH', t0 + 0.3, t1, 'red')])
    item('badge', S(12), t1, text='INCORRECT', tone='red')
    item('caption', S(12), t1, text='NO CORNER CATCH', sub='the perfect trap', tone='red')
    t0 = cut['c3e']
    cut['ch4'] = r3(S(13) - 0.6)
    t1 = cut['ch4']
    m = M['c3-vcut']
    clip('03-catch', t0, t1, 'c3-vcut', [(t0, 1.3), (W(12, 'balanced'), m['catch'] - 0.1), (W(12, 'open') + 0.2, m['catch'] + 0.4), (t1, DUR['c3-vcut'])],
         [key(t0, C['RIGHT']), key(t1, push(C['RIGHT'], 0.95), 'linear')],
         std(t0, t1) + [ring('O1', t0, t1, GOLD, 1.0, True), space(4.9, 21.1, t0, W(12, 'move'), 1.0)] + passes('c3-vcut', 0, 99, t0, t1, GOLD),
         [pin('O1', 'CATCH HIGHER', t0 + 0.1, W(12, 'open') - 0.1, 'gold'), pin('O1', 'OPEN TO THE COURT', W(12, 'open'), t1, 'gold')], maxv=0.6)
    item('badge', t0 + 0.05, t1, text='CORRECT')
    item('point', gC, t1 + 0.2, heading='The catch', items=[
        {'text': 'Catch higher', 'at': r3(gC)}, {'text': 'Move toward the ball', 'at': r3(W(12, 'move'))}, {'text': 'Land balanced', 'at': r3(W(12, 'land'))},
        {'text': 'Open to the court', 'at': r3(W(12, 'open'))}, {'text': 'Know your next pass', 'at': r3(W(12, 'know')), 'tone': 'white'}])

    # =========================================================================================== CH4 TRIANGLES
    t0 = cut['ch4']
    item('chapter', t0, Ee(13) + 0.7, n=4, total=12, title='PASSING TRIANGLES')
    cut['c4b'] = r3(S(15) - 0.2)
    t1 = cut['c4b']
    m = M['c5-r1']
    tA = m['catch'] + 0.25
    spk, tp = tri('c5-r1', tA, W(14, 'three'), t1)
    clip('04-three', t0, t1, 'c5-r1', [(t0, 1.2), (W(14, 'needs'), tA), (t1, tA + 0.001)], [key(t0, C['BACK']), key(W(14, 'needs') - 0.2, C['RIGHT']), key(t1, C['RIGHT'])],
         std(t0, t1) + spk + [ring('O1', W(14, 'ball'), t1, GOLD, 1.0, True)] + passes('c5-r1', 0, 2.5, t0, t1, GOLD), tp)
    item('badge', W(14, 'three') - 0.1, t1, text='FREEZE')
    item('caption', W(14, 'three'), t1, text='FORWARD · MIDDLE · SAFETY BEHIND')
    t0 = cut['c4b']
    cut['ch5'] = r3(S(16) - 0.6)
    t1 = cut['ch5']
    gW = W(15, 'With')
    tB = m['to_middle_c'] + 0.45
    spk2, tp2 = tri('c5-r1', tB, gW, t1, ids={'ball': 'O3', 'forward': 'O2', 'middle': 'O5', 'back': 'O1'}, names={'forward': 'AHEAD', 'middle': 'AHEAD', 'back': 'BEHIND'})
    clip('04-moves', t0, t1, 'c5-r1', [(t0, tA), (W(15, 'moves') + 0.3, tB), (gW - 0.2, tB + 0.001), (t1, tB + 0.002)], [key(t0, C['RIGHT']), key(gW - 0.4, C['MIDLANE']), key(t1, C['MIDLANE'])],
         std(t0, t1) + passes('c5-r1', 3.5, 5.0, t0, t1, GOLD) + spk2 + [ring('X2', W(15, 'two') - 0.1, t1, WHITE), ring('X1', W(15, 'two') - 0.1, t1, WHITE),
                                                                    ring('O3', gW, t1, GOLD, 1.0, True)],
         [pin('O3', 'THE TRIANGLE MOVES', W(15, 'moves'), gW - 0.1, 'gold')] + tp2, maxv=0.8)
    item('caption', W(15, 'Static'), gW - 0.1, text='STATIC SPACING LETS THE DEFENSE GUESS', tone='red')
    item('caption', gW, t1, text='THREE ANGLES', sub='two defenders cannot trap without leaving someone open')

    # =========================================================================================== CH5 THE MIDDLE
    t0 = cut['ch5']
    item('chapter', t0, Ee(16) + 0.7, n=5, total=12, title='ATTACKING THROUGH THE MIDDLE')
    cut['c5b'] = r3(S(18) - 0.2)
    t1 = cut['c5b']
    m = M['c5-r1']
    clip('05-middle', t0, t1, 'c5-r1', [(t0, 1.4), (Ee(16) + 0.4, 2.6), (W(17, 'beats') + 0.2, m['to_middle_c'] + 0.1), (W(17, 'turn'), m['to_middle_c'] + 0.6), (t1, m['to_middle_c'] + 1.0)],
         [key(t0, C['BACK']), key(t1, push(C['BACK'], 0.96), 'linear')],
         std(t0, t1) + passes('c5-r1', 0, 4.5, t0, t1, GOLD) +
         [ring('O3', S(17), W(17, 'sideline'), GOLD, 1.0, True), {'type': 'groupBand', 'ids': ['X1', 'X2', 'X3'], 'color': WHITE, 'w': 1.25, 'opacity': 0.18, 'from': W(17, 'beats'), 'to': t1}],
         [pin('O3', 'MIDDLE', S(17), W(17, 'sideline') - 0.1, 'tag'), pin('X2', 'BEATEN', W(17, 'beats') + 0.2, t1, 'tagRed')])
    item('caption', S(17), W(17, 'sideline') - 0.1, text='ONE MIDDLE PASS BEATS THE FIRST LINE')
    item('caption', W(17, 'sideline'), t1, text='THE SIDELINE STOPS HELPING', sub='the defense must turn and run')
    reads = [(18, 'c5-r1', 'READ 1 · ADVANCE IT', 'ahead', 'ADVANCE'), (19, 'c5-r2', 'READ 2 · ATTACK WITH THE DRIBBLE', 'attack', 'SPACE IN FRONT'),
             (20, 'c5-r3', 'READ 3 · REVERSE THE BALL', 'reverse', 'REVERSE')]
    for i, (k, pl, txt, mk, pn) in enumerate(reads):
        t0 = r3(S(k) - 0.2)
        t1 = r3(S(k + 1) - 0.2)
        cut[f'c5r{i + 1}'] = t0
        m = M[pl]
        a0 = m['to_middle_c'] - 0.2
        ga = L[k][2]['start'] if len(L[k]) > 2 else S(k) + 0.6
        clip(f'05-read{i + 1}', t0, t1, pl, [(t0, a0), (ga, a0 + 0.3), (t1, min(DUR[pl], m[mk] + 2.4))], [key(t0, C['MIDLANE']), key(t1, C['HALF'])],
             std(t0, t1) + passes(pl, 4.4, 99, t0, t1, GOLD) + ([route('O3', m['attack'], m['attack'] + 2.0, ga, t1)] if mk == 'attack' else []) +
             ([space(0.8, 14.6, ga - 0.2, t1, 1.4)] if mk == 'attack' else []) + ([band(['X1', 'X2', 'X3', 'X4'], ga - 0.1, t1)] if mk == 'reverse' else []),
             [pin('O3', pn, ga, t1, 'gold')] if mk != 'ahead' else [pin('O5', 'OPEN AHEAD · RIGHT', ga, t1, 'gold')], maxv=0.9)
        item('caption', S(k), t1, text=txt)
    t0 = r3(S(21) - 0.2)
    cut['c5x'] = t0
    cut['ch6'] = r3(S(22) - 0.6)
    t1 = cut['ch6']
    m = M['c5-closed']
    clip('05-closed', t0, t1, 'c5-closed', [(t0, m['catch'] + 0.2), (W(21, 'force') + 0.2, m['steal'] + 0.2), (t1, DUR['c5-closed'])], [key(t0, C['RIGHT']), key(t1, C['RIGHT'])],
         std(t0, t1) + [lane('O1', 'X3', t0, W(21, 'force') + 0.2), ring('X3', t0 + 0.2, t1, RED, 1.0, True)] + passes('c5-closed', 4.0, 99, W(21, 'force'), t1, RED),
         [pin('X3', 'CLOSED LANE', t0 + 0.3, t1, 'red')])
    item('badge', S(21), t1, text='INCORRECT', tone='red')
    item('caption', S(21), t1, text='NEVER FORCE A PASS INTO A CLOSED LANE', tone='red')

    # =========================================================================================== CH6 TRAPS
    t0 = cut['ch6']
    item('chapter', t0, Ee(22) + 0.7, n=6, total=12, title='ESCAPING TRAPS')
    cut['c6b'] = r3(S(24) - 0.2)
    t1 = cut['c6b']
    m = M['c6-s1']
    gCl = W(23, 'Closely')
    clip('06-composed', t0, t1, 'c6-s1', [(t0, 0.4), (S(23) + 0.4, m['catch'] + 0.3), (W(23, 'Stay') + 0.3, m['trap_set']), (W(23, 'Pivot'), m['trap_set'] + 0.5),
                                         (W(23, 'never'), m['trap_set'] + 1.0), (t1, m['trap_set'] + 1.35)],
         [key(t0, C['BACK']), key(S(23) + 0.2, C['TRAP']), key(t1, C['TRAP'])],
         std(t0, t1) + passes('c6-s1', 0, 2.0, t0, t1, GOLD) + [ring('O1', W(23, 'Stay'), t1, GOLD, 1.0, True), cov('X1', 'X2', W(23, 'trap') - 0.1, t1, RED),
                                                              {'type': 'deny', 'player': 'O1', 'toward': [-7.4, 27.4], 'color': RED, 'from': W(23, 'No'), 'to': W(23, 'Pivot') - 0.1}],
         [pin('O1', 'BALANCED · BALL HIGH', W(23, 'Stay'), W(23, 'No') - 0.1, 'gold'), pin('O1', 'NO DRIBBLE TO THE CORNER', W(23, 'No'), W(23, 'Pivot') - 0.1, 'red'),
          pin('O1', 'PIVOT TO SEE', W(23, 'Pivot'), gCl - 0.1, 'gold'), pin('O1', 'CLOSELY GUARDED · 5 S', gCl, t1, 'white')], maxv=0.7)
    item('caption', S(23), W(23, 'Stay') + 0.15, text='THE TRAP ARRIVES', tone='red')   # SYS-7
    item('point', W(23, 'Stay'), gCl - 0.1, side='left', heading='In the trap', items=[
        {'text': 'Balanced', 'at': r3(W(23, 'Stay'))}, {'text': 'Ball protected · head up', 'at': r3(W(23, 'ball'))},
        {'text': 'No dribble toward the corner', 'at': r3(W(23, 'No')), 'tone': 'red'}, {'text': 'Pivot to see', 'at': r3(W(23, 'Pivot'))},
        {'text': 'Never jump without a pass', 'at': r3(W(23, 'never')), 'tone': 'red'}])
    item('caption', gCl, t1, text='CLOSELY GUARDED: 5 SECONDS', sub='Art. 27 · within 1 m', tone='white')
    t0 = cut['c6b']
    cut['c6c'] = r3(S(25) - 0.2)
    t1 = cut['c6c']
    clip('06-help', t0, t1, 'c6-s1', [(t0, m['trap_set'] + 0.3), (t1, m['outlet'] - 0.05)], [key(t0, C['RIGHT']), key(t1, C['RIGHT'])],
         std(t0, t1) + [route('O3', m['catch'] + 0.6, m['catch'] + 1.8, W(24, 'middle') - 0.2, t1), route('O4', 1.4, 3.4, W(24, 'outlet') - 0.2, t1),
                        route('O5', m['catch'] + 0.1, m['catch'] + 2.0, W(24, 'man') - 0.2, t1), route('O2', m['catch'] + 0.1, m['catch'] + 2.2, W(24, 'deep') - 0.3, t1)],
         [pin('O3', 'MIDDLE FLASH', W(24, 'middle'), t1, 'gold'), pin('O4', 'OUTLET BEHIND', W(24, 'outlet'), t1, 'gold'),
          pin('O5', 'UP THE SIDELINE', W(24, 'man'), t1, 'gold'), pin('O2', 'DEEP', W(24, 'deep'), t1, 'gold')], maxv=0.5)
    item('caption', S(24), t1, text='FOUR TEAMMATES HELP')
    sols = [(25, 'c6-s1', 'outlet', 'SOLUTION 1 · PASS BACK', 'X3', 'JUMPS THE FLASH', 'O4'),
            (26, 'c6-s2', 'gap', 'SOLUTION 2 · PASS THROUGH THE GAP', 'X3', 'LATE', 'O3'),
            (27, 'c6-s3', 'over', 'SOLUTION 3 · OVER THE FIRST LINE', 'X5', 'STEPS UP', 'O2')]
    for i, (k, pl, mk, txt, xd, xt, rec) in enumerate(sols):
        t0 = r3(S(k) - 0.2)
        t1 = r3(S(k + 1) - 0.2)
        cut[f'c6s{i + 1}'] = t0
        m = M[pl]
        gP = W(k, 'Throw' if mk == 'over' else 'Pass')
        cm = C['FULL'] if mk == 'over' else C['RIGHT']
        clip(f'06-sol{i + 1}', t0, t1, pl, [(t0, m['trap_set'] + 0.4), (gP - 0.1, m[mk] + 0.05), (t1, min(DUR[pl], m[mk] + (3.2 if mk == 'over' else 1.6)))],
             [key(t0, C['RIGHT']), key(gP - 0.2, cm), key(t1, cm)],
             std(t0, t1) + [ring(xd, S(k) + 0.6, gP, RED, 1.0, True), ring(rec, gP - 0.3, t1, GOLD, 1.0, True)] + passes(pl, 3.5, 99, gP - 0.2, t1, GOLD) +
             ([space(3.4, 21.6, S(k) + 0.8, gP, 1.0)] if mk == 'gap' else []),
             [pin(xd, xt, S(k) + 0.6, gP - 0.1, 'red')], maxv=0.9)
        item('caption', S(k), t1, text=txt)
    t0 = r3(S(28) - 0.2)
    cut['c6p'] = t0
    cut['ch7'] = r3(S(29) - 0.6)
    t1 = cut['ch7']
    m = M['p1-middle']
    clip('06-prevent', t0, t1, 'p1-middle', [(t0, m['catch'] - 0.3), (W(28, 'Move'), m['to_middle']), (t1, m['to_middle_c'] + 0.9)], [key(t0, C['RIGHT']), key(t1, C['MIDLANE'])],
         std(t0, t1) + passes('p1-middle', 3.0, 5.0, t0, t1, GOLD) + [ring('O3', W(28, 'Move'), t1, GOLD, 1.0, True)],
         [pin('X2', 'TOO LATE', W(28, 'Move') + 0.5, t1, 'red')])
    item('badge', S(28), t1, text='BETTER STILL')
    item('caption', S(28), t1, text='PREVENT THE TRAP', sub='move the ball before it arrives')

    # =========================================================================================== CH7 BALL REVERSAL
    t0 = cut['ch7']
    item('chapter', t0, Ee(29) + 0.7, n=7, total=12, title='BALL REVERSAL')
    cut['c7b'] = r3(S(31) - 0.2)
    t1 = cut['c7b']
    m = M['c7-reverse']
    clip('07-reverse', t0, t1, 'c7-reverse', [(t0, 1.0), (S(30) + 0.3, m['catch'] + 0.2), (W(30, 'steps'), m['back'] - 0.1), (W(30, 'Ball', 1), m['back'] + 0.2),
                                             (W(30, 'across'), m['across'] + 0.1), (t1, min(DUR['c7-reverse'], m['attack'] + 1.6))],
         [key(t0, C['BACK']), key(t1, push(C['BACK'], 0.96), 'linear')],
         std(t0, t1) + passes('c7-reverse', 0, 99, t0, t1, GOLD) + [{'type': 'groupBand', 'ids': DEF[:4], 'color': WHITE, 'w': 1.25, 'opacity': 0.18, 'from': S(30), 'to': W(30, 'steps')},
                                                                  route('O4', 1.4, 4.0, W(30, 'steps') - 0.2, t1), space(-5.0, 21.0, W(30, 'across'), t1, 1.6)],
         [pin('O4', 'STEPS IN', W(30, 'steps'), W(30, 'Ball', 1) - 0.1, 'gold'), pin('X1', 'D1 TAKES THE TOP', W(30, 'Ball', 1), W(30, 'across') - 0.1, 'white'),
          pin('O2', 'READY · MEETS THE PASS', W(30, 'Ball', 1) + 0.3, W(30, 'across') - 0.1, 'gold'), pin('O2', 'WEAK SIDE OPEN', W(30, 'across'), t1, 'gold')], maxv=0.95)
    item('caption', S(30), W(30, 'Ball', 1) - 0.1, text='THE DIAMOND SHIFTS HARD TO THE BALL', tone='white')
    item('caption', W(30, 'Ball', 1), t1, text='BALL BACK · THEN ACROSS', sub='before the defense recovers')
    t0 = cut['c7b']
    cut['ch8'] = r3(S(32) - 0.6)
    t1 = cut['ch8']
    gP = W(31, 'Passing')
    mp = M['c7-passive']
    t0b = r3(gP - 0.3)
    clip('07-purpose', t0, t0b, 'c7-reverse', [(t0, m['attack'] + 1.6), (gP - 0.4, m['ahead'] + 0.6)], [key(t0, C['MIDLANE']), key(gP - 0.6, C['HALF']), key(gP - 0.3, C['BACK'])],
         std(t0, gP - 0.3) + passes('c7-reverse', 9.0, 99, t0, gP - 0.3, GOLD), maxv=1.0)
    # second part of the line: the passive version (8 s counted from the touch of the throw-in, FIBA Art. 28)
    item('caption', t0 + 0.05, gP - 0.4, text='BACK PASS THAT MOVES THE DEFENSE', sub='opens the forward pass')
    p2g = clip('07-passive', t0b, t1, 'c7-passive', [(t0b, mp['eight_start'] - 0.1), (t1, min(DUR['c7-passive'], mp['eight_start'] + (t1 - t0b) * 1.0))],
               [key(t0b, C['BACK']), key(t1, C['BACK'])], std(t0b, t1) + passes('c7-passive', 0, 99, t0b, t1, RED), maxv=1.0)
    for s_ in range(1, 9):
        g = p2g(mp['eight_start'] + s_ - 1)
        if g < t1 - 0.2:
            item('badge', g, min(t1, p2g(mp['eight_start'] + s_)), text=f'8-SECOND COUNT · {s_}', tone='red' if s_ >= 6 else 'gold')
    item('caption', t0b + 0.05, t1, text='PASSING WITHOUT PURPOSE BURNS THE 8 SECONDS', sub='counted from the inbound touch (FIBA Art. 28)', tone='red')

    # =========================================================================================== CH8 PASS OR DRIBBLE
    t0 = cut['ch8']
    item('chapter', t0, Ee(32) + 0.7, n=8, total=12, title='PASS OR DRIBBLE')
    cut['c8b'] = r3(S(34) - 0.2)
    t1 = cut['c8b']
    m = M['p1-middle']
    clip('08-pass', t0, t1, 'p1-middle', [(t0, 1.0), (S(33) + 0.2, m['catch'] + 0.1), (W(33, 'trap') + 0.2, m['to_middle'] + 0.2), (W(33, 'shifts') + 0.2, m['ahead'] + 0.2), (t1, m['ahead'] + 1.1)],
         [key(t0, C['BACK']), key(t1, C['MIDLANE'])], std(t0, t1) + passes('p1-middle', 0, 7.0, t0, t1, GOLD),
         [pin('O3', 'OPEN BEYOND THE FIRST LINE', W(33, 'teammate'), W(33, 'trap') - 0.1, 'gold'), pin('O1', 'AHEAD', W(33, 'shifts'), t1, 'gold')])
    item('name', S(33) - 0.1, t1, text='PASS', sub='open teammate · trap coming · defense shifting', kicker='DECISION')
    t0 = cut['c8b']
    cut['ch9'] = r3(S(35) - 0.6)
    t1 = cut['ch9']
    m = M['c8-beat']
    gDD = W(34, 'The', 1)
    clip('08-dribble', t0, t1, 'c8-beat', [(t0, m['catch'] - 0.3), (W(34, 'lane') + 0.2, m['attack'] + 0.4), (gDD, m['attack'] + 2.2), (t1, DUR['c8-beat'])],
         [key(t0, C['RIGHT']), key(gDD - 0.3, C['HALF']), key(t1, C['HALF'])],
         std(t0, t1) + [route('O1', m['attack'], m['attack'] + 2.0, W(34, 'lane') - 0.2, t1), space(5.6, 16.4, t0 + 0.3, W(34, 'beat') + 0.4, 1.2), ring('X2', t0 + 0.3, gDD, RED, 1.0)],
         [pin('X2', 'TRAP TOO LATE', t0 + 0.3, gDD - 0.1, 'red')])
    item('name', S(34) - 0.1, gDD - 0.1, text='DRIBBLE', sub='a lane opens: beat the trap', kicker='DECISION')
    item('badge', gDD, t1, text='THE DEFENSE DECIDES')

    # =========================================================================================== CH9 ADVANTAGES
    t0 = cut['ch9']
    item('chapter', t0, Ee(35) + 0.7, n=9, total=12, title='NUMERICAL ADVANTAGES')
    cut['c9b'] = r3(S(37) - 0.2)
    t1 = cut['c9b']
    # V6 (owner 28 Dec): rebuilt example: trap -> middle reads -> wing ahead -> 2 v 1 -> the last defender commits -> pass
    m = M['c9-two-one']
    gMid, gPass, gNow, gAtt = W(36, 'middle'), W(36, 'pass'), W(36, 'Now'), W(36, 'Attack')
    gCom, gTm, gMom, gPass2, gLay = W(36, 'commit'), W(36, 'teammate'), W(36, 'moment'), W(36, 'pass', 1), W(36, 'layup')
    fz = m['commit'] - 0.35                       # freeze: D5 about to step to the ball, the far wing still running
    clip('09-numbers', t0, t1, 'c9-two-one', [(t0, m['trap_set'] - 0.6), (S(36) + 0.3, m['trap_set']), (gMid - 0.2, m['gap'] - 0.05),
                                             (W(36, 'catches'), m['gap_c'] + 0.05), (gPass, m['ahead']), (gNow, m['ahead_c'] + 0.1),
                                             (gAtt, m['attack'] + 0.35), (gCom, fz), (gCom + 0.4, fz + 0.001), (gMom - 0.1, fz + 0.002),
                                             (gPass2, m['two_one'] + 0.05), (gLay + 0.6, m['layup_in']), (t1, DUR['c9-two-one'])],
         [key(t0, C['RIGHT']), key(gMid - 0.4, C['RIGHT']), key(gPass - 0.2, C['MIDLANE']), key(gNow, C['HALF']), key(gAtt + 0.2, C['FRONT']), key(t1, C['FRONT'])],
         std(t0, t1) + [cov('X1', 'X2', S(36), gMid - 0.2, RED)] + passes('c9-two-one', 3.5, 99, gMid - 0.4, t1, GOLD) +
         [ring('O3', gMid, gPass, GOLD, 1.0, True),
          {'type': 'groupBand', 'ids': ['O2', 'O5'], 'color': GOLD, 'w': 1.25, 'opacity': 0.16, 'from': gNow, 'to': gCom},
          ring('X5', gCom - 0.3, gPass2 + 0.4, RED, 1.0, True),
          route('O5', fz, m['two_one_c'], gTm - 0.2, gPass2), lane('O2', 'O5', gMom, gPass2 + 0.2, GOLD)],
         [pin('O3', 'THE MIDDLE READS IT', gMid, gPass - 0.1, 'gold'), pin('O2', 'WING AHEAD', gPass, gAtt - 0.1, 'gold'),
          pin('X5', 'MUST COMMIT', gCom, gPass2, 'red'), pin('O5', 'KEEPS RUNNING WIDE', gTm, gPass2, 'gold'), pin('O5', 'FREE · LAYUP', gPass2 + 0.2, t1, 'gold')],
         maxv=0.95)
    item('badge', S(36), gMid - 0.1, text='2 ON THE BALL = SOMEONE OPEN')
    item('badge', gNow, gCom - 0.1, text='2 v 1')
    item('badge', gCom, gMom - 0.1, text='FREEZE')
    item('badge', gMom, t1, text='2 v 1')
    item('caption', gMid, gNow - 0.1, text='THE MIDDLE READS IT AT ONCE', sub='pass to the wing ahead')
    item('caption', gAtt, gMom - 0.1, text='ATTACK THE RIM · MAKE THE LAST DEFENDER COMMIT')
    item('caption', gMom, t1, text='HE STEPS TO THE BALL → PASS', sub='simple layup')
    t0 = cut['c9b']
    cut['ch10'] = r3(S(38) - 0.6)
    t1 = cut['ch10']
    mp3 = M['p3-trap']
    gI = W(37, 'If')
    clip('09-decide', t0, t1, 'p3-trap', [(t0, mp3['ahead'] + 0.6), (gI, mp3['slow']), (t1, DUR['p3-trap'])], [key(t0, C['HALF']), key(t1, C['FRONT_L'])],
         std(t0, t1) + [route('O1', mp3['slow'], mp3['halfcourt'], gI, t1)] + [ring(x, gI + 0.3, t1, WHITE, 0.9) for x in DEF], maxv=0.7)
    item('caption', S(37), gI - 0.1, text='CLEAR ADVANTAGE → ATTACK THE BASKET')
    item('point', gI, t1 + 0.2, side='left', heading='Defense recovered?', items=[
        {'text': 'Run your half-court offense', 'at': r3(W(37, 'run'))}, {'text': 'Not the first shot', 'at': r3(W(37, 'Not')), 'tone': 'red'},
        {'text': 'The good one', 'at': r3(W(37, 'good'))}])

    # =========================================================================================== CH10 MISTAKES
    t0 = cut['ch10']
    item('chapter', t0, Ee(38) + 0.6, n=10, total=12, title='COMMON MISTAKES', sub='Eleven errors that feed the press.')
    MI = [  # line, first word of the fix, bad play, t, fix play, t, bad text, fix text, cam
        (39, 'Catch', 'c1-wants', 1.0, 'c3-vcut', 2.6, 'CATCHING IN THE CORNER', 'CATCH HIGHER', 'CORNER'),
        (40, 'Keep', 'c2-bunched', 0.3, 'c2-balanced', 0.8, 'EVERYONE RUNS TO THE BALL', 'KEEP YOUR SPACING', 'BACK'),
        (41, 'Fill', 'c2-bunched', 2.0, 'c5-r1', 3.0, 'AN EMPTY MIDDLE', 'FILL IT', 'BACK'),
        (42, 'Create', 'c10-static', 2.6, 'c6-s1', 3.0, 'STANDING STILL IN A TRAP', 'CREATE AN ANGLE', 'TRAP'),
        (43, 'Move', 'c10-dribble', 3.6, 'c5-r1', 3.4, 'TOO MUCH DRIBBLING', 'MOVE THE BALL', 'RIGHT'),
        (44, 'Open', 'c10-static', 2.2, 'c3-vcut', 2.9, 'BACK TO THE COURT', 'OPEN UP ON THE CATCH', 'TRAP'),
        (45, 'Read', 'c5-closed', 3.4, 'c5-r3', 3.6, 'FORCED, TELEGRAPHED PASSES', 'READ THE LANE', 'RIGHT'),
        (46, 'Pivot', 'c10-static', 3.6, 'c6-s1', 3.3, 'JUMPING WITH NO PASS', 'PIVOT', 'TRAP'),
        (47, 'Always', 'c10-static', 2.4, 'c6-s1', 3.6, 'NO OUTLET BEHIND THE BALL', 'ALWAYS SUPPORT', 'RIGHT'),
        (48, 'Take', 'c10-rush', 7.4, 'p2-reversal', r3(M['p2-reversal']['shot'] + 0.06), 'A RUSHED SHOT', 'TAKE THE GOOD ONE', 'FRONT'),   # V7: shot moved earlier
        (49, 'Cross', 'c7-passive', 8.2, 'c7-reverse', 6.4, 'FORGETTING THE 8 SECONDS', 'CROSS HALF COURT IN TIME', 'BACK')]
    for i, (k, fw, bad, pb, good, pg, txt, fix, cm) in enumerate(MI):
        a = cut['ch10'] if i == 0 else r3(S(k) - 0.2)
        b = r3(S(k + 1) - 0.2) if k < 49 else r3(S(50) - 0.6)
        gc = r3(W(k, fw) - 0.2)
        cmb = C[cm]
        clip(f'10-m{i + 1}-bad', a, gc, bad, [(a, pb), (max(a + 0.1, S(k) - 0.1), pb + 0.001), (gc, DUR[bad])], [key(a, cmb), key(gc, cmb)],
             std(a, gc) + passes(bad, 0, 99, a, gc, RED), maxv=1.0)
        clip(f'10-m{i + 1}-good', gc, b, good, [(gc, pg), (b, DUR[good])], [key(gc, cmb), key(b, cmb)], std(gc, b) + passes(good, 0, 99, gc, b, GOLD))
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)
    # mistake-specific accents (added to the shots just built: rings and pins on the key players)
    acc = {'10-m1-bad': [ring('O1', None, None, RED, 1.0, True), trap_area('corner_r', None, None, RED)], '10-m3-bad': [space(0.0, 18.2, None, None, 1.6, color=RED)],
           '10-m4-bad': [ring('O1', None, None, RED, 1.0, True)], '10-m5-bad': [ring('O1', None, None, RED, 1.0, True)],
           '10-m6-bad': [ring('O1', None, None, RED, 1.0, True)], '10-m7-bad': [ring('X3', None, None, RED, 1.0, True)],
           '10-m8-bad': [ring('O1', None, None, RED, 1.0, True)], '10-m9-bad': [space(3.0, 26.0, None, None, 1.2, color=RED)],
           '10-m10-bad': [ring('O3', None, None, RED, 1.0, True)], '10-m4-good': [ring('O1', None, None, GOLD, 1.0, True)],
           '10-m9-good': [ring('O4', None, None, GOLD, 1.0, True)], '10-m3-good': [ring('O3', None, None, GOLD, 1.0, True)]}
    for s_ in ed.shots:
        for o in acc.get(s_['id'], []):
            dur = s_['remap'][-1][0]
            s_['ov3'].append({**o, 'from': 0.15, 'to': r3(dur)})

    # =========================================================================================== CH11 POSSESSIONS
    t0 = r3(S(50) - 0.6)
    cut['ch11'] = t0
    item('chapter', t0, Ee(50) + 0.6, n=11, total=12, title='THREE COMPLETE POSSESSIONS', sub='Game speed, then slow motion.')
    POS = [(51, 52, 'p1-middle', 1.6, 'POSSESSION 1 · THROUGH THE MIDDLE'), (53, 54, 'p2-reversal', 3.6, 'POSSESSION 2 · BALL REVERSAL'),
           (55, 56, 'p3-trap', 0.9, 'POSSESSION 3 · ESCAPING THE TRAP')]
    for i, (kt, kr, pl, ps, title) in enumerate(POS):
        m = M[pl]
        a = t0 if i == 0 else r3(Ee(kt - 1) + 0.3)
        b = r3(S(kr) - 0.2)
        cut[f'p{i + 1}'] = a
        endp = m['layup_in'] + 0.3 if pl == 'p1-middle' else m['shot_in'] if pl == 'p2-reversal' else m['halfcourt'] + 0.4
        # V6 (owner 28 Dec): the WHOLE possession at game speed, from before the throw-in to the finish (no cut-in mid-play);
        # the first one waits for the chapter card to clear
        hold = r3(Ee(50) + 0.6) if i == 0 else a
        if pl == 'p2-reversal':
            # V7 (owner 29 Dec): the attack finishes earlier -> the live shot keeps game speed and shows the players
            # running back after the basket instead of slowing the whole possession down
            endp = min(DUR[pl], max(endp, 1.0 + (b - hold - 0.4)))
        p0 = min(1.0, max(0.0, endp - (b - hold - 0.4)))
        anc = [(a, p0), (hold, p0 + 0.001), (b - 0.4, endp), (b, endp + 0.001)] if hold > a + 0.05 else [(a, p0), (b - 0.4, endp), (b, endp + 0.001)]
        clip(f'11-p{i + 1}-live', a, b, pl, anc, [key(a, C['FULL']), key(b, C['FULL'])], std(a, b), maxv=1.1)
        item('badge', a + 0.2, b, text='GAME SPEED')
        item('caption', S(kt), b, text=title)
        # slow replay, explained
        a2, b2 = b, (r3(Ee(kr) + 0.3) if kr < 56 else r3(S(57) - 0.6))
        cut[f'p{i + 1}r'] = a2
        if pl == 'p1-middle':
            # V6 (owner 28 Dec): middle -> RIGHT lane, the far wing keeps running, the middle trails = a real 3 v 2; D5 leaves the
            # rim to stop the drive -> pass to the freed teammate
            gR, g3, gS, gF, gL = W(kr, 'right'), W(kr, 'Three'), W(kr, 'safety'), W(kr, 'Find'), W(kr, 'Layup')
            anc = [(a2, m['catch'] - 0.6), (W(kr, 'Pass') - 0.1, m['to_middle'] + 0.05), (gR, m['ahead'] + 0.25), (g3 + 0.2, m['attack'] + 0.3),
                   (gS + 0.2, m['commit'] - 0.2), (gF + 0.1, m['layup_pass'] + 0.05), (gL + 0.6, m['layup_in'] + 0.2), (b2, DUR[pl])]
            cams = [key(a2, C['RIGHT']), key(gR - 0.4, C['MIDLANE']), key(g3 - 0.2, C['HALF']), key(gS - 0.4, C['FRONT']), key(b2, C['FRONT'])]
            ov = [route('O3', 1.9, m['to_middle'], a2, W(kr, 'Pass')), ring('O1', gR - 0.3, g3, GOLD, 1.0, True),
                  {'type': 'groupBand', 'ids': ['O1', 'O2', 'O3'], 'color': GOLD, 'w': 1.25, 'opacity': 0.16, 'from': g3, 'to': gS},
                  ring('X5', gS - 0.3, gF + 0.4, RED, 1.0, True), lane('O1', 'O2', gF - 0.1, gF + 0.8, GOLD), ring('O2', gF, b2, GOLD, 1.0, True)]
            pins = [pin('O3', 'FLASH BEHIND THE WING', a2 + 0.3, W(kr, 'Pass') - 0.1, 'gold'), pin('O1', 'OPEN AHEAD · RIGHT', gR - 0.2, g3 - 0.1, 'gold'),
                    pin('O2', 'KEEPS RUNNING', g3, gS - 0.1, 'gold'), pin('X5', 'LEAVES THE RIM', gS, gF, 'red'), pin('O2', 'FREE', gF + 0.1, b2, 'gold')]
            item('badge', g3, gF - 0.1, text='3 v 2')
        elif pl == 'p2-reversal':
            anc = [(a2, m['catch'] - 0.2), (W(kr, 'Back') - 0.1, m['back']), (W(kr, 'across') + 0.2, m['across'] + 0.3), (W(kr, 'late') + 0.3, m['attack'] + 1.6),
                   (W(kr, 'Three') + 0.1, m['three_two'] - 0.3), (W(kr, 'extra') + 0.3, m['extra'] + 0.2), (W(kr, 'shot') + 0.6, m['shot_in']), (b2, DUR[pl])]
            # V3 (V-BALLFRAME 06:04.9): the reversal to the inbounder left the frame for ~1 s -> 8 % wider, target 0.8 m toward it
            bk = {**push(C['BACK'], 1.08), 'target': [C['BACK']['target'][0], r3(C['BACK']['target'][1] + 0.8), C['BACK']['target'][2]]}
            # ... and the camera no longer runs ahead of the attack dribble (ball still at y 23.5 when FRONT arrived): HALF 2 m
            # back toward it, FRONT once the ball is past the center line (~1.6 s after 'Three')
            hf = {**C['HALF'], 'target': [C['HALF']['target'][0], r3(C['HALF']['target'][1] + 2.0), C['HALF']['target'][2]]}
            cams = [key(a2, bk), key(W(kr, 'late') - 0.3, hf), key(W(kr, 'Three') + 1.6, C['FRONT']), key(b2, C['FRONT'])]
            ov = [cov('X1', 'X2', a2 + 0.2, W(kr, 'Back'), RED), ring('X3', W(kr, 'weak') - 0.2, W(kr, 'Three'), RED, 1.0, True),
                  {'type': 'groupBand', 'ids': ['O2', 'O3', 'O5'], 'color': GOLD, 'w': 1.25, 'opacity': 0.16, 'from': W(kr, 'Three'), 'to': W(kr, 'extra')},
                  ring('O5', W(kr, 'extra'), b2, GOLD, 1.0, True)]
            pins = [pin('O1', 'TRAP LOADING', a2 + 0.2, W(kr, 'Back') - 0.1, 'red'), pin('X3', 'LATE', W(kr, 'weak'), W(kr, 'Three') - 0.1, 'red'),
                    pin('O5', 'OPEN SHOT', W(kr, 'extra') + 0.2, b2, 'gold')]
        else:
            anc = [(a2, m['trap'] - 0.2), (W(kr, 'Pivot') + 0.2, m['trap'] + 0.6), (W(kr, 'middle') + 0.2, m['to_middle'] - 0.1), (W(kr, 'ahead') + 0.2, m['ahead'] + 0.2),
                   (W(kr, 'recovered') + 0.2, m['slow'] + 0.4), (b2, DUR[pl])]
            cams = [key(a2, C['TRAP_L']), key(W(kr, 'middle') - 0.4, C['BACK']), key(W(kr, 'ahead') + 0.3, C['HALF']), key(W(kr, 'recovered'), C['FRONT']), key(b2, C['FRONT'])]
            ov = [ring('O2', a2 + 0.2, W(kr, 'middle'), GOLD, 1.0, True), cov('X1', 'X3', a2 + 0.2, W(kr, 'middle'), RED),
                  ring('O3', W(kr, 'middle') - 0.2, W(kr, 'ahead'), GOLD, 1.0, True)] + [ring(x, W(kr, 'recovered') - 0.2, b2, WHITE, 0.9) for x in DEF]
            pins = [pin('O2', 'PIVOT · BALL HIGH', W(kr, 'Pivot'), W(kr, 'middle') - 0.1, 'gold'), pin('O3', 'MIDDLE FLASH', W(kr, 'middle'), W(kr, 'ahead') - 0.1, 'gold'),
                    pin('O1', 'HALF-COURT OFFENSE', W(kr, 'recovered') + 0.2, b2, 'gold')]
        rp2g = clip(f'11-p{i + 1}-replay', a2, b2, pl, anc, cams, std(a2, b2) + ov + passes(pl, 0, 99, a2, b2, GOLD), pins, maxv=0.75)
        if pl == 'p2-reversal':   # V6: the badge appears when the replay really shows 3 attackers vs 2 defenders ahead of the ball
            item('badge', r3(max(W(kr, 'Three'), rp2g(m['three_two'] + 0.3))), W(kr, 'extra') - 0.1, text='3 v 2')
        if pl == 'p2-reversal':
            # V3 V-BALLFRAME: the slow replay (maxv 0.75) reaches the attack dribble later than the words, so the FRONT key
            # is placed where the REPLAY shows the ball past the center line (play 9.0 s, y 17.5), not on a word
            sh = ed.shots[-1]
            rm = sh['remap']
            loc = next(a_ + (9.0 - p_) / (q_ - p_) * (b_ - a_) for (a_, p_), (b_, q_) in zip(rm, rm[1:]) if p_ <= 9.0 <= q_)
            ks = sorted(sh['camera'], key=lambda k: k['at'])
            ks[2]['at'] = r3(max(ks[1]['at'] + 0.8, min(loc, ks[-1]['at'] - 0.5)))
            ks.insert(2, {**ks[1], 'at': r3(max(ks[1]['at'] + 0.3, ks[2]['at'] - 1.3))})   # hold HALF while the ball is back
            sh['camera'] = ks
        item('badge', a2 + 0.05, min(b2, a2 + 2.2), text='REPLAY · SLOW MOTION')

    # =========================================================================================== CH12 SUMMARY + END
    t0 = r3(S(57) - 0.6)
    cut['ch12'] = t0
    item('chapter', t0, Ee(57) + 0.6, n=12, total=12, title='THE SIX PRINCIPLES')
    cut['c12b'] = r3(S(59) - 0.3)
    t1 = cut['c12b']
    clip('12-summary', t0, t1, 'p1-middle', [(t0, 1.0), (t1, 7.6)], [key(t0, C['SUM']), key(t1, push(C['SUM'], 0.97), 'linear')], std(t0, t1), maxv=0.6)
    item('summary', Ee(57) + 0.3, t1 + 0.3, heading='BREAKING THE DIAMOND', items=[
        {'text': 'STAY COMPOSED', 'at': r3(W(58, 'Stay') - 0.1)}, {'text': 'KEEP YOUR SPACING', 'at': r3(W(58, 'Keep') - 0.1)},
        {'text': 'OCCUPY THE MIDDLE', 'at': r3(W(58, 'Occupy') - 0.1)}, {'text': 'CREATE PASSING ANGLES', 'at': r3(W(58, 'Create') - 0.1)},
        {'text': 'MOVE THE BALL BEFORE THE DEFENSE RECOVERS', 'at': r3(W(58, 'Move') - 0.1)}, {'text': 'EXPLOIT THE NUMBERS', 'at': r3(W(58, 'Exploit') - 0.1)}])
    cut['outro'] = r3(W(59, 'E2A') - 0.4)
    t0, t1 = cut['c12b'], cut['outro']
    clip('12-read', t0, t1, 'p2-reversal', [(t0, 3.0), (t1, 8.0)], [key(t0, C['FULL']), key(t1, push(C['FULL'], 0.97), 'linear')], std(t0, t1), maxv=0.8)
    item('caption', S(59), W(59, 'Read') - 0.1, text="DON'T MEMORIZE A PRESS BREAK", tone='white')
    item('caption', W(59, 'Read'), t1 + 0.1, text='READ THE PRESSURE · DECIDE')   # SYS-7
    clip('13-end', t1, END, 'p2-reversal', [(t1, 8.0), (END, 8.0001)], [key(t1, C['FULL']), key(END, C['FULL'])])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, 13)]
    card_end = {1: Ee(1) + 0.7, 2: Ee(4) + 0.7, 3: Ee(9) + 0.7, 4: Ee(13) + 0.7, 5: Ee(16) + 0.7, 6: Ee(22) + 0.7, 7: Ee(29) + 0.7,
                8: Ee(32) + 0.7, 9: Ee(35) + 0.7, 10: Ee(38) + 0.6, 11: Ee(50) + 0.6, 12: Ee(57) + 0.6}
    for n in range(1, 13):
        item('tag', card_end[n] - 0.3, (chs[n] if n < 12 else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['ch12'], off='OFFENSE 1–5', **{'def': 'DEFENSE D1–D5 · 1-2-1-1 DIAMOND PRESS'})
    item('bug', gN + 0.4, cut['outro'])
    item('progress', gN, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # sanity: the shots tile the timeline
    sh = sorted(ed.shots, key=lambda s: s['at'])
    for a_, b_ in zip(sh, sh[1:]):
        assert abs(a_['at'] + a_['remap'][-1][0] - b_['at']) < 0.01, (a_['id'], b_['id'], a_['at'] + a_['remap'][-1][0], b_['at'])
    ep = {'id': 'e2al-006-breaking-diamond-press', 'title': 'E2A LEARN 006 - Breaking a 1-2-1-1 Diamond Press', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sh, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, 13)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': ed.speeds,
            'cams': {k: C[k] for k in ('FULL', 'BACK', 'RIGHT', 'TRAP', 'HALF', 'FRONT', 'SUM')}}
    return {'episode': ep, 'learn': ed.learn}, meta


def band(ids, fr, to, color=WHITE, op=0.18):
    return {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al006.fit.words.json'))
    ap.add_argument('--voice', default='e2al006/voice.wav')
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters']}, indent=0))
