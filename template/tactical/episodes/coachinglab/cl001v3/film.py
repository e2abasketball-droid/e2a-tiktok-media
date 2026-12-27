#!/usr/bin/env python3
"""E2A COACHING LAB 001 V003 - GAME TO TRAINING: shots, cameras, training graphics, subtitles (times = film seconds = seconds of the voice).

    python3 template/tactical/episodes/coachinglab/cl001v3/plays.py                       # the four plays
    python3 tools/gev2/bodies.py cl3-game cl3-early cl3-rep cl3-2v1 --out DIR              # bodies and ball
    python3 tools/gev2/pieces/coach_signs.py template/tactical/plays/cl3-X.json DIR/cl3-X.anim.json     # the gestures of the coach (once per play)
    GEV2_ANIM=DIR python3 .../film.py --out master.json [--mix mix.wav] [--srt x.srt]
    cd template && node scripts/gev2-export.mjs master.json out.mp4 --preset reel --serve <bundle>

GAME 0-3.7 | WORLD SHIFT 3.7-5.3 | SETUP 7.0-12.85 | THE REP 12.85-22.5 | STOP AND CORRECT 22.5-33.5 | PROGRESSION 33.5-42.85 | TAKEAWAY 42.85-49.4
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
from gev2.pieces.training_lab import TrainingLab  # noqa: E402
from gev2.pieces.upgrade import upgrade  # noqa: E402

PEOPLE = {1: ('c1', 'O'), 2: ('c2', 'O'), 3: ('c3', 'O'), 4: ('c9', 'X'), 5: ('c5', 'X'), 6: ('c4', 'O'), 7: ('c7', 'O'), 8: ('c12', 'O'), 9: ('coach', 'C')}
END = 49.4
SHIFT = (3.7, 5.3)
NOQ = {'X3': 0, 'O5': 0, 'X1': 0}      # the waiting group is not drawn where only the tops of their heads would come into the picture
SUBS = ['Coaches, does your team keep wasting', 'three-on-two advantages?', "Here's the drill I'd use to fix it.", 'Three attackers start at half court,', 'in three clear lanes.', 'Two defenders protect the basket:', 'one up top, one at the rim.',
        'Feed your middle player,', 'and let them play.', 'But watch how they create the shot,', 'not just whether it goes in.', 'Wide wings.', 'A defender who commits.', 'A pass on time.', 'If the pass leaves too early,', 'stop the rep!',
        'Nobody was guarding the ball,', 'so the defense had time to recover.', 'Reset, and run it again.', 'Attack until a defender commits.', 'THEN pass.', 'Once they get it,', 'make the drill continuous.', 'The two defenders take the ball,',
        'and go two-on-one at the other end.', 'Only your middle attacker sprints back.', 'And the next three step on.', "Don't just count baskets.", 'Coach the decisions.', 'Save this for your next practice.']


def build(anim, tier=None):
    words = json.load(open(f'{HERE}/voice/words-stt.json'))
    L = TrainingLab('E2A-CL-001-V003', PEOPLE, anim, words, tier)
    G, E, R, C = (L.play('cl3-' + k) for k in ('game', 'early', 'rep', '2v1'))
    five, coach = ['O1', 'O2', 'O3', 'X2', 'X5'], 'O4'
    ring = lambda ids, state, a, z, **k: {'painter': 'playerRing', 'args': {'ids': ids, 'state': state}, 'clip': [a, z], 'in': 0.2, 'out': 0.2, **k}
    lanes = lambda xs, a, z, stagger=0.28: {'painter': 'lanes', 'args': {'xs': xs, 'y0': 13.7, 'y1': 5.8, 'stagger': stagger}, 'clip': [a, z], 'in': 0.1, 'out': 0.0}
    trail = lambda a, z: {'fx': 'trail', 'args': {}, 'clip': [a, z]}
    run = lambda ids, yaw, pitch, fov, safe=(0.12, 0.12, 0.34, 0.26), rim=False, ball=True, look=0.35, rest=0.25: {'need': [(0, {'ids': ids, 'rim': rim, 'ball': ball, 'safe': safe, 'rest': rest})], 'yaw': yaw, 'pitch': pitch, 'fov': fov, 'look': look}
    free = ['line', 'angle', 'replay']

    # ------------------------------------------------------------------ GAME: the problem
    f = G.M['FREEZE']
    L.shot('break', 0, G, f - 3.02 - 0.2, [('run', 9, 1.0)], None, 'social', 'a real fast break, three against two: the camera runs in front of the ball', world='game',
           run=run(['O1'], [(0, 158), (1.6, 140)], [(0, 82)], [(0, 40)], safe=(0.16, 0.16, 0.32, 0.24), look=0.1), allow=free)
    p0 = L.see(G, ['O1', 'O2', 'X2', 'X5'], [f], -50, 75, 34, (0.05, 0.06, 0.36, 0.25))
    L.shot('mistake', 1.62, G, f - 1.4, [('run', f, 1.0), ('hold', None)], p0, 'social', 'he stops between two defenders; the picture stops with him and shows who was alone', world='game', allow=free,
           floor=[ring(['O2'], 'open', 3.0, 3.8)])
    L.title(-0.6, 3.62, ['Wasted', '*advantage*'], size=160)
    # ------------------------------------------------------------------ THE SHIFT: the same second in the practice court
    a, z = SHIFT
    p1 = L.see(G, ['O1', 'X2', 'X5', coach], [f], 22, 79, 36, (0.08, 0.08, 0.46, 0.1))
    L.world_shift('shift', a, z, 7.0, G, f, z, [(3.0, p0), (5.75, p1)], 'O1', [('run', 20, 1.0)], 'the game becomes the practice court round the player who made the mistake; the coach stops the play', allow=free)
    L.drill_title(4.95, 6.98, 'E2A Coaching Lab', 'Drill 001', 'Continuous 3v2', size=112)

    # ------------------------------------------------------------------ SETUP
    top = L.see(G, ['O1', 'O2', 'O3'], [9.2, 10.4], 14, 38, 34, (0.04, 0.04, 0.44, 0.24))
    top2 = L.see(G, ['O1', 'O2', 'O3'], [9.4, 10.4], 32, 54, 36, (0.05, 0.16, 0.42, 0.24))
    L.shot('lanes', 7.0, G, 8.35, [('run', 20, 1.0)], top, 'tactical', 'from above: the three attackers take the three lanes on the half-court line', role='aerial', legs=[(0.3, 2.3, top2)], push=0.0, floor=[lanes([5.7, 0.0, -5.7], 7.5, 9.32, 0.12)])
    L.panel(7.06, 9.26, 'Setup', '3 attackers', 'Full court · 1 ball')
    two = L.see(R, ['X2', 'X5'], [0.2, 1.4], 40, 74, 32, (0.1, 0.12, 0.38, 0.24))
    two2 = L.see(R, ['X2', 'X5'], [0.2, 1.4], 20, 70, 32, (0.1, 0.12, 0.38, 0.24))
    L.shot('tandem', 9.32, R, 0.05, [('run', 1.5, 0.42)], two, 'social', 'two defenders one behind the other: top and rim', legs=[(0, 1.8, two2)], allow=['speed', *free])
    far = L.see(R, ['X2', 'X5', 'O1'], [0.7, 1.4], 158, 80, 38, (0.1, 0.12, 0.38, 0.16))
    far2 = L.see(R, ['X2', 'X5', 'O1'], [0.7, 1.4], 146, 79, 38, (0.1, 0.12, 0.38, 0.16))
    L.shot('behind', 11.08, R, 0.6, [('run', 1.5, 0.42)], far, 'social', 'from behind the rim defender: what the two of them see coming', legs=[(0, 1.8, far2)], floor=[ring(['X2'], 'defender', 11.15, 11.95), ring(['X5'], 'defender', 11.95, 12.75)], again='the same tandem from the other side', allow=['speed', *free])
    L.panel(9.4, 12.78, 'Setup', '2 defenders', 'One top · one rim')

    # ------------------------------------------------------------------ THE REP, as the coach sees it
    m = R.M
    fd = L.see(R, ['O1', coach], [1.6, 2.4], -64, 80, 34, (0.1, 0.1, 0.36, 0.24))
    fd2 = L.see(R, ['O1', coach], [1.6, 2.4, 3.2], -48, 78, 34, (0.1, 0.1, 0.36, 0.24))
    L.shot('feed', 12.85, R, 1.72, [('run', 20, 1.0)], fd, 'social', 'the coach starts the rep: pass to the middle', legs=[(0, 1.8, fd2)], allow=free)
    L.panel(12.92, 14.6, 'Coach starts', 'Feed the middle')
    L.shot('coach', 14.66, R, 3.5, [('run', 20, 1.0)], None, 'social', 'COACHING PERSPECTIVE: behind the coach at the side line, the rep in front of him',
           run=run(['O1', coach], [(0, 128), (2.2, 86), (3.8, 72)], [(0, 80)], [(0, 46)], safe=(0.06, 0.06, 0.34, 0.1), look=0.2), allow=free)
    L.panel(15.2, 18.4, "Coach's view", 'Watch the decision')
    c0, p = m['X4_SET'], m['pass1']
    wide = L.see(R, ['O1', 'O2', 'O3', 'X2'], [5.4, 6.0], 16, 30, 33, (0.04, 0.04, 0.36, 0.26))
    L.shot('wide', 18.46, R, 5.45, [('run', 20, 0.6)], wide, 'tactical', 'cue one: the wings stay wide', role='aerial', floor=[{'painter': 'spacingGrid', 'args': {'ids': ['O1', 'O2', 'O3'], 'numbers': False}, 'clip': [18.5, 19.4], 'in': 0.15, 'out': 0.0}], again='the same rep, cue by cue', allow=['speed', *free])
    L.panel(18.5, 19.38, 'Watch 1', 'Wide wings', join=True)
    duel = L.see(R, ['O1', 'X2'], [c0 - 0.4, c0 + 0.1], -58, 78, 31, 'hero')
    duel2 = L.see(R, ['O1', 'X2'], [c0 - 0.1, c0 + 0.1], -46, 76, 31, 'hero')
    L.shot('commits', 19.42, R, c0 - 0.86, [('run', c0 + 0.1, 0.64)], duel, 'social', 'cue two: the defender steps up to the ball', legs=[(0, 1.5, duel2)], floor=[ring(['X2'], 'defender', 20.1, 20.95)], again='the same step from the floor', allow=['speed', 'contact', *free])
    L.panel(19.42, 20.92, 'Watch 2', 'Defender commits', join=True)
    ps = L.see(R, ['O1', 'O2', 'X2'], [p, p + 0.5, p + 0.8], 38, 70, 32, (0.07, 0.1, 0.34, 0.25))
    L.shot('ontime', 20.96, R, p - 0.3, [('run', 20, 0.8)], ps, 'social', 'cue three: now the pass, the wing is alone', floor=[ring(['O2'], 'open', 21.5, 22.5)], again='the pass with its reason', allow=['speed', *free])
    L.panel(20.96, 22.46, 'Watch 3', 'Pass on time', join=True)

    # ------------------------------------------------------------------ STOP AND CORRECT
    m = E.M
    e, stop = m['pass1'], m['STOP']
    er = L.see(E, ['O1', 'X2'], [e - 0.5, e, e + 0.3], 40, 76, 32, (0.07, 0.2, 0.36, 0.24))
    er2 = L.see(R, ['O1', 'O2', 'X2'], [p + 0.3, p + 0.6], 46, 72, 32, (0.05, 0.08, 0.36, 0.25))      # the right rep: the camera then goes with the pass to the open man
    L.shot('early', 22.52, E, e - 0.98, [('run', 20, 1.0)], er, 'tactical', 'the error: the ball leaves, both defenders are still at home', push=0.03, floor=[ring(['O1'], 'error', 23.42, 24.05)], people=NOQ, allow=free)
    L.panel(22.56, 24.04, 'Error', 'Pass too early', tone='error')
    st = L.see(E, [coach], [stop + 0.3, stop + 1.0], -58, 84, 34, (0.24, 0.24, 0.42, 0.14))
    st2 = L.see(E, [coach], [stop + 0.6, stop + 1.0], -50, 84, 33, (0.2, 0.2, 0.42, 0.12))
    L.shot('stop', 24.06, E, stop - 0.12, [('run', 20, 1.0)], st, 'social', 'the coach steps in, arm up: the rep stops', legs=[(0, 1.2, st2)], allow=free)
    L.panel(24.1, 25.12, 'Coach', 'Stop the rep')
    why = L.see(E, ['O1', 'O2', 'X2', 'X5'], [e, e + 1.4], 80, 62, 32, (0.05, 0.05, 0.34, 0.25))
    L.shot('why', 25.16, E, e - 0.02, [('hold', 1.42), ('run', 20, 1.0)], why, 'tactical', 'the picture of the error: nobody within a step of the ball; then both defenders have time', role='aerial', push=0.015,
           floor=[ring(['O1'], 'error', 25.25, 26.6), ring(['X2', 'X5'], 'defender', 26.9, 28.5)], again='the moment of the pass from above', allow=free)
    L.panel(25.2, 28.48, 'Why', 'Nobody committed')
    tk = L.see(E, [coach, 'O1', 'O2'], [stop + 2.6, stop + 3.6], 112, 77, 34, (0.06, 0.08, 0.34, 0.2))
    tk2 = L.see(E, [coach, 'O1', 'O2'], [stop + 2.6, stop + 3.6], 98, 78, 33, (0.06, 0.08, 0.34, 0.2))
    L.shot('reset', 28.54, E, stop + 2.35, [('run', 20, 1.0)], tk, 'social', 'the coach shows the place where the defender has to be drawn', legs=[(0, 2.0, tk2)], allow=free)
    L.panel(28.6, 30.36, 'Reset · correct', 'Commit first')
    m = R.M
    L.shot('again', 30.4, R, 5.35, [('run', p, 0.84), ('run', 20, 1.0)], er, 'tactical', 'the same camera, the right decision: he keeps the ball until #4 comes', legs=[(2.0, 2.75, er2)], push=0.03, floor=[ring(['X2'], 'defender', 31.6, 32.45), ring(['O2'], 'open', 32.5, 33.5)], again='the rep again, corrected', people=NOQ, allow=['speed', *free])
    L.panel(30.44, 33.44, 'Correct the timing', 'Commit, then pass', tone='good', size=74)

    # ------------------------------------------------------------------ PROGRESSION
    mk = m['MAKE']
    L.shot('finish', 33.52, R, mk - 1.42, [('run', 20, 1.0)], None, 'social', 'the rep ends with a lay-up; the shot starts the next phase', run=run(['O3'], [(0, 58), (2.2, 40)], [(0, 74)], [(0, 38)], safe=(0.26, 0.04, 0.3, 0.2), rim=True), allow=free)
    L.panel(34.3, 35.84, 'Progression', '3v2 into 2v1')
    s = C.M['start']
    bird = L.see(C, ['O2', 'O5', 'X1'], [0.7], 36, 46, 34, (0.05, 0.05, 0.36, 0.26))
    bird2 = L.see(C, ['O2', 'O5', 'X1'], [2.6, 3.4], 28, 60, 34, (0.05, 0.05, 0.36, 0.26))
    L.shot('flip', 35.88, C, 0.2, [('run', 20, 1.0)], bird, 'tactical', 'the two defenders attack the other basket', whole=True, role='aerial', legs=[(0.2, 3.1, bird2)], push=0.0, floor=[ring(['O2', 'O5'], 'attacker', 36.0, 38.9)], allow=free)
    L.panel(35.95, 39.12, 'Progression', '2 on 1', 'Defenders attack')
    L.shot('back', 39.18, C, 1.35, [('run', 20, 1.0)], None, 'social', 'meanwhile the middle attacker is the only one who sprints back', run=run(['X1'], [(0, 48), (2.1, 28)], [(0, 74)], [(0, 40)], ball=False, safe=(0.14, 0.14, 0.34, 0.26)), floor=[ring(['X1'], 'defender', 39.3, 41.1)], again='the same run beside him', allow=free)
    L.panel(39.22, 41.2, 'Rotation', 'Middle sprints back')
    nx = L.see(C, ['O1', 'X5', coach], [5.6, 6.7], 140, 80, 38, (0.05, 0.05, 0.38, 0.2))
    nx2 = L.see(C, ['O1', 'X5', coach], [6.2, 6.8], 152, 79, 38, (0.05, 0.05, 0.38, 0.2))
    L.shot('next', 41.24, C, 5.2, [('run', 20, 1.0)], nx, 'social', 'the coach calls the next three on to the line', legs=[(0, 1.6, nx2)], allow=free)
    L.panel(41.28, 42.84, 'Rotation', 'Next 3 step on')

    # ------------------------------------------------------------------ TAKEAWAY
    q = C.M['MAKE']
    L.shot('decide', 42.88, C, q - 2.6, [('run', 20, 1.0)], None, 'social', 'the 2v1 ends well: commit, pass, lay-up', run=run(['O2', 'O5', 'X1'], [(0, 44), (2.9, 26)], [(0, 70)], [(0, 36)], safe=(0.08, 0.08, 0.4, 0.2), rim=False), again='the same seconds at the other basket: meanwhile', allow=free)
    L.panel(43.7, 45.78, 'Takeaway', 'Coach the decision')
    e1 = L.see(C, [coach], [q + 1.0, q + 2.0], 150, 82, 34, (0.1, 0.34, 0.4, 0.1))
    e2 = L.see(C, [coach, 'O1'], [q + 1.4, q + 3.4], 160, 83, 36, (0.08, 0.08, 0.38, 0.14))
    L.shot('end', 45.84, C, q + 0.7, [('run', 20, 1.0)], e1, 'social', 'the coach, the next three ready: the drill goes on', legs=[(0.2, 3.4, e2)], push=0.0, allow=free)
    L.drill_title(45.95, END, 'E2A Coaching Lab', 'Save this drill')
    L.subtitles(SUBS)
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True), ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')), ap.add_argument('--mix'), ap.add_argument('--srt'), ap.add_argument('--tier')
    a = ap.parse_args()
    L = build(a.anim, a.tier)
    e, _ = upgrade(L.film(END), 'v3', tier=a.tier)
    if a.mix:
        e['audio'] = [{'src': a.mix, 'from': 0, 'at': 0, 'gainDb': 0}]
    json.dump(e, open(a.out, 'w'))
    if a.srt:
        open(a.srt, 'w').write(L.srt())
    print(a.out, len(e['shots']), 'shots', os.path.getsize(a.out) // 1000, 'KB')


if __name__ == '__main__':
    main()
