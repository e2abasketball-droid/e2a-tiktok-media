"""E2A Graphics Engine V2.1 / QC: faults of the GAME that no other judge looks for (docs/graphics-engine-v2/kit/jurado.md has the whole table).

of_play(play)          only the play file: two balls, possession that jumps, ball carried without a dribble, players out of the court, passes nobody can throw,
                       a shot after the shot clock, attackers who stand still outside while the ball drives
of_bodies(A, play)     the baked bodies: a shooter with a foot on the three-point line, the ball out of bounds, a helper who stands upright, hands down in a
                       close-out, a ball faster than a pass can be
rings(piece)           rings on the floor that leave the feet they belong to or shake (scripts/gev2-vfx.mts check)

Not here because another judge has it: travel, double dribble, ball through a body, teleports (ball/validate.py); feet, bodies through each other
(judge_bodies.py); illegal or late screens, events that are not true (judge_game.py); essential players out of the picture (judge_camera.py).

  python3 tools/gev2/qc/judge_basketball21.py gev2-rotation-b [...] [--anims DIR]        the findings of a play of the library, without a film"""
import argparse
import json
import os
import re
import subprocess

import numpy as np

from piece import ANIM, TPL, Anim, find, runs                 # first: it puts the folders of the other judges on the path

import scenario as SC                                         # noqa: F401  (tactics folder: the same modules as judge_game)
import spacing as SP
from anim import Rig

HOOP = np.array([0.0, 1.575])
HALF_W, HALF_L, ARC, CORNER, CORNER_Y = 7.5, 14.0, 6.75, 6.60, 2.99      # m, FIBA half court
OUT_WARN, OUT_FAIL = 0.35, 0.9           # m, middle of the body beyond a line (a foot may step out without the ball)
CLOCK = 0.06                             # s, two events may meet with this much air or overlap
CARRY_WARN, CARRY_FAIL = 1.9, 2.6        # m with the ball in the hands: a gather and two steps of a man at speed, more is a run
PASS_WARN, PASS_FAIL = 15.0, 18.0        # m/s mean speed of a pass (a hard chest pass 11-13, the hardest measured near 18)
STILL, DRIVE = 0.35, 1.0                 # m and s: an attacker outside who moves less while the ball drives that long
UPRIGHT = 0.955                          # pelvis height of a set helper as a share of standing: above it his legs are straight
DOWN = -0.12                             # m, higher wrist under its shoulder at the end of a close-out
RING_OFF, RING_ACC = 9.0, 10.0           # cm from the planted feet and m/s2 (95 %): the clean plays have 3.6 to 6.1 cm and 6.8 to 7.4 m/s2
RINGS = ('playerRing', 'advantagePulse', 'contestClock', 'openShooter', 'spot')


def of_play(play):
    out, E, S = [], sorted(play['ball'], key=lambda e: e.get('from', 0) if e['type'] == 'hold' else e['t0']), SP.State(play)
    add = lambda level, code, text, t, v=None: out.append(find('basketball', level, code, text, play_t=t, value=v))       # noqa: E731
    who, end = None, None
    for e in E:
        a, b = (e['from'], e['to']) if e['type'] == 'hold' else (e['t0'], e['t1'])
        first = e['player'] if e['type'] != 'pass' else e['from']
        if end is not None and first != who:
            add('FAIL', 'possession', f'{who} has the ball and at {a:.2f} s {first} plays it: nobody passed, shot or lost it', a)
        if end is not None and a < end - CLOCK:
            add('FAIL', 'two balls', f'{who} still has the ball until {end:.2f} s and {first} already plays it at {a:.2f} s', a, end - a)
        elif end is not None and a > end + CLOCK:
            add('FAIL', 'nobody has the ball', f'for {a - end:.2f} s no player, pass or shot has the ball', end, a - end)
        if e['type'] == 'pass':
            v = abs(S.P[e['from']][S.k(a)] - S.P[e['to']][S.k(b)]) / max(b - a, 1e-3)
            if v > PASS_WARN:
                add('FAIL' if v > PASS_FAIL else 'WARN', 'impossible pass', f"{e['from']} to {e['to']} at {v:.0f} m/s: a hard pass has 11 to 13", a, v)
        if e['type'] == 'hold' and not e.get('dribble'):
            p = S.P[e['player']]
            far = max((abs(p[k] - p[S.k(a)]) for k in range(S.k(a), S.k(b) + 1)), default=0)
            nxt = next((q for q in E if q['type'] == 'layup' and abs(q['t0'] - b) < 0.1), None)              # two long steps into a layup or a dunk
            if far > (CARRY_WARN if not nxt else 3.4):
                add('FAIL' if far > (CARRY_FAIL if not nxt else 4.0) else 'WARN', 'ball carried', f"{e['player']} moves {far:.1f} m with the ball in his hands and no dribble", a, far)
        who, end = (e['to'] if e['type'] == 'pass' else e['player']), b
    for i, P in S.P.items():
        P = np.array([[z.real, z.imag] for z in P])
        o = np.maximum.reduce([np.abs(P[:, 0]) - HALF_W, -P[:, 1], P[:, 1] - HALF_L])
        for a, b in runs(o > OUT_WARN):
            if (b - a) * S.dt > 0.3 or o[a:b].max() > OUT_FAIL:
                add('FAIL' if o[a:b].max() > OUT_FAIL else 'WARN', 'out of the court', f'{i} is {o[a:b].max():.1f} m outside the lines', a * S.dt, o[a:b].max())
    c = play.get('shotClock')
    s = next((e for e in E if e['type'] in ('shot', 'layup')), None)
    if c and s and s['t0'] > c:
        add('FAIL', 'shot clock', f"the shot leaves at {s['t0']:.1f} s and the clock had {c:g} s at the start", s['t0'], s['t0'] - c)
    standing(play, S, add)
    return out


def drives(play, S):
    """[(handler, first, last sample)] stretches in which a dribbler comes more than 1.5 m closer to the rim, and the moment he picks the ball up"""
    out = []
    for e in play['ball']:
        if e['type'] == 'hold' and e.get('dribble'):
            a, b = S.k(e['from']), S.k(e['to'])
            r = [abs(z - complex(*HOOP)) for z in S.P[e['player']][a:b + 1]]
            k = m = int(np.argmin(r))
            while k > 0 and r[k - 1] >= r[k] - 0.004:
                k -= 1
            if r[k] - r[m] > 1.5 and (m - k) * S.dt >= DRIVE:
                out.append((e['player'], a + k, a + m))
    return out


def standing(play, S, add):
    """attackers without the ball outside who do not move while the ball drives (owner's spacing rules); the corners stay occupied, and one more may wait"""
    for who, a, b in drives(play, S):
        idle = [(max(abs(S.P[o][k] - S.P[o][a]) for k in range(a, b + 1)), o) for o in S.off if o != who and abs(S.P[o][a] - complex(*HOOP)) > 5.0]
        idle = [(d, o) for d, o in idle if d < STILL and not (abs(S.P[o][a].real) > 5.8 and S.P[o][a].imag < 3.5)]                # the corners stay occupied
        if len(idle) > 1:
            add('WARN', 'stands still', f"{', '.join(o for _, o in sorted(idle, key=lambda q: q[1]))} do not move ({max(d for d, _ in idle):.2f} m at most) while {who} drives", a * S.dt, len(idle))


def height(A, k):
    """pelvis height of a man who stands straight"""
    return float(Rig.get(A.players[k].rig).head[0][2] * A.players[k].sc)


def of_bodies(A, play, intel=None):
    out, fps = [], A.fps
    add = lambda level, code, text, f, v=None: out.append(find('basketball', level, code, text, play_t=f / fps, value=v))       # noqa: E731
    J, info = {}, {}

    def j(k):
        if k not in J:
            J[k] = A.joints(k)
        return J[k]
    F = lambda t: int(np.clip(round(t * fps), 0, A.n - 1))                                                                   # noqa: E731
    for e in play['ball']:
        if e['type'] == 'shot' and e.get('three') is not False:
            q, f = j(e['player']), F(e['t0'])
            z = np.minimum.reduce([q[n][:, 2] for n in ('heelL', 'heelR', 'toeL', 'toeR')])
            on = [k for k in range(max(0, f - int(0.7 * fps)), f + 1) if z[k] < 0.03]
            if on:
                k, m = on[-1], 1e9
                for s in 'LR':
                    if min(q['toe' + s][k, 2], q['heel' + s][k, 2]) < 0.05:
                        for n in ('toe' + s, 'heel' + s):
                            p = q[n][k, :2]
                            m = min(m, abs(p[0]) - CORNER if p[1] < CORNER_Y else np.linalg.norm(p - HOOP) - ARC)
                info['three_line_cm'] = round(100 * m, 1)
                if m < 0:
                    add('FAIL' if m < -0.02 else 'WARN', 'foot on the line', f"{e['player']} shoots a three with a foot {-m * 100:.0f} cm on or over the line", k, m)
        if e['type'] == 'hold':
            q, a, b = j(e['player']), F(e['from']), F(e['to'])
            m = np.full(b - a + 1, 9.0)
            for n in ('heelL', 'heelR', 'toeL', 'toeR'):
                p = q[n][a:b + 1]
                m = np.where(p[:, 2] < 0.04, np.minimum.reduce([m, HALF_W - np.abs(p[:, 0]), p[:, 1], HALF_L - p[:, 1]]), m)
            for u, w in runs(m < 0):
                add('FAIL' if w - u > 3 else 'WARN', 'ball out of bounds', f"{e['player']} has the ball and a foot {-m[u:w].min() * 100:.0f} cm over the line", a + u, m[u:w].min())
        if e['type'] == 'pass':
            x = A.ball.pos[F(e['t0']):F(e['t1']) + 1]
            v = float(np.percentile(np.linalg.norm(np.diff(x, axis=0), axis=1), 75) * fps) if len(x) > 4 else 0
            if v > PASS_WARN:
                add('FAIL' if v > PASS_FAIL else 'WARN', 'impossible pass', f"{e['from']} to {e['to']}: the ball flies at {v:.0f} m/s", F(e['t0']), v)
    marks, react = play.get('marks') or {}, (play.get('gev2') or {}).get('reactions') or []
    ends = [e['t0'] if e['type'] != 'hold' else e['to'] for e in play['ball']]
    for r in react:
        k, w = r['who'], r['what']
        if k not in A.players:
            continue
        if w.startswith('helps on') and 'help.set' in marks:
            a = marks['help.set']
            b = min([t for t in ends if t > a + 0.1], default=a + 0.4)
            h = float(np.median(j(k)['pelvis'][F(a):F(b) + 1, 2])) / height(A, k)
            info['helper_hips'] = round(h, 3)
            if h > UPRIGHT:
                add('WARN', 'upright helper', f'{k} stands in front of the ball with straight legs (hips at {h * 100:.0f} % of standing)', F(a), h)
        if w.startswith('closes out to '):
            o = w.split()[-1]
            a = r['stim'] + r['delay']
            c = next((e for e in play['ball'] if e['type'] == 'hold' and e['player'] == o and e['to'] > a), None)
            if c is None or o not in A.players:
                continue
            x, y = j(k), j(o)
            f0, f1 = F(max(a, c['from'])), F(c['to'])
            d = np.linalg.norm((x['pelvis'] - y['pelvis'])[f0:f1 + 1, :2], axis=1)
            if not len(d) or d.min() > 2.4:                                                      # he never arrives: an open shot, not a bad close-out
                continue
            f = f0 + int(d.argmin())
            up = max(float(x['wr' + s][q, 2] - x['sh' + s][q, 2]) for s in 'LR' for q in range(max(f0, f - 6), min(A.n, f + 7)))
            info.setdefault('closeout_hand_m', {})[f'{k} on {o}'] = round(up, 2)
            if up < DOWN:
                add('WARN', 'hands down', f'{k} closes out on {o} with both hands under his shoulders ({-up * 100:.0f} cm)', f, up)
    return out, info


def rings(piece):
    out, info = [], {}
    for s in piece.plays():
        if s.anim_path is None or not any(q.get('painter') in RINGS for t in piece.shots if t.id == s.id for q in t.spec.get('floor') or []):
            continue
        r = steady(s.anim_path)
        if r:
            info[s.id] = r
            if r['ring_acc'] > RING_ACC or r['off_cm'] > RING_OFF:
                out.append(find('basketball', 'WARN', 'unstable ring', f"{s.id}: the rings on the floor stand {r['off_cm']:.0f} cm off the feet and move with {r['ring_acc']:.0f} m/s2", shot=s.i + 1, value=r['ring_acc']))
    return out, info


def steady(anim_path):
    """how steady the ring of a player is on these bodies: distance to the planted feet and acceleration (95 %), hips to compare"""
    d, n = os.path.split(os.path.abspath(anim_path))
    r = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs', 'scripts/gev2-vfx.mts', 'check', n.split('.anim.json')[0], '--anims', d], cwd=TPL, capture_output=True, text=True)
    m = re.search(r'median ([\d.]+) cm.*ring ([\d.]+), hips ([\d.]+)', r.stdout)
    return {'off_cm': float(m[1]), 'ring_acc': float(m[2]), 'hips_acc': float(m[3])} if m else None


def judge(piece):
    out, info = [], {}
    for s in piece.plays():
        if not s.play or 'tracks' not in s.play:
            out.append(find('basketball', 'WARN', 'not judged', f'{s.id}: no play file found', shot=s.i + 1))
            continue
        f, A = of_play(s.play), piece.anim(s)
        if A is not None:
            g, info[s.id] = of_bodies(A, s.play, s.intel)
            f += g
        out += [piece.on_screen(x, s.id) for x in f]
    f, r = rings(piece)
    if r:
        info['rings'] = r
    return out + f, info


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('plays', nargs='+')
    p.add_argument('--anims', default=ANIM)
    a = p.parse_args()
    for i in a.plays:
        play = json.load(open(i if os.path.exists(i) else os.path.join(TPL, 'tactical', 'plays', i + '.json')))
        F, info, b = of_play(play), {}, os.path.join(a.anims, play['id'] + '.anim.json')
        if os.path.exists(b):
            g, info = of_bodies(Anim.load(b), play)
            F += g
            info['ring'] = steady(b)
        print(f"{play['id']}: {len(F)} findings {json.dumps(info)}")
        for f in F:
            print(f"  {f['level']} {f.get('play_t', 0):5.2f} s  {f['code']}: {f['text']}")


if __name__ == '__main__':
    main()
