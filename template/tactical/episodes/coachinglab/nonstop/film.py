#!/usr/bin/env python3
"""E2A NONSTOP 3-ON-2 TO 2-ON-1 (owner 26 Dec 2026, IG ref DhYitply1pz, 3D graphics only): the master film (film seconds = seconds of the ONE take).

    python3 template/tactical/episodes/coachinglab/nonstop/plays.py
    python3 tools/gev2/bodies.py cl2-rep ns-2v1 ns-lazy --out DIR
    GEV2_ANIM=DIR python3 .../film.py --out master.json [--mix mix.wav] [--srt x.srt]
    cd template && node scripts/gev2-export.mjs master.json out.mp4 --preset reel --serve <bundle>

HOOK 0-4.9 | SET-UP 4.9-10.2 | THE RULES 10.2-15.25 | THE TWIST 15.25-20.2 | 2 ON 1 20.2-23.9 | THE LOOP 23.9-28.8 | WHY 28.8-33.1 | CARD 33.1-END
Format and helpers: tools/gev2/pieces/coaching_lab.py (Coaching Lab). The take ends with the trial hook: the master stops after "practice." (CUT).
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
from gev2.pieces.coaching_lab import Lab  # noqa: E402
from gev2.pieces.upgrade import upgrade  # noqa: E402

PEOPLE = {1: ('c1', 'O'), 2: ('c2', 'O'), 3: ('c3', 'O'), 4: ('c9', 'X'), 5: ('c5', 'X'), 6: ('c4', 'O'), 7: ('c7', 'O'), 8: ('c12', 'O')}
CUT = 34.82                     # end of "practice." in the take (energy < -55 dB), the trial hook follows
END, CARD = 35.6, 33.1
SUBS = ['This transition drill\nnever stops.', 'Three on two,', 'then straight into two on one.', 'Three attackers:', 'ball in the middle,', 'lanes wide.', 'Two defenders:', 'one up top,', 'one at the rim.',
        'One shot,', 'no offensive rebounds.', 'Attack until a defender commits,', 'then pass.', 'Now the twist.', 'Whoever shoots,', 'sprints back.', 'Alone.', 'No admiring the shot.',
        'The two defenders grab the ball', 'and attack the other way.', 'Two on one.', 'The other two attackers', 'stay and defend.', 'The next three step on.', 'Three on two, again.',
        'Everyone attacks,', 'defends and sprints.', 'No lines.', 'No rest.', 'Save this', 'for your next practice.']
HIDE_B = {'O1': None, 'X4': None, 'X5': None}          # the next three wait off the picture during the 2 on 1


def words():
    w = json.load(open(f'{HERE}/voice/words-tts.json'))
    return [x for x in w if x['start'] < CUT]


def lanes(xs, a, z, stagger=0.28):
    return {'painter': 'lanes', 'args': {'xs': xs, 'y0': 13.7, 'y1': 5.8, 'stagger': stagger}, 'clip': [a, z], 'in': 0.1, 'out': 0.0}


def build(anim, tier=None, ws=None, L=None, trial=False):
    """L = a ready Lab (the trial passes a ShiftLab: same story D seconds later, other cameras and kits); trial = the opening shot shows the rep, not the lay-up"""
    L = L or Lab('E2A-NONSTOP-3V2-2V1-V001', PEOPLE, anim, ws or words(), tier)
    R, C, Z = (L.play(k) for k in ('cl2-rep', 'ns-2v1', 'ns-lazy'))
    ring = lambda ids, state, a, z, **k: {'painter': 'playerRing', 'args': {'ids': ids, 'state': state}, 'clip': [a, z], 'in': 0.2, 'out': 0.2, **k}
    who = lambda shot, a, z, *items: L.layer('roles', a, z, shot=shot, items=[{'text': t, 'on': on, 'from': round(at - a, 2)} for t, on, at in items])
    trail = lambda a, z: {'fx': 'trail', 'args': {}, 'clip': [a, z]}
    m, c = R.M, C.M
    go, mk, p1, p2, c0 = m['start'], R.make, m['pass1'], m['pass2'], m['X4_SET']
    five = ['O1', 'O2', 'O3', 'X2', 'X5']

    # ------------------------------------------------------------------ HOOK: basketball from frame 0, the lay-up and at once the other way
    if trial:
        L.shot('hook', 0, R, go - 0.2, [('run', go + 2.3, 1.0)], None, 'social', 'the 3 on 2 starts: three attackers run at the tandem',
               run={'need': [(0, {'ids': ['O1', 'O2', 'O3'], 'rim': False, 'safe': (0.08, 0.08, 0.3, 0.27), 'rest': 0.2})], 'yaw': [(0, -20), (1.8, -8)], 'pitch': [(0, 70)], 'fov': [(0, 42)]}, allow=['replay', 'angle', 'line'], again='the drill from its start')
    else:
      L.shot('hook', 0, R, p2 - 0.3, [('run', mk + 0.25, 1.0)], None, 'social', 'the 3 on 2 ends in a lay-up: the drill is already running',
           run={'need': [(0, {'ids': ['O2', 'O3', 'X5'], 'rim': True, 'safe': (0.07, 0.07, 0.22, 0.27), 'rest': 0.2}), (0.9, {'ids': ['O3', 'X5'], 'rim': True, 'safe': (0.08, 0.08, 0.22, 0.25), 'rest': 0.2})],
                'yaw': [(0, 34), (1.6, 22)], 'pitch': [(0, 64), (1.6, 66)], 'fov': [(0, 34)]}, fx=[trail(0.0, 1.0)], allow=['replay', 'angle', 'line'])
    L.title(0.08, 2.28, ['Never', '*stops*'], size=200)
    L.shot('turn', 2.3, C, 0.15, [('run', 3.0, 1.05)], None, 'social', 'the same second: the defenders have the ball and the shooter turns to run', whole=True,
           run={'need': [(0, {'ids': ['O2', 'X3'], 'ball': True, 'safe': (0.18, 0.18, 0.33, 0.27), 'rest': 0.2})], 'yaw': [(0, 150), (1.3, 166)], 'pitch': [(0, 74)], 'fov': [(0, 40)]},
           people=HIDE_B, floor=[ring(['O2'], 'attacker', 2.5, 3.7), ring(['X3'], 'defender', 3.7, 4.9)], allow=['line', 'angle', 'replay'], again='the turn of the drill from the floor')
    L.title(2.32, 4.85, ['3 on 2', '*then 2 on 1*'], size=176)

    # ------------------------------------------------------------------ SET-UP
    court = L.see(R, five, [0.2], 0, 13, 36, 'full', extra=[(-7.5, 0, 0), (7.5, 0, 0), (-7.5, 28, 0), (7.5, 28, 0)])
    down = L.see(R, ['O1', 'O2', 'O3'], [0.3, 1.4], 0, 28, 33, 'title', extra=[(0, 9.5, 0)])
    L.shot('court', 4.92, R, 0.25, [('run', 5.0, 1.0)], court, 'tactical', 'the whole floor, then down to the three on the half-court line', role='aerial', whole=True, push=0.0,
           legs=[(0.1, 1.1, down)], floor=[ring(['O1', 'O2', 'O3'], 'attacker', 5.2, 6.3), ring(['O1'], 'handler', 6.0, 6.7)])
    L.title(4.98, 6.68, ['3 *attackers*'], size=190)
    line = L.see(R, ['O1', 'O2', 'O3'], [0.5, 2.0], 0, 47, 32, 'title', extra=[(0, 8.2, 0)])
    line2 = L.see(R, ['O1', 'O2', 'O3'], [0.5, 2.0], 0, 52, 32, 'title', extra=[(0, 9.0, 0)])
    L.shot('lanes', 6.7, R, 1.6, [('run', 5.0, 1.0)], line, 'tactical', 'ball in the middle, three lanes wide', legs=[(0, 1.0, line2)], floor=[lanes([5.75, 0.0, -5.75], 6.75, 7.72)])
    L.title(6.72, 7.7, ['Lanes *wide*'], size=200)
    two = L.see(R, ['X2', 'X5'], [2.0, 3.0], 44, 69, 32, (0.08, 0.13, 0.4, 0.26))
    two2 = L.see(R, ['X2', 'X5'], [2.0, 4.0], 34, 68, 32, (0.08, 0.13, 0.4, 0.26))
    L.shot('tandem', 7.74, R, 2.0, [('run', 5.0, 1.0)], two, 'social', 'the tandem: one at the top, one at the rim', legs=[(0, 2.4, two2)], floor=[ring(['X2'], 'defender', 8.6, 9.4), ring(['X5'], 'defender', 9.4, 10.2)], again='same set-up, now the defence', allow=['replay'])
    L.title(7.78, 10.18, ['2 *defenders*'], size=190)
    who('tandem', 8.7, 10.2, ('Top', 'X2', 8.7), ('Rim', 'X5', 9.45))

    # ------------------------------------------------------------------ THE RULES: one shot, commit then pass
    L.shot('live', 10.22, R, go - 0.1, [('run', go + 3, 1.0)], None, 'social', 'the rep starts: the camera runs with the ball',
           run={'need': [(0, {'ids': ['O1'], 'rim': False, 'safe': (0.16, 0.16, 0.33, 0.27), 'rest': 0.2})], 'yaw': [(0, 24), (2.0, 10)], 'pitch': [(0, 74), (2.0, 70)], 'fov': [(0, 40)], 'look': 0.35}, allow=['angle', 'line', 'replay'], again='the rep from its start, now with the rules')
    L.title(10.26, 12.5, ['One shot', '*no rebounds*'], size=176)
    duel = L.see(R, ['O1', 'X2'], [c0 - 0.5, c0, c0 + 0.15], -64, 76, 30, 'hero')
    duel2 = L.see(R, ['O1', 'X2'], [c0 - 0.1, c0 + 0.15], -52, 74, 30, 'hero')
    L.shot('commit', 12.55, R, c0 - 0.75, [('run', c0 + 0.1, 0.7), ('hold', None)], duel, 'social', 'the defender steps up to the ball: that is the moment to pass', legs=[(0, 1.6, duel2)],
           floor=[ring(['X2'], 'defender', 13.25, 14.25)], again='the commit, closer and slower', allow=['replay', 'line', 'angle', 'contact'])
    L.title(12.6, 14.22, ['Commit the', '*defender*'], size=168)
    lay = L.see(R, ['O1', 'O2', 'X2'], [p1, p1 + 0.5, p1 + 0.95], 40, 66, 32, (0.07, 0.11, 0.27, 0.26))
    L.shot('pass', 14.25, R, p1 - 0.12, [('run', p1 + 3, 1.0)], lay, 'social', 'then the pass: the receiver is alone', floor=[ring(['O2'], 'open', 14.3, 15.28)], again='the pass after the commit', allow=['replay', 'angle', 'line'])
    L.title(14.28, 15.25, ['Then *pass*'], size=210)

    # ------------------------------------------------------------------ THE TWIST: the shooter runs back, and what happens when he does not
    L.shot('twist', 15.28, R, mk - 0.78, [('run', mk + 0.1, 1.0)], None, 'social', 'the lay-up: this player is the one who has to run now',
           run={'need': [(0, {'ids': ['O3'], 'rim': True, 'safe': (0.1, 0.1, 0.28, 0.2), 'rest': 0.3})], 'yaw': [(0, -58), (0.9, -46)], 'pitch': [(0, 70)], 'fov': [(0, 36)]},
           floor=[ring(['O3'], 'handler', 15.4, 16.15)], again='the finish from the other side', allow=['replay', 'angle', 'line'])
    L.title(15.3, 16.14, ['The *twist*'], size=210)
    L.shot('sprint', 16.16, C, c['SPRINT'] - 0.05, [('run', c['X3_BACK'] - 0.4, 1.12)], None, 'social', 'the shooter sprints the whole floor back, alone, ahead of the ball',
           run={'need': [(0, {'ids': ['X3'], 'ball': False, 'safe': (0.14, 0.14, 0.33, 0.27), 'rest': 0.2})], 'yaw': [(0, 48), (2.2, 30)], 'pitch': [(0, 72), (2.2, 68)], 'fov': [(0, 40)], 'look': 0.35},
           floor=[ring(['X3'], 'defender', 16.3, 18.85)], people=HIDE_B, allow=['line', 'angle', 'replay'], again='the same run beside him')
    L.title(16.2, 18.82, ['Shooter', '*sprints back*'], size=168)
    lz = L.see(Z, ['X3', 'O2', 'O5'], [1.0, 2.5], 4, 44, 32, (0.05, 0.05, 0.27, 0.33))
    lz2 = L.see(Z, ['X3', 'O2', 'O5'], [1.6, 2.5], 4, 40, 32, (0.05, 0.05, 0.27, 0.33))
    L.shot('admire', 18.86, Z, 1.0, [('run', 2.5, 1.1)], lz, 'tactical', 'the mistake: he watches his lay-up while the two run away from him to an empty basket', legs=[(0.0, 1.36, lz2)], whole=True, push=0.0, people=HIDE_B,
           floor=[ring(['X3'], 'error', 18.95, 20.22)], allow=['line', 'angle', 'replay'], again='the same second, when the shooter does not run')
    L.title(18.9, 20.2, ['No *admiring*'], size=200, accent='red')

    # ------------------------------------------------------------------ 2 ON 1
    s = c['start']
    bird = L.see(C, ['O2', 'O5', 'X3'], [1.1], 2, 30, 32, 'title', extra=[(0, 15, 0)])
    bird2 = L.see(C, ['O2', 'O5', 'X3'], [1.6], 8, 50, 32, 'title', extra=[(0, 9.5, 0)])
    way = lambda i, a, z: {'painter': 'ghostRoute', 'args': {'id': i, 'from': s, 'to': c['BH_STOP'] - 0.4, 'k': 2.4, 'solid': True}, 'clip': [a, z], 'in': 0.2, 'out': 0.2}
    L.shot('flip', 20.22, C, 1.1, [('run', 1.3, 1.0), ('hold', 1.6), ('run', 6.0, 1.0)], bird, 'tactical', 'the whole floor: who attacks, where they go, the one man back', role='aerial', legs=[(0.0, 1.3, bird2)], whole=True, push=0.0, people=HIDE_B,
           floor=[way('O2', 21.0, 23.0), way('O5', 21.15, 23.0)], again='the same second from above', allow=['replay', 'angle', 'line'])
    L.title(20.26, 22.95, ['Defenders *attack*'], size=168)
    who('flip', 21.2, 23.0, ('#4', 'O2', 21.2), ('#5', 'O5', 21.4), ('Shooter', 'X3', 21.9))
    duo = L.see(C, ['O2', 'O5', 'X3'], [c['pass'] - 1.2, c['pass'] - 0.3], -40, 64, 33, 'title')
    L.shot('two', 23.02, C, c['pass'] - 1.2, [('run', c['pass'] - 0.3, 1.0)], duo, 'tactical', 'two against one', people=HIDE_B, allow=['line', 'angle'],
           floor=[{'painter': 'superiority', 'args': {'att': ['O2', 'O5'], 'def': ['X3']}, 'clip': [23.1, 23.92], 'in': 0.2, 'out': 0.0}])
    L.title(23.04, 23.9, ['*2* on *1*'], size=230)

    # ------------------------------------------------------------------ THE LOOP: the two who did not shoot defend, the next three attack
    nxt = {'O1': 7, 'O2': 6, 'O3': 8, 'X2': 1, 'X5': 2, 'O4': None, 'O5': None, 'X1': None}
    pair = L.see(R, ['X2', 'X5'], [go - 1.4, go - 0.4], 34, 66, 31, 'title', rim=True)
    L.shot('stay', 23.94, R, go - 2.4, [('run', go - 0.4, 1.0)], pair, 'social', 'the two attackers who did not shoot are the new tandem', people=nxt, floor=[ring(['X2', 'X5'], 'defender', 24.2, 25.96)], again='the next rep: new people in the same places', allow=['replay'])
    L.title(23.98, 25.94, ['Other two', '*defend*'], size=180)
    who('stay', 24.4, 25.96, ('#1', 'X2', 24.4), ('#2', 'X5', 24.6))
    row = L.see(R, five, [go - 0.3, go + 0.8], 14, 55, 30, 'title')
    L.shot('next', 25.98, R, go - 0.35, [('run', go + 2.4, 1.0)], row, 'tactical', 'three new attackers step on: 3 on 2 again', people=nxt, floor=[ring(['O1', 'O2', 'O3'], 'attacker', 26.1, 28.0)], again='the next group in the same places', allow=['replay'])
    L.title(26.02, 27.3, ['Next *three*'], size=200, join='out')
    L.title(27.3, 28.78, ['3 on 2, *again*'], size=190, join='in')

    # ------------------------------------------------------------------ WHY: everybody attacks, defends, sprints
    c1 = c['pass']
    r1 = L.see(C, ['O2', 'X3'], [c1 - 0.4, c1], 52, 72, 32, 'hero')
    r2 = L.see(C, ['O2', 'X3', 'O5'], [c1, c1 + 0.45], 30, 66, 32, 'title')
    L.shot('rule', 28.8, C, c1 - 0.7, [('run', c1 + 0.9, 0.95)], r1, 'social', 'the shooter got back in time: he commits, the ball goes, the 2 on 1 is played', legs=[(0.7, 1.8, r2)],
           floor=[ring(['X3'], 'defender', 28.9, 29.8), ring(['O5'], 'open', 29.8, 31.2)], people=HIDE_B, allow=['angle', 'line'])
    L.title(28.84, 31.2, ['Attack. Defend.', '*Sprint.*'], size=176)
    L.shot('basket', 31.24, C, C.make - 1.2, [('run', C.make + 0.5, 1.0)], None, 'social', 'the basket at the other end, and it starts again',
           run={'need': [(0, {'ids': ['O5'], 'rim': True, 'safe': (0.1, 0.1, 0.22, 0.24), 'rest': 0.3})], 'yaw': [(0, -36), (1.4, -24)], 'pitch': [(0, 64)], 'fov': [(0, 34)]}, people=HIDE_B, allow=['angle', 'line'])
    L.title(31.28, 33.0, ['No lines.', '*No rest.*'], size=190)
    L.subtitles(SUBS)
    return L


CTA = {'lines': ['Save this drill', 'for your next', '*practice*']}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True), ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/ns/anim')), ap.add_argument('--mix'), ap.add_argument('--srt'), ap.add_argument('--clean', action='store_true'), ap.add_argument('--tier')
    a = ap.parse_args()
    L = build(a.anim, a.tier)
    e = L.edit(END, CARD, CTA, a.clean)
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
