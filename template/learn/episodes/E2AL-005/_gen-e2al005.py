#!/usr/bin/env python3
"""E2A LEARN 005 - The 1-2-1-1 Diamond Press (E2AL-005). First FULL-COURT E2A Learn masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D on the FIBA full court (play.court 'full', opt-in) + the E2A Learn graphic layer.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words
(e2al005.fit.words.json, from _voice.py and the ONE Nathaniel take). Plays: plays.py (learn/lib/press.py rule set).
Cameras: learn/lib/fullcourt.fc_cam (side camera, yaw 90: the offense inbounds on the LEFT and attacks to the RIGHT).
Reusable edit helpers for full-court lessons (E2AL-006): learn/lib/fcedit.py (clip / overlays / cameras / jobs pins).

  python3 learn/episodes/E2AL-005/_gen-e2al005.py --voice e2al005/voice.wav --out /tmp/e2al5/props.json [--meta M.json]
"""
import argparse, json, os, sys


D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(D), '..', 'tools'))
import v3map as _v3  # noqa: E402
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fullcourt import fc_cam  # noqa: E402
from fcedit import (Edit, GOLD, WHITE, RED, r3, norm, key, push, markers, ring, route, line, dash, space, ftext, cov, pin, deny,
                    lane, trap_area, CAMS, cam_of, job_pins)  # noqa: E402

IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al5-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
CHAPTERS = ['Understanding the press', 'Individual responsibilities', 'Forcing the first pass', 'The first trap',
            'Trapping areas', 'Rotations', 'When the press is broken', 'Common mistakes', 'When to use it',
            'Game possessions and summary']
C = CAMS
DELAY_CAM = fc_cam((-0.8, 7.6, 16.4, 28.9), safe=(0.03, 0.03, 0.12, 0.25))   # V5 delayed trap: right half of the backcourt, caption-safe bottom
PRICE_CAM = fc_cam((-7.6, 7.6, -0.3, 21.0), safe=(0.36, 0.03, 0.12, 0.09), fov=42)  # V4 09-price follow camera (frontcourt, left panel clear; wider lens, fog > 38 m)
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']


def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    L = _v3.old_index(L, json.load(open(os.path.join(D, 'script.json'))))   # V3: keyed by V2 line index ('k+n' = inserted)
    S = lambda k: L[k][0]['start']
    Ee = lambda k: L[k][-1]['end']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in L[k]])
        return hits[n]

    END = r3(words[-1]['end'] + 4.0)
    ed = Edit(PL)
    clip, item = ed.clip, ed.item
    std = lambda play, fr, to, **kw: markers(fr, to) + ed.passes(play, fr=fr, to=to, **kw)
    cut = {}
    PREV = {16: 'd2'} if 'd2' in L else {}         # V5 delayed trap: chapter 5 follows the two named lines d1 / d2
    ch_at = lambda k: r3(Ee(PREV.get(k, k - 1)) + 0.35)          # chapter card starts in the pause before line k
    # V5 (owner Errors 07-09): every chapter has a spoken intro ("Chapter N. Title.", inserted line '<k-1>+1'); the card
    # comes in during the pause before it, carries the spoken title and leaves 0.5 s after it (content starts under the fade)
    intro = lambda k: f'{k - 1}+1' if f'{k - 1}+1' in L else None
    card = lambda n, k, title, sub=None: item('chapter', ch_at(k), (Ee(intro(k)) + 0.5) if intro(k) else S(k) + 0.55, n=n, total=10,
                                              title=title.upper(), **({'sub': sub} if sub else {}))

    # =========================================================================================== 00 INTRO (line 0)
    cut['ch1'] = ch_at(1)
    t0, t1 = 0.0, cut['ch1']
    g1 = W(0, 'One')
    clip('00-intro', t0, t1, 'trap1', [(t0, 0.0), (g1 - 0.2, 0.0), (t1 - 0.2, 4.6)],
         [key(0, C['INTRO']), key(g1 - 0.3, C['FULL']), key(t1, push(C['FULL'], 0.97), 'linear')],
         markers(g1 - 0.4, t1) + [line([(-7.5, 14.0), (7.5, 14.0)], W(0, 'half') - 0.2, t1, GOLD)])
    item('intro', 0, g1 - 0.1, kicker='E2A LEARN  ·  DEFENSE  ·  PRESS DEFENSE', title=['THE 1-2-1-1', 'DIAMOND PRESS'],
         sub='A full-court coaching masterclass: alignment, traps, rotations and recovery.', code='E2AL-005')
    item('caption', g1 + 0.05, t1, text='TAKE TIME AND SPACE', sub='from the inbound to half court')

    # =========================================================================================== CH1 (lines 1-3)
    card(1, 1, CHAPTERS[0], 'Formation · objectives · not only steals')
    t0 = cut['ch1']
    t1 = r3(S(2) - 0.15)
    dia = W(1, 'diamond')
    pins = [pin('X1', 'D1', W(1, 'D', 0), t1, 'gold'), pin('X2', 'D2', W(1, 'D', 1), t1, 'gold'), pin('X3', 'D3', W(1, 'D', 2) - 0.2, t1, 'gold'),
            pin('X4', 'D4', W(1, 'D', 3), t1, 'gold'), pin('X5', 'D5', W(1, 'D', 4), t1, 'gold')]
    clip('01-diamond', t0, t1, 'trap1', [(t0, 0.0), (t1, 0.0001)], [key(t0, C['FULL']), key(t1, push(C['FULL'], 0.96), 'linear')],
         markers(t0, t1) + [cov('X1', 'X2', dia, t1, GOLD), cov('X2', 'X4', dia + 0.15, t1, GOLD), cov('X4', 'X3', dia + 0.3, t1, GOLD),
                            cov('X3', 'X1', dia + 0.45, t1, GOLD), cov('X4', 'X5', dia + 0.6, t1, WHITE),
                            ring('X1', W(1, 'D', 0), W(1, 'D', 1) - 0.1, GOLD, 1.0, True), ring('X4', W(1, 'D', 3), W(1, 'D', 4) - 0.1, GOLD, 1.0, True),
                            ring('X5', W(1, 'D', 4), t1, GOLD, 1.0, True)], pins)
    item('caption', dia - 0.1, t1, text='1 · 2 · 1 · 1  THE DIAMOND', sub='after a made basket')
    # line 2: objectives
    t0, t1 = t1, r3(S(3) - 0.15)
    clip('01-goals', t0, t1, 'trap1', [(t0, 0.0), (W(2, 'sideline') + 0.3, 1.9), (W(2, 'lanes'), 3.0), (t1, 5.0)],
         [key(t0, C['BACK_R']), key(t1, C['BACK_R'])],
         std('trap1', t0, t1) + [trap_area('corner_r', W(2, 'trap') - 0.1, t1),
                                 lane('O1', 'O3', W(2, 'lanes'), t1, RED), lane('O1', 'O2', W(2, 'lanes') + 0.15, t1, RED)])
    item('point', S(2) - 0.1, t1 + 0.1, heading='The goals', items=[
        {'text': 'Force the ball to the sideline', 'at': r3(W(2, 'force'))}, {'text': 'Trap it', 'at': r3(W(2, 'trap'))},
        {'text': 'Close passing lanes', 'at': r3(W(2, 'close'))}, {'text': 'Force hard decisions', 'at': r3(W(2, 'force', 1))},
        {'text': 'Break the rhythm', 'at': r3(W(2, 'break'))}, {'text': 'Create turnovers', 'at': r3(W(2, 'create'))}])
    # line 3: not only steals
    t0, t1 = t1, r3(ch_at(4))
    cut['ch2'] = t1
    clip('01-time', t0, t1, 'sideline', [(t0, 2.6), (t1, 2.6 + (t1 - t0) * 0.62)], [key(t0, C['FULL']), key(t1, push(C['FULL'], 0.97), 'linear')],
         std('sideline', t0, t1) + [line([(-7.5, 14.0), (7.5, 14.0)], W(3, 'Every') - 0.1, t1, GOLD)])
    item('caption', S(3) - 0.1, W(3, 'Every') - 0.1, text='NOT ONLY ABOUT STEALS', tone='white')
    item('caption', W(3, 'Every'), t1, text='EVERY SECOND IN THE BACKCOURT COUNTS', sub='FIBA: 8 seconds to cross half court')

    # =========================================================================================== CH2 (lines 4-8)
    card(2, 4, CHAPTERS[1], 'Five players · one rotation system')
    ROLE = [(4, 'X1', 'D1', 'Inbound defender', 'trap1', 0.0, 3.0, 'BACK_R'),
            (5, 'X2', 'D2 · D3', 'The wings', 'trap1', 0.2, 4.2, 'BACK_R'),
            (6, 'X4', 'D4', 'Middle interceptor', 'trap1', 0.6, 4.6, 'BACK_R'),
            (7, 'X5', 'D5', 'The safety', 'sideline', 2.4, 6.6, 'FULL')]
    for i, (k, x, nm, sub, play, p0, p1, cm) in enumerate(ROLE):
        a = cut['ch2'] if i == 0 else r3(S(k) - 0.15)
        b = r3(S(k + 1) - 0.15)
        ov = std(play, a, b)
        sc = []
        if k == 4:
            ov += [ring('X1', S(k), b, GOLD, 1.0, True), deny('X1', (1.6, 24.0), W(k, 'middle') - 0.1, b), space(4.9, 25.6, W(k, 'corner') - 0.1, b, 1.4, 1.2)]
            sc += [pin('X1', 'PRESSURE · NO MIDDLE', W(k, 'Pressure'), W(k, 'first') - 0.1, 'gold'), pin('X1', 'FIRST TRAPPER', W(k, 'first'), b, 'gold')]
        if k == 5:
            ov += [ring('X2', S(k), b, GOLD, 1.0, True), ring('X3', S(k), b, GOLD, 1.0, True), space(5.3, 25.2, W(k, 'wide') - 0.2, b, 1.4, 1.2),
                   space(0.4, 22.0, W(k, 'middle') - 0.2, b, 1.6, 1.2, color=RED)]
            sc += [pin('X2', 'D2', S(k), b, 'gold'), pin('X3', 'D3', S(k), b, 'gold')]
        if k == 6:
            ov += [ring('X4', S(k), b, GOLD, 1.0, True), space(0.3, 19.8, S(k) + 0.6, b, 2.4, 1.6)]
            sc += [pin('X4', 'PROTECT THE MIDDLE', W(k, 'Protect'), W(k, 'Read') - 0.1, 'gold'), pin('X4', 'READ THE PASSER', W(k, 'Read'), b, 'gold')]
        if k == 7:
            ov += [ring('X5', S(k), b, GOLD, 1.0, True), {'type': 'glow', 'hoop': True, 'at': [0.0, 1.575], 'r': 2.2, 'color': GOLD, 'from': W(k, 'baskets') - 0.2, 'to': b}]
            sc += [pin('X5', 'DEEPEST DEFENDER', W(k, 'Stay'), b, 'gold')]
        clip(f'02-{nm[:2].lower()}', a, b, play, [(a, p0), (b, p1)], [key(a, C[cm]), key(b, C[cm])], ov, sc)
        item('name', S(k) - 0.15, b - 0.1, text=nm, sub=sub, kicker='ROLE')
    a, b = r3(S(8) - 0.15), r3(ch_at(9))
    cut['ch3'] = b
    clip('02-rules', a, b, 'trap1', [(a, 2.4), (b, 2.4 + (b - a) * 0.5)], [key(a, C['FULL']), key(b, C['FULL'])],
         std('trap1', a, b), [pin(x, f'D{x[1]}', a, b, 'white', 22) for x in DEF])
    item('caption', S(8), b, text='ROLES VARY BETWEEN SYSTEMS', sub='one set of rules for all five', tone='white')

    # =========================================================================================== CH3 (lines 9-12)
    card(3, 9, CHAPTERS[2], 'Sideline open · middle closed')
    a, b = cut['ch3'], r3(S(10) - 0.15)
    clip('03-align', a, b, 'deny-good', [(a, 0.0), (S(9) + 0.2, 0.0), (b, 0.3)], [key(a, C['BACK']), key(b, C['BACK'])],
         markers(a, b) + [deny('X1', (1.8, 24.6), W(9, 'shades') - 0.1, b), ring('X2', W(9, 'wings'), b, GOLD, 0.9), ring('X3', W(9, 'wings'), b, GOLD, 0.9),
                          space(0.3, 20.0, W(9, 'D', 1) - 0.1, b, 2.2, 1.4)],
         [pin('X1', 'SHADES THE MIDDLE', W(9, 'shades'), W(9, 'wings') - 0.1, 'gold'), pin('X2', 'INSIDE SHOULDER', W(9, 'wings'), b, 'gold'),
          pin('X4', 'MIDDLE LANE', W(9, 'D', 1), b, 'gold')])
    a, b = b, r3(S(11) - 0.15)
    clip('03-deny', a, b, 'deny-good', [(a, 0.3), (W(10, 'beats'), 1.3), (b, 3.0)], [key(a, C['BACK']), key(b, C['BACK'])],
         std('deny-good', a, b) + [space(5.3, 25.2, S(10), b, 1.4, 1.2), ftext('OPEN', 5.3, 25.2, S(10) + 0.2, b, 1.0, GOLD),
                                   space(1.2, 22.4, W(10, 'middle') - 0.1, b, 1.5, 1.2, color=RED), ftext('CLOSED', 1.2, 22.4, W(10, 'middle'), b, 1.0, RED),
                                   ring('X2', W(10, 'wing') - 0.1, b, GOLD, 1.0, True)])
    item('caption', S(10), b, text='SIDELINE OPEN · MIDDLE CLOSED')
    a, b = b, r3(S(12) - 0.15)
    clip('03-wrong', a, b, 'deny-bad', [(a, 0.2), (W(11, 'catches'), 1.6), (b, 4.9)], [key(a, C['BACK']), key(b, C['BACK'])],
         std('deny-bad', a, b, color=GOLD) + [ring('X2', W(11, 'wing'), b, RED, 1.0), space(1.0, 22.2, W(11, 'middle') - 0.1, b, 1.5, 1.2, color=RED)],
         [pin('X2', 'PLAYS BEHIND', W(11, 'wing'), W(11, 'receiver') - 0.1, 'red'), pin('O1', 'CATCH IN THE MIDDLE', W(11, 'middle'), r3(W(11, 'catches') + (2.6 - 1.6) / (4.9 - 1.6) * (b - W(11, 'catches'))), 'red')])   # V7 (owner 1:50): on the receiver who really has the ball, until he passes it on (play 2.6 s)
    item('badge', S(11), b, text='INCORRECT', tone='red')
    item('caption', S(11), b, text='CATCH IN THE MIDDLE', sub='the press is in trouble: sprint back below the ball', tone='red')
    a, b = b, ch_at(13)
    cut['ch4'] = b
    clip('03-why', a, b, 'trap1', [(a, 1.6), (b, 3.4)], [key(a, C['FULL']), key(b, C['FULL'])],
         std('trap1', a, b) + [space(-3.8, 21.0, W(12, 'half') - 0.1, b, 6.6, 3.4, color=WHITE), line([(7.6, 14.2), (7.6, 28.0)], S(12), b, GOLD)])
    item('caption', S(12), b, text='ON THE SIDELINE, HALF THE COURT DISAPPEARS', sub='that is why the middle comes first')

    # =========================================================================================== CH4 (lines 13-15)
    card(4, 13, CHAPTERS[3], 'Timing · angles · footwork')
    a, b = cut['ch4'], r3(S(14) - 0.15)
    clip('04-arrive', a, b, 'trap1', [(a, 0.3), (W(13, 'corner'), 1.2), (W(13, 'arrive'), 1.8), (b, 2.5)], [key(a, C['CORNER']), key(b, C['CORNER'])],
         std('trap1', a, b) + [ring('X1', W(13, 'D'), b, GOLD, 1.0), ring('X2', W(13, 'D'), b, GOLD, 1.0),
                               deny('X2', (6.2, 21.0), W(13, 'sideline') - 0.2, b), deny('X1', (2.4, 24.0), W(13, 'middle') - 0.2, b)],
         [pin('X2', 'CUTS OFF THE SIDELINE', W(13, 'sideline') - 0.2, b, 'gold'), pin('X1', 'TAKES AWAY THE MIDDLE', W(13, 'middle') - 0.2, b, 'gold')])
    item('caption', W(13, 'D'), b, text='ARRIVE WITH THE CATCH')
    a, b = b, r3(S(15) - 0.15)
    fz = W(14, 'Short') + 0.6
    clip('04-feet', a, b, 'trap1', [(a, 2.5), (fz, 2.9), (b, 2.9001)], [key(a, C['CORNER_L']), key(b, push(C['CORNER_L'], 0.96), 'linear')],
         markers(a, b) + [ring('X1', a, b, GOLD, 1.0), ring('X2', a, b, GOLD, 1.0), cov('X1', 'X2', W(14, 'knees') - 0.1, b, GOLD),
                          line([(7.55, 22.0), (7.55, 28.0)], W(14, 'sideline') - 0.1, b, GOLD)],
         [{'type': 'freeze', 'label': 'FREEZE', 'from': fz, 'to': b}])
    item('point', S(14) - 0.1, b + 0.1, side='left', heading='The trap', items=[
        {'text': 'Short steps, low hips', 'at': r3(W(14, 'Short'))}, {'text': 'Knees together: no split', 'at': r3(W(14, 'knees'))},
        {'text': 'Hands up, mirror the ball', 'at': r3(W(14, 'Hands'))}, {'text': 'Use the sideline', 'at': r3(W(14, 'use'))},
        {'text': 'No reaching: legal contact only', 'at': r3(W(14, 'No')), 'tone': 'red'}])
    a, b = b, (r3(S('d1') - 0.15) if 'd1' in L else ch_at(16))
    cut['ch5'] = ch_at(16)
    clip('04-three', a, b, 'trap1', [(a, 2.9), (b, 5.0)], [key(a, C['FULL']), key(b, C['FULL'])],
         std('trap1', a, b) + [ring('X4', W(15, 'D', 0), b, GOLD, 1.0, True), ring('X3', W(15, 'D', 1), b, GOLD, 1.0, True), ring('X5', W(15, 'D', 2), b, GOLD, 1.0, True),
                               # V5 (owner reference reel 16 Dec, "steal the panic pass"): the two escape passes out of the trap,
                               # red, each ending on the attacker D4 / D3 now deny from ~1 m (Error 01)
                               {'type': 'passLane', 'src': 'O1', 'dst': 'O3', 'color': RED, 'from': W(15, 'D', 0), 'to': b},
                               {'type': 'passLane', 'src': 'O1', 'dst': 'O2', 'color': RED, 'from': W(15, 'D', 1), 'to': b}],
         [pin('X4', 'UP THE LINE · LANE CLOSED', W(15, 'D', 0), b, 'gold'), pin('X3', 'MIDDLE · READS THE PASSER', W(15, 'D', 1), b, 'gold'), pin('X5', 'DEEP', W(15, 'D', 2), b, 'gold'),
          pin('X1', 'D1', W(15, 'D', 0), b, 'white', 22), pin('X2', 'D2', W(15, 'D', 0), b, 'white', 22)])
    item('caption', S(15), b, text='THE OTHER THREE NEVER STAND STILL')
    if 'd1' in L:
        # V5 (owner choice 16 Dec, from the reference reel): OPTION 2, THE DELAYED TRAP (play e2al5-delay)
        a, b = b, cut['ch5']
        m = M['delay']
        wc, wb, wd = W('d1', 'catch.'), W('d1', 'back,'), W('d1', 'D', 1)
        wdie, wsnap, wdead, wnext = W('d2', 'dies,'), W('d2', 'snaps'), W('d2', 'dead'), W('d2', 'D', 1)
        clip('04-delay', a, b, 'delay',
             [(a, 0.6), (wc - 0.3, m['inbound_c'] - 0.05), (wb, m['dribble']), (wd + 0.2, m['dribble'] + 0.15),
              (Ee('d1') + 0.2, m['dead'] - 0.75), (wdie, m['dead'] - 0.2), (wsnap + 0.2, m['snap'] + 0.15),
              (wdead, m['trap']), (b, m['trap'] + 1.6)],
             [key(a, DELAY_CAM), key(b, push(DELAY_CAM, 0.96), 'linear')],
             markers(a, b) + [
                 ring('X1', W('d1', 'one') - 0.1, b, GOLD, 1.0, True),
                 deny('X1', (-1.5, 25.7), wb - 0.2, wsnap - 0.1),
                 ring('X2', wd - 0.1, b, GOLD, 1.0, True),
                 route('X1', m['snap'], m['trap'], wsnap - 0.3, b, GOLD),
                 trap_area('sideline_r', wdead - 0.1, b),
                 ring('X3', wnext - 0.2, b, GOLD, 0.95), ring('X4', wnext - 0.2, b, GOLD, 0.95),
                 {'type': 'passLane', 'src': 'O1', 'dst': 'O3', 'color': RED, 'from': wnext - 0.1, 'to': b},
                 {'type': 'passLane', 'src': 'O1', 'dst': 'O2', 'color': RED, 'from': wnext + 0.1, 'to': b}],
             [pin('X1', 'DENIES THE PASS BACK', wb - 0.2, wsnap - 0.35, 'gold'),
              pin('X2', 'BALL IN FRONT · UP THE LINE', wd - 0.1, wdie - 0.1, 'gold'),
              pin('O1', 'DEAD DRIBBLE', wdie - 0.05, wsnap - 0.35, 'white'),
              pin('X1', 'SNAP THE TRAP', wsnap - 0.3, wnext - 0.2, 'gold'),
              pin('X4', 'NEXT PASS: DENIED', wnext - 0.1, b, 'gold'), pin('X3', 'NEXT PASS: DENIED', wnext + 0.1, b, 'gold')])
        item('caption', S('d1'), b, text='OPTION 2 · THE DELAYED TRAP', sub='deny the pass back · contain · snap on the dead dribble')

    # =========================================================================================== CH5 (lines 16-18)
    card(5, 16, CHAPTERS[4], 'Where the court gets small')
    a, b = cut['ch5'], r3(S(17) - 0.15)
    clip('05-areas', a, b, 'trap1', [(a, 0.0), (b, 0.0001)], [key(a, C['FULL']), key(b, C['FULL'])],
         markers(a, b) + [trap_area(n, W(16, w) - 0.1, b) for n, w in (('corner_r', 'corners'), ('corner_l', 'corners'), ('sideline_r', 'sideline'),
                                                                        ('sideline_l', 'sideline'), ('half_r', 'half'), ('half_l', 'half'), ('fc_r', 'frontcourt'), ('fc_l', 'frontcourt'))]
         + [ftext('CORNER', 5.6, 25.8, W(16, 'corners'), b, 1.0, GOLD), ftext('SIDELINE', 6.0, 20.0, W(16, 'sideline'), b, 1.0, GOLD),
            ftext('HALF COURT', 6.0, 16.4, W(16, 'half'), b, 0.8, GOLD), ftext('CROSSED', 6.0, 11.6, W(16, 'frontcourt'), b, 0.8, GOLD)])
    item('caption', S(16), b, text='TRAP WHERE THE COURT GETS SMALL')
    a, b = b, r3(S(18) - 0.15)
    clip('05-fiba', a, b, 'sideline', [(a, 4.2), (W(17, 'controls'), 4.9), (b, 6.9)], [key(a, C['HALF']), key(b, C['HALF'])],
         std('sideline', a, b) + [line([(-7.5, 14.0), (7.5, 14.0)], W(17, 'half-court') - 0.1, b, RED), ring('X2', W(17, 'defender') - 0.3, b, GOLD, 1.0),
                                  ring('X4', W(17, 'defender') - 0.3, b, GOLD, 1.0), ftext('BACKCOURT RULE', 3.4, 14.9, W(17, 'back') - 0.1, b, 1.0, RED)])
    item('caption', S(17), W(17, 'half-court') - 0.1, text='FIBA RULES · ART. 30', sub='from the frontcourt, the offense cannot send it back and touch it first')
    item('caption', W(17, 'half-court'), b, text='THE HALF-COURT LINE BECOMES A DEFENDER')
    a, b = b, ch_at(19)
    cut['ch6'] = b
    clip('05-read', a, b, 'middle', [(a, 2.6), (b, 2.6 + (b - a) * 0.5)], [key(a, C['BACK_R']), key(b, C['BACK_R'])], std('middle', a, b))
    item('point', S(18) - 0.1, b + 0.1, heading='Not an order to trap', items=[
        {'text': 'Read the ball', 'at': r3(W(18, 'ball'))}, {'text': 'The spacing', 'at': r3(W(18, 'spacing'))},
        {'text': 'Your support', 'at': r3(W(18, 'support'))}, {'text': 'The passes', 'at': r3(W(18, 'passes'))},
        {'text': 'Easy basket at risk? Contain', 'at': r3(W(18, 'contain') - 0.6), 'tone': 'red'}])

    # =========================================================================================== CH6 (lines 19-24)
    card(6, 19, CHAPTERS[5], 'Five situations · five questions')
    a, b = cut['ch6'], r3(S(20) - 0.15)
    Q = ['Who pressures the ball?', 'Who protects the middle?', 'Who takes the nearest pass?', 'Who protects the basket?', 'Who recovers?']
    QW = [('pressures', 0), ('protects', 0), ('takes', 0), ('protects', 1), ('recovers', 0)]
    clip('06-q', a, b, 'trap1', [(a, 2.9), (b, 2.9001)], [key(a, C['BACK_L']), key(b, C['BACK_L'])], markers(a, b))
    item('point', S(19) - 0.1, b + 0.1, side='left', heading='Every situation', items=[{'text': q, 'at': r3(W(19, w, n))} for q, (w, n) in zip(Q, QW)])
    SIT = [(20, 'back', 'BACK', -1, 'back', 'flip', 'Pass back to the inbounder', 'BACK', 2.5, 7.4),
           (21, 'sideline', 'SIDE', 1, 'side', 'trap2', 'Pass up the sideline', 'HALF', 2.6, 7.2),
           (22, 'middle', 'MIDDLE', 1, 'middle', 'middle_c', 'Pass to the middle', 'BACK', 2.6, 6.6),
           (23, 'skip', 'SKIP', 1, 'skip', 'skip_c', 'Skip pass', 'BACK', 2.6, 6.8),
           (24, 'long', 'LONG', 1, 'long', 'long_c', 'Long pass', 'FULL', 2.4, 7.8)]
    for i, (k, play, state, side, m0, m1, head, cm, p0, p1) in enumerate(SIT):
        a = b
        b = r3(S(k + 1) - 0.15) if k < 24 else ch_at(25)
        m = M[play]
        g_pass = S(k) + 0.9
        g_fz = r3(b - 1.6)                                       # freeze on the settled rotation, annotated
        pf = min(p1, DUR[play] - 0.05)
        cams = [key(a, C[cm]), key(b, push(C[cm], 0.97), 'linear')]
        if k == 21:      # V4 (audit V-BALLFRAME): open on the corner trap (ball + inbounder in shot), follow the lob up the line
            cams = [key(a, C['BACK']), key(g_pass + 0.25, C['BACK']), key(g_pass + 2.0, C[cm]), key(b, push(C[cm], 0.97), 'linear')]
        if k == 22:
            # V5 (owner Errors 02 / 03): the responsibilities in ORDER, each shown when the narrator says it.
            # 1 D3 (closest) jumps the catch and stops the ball - 2 D4 recovers to the middle and takes over -
            # 3 only then D3 goes back to his side - trappers sprint back below the ball - D5 basket
            pf = DUR[play] - 0.05
            wj, wr, wo, wt = W(22, 'jumps'), W(22, 'recovers'), W(22, 'Only'), W(22, 'trappers')
            anchors = [(a, 2.4), (W(22, 'pass'), m['middle']), (wj, m['middle_c']), (wr, m['middle_c'] + 0.35), (wo, m['d3_back']),
                       (W(22, 'side.') + 0.4, m['d4_ball']), (g_fz, pf), (b, pf + 0.0001)]
            ov = std(play, a, b) + [
                ring('X3', wj - 0.2, wr - 0.1, GOLD, 1.0, True), route('X3', m['middle'], m['middle_c'] + 0.3, wj - 0.3, wo, GOLD),
                ring('X4', wr - 0.1, b, GOLD, 1.0, True), route('X4', m['middle'] + 0.2, m['d4_ball'], wr - 0.2, b, GOLD),
                route('X3', m['d3_back'], m['d4_ball'] + 0.6, wo - 0.1, b, WHITE, True),
                ring('X5', W(22, 'protects') - 0.1, b, GOLD, 0.95), ring('X1', wt - 0.1, b, WHITE, 0.95), ring('X2', wt - 0.1, b, WHITE, 0.95)]
            sc = [pin('X3', '1 · JUMPS THE CATCH', wj - 0.2, wr - 0.1, 'gold'), pin('X4', '2 · RECOVERS · TAKES THE BALL', wr - 0.1, b, 'gold'),
                  pin('X3', '3 · BACK TO HIS SIDE', wo - 0.1, b, 'white'), pin('X1', 'SPRINT BACK', wt, b, 'white', 22),
                  pin('X2', 'SPRINT BACK', wt, b, 'white', 22), pin('X5', 'BASKET', W(22, 'protects') - 0.1, b, 'white', 22)]
            clip(f'06-s{i + 1}', a, b, play, anchors, cams, ov,
                 sc + [{'type': 'freeze', 'label': f'SITUATION {i + 1}', 'tone': 'navy', 'labelTop': 128, 'from': g_fz, 'to': b}])
        elif k == 20:
            # V7 (owner, rotation 1) + V8 (29 Dec): the BACK rule on the ball back up top (D1 on the ball, D2 / D3 open and low
            # in the gaps, D4 on the lane up the line to #23), then the flip frozen with its CORNER jobs (trap D1 + D3)
            g_of = lambda pt: r3(g_pass + (pt - m[m0]) / (pf - m[m0]) * (g_fz - g_pass))
            gb0, gb1 = g_of(m['back_c'] + 0.25), g_of(m['flip'] + 0.2)
            sc = [pin('X1', 'BALL', gb0, gb1, 'gold'), pin('X2', 'GAP · NEXT PASS', gb0, gb1, 'white', 22),
                  pin('X3', 'GAP · NEXT PASS', gb0, gb1, 'white', 22), pin('X4', 'LANE TO #23', gb0, gb1, 'white', 22)]
            clip(f'06-s{i + 1}', a, b, play, [(a, p0), (g_pass, m[m0]), (g_fz, pf), (b, pf + 0.0001)], cams,
                 std(play, a, b) + [ring('X1', gb0, gb1, GOLD, 1.0, True)] + [ring(x, g_fz - 1.2, b, GOLD, 0.95) for x in DEF],
                 sc + job_pins('CORNER', -1, g_fz - 1.2, b) + [{'type': 'freeze', 'label': f'SITUATION {i + 1}', 'tone': 'navy', 'labelTop': 128, 'from': g_fz, 'to': b}])
        else:
            clip(f'06-s{i + 1}', a, b, play, [(a, p0), (g_pass, m[m0]), (g_fz, pf), (b, pf + 0.0001)], cams,
                 std(play, a, b) + [ring(x, g_fz - 1.2, b, GOLD, 0.95) for x in DEF],
                 job_pins(state, side if state == 'BACK' else 1, g_fz - 1.2, b) + [{'type': 'freeze', 'label': f'SITUATION {i + 1}', 'tone': 'navy', 'labelTop': 128, 'from': g_fz, 'to': b}])  # V4 S-CONTRAST
        item('badge', a + 0.05, b, text=f'SITUATION {i + 1} / 5')
        if k == 21:      # V3 (audit 005-03): the second trap needs conditions; otherwise contain and drop back
            item('caption', S(k), W(21, 'If') - 0.1, text=head.upper(), sub='second trap: angle + middle covered')  # V4 S-READ (was 9 words)
            item('caption', W(21, 'If'), b, text='NO ANGLE? CONTAIN', sub='D four contains · the press drops back', tone='white')
        elif k == 22:   # V5: the new rotation, in order
            item('caption', S(k), b, text=head.upper(), sub='D3 jumps · D4 recovers and takes over · D3 back')
        else:
            item('caption', S(k), b, text=head.upper(), sub='ball · middle · nearest pass · basket · recovery')
    cut['ch7'] = b

    # =========================================================================================== CH7 (lines 25-28)
    card(7, 25, CHAPTERS[6], 'Sprint back · basket first')
    a, b = cut['ch7'], r3(S(26) - 0.15)
    mb = M['broken-good']
    B_END = mb['beat_c'] + 0.4                     # V7: the sprint back starts in the next clip (D4 first)
    clip('07-beat', a, b, 'broken-good', [(a, 1.2), (W(25, 'past'), mb['beat_c']), (b, B_END)], [key(a, C['FULL']), key(b, C['FULL'])],
         std('broken-good', a, b) + [line([(-7.5, 14.0), (7.5, 14.0)], W(25, 'over') - 0.3, b, RED)])
    item('caption', W(25, 'If'), W(25, 'Once') - 0.1, text='STOPPED OR GOING BACK?', sub='keep pressing', tone='white')
    item('caption', W(25, 'Once'), b, text='PAST THE TRAP AND MOVING FORWARD', sub='the press is over', tone='red')
    a, b = b, r3(S(27) - 0.15)
    # V7 (owner items 6 + 8): D4, the closest presser, is the FIRST back and stops the ball; D5 already owns the basket
    g4 = r3(a + (mb['d4_stop'] - B_END) / (mb['kick'] - B_END) * (b - a))
    clip('07-back', a, b, 'broken-good', [(a, B_END), (b, mb['kick'])], [key(a, C['FULL']), key(b, C['FRONT_L'])],
         std('broken-good', a, b) + [{'type': 'glow', 'hoop': True, 'at': [0.0, 1.575], 'r': 2.2, 'color': GOLD, 'from': W(26, 'Basket') - 0.2, 'to': b},
                                     ring('X4', a + 0.3, b, GOLD, 1.0, True), ring('X5', W(26, 'Basket') - 0.2, b, GOLD, 0.95)],
         [pin('X4', 'FIRST BACK', a + 0.3, g4, 'gold'), pin('X4', 'STOPS THE BALL', g4, b, 'gold'), pin('X5', 'BASKET', W(26, 'Basket') - 0.2, b, 'white', 22),
          pin('X2', 'SPRINT BACK', W(26, 'Talk') - 0.2, b, 'white', 22)])   # one pin (three overlapped the panel: text overload)
    item('point', S(26) - 0.1, b + 0.1, side='left', heading='Sprint back', items=[
        {'text': '1 · The basket', 'at': r3(W(26, 'Basket'))}, {'text': '2 · The ball', 'at': r3(W(26, 'ball'))},
        {'text': '3 · The most dangerous player', 'at': r3(W(26, 'dangerous') - 0.3)}, {'text': 'Talk · match up · recover', 'at': r3(W(26, 'Talk')), 'tone': 'white'}])
    a, b = b, r3(S(28) - 0.15)
    # V7: the 3 v 2 from D4's stop to the team matched up: D5 shows on the kick and goes back when D2 arrives
    p3a = mb['d4_stop'] - 0.4
    g_of7 = lambda pt: r3(a + (pt - p3a) / (DUR['broken-good'] - p3a) * (b - a))
    clip('07-3v2', a, b, 'broken-good', [(a, p3a), (b, DUR['broken-good'])], [key(a, C['FRONT']), key(b, C['FRONT'])],
         std('broken-good', a, b) + [ring('X5', W(27, 'D', 0), b, GOLD, 1.0, True), ring('X4', W(27, 'D', 1), b, GOLD, 1.0, True)],
         [pin('X5', 'BASKET', W(27, 'D', 0), W(27, 'D', 1) - 0.1, 'gold'), pin('X4', 'STOPS THE BALL', W(27, 'D', 1), g_of7(mb['kick']), 'gold'),
          pin('X5', 'TAKES THE PASS', g_of7(mb['kick_c']), g_of7(mb['x2_in']), 'gold'), pin('X2', 'HELP ARRIVES', g_of7(mb['x2_in']) - 0.3, b, 'white', 22)], maxv=0.8)
    item('caption', S(27), b, text='3 v 2: STOP THE BALL · PROTECT THE BASKET', sub='delay until help arrives')
    a, b = b, ch_at(29)
    cut['ch8'] = b
    mx = M['broken-bad']
    clip('07-wrong', a, b, 'broken-bad', [(a, mx['beat_c']), (b, mx['layup_in'] + 0.4)], [key(a, C['FULL']), key(b, C['FRONT'])],
         std('broken-bad', a, b, color=GOLD) + [ring('X1', S(28), b, RED, 1.0), ring('X2', S(28), b, RED, 1.0)],
         [pin('X1', 'CHASING', W(28, 'chasing'), b, 'red'), pin('X2', 'CHASING', W(28, 'chasing'), b, 'red')])
    item('badge', S(28), b, text='INCORRECT', tone='red')
    item('caption', S(28), b, text='NOBODY IS HOME', tone='red')

    # =========================================================================================== CH8 (lines 29-39)
    card(8, 29, CHAPTERS[7], 'Incorrect → correct')
    MI = [  # line, bad play, bad end, mistake, good play, good end, fix, rings, camera
        (29, 'deny-bad', 3.7, 'A CATCH IN THE MIDDLE', 'deny-good', 3.5, 'DENY THE MIDDLE, GIVE THE SIDELINE', ['X2'], 'BACK'),
        (30, 'early-bad', 3.9, 'TRAPPING TOO EARLY', 'trap1', 2.9, 'ARRIVE WITH THE BALL', ['X1'], 'BACK'),
        (31, 'nosupport-bad', 6.4, 'TRAP WITHOUT SUPPORT', 'trap1', 3.8, 'TRAP ONLY WITH THE MIDDLE COVERED', ['X3', 'X4'], 'BACK'),
        (32, 'angle-bad', 5.1, 'BAD ANGLES', 'trap1', 3.0, 'CUT OFF THE SIDELINE AND THE MIDDLE', ['X2'], 'CORNER'),
        (33, 'split-bad', 4.9, 'A GAP IN THE TRAP', 'trap1', 3.2, 'KNEE TO KNEE', ['X1', 'X2'], 'CORNER'),
        (34, 'emptymid-bad', 5.4, 'AN EMPTY MIDDLE', 'trap1', 4.0, 'SOMEONE ALWAYS OWNS IT', ['X3'], 'BACK'),
        (35, 'gamble-bad', 6.8, 'GAMBLING FOR STEALS', 'pos1', 4.8, 'ONLY WHAT YOU CAN REACH', ['X4'], 'BACK'),
        (36, 'safety-bad', 9.8, 'A SAFETY TOO HIGH', 'long', 6.4, 'DEEPER THAN THE DEEPEST ATTACKER', ['X5'], 'FULL'),
        (37, 'silent-bad', 7.45, 'SILENT ROTATIONS', 'skip', 6.2, 'CALL THE TRAP, THE BALL, THE ROTATION', ['X1', 'X4'], 'BACK'),
        (38, 'broken-bad', 9.3, 'PRESSING A BROKEN PRESS', 'broken-good', 7.6, 'SPRINT BACK', ['X1', 'X2'], 'FULL'),
        (39, 'foul-bad', 4.4, 'UNNECESSARY FOULS', 'trap1', 3.6, 'MOVE YOUR FEET, NO REACHING', ['X1'], 'CORNER')]
    XB = {  # extra floor graphics on the incorrect clip
        'deny-bad': lambda a, b: [space(1.0, 22.2, a, b, 1.5, 1.2, color=RED)],
        'early-bad': lambda a, b: [space(1.0, 21.6, a, b, 1.5, 1.2, color=RED)],
        'nosupport-bad': lambda a, b: [lane('O1', 'O3', a, b, RED)],
        'split-bad': lambda a, b: [cov('X1', 'X2', a, b, RED)],
        'emptymid-bad': lambda a, b: [space(0.4, 20.8, a, b, 1.7, 1.3, color=RED)],
        'safety-bad': lambda a, b: [{'type': 'glow', 'hoop': True, 'at': [0.0, 1.575], 'r': 2.2, 'color': RED, 'from': a, 'to': b}]}
    XP = {  # pins on the incorrect clip
        'early-bad': lambda a, b: [pin('X1', 'LEAVES TOO EARLY', a, b, 'red')],
        'angle-bad': lambda a, b: [pin('X2', 'FLAT ANGLE', a, b, 'red')],
        'gamble-bad': lambda a, b: [pin('X4', 'JUMPS THE LANE', a, b, 'red')],
        'safety-bad': lambda a, b: [pin('X5', 'TOO HIGH', a - 0.3, b, 'red'), pin('O5', 'ALL ALONE', b - 1.3, b, 'red')],
        'foul-bad': lambda a, b: [pin('X1', 'REACHES IN', a, b, 'red')],
        'silent-bad': lambda a, b: [pin('O3', 'OPEN IN THE MIDDLE', a + 1.2, b, 'red')]}
    for i, (k, bad, be, txt, good, ge, fix, rg, cm) in enumerate(MI):
        a = cut['ch8'] if i == 0 else b
        b = r3(S(k + 1) - 0.15) if k < 39 else ch_at(40)
        # V5 (owner Error 10): the corrections no longer all start with "Fix": the good clip starts on the first word of
        # the correction sentence (the word after the mistake's name, where _voice.py puts the in-line pause)
        ws_ = [w['text'] for w in L[k]]
        jf = next(j for j in range(1, len(ws_)) if ws_[j - 1].endswith('.') and j >= 2)
        gc = r3(L[k][jf]['start'] - 0.2)
        bs = max(0.0, be - (gc - a))
        gs = max(0.0, ge - (b - gc))
        if bad == 'safety-bad':     # V7 (owner, mistake 8 rebuilt): from O5 behind the high safety to the lone layup
            ms = M['safety-bad']
            be = ms['layup']
            bs = max(ms['behind'] + 0.3, be - 1.1 * (gc - a))
        clip(f'08-m{i + 1}-bad', a, gc, bad, [(a, bs), (gc, be)], [key(a, C[cm]), key(gc, C[cm])],
             std(bad, a, gc, color=GOLD) + [ring(p, S(k), gc, RED, 1.0) for p in rg] + XB.get(bad, lambda a, b: [])(S(k) + 0.3, gc),
             XP.get(bad, lambda a, b: [])(S(k) + 0.3, gc), maxv=(1.3 if bad == 'safety-bad' else 1.0))
        clip(f'08-m{i + 1}-good', gc, b, good, [(gc, gs), (b, ge)], [key(gc, C[cm]), key(b, C[cm])],
             std(good, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.0) for p in rg])
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)
    cut['ch9'] = b

    # =========================================================================================== CH9 (lines 40-41)
    card(9, 40, CHAPTERS[8], 'And what it costs')
    a, b = cut['ch9'], r3(S(41) - 0.15)
    clip('09-use', a, b, 'trap1', [(a, 0.6), (b, 0.6 + (b - a) * 0.5)], [key(a, C['BACK_L']), key(b, C['BACK_L'])], std('trap1', a, b))
    item('point', S(40) - 0.1, b + 0.1, side='left', heading='Use it', items=[
        {'text': 'After made baskets and dead balls', 'at': r3(W(40, 'made'))}, {'text': 'Weak ball handlers, poor spacing', 'at': r3(W(40, 'weak'))},
        {'text': 'Raise the tempo', 'at': r3(W(40, 'raise'))}, {'text': 'Break a rhythm', 'at': r3(W(40, 'break'))}, {'text': 'Come back', 'at': r3(W(40, 'come'))}])
    a, b = b, ch_at(42)
    cut['ch10'] = b
    # V4 (audit E2AL-005-V-OUTLET-OFFSCREEN): the consequence of the broken press happened off screen (fixed BACK_L on the
    # empty backcourt). Hold BACK_L until the ball passes y ~ 20 (the lob O1 -> O3 up the line), then pan in 1.0 s
    # (inOut) to the frontcourt rig, still clear of the left panel, and follow the play to the end of the shot
    mbg = M['broken-good']
    pt20 = mbg['beat'] + (25.3 - 20.0) / (25.3 - 17.0) * (mbg['beat_c'] - mbg['beat'])   # ball at y = 20 inside the lob
    e20 = r3(a + (pt20 - 1.6) / 0.6)
    clip('09-price', a, b, 'broken-good', [(a, 1.6), (b, 1.6 + (b - a) * 0.6)],
         [key(a, C['BACK_L']), key(e20, C['BACK_L']), key(e20 + 1.0, PRICE_CAM), key(b, PRICE_CAM)], std('broken-good', a, b))
    item('point', S(41) - 0.1, b + 0.1, side='left', heading='The price', items=[
        {'text': 'Physically demanding', 'at': r3(W(41, 'demanding'))}, {'text': 'Risk of easy baskets', 'at': r3(W(41, 'easy')), 'tone': 'red'},
        {'text': 'Risk of fouls', 'at': r3(W(41, 'fouls')), 'tone': 'red'}, {'text': 'Quick passing through the middle', 'at': r3(W(41, 'quick')), 'tone': 'red'},
        {'text': 'A tool, not an answer to every game', 'at': r3(W(41, 'tool')), 'tone': 'white'}])

    # =========================================================================================== CH10 (lines 42-49)
    card(10, 42, CHAPTERS[9], 'Game speed · slow replay')
    POS = [(42, 'pos1', 'POSSESSION 1', 'SIDELINE · TRAP · INTERCEPTION', 'BACK', 'BACK',
            lambda a, b: [ring('X1', a, b, GOLD, 1.0), ring('X2', a, b, GOLD, 1.0), ring('X4', a, b, GOLD, 1.0, True)],
            lambda a, b: [pin('X1', 'TRAP', a, b, 'gold'), pin('X2', 'TRAP', a, b, 'gold'), pin('X4', 'READS THE PASS', a + 1.0, b, 'gold')], 1.4, 4.7),
           (44, 'sideline', 'POSSESSION 2', 'ESCAPE · SECOND TRAP · DEFLECTION', 'FULL', 'HALF',
            lambda a, b: [ring('X2', a, b, GOLD, 1.0), ring('X4', a, b, GOLD, 1.0), ring('X1', a, b, GOLD, 1.0, True)],
            lambda a, b: [pin('X2', 'SECOND TRAP', a, b, 'gold'), pin('X4', 'SECOND TRAP', a, b, 'gold'), pin('X1', 'DEFLECTION', a + 1.2, b, 'gold')], 4.9, 8.4),
           (46, 'broken-good', 'POSSESSION 3', 'PRESS BROKEN · RECOVERY', 'FULL', 'FRONT',
            lambda a, b: [ring('X5', a, b, GOLD, 1.0, True), ring('X4', a, b, GOLD, 1.0)],
            lambda a, b: [pin('X5', 'BASKET', a, b, 'gold'), pin('X4', 'STOPS THE BALL', a, b, 'gold')], 4.4, 8.9)]
    b = cut['ch10']
    for i, (k, play, head, sub, cg, cr, rings, pins_, r0, r1) in enumerate(POS):
        a = b
        g = r3(S(k + 1) - 0.15)
        span = g - a
        p_end = DUR[play] - 0.05
        clip(f'10-p{i + 1}-game', a, g, play, [(a, max(0.0, p_end - span)), (g, p_end)], [key(a, C[cg]), key(g, C[cg])], std(play, a, g))
        item('badge', a + 0.05, g, text=f'{head} · GAME SPEED')
        item('caption', S(k), g, text=sub)
        b = r3(S(k + 2) - 0.15) if k < 46 else r3(S(48) - 0.15)
        clip(f'10-p{i + 1}-replay', g, b, play, [(g, r0), (b, r1)], [key(g, C[cr]), key(b, push(C[cr], 0.95), 'linear')],
             std(play, g, b) + rings(g + 0.3, b), pins_(g + 0.3, b) + [{'type': 'rewind', 'label': 'REPLAY', 'from': g, 'to': g + 0.9}], maxv=0.75)
        item('badge', g + 0.05, b, text=f'{head} · REPLAY', tone='white')
    a, b = b, r3(S(49) - 0.25)
    cut['summary'] = a
    clip('10-principles', a, b, 'trap1', [(a, 0.0), (b, 5.0)], [key(a, C['SUM']), key(b, push(C['SUM'], 0.97), 'linear')], std('trap1', a, b), maxv=0.6)
    item('summary', a + 0.05, b + 0.3, heading='FIVE PRINCIPLES', items=[
        {'text': 'PROTECT THE MIDDLE', 'at': r3(W(48, 'Protect', 0) - 0.1)}, {'text': 'INFLUENCE THE BALL TO THE SIDELINE', 'at': r3(W(48, 'Influence') - 0.1)},
        {'text': 'TRAP WITH PURPOSE', 'at': r3(W(48, 'Trap') - 0.1)}, {'text': 'ROTATE TOGETHER', 'at': r3(W(48, 'Rotate') - 0.1)},
        {'text': 'PROTECT THE BASKET', 'at': r3(W(48, 'Protect', 1) - 0.1)}])
    cut['outro'] = b
    clip('11-end', b, END, 'trap1', [(b, 5.0), (END, 5.0001)], [key(b, C['FULL']), key(END, C['FULL'])])
    item('outro', b, END, line1='E2A LEARN', line2='MORE THAN A GAME', line2At=r3(W(49, 'More') - b - 0.1))   # V5: lands on the spoken words

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, 11)]
    for n in range(1, 11):
        k0 = [1, 4, 9, 13, 16, 19, 25, 29, 40, 42][n - 1]
        item('tag', S(k0) + 0.5, (chs[n] if n < 10 else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['ch10'], off='OFFENSE 1–5', **{'def': 'DEFENSE D1–D5 · 1-2-1-1 DIAMOND PRESS'})
    item('bug', W(0, 'One') + 0.4, cut['outro'])
    item('progress', W(0, 'One'), cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    ep = {'id': 'e2al-005-diamond-press', 'title': 'E2A LEARN 005 - The 1-2-1-1 Diamond Press', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': ed.shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, 11)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': ed.speeds, 'cams': {k: v for k, v in C.items()}}
    return {'episode': ep, 'learn': ed.learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al005.fit.words.json'))
    ap.add_argument('--voice', default='e2al005/voice.wav')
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
