#!/usr/bin/env python3
"""E2A LEARN N03 - Reading the Game: Space, Time and Advantage (E2AL-N03, Level 1). 16:9, composition E2ALearn.
Edit system: _gen5.py (the E2AL-N02 generator as a library). Script: script.json (= N03_FINAL.md). Until the ONE Nathaniel
take exists the timing is a PLACEHOLDER (est.words.json, 132 wpm) and the props are an animatic input only.

  python3 learn/episodes/E2AL-N03/_gen.py --out /tmp/v005les2/n03-props.json --meta learn/episodes/E2AL-N03/meta.json
  (real take:  --words learn/episodes/E2AL-N03/fit.words.json --voice v005-lessons2/n03/mix.final.wav)
"""
import os, sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from _gen5 import (Lesson, main, key, push, same, region_cam, markers, ring, space, pin, glow, proute, r3,  # noqa: E402
                   CAM_MAIN, CAM_LEFT, CAM_SUM, CAM_TOP, CAM_INTRO, CAM_GAME, GOLD, WHITE, RED)

PLAYS = {'open': 'e2al17-game', 'hold': 'e2al20-m-hold', 'base': 'e2al20-base', 'ex2': 'e2al20-ex2', 'c2v1': 'e2al38-c4-commit',
         'c3v2': 'e2al17-drv-extra', 'none': 'e2al17-al5', 'into': 'e2al20-m-into', 'predet': 'learn-n03-predet-v005',
         'force': 'learn-n03-force-v005', 'game': 'learn-n03-game'}
CHAPTERS = ['The concept', 'The problem', 'What it looks like', 'Three questions', 'Key details', 'Three pictures',
            'Common mistakes', 'In the game', 'Summary', 'Check yourself']
LES = Lesson(D, PLAYS, 'e2al-n03-reading-the-game', 'E2A LEARN N03 - Reading the Game: Space, Time and Advantage', CHAPTERS,
             dict(kicker='E2A LEARN  ·  LEVEL 1  ·  BASKETBALL IQ', title=['READING THE GAME', 'SPACE · TIME · ADVANTAGE'],
                  sub='See it, decide, act: before the defense does.', code='E2AL-N03'))
CAM_EW = region_cam(-7.3, 1.6, -0.1, 10.2)          # engine +x side = coach left: the wing / corner of e2al20-* plays
CAM_RW = region_cam(-1.6, 7.3, -0.1, 10.2)          # coach right side: wing / corner of learn-n03-game
CAM_FULL2 = region_cam(-7.3, 7.3, 4.0, 18.0, pitch=38)   # transition 2-on-1 (full-court play, around half court)


def body(c):
    S, W, seg, item, clip, M, DUR = c.S, c.W, c.seg, c.item, c.clip, c.M, c.DUR
    mb, mh, mx2, m21, m32, mi, mp, mf, mg = (M[k] for k in ('base', 'hold', 'ex2', 'c2v1', 'c3v2', 'into', 'predet', 'force', 'game'))

    # ===================================================================================== 1 THE CONCEPT
    c.chapter(1, 0, 'THE CONCEPT', 'Basketball IQ is a habit.')
    t0, t1 = 0.0, seg(1)[1]
    clip('01-open', t0, t1, 'open', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (t1, DUR['open'])],
         [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, push(CAM_MAIN, 0.96), 'linear')], markers(S(0) - 0.4, t1))
    item('caption', S(0), W(0, 'You') - 0.1, text='BASKETBALL IQ IS A HABIT')
    item('caption', W(0, 'You'), seg(0)[1], text='LOOK · UNDERSTAND · ACT FIRST')
    item('point', W(1, 'Three') - 0.3, seg(2)[1], heading='Three questions', side='left', items=[
        {'text': 'Space', 'at': r3(W(1, 'Space') - 0.05)}, {'text': 'Time', 'at': r3(W(1, 'Time') - 0.05)},
        {'text': 'Advantage', 'at': r3(W(1, 'Advantage') - 0.05)}])
    t0, t1 = seg(2)
    c.mv('open', DUR['open'], DUR['open'], t0, t1, same(CAM_LEFT, t0, t1), markers(t0, t1), sid='01-strip')

    # ===================================================================================== 2 THE PROBLEM
    c.chapter(2, 3, 'THE PROBLEM', 'Deciding too late.')
    t0, t1 = c.span(3, 4)
    clip('02-late', t0, t1, 'hold', [(t0, mh['drive']), (W(3, 'catch'), mh['catch'] - 0.1), (W(3, 'look'), mh['hold']),
                                     (W(4, 'covered'), mh['reset'] - 0.2), (t1 - 0.2, DUR['hold'])], same(CAM_EW, t0, t1),
         markers(t0, t1) + c.passes('hold', 0, 99, t0, t1) + [ring('O3', W(3, 'catch'), t1, RED, 1.0, True)])
    item('caption', S(3), W(4, 'The', 0) - 0.1, text='CATCH FIRST, LOOK LATER', tone='red')
    item('caption', W(4, 'The', 0), t1, text='THE DEFENSE HAS ALREADY MOVED', tone='white')

    # ===================================================================================== 3 WHAT IT LOOKS LIKE
    c.chapter(3, 5, 'WHAT IT LOOKS LIKE', 'Scan before the catch.')
    t0, t1 = c.span(5, 7)
    fr = W(6, 'freeze')
    clip('03-scan', t0, t1, 'base', [(t0, 0.0), (W(5, 'scans'), mb['drive'] + 0.6), (fr, mb['kick'] - 0.15), (t1, mb['kick'] - 0.1499)],
         [key(t0, CAM_MAIN), key(fr, CAM_TOP), key(t1, push(CAM_TOP, 0.97), 'linear')],
         markers(t0, t1) + [ring('O1', W(5, 'ball'), W(5, 'ball') + 1.2, WHITE, 1.0, True), ring('X3', W(5, 'help'), W(6, 'defender') + 1.0, RED, 1.0, True),
                            ring('O3', W(6, 'defender') - 0.1, t1, GOLD, 1.0), glow(-5.0, 5.6, W(6, 'open'), t1, 1.5)],
         [pin('O3', 'SCAN', S(5) + 1.0, W(6, 'freeze'), 'gold')])
    item('caption', S(5), fr - 0.1, text='BALL · HELP SIDE · OWN DEFENDER')
    item('badge', fr - 0.1, t1, text='FREEZE', tone='white')
    item('caption', fr, t1, text='SPACE IN GOLD · THE FREE TEAMMATE')

    # ===================================================================================== 4 THREE QUESTIONS
    c.chapter(4, 8, 'THREE QUESTIONS', 'Where · how long · who.')
    t0, t1 = seg(8)
    clip('04-q1', t0, t1, 'base', [(t0, 0.5), (t1, mb['kick'] - 0.3)], same(CAM_TOP, t0, t1, 0.99), markers(t0, t1))
    t0, t1 = seg(9)
    clip('04-space', t0, t1, 'base', [(t0, mb['kick'] - 0.3), (t1, mb['kick'] - 0.2999)], same(CAM_TOP, t0, t1, 0.97),
         markers(t0, t1) + [glow(-5.0, 5.6, t0, W(9, 'Second'), 1.5)])
    t0, t1 = seg(10)
    clip('04-time', t0, t1, 'base', [(t0, mb['kick'] - 0.3), (t1, mb['catch'] + 1.0)], same(CAM_EW, t0, t1),
         markers(t0, t1) + c.passes('base', 0, 99, t0, t1) + [ring('X3', t0, t1, RED, 1.05, True)], maxv=0.5)
    item('badge', S(10) - 0.1, t1, text='SLOW MOTION', tone='white')
    t0, t1 = seg(11)
    clip('04-who', t0, t1, 'base', [(t0, 0.5), (W(11, 'helps'), mb['kick'] - 0.4), (t1 - 0.2, DUR['base'])], same(CAM_LEFT, t0, t1),
         markers(t0, t1) + c.passes('base', 0, 99, t0, t1) + [ring('X3', W(11, 'helps') - 0.3, t1, RED, 1.0, True),
                                                            ring('O3', W(11, 'Find') - 0.2, t1, GOLD, 1.0, True)])
    item('name', W(8, 'First'), W(9, 'Second') - 0.1, text='WHERE IS THE SPACE?', sub='an area no defender controls', kicker='QUESTION 1', tone='gold')
    item('name', W(9, 'Second'), W(11, 'Third') - 0.1, text='HOW MUCH TIME?', sub='how long until a defender closes it', kicker='QUESTION 2', tone='gold')
    item('name', W(11, 'Third'), seg(11)[1], text='WHO IS FREE?', sub='one defender · two attackers', kicker='QUESTION 3', tone='gold')

    # ===================================================================================== 5 KEY DETAILS
    c.chapter(5, 12, 'KEY DETAILS', 'Short looks. Hips. A moving picture.')
    t0, t1 = seg(12)
    clip('05-looks', t0, t1, 'ex2', [(t0, 0.6), (t1, mx2['catch'] - 0.05)], same(CAM_EW, t0, t1), markers(t0, t1) + c.passes('ex2', 0, 99, t0, t1))
    item('caption', S(12), t1, text='SHORT LOOKS, NOT LONG STARES')
    t0, t1 = seg(13)
    clip('05-hips', t0, t1, 'ex2', [(t0, mx2['catch'] - 0.05), (t1, mx2['drive'] + 0.5)], [key(t0, CAM_EW), key(t1, push(CAM_EW, 0.9), 'linear')],
         markers(t0, t1) + [ring('X3', S(13), t1, RED, 1.0, True)], [pin('X3', 'HIPS', W(13, 'Hips'), t1, 'red')], maxv=0.5)
    item('badge', S(13) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(13), t1, text='READ FEET AND HIPS, NOT HANDS')
    t0, t1 = seg(14)
    clip('05-moves', t0, t1, 'ex2', [(t0, mx2['drive'] + 0.5), (t1 - 0.2, mx2['layup_in'] + 0.3)], same(CAM_EW, t0, t1), markers(t0, t1))
    item('caption', S(14), t1, text='THE PICTURE CHANGES EVERY SECOND', tone='white')

    # ===================================================================================== 6 THREE PICTURES
    c.chapter(6, 15, 'THREE PICTURES', '2 v 1 · 3 v 2 · no advantage.')
    t0, t1 = seg(15)
    clip('06-2v1', t0, t1, 'c2v1', [(t0, 0.0), (W(15, 'chooses'), m21['commit'] + 0.4), (t1 - 0.2, m21['layup_in'] + 0.3)], same(CAM_FULL2, t0, t1),
         markers(t0, t1, ['O1', 'O2', 'X1', 'X2']) + c.passes('c2v1', 0, 99, t0, t1) + [ring('X1', W(15, 'defender') - 0.1, t1, RED, 1.0, True)])
    item('adv', S(15) + 0.4, t1, big='2 v 1', label='ATTACK HIM UNTIL HE CHOOSES')
    t0, t1 = seg(16)
    clip('06-3v2', t0, t1, 'c3v2', [(t0, m32['drive']), (W(16, 'pass'), m32['p_extra']), (t1 - 0.2, m32['shot_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + c.passes('c3v2', 0, 99, t0, t1) + [ring('O4', W(16, 'pass') - 0.2, t1, GOLD, 1.0, True)])
    item('adv', S(16) + 0.3, t1, big='3 v 2', label='ONE MORE PASS FINDS THE FREE MAN')
    t0, t1 = c.span(17, 18)
    clip('06-none', t0, t1, 'none', [(t0, 0.0), (t1 - 0.2, DUR['none'])], same(CAM_MAIN, t0, t1), markers(t0, t1) + c.passes('none', 0, 99, t0, t1))
    item('adv', S(17) + 0.3, seg(17)[1], big='5 v 5', label='NO ADVANTAGE · EVERYONE GUARDED')
    item('caption', S(18), t1, text='KEEP SPACING · MOVE THE BALL')

    # ===================================================================================== 7 COMMON MISTAKES
    c.chapter(7, 19, 'COMMON MISTAKES', 'Three ways to read it wrong.')
    c.mistake(19, 1, 'BALL ONLY · DRIVES INTO A SET DEFENDER', 'into', mi['catch'] - 0.6, same(CAM_EW, *seg(19)),
              [ring('X3', S(19), seg(19)[1], RED, 1.0, True)])
    c.mistake(20, 2, 'DECIDED BEFORE THE CATCH · PLANNED SHOT', 'predet', mp['kick'] - 0.6, same(CAM_EW, *seg(20)),
              [ring('X3', S(20), seg(20)[1], RED, 1.0, True)] + c.passes('predet', 0, 99, *seg(20)))
    c.mistake(21, 3, 'NO ADVANTAGE · FORCED SHOT', 'force', 0.3, same(CAM_MAIN, *seg(21)),
              [ring('O1', S(21), seg(21)[1], RED, 1.0, True)])

    # ===================================================================================== 8 IN THE GAME
    c.chapter(8, 22, 'IN THE GAME', 'Scan, find the space, pass.')
    t0, t1 = c.span(22, 24)
    clip('08-game', t0, t1, 'game', [(t0, 0.0), (W(22, 'swung'), mg['swing']), (W(22, 'drifted'), mg['catch'] - 0.1),
                                     (W(23, 'time'), mg['catch'] + 0.15), (W(24, 'pass'), mg['corner']), (t1 - 0.2, mg['shot_in'] + 0.3)],
         [key(t0, CAM_GAME), key(W(22, 'drifted'), CAM_RW), key(t1, push(CAM_RW, 0.96), 'linear')],
         markers(t0, t1) + c.passes('game', 0, 99, t0, t1) + [ring('X5', W(22, 'corner') - 0.1, W(24, 'pass'), RED, 1.0, True),
                                                            glow(6.6, 1.5, W(23, 'Space'), t1, 1.4), ring('O5', W(24, 'pass') - 0.1, t1, GOLD, 1.0, True)])
    item('caption', S(22), W(23, 'Space') - 0.1, text='THE CORNER DEFENDER DRIFTED INTO THE PAINT', tone='white')
    item('caption', W(23, 'Space'), W(24, 'So') - 0.1, text='SPACE: THE CORNER · TIME: HE IS FAR AWAY')
    item('caption', W(24, 'So'), t1, text='PASS BEFORE THE DEFENSE RECOVERS')

    # ===================================================================================== 9 SUMMARY
    c.chapter(9, 25, 'SUMMARY', 'Scan. Ask. Act.')
    t0, t1 = c.span(25, 27)
    c.mv('game', DUR['game'], DUR['game'], t0, t1, same(CAM_SUM, t0, t1, 0.96), markers(t0, t1), sid='09-sum')
    item('summary', t0 + 0.1, t1 + 0.2, heading='READING THE GAME', items=[
        {'text': 'SCAN BEFORE YOU CATCH', 'at': r3(W(25, 'Scan') - 0.1)},
        {'text': 'WHERE IS THE SPACE?', 'at': r3(W(25, 'Where') - 0.1)},
        {'text': 'HOW MUCH TIME?', 'at': r3(W(26, 'How') - 0.1)},
        {'text': 'WHO IS FREE?', 'at': r3(W(26, 'Who') - 0.1)},
        {'text': 'NOBODY FREE: MOVE THE BALL', 'at': r3(W(27, 'nobody') - 0.1)}])

    # ===================================================================================== 10 CHECK YOURSELF
    c.chapter(10, 28, 'CHECK YOURSELF', 'One question.')
    t0, t1 = c.span(28, 29)
    clip('10-q', t0, t1, 'game', [(t0, 0.3), (W(28, 'closing'), mg['catch']), (t1, mg['catch'] + 0.0001)], same(CAM_RW, t0, t1),
         markers(t0, t1) + [ring('O2', S(28), t1, GOLD, 1.0), ring('X5', W(28, 'corner') - 0.1, t1, RED, 1.0, True)])
    item('name', W(29, 'Where'), t1, text='WHERE IS THE SPACE?', sub='and who is free?', kicker='QUICK CHECK', tone='white')
    t0, t1 = seg(30)
    clip('10-a', t0, t1, 'game', [(t0, mg['catch']), (t1 - 0.3, mg['shot_in'] + 0.3)], same(CAM_RW, t0, t1),
         markers(t0, t1) + c.passes('game', 2, 99, t0, t1) + [glow(6.6, 1.5, t0, t1, 1.4), ring('O5', t0, t1, GOLD, 1.0, True)])
    item('verdict', max(t0 + 0.1, S(30) - 0.3), t1, kind='correct', label='ANSWER', hold=1.2)
    item('caption', S(30), t1, text='THE CORNER · THE CORNER PLAYER IS FREE')


if __name__ == '__main__':
    main(LES, body)
