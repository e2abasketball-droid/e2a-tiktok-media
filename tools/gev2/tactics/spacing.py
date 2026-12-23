"""E2A Graphics Engine V2 / tactics: SPACING. Distances, occupied areas, passing lines, penetration lanes and cut timing measured on
the tracks of any play. report(play) returns numbers and a list of timed warnings; nothing is hand-placed.
"""
import math

from geo import DT, HOOP, F, arm, ball_z, clamp, dot, in_corner, in_paint, is_three, seg, side, time_for, unit

MIN_GAP = 2.8            # m between two attackers who are not in a screen, hand-off or cut (template/src/lab/vi TH.tooClose)
IDEAL = (3.6, 7.5)       # m to the nearest team mate for perimeter players (European spacing: 4-5 m)
LANE_CLEAR = 1.2         # m of clearance of a penetration lane to call it open (vi TH.driveOpen)
DRIVE_LANE = 0.95        # m: a team mate this close to the driver's path closes his own lane


class State:
    """fast access to a play: positions, velocities, ball owner"""

    def __init__(self, play, hz=50):
        self.play, self.dur, self.hz = play, float(play['duration']), hz
        self.dt = 1.0 / hz
        self.n = int(round(self.dur * hz)) + 1
        self.t = [k / hz for k in range(self.n)]
        self.off = [p['id'] for p in play['players'] if p['team'] == 'O']
        self.deff = [p['id'] for p in play['players'] if p['team'] == 'X']
        self.P, self.V = {}, {}
        for i, w in play['tracks'].items():
            E = F.EngineTrack(w)
            p = [complex(*E.pos(t)) for t in self.t]
            self.P[i] = p
            self.V[i] = [(p[min(k + 1, self.n - 1)] - p[max(k - 1, 0)]) * hz / max(1, min(k + 1, self.n - 1) - max(k - 1, 0)) for k in range(self.n)]
        self.holder, self.live, self.flight = [None] * self.n, [False] * self.n, [None] * self.n
        for e in play['ball']:
            if e['type'] == 'hold':
                for k in range(self.k(e['from']), self.k(e['to']) + 1):
                    self.holder[k], self.live[k] = e['player'], bool(e.get('dribble'))
        for e in play['ball']:
            if e['type'] != 'hold':
                for k in range(self.k(e['t0']) + 1, self.k(e['t1'])):
                    self.holder[k], self.flight[k] = None, e
        self.end_k = next((self.k(e['t0']) for e in play['ball'] if e['type'] in ('shot', 'layup')), self.n - 1)
        self.guards = {p['id']: p.get('guards') for p in play['players'] if p['team'] == 'X'}

    def k(self, t):
        return max(0, min(self.n - 1, int(round(t * self.hz))))


def flight_clearance(S, e):
    """the ball of a real pass against every defender where he IS at that moment: smallest (distance - arm reach at the height of
    the ball), who, when (s after the release), ball height. > 0 = the ball really clears everybody."""
    k0, k1 = S.k(e['t0']), S.k(e['t1'])
    A, B = S.P[e['from']][k0], S.P[e['to']][k1]
    best = (9.0, None, 0.0, 0.0)
    for k in range(k0 + 2, max(k0 + 3, k1 - 1)):
        u = (S.t[k] - e['t0']) / max(1e-6, e['t1'] - e['t0'])
        Q, z = A + (B - A) * u, ball_z(e, u)
        for d in S.deff:
            m = abs(S.P[d][k] - Q) - arm(z)
            if m < best[0]:
                best = (m, d, S.t[k] - e['t0'], z)
    return best


def openness(S, a, b, k, speed=8.5, skip=()):
    """metres of margin of the straight passing line a -> b at step k: for every defender, his distance to the line minus the arm
    (0.55 m) and minus the ground he covers after 0.25 s while the ball travels to that point. > 0 = open."""
    A, B = S.P[a][k], S.P[b][k]
    L = abs(B - A)
    best = (9.0, None, None)
    for d in S.deff:
        if d in skip:
            continue
        dd, u, q = seg(S.P[d][k], A, B)
        if u * L < 0.9 and dd > 0.35:                    # the man on the ball at the passer's end is not a lane defender
            continue
        tb = u * L / speed
        v = max(0.0, dot(S.V[d][k], unit(q - S.P[d][k])))
        m = dd - 0.55 - min(1.6, v * min(tb, 0.25) + (0.5 * 6.0 * max(0.0, tb - 0.25) ** 2 + v * max(0.0, tb - 0.25)))
        if m < best[0]:
            best = (m, d, u)
    return best


def on_line(D, A):
    """distance of a defender at D to the straight line A -> rim; 9 when he is behind the attacker"""
    dd, u, q = seg(D, A, HOOP)
    return dd if u > 0.02 else 9.0


def lane(S, i, k, skip=()):
    """clearance of the straight line player i -> rim against the defenders: (metres, defender)"""
    A = S.P[i][k]
    best = (9.0, None)
    for d in S.deff:
        if d in skip:
            continue
        dd, u, q = seg(S.P[d][k], A, HOOP)
        if u <= 0.02:
            continue
        if dd < best[0]:
            best = (dd, d)
    return best


def report(play, step=0.1, scr=()):
    S = State(play)
    screens = [(a['from'], a['to'], w, a.get('face')) for w, acts in (play.get('actions') or {}).items() for a in acts if a['type'] == 'screen']
    warn, rows = [], []
    open_w = {}

    def flag(code, key, t, text, val):
        w = open_w.get((code, key))
        if w and t - w['t1'] <= step * 2.5:
            w['t1'] = round(t, 2)
            if val < w['value']:
                w['value'], w['text'] = val, text
            return
        w = {'code': code, 'who': key, 't0': round(t, 2), 't1': round(t, 2), 'value': val, 'text': text}
        open_w[(code, key)] = w
        warn.append(w)
    K = max(1, int(round(step * S.hz)))
    corners = {'left': [], 'right': []}
    for k in range(0, S.end_k + 1, K):
        t = S.t[k]
        h = S.holder[k]
        busy = {w for a, b, w, _ in screens if a - 0.8 <= t <= b + 0.5}
        for i, a in enumerate(S.off):
            for b in S.off[i + 1:]:
                d = abs(S.P[a][k] - S.P[b][k])
                if a in busy or b in busy or d >= MIN_GAP:
                    continue
                moving = max(abs(S.V[a][k]), abs(S.V[b][k])) > 2.0
                if moving and d > 1.6:
                    continue                                  # a cutter running past a team mate
                flag('CROWDED', f'{a}-{b}', t, f'{a} and {b} are {d:.1f} m apart (one defender guards two)', round(d, 2))
        for nm, sg in (('left', 1), ('right', -1)):                 # seen by the coach: basket up, engine +x on the left
            corners[nm].append(any(in_corner(S.P[o][k]) and S.P[o][k].real * sg > 0 for o in S.off))
        if h and S.live[k] and abs(S.V[h][k]) > 2.5:          # the driver's path must be free of his own team mates
            u = unit(S.V[h][k])
            for o in S.off:
                if o == h or o in busy:
                    continue
                dd, uu, q = seg(S.P[o][k], S.P[h][k], S.P[h][k] + u * 2.5)
                if uu > 0.1 and dd < DRIVE_LANE:
                    flag('BLOCKS_DRIVE', o, t, f'{o} stands {dd:.1f} m from the path of {h}', round(dd, 2))
        paint = [o for o in S.off if in_paint(S.P[o][k]) and o != h]
        if len(paint) >= 2:
            flag('PAINT_FULL', ','.join(sorted(paint)), t, f"{' and '.join(sorted(paint))} are both in the lane", round(-len(paint), 1))
        near = [min((abs(S.P[o][k] - S.P[q][k]) for q in S.off if q != o), default=99.0) for o in S.off]          # one attacker alone (the ball laboratory) is never too close to anybody
        rows.append({'t': round(t, 2), 'min': round(min(near), 2), 'mean_nearest': round(sum(near) / len(near), 2),
                     'left': sum(S.P[o][k].real > 1 for o in S.off), 'right': sum(S.P[o][k].real < -1 for o in S.off),
                     'paint': len(paint), 'three': sum(is_three(S.P[o][k]) for o in S.off)})
    occ = {nm: round(sum(v) / max(1, len(v)), 2) for nm, v in corners.items()}
    if rows:
        if min(r['three'] for r in rows) <= 1:
            r = min(rows, key=lambda r: r['three'])
            warn.append({'code': 'NO_WIDTH', 'who': 'team', 't0': r['t'], 't1': r['t'], 'value': r['three'], 'text': f"only {r['three']} attackers behind the arc"})
    # passes: line, clearance of the real ball path, defender reaction distance at the catch
    passes = []
    for e in play['ball']:
        if e['type'] != 'pass':
            continue
        k0, k1 = S.k(e['t0']), S.k(e['t1'])
        A, B = S.P[e['from']][k0], S.P[e['to']][k1]
        near = flight_clearance(S, e)
        cd = min((abs(S.P[d][k1] - S.P[e['to']][k1]), d) for d in S.deff)
        passes.append({'from': e['from'], 'to': e['to'], 't0': e['t0'], 't1': e['t1'], 'length': round(abs(A - B), 2), 'speed': round(abs(A - B) / (e['t1'] - e['t0']), 1),
                       'clearance': round(near[0], 2), 'closest': near[1], 'at': round(near[2], 2), 'ball_height': round(near[3], 2), 'defender_at_catch': cd[1], 'distance_at_catch': round(cd[0], 2)})
        if near[0] < 0.0 and e.get('style') != 'handoff':
            warn.append({'code': 'PASS_LINE_TIGHT', 'who': f"{e['from']}->{e['to']}", 't0': round(e['t0'], 2), 't1': round(e['t1'], 2), 'value': round(near[0], 2),
                         'text': f"{near[1]} can touch the ball {near[2]:.2f} s after the release ({-near[0]:.2f} m inside his arms, ball at {near[3]:.1f} m)"})
    # cut timing: the cutter arrives when the ball can see him
    cuts = []
    for e in play['ball']:
        if e['type'] == 'pass':
            k1 = S.k(e['t1'])
            v = abs(S.V[e['to']][k1])
            if v > 1.0:
                cuts.append({'who': e['to'], 'catch': round(e['t1'], 2), 'speed': round(v, 1), 'in_stride': 1.0 < v < 5.5})
    warn.sort(key=lambda w: w['t0'])
    return {'play': play['id'], 'corners_occupied': occ, 'rows': rows, 'passes': passes, 'cuts': cuts, 'warnings': warn}
