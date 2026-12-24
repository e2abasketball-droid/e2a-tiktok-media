#!/usr/bin/env python3
"""E2A COACHING LAB 001 V002 - the film: shots, cameras, floor graphics, titles, subtitles (times = film seconds = seconds of the voice).

    python3 template/tactical/episodes/coachinglab/cl001v2/plays.py                       # the five plays
    python3 tools/gev2/bodies.py cl2-hook cl2-space cl2-early cl2-rep cl2-2v1 --out DIR   # bodies and ball
    GEV2_ANIM=DIR python3 .../film.py --out master.json [--mix mix.wav] [--srt x.srt] [--clean]
    cd template && node scripts/gev2-export.mjs master.json out.mp4 --preset reel --serve <bundle>

PROBLEM 0-4.4 | SETUP 4.4-10.9 | HOW TO RUN IT 10.9-15.6 | WHAT TO CORRECT 15.6-31.4 | PROGRESSION 31.4-44 | TAKEAWAY 44-49.8
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
from gev2.pieces.coaching_lab import Lab  # noqa: E402
from gev2.pieces.upgrade import upgrade  # noqa: E402

PEOPLE = {1: ('c1', 'O'), 2: ('c2', 'O'), 3: ('c3', 'O'), 4: ('c9', 'X'), 5: ('c5', 'X'), 6: ('c4', 'O'), 7: ('c7', 'O'), 8: ('c12', 'O')}
END, CARD = 49.8, 47.3
SUBS = ['Coaches, your team keeps wasting', 'three-on-two advantages?', 'Run this drill.', 'Start at half court.', 'Three attackers spread wide\nacross three lanes.', 'Two defenders,', 'one up top, one at the rim.',
        'Let them attack live,', "but don't just watch the shot;", 'watch how they create it.', 'First, check the spacing.', 'If a wing drifts toward the ball,', 'stop and reset the rep.', 'Next, watch the pass.', 'Too early?',
        "You've just given the defense\ntime to recover.", 'Make your ball handler attack', 'until a defender commits,', 'then pass.', 'Find the open man and finish.', 'Now make it continuous.', 'The two defenders grab the ball',
        'and attack the other basket.', 'Your passer sprints back alone.', 'Two on one.', 'Same rule:', 'commit the defender, then pass.', 'Your wings stay\nand defend the next three.', "Don't just count baskets;", 'reward the right decisions.',
        'Save this drill\nfor your next practice.']
SUBTEXT = {'baskets;': 'baskets.', 'shot;': 'shot,', 'attackers spread': 'attackers, spread', 'back alone': 'back, alone', 'commits,': 'commits,', 'live,': 'live.', "but don't": "But don't", 'watch how': 'watch how', 'reward the': 'Reward the', 'defenders,\n': 'defenders,'}


def build(anim, tier=None):
    words = json.load(open(f'{HERE}/voice/words-stt.json'))
    L = Lab('E2A-CL-001-V002', PEOPLE, anim, words, tier)
    H, S, E, R, C = (L.play('cl2-' + k) for k in ('hook', 'space', 'early', 'rep', '2v1'))
    five = ['O1', 'O2', 'O3', 'X2', 'X5']
    ring = lambda ids, state, a, z, **k: {'painter': 'playerRing', 'args': {'ids': ids, 'state': state}, 'clip': [a, z], 'in': 0.2, 'out': 0.2, **k}
    who = lambda shot, a, z, *items: L.layer('roles', a, z, shot=shot, items=[{'text': t, 'on': on, 'from': round(at - a, 2)} for t, on, at in items])      # words over the players, drawn on the finished picture
    trail = lambda a, z: {'fx': 'trail', 'args': {}, 'clip': [a, z]}

    # ------------------------------------------------------------------ PROBLEM
    m = H.M
    stop = m['FORCED'] - 0.03
    frozen = L.see(H, ['O1', 'O2', 'X2', 'X5'], [stop], -84, 78, 32, (0.05, 0.08, 0.4, 0.24), rim=False)
    L.shot('hook', 0, H, stop - 2.05, [('run', stop, 1.0)], None, 'social', 'he drives straight into two defenders, the camera runs beside him',
           run={'need': [(0, {'ids': ['O1', 'X2'], 'rim': False, 'safe': (0.1, 0.1, 0.36, 0.26), 'rest': 0.3})], 'yaw': [(0, -62), (1.4, -74)], 'pitch': [(0, 78)], 'fov': [(0, 34)], 'look': 0.3})
    # the cut jumps over his gather (0.2 s in which the ball reaches his hands on its own)
    L.shot('wasted', 1.58, H, stop - 0.2, [('run', stop, 0.44), ('hold', None)], frozen, 'social', 'the picture stops and shows who was alone', push=0.03, people={'O3': None}, allow=['line', 'angle', 'replay'],
           floor=[ring(['O2'], 'open', 2.1, 3.36)], calm=[{'clip': [2.05, 3.36], 'players': ['O1', 'O2', 'X2', 'X5'], 'k': 0.6, 'in': 0.5, 'out': 0.0}])
    L.title(-0.6, 3.3, ['Wasted', '*advantage*'], size=160)
    who('wasted', 2.2, 3.36, ('Open', 'O2', 2.2))
    mk = R.make
    L.shot('promise', 3.36, R, mk - 0.98, [('run', mk + 0.1, 1.0)], None, 'social', 'the answer in one second: the same drill, a lay-up with nobody there',
           run={'need': [(0, {'ids': ['O3'], 'rim': True, 'safe': (0.1, 0.1, 0.27, 0.16), 'rest': 0.3})], 'yaw': [(0, -34), (1.1, -26)], 'pitch': [(0, 62)], 'fov': [(0, 33)]}, allow=['line', 'angle', 'replay'], again='a look ahead')
    L.title(3.4, 4.38, ['Run this *drill*'], size=168)

    # ------------------------------------------------------------------ SETUP
    court = L.see(R, ['O1', 'O2', 'O3', 'X2', 'X5'], [0.2], 0, 13, 36, 'full', extra=[(-7.5, 0, 0), (7.5, 0, 0), (-7.5, 28, 0), (7.5, 28, 0)])
    line = L.see(R, ['O1', 'O2', 'O3'], [0.5, 2.0], 0, 47, 32, 'title', extra=[(0, 8.2, 0)])
    line2 = L.see(R, ['O1', 'O2', 'O3'], [0.5, 2.0], 0, 52, 32, 'title', extra=[(0, 9.0, 0)])
    down = L.see(R, ['O1', 'O2', 'O3'], [0.3, 1.4], 0, 28, 33, 'title', extra=[(0, 9.5, 0)])
    L.shot('court', 4.42, R, 0.25, [('run', 5.0, 1.0)], court, 'tactical', 'the whole floor first, then down to the line where the drill starts', role='aerial', whole=True, push=0.0,
           legs=[(0.1, 1.2, down)], floor=[ring(['O1', 'O2', 'O3'], 'attacker', 4.75, 5.62)])
    row = L.see(R, ['O1', 'O2', 'O3'], [1.5, 2.6], -66, 79, 34, 'title')
    row2 = L.see(R, ['O1', 'O2', 'O3'], [1.5, 2.6], -52, 76, 34, 'title')
    L.shot('three', 5.62, R, 1.45, [('run', 5.0, 1.0)], row2, 'social', 'the three attackers on the half-court line, ball in the middle', legs=[(0, 1.2, row)], floor=[ring(['O1', 'O2', 'O3'], 'attacker', 5.75, 6.62)], allow=['angle', 'line'])
    L.shot('lanes', 6.62, R, 2.45, [('run', 5.0, 1.0)], line, 'tactical', 'three lanes, wide', legs=[(0, 1.8, line2)], floor=[lanes([5.75, 0.0, -5.75], 6.75, 8.35)])
    L.title(4.5, 5.6, ['Full *court*'], size=190)
    L.title(5.68, 8.3, ['3 *attackers*'], size=190)
    two = L.see(R, ['X2', 'X5'], [2.0, 3.0], 44, 69, 32, (0.08, 0.13, 0.4, 0.26))
    two2 = L.see(R, ['X2', 'X5'], [2.0, 4.0], 34, 68, 32, (0.08, 0.13, 0.4, 0.26))
    L.shot('tandem', 8.35, R, 1.6, [('run', 5.0, 1.0)], two, 'social', 'who defends and where: one at the top, one at the rim', legs=[(0, 2.6, two2)],
           floor=[ring(['X2'], 'defender', 9.05, 9.95)], again='same picture, now the defence', allow=['replay'])
    L.title(8.42, 10.9, ['2 *defenders*'], size=190)
    who('tandem', 9.3, 10.92, ('Top', 'X2', 9.3), ('Rim', 'X5', 10.0))

    # ------------------------------------------------------------------ HOW TO RUN IT: one live rep
    m = R.M
    go = m['start']
    L.shot('live', 10.95, R, go - 0.12, [('run', go + 3, 1.0)], None, 'social', 'the rep starts: the camera runs with the ball', run={'need': [(0, {'ids': ['O1'], 'rim': False, 'safe': (0.16, 0.16, 0.33, 0.27), 'rest': 0.2})],
           'yaw': [(0, 24), (2.0, 10)], 'pitch': [(0, 74), (2.0, 70)], 'fov': [(0, 40)], 'look': 0.35}, allow=['angle', 'line'])
    L.title(10.95, 12.95, ['Attack the', '*advantage*'], size=168)
    p1, p2 = m['pass1'], m['pass2']
    a = L.see(R, ['O1', 'O2', 'X2', 'X5'], [p1 - 0.1, p1 + 0.5, p1 + 1.0], 40, 63, 32, 'low')
    L.shot('live2', 13.0, R, p1 - 0.12, [('run', p1 + 2.0, 1.0)], a, 'tactical', 'the first pass and who has to move because of it', push=0.03, fx=[trail(13.0, 13.95)])
    L.shot('live3', 13.95, R, p2 - 0.04, [('run', mk + 0.4, 1.25)], None, 'social', 'the extra pass and the lay-up', run={'need': [(0, {'ids': ['O2', 'O3', 'X5'], 'rim': True, 'safe': (0.07, 0.07, 0.18, 0.27), 'rest': 0.2}), (0.75, {'ids': ['O3', 'X5'], 'rim': True, 'safe': (0.07, 0.07, 0.16, 0.25), 'rest': 0.2})],
           'yaw': [(0, 34), (1.5, 20)], 'pitch': [(0, 62), (1.5, 66)], 'fov': [(0, 33)]}, fx=[trail(13.95, 14.85)], again='the lay-up of the opening, now from the pass on', allow=['replay', 'angle', 'line'])

    # ------------------------------------------------------------------ CORRECT 1: spacing
    m, tight = S.M, S.M['tight'] + 0.12
    top = L.see(R, ['O1', 'O2', 'O3', 'X2'], [go + 0.6, go + 1.7], 0, 24, 31, 'title')
    L.shot('space0', 15.6, R, go + 0.15, [('run', go + 3, 0.95)], top, 'tactical', 'what the coach wants to see: three lanes', role='aerial', floor=[{'painter': 'spacingGrid', 'args': {'ids': ['O1', 'O2', 'O3'], 'numbers': False}, 'clip': [16.15, 17.3], 'in': 0.2, 'out': 0.0}], again='the start of the rep from above', allow=['replay', 'angle'])
    L.title(15.66, 17.28, ['Check the', '*spacing*'], size=168)
    sp = L.see(S, ['O1', 'O2', 'X2'], [tight - 1.4, tight], 18, 58, 30, 'title')
    sp2 = L.see(S, ['O1', 'O2', 'X2'], [tight - 0.3, tight], 10, 57, 29, (0.11, 0.11, 0.3, 0.27))
    L.shot('space', 17.3, S, tight - 1.48, [('run', tight, 1.0), ('hold', None)], sp, 'tactical', 'the wing drifts to the ball: one defender guards two people', legs=[(0.2, 2.1, sp2)],
           floor=[ring(['O2'], 'error', 18.2, 19.68)],
           calm=[{'clip': [18.75, 19.68], 'players': ['O1', 'O2', 'X2'], 'k': 0.6, 'in': 0.5, 'out': 0.0}])
    L.title(17.75, 19.04, ['Too *close*'], size=190, join='out')
    L.title(19.04, 20.65, ['Stop. *Reset.*'], size=190, join='in')
    wide = L.see(R, ['O1', 'O2', 'O3', 'X2'], [0.5, go + 0.9], 14, 53, 30, 'title')
    L.shot('reset', 19.68, R, go - 0.15, [('run', go + 3, 1.0)], wide, 'tactical', 'the rep again with the wings in their lanes', floor=[lanes([5.75, -5.75], 19.72, 20.72, 0.0)], again='the start again, wide', allow=['replay', 'angle'])

    # ------------------------------------------------------------------ CORRECT 2: the pass. Error and answer from one camera
    m = E.M
    e1 = m['pass1']
    READ = L.see(E, ['O1', 'O2', 'X2', 'X5'], [e1 - 0.8, e1, e1 + 0.6], 26, 59, 31, 'title')
    late = L.see(E, ['O2', 'X2', 'X5'], [e1 + 0.6, m['X4_DROP'], m['X5_SET'] - 0.1], 14, 57, 31, 'title')
    L.shot('early', 20.72, E, e1 + 0.02 - 1.36, [('run', e1 + 0.02, 0.82)], READ, 'tactical', 'the ball handler comes up the floor, both defenders are still at home', push=0.05, people={'O4': None, 'O5': None, 'X1': None})
    gap = L.see(E, ['O1', 'X2'], [e1], 62, 73, 31, 'title')
    gap2 = L.see(E, ['O1', 'X2'], [e1], 54, 72, 30, 'title')
    L.shot('gap', 22.36, E, e1 - 0.1, [('run', e1 + 0.02, 0.6), ('hold', None)], gap, 'social', 'the mistake: the ball leaves while the defender is still a long step away', legs=[(0, 0.95, gap2)], floor=[ring(['O1'], 'error', 22.42, 23.3)], again='the same moment from the floor', allow=['replay', 'line', 'angle'])
    L.shot('early2', 23.3, E, e1, [('run', e1 + 4, 1.15)], late, 'tactical', 'both defenders arrive in time: the advantage is gone', push=0.03, floor=[ring(['X2', 'X5'], 'defender', 23.9, 25.35)], again='what the early pass does', allow=['replay', 'angle', 'line'])
    L.title(20.78, 22.2, ['Watch the *pass*'], size=168)
    L.title(22.36, 25.3, ['Too *early*'], size=210)
    m = R.M
    c0 = m['X4_SET']
    L.shot('again', 25.35, R, c0 - 1.3, [('run', c0, 0.84)], READ, 'tactical', 'the same start under the same camera: this time he keeps the ball', push=0.05, people={'O4': None, 'O5': None, 'X1': None}, floor=[ring(['O1'], 'handler', 25.45, 26.9)], again='same start, right decision', allow=['replay'])
    L.title(25.42, 26.9, ['Attack the *defender*'], size=168)
    duel = L.see(R, ['O1', 'X2'], [c0 - 0.5, c0, c0 + 0.15], -64, 76, 30, 'hero')
    duel2 = L.see(R, ['O1', 'X2'], [c0 - 0.1, c0 + 0.15], -52, 74, 30, 'hero')
    L.shot('commit', 26.95, R, c0 - 0.62, [('run', c0 + 0.1, 0.62), ('hold', None)], duel, 'social', 'the moment the coach waits for: the defender steps up to the ball', legs=[(0, 1.4, duel2)], floor=[ring(['X2'], 'defender', 27.55, 28.3)], again='the same step from the floor', allow=['replay', 'line', 'angle', 'contact'])
    L.title(27.0, 28.28, ['Commit the', '*defender*'], size=168)
    lay = L.see(R, ['O1', 'O2', 'X2'], [p1, p1 + 0.5, p1 + 0.95], 40, 66, 32, (0.07, 0.11, 0.27, 0.26))
    L.shot('open', 28.3, R, p1 - 0.12, [('run', p1 + 3, 1.0)], lay, 'social', 'now the pass: the receiver is alone', floor=[ring(['O2'], 'open', 28.35, 29.35)], again='the pass with its reason', allow=['replay', 'angle', 'line'])
    L.title(28.36, 29.4, ['Open *pass*'], size=210)
    x = L.see(R, ['O2', 'O3', 'X5'], [p2 - 0.35, p2 + 0.4], 12, 50, 29, 'title', rim=True)
    L.shot('help', 29.35, R, p2 - 0.18, [('run', p2 + 3, 1.0)], x, 'tactical', 'the last defender has left the rim: the next man is alone', floor=[ring(['O3'], 'open', 29.45, 30.3)], again='the second pass from above', allow=['replay', 'angle'])
    L.shot('finish', 30.3, R, mk - 0.98, [('run', mk + 0.5, 1.0)], None, 'social', 'the advantage ends in a lay-up', run={'need': [(0, {'ids': ['O3'], 'rim': True, 'safe': (0.1, 0.1, 0.28, 0.2), 'rest': 0.3})], 'yaw': [(0, -58), (1.1, -44)], 'pitch': [(0, 70)], 'fov': [(0, 36)]},
           again='the finish from the other side', allow=['replay', 'angle', 'line'])
    L.title(29.38, 31.3, ['Open *finish*'], size=190)

    # ------------------------------------------------------------------ PROGRESSION: 2 on 1 to the other basket
    m = C.M
    s = m['start']
    L.shot('grab', 31.4, C, 0.05, [('run', 3.0, 1.0)], None, 'social', 'the two defenders have the ball: they are the attack now', whole=True, run={'need': [(0, {'ids': ['O2'], 'ball': True, 'safe': (0.2, 0.2, 0.36, 0.27), 'rest': 0.2})], 'yaw': [(0, 150), (1.3, 168)], 'pitch': [(0, 76)], 'fov': [(0, 38)]}, floor=[ring(['O2'], 'attacker', 31.6, 32.7)], allow=['line', 'angle'])
    L.title(31.42, 33.66, ['Make it', '*continuous*'], size=178, join='out')
    bird = L.see(C, ['O2', 'O5', 'X1'], [1.1], 2, 30, 32, 'title', extra=[(0, 15, 0)])
    bird2 = L.see(C, ['O2', 'O5', 'X1'], [1.3], 8, 50, 32, 'title', extra=[(0, 9.5, 0)])
    way = lambda i, a, z: {'painter': 'ghostRoute', 'args': {'id': i, 'from': s, 'to': m['BH_STOP'] - 0.4, 'k': 2.4, 'solid': True}, 'clip': [a, z], 'in': 0.2, 'out': 0.2}
    L.shot('flip', 32.7, C, 1.1, [('run', 1.3, 1.0), ('hold', 2.05), ('run', 6.0, 1.0)], bird, 'tactical', 'the whole floor: who attacks, where they go, who is alone in front of them', role='aerial', legs=[(0.0, 1.25, bird2)], whole=True, push=0.0, people={'O1': None, 'X4': None, 'X5': None},
           floor=[way('O2', 33.6, 35.7), way('O5', 33.75, 35.7)], again='the same second from above', allow=['replay', 'angle', 'line'])
    L.title(33.66, 35.8, ['Defenders *attack*'], size=168, join='in')
    who('flip', 34.0, 35.75, ('#4 attacks', 'O2', 34.0), ('#5 attacks', 'O5', 34.2), ('#1 alone', 'X1', 34.75))
    L.shot('passer', 35.88, C, 1.75, [('run', 5.0, 1.0)], None, 'social', 'the man who passed is the only one back', run={'need': [(0, {'ids': ['X1'], 'ball': False, 'safe': (0.14, 0.14, 0.33, 0.27), 'rest': 0.2})], 'yaw': [(0, 48), (2.1, 30)], 'pitch': [(0, 72), (2.1, 68)], 'fov': [(0, 40)], 'look': 0.35},
           floor=[ring(['X1'], 'defender', 36.05, 38.0)], people={'O1': None, 'X4': None, 'X5': None}, allow=['line', 'angle', 'replay'], again='the same run beside him')
    L.title(35.95, 37.95, ['Passer', '*sprints back*'], size=168)
    c1 = m['pass']
    duo = L.see(C, ['O2', 'O5', 'X1'], [c1 - 1.9, c1 - 0.8], -40, 64, 33, 'title')
    duo2 = L.see(C, ['O2', 'O5', 'X1'], [c1 - 0.8, c1 - 0.45], -48, 68, 33, 'title')
    L.shot('two', 38.03, C, c1 - 2.15, [('run', c1 - 0.45, 1.0)], duo, 'tactical', 'two against one', people={'O1': None, 'X4': None, 'X5': None}, allow=['line', 'angle'], legs=[(0.0, 1.62, duo2)], floor=[{'painter': 'superiority', 'args': {'att': ['O2', 'O5'], 'def': ['X1']}, 'clip': [38.3, 39.68], 'in': 0.25, 'out': 0.0}])
    L.title(38.05, 39.66, ['*2* on *1*'], size=230)
    r1 = L.see(C, ['O2', 'X1'], [c1 - 0.4, c1], 52, 72, 32, 'hero')
    r2 = L.see(C, ['O2', 'X1', 'O5'], [c1, c1 + 0.45], 30, 66, 32, 'title')
    L.shot('rule', 39.7, C, c1 - 0.5, [('run', c1 - 0.04, 0.55), ('hold', None), ('run', c1 + 0.72, 1.0)], r1, 'social', 'the same rule again: he comes to the ball, the ball goes', legs=[(0.55, 1.75, r2)], floor=[ring(['X1'], 'defender', 40.1, 40.95), ring(['O5'], 'open', 40.95, 41.7)], people={'O1': None, 'X4': None, 'X5': None}, allow=['angle', 'line'])
    L.title(39.72, 41.66, ['Commit. *Pass.*'], size=190)
    nxt = L.see(R, five, [0.5, go + 0.8], 14, 55, 30, 'title')
    pair = L.see(R, ['X2', 'X5'], [go - 1.4, go - 0.4], 34, 66, 31, 'title', rim=True)
    L.shot('next', 41.72, R, go - 1.45, [('run', go + 3, 1.0)], pair, 'social', 'the next rep stands ready: the two wings defend, three new players attack', people={'O1': 7, 'O2': 6, 'O3': 8, 'X2': 2, 'X5': 3, 'O4': None, 'O5': None, 'X1': None}, legs=[(0.6, 2.0, nxt)],
           floor=[ring(['X2', 'X5'], 'defender', 41.85, 44.05), ring(['O1', 'O2', 'O3'], 'attacker', 43.0, 44.05)], again='the next group in the same places', allow=['replay'])
    L.title(41.76, 44.0, ['Wings *defend*'], size=190)

    # ------------------------------------------------------------------ TAKEAWAY
    k2 = C.make
    L.shot('basket', 44.08, C, k2 - 1.3, [('run', k2 + 0.5, 1.0)], None, 'social', 'the basket at the other end', run={'need': [(0, {'ids': ['O5'], 'rim': True, 'safe': (0.1, 0.1, 0.22, 0.24), 'rest': 0.3})], 'yaw': [(0, -36), (1.45, -24)], 'pitch': [(0, 64)], 'fov': [(0, 34)]}, people={'O1': None, 'X4': None, 'X5': None}, allow=['angle', 'line'])
    rv = L.see(R, ['O1', 'X2', 'O2'], [c0 - 0.1, p1, p1 + 0.45], -28, 70, 32, 'title')
    rv2 = L.see(R, ['O1', 'X2', 'O2'], [p1, p1 + 0.45, p1 + 0.9], -20, 68, 32, (0.09, 0.1, 0.29, 0.26))
    L.shot('reward', 45.5, R, c0 - 0.12, [('run', p1 + 0.95, 0.62)], rv, 'social', 'what the coach rewards: he waited for the defender', legs=[(0, 1.8, rv2)], floor=[ring(['O1'], 'open', 45.6, 46.5), ring(['O2'], 'open', 46.5, 47.3)], fx=[trail(46.2, 47.3)], again='the decision once more', allow=['replay', 'angle', 'line'])
    L.title(45.52, 47.2, ['Reward the', '*decision*'], size=190)
    L.subtitles(SUBS)
    for q in L.cues:
        for a, z in SUBTEXT.items():
            q['text'] = q['text'].replace(a, z)
    return L


def lanes(xs, a, z, stagger=0.28):
    return {'painter': 'lanes', 'args': {'xs': xs, 'y0': 13.7, 'y1': 5.8, 'stagger': stagger}, 'clip': [a, z], 'in': 0.1, 'out': 0.0}


CTA = {'lines': ['Save this drill', 'for your next', '*practice*']}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True), ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')), ap.add_argument('--mix'), ap.add_argument('--srt'), ap.add_argument('--clean', action='store_true'), ap.add_argument('--tier')
    a = ap.parse_args()
    L = build(a.anim, a.tier)
    e = L.edit(END, CARD, CTA, a.clean)
    # the V3 floor and basket on the two V2.1 lights; the light banks in the varnish quieter than in the preset (white patches under small players)
    e, _ = upgrade(e, 'v3', tier=a.tier)
    for s in e['shots']:
        s['overrides']['court']['banks']['k'] = 4
    if a.mix:
        e['audio'] = [{'src': a.mix, 'from': 0, 'at': 0, 'gainDb': 0}]
    json.dump(e, open(a.out, 'w'))
    if a.srt:
        open(a.srt, 'w').write(L.srt())
    print(a.out, round(sum(s['duration'] for s in e['shots']), 2), 's', len(e['shots']), 'shots', os.path.getsize(a.out) // 1000, 'KB')


if __name__ == '__main__':
    main()
