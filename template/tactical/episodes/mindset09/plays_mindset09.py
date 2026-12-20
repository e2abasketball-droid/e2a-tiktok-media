#!/usr/bin/env python3
"""E2A MINDSET EP09 - THE DIFFERENCE BETWEEN A LEADER AND A BOSS (owner brief 20 Dec 2026).

Basketball situation (validated X-Out V2 possession, tactical/episodes/xout/v2/plays_xout_v2.py, reused untouched):
  the low man X4 walls the baseline drive (correct help), the driver skips to the corner, the weak-side wing X3 waits for
  the catch (the mistake), open corner three. Generic characters only; X1 = the captain (best player).
Plays written here (both continue the SAME failed possession after the make with body language, opt-in v33gesture):
  m09-boss    the captain walks over and points at X3 in front of everyone; X3 drops his head, X4 / X5 hands on hips,
              X2 turns away. Nobody talks.
  m09-leader  the captain walks over, shows X3 the sink spot (direct), owns his part (hand on chest), claps;
              X3 answers with a clap, the others gather toward them.
  The correct execution afterwards = xout2 (sink early, X-out rotation on the pass, swing covered).
  python3 tactical/episodes/mindset09/plays_mindset09.py -> tactical/plays/m09-*.json
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
XV2 = os.path.join(HERE, '..', 'xout', 'v2')
sys.path.insert(0, XV2)
import plays_xout_v2 as XV  # noqa: E402
from plays_xout_v2 import r3, toward  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', 'plays')
E = lambda xy: [round(-xy[0], 3), round(xy[1], 3)]          # coach frame -> engine frame
SINK = XV.SINK
INDEX = {}


def failed_possession(pid, title):
    """the X-Out V2 failed branch, move for move (plays_xout_v2.failed)"""
    p, t_pick = XV.shared(pid, title)
    p.move('X3', 0.9, [(-4.25, 6.15)], 'adjust', tag='glued to O3: no sink (the mistake)')
    rel, c = XV.finish_shared(p, t_pick)
    p.move('X3', r3(c + 0.08), [toward((-4.25, 6.15), (-6.85, 1.3), 1.9)], 'sprint', vmax=5.4, tag='leaves on the catch: too late')
    p.move('X4', r3(c - 0.15), [(-3.9, 2.0)], 'sprint', vmax=5.6, tag='tries to get back to his corner')
    p.guard('X4', 'O4', r3(c - 0.15))
    p.shot('O4', r3(c + 0.5), three=True, make=True)
    return p


def after_make(p, t0):
    """the offence jogs back up the floor, AWAY from the defenders' scene (the corner shooter along the baseline to the
    right side, the left wing straight up and away); every defender then stands up (relaxed)"""
    lanes = {'O4': [(-3.0, 0.9), (2.5, 1.6), (5.4, 6.0), (4.8, 15.0)], 'O3': [(-3.6, 9.5), (-1.5, 15.0)],
             'O2': [(2.6, 5.5), (3.0, 15.0)], 'O5': [(6.2, 6.5), (5.0, 15.0)], 'O1': [(0.8, 11.0), (0.5, 15.0)]}
    for i, (o, pts) in enumerate(lanes.items()):
        p.move(o, r3(t0 - 0.5 + 0.12 * i), pts, 'jog', tag='back on offence: the other way, clear of the scene')


def relax(p, x, a, b, face):
    p.act(x, {'from': r3(a), 'to': r3(b), 'type': 'relax', 'face': face})


def reg(p, gestures, end, branch):
    p.finish(end=end)
    d = p.to_dict()
    XV.smooth_tracks(d, keep=('O2', 'X2', 'X3', 'X4'))
    d['v33pivotRate'] = True
    d['v33faceUp'] = True
    d['v33gesture'] = gestures
    d['branch'] = branch
    d['learnMeta']['taught'] = [{'x': 'X1', 't0': 5.6, 't1': end, 'why': branch}]
    INDEX[p.pid] = {'title': p.title, 'duration': d['duration'], 'marks': p.marks}
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)


def boss():
    p = failed_possession('m09-boss', 'Mindset EP09: the boss - blames a teammate in public after the open three')
    T = r3(p.marks['shot'] + 1.45)                     # the ball drops through
    p.mark('REACTION', T)
    after_make(p, T)
    x3 = p.pos('X3')
    e1 = p.move('X1', T, [toward(x3, (0.55, 6.6), 2.0)], 'adjust', dur=2.0, tag='the captain walks over')
    p.mark('CAPTAIN_ARRIVES', e1)
    END = r3(e1 + 3.6)
    relax(p, 'X1', T, END, 'X3')
    relax(p, 'X3', T, r3(e1 + 1.6), 'X1')
    relax(p, 'X3', r3(e1 + 1.6), END, -1.9)           # turns half away, head down
    p.move('X4', r3(T + 0.2), [(-4.6, 3.0)], 'walk', tag='walks out of the corner')
    relax(p, 'X4', T, END, 'X1')
    relax(p, 'X2', T, END, 1.2)                         # turns away from the scene
    p.move('X2', r3(T + 0.6), [(1.8, 3.6)], 'walk')
    relax(p, 'X5', T, END, 'X1')
    p.move('X5', r3(T + 0.4), [(4.4, 2.6)], 'walk')
    g = {'X1': [{'g': 'point', 'from': r3(e1 - 0.15), 'to': r3(END - 0.5), 'at': 'X3', 'b': 0.28}],
         'X3': [{'g': 'down', 'from': r3(e1 + 1.0), 'to': r3(END + 1.0), 'b': 0.6}],
         'X4': [{'g': 'hips', 'from': r3(e1 + 0.3), 'to': r3(END + 1.0), 'b': 0.4}],
         'X5': [{'g': 'hips', 'from': r3(e1 + 0.8), 'to': r3(END + 1.0), 'b': 0.4}]}
    p.mark('POINT', r3(e1 - 0.15))
    p.mark('HEAD_DOWN', r3(e1 + 1.0))
    reg(p, g, END, 'MINDSET09_BOSS')


def leader():
    p = failed_possession('m09-leader', 'Mindset EP09: the leader - names the fix, shows the spot, owns his part')
    T = r3(p.marks['shot'] + 1.45)
    p.mark('REACTION', T)
    after_make(p, T)
    x3 = p.pos('X3')
    spot = (round(x3[0] + 0.55, 3), round(x3[1] + 1.35, 3))     # above X3: the sink spot is then at his side-front
    e1 = p.move('X1', T, [spot], 'walk', dur=2.4, tag='the captain walks over, close')
    p.mark('CAPTAIN_ARRIVES', e1)
    END = r3(e1 + 4.6)
    t_dir, t_chest, t_clap = r3(e1 - 0.05), r3(e1 + 1.45), r3(e1 + 2.75)
    p.mark('SHOWS_SPOT', t_dir)
    p.mark('OWNS_IT', t_chest)
    p.mark('CLAP', t_clap)
    relax(p, 'X1', T, END, 'X3')
    relax(p, 'X3', T, END, 'X1')
    p.move('X4', r3(T + 0.2), [(-4.55, 3.55)], 'walk', tag='joins')
    relax(p, 'X4', T, END, 'X1')
    p.move('X2', r3(T + 0.9), [(-1.6, 3.9)], 'walk', tag='comes over')
    relax(p, 'X2', T, END, 'X1')
    p.move('X5', r3(T + 1.1), [(-1.2, 2.6)], 'walk', tag='comes over')
    relax(p, 'X5', T, END, 'X1')
    g = {'X1': [{'g': 'direct', 'from': t_dir, 'to': r3(t_dir + 1.3), 'at': E(SINK), 'hand': 1, 'b': 0.3},
                {'g': 'chest', 'from': t_chest, 'to': r3(t_chest + 1.2), 'b': 0.28},
                {'g': 'clap', 'from': t_clap, 'to': r3(t_clap + 1.3), 'b': 0.22}],
         'X3': [{'g': 'clap', 'from': r3(t_clap + 0.35), 'to': r3(t_clap + 1.35), 'b': 0.22}],
         'X4': [{'g': 'clap', 'from': r3(t_clap + 0.5), 'to': r3(t_clap + 1.4), 'b': 0.22}]}
    reg(p, g, END, 'MINDSET09_LEADER')


if __name__ == '__main__':
    boss()
    leader()
    json.dump(INDEX, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in INDEX.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items() if m.isupper() or m in ('shot', 'shot_in')})
