#!/usr/bin/env python3
"""E2A COACHING LAB 001 V004 - CINEMATIC POLISH AND ANIMATION REPAIR: shots, cameras, training graphics, subtitles (times = film seconds = seconds of the voice).

    python3 template/tactical/episodes/coachinglab/cl001v4/plays.py                       # the four plays
    python3 tools/gev2/bodies.py cl4-game cl4-early cl4-rep cl4-2v1 --out DIR              # bodies and ball
    python3 tools/gev2/pieces/coach_signs.py template/tactical/plays/cl4-X.json DIR/cl4-X.anim.json     # gestures (once per play)
    GEV2_ANIM=DIR python3 .../film.py --out master.json [--mix mix.wav] [--srt x.srt]
    python3 tools/gev2/qc/judge_continuity.py master.json --anim DIR                       # no ball in the air is ever lost in a cut
    cd template && node scripts/gev2-export.mjs master.json out.mp4 --preset reel --serve <bundle>

RULE OF THIS FILM: every play runs in REAL TIME (speed 1.0) and a cut never skips a second in which the ball is in the air. The film clock and the play clock differ by one constant inside a block:
  rep   film = R + 9.30  (9.32-18.46)     error film = E + 15.85 (22.52-25.12)     corrected rep film = R + 24.33 (30.40-36.36, ONE shot)     2v1 film = C + 36.20 (36.24-49.4)
GAME 0-3.7 | WORLD SHIFT 3.7-5.15 | SETUP 7.0-12.7 | THE REP 12.7-22.5 | STOP AND CORRECT 22.5-36.2 | PROGRESSION 36.2-42.8 | TAKEAWAY 42.8-49.4
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
from gev2.pieces import training_lab as TL  # noqa: E402
from gev2.pieces.upgrade import upgrade  # noqa: E402

# what V004 changes in the two worlds: a full house on a match night; numbers on the practice shirts (the same person keeps his number all film long); the coach is dressed as staff
TL.WORLDS['game'] = {**TL.WORLDS['game'], 'style': 'matchNight'}
TL.WORLDS['training'] = {**TL.WORLDS['training'], 'numbers': True, 'kits': {'O': 'practice', 'X': 'practiceBib', 'C': 'coachStaff'}}
#: the practice court reaches the walls of the arena slowly enough to be seen: 0.6 s for the last twenty metres (V003: four frames)
WAVE = [(0.0, 0.0), (0.08, 0.5), (0.22, 1.7), (0.38, 4.0), (0.56, 8.0), (0.74, 13.0), (0.88, 19.0), (1.0, 34.0)]
PEOPLE = {1: ('c1', 'O'), 2: ('c2', 'O'), 3: ('c3', 'O'), 4: ('c9', 'X'), 5: ('c5', 'X'), 6: ('c4', 'O'), 7: ('c7', 'O'), 8: ('c12', 'O'), 9: ('coach', 'C')}
END = 49.4
SHIFT = (3.7, 5.15)
SUBS = ['Coaches, does your team keep wasting', 'three-on-two advantages?', "Here's the drill I'd use to fix it.", 'Three attackers start at half court,', 'in three clear lanes.', 'Two defenders protect the basket:', 'one up top, one at the rim.',
        'Feed your middle player,', 'and let them play.', 'But watch how they create the shot,', 'not just whether it goes in.', 'Wide wings.', 'A defender who commits.', 'A pass on time.', 'If the pass leaves too early,', 'stop the rep!',
        'Nobody was guarding the ball,', 'so the defense had time to recover.', 'Reset, and run it again.', 'Attack until a defender commits.', 'THEN pass.', 'Once they get it,', 'make the drill continuous.', 'The two defenders take the ball,',
        'and go two-on-one at the other end.', 'Only your middle attacker sprints back.', 'And the next three step on.', "Don't just count baskets.", 'Coach the decisions.', 'Save this for your next practice.']

def build(anim, tier=None):
    words = json.load(open(f'{HERE}/voice/words-stt.json'))
    L = TL.TrainingLab('E2A-CL-001-V004', PEOPLE, anim, words, tier)
    G, E, R, C = (L.play('cl4-' + k) for k in ('game', 'early', 'rep', '2v1'))
    coach = 'O4'
    ring = lambda ids, state, a, z, **k: {'painter': 'playerRing', 'args': {'ids': ids, 'state': state}, 'clip': [a, z], 'in': 0.2, 'out': 0.2, **k}
    lanes = lambda xs, a, z, stagger=0.28: {'painter': 'lanes', 'args': {'xs': xs, 'y0': 13.7, 'y1': 5.8, 'stagger': stagger}, 'clip': [a, z], 'in': 0.1, 'out': 0.0}

    def track(needs, yaw, pitch, fov, safe=(0.12, 0.12, 0.33, 0.25), look=0.35, calm=0.42, free=True):
        """one camera that follows; needs = [(clip second, ids, {rim, ball, safe, rest})]"""
        return {'need': [(t, {'ids': ids, 'ball': True, 'rim': False, 'safe': safe, 'rest': 0.25, **q}) for t, ids, q in needs], 'yaw': yaw, 'pitch': pitch, 'fov': fov, 'look': look, 'calm': calm, 'free': free}
    free = ['line', 'angle', 'replay']

    # ------------------------------------------------------------------ GAME: the problem
    f = G.M['FREEZE']
    L.shot('break', 0, G, f - 3.02, [('run', 9, 1.0)], None, 'social', 'a real fast break, three against two: the camera runs in front of the ball, the house gets up', world='game',
           run=track([(0, ['O1'], {})], [(0, 160), (1.7, 138)], [(0, 84)], [(0, 42)], safe=(0.16, 0.16, 0.34, 0.2), look=0.1, free=False), allow=free)
    p0 = L.see(G, ['O1', 'O2', 'X2', 'X5'], [f - 0.4, f], 78, 80, 34, (0.05, 0.05, 0.38, 0.12))
    p00 = L.see(G, ['O1', 'O2', 'X2', 'X5'], [f - 0.8, f], 88, 80, 34, (0.05, 0.05, 0.38, 0.12))
    L.shot('mistake', 1.7, G, f - 1.32, [('run', f, 1.0), ('hold', None)], p0, 'social', 'past the shoulder of the open man: the ball stops between two defenders and does not come', world='game', allow=free,
           floor=[ring(['O2'], 'open', 3.0, 3.8)])
    L.title(-0.6, 3.62, ['Wasted', '*advantage*'], size=150)
    # ------------------------------------------------------------------ THE SHIFT: the same second in the practice court
    a, z = SHIFT
    p1 = L.see(G, ['O1', 'X2', 'X5', coach], [f], 60, 79, 36, (0.08, 0.08, 0.40, 0.08))
    L.world_shift('shift', a, z, 7.0, G, f, z, [(1.7, p00), (3.3, p0), (5.9, p1)], 'O1', [('run', 20, 1.0)], 'the game becomes the practice court round the player who made the mistake; the camera ends behind the coach, who stops the play', wave=WAVE, allow=free)
    L.drill_title(4.95, 6.98, 'E2A Coaching Lab', 'Drill 001', 'Continuous 3v2', size=112, plate=True)

    # ------------------------------------------------------------------ SETUP
    L.shot('lanes', 7.0, G, 8.35, [('run', 20, 1.0)], None, 'tactical', 'elevated, from the side line: three lanes one behind the other, everybody large', role='aerial',
           run=track([(0, ['O1', 'O2', 'O3'], {'ball': False})], [(0, 114), (2.3, 104)], [(0, 74), (2.3, 75)], [(0, 34)], safe=(0.07, 0.07, 0.35, 0.16), look=0.2), floor=[lanes([5.7, 0.0, -5.7], 7.5, 9.32, 0.12)], allow=free)
    L.panel(7.06, 9.26, 'Setup', '3 attackers', 'Half court · 3 lanes')
    two = L.see(R, ['X2', 'X5'], [0.2, 1.8], 26, 72, 32, (0.1, 0.1, 0.36, 0.2))
    two2 = L.see(R, ['X2', 'X5'], [0.2, 1.8], 12, 70, 32, (0.1, 0.1, 0.36, 0.2))
    L.shot('tandem', 9.32, R, 0.02, [('run', 20, 1.0)], two, 'social', 'two defenders one behind the other: top and rim', legs=[(0, 1.8, two2)], allow=free, floor=[ring(['X2'], 'defender', 9.4, 11.05)])
    far = L.see(R, ['X5', 'X2'], [1.8, 3.3], 156, 79, 38, (0.1, 0.14, 0.36, 0.1))
    far2 = L.see(R, ['X5', 'X2'], [1.8, 3.3], 144, 79, 38, (0.1, 0.14, 0.36, 0.1))
    L.shot('behind', 11.08, R, 1.78, [('run', 20, 1.0)], far, 'social', 'from behind the rim defender: what the two of them see coming', legs=[(0, 1.7, far2)], floor=[ring(['X5'], 'defender', 11.6, 12.65)], allow=free)
    L.panel(9.4, 12.66, 'Setup', '2 defenders', 'One top · one rim')

    # ------------------------------------------------------------------ THE REP, as the coach sees it
    m = R.M
    fd = L.see(R, ['O1', coach], [3.5, 4.6], 62, 79, 34, (0.1, 0.1, 0.36, 0.16))
    fd2 = L.see(R, ['O1', coach], [4.0, 5.2], 74, 78, 34, (0.1, 0.1, 0.36, 0.16))
    L.shot('feed', 12.7, R, 3.4, [('run', 20, 1.0)], fd, 'social', 'the coach starts the rep from outside the court: pass to the middle', legs=[(0, 1.9, fd2)], allow=free)
    L.panel(12.76, 14.56, 'Coach starts', 'Feed the middle')
    L.shot('coach', 14.6, R, 5.3, [('run', 20, 1.0)], None, 'social', 'COACHING PERSPECTIVE: the side line walks with the play, drive, pass and catch in one piece',
           run=track([(0, ['O1', coach], {}), (1.5, ['O1', 'X2'], {}), (2.4, ['O1', 'X2', 'O2'], {})], [(0, 58), (1.9, 76), (3.9, 88)], [(0, 78), (3.9, 74)], [(0, 40)], safe=(0.08, 0.08, 0.34, 0.2)), allow=free)
    L.panel(15.2, 18.4, "Coach's view", 'Watch the decision')
    p = m['pass1']
    L.shot('wide', 18.46, R, 6.3, [('run', 20, 1.0)], None, 'tactical', 'cue one: the wings stay wide', role='aerial', run=track([(0, ['O1', 'O2', 'O3'], {'ball': False})], [(0, 110), (0.95, 104)], [(0, 72)], [(0, 34)], safe=(0.07, 0.07, 0.35, 0.18), look=0.15),
           floor=[{'painter': 'spacingGrid', 'args': {'ids': ['O1', 'O2', 'O3'], 'numbers': False}, 'clip': [18.5, 19.4], 'in': 0.15, 'out': 0.0}], again='the same rep, cue by cue', allow=free)
    L.panel(18.5, 19.38, 'Watch 1', 'Wide wings', join=True)
    L.shot('commits', 19.42, R, 6.43, [('run', 20, 1.0)], None, 'social', 'cue two: the defender steps up to the ball', run=track([(0, ['O1'], {}), (0.7, ['O1', 'X2'], {})], [(0, 48), (1.5, 62)], [(0, 77)], [(0, 34)], safe=(0.1, 0.1, 0.35, 0.16), look=0.15),
           floor=[ring(['X2'], 'defender', 20.1, 20.95)], again='the same step from the floor', allow=['contact', *free])
    L.panel(19.42, 20.92, 'Watch 2', 'Defender commits', join=True)
    L.shot('ontime', 20.96, R, 7.97, [('run', 20, 1.0)], None, 'social', 'cue three: now the pass, the wing is alone', run=track([(0, ['O1', 'X2', 'O2'], {}), (0.9, ['O2'], {})], [(0, 74), (1.5, 66)], [(0, 74)], [(0, 40)], safe=(0.05, 0.05, 0.35, 0.18), look=0.2),
           floor=[ring(['O2'], 'open', 21.5, 22.5)], again='the pass with its reason', allow=free)
    L.panel(20.96, 22.46, 'Watch 3', 'Pass on time', join=True)

    # ------------------------------------------------------------------ STOP AND CORRECT
    m = E.M
    e, stop = m['pass1'], m['STOP']
    L.shot('early', 22.52, E, 6.67, [('run', 20, 1.0)], None, 'tactical', 'the error: the ball leaves, both defenders are still at home (same camera as the corrected rep)',
           run=track([(0, ['O1'], {}), (0.85, ['O1', 'X2', 'O2'], {})], [(0, 80), (1.0, 73), (1.6, 70)], [(0, 74), (1.6, 70)], [(0, 40)], safe=(0.04, 0.04, 0.33, 0.2), look=0.25), floor=[ring(['O1'], 'error', 23.42, 24.19)], allow=free)
    L.panel(22.56, 24.18, 'Error', 'Pass too early', tone='error')
    st = L.see(E, [coach], [stop + 0.2, stop + 0.9], 128, 84, 34, (0.16, 0.16, 0.33, 0.03))
    st2 = L.see(E, [coach], [stop + 0.4, stop + 0.9], 116, 84, 34, (0.14, 0.14, 0.33, 0.02))
    L.shot('stop', 24.2, E, 8.35, [('run', 20, 1.0)], st, 'social', 'the coach, outside the line, arm up: the rep stops', legs=[(0, 0.96, st2)], allow=free)
    L.panel(24.24, 25.12, 'Coach', 'Stop · reset')
    why = L.see(E, ['O1', 'O2', 'X2', 'X5'], [e, e + 1.5], 72, 62, 44, (0.11, 0.05, 0.34, 0.18))
    L.shot('why', 25.16, E, e - 0.02, [('hold', 1.42), ('run', 20, 1.0)], why, 'tactical', 'the picture of the error: nobody within a step of the ball; then both defenders have time', role='aerial', push=0.015,
           floor=[ring(['O1'], 'error', 25.25, 26.6), ring(['X2', 'X5'], 'defender', 26.9, 28.5)], again='the moment of the pass from above', allow=free)
    L.panel(25.2, 28.48, 'Why', 'Nobody committed')
    k = m['BACK']
    tk = L.see(E, [coach, 'O1', 'O2'], [k - 0.6, k + 0.4], 48, 78, 34, (0.06, 0.06, 0.34, 0.12))
    tk2 = L.see(E, [coach, 'O1', 'O2'], [k, k + 1.0], 58, 78, 34, (0.06, 0.06, 0.34, 0.12))
    L.shot('reset', 28.54, E, k - 0.7, [('run', 20, 1.0)], tk, 'social', 'the ball goes back to #1; the coach shows the place where the defender has to be drawn', legs=[(0, 1.9, tk2)], allow=free)
    L.panel(28.6, 30.36, 'Reset · correct', 'Commit first')
    # THE REPAIR of the pass at 33 s: drive, commit, pass, catch, extra pass, lay-up. One camera, one take, real time
    m = R.M
    q = lambda t: round(t - 6.07, 3)
    L.shot('again', 30.4, R, 6.07, [('run', 20, 1.0)], None, 'tactical', 'ONE uncut elevated shot from the side line: he keeps the ball until #4 comes, pass, catch, extra pass, lay-up',
           run=track([(0, ['O1'], {}), (q(6.9), ['O1', 'X2'], {}), (q(7.95), ['O1', 'X2', 'O2'], {}), (q(8.75), ['O2', 'X5'], {}), (q(9.7), ['O2', 'X5', 'O3'], {}), (q(10.4), ['O2', 'X5', 'O3'], {'rim': True})],
                     [(0, 80), (1.9, 72), (2.6, 70), (4.3, 30), (5.9, 20)], [(0, 74), (2.4, 69), (3.2, 69), (5.9, 73)], [(0, 40)], safe=(0.04, 0.04, 0.33, 0.2), look=0.3, calm=0.5),
           floor=[ring(['X2'], 'defender', 31.6, 32.4), ring(['O2'], 'open', 32.5, 33.6)], again='the rep again, corrected', allow=free)
    L.panel(30.44, 33.3, 'Correct the timing', 'Commit, then pass', tone='good', size=74)
    L.panel(34.3, 36.32, 'Progression', '3v2 → 2v1')

    # ------------------------------------------------------------------ PROGRESSION: from here to the end one piece of time
    go = L.see(C, [coach], [0.4, 1.0], -60, 84, 34, (0.12, 0.12, 0.34, 0.03))
    go2 = L.see(C, [coach], [0.4, 1.0], -70, 84, 34, (0.12, 0.12, 0.34, 0.03))
    L.shot('go', 36.36, C, 0.16, [('run', 20, 1.0)], go, 'social', 'the ball falls through the net: meanwhile the coach sends the two defenders to the other end', legs=[(0, 0.9, go2)], allow=free)
    L.shot('flip', 37.2, C, 1.0, [('run', 20, 1.0)], None, 'tactical', 'the two defenders attack the other basket', whole=True,
           run=track([(0, ['O2', 'O5'], {})], [(0, -106), (1.9, -82)], [(0, 74)], [(0, 36)], safe=(0.08, 0.08, 0.35, 0.18)), floor=[ring(['O2', 'O5'], 'attacker', 37.3, 38.9)], allow=free)
    L.panel(36.4, 39.12, 'Progression', '2 on 1', 'Defenders attack')
    L.shot('back', 39.18, C, 2.98, [('run', 20, 1.0)], None, 'social', 'meanwhile the middle attacker is the only one who sprints back',
           run=track([(0, ['X1'], {'ball': False})], [(0, -64), (2.1, -36)], [(0, 77)], [(0, 38)], safe=(0.24, 0.24, 0.37, 0.16), look=0.15), floor=[ring(['X1'], 'defender', 39.3, 41.1)], allow=free)
    L.panel(39.22, 41.2, 'Rotation', '#1 sprints back')
    L.shot('next', 41.24, C, 5.04, [('run', 20, 1.0)], None, 'social', 'the next three step on to the half-court line',
           run=track([(0, ['O1', 'X5', 'O3'], {'ball': False})], [(0, -58), (1.6, -70)], [(0, 76)], [(0, 34)], safe=(0.08, 0.08, 0.35, 0.14), look=0.12), allow=free)
    L.panel(41.28, 42.8, 'Rotation', 'Next 3 step on')

    # ------------------------------------------------------------------ TAKEAWAY
    L.shot('decide', 42.84, C, 6.64, [('run', 20, 1.0)], None, 'social', 'the 2v1 ends well: commit, pass, lay-up',
           run=track([(0, ['O2', 'O5', 'X1'], {}), (1.0, ['O5', 'X1'], {'rim': True})], [(0, -80), (2.9, -58)], [(0, 74)], [(0, 34)], safe=(0.08, 0.08, 0.34, 0.2)), allow=free)
    L.panel(43.6, 45.78, 'Coaching cue', 'Force a decision')
    e1 = L.see(C, [coach], [9.8, 11.0], -110, 82, 34, (0.36, 0.14, 0.38, 0.05))
    e2 = L.see(C, [coach, 'O1', 'X5'], [11.0, 13.0], -104, 81, 34, (0.07, 0.13, 0.40, 0.05))
    L.shot('end', 45.84, C, 9.64, [('run', 20, 1.0)], e1, 'social', 'the coach, the next three ready: the drill goes on', legs=[(0.2, 3.4, e2)], push=0.0, allow=free)
    L.drill_title(45.95, END, 'E2A Coaching Lab', 'Save this drill', plate=True)
    L.subtitles(SUBS)
    return L


def finish(e):
    """what only this film needs: the house gets up during the break"""
    for s in e['shots']:
        if s.get('style') == 'matchNight':
            s['rise'] = 1.2
    return e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True), ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')), ap.add_argument('--mix'), ap.add_argument('--srt'), ap.add_argument('--tier')
    a = ap.parse_args()
    L = build(a.anim, a.tier)
    e, _ = upgrade(finish(L.film(END)), 'v3', tier=a.tier)
    if a.mix:
        e['audio'] = [{'src': a.mix, 'from': 0, 'at': 0, 'gainDb': 0}]
    json.dump(e, open(a.out, 'w'))
    if a.srt:
        open(a.srt, 'w').write(L.srt())
    print(a.out, len(e['shots']), 'shots', os.path.getsize(a.out) // 1000, 'KB')


if __name__ == '__main__':
    main()
