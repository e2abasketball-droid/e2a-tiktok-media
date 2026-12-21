#!/usr/bin/env python3
"""E2A LEARN N06 - Guarding the Ball: Stance, Cushion and Containment (E2AL-N06, Level 1). 16:9, E2ALearn.
Edit system: ../E2AL-N03/_gen5.py. Script: script.json (= N06_FINAL.md). PLACEHOLDER timing until the take exists.

  python3 learn/episodes/E2AL-N06/_gen.py --out /tmp/v005les2/n06-props.json --meta learn/episodes/E2AL-N06/meta.json
"""
import os, sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, '..', 'E2AL-N03'))
from _gen5 import (Lesson, main, key, push, same, region_cam, markers, ring, pin, glow, path, r3,  # noqa: E402
                   CAM_MAIN, CAM_LEFT, CAM_SUM, CAM_TOP, CAM_INTRO, CAM_GAME, GOLD, WHITE, RED)

PLAYS = {'stance': 'e2al16-stance', 'reach': 'learn-n06-reach', 'foot': 'e2al16-footwork', 'shooter': 'e2al16-shooter',
         'driver': 'e2al16-driver', 'infl': 'e2al16-influence', 'overrun': 'e2al16-m-overrun', 'upright': 'e2al16-m-upright',
         'game': 'learn-n06-game'}
CHAPTERS = ['The concept', 'The problem', 'What it looks like', 'How to do it', 'Key details', 'Direction',
            'Common mistakes', 'In the game', 'Summary', 'Check yourself']
LES = Lesson(D, PLAYS, 'e2al-n06-guarding-the-ball', 'E2A LEARN N06 - Guarding the Ball: Stance, Cushion and Containment', CHAPTERS,
             dict(kicker='E2A LEARN  ·  LEVEL 1  ·  INDIVIDUAL DEFENSE', title=['GUARDING THE BALL', 'STANCE · CUSHION · CONTAIN'],
                  sub='Keep the ball in front. The other four can stay home.', code='E2AL-N06'))
CAM_TOPC = region_cam(-4.2, 4.2, 4.0, 11.6, pitch=34)        # the top: on-ball 1-on-1 inside the 5 v 5
CAM_RW = region_cam(-1.6, 7.3, 1.5, 10.6, pitch=36)          # coach right wing (helpkit O2 side)
CAM_LW = region_cam(-7.3, 1.6, 1.5, 10.6, pitch=36)          # coach left wing (helpkit O3 side)
CAM_LOW = {**CAM_TOPC, 'pitch': 18, 'dist': round(CAM_TOPC['dist'] * 0.82, 3)}


def body(c):
    S, W, seg, item, clip, M, DUR = c.S, c.W, c.seg, c.item, c.clip, c.M, c.DUR
    ms, mr, mfw, msh, mdr, mi, mo, mu, mg = (M[k] for k in ('stance', 'reach', 'foot', 'shooter', 'driver', 'infl', 'overrun', 'upright', 'game'))

    # ===================================================================================== 1 THE CONCEPT
    c.chapter(1, 0, 'THE CONCEPT', 'One player starts the defense.')
    t0, t1 = 0.0, seg(2)[1]
    clip('01-open', t0, t1, 'stance', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (W(1, 'beaten'), ms['jab']), (t1 - 0.2, ms['swing'])],
         [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_TOPC)], markers(S(0) - 0.4, t1) + [ring('X1', S(0), t1, GOLD, 1.0)])
    item('caption', S(0), seg(0)[1], text='KEEP THE BALL IN FRONT')
    item('point', S(2) - 0.4, t1, heading='Guarding the ball', side='left', items=[
        {'text': 'Stance', 'at': r3(W(2, 'Stance') - 0.05)}, {'text': 'Distance', 'at': r3(W(2, 'distance') - 0.05)},
        {'text': 'Footwork', 'at': r3(W(2, 'footwork') - 0.05)}, {'text': 'Direction', 'at': r3(W(2, 'direction') - 0.05)}])

    # ===================================================================================== 2 THE PROBLEM
    c.chapter(2, 3, 'THE PROBLEM', 'One reach, a team problem.')
    t0, t1 = c.span(3, 5)
    clip('02-reach', t0, t1, 'reach', [(t0, 0.2), (W(3, 'reaches'), mr['reach']), (W(3, 'attacks'), mr['drive'] + 0.2), (W(4, 'teammate'), mr['help']),
                                       (W(4, 'pass'), mr['kick']), (t1 - 0.2, mr['shot_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + c.passes('reach', 0, 99, t0, t1) + [ring('X1', S(3), W(4, 'teammate'), RED, 1.0, True),
                                                             ring('X2', W(4, 'teammate') - 0.1, W(4, 'pass') + 0.5, RED, 1.0, True),
                                                             ring('O2', W(4, 'open') - 0.1, t1, GOLD, 1.0, True)])
    item('caption', S(3), W(4, 'Now') - 0.1, text='TOO CLOSE · HE REACHES', tone='red')
    item('caption', W(4, 'Now'), t1, text='A TEAMMATE MUST HELP · HIS MAN IS OPEN', tone='white')

    # ===================================================================================== 3 WHAT IT LOOKS LIKE
    c.chapter(3, 6, 'WHAT IT LOOKS LIKE', 'The line and the cushion.')
    t0, t1 = c.span(6, 8)
    clip('03-line', t0, t1, 'stance', [(t0, 0.6), (W(7, 'cushion'), 0.6001), (t1, ms['jab'] + 0.4)], [key(t0, CAM_TOP), key(t1, push(CAM_TOP, 0.9), 'linear')],
         markers(t0, t1) + [path([(0.0, 8.7), (0.0, 1.9)], W(7, 'line') - 0.2, t1, GOLD, 'O1'), ring('X1', W(7, 'cushion') - 0.2, t1, GOLD, 1.25)],
         [pin('X1', "ARM'S LENGTH", W(8, 'arm\'s') - 0.1, t1, 'gold')], maxv=0.3)
    item('caption', S(6), W(7, 'The') - 0.1, text='BETWEEN THE BALL AND THE BASKET')
    item('caption', W(7, 'The'), t1, text="CUSHION · ABOUT ONE ARM'S LENGTH")

    # ===================================================================================== 4 HOW TO DO IT
    c.chapter(4, 9, 'HOW TO DO IT', 'Stance, hands, slide.')
    t0, t1 = c.span(9, 10)
    clip('04-stance', t0, t1, 'stance', [(t0, 0.6), (W(10, 'slide'), ms['drive']), (t1, ms['drive'] + 1.2)], same(CAM_LOW, t0, t1),
         markers(t0, t1) + [ring('X1', S(9), t1, GOLD, 1.0)], maxv=0.6)
    item('point', S(9) - 0.2, t1, heading='Balanced stance', side='left', items=[
        {'text': 'Feet wider than the shoulders', 'at': r3(W(9, 'Feet') - 0.05)}, {'text': 'Knees bent, back straight', 'at': r3(W(9, 'Knees') - 0.05)},
        {'text': 'One hand up, one hand low', 'at': r3(W(10, 'One') - 0.05)}, {'text': 'Slide with the dribbler', 'at': r3(W(10, 'slide') - 0.05)}])
    t0, t1 = c.span(11, 12)
    clip('04-slide', t0, t1, 'foot', [(t0, mfw['slide'] - 0.2), (W(12, 'changes'), mfw['explode'] - 0.1), (t1, mfw['slide2'] + 0.6)], same(CAM_TOPC, t0, t1),
         markers(t0, t1) + [ring('X1', t0, t1, GOLD, 1.0)], maxv=0.7)
    item('caption', S(11), W(12, 'When') - 0.1, text='PUSH OFF THE FAR FOOT · NEVER CROSS')
    item('caption', W(12, 'When'), t1, text='CHANGE OF DIRECTION → DROP-STEP, SLIDE')

    # ===================================================================================== 5 KEY DETAILS
    c.chapter(5, 13, 'KEY DETAILS', 'Cushion, eyes, legal position.')
    t0, t1 = seg(13)
    tm = r3(W(13, 'Against', 1) - 0.2)
    clip('05-shooter', t0, tm, 'shooter', [(t0, msh['catch'] - 0.6), (tm, msh['arrive'] + 0.5)], same(CAM_LW, t0, tm),
         markers(t0, tm) + [ring('X3', t0, tm, GOLD, 1.0)])
    item('name', W(13, 'Against'), tm, text='GOOD SHOOTER', sub='→ play closer', kicker='CUSHION', tone='gold')
    clip('05-driver', tm, seg(14)[1], 'driver', [(tm, mdr['catch'] - 0.6), (seg(14)[1], mdr['drive'] + 0.9)], same(CAM_RW, tm, seg(14)[1]),
         markers(tm, seg(14)[1]) + [ring('X2', tm, seg(14)[1], GOLD, 1.0)])
    item('name', tm + 0.2, t1, text='FAST DRIVER', sub='→ one more step', kicker='CUSHION', tone='gold')
    item('caption', S(14), seg(14)[1], text='HEAD LEVEL')
    t0, t1 = seg(15)
    clip('05-hips', t0, t1, 'foot', [(t0, mfw['explode'] - 0.8), (t1, mfw['run'] + 0.5)], same(push(CAM_TOPC, 0.85), t0, t1),
         markers(t0, t1), [pin('O1', 'HIPS', W(15, 'hips') - 0.1, t1, 'gold')], maxv=0.5)
    item('caption', S(15), t1, text='WATCH CHEST AND HIPS, NOT THE BALL')
    t0, t1 = c.span(16, 17)
    clip('05-legal', t0, t1, 'stance', [(t0, ms['drive']), (t1 - 0.2, ms['swing'])], same(CAM_TOPC, t0, t1), markers(t0, t1) + [ring('X1', t0, t1, GOLD, 1.0)])
    item('name', S(16), t1, text='LEGAL GUARDING POSITION', sub='FIBA Art. 33 · move to keep it · no late jump, no push', kicker='THE RULE', tone='white')

    # ===================================================================================== 6 DIRECTION
    c.chapter(6, 18, 'DIRECTION', 'Show him one side.')
    t0, t1 = seg(18)
    clip('06-force', t0, t1, 'infl', [(t0, mi['catch'] - 0.4), (t1, mi['lowman'] + 0.4)], same(CAM_RW, t0, t1),
         markers(t0, t1) + [ring('X2', t0, t1, GOLD, 1.0)])
    item('caption', S(18), t1, text='TOWARD THE SIDELINE AND BASELINE')
    t0, t1 = seg(19)
    clip('06-stop', t0, t1, 'driver', [(t0, mdr['drive']), (W(19, 'stops'), mdr['pickup']), (t1, mdr['pickup'] + 0.8)], same(CAM_RW, t0, t1),
         markers(t0, t1) + [ring('X2', W(19, 'stops') - 0.1, t1, GOLD, 1.0, True)])
    item('caption', S(19), W(19, 'If') - 0.1, text='SHOW HIM ONE SIDE')
    item('caption', W(19, 'If'), t1, text='DRIBBLE STOPPED → CLOSE THE SPACE')
    t0 = seg(20)[0]
    tm = r3(W(20, 'If') - 0.2)
    clip('06-dead', t0, tm, 'driver', [(t0, mdr['pickup'] + 0.8), (tm, mdr['out_c'] + 0.2)], same(CAM_RW, t0, tm),
         markers(t0, tm) + c.passes('driver', 1, 99, t0, tm))
    item('caption', S(20), tm, text='NO DRIBBLE LEFT: SHOOT OR PASS', tone='white')
    t1 = seg(21)[1]
    clip('06-run', tm, t1, 'foot', [(tm, mfw['explode'] - 0.2), (W(21, 'Turn'), mfw['run']), (t1, mfw['slide2'] + 0.5)], same(CAM_TOPC, tm, t1),
         markers(tm, t1) + [ring('X1', tm, t1, GOLD, 1.0, True)], maxv=0.7)
    item('caption', W(20, 'If'), t1, text='BEATEN? TURN AND RUN · THE HELP IS COMING')

    # ===================================================================================== 7 COMMON MISTAKES
    c.chapter(7, 22, 'COMMON MISTAKES', 'Three habits to fix.')
    c.mistake(22, 1, 'REACHING FOR THE BALL', 'reach', 0.4, same(CAM_MAIN, *seg(22)), [ring('X1', S(22), seg(22)[1], RED, 1.0, True)])
    c.mistake(23, 2, 'TOO FAST, TOO CLOSE · ONE STEP BEATS HIM', 'overrun', mo['skip_c'] - 0.4, same(CAM_LW, *seg(23)),
              [ring('X3', S(23), seg(23)[1], RED, 1.0, True)])
    c.mistake(24, 3, 'STANDING STRAIGHT UP', 'upright', mu['jab'] - 0.4, same(CAM_TOPC, *seg(24)), [ring('X1', S(24), seg(24)[1], RED, 1.0, True)])

    # ===================================================================================== 8 IN THE GAME
    c.chapter(8, 25, 'IN THE GAME', 'Keep it in front.')
    t0, t1 = c.span(25, 28)
    clip('08-game', t0, t1, 'game', [(t0, 0.0), (W(25, 'cushion'), 0.5), (W(26, 'slide'), mg['slide'] + 0.6), (W(26, 'crossover'), mg['drop'] + 0.1),
                                     (W(27, 'picks'), mg['pickup']), (W(27, 'difficult'), mg['out']), (t1 - 0.2, DUR['game'])],
         [key(t0, CAM_GAME), key(W(26, 'He'), CAM_TOPC), key(t1, push(CAM_TOPC, 0.96), 'linear')],
         markers(t0, t1) + c.passes('game', 0, 99, t0, t1) + [ring('X1', S(25), t1, GOLD, 1.0), glow(5.6, 8.0, W(26, 'sideline') - 0.2, W(27, 'difficult'), 1.6)])
    item('caption', S(25), W(26, 'He') - 0.1, text="ARM'S LENGTH · LOW STANCE", tone='white')
    item('caption', W(26, 'He'), W(27, 'The') - 0.1, text='MIDDLE CLOSED → SLIDE · DROP-STEP · SLIDE')
    item('caption', W(27, 'The'), t1, text='PICK-UP → CLOSE THE SPACE, HANDS UP')

    # ===================================================================================== 9 SUMMARY
    c.chapter(9, 29, 'SUMMARY', 'Line. Cushion. Slide.')
    t0, t1 = c.span(29, 31)
    c.mv('game', DUR['game'], DUR['game'], t0, t1, same(CAM_SUM, t0, t1, 0.96), markers(t0, t1), sid='09-sum')
    item('summary', t0 + 0.1, t1 + 0.2, heading='GUARDING THE BALL', items=[
        {'text': 'GUARD THE BALL-TO-BASKET LINE', 'at': r3(W(29, 'Guard') - 0.1)},
        {'text': "ARM'S LENGTH · LOW, BALANCED", 'at': r3(W(29, 'Stand') - 0.1)},
        {'text': 'SLIDE · NEVER CROSS · DROP-STEP', 'at': r3(W(30, 'Slide') - 0.1)},
        {'text': 'WATCH THE HIPS', 'at': r3(W(30, 'Watch') - 0.1)},
        {'text': 'BEATEN? RUN, RECOVER, TRUST THE HELP', 'at': r3(W(31, 'if') - 0.1)}])

    # ===================================================================================== 10 CHECK YOURSELF
    c.chapter(10, 32, 'CHECK YOURSELF', 'One question.')
    t0, t1 = c.span(32, 33)
    clip('10-q', t0, t1, 'foot', [(t0, mfw['explode'] - 0.6), (W(32, 'half'), mfw['explode'] + 0.25), (t1, mfw['explode'] + 0.2501)], same(CAM_LEFT, t0, t1),
         markers(t0, t1) + [ring('X1', W(32, 'half') - 0.2, t1, RED, 1.0, True)])
    item('name', W(33, 'Do'), t1, text='REACH OR RUN?', sub='he is half a step past you', kicker='QUICK CHECK', tone='white')
    t0, t1 = seg(34)
    clip('10-a', t0, t1, 'foot', [(t0, mfw['explode'] + 0.25), (t1 - 0.3, mfw['slide2'] + 0.8)], same(CAM_TOPC, t0, t1),
         markers(t0, t1) + [ring('X1', t0, t1, GOLD, 1.0, True)])
    item('verdict', max(t0 + 0.1, S(34) - 0.3), t1, kind='correct', label='ANSWER', hold=1.2)
    item('caption', S(34), t1, text='TURN AND RUN · GET BACK IN FRONT')


if __name__ == '__main__':
    main(LES, body)
