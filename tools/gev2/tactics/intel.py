#!/usr/bin/env python3
"""E2A Graphics Engine V2 / tactics: TACTICAL INTELLIGENCE.   any play JSON -> <play>.intel.json

  python3 tools/gev2/tactics/intel.py template/tactical/plays/gev2-spain.json [...]      (writes next to the play, --out DIR to change)

Every event is measured on the final positions of the play (never on what the scenario wanted), so it also works on old plays:
  {type, t0, t1, players, geometry, score 0..1, text, short, how}
geometry is in engine metres (hoop at 0, 1.575); score = how much an effect may lean on it. verify() measures every event again on the
picture, sample by sample, and refuses events that contradict it (a passing window is only open while the ball path clears everybody).
"""
import argparse
import cmath
import itertools
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from geo import FT_Y, HOOP, KEY_W, PLAYS, arm, ball_z, clamp, cross, dot, in_corner, in_paint, is_three, seg, side, smooth, time_for, unit, xy  # noqa: E402
import screens as SC  # noqa: E402
import spacing as SP  # noqa: E402
from defense import shell_spot  # noqa: E402

LANE = 1.2            # m: nobody this close to the line player -> rim (vi/analytics TH.driveOpen)
REACT = 0.25          # s: a defender sees the pass (TH.defReact)
OPEN_M, TIGHT_M = 1.8, 1.0      # TH.shotOpen / shotTight
HELP_LINE, MAN_FAR = 1.6, 2.6   # TH.helpLine; how far from his own man a helper is
STEP = 2              # every 2nd step of the 50 Hz state = 25 Hz
RAYS = 24
PASS_MAX = 10.8      # m: longest pass that is called a window (a skip from the lane to the far corner is about 9-10 m)


class I:
    def __init__(self, play):
        self.play, self.S = play, SP.State(play)
        S = self.S
        self.ks = list(range(0, S.n, STEP))
        self.end = S.end_k
        self.passes = [e for e in play['ball'] if e['type'] == 'pass']
        self.fin = next((e for e in play['ball'] if e['type'] in ('shot', 'layup')), None)
        self.zone = bool(play.get('zone')) or play.get('gev2', {}).get('coverage', {}).get('scheme') == 'zone23'
        self.B = [self.ball(k) for k in range(S.n)]
        self.man = self.matchups()
        self.scr = {}
        for w, acts in (play.get('actions') or {}).items():
            for a in acts:
                if a.get('type') == 'screen' and a.get('face') in S.deff and w in S.off:
                    self.scr.setdefault(a['face'], []).append((float(a['from']) - 0.2, float(a['to']), w))
        self.ev = []

    # ---- basic pictures
    def ball(self, k):
        S = self.S
        if S.holder[k]:
            return S.P[S.holder[k]][k]
        e = S.flight[k]
        if e and e['type'] == 'pass':
            a, b = S.P[e['from']][S.k(e['t0'])], S.P[e['to']][S.k(e['t1'])]
            return a + (b - a) * clamp((S.t[k] - e['t0']) / (e['t1'] - e['t0']), 0, 1)
        if e:
            a = S.P[e['player']][S.k(e['t0'])]
            return a + (HOOP - a) * clamp((S.t[k] - e['t0']) / (e['t1'] - e['t0']), 0, 1)
        return self.B_prev(k)

    def B_prev(self, k):
        for j in range(k - 1, -1, -1):
            if self.S.holder[j]:
                return self.S.P[self.S.holder[j]][j]
        return HOOP

    def matchups(self):
        """who guards whom, from the positions (10 Hz, with inertia: a defender keeps his man until another fits clearly better)"""
        S = self.S
        cur = {d: S.guards.get(d) if S.guards.get(d) in S.off else None for d in S.deff}
        if any(v is None for v in cur.values()) or len(set(cur.values())) < len(cur):
            cur = dict(zip(S.deff, S.off))
        out, lastk, better = {}, -99, {}
        for k in range(S.n):
            if k - lastk >= 5:
                lastk = k
                B = self.B[k]
                T = {o: shell_spot(S.P[o][k], B) if abs(S.P[o][k] - B) > 0.6 else B + unit(HOOP - B) * 1.0 for o in S.off}
                best = min(itertools.permutations(S.off, len(S.deff)), key=lambda pr: sum(abs(S.P[d][k] - T[o]) + (0.0 if cur[d] == o else 1.5) for d, o in zip(S.deff, pr)))
                new = dict(zip(S.deff, best))
                key = tuple(best)
                better[key] = better.get(key, 0) + 1 if new != cur else 0
                if new != cur and better[key] >= 4:                  # 0.4 s in a row
                    cur, better = new, {}
            out[k] = dict(cur)
        return out

    def add(self, type_, k0, k1, players, geometry, score, text, short, how, **extra):
        S = self.S
        self.ev.append({'type': type_, 't0': round(min(S.t[k0], S.dur), 2), 't1': math.floor(min(S.t[min(k1, S.n - 1)], S.dur) * 100 + 1e-6) / 100, 'players': [p for p in players if p], 'geometry': geometry,
                        'score': round(clamp(score, 0.0, 1.0), 2), 'text': text, 'short': short, 'how': how, **extra})
        return self.ev[-1]

    def runs(self, ok, min_s=0.2, gap=0.09):
        """list of (k0, k1) over self.ks where ok(k); short interruptions are NOT bridged when they are longer than gap"""
        out, a, last = [], None, None
        dt = STEP / self.S.hz
        for k in self.ks:
            if k > self.end:
                break
            if ok(k):
                if a is None:
                    a = k
                last = k
            elif a is not None and (k - last) / self.S.hz > gap - 1e-9:
                out.append((a, last))
                a = None
        if a is not None:
            out.append((a, last))
        return [(a, b) for a, b in out if (b - a) / self.S.hz >= min_s - dt * 0.5]

    # ---- models
    def pass_options(self, k, h, r):
        """the best ball path h -> r released now: flat, bounce or over the top, from the chest or stepping 0.45 m to either side.
        margin = smallest (distance of a defender to the ball - his arms - the ground he can still cover after 0.25 s)"""
        S = self.S
        A0, B = S.P[h][k], S.P[r][k]
        L = abs(B - A0)
        if not 1.6 <= L <= PASS_MAX:
            return None
        n = unit(B - A0) * 1j
        best = None
        styles = [('chest', 9.0, None)] + ([('overhead', 10.5, 3.0 if L > 6 else 2.8)] if L > 3.2 else [])
        for off in (0.0, 0.45, -0.45):
            A = A0 + n * off
            for st, sp, arc in styles:
                T = L / sp
                e = {'t0': 0.0, 't1': T, 'style': st, 'arc': arc or 2.4}
                m, who, at = 9.0, None, 0.0
                for i in range(1, 12):
                    u = i / 12
                    tb = u * T
                    Q, z = A + (B - A) * u, ball_z(e, u)
                    for d in S.deff:
                        P, V = S.P[d][k], S.V[d][k]
                        w = Q - P - V * min(tb, REACT)
                        run = 0.0 if tb <= REACT else 0.5 * 6.0 * (tb - REACT) ** 2
                        x = abs(w) - arm(z) - (min(run, 1.6) if z < 2.75 else 0.0)
                        if x < m:
                            m, who, at = x, d, u
                    if best is not None and m <= best[0]:
                        break
                if best is None or m > best[0]:
                    best = (m, st, who, off, at, T)
        return best

    def arrival(self, k, o, reach=1.0):
        """(seconds until the nearest defender can contest o, who, distance now)"""
        S = self.S
        best = (9.0, None, 9.0)
        for d in S.deff:
            w = S.P[o][k] - S.P[d][k]
            t = time_for(max(0.0, abs(w) - reach), max(0.0, dot(S.V[d][k], unit(w))))
            for a in self.scr.get(d, ()):                              # a set screen stands in his way: 0.45 s to get round it
                if a[0] <= S.t[k] <= a[1] and seg(S.P[a[2]][k], S.P[d][k], S.P[o][k])[0] < 0.75 and a[2] != o:
                    t += 0.45
            if t < best[0]:
                best = (t, d, abs(w))
        near = min((abs(S.P[d][k] - S.P[o][k]), d) for d in S.deff)
        return best[0], near[1], near[0]

    def lane(self, k, o):
        m, d = SP.lane(self.S, o, k)
        return m, d

    def race(self, k, h):
        """seconds by which the driver beats the first defender on his line to the rim (he keeps at least 4.2 m/s); < 0 = somebody gets there first"""
        S = self.S
        P = S.P[h][k]
        L = abs(HOOP - P)
        v = max(4.2, abs(S.V[h][k]))
        best = (9.0, None)
        for d in S.deff:
            for i in range(2, 10):
                u = i / 11
                q = P + (HOOP - P) * u
                w = q - S.P[d][k]
                m = 0.12 + time_for(max(0.0, abs(w) - 0.55), max(0.0, dot(S.V[d][k], unit(w)))) - u * L / v
                if m < best[0]:
                    best = (m, d)
        return best

    def free_polygon(self, k, o, rmax=4.0):
        """points the attacker reaches before every defender (24 directions, both start from their present speed)"""
        S = self.S
        P, V = S.P[o][k], S.V[o][k]
        poly = []
        for i in range(RAYS):
            u = cmath.exp(2j * math.pi * i / RAYS)
            r = 0.0
            while r < rmax:
                q = P + u * (r + 0.25)
                if not (-7.3 < q.real < 7.3 and 0.2 < q.imag < 13.5):
                    break
                ta = time_for(r + 0.25, max(0.0, dot(V, u)))
                if any(time_for(max(0.0, abs(q - S.P[d][k]) - 0.6), max(0.0, dot(S.V[d][k], unit(q - S.P[d][k])))) < ta for d in S.deff):
                    break
                r += 0.25
            poly.append(P + u * max(r, 0.05))
        area = abs(sum(cross(poly[i], poly[(i + 1) % RAYS]) for i in range(RAYS))) / 2
        return [xy(p, 2) for p in poly], area

    # ---- events
    def sides(self):
        S = self.S
        name = {1: 'left', -1: 'right', 0: 'middle'}             # coach view: x mirrored, basket at the top
        lab = [side(self.B[k], 1.0) for k in range(S.n)]
        a = 0
        for k in range(1, self.end + 2):
            if k > self.end or lab[k] != lab[a]:
                if (k - a) / S.hz >= 0.3 and lab[a] != 0:
                    sg = lab[a]
                    m = (a + min(k, S.n) - 1) // 2
                    weak = [o for o in S.off if S.P[o][m].real * sg < -1.0]
                    wd = [d for d in S.deff if S.P[d][m].real * sg < -0.3]
                    self.add('ball_side', a, k - 1, [], {'side': name[sg], 'x_sign': sg, 'weak_attackers': weak, 'weak_defenders': wd}, 0.25,
                             f"Ball on the {name[sg]} side: {len(weak)} attackers and {len(wd)} defenders on the weak side", f'ball side {name[sg]}',
                             'ball more than 1.0 m off the middle line; players counted at half time of the interval')
                a = k

    def advantage(self):
        S = self.S
        done = None
        for a, b, h, first in self.possessions():
            on, hit, t_hit = None, 0, None
            for k in range(a, b + 1):
                H, VH = S.P[h][k], S.V[h][k]
                u = unit(HOOP - H)
                if not S.live[k]:
                    hit = 0
                    continue
                if on is None or abs(S.P[on][k] - H) > 3.2:
                    on = min(S.deff, key=lambda d: abs(S.P[d][k] - H))
                rel = S.P[on][k] - H
                front, lat = dot(rel, u), abs(cross(rel, u))
                if dot(VH, u) > 1.6 and 1.4 < abs(H - HOOP) < 8.6 and (front < 0.35 or lat > max(0.75, 0.62 * front)):
                    hit += 1
                else:
                    hit = 0
                if hit == 4 and t_hit is None:
                    cover = [d for d in S.deff if d != on and 0.3 < dot(S.P[d][k] - H, u) < 1.35 and abs(cross(S.P[d][k] - H, u)) < 0.55]
                    if cover:                                     # a switch or a hedge already stands in front of the ball: nothing is won
                        on, hit = cover[0], 0
                        continue
                    t_hit = k - 3
                    k1 = t_hit
                    while k1 < b and not (dot(S.P[on][k1] - S.P[h][k1], unit(HOOP - S.P[h][k1])) > 0.7 and abs(cross(S.P[on][k1] - S.P[h][k1], unit(HOOP - S.P[h][k1]))) < 0.6):
                        k1 += 1
                    hh, dd = S.P[h][t_hit], S.P[on][t_hit]
                    f0, l0 = dot(dd - hh, unit(HOOP - hh)), abs(cross(dd - hh, unit(HOOP - hh)))
                    ev = self.add('advantage', t_hit, max(k1, t_hit + 10), [h, on], {'attacker': xy(hh, 2), 'defender': xy(dd, 2), 'to_rim': xy(HOOP, 3), 'front_m': round(f0, 2), 'side_m': round(l0, 2)},
                                  0.95 if done is None else 0.7, f'{h} has beaten {on}: he is {l0:.1f} m off the line to the rim', f'{on} BEATEN',
                                  'driver moves to the rim at more than 1.6 m/s and his defender is no longer between him and the rim (less than 0.35 m in front, or further to the side than 0.62 x the distance in front) for 0.08 s, and nobody else stands in front of the ball within 1.35 m')
                    done = done or ev
        self.adv = done

    def possessions(self):
        """(k0, k1, holder, index)"""
        S, out, a = self.S, [], None
        for k in range(S.n + 1):
            h = S.holder[k] if k < S.n and k <= self.end else None
            if a is not None and h != a[1]:
                out.append((a[0], k - 1, a[1], len(out)))
                a = None
            if a is None and h:
                a = (k, h)
        return out

    def lanes(self):
        S = self.S
        for o in S.off:
            def ok(k):
                P = S.P[o][k]
                d = abs(P - HOOP)
                if not 1.6 < d < 8.0:
                    return False
                own = S.holder[k] == o
                run = dot(S.V[o][k], unit(HOOP - P)) > 1.5
                fl = S.flight[k]
                coming = fl is not None and fl['type'] == 'pass' and fl['to'] == o
                if not (own and (S.live[k] or d < 6.0) or run or coming):
                    return False
                return self.lane(k, o)[0] >= LANE
            for a, b in self.runs(ok, 0.2):
                ms = [self.lane(k, o)[0] for k in range(a, b + 1, STEP)]
                own = any(S.holder[k] == o for k in range(a, b + 1))
                d = abs(S.P[o][a] - HOOP)
                sc = 0.35 + 0.25 * clamp((min(ms) - LANE) / 1.0, 0, 1) + (0.25 if own else 0.05) + 0.1 * (d < 6)
                self.add('open_lane', a, b, [o, self.lane(b, o)[1]], {'from': xy(S.P[o][a], 2), 'to': xy(HOOP, 3), 'path': [xy(S.P[o][k], 2) for k in range(a, b + 1, 5)], 'clearance_m': round(min(ms), 2)}, sc,
                         f"{o} has a clear line to the rim ({min(ms):.1f} m from the nearest defender)", f'{o} LANE OPEN',
                         f'no defender closer than {LANE} m to the straight line player-rim, measured at every sample of the interval', ball=own)

    def windows(self):
        S = self.S
        self.win = []
        for a, b, h, i in self.possessions():
            nxt = next((e for e in self.passes if e['from'] == h and abs(S.k(e['t0']) - b) <= 2), None)
            for r in S.off:
                if r == h:
                    continue
                memo = {}

                def ok(k):
                    if not a <= k <= b:
                        return False
                    o = self.pass_options(k, h, r)
                    memo[k] = o
                    return o is not None and o[0] > 0.05
                rr = [(x, y) for x, y in self.runs(ok, 0.2)]
                for x, y in rr:
                    m = [memo[k][0] for k in range(x, y + 1) if k in memo]
                    o = memo[max((k for k in memo if x <= k <= y), key=lambda k: memo[k][0])]
                    T = o[5]
                    ka = min(S.n - 1, y + int(T * S.hz))
                    arr, nd, dist = self.arrival(y, r)
                    space = clamp((arr - T) / 0.8, 0, 1)                     # can anybody contest the catch?
                    dr = abs(S.P[r][y] - HOOP)
                    value = space * (1.0 if dr < 4.0 or is_three(S.P[r][y]) else 0.55)
                    actual = nxt is not None and nxt['to'] == r and y >= b - 3
                    sc = 0.18 + 0.22 * clamp(max(m) / 1.0, 0, 1) + 0.45 * value + (0.15 if actual else 0.0)
                    after = None if y >= b - 2 else self.pass_options(min(b, y + STEP), h, r)
                    closer = after[2] if after else None
                    thrown, how = None, 'over the top' if o[1] == 'overhead' else 'flat'
                    if actual:                                              # the pass that is really thrown: its own ball path, not the best one
                        c0 = SP.flight_clearance(S, nxt)
                        thrown = {'style': nxt.get('style', 'chest'), 'clearance_m': round(c0[0], 2), 'closest': c0[1], 'after_s': round(c0[2], 2), 'ball_height_m': round(c0[3], 2)}
                        how += f"; thrown as {'an' if thrown['style'][0] in 'aeiou' else 'a'} {thrown['style']} pass, {c0[0]:.1f} m from the reach of {c0[1]}" if c0[0] > 0.05 else f"; thrown as {'an' if thrown['style'][0] in 'aeiou' else 'a'} {thrown['style']} pass, right at the reach of {c0[1]}"
                    self.win.append(self.add('passing_window', x, y, [h, r], {'from': xy(S.P[h][y], 2), 'to': xy(S.P[r][y], 2), 'clearance_m': round(min(m), 2), 'best_clearance_m': round(max(m), 2),
                                                                            'style': o[1], 'step': o[3], 'flight_s': round(T, 2), 'nearest_defender_m': round(dist, 2), 'arrival_s': round(arr, 2), **({'thrown': thrown} if thrown else {})},
                                             sc, f"Window {h} to {r} is open, {min(m):.1f} m clear {how}" + (f', closed by {closer}' if closer else ''),
                                             f'{h}>{r} OPEN', 'ball path (flat or over the top, stepping up to 0.45 m) against every defender: distance - arms at the height of the ball - ground covered after 0.25 s, positive at every sample', actual=bool(actual), closed_by=closer))

    def catches(self):
        S = self.S
        for e in self.passes:
            k = S.k(e['t1'])
            r = e['to']
            arr, nd, dist = self.arrival(k, r)
            nxt = next((S.k(x['t0']) for x in self.passes if x['from'] == r and x['t0'] > e['t1']), self.end)
            P = S.P[r][k]
            dr = abs(P - HOOP)
            rng = is_three(P) or dr < 5.0
            state = 'open' if dist >= OPEN_M else 'tight' if dist >= TIGHT_M else 'contested'
            if rng:
                k1 = min(nxt, k + 25)
                while k1 > k and min(abs(S.P[d][k1] - S.P[r][k1]) for d in S.deff) < TIGHT_M:
                    k1 -= 1
                self.add('open_shooter' if state != 'contested' else 'contested_catch', k, max(k1, k + 5), [r, nd],
                         {'at': xy(P, 2), 'defender': xy(S.P[nd][k], 2), 'distance_m': round(dist, 2), 'arrival_s': round(arr, 2), 'three': is_three(P)},
                         0.4 + 0.5 * clamp((arr - 0.15) / 0.7, 0, 1) if state != 'contested' else 0.3, f"{r} catches with {nd} {dist:.1f} m away: {arr:.2f} s before anybody can contest", f'{r} {state.upper()} {arr:.1f}s',
                         'at the catch: nearest defender distance and the shortest time any defender needs to come within 1.0 m from his present speed', state=state)
            # closeout: the defender who runs at the catcher
            cand = [d for d in S.deff if dot(S.V[d][k], unit(P - S.P[d][k])) > 1.3 and abs(P - S.P[d][k]) > 1.3]
            if cand and (is_three(P) or dr > 4.2):                      # inside, a defender who runs at the catcher is a tag or a help, not a closeout
                d = min(cand, key=lambda d: abs(P - S.P[d][k]))
                k0 = k
                while k0 > S.k(e['t0']) and dot(S.V[d][k0 - 1], unit(P - S.P[d][k0 - 1])) > 0.6:
                    k0 -= 1
                k1 = k
                while k1 < min(nxt + 10, S.n - 1) and abs(S.P[d][k1] - S.P[r][k1]) > 1.3 and abs(S.V[d][k1]) > 0.5:
                    k1 += 1
                L = abs(S.P[d][k0] - S.P[r][k])
                if L > 2.0:
                    sp = max(abs(S.V[d][j]) for j in range(k0, k1 + 1))
                    self.add('closeout', k0, max(k1, k0 + 5), [d, r], {'from': xy(S.P[d][k0], 2), 'to': xy(S.P[d][k1], 2), 'path': [xy(S.P[d][j], 2) for j in range(k0, k1 + 1, 5)],
                                                                       'distance_m': round(L, 2), 'at_catch_m': round(abs(S.P[d][k] - P), 2), 'top_speed': round(sp, 1)},
                             0.3 + 0.12 * L, f'{d} closes out {L:.1f} m to {r}; {abs(S.P[d][k] - P):.1f} m short at the catch', f'{d} closeout {L:.1f} m',
                             'defender nearest to the catcher who runs at him: from his first step toward the catch point after the release until he is 1.3 m away or stops')

    def helps(self):
        S = self.S
        self.help = []
        if self.zone:
            return
        for d in S.deff:
            def ok(k):
                h = S.holder[k]
                m = self.man[k][d]
                if not h or m == h or self.man[max(0, k - 15)][d] == h:
                    return False
                H, P = S.P[h][k], S.P[d][k]
                far = abs(P - S.P[m][k])
                dd, u, q = seg(P, H, HOOP)
                return abs(H - HOOP) < 8.0 and abs(P - H) < 3.4 and dd < HELP_LINE and dot(P - H, unit(HOOP - H)) > 0.4 and far > MAN_FAR and \
                    (dot(S.V[d][k], unit(H - P)) > 0.8 or abs(P - H) < 1.8) and any(S.live[j] and S.holder[j] == h for j in range(max(0, k - 45), k + 1))
            for a, b in self.runs(ok, 0.14):
                h = S.holder[a]
                k0 = a
                while k0 > 0 and dot(S.V[d][k0 - 1], unit(S.P[h][k0 - 1] - S.P[d][k0 - 1])) > 0.5:
                    k0 -= 1
                k1 = b
                m = self.man[max(0, k0 - 2)][d]
                if m == h:
                    continue
                while k1 < self.end and S.holder[k1] == h and abs(S.P[d][k1] - S.P[h][k1]) < 2.2:
                    k1 += 1
                left = abs(S.P[d][k1] - S.P[m][k1])
                b0 = next((x for x in S.deff if x != d and self.man[k0][x] == h), None)
                near = lambda x, j: abs(S.P[x][j] - S.P[m][j])
                if b0 and min(near(b0, j) for j in range(max(0, k0 - 10), min(self.end, k0 + 25) + 1)) < 1.7 and near(b0, k1) < near(d, k1):
                    self.add('switch', k0, k1, [d, b0, h, m], {d: xy(S.P[d][k0], 2), b0: xy(S.P[b0][k0], 2), h: xy(S.P[h][k0], 2), m: xy(S.P[m][k0], 2)}, 0.85,
                             f'{d} and {b0} switch: {d} takes {h}, {b0} takes {m}', 'SWITCH', 'a defender leaves his man for the ball and the defender of the ball is at that moment closer than 1.7 m to the man who was left')
                    continue
                self.help.append((k0, k1, d, h, m))
                self.add('help_commit', k0, k1, [d, h, m], {'from': xy(S.P[d][k0], 2), 'to': xy(S.P[d][k1], 2), 'path': [xy(S.P[d][j], 2) for j in range(k0, k1 + 1, 5)], 'leaves': xy(S.P[m][k1], 2),
                                                           'left_m': round(left, 2), 'stops_ball_at_m': round(abs(S.P[d][k1] - S.P[h][k1]), 2)},
                         0.9, f'{d} leaves {m} to stop {h}: {m} is {left:.1f} m away from him', f'{d} HELPS, {m} FREE',
                         f'a defender whose man is not the ball holder steps onto the line ball-rim (closer than {HELP_LINE} m), toward a live dribble, more than {MAN_FAR} m away from his own man; t0 = his first step to the ball')

    def tags(self):
        """a defender who is not his man meets a roller or cutter in the paint area"""
        S = self.S
        for o in S.off:
            for d in S.deff:
                def ok(k):
                    m0 = self.man[max(0, k - 30)][d]
                    if m0 == o or self.zone:
                        return False
                    P = S.P[o][k]
                    u = unit(HOOP - P)
                    own = S.P[m0][k]
                    return abs(P - HOOP) < 5.2 and dot(S.V[o][k], u) > 1.5 and dot(S.P[d][k] - P, u) > 0.2 and dot(S.V[d][k], unit(P + S.V[o][k] * 0.3 - S.P[d][k])) > (1.0 if abs(S.P[d][k] - P) < 2.4 else 2.5) and abs(S.P[d][k] - P) < 4.5 and \
                        abs(own - S.P[d][k]) > MAN_FAR and (S.holder[k] != o or not S.live[k])
                for a, b in self.runs(ok, 0.16):
                    k0 = a
                    while k0 > 0 and dot(S.V[d][k0 - 1], unit(S.P[o][k0 - 1] - S.P[d][k0 - 1])) > 0.6:
                        k0 -= 1
                    m = self.man[max(0, a - 30)][d]
                    if m == o or any(x[2] == d and x[4] == m and x[0] <= b and x[1] >= k0 for x in self.help):
                        continue
                    self.help.append((k0, b, d, o, m))
                    kc = next((S.k(e['t1']) for e in self.passes if e['to'] == o and k0 <= S.k(e['t1']) <= b + 10), None)
                    late = f', late: {abs(S.P[d][kc] - S.P[o][kc]):.1f} m away at the catch' if kc is not None and abs(S.P[d][kc] - S.P[o][kc]) > 1.5 else ''
                    self.add('help_commit', k0, b, [d, o, m], {'from': xy(S.P[d][k0], 2), 'to': xy(S.P[d][b], 2), 'path': [xy(S.P[d][j], 2) for j in range(k0, b + 1, 5)], 'leaves': xy(S.P[m][b], 2), 'left_m': round(abs(S.P[d][b] - S.P[m][b]), 2)},
                             0.8, f'{d} leaves {m} to tag {o}{late}', f'{d} TAGS, {m} FREE', 'a defender who guards somebody else runs at a cutter or roller inside 5.2 m of the rim, from the rim side (closer than 2.4 m, or closer than 4.5 m at more than 2.5 m/s), more than 2.6 m away from his own man', kind='tag')

    def doubles(self):
        S = self.S

        def two(k):
            h = S.holder[k]
            return [d for d in S.deff if h and abs(S.P[d][k] - S.P[h][k]) < 1.45]
        for a, b in self.runs(lambda k: len(two(k)) >= 2, 0.2):
            m = (a + b) // 2
            h = S.holder[a]
            ds = sorted(two(m) or two(a), key=lambda d: abs(S.P[d][m] - S.P[h][m]))[:2]
            free = max(S.off, key=lambda o: 0 if o == h else min(abs(S.P[d][m] - S.P[o][m]) for d in S.deff))
            self.add('double_team', a, b, [h, *ds], {'ball': xy(S.P[h][m], 2), 'defenders': [xy(S.P[d][m], 2) for d in ds], 'most_open': free, 'most_open_m': round(min(abs(S.P[d][m] - S.P[free][m]) for d in S.deff), 2)}, 0.7,
                     f"{ds[0]} and {ds[1]} are both on {h}: four against three behind them, {free} is the most open", f'2 ON THE BALL', 'two defenders within 1.45 m of the ball holder for at least 0.2 s')

    def mismatches(self):
        S = self.S
        if self.zone:
            return
        for d in S.deff:
            nd = int(d[1:]) if d[1:].isdigit() else 0
            for a, b in self.runs(lambda k: abs((int(self.man[k][d][1:]) if self.man[k][d][1:].isdigit() else nd) - nd) >= 3 and abs(S.P[d][k] - S.P[self.man[k][d]][k]) < 2.5, 0.6):
                o = self.man[a][d]
                self.add('mismatch', a, b, [d, o], {'at': xy(S.P[o][a], 2)}, 0.5, f"{'Big' if nd >= 4 else 'Guard'} {d} is on {'guard' if nd >= 4 else 'big'} {o}", f'MISMATCH {o}',
                         'position numbers of the match-up differ by 3 or more for 0.6 s (1-2 guards ... 5 centre); the play file has no body sizes')

    def corners(self):
        S = self.S
        for nm, sg in (('left', 1), ('right', -1)):
            for a, b in self.runs(lambda k: not any(in_corner(S.P[o][k]) and S.P[o][k].real * sg > 0 for o in S.off), 1.0):
                q = complex(6.9 * sg, 1.4)
                nd = min(abs(S.P[d][k] - q) for d in S.deff for k in range(a, b + 1, 10))
                self.add('empty_corner', a, b, [], {'corner': nm, 'at': xy(q, 2), 'nearest_defender_m': round(nd, 2)}, 0.2 + 0.1 * (nd > 3), f'No attacker in the {nm} corner', f'{nm} corner empty', 'no attacker inside the corner area for at least 1.0 s')

    def weak_side(self):
        """after a help: who is left behind it? shooters on the side the helper left against the defenders that are still there"""
        S = self.S
        for k0, k1, d, h, m in self.help:
            if m is None:
                continue
            a = min(k0 + 5, self.end)
            sg = side(S.P[m][a], 0.8) or side(S.P[m][k1], 0.3)
            if not sg:
                continue
            att = [o for o in S.off if o != h and S.P[o][a].real * sg > 0.6 and abs(S.P[o][a] - HOOP) > 2.6]
            dfd = [x for x in S.deff if x != d and self.man[a][x] in att and abs(S.P[x][a] - S.P[h][a]) > 1.6]
            if len(att) < 2 or len(dfd) >= len(att):
                continue
            nx = next((e for e in self.passes if S.k(e['t1']) > a), None)
            b = min(self.end, S.k(nx['t1']) if nx else self.end)
            self.add('weak_side_focus', a, max(b, a + 10), [*att, *dfd], {'attackers': {o: xy(S.P[o][a], 2) for o in att}, 'defenders': {x: xy(S.P[x][a], 2) for x in dfd}, 'helper': xy(S.P[d][a], 2), 'numbers': [len(att), len(dfd)]}, 0.7,
                     f"{d} has left: {len(att)} attackers against {len(dfd)} on the side behind him", f'{len(att)} v {len(dfd)} BEHIND THE HELP', 'attackers on the side the helper left (farther than 2.6 m from the rim) against the defenders who still guard one of them; from 0.1 s after his first step until the next catch')

    def superiority(self):
        """numbers: 2 v 1 at the rim (any play) and the overloaded side of a zone"""
        S = self.S

        def rim(k):
            h = S.holder[k]
            if not h or abs(S.P[h][k] - HOOP) > 4.2:
                return [], []
            at = [h] + [o for o in S.off if o != h and abs(S.P[o][k] - HOOP) < 4.2]
            return at, [d for d in S.deff if any(SP.on_line(S.P[d][k], S.P[o][k]) < LANE for o in at)]
        for a, b in self.runs(lambda k: len(rim(k)[0]) >= 2 and len(rim(k)[1]) < len(rim(k)[0]), 0.2):
            at, df = rim(a)
            self.add('superiority', a, b, [*at, *df], {'attackers': {o: xy(S.P[o][a], 2) for o in at}, 'defenders': {d: xy(S.P[d][a], 2) for d in df}, 'to': xy(HOOP, 3), 'numbers': [len(at), len(df)]}, 0.85,
                     f"{len(at)} lines to the rim ({', '.join(at)}) against {len(df)} defender{'s' if len(df) != 1 else ''} ({', '.join(df) or 'nobody'})", f'{len(at)} v {len(df)} AT THE RIM',
                     f'ball holder and team mates closer than 4.2 m to the rim, against the defenders closer than {LANE} m to one of their straight lines to the rim', kind='rim')
        if not self.zone:
            return

        def load(k):
            sg = side(self.B[k], 1.0)
            at = [o for o in S.off if sg and S.P[o][k].real * sg > 2.0 and abs(S.P[o][k] - HOOP) < 8.2]
            df = [d for d in S.deff if sg and S.P[d][k].real * sg > 1.0]
            return at, df
        for a, b in self.runs(lambda k: len(load(k)[0]) >= 3, 0.3):
            m = (a + b) // 2
            at, df = load(m)
            self.add('superiority', a, b, [*at, *df], {'attackers': {o: xy(S.P[o][m], 2) for o in at}, 'defenders': {d: xy(S.P[d][m], 2) for d in df}, 'numbers': [len(at), len(df)]}, 0.75,
                     f"Overload: {len(at)} attackers on one side pull {len(df)} of the zone over; {5 - len(df)} left for the rest of the floor", f'OVERLOAD {len(at)}',
                     'attackers more than 2.0 m and defenders more than 1.0 m off the middle line on the ball side', kind='overload')

    def rotations(self):
        """arrows of defenders who end up on another man: from where he was to where he takes him"""
        S = self.S
        if self.zone:
            return
        for d in S.deff:
            k = 1
            while k <= min(S.n - 1, self.end + 10):
                if self.man[k][d] != self.man[k - 1][d]:
                    old, new = self.man[k - 1][d], self.man[k][d]
                    k0 = k
                    while k0 > 0 and dot(S.V[d][k0 - 1], unit(S.P[new][k] - S.P[d][k0 - 1])) > 0.5:
                        k0 -= 1
                    k1 = k
                    while k1 < min(S.n - 1, self.end + 15) and self.man[k1][d] == new and abs(S.P[d][k1] - S.P[new][k1]) > 1.4 and abs(S.V[d][k1]) > 0.5:
                        k1 += 1
                    if abs(S.P[d][k1] - S.P[d][k0]) > 1.4 and dot(S.P[new][k1] - S.P[d][k0], S.P[d][k1] - S.P[d][k0]) > 0:
                        self.add('rotation', k0, k1, [d, old, new], {'from': xy(S.P[d][k0], 2), 'to': xy(S.P[d][k1], 2), 'path': [xy(S.P[d][j], 2) for j in range(k0, k1 + 1, 5)], 'length_m': round(abs(S.P[d][k1] - S.P[d][k0]), 2)}, 0.65,
                                 f'{d} rotates from {old} to {new}', f'{d} -> {new}', 'the match-up measured from the positions changes and he has run more than 1.4 m toward the new man')
                k += 1

    def spaces(self, at):
        """free-space polygons for the players and times that matter"""
        S = self.S
        for o, a, b, why in at:
            fr = [(k, *self.free_polygon(k, o)) for k in range(a, b + 1, 5)]
            ar = [f[2] for f in fr]
            if max(ar) < 4.0:
                continue
            self.add('free_space', a, b, [o], {'frames': [{'t': round(S.t[k], 2), 'polygon': p, 'area_m2': round(x, 1)} for k, p, x in fr]}, 0.3 + 0.4 * clamp((max(ar) - 4) / 20, 0, 1), f'{o} owns {max(ar):.0f} m2 of floor: {why}', f'{o} SPACE {max(ar):.0f} m2',
                     '24 directions, up to 4 m: farthest point the attacker reaches before every defender, both from their present speed (7 m/s2 start, 6.5 m/s top); one polygon every 0.1 s')

    def screens(self):
        S = self.S
        for r in SC.check(self.play):
            if r['contact'] is None or r['verdict'] != 'LEGAL':
                continue
            k = S.k(r['contact'])
            p = (S.P[r['who']][k] + S.P[r['on']][k]) / 2
            u = r['for'] or self.S.guards.get(r['on'])
            k1 = min(S.n - 1, S.k(r['end']))
            d0 = abs(S.P[r['on']][k] - S.P[u][k])
            d1 = max(abs(S.P[r['on']][j] - S.P[u][j]) for j in range(k, min(S.n, k + 45)))
            j = k
            while j < min(S.n - 1, k + 60) and abs(S.P[r['on']][j] - S.P[r['who']][j]) < 0.95:
                j += 1
            held = (j - k) / S.hz
            self.add('screen_impact', k, min(max(k1, k + 10), k + 40), [r['who'], r['on'], u], {'point': xy(p, 2), 'screener': xy(S.P[r['who']][k], 2), 'defender': xy(S.P[r['on']][k], 2), 'distance_m': r['distance'], 'set_s_before': r['set_for'],
                                                                                          'separation_m': [round(d0, 2), round(d1, 2)], 'held_s': round(held, 2)}, 0.55 + 0.2 * clamp(d1 - d0, 0, 1) + 0.4 * clamp(held, 0, 0.6), f"{r['who']} screens {r['on']} and holds him {held:.1f} s: {u} gets {d1:.1f} m away from him",
                     f"SCREEN HITS {r['on']}", 'first moment the two bodies touch (centres closer than 0.82 m) with the screener already still; held = time until the defender is 0.95 m clear of him; separation = largest distance to the player he guards in the next 0.9 s', kind=r['kind'])

    def decisions(self):
        S = self.S
        times = []
        for k0, k1, d, h, m in self.help:
            if S.holder[k0] == h or S.holder[min(k0 + 8, S.n - 1)] == h:
                times.append((min(k0 + 8, self.end), h, f'{d} leaves {m}'))
        for e in self.passes:
            times.append((min(S.k(e['t1']) + 5, self.end), e['to'], f"catch from {e['from']}"))
        for e in self.passes[-1:]:                                                     # who throws the last pass has read something: he may throw it before a helper gets to him
            a = next((x for x in self.ev if x['type'] == 'advantage' and x['players'][0] == e['from'] and x['t0'] < e['t0'] <= x['t1'] + 0.03), None)
            w = next((x for x in self.ev if x['type'] == 'passing_window' and x['players'] == [e['from'], e['to']] and x['t0'] < e['t0'] <= x['t1'] + 0.03), None)
            if a and w and not any(h == e['from'] and k < S.k(e['t0']) for k, h, _ in times):
                times.append((max(S.k(a['t0']) + 8, S.k(w['t0'])), e['from'], f"{a['players'][1]} is beaten and the window to {e['to']} opens"))
        used = []
        for k, h, why in sorted(times):
            if S.holder[k] != h or any(abs(k - x) < 20 for x in used):
                continue
            used.append(k)
            end = next((b for a, b, hh, i in self.possessions() if a <= k <= b), k)
            nxt = next((e for e in self.passes if e['from'] == h and S.k(e['t0']) >= k - 1), None)
            took = f"pass {nxt['to']}" if nxt and S.k(nxt['t0']) <= end + 3 else ('shot' if self.fin and self.fin['player'] == h and self.fin['type'] == 'shot' else 'finish' if self.fin and self.fin['player'] == h else None)
            opt = {}

            def put(name, v, how, t):
                if v > 0.05 and (name not in opt or v > opt[name][0]):
                    opt[name] = (v, how, t)
            kc = max((S.k(e['t1']) for e in self.passes if e['to'] == h and S.k(e['t1']) <= k), default=None)
            caught = kc is not None and k - kc <= 8
            for j in sorted({kc if caught else k, *range(max(k, end - 18), max(k + 1, end + 1), 4)}):   # what is on when the ball has to leave (a catch: the shot counts from the catch)
                P = S.P[h][j]
                dr = abs(P - HOOP)
                arr, nd, dist = self.arrival(j, h)
                if (is_three(P) or dr < 5.0) and (not caught or j == kc or dr < 2.4):
                    v = clamp(0.55 + 0.8 * arr, 0, 1) if dr < 2.4 else clamp(0.30 + arr / 0.9, 0, 1) if caught else clamp((arr - 0.05) / 0.8, 0, 1) * (1.0 if dist >= OPEN_M else 0.8)
                    put('shot' if dr > 2.4 else 'finish', v, f'nearest defender {nd} {dist:.1f} m, {arr:.2f} s to contest', j)
                rs, ld = self.race(j, h)
                if rs > 0 and dr > 2.2:
                    put('drive', clamp(0.45 + rs, 0, 1.0), f'he beats {ld} to the rim by {rs:.1f} s', j)
                for r in S.off:
                    if r != h:
                        o = self.pass_options(j, h, r)
                        if o and o[0] > 0:
                            ar, x, ds = self.arrival(j, r)
                            rr = abs(S.P[r][j] - HOOP)
                            lead = REACT + ar - o[5]                                  # seconds the receiver has the ball before he can be contested
                            v = clamp(0.20 + lead / 1.0, 0, 1) * (1.0 if rr < 4.0 else 0.9 if is_three(S.P[r][j]) and rr < 7.2 else 0.4) * (1 - 0.03 * max(0.0, abs(S.P[r][j] - P) - 5))
                            if any(m2 == r and a2 <= j for a2, b2, d2, h2, m2 in self.help):
                                v = min(1.0, v + 0.12)                                # the man the helper has left
                            put('pass ' + r, v, f'{o[1]} pass clear by {o[0]:.1f} m, {x} {ds:.1f} m from him', j)
            if took and took.startswith('pass') and took not in opt:
                r = took[5:]
                o = self.pass_options(end, h, r)
                ar, x, ds = self.arrival(end, r)
                opt[took] = (clamp(0.25 + (REACT + ar - (o[5] if o else 0.8)) / 0.9, 0.05, 1) * 0.9, f'{x} {ds:.1f} m from him at the release', end)
            if nxt and nxt.get('lob') and took == f"pass {nxt['to']}":                 # a lob goes where he will be: valued where he catches it, over the top of everybody
                ar, x, ds = self.arrival(S.k(nxt['t1']), nxt['to'])
                opt[took] = (clamp(0.20 + ar, 0, 1), f"overhead pass clear by {max(0.0, SP.flight_clearance(S, nxt)[0]):.1f} m, {x} {ds:.1f} m from him at the catch", end)
            if took in ('shot', 'finish') and took not in opt:
                arr, nd, dist = self.arrival(end, h)
                opt[took] = (0.3, f'contested by {nd}, {dist:.1f} m', end)
            opts = sorted(({'option': n, 'value': round(v, 2), 'why': w, 't': round(S.t[j], 2)} for n, (v, w, j) in opt.items()), key=lambda x: -x['value'])
            opts = [o for i, o in enumerate(opts) if i < 4 or o['option'] == took][:5]
            if not opts:
                continue
            self.add('decision', k, max(end, k + 5), [h], {'at': xy(S.P[h][k], 2), 'options': opts, 'taken': took}, 0.85 if len(opts) > 1 else 0.6,
                     f"{h} reads: " + ', '.join(o['option'] for o in opts) + (f' (he takes: {took})' if took else ''), f'{h} READS', f'opened by: {why}. Options valued 0..1 from the time the nearest defender needs to contest, only while the ball path or lane is really clear')

    def breakdown(self):
        """the chain that breaks the defence, from the first advantage to the finish"""
        E = sorted((e for e in self.ev if e['type'] in ('advantage', 'help_commit', 'screen_impact', 'superiority', 'closeout', 'open_shooter', 'double_team')), key=lambda e: e['t0'])
        if not E or not self.fin:
            return
        chain, seen = [], set()
        for e in E:
            key = (e['type'], tuple(e['players'][:2]))
            if key in seen or (e['type'] == 'closeout' and e['geometry']['distance_m'] < 2.5):
                continue
            seen.add(key)
            chain.append({'t': e['t0'], 'type': e['type'], 'text': e['text']})
        free = None
        k = self.S.k(self.fin['t0'])
        arr, nd, dist = self.arrival(k, self.fin['player'])
        first = next((c for c in chain if c['type'] in ('advantage', 'screen_impact', 'superiority')), chain[0])
        self.add('breakdown', self.S.k(first['t']), k, [self.fin['player']], {'chain': chain, 'finish': xy(self.S.P[self.fin['player']][k], 2), 'nearest_at_finish_m': round(dist, 2)}, 0.8,
                 f"{len(chain)} step{'s' if len(chain) != 1 else ''} from the first advantage to the finish; nearest defender at the release: {nd}, {dist:.1f} m", 'BREAKDOWN', 'the measured events in order, from the first advantage, screen impact or superiority to the release')

    def build(self):
        S = self.S
        self.sides(); self.advantage(); self.lanes(); self.windows(); self.catches(); self.helps(); self.tags(); self.doubles(); self.mismatches()
        self.corners(); self.weak_side(); self.superiority(); self.rotations(); self.screens(); self.decisions()
        at = []
        for e in self.passes:
            k = S.k(e['t1'])
            at.append((e['to'], k, min(self.end, k + 25), 'at the catch'))
        for k0, k1, d, h, m in self.help:
            a = min(k0 + 10, self.end)
            if m and k1 - a >= 5:
                at.append((m, a, min(self.end, max(k1, a + 10)), f'{d} has left him'))
        self.spaces(at)
        for w in [e for e in self.ev if e['type'] == 'switch']:        # after a switch the ball has a defender again
            for e in self.ev:
                if e['type'] == 'advantage' and e['players'][0] == w['players'][2] and e['t0'] < w['t1'] and e['t1'] > w['t0']:
                    e['t1'] = round(max(e['t0'] + 0.2, min(e['t1'], w['t0'])), 2)
        self.breakdown()
        out, seen = [], set()
        for e in sorted(self.ev, key=lambda e: (e['t0'], -e['score'])):
            if e['type'] == 'passing_window' and e['score'] < 0.34 and not e['actual']:
                continue
            key = (e['type'], e['t0'], e['t1'], tuple(e['players']))
            if key not in seen:
                seen.add(key)
                out.append(e)
        for i, e in enumerate(out):
            e['id'] = f"{e['type']}-{i}"
        return {'play': self.play['id'], 'duration': S.dur, 'generated_by': 'tools/gev2/tactics/intel.py', 'units': 'engine metres, hoop (0, 1.575); coach view x = -x', 'events': out}


def analyse(play):
    intel = I(play).build()
    bad = verify(play, intel)
    if bad:                                                        # an event that contradicts the picture is never written
        ids = {b['id'] for b in bad}
        intel['events'] = [e for e in intel['events'] if e['id'] not in ids]
        intel['rejected'] = bad
    return intel


def verify(play, intel):
    """independent second look, 50 Hz, with simple distances only. -> list of {id, t, why}"""
    S = SP.State(play)
    bad = []

    def no(e, k, why):
        bad.append({'id': e['id'], 'type': e['type'], 't': round(S.t[k], 2), 'why': why})
    for e in intel['events']:
        k0, k1, g = S.k(e['t0']), S.k(e['t1']), e['geometry']
        if not (0 <= e['t0'] <= e['t1'] <= S.dur + 1e-6):
            bad.append({'id': e['id'], 'type': e['type'], 't': e['t0'], 'why': 'times outside the play'})
            continue
        for k in range(k0, k1 + 1):
            if e['type'] == 'passing_window':
                h, r = e['players'][:2]
                if S.holder[k] != h:
                    no(e, k, f'{h} does not have the ball')
                    break
                A, B = S.P[h][k], S.P[r][k]
                over = g['style'] == 'overhead'
                dmin = min((seg(S.P[d][k], A, B)[0], d) for d in S.deff if 0.12 < seg(S.P[d][k], A, B)[1] < 0.93) if any(0.12 < seg(S.P[d][k], A, B)[1] < 0.93 for d in S.deff) else (9, None)
                if not over and dmin[0] < 0.30:
                    no(e, k, f'{dmin[1]} stands {dmin[0]:.2f} m from the line of a flat pass')
                    break
            elif e['type'] == 'open_lane':
                o = e['players'][0]
                m = min(seg(S.P[d][k], S.P[o][k], HOOP)[0] for d in S.deff if seg(S.P[d][k], S.P[o][k], HOOP)[1] > 0.02) if any(seg(S.P[d][k], S.P[o][k], HOOP)[1] > 0.02 for d in S.deff) else 9
                if m < LANE - 0.12:
                    no(e, k, f'a defender is {m:.2f} m from the lane')
                    break
            elif e['type'] == 'open_shooter' and k == k0:
                m = min(abs(S.P[d][k] - S.P[e['players'][0]][k]) for d in S.deff)
                if m < TIGHT_M or abs(m - g['distance_m']) > 0.1:
                    no(e, k, f'nearest defender {m:.2f} m')
                    break
            elif e['type'] == 'double_team':
                n = sum(abs(S.P[d][k] - S.P[e['players'][0]][k]) < 1.55 for d in S.deff)
                if n < 2:
                    no(e, k, 'less than two defenders near the ball')
                    break
            elif e['type'] == 'superiority' and e.get('kind') == 'rim':
                at = [p for p in e['players'] if p in S.off]
                n = sum(any(SP.on_line(S.P[d][k], S.P[o][k]) < LANE - 0.1 for o in at) for d in S.deff)
                if n >= len(at):
                    no(e, k, f'{n} defenders on the {len(at)} lines to the rim')
                    break
            elif e['type'] == 'empty_corner':
                sg = 1 if g['corner'] == 'left' else -1
                if any(in_corner(S.P[o][k]) and S.P[o][k].real * sg > 0 for o in S.off):
                    no(e, k, 'there is an attacker in that corner')
                    break
        if e['type'] == 'advantage':
            h, d = e['players'][:2]
            u = unit(HOOP - S.P[h][k0])
            rel = S.P[d][k0] - S.P[h][k0]
            if dot(rel, u) > 0.35 and abs(cross(rel, u)) < 0.62 * dot(rel, u) - 0.05:
                no(e, k0, f'{d} is still in front')
        if e['type'] == 'help_commit':
            d, h, m = e['players'][:3]
            if abs(S.P[d][k1] - S.P[h][k1]) > 3.4 or abs(S.P[d][k1] - S.P[m][k1]) < 1.6:
                no(e, k1, f'{d} is not at {h} or never left {m}')
        if e['type'] == 'screen_impact':
            if abs(S.P[e['players'][0]][k0] - S.P[e['players'][1]][k0]) > 0.86:
                no(e, k0, 'no contact')
        if e['type'] in ('rotation', 'closeout'):
            a, b = complex(*g['from']), complex(*g['to'])
            if abs(a - S.P[e['players'][0]][k0]) > 0.05 or abs(b - S.P[e['players'][0]][k1]) > 0.05:
                no(e, k0, 'the arrow does not start or end at the defender')
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('plays', nargs='+')
    ap.add_argument('--out')
    ap.add_argument('-q', action='store_true')
    a = ap.parse_args()
    for f in a.plays:
        f = f if os.path.exists(f) else os.path.join(PLAYS, f + '.json')
        play = json.load(open(f))
        it = analyse(play)
        o = os.path.join(a.out or os.path.dirname(f), os.path.basename(f)[:-5] + '.intel.json')
        json.dump(it, open(o, 'w'), separators=(',', ':'))
        cnt = {}
        for e in it['events']:
            cnt[e['type']] = cnt.get(e['type'], 0) + 1
        print(f"{it['play']}: {len(it['events'])} events, {len(it.get('rejected', []))} rejected -> {o}")
        print('  ', ', '.join(f'{k} {v}' for k, v in sorted(cnt.items())))
        for r in it.get('rejected', []):
            print('   rejected', r)
        if not a.q:
            for e in it['events']:
                if e['score'] >= 0.45:
                    print(f"   {e['t0']:5.2f}-{e['t1']:5.2f} {e['score']:.2f} {e['type']:<16} {e['text']}")


if __name__ == '__main__':
    main()
