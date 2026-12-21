#!/usr/bin/env python3
"""E2A LEARN N05 - Triple Threat and the Catch: Ready to Shoot, Drive or Pass (E2AL-N05, Level 1). 16:9, E2ALearn.
Edit system: ../E2AL-N03/_gen5.py. Script: script.json (= N05_FINAL.md). PLACEHOLDER timing until the take exists.

  python3 learn/episodes/E2AL-N05/_gen.py --out /tmp/v005les2/n05-props.json --meta learn/episodes/E2AL-N05/meta.json
"""
import os, sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, '..', 'E2AL-N03'))
from _gen5 import (Lesson, main, key, push, same, region_cam, markers, ring, pin, glow, r3,  # noqa: E402
                   CAM_MAIN, CAM_LEFT, CAM_SUM, CAM_INTRO, CAM_GAME, GOLD, WHITE, RED)

PLAYS = {'triple': 'e2al16-triple', 'poor': 'learn-n05-poor', 'ex1': 'e2al20-ex1', 'ex2': 'e2al20-ex2', 'ex4': 'e2al20-ex4',
         'travel': 'learn-n05-travel', 'pivot': 'e2al19-c10-pivot', 'ex3': 'learn-n05-ex3-v005', 'fake': 'learn-n05-fake-v005'}
CHAPTERS = ['The concept', 'The problem', 'What it looks like', 'The decision', 'Key details', 'More reactions',
            'Common mistakes', 'In the game', 'Summary', 'Check yourself']
LES = Lesson(D, PLAYS, 'e2al-n05-triple-threat', 'E2A LEARN N05 - Triple Threat and the Catch: Ready to Shoot, Drive or Pass', CHAPTERS,
             dict(kicker='E2A LEARN  ·  LEVEL 1  ·  INDIVIDUAL OFFENSE', title=['TRIPLE THREAT', 'AND THE CATCH'],
                  sub='Ready to shoot, drive or pass.', code='E2AL-N05'))
CAM_EW = region_cam(-7.3, 1.6, -0.1, 10.2)          # engine +x = coach left: the wing of the e2al20-* plays
CAM_RW = region_cam(-1.6, 7.3, -0.1, 10.2)          # coach right: the wing of learn-n05-poor
CAM_TOPC = region_cam(-4.0, 4.0, 4.5, 11.6, pitch=34)


def body(c):
    S, W, seg, item, clip, M, DUR = c.S, c.W, c.seg, c.item, c.clip, c.M, c.DUR
    mt, mp, m1, m2, m4, mtr, mpv, m3, mf = (M[k] for k in ('triple', 'poor', 'ex1', 'ex2', 'ex4', 'travel', 'pivot', 'ex3', 'fake'))
    CAM_FEET = c.fitcam('travel', 0.8, 5.2, ids=['O1', 'X1'], pitch=24, pad=1.2)
    CAM_TRAP = c.fitcam('pivot', 1.5, 4.2, ids=['O1', 'X1', 'X2', 'O4'], pitch=38, pad=2.0)

    # ===================================================================================== 1 THE CONCEPT
    c.chapter(1, 0, 'THE CONCEPT', 'The first second after the catch.')
    t0, t1 = 0.0, seg(2)[1]
    clip('01-open', t0, t1, 'triple', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (W(1, 'shoot'), mt['pass_c']), (W(1, 'triple'), mt['jab']),
                                       (t1 - 0.2, DUR['triple'])], [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_TOPC)],
         markers(S(0) - 0.4, t1) + c.passes('triple', 0, 99, S(0), t1) + [ring('O1', W(1, 'shoot') - 0.2, t1, GOLD, 1.0)])
    item('caption', S(0), seg(0)[1], text='THE FIRST SECOND AFTER THE CATCH')
    item('point', W(1, 'shoot') - 0.3, seg(1)[1], heading='Three threats', side='left', items=[
        {'text': 'Shoot', 'at': r3(W(1, 'shoot') - 0.05)}, {'text': 'Drive', 'at': r3(W(1, 'drive') - 0.05)},
        {'text': 'Pass', 'at': r3(W(1, 'pass') - 0.05)}])
    item('name', S(2), t1, text='TRIPLE THREAT', sub='the defense must respect all three', kicker='THE IDEA', tone='gold')

    # ===================================================================================== 2 THE PROBLEM
    c.chapter(2, 3, 'THE PROBLEM', 'A poor catch.')
    t0, t1 = c.span(3, 5)
    clip('02-poor', t0, t1, 'poor', [(t0, 0.2), (W(3, 'straight'), mp['catch']), (W(4, 'reaches'), mp['reach'] + 0.1), (W(4, 'safe'), mp['back']),
                                     (t1 - 0.2, DUR['poor'])], same(CAM_RW, t0, t1),
         markers(t0, t1) + c.passes('poor', 0, 99, t0, t1) + [ring('O2', W(3, 'straight') - 0.2, t1, RED, 1.0, True),
                                                            ring('X2', W(4, 'reaches') - 0.2, W(4, 'safe'), RED, 0.9)])
    item('caption', S(3), W(4, 'His') - 0.1, text='STRAIGHT UP · TURNED TO THE PASSER', tone='red')
    item('caption', W(4, 'His'), t1, text='ONLY A SAFE PASS BACK', tone='white')

    # ===================================================================================== 3 WHAT IT LOOKS LIKE
    c.chapter(3, 6, 'WHAT IT LOOKS LIKE', 'Ready before the ball.')
    t0, t1 = c.span(6, 7)
    clip('03-good', t0, t1, 'ex1', [(t0, m1['kick'] - 0.8), (W(6, 'catches'), m1['catch']), (t1, m1['catch'] + 0.25)],
         [key(t0, CAM_EW), key(t1, push(CAM_EW, 0.86), 'linear')],
         markers(t0, t1) + c.passes('ex1', 0, 99, t0, t1) + [ring('O3', S(6), t1, GOLD, 1.0, True)],
         [pin('O3', 'READY', W(6, 'ready'), W(6, 'catches'), 'gold'), pin('O3', 'EYES UP', W(7, 'eyes'), t1, 'gold')], maxv=0.6)
    item('badge', S(6) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(6), W(7, 'The') - 0.1, text='READY BEFORE THE BALL ARRIVES')
    item('caption', W(7, 'The'), t1, text='FACE THE BASKET · BALL PROTECTED · EYES UP')

    # ===================================================================================== 4 THE DECISION
    c.chapter(4, 8, 'THE DECISION', 'Read the distance.')
    t0, t1 = seg(8)
    clip('04-shoot', t0, t1, 'ex1', [(t0, m1['kick'] - 0.3), (W(8, 'shoot'), m1['shot']), (t1 - 0.2, m1['shot_in'] + 0.3)], same(CAM_EW, t0, t1),
         markers(t0, t1) + c.passes('ex1', 0, 99, t0, t1) + [ring('X3', W(8, 'far') - 0.2, t1, RED, 1.1)])
    item('name', W(8, 'If'), t1, text='FAR AWAY', sub='→ shoot', kicker='ANSWER 1', tone='gold')
    t0, t1 = seg(9)
    clip('04-drive', t0, t1, 'ex2', [(t0, m2['catch'] - 0.3), (W(9, 'drive'), m2['drive']), (t1 - 0.2, m2['layup_in'] + 0.3)], same(CAM_EW, t0, t1),
         markers(t0, t1) + [ring('X3', S(9), W(9, 'drive') + 0.5, RED, 1.0, True)])
    item('name', S(9), t1, text='CLOSE AND RUNNING', sub='→ drive past him', kicker='ANSWER 2', tone='gold')
    t0, t1 = seg(10)
    clip('04-pass', t0, t1, 'triple', [(t0, mt['arrive'] - 0.4), (W(10, 'pass'), mt['swing']), (t1 - 0.2, DUR['triple'])], same(CAM_TOPC, t0, t1),
         markers(t0, t1) + c.passes('triple', 2, 99, t0, t1) + [ring('X1', S(10), W(10, 'pass') + 0.4, WHITE, 1.0)])
    item('name', S(10), t1, text='BALANCED, ARM\'S LENGTH', sub='→ move the ball', kicker='ANSWER 3', tone='gold')
    t0, t1 = seg(11)
    clip('04-order', t0, t1, 'ex1', [(t0, m1['catch']), (t1, m1['catch'] + 0.0001)], same(CAM_EW, t0, t1),
         markers(t0, t1) + [ring('X3', W(11, 'defender') - 0.1, t1, RED, 1.0), ring('O1', W(11, 'teammates') - 0.1, t1, GOLD, 1.0)],
         [pin('O3', 'RIM FIRST', W(11, 'rim') - 0.1, W(11, 'defender') - 0.1, 'gold')])
    item('point', S(11) - 0.2, t1, heading='The order', side='left', items=[
        {'text': 'The rim', 'at': r3(W(11, 'rim') - 0.05)}, {'text': 'The defender', 'at': r3(W(11, 'defender') - 0.05)},
        {'text': 'Your teammates', 'at': r3(W(11, 'teammates') - 0.05)}])

    # ===================================================================================== 5 KEY DETAILS
    c.chapter(5, 12, 'KEY DETAILS', 'The pivot foot (FIBA Art. 25).')
    t0, t1 = c.span(12, 13)
    clip('05-pivot', t0, t1, 'travel', [(t0, 0.0), (W(12, 'pivot'), mtr['catch'] + 0.2), (W(13, 'turn'), mtr['pivot0']), (t1, mtr['pivot1'] + 0.3)],
         same(CAM_FEET, t0, t1), markers(t0, t1, ['O1', 'O2', 'X1', 'X2']) + c.passes('travel', 0, 99, t0, t1) + [ring('O1', W(12, 'pivot'), t1, GOLD, 0.8)],
         maxv=0.6)
    item('caption', S(12), W(13, 'You') - 0.1, text='FIBA ART. 25 · ONE FOOT STAYS DOWN')
    item('caption', W(13, 'You'), t1, text='TURN ON IT · STEP WITH THE OTHER FOOT')
    t0, t1 = seg(14)
    clip('05-reverse', t0, t1, 'pivot', [(t0, mpv['trap'] - 0.4), (t1, mpv['outlet_c'] + 0.3)], same(CAM_TRAP, t0, t1),
         markers(t0, t1) + c.passes('pivot', 0, 99, t0, t1) + [ring('O1', S(14), t1, GOLD, 1.0)], maxv=0.7)
    item('caption', S(14), t1, text='FRONT PIVOT: FACE · REVERSE PIVOT: PROTECT')
    t0, t1 = seg(15)
    clip('05-travel', t0, t1, 'travel', [(t0, mtr['pivot1'] + 0.3), (W(15, 'lift'), mtr['lift'] - 0.05), (t1 - 0.2, mtr['land'] + 0.6)],
         same(CAM_FEET, t0, t1), markers(t0, t1, ['O1', 'O2', 'X1', 'X2']) + [ring('O1', W(15, 'lift') - 0.2, t1, RED, 0.8, True)], maxv=0.5)
    item('verdict', max(t0 + 0.1, W(15, 'travelling') - 0.3), t1, kind='mistake', label='TRAVEL', hold=1.2)
    item('caption', S(15), t1, text='PIVOT FOOT LIFTED AND PUT DOWN', tone='red')
    t0, t1 = seg(16)
    clip('05-protect', t0, t1, 'triple', [(t0, mt['jab'] - 0.3), (t1, mt['swing'] - 0.1)], same(CAM_TOPC, t0, t1), markers(t0, t1) + [ring('O1', t0, t1, GOLD, 1.0)])
    item('caption', S(16), t1, text='PROTECT THE BALL WITH YOUR BODY')

    # ===================================================================================== 6 MORE REACTIONS
    c.chapter(6, 17, 'MORE REACTIONS', 'Read the defender.')
    t0, t1 = seg(17)
    clip('06-lane', t0, t1, 'ex3', [(t0, m3['kick'] - 0.2), (W(17, 'shot'), m3['shot']), (t1 - 0.2, m3['shot_in'] + 0.3)], same(CAM_EW, t0, t1),
         markers(t0, t1) + c.passes('ex3', 0, 99, t0, t1) + [ring('X3', S(17), W(17, 'shot'), RED, 1.0)])
    item('name', S(17), t1, text='HE TAKES THE DRIVE AWAY', sub='→ the shot is open', kicker='READ', tone='gold')
    t0, t1 = seg(18)
    clip('06-crowd', t0, t1, 'pivot', [(t0, mpv['inbound'] + 0.3), (W(18, 'pivot'), mpv['trap'] + 0.4), (t1 - 0.2, mpv['outlet_c'] + 0.6)], same(CAM_TRAP, t0, t1),
         markers(t0, t1) + c.passes('pivot', 0, 99, t0, t1) + [ring('X1', W(18, 'crowd') - 0.1, W(18, 'pivot'), RED, 0.9), ring('X2', W(18, 'crowd') - 0.1, W(18, 'pivot'), RED, 0.9)])
    item('name', S(18), t1, text='TWO DEFENDERS CROWD YOU', sub='→ pivot away, find the open teammate', kicker='READ', tone='gold')
    t0, t1 = seg(19)
    clip('06-help', t0, t1, 'ex4', [(t0, m4['catch']), (W(19, 'help'), m4['help']), (W(19, 'Find'), m4['kick2']), (t1 - 0.2, m4['shot_in'] + 0.3)],
         same(CAM_LEFT, t0, t1), markers(t0, t1) + c.passes('ex4', 3, 99, t0, t1) + [ring('O1', W(19, 'free') - 0.2, t1, GOLD, 1.0, True)])
    item('name', S(19), t1, text='A SECOND DEFENDER HELPS', sub='→ pass to the free teammate', kicker='READ', tone='gold')

    # ===================================================================================== 7 COMMON MISTAKES
    c.chapter(7, 20, 'COMMON MISTAKES', 'Three habits to fix.')
    c.mistake(20, 1, 'CATCHING STRAIGHT UP, TURNED TO THE PASSER', 'poor', 0.4, same(CAM_RW, *seg(20)), [ring('O2', S(20), seg(20)[1], RED, 1.0, True)])
    c.mistake(21, 2, 'BALL AWAY FROM THE BODY', 'poor', mp['catch'] - 0.2, same(push(CAM_RW, 0.85), *seg(21)),
              [ring('X2', S(21), seg(21)[1], RED, 1.0, True)])
    c.mistake(22, 3, 'PIVOT FOOT LIFTED · TRAVEL', 'travel', mtr['pivot1'], same(CAM_FEET, *seg(22)), [ring('O1', S(22), seg(22)[1], RED, 0.8, True)])

    # ===================================================================================== 8 IN THE GAME
    c.chapter(8, 23, 'IN THE GAME', 'Same catch, two answers.')
    t0 = seg(23)[0]
    tm = r3(W(24, 'On') - 0.25)
    t1 = seg(25)[1]
    clip('08-shoot', t0, tm, 'ex1', [(t0, 0.3), (W(23, 'catches'), m1['catch']), (W(24, 'rises'), m1['shot']), (tm - 0.1, m1['shot_in'] + 0.3)],
         [key(t0, CAM_GAME), key(tm, push(CAM_EW, 0.98), 'linear')], markers(t0, tm) + c.passes('ex1', 0, 99, t0, tm))
    item('caption', S(23), tm, text='FAR AWAY → SHOOT IN RHYTHM')
    clip('08-fake', tm, t1, 'fake', [(tm, mf['kick'] - 0.4), (W(24, 'runs'), mf['catch'] + 0.15), (W(25, 'fake'), mf['fake']),
                                     (W(25, 'drives'), mf['drive'] + 0.2), (t1 - 0.2, mf['shot_in'] + 0.3)], same(CAM_EW, tm, t1),
         markers(tm, t1) + c.passes('fake', 0, 99, tm, t1) + [ring('X3', W(24, 'runs') - 0.2, W(25, 'drives') + 0.4, RED, 1.0, True)])
    item('caption', W(24, 'On'), t1, text='HARD CLOSEOUT → SHOT FAKE, DRIVE, PULL-UP')

    # ===================================================================================== 9 SUMMARY
    c.chapter(9, 26, 'SUMMARY', 'Ready. Balanced. Decide.')
    t0, t1 = c.span(26, 28)
    c.mv('ex1', DUR['ex1'], DUR['ex1'], t0, t1, same(CAM_SUM, t0, t1, 0.96), markers(t0, t1), sid='09-sum')
    item('summary', t0 + 0.1, t1 + 0.2, heading='THE CATCH', items=[
        {'text': 'READY BEFORE THE BALL', 'at': r3(W(26, 'Get') - 0.1)},
        {'text': 'BALANCED · FACE THE BASKET · BALL PROTECTED', 'at': r3(W(26, 'Catch') - 0.1)},
        {'text': 'FAR → SHOOT', 'at': r3(W(27, 'Far') - 0.1)},
        {'text': 'CLOSE AND RUNNING → DRIVE', 'at': r3(W(27, 'Close') - 0.1)},
        {'text': 'HELP → PASS', 'at': r3(W(27, 'Help') - 0.1)},
        {'text': 'LEGAL PIVOTS', 'at': r3(W(28, 'pivots') - 0.1)}])

    # ===================================================================================== 10 CHECK YOURSELF
    c.chapter(10, 29, 'CHECK YOURSELF', 'One question.')
    t0, t1 = seg(29)
    clip('10-q', t0, t1, 'ex2', [(t0, m2['kick'] - 0.3), (W(29, 'running'), m2['catch'] + 0.1), (t1, m2['catch'] + 0.1001)], same(CAM_LEFT, t0, t1),
         markers(t0, t1) + c.passes('ex2', 0, 99, t0, t1) + [ring('X3', W(29, 'running') - 0.2, t1, RED, 1.0, True)])
    item('name', W(29, 'Shoot'), t1, text='SHOOT, DRIVE OR PASS?', sub='he is running at you, already close', kicker='QUICK CHECK', tone='white')
    t0, t1 = seg(30)
    clip('10-a', t0, t1, 'ex2', [(t0, m2['catch'] + 0.1), (t1 - 0.3, m2['layup_in'] + 0.3)], same(CAM_EW, t0, t1), markers(t0, t1))
    item('verdict', max(t0 + 0.1, S(30) - 0.3), t1, kind='correct', label='ANSWER', hold=1.2)
    item('caption', S(30), t1, text='DRIVE · HIS MOMENTUM CARRIES HIM PAST YOU')


if __name__ == '__main__':
    main(LES, body)
