#!/usr/bin/env python3
"""E2A Learn V005 - interactive decision situations: branch builder (TEAM H "interact").

A situation = one REAL master play of an E2A Learn lesson (props of the delivered master) + a pause time T + 2-3 branch
outcomes. Every branch is a full engine play (template/src/tactical/play.ts schema) that is IDENTICAL to the master up to
T (player tracks byte-identical before T, same ball events) and then continues with the decision:
  * the master's own continuation (what the lesson shows / teaches), or a sibling master play sharing the prefix, or
  * an authored continuation built here with the E2A Learn play kit (template/learn/lib/playkit.py: pass timing, shots,
    layups, misses, rebounds, auto actions, ball-handling rules) on top of the cut master.

Reuse (no rebuild): playkit.Play / Mover / flight / ball_rules / _resolve. Added here (only what the kit lacks):
  * Branch.__init__ seeds every Mover with the master track cut exactly at T (coach frame, x = -engine x);
  * Branch.run(): a velocity-continuous steering leg (starts from the player's real velocity at T, bounded acceleration,
    braking into the spot), so a player who is moving at the pause never jerks (test-play: acc <= 22 m/s^2);
  * keep(pid): the player keeps the master track (and actions) unchanged after T;
  * finalize(): master engine flags + actions before T, playkit auto actions after T, ball rules on the post-T events only.
Coordinates in the definitions: COACH frame (sx = metres right of the basket seen from half court, y from the baseline),
exactly what the 2D player draws (basket up).
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.append(os.path.join(REPO, 'template', 'learn', 'lib'))
import playkit as pk  # noqa: E402

PROPS_DIRS = ['/tmp/learnreg/props_latest', '/tmp/learnreg/props_cur']
OFF, DEF = pk.OFF, pk.DEF
R4, r3 = pk.R4, pk.r3
DT = 0.02


def load_master(ep, play_id):
    """(play dict, props path) of play `play_id` in master E2AL-<ep> (props_latest first, else props_cur)."""
    for d in PROPS_DIRS:
        f = os.path.join(d, f'{ep}.json')
        if os.path.exists(f):   # the newest cache that HAS the episode is authoritative (no per-play fallback)
            P = json.load(open(f))['episode']['plays']
            if play_id not in P:
                raise KeyError(f'E2AL-{ep}/{play_id} is not in the current master props ({f})')
            return copy.deepcopy(P[play_id]), f
    raise KeyError(f'E2AL-{ep} not found in {PROPS_DIRS}')


def master_version(ep):
    """(version, branch, commit) of master E2AL-<ep> from props_latest/SOURCES.tsv (None when not listed)"""
    f = os.path.join(PROPS_DIRS[0], 'SOURCES.tsv')
    if os.path.exists(f):
        for line in open(f):
            c = line.rstrip('\n').split('\t')
            if c and c[0] == f'E2AL-{ep}':
                return {'version': c[1], 'branch': c[3], 'commit': c[4], 'props': c[5]}
    return None


def ppos(tr, t):
    return pk._ppos(tr, t)


def cut_track(tr, T):
    """waypoints strictly before T + the exact interpolated point at T (engine frame)."""
    out = [list(w[:3]) for w in tr if w[0] < T - 1e-9]
    x, y = ppos(tr, T)
    out.append([round(T, 4), R4(x), R4(y)])
    return out


def master_state(play, T):
    """positions (coach frame), velocities and the ball holder of a master play at T"""
    pos, vel = {}, {}
    for pid, tr in play['tracks'].items():
        x, y = ppos(tr, T)
        a = ppos(tr, T - DT)
        pos[pid] = (round(-x, 3), round(y, 3))
        vel[pid] = (round(-(x - a[0]) / DT, 3), round((y - a[1]) / DT, 3))
    holder = None
    for e in play['ball']:
        if e['type'] == 'hold' and e['from'] - 1e-9 <= T <= e['to'] + 1e-9:
            holder = e['player']
    return {'pos': pos, 'vel': vel, 'holder': holder}


class Branch(pk.Play):
    """a branch of a master play that diverges at T (see module doc)."""

    def __init__(self, base, T, pid, title, secure_catch=0.3):
        super().__init__(pid, title, base.get('concept', 'e2a-learn'))
        self.base, self.T = base, round(T, 4)
        self.secure_catch = secure_catch
        self.kept = set()
        self.vel = {}
        for p, tr in base['tracks'].items():
            c = cut_track(tr, self.T)
            mv = pk.Mover(p, (-c[0][1], c[0][2]))
            mv.wp = [[w[0], -w[1] + 0.0, w[2]] for w in c]
            mv.pos, mv.t = (mv.wp[-1][1], mv.wp[-1][2]), self.T
            self.m[p] = mv
            a = ppos(tr, self.T - DT)
            self.vel[p] = ((mv.pos[0] - (-a[0])) / DT, (mv.pos[1] - a[1]) / DT)
        # ball: events that end by T, the event running across T is cut at T
        self.ball = []
        self.holder, self.tb = None, self.T
        for e in base['ball']:
            t0, t1 = (e['from'], e['to']) if e['type'] == 'hold' else (e['t0'], e['t1'])
            if t1 <= self.T + 1e-9:
                self.ball.append(copy.deepcopy(e))
                if e['type'] == 'hold':
                    self.holder = e['player']
                elif e['type'] == 'pass':
                    self.holder = e['to']
                elif e['type'] in ('shot', 'layup'):
                    self.holder = None
                elif e['type'] == 'reb':
                    self.holder = e['player']
            elif t0 < self.T - 1e-9:
                if e['type'] != 'hold':
                    raise ValueError(f'{pid}: the pause {T} falls inside a {e["type"]} event ({t0}-{t1})')
                c = copy.deepcopy(e)
                c['to'] = self.T
                if c.get('cross'):
                    c['cross'] = [x for x in c['cross'] if x < self.T - 0.05]
                    if not c['cross']:
                        c.pop('cross')
                self.ball.append(c)
                self.holder = e['player']
        self.n_prefix_ball = len(self.ball)
        self.marks = {k: v for k, v in base.get('marks', {}).items() if v <= self.T + 1e-9}
        self.marks['decision'] = self.T

    # ------------------------------------------------------------------ players
    def keep(self, *pids):
        """these players keep the master track and actions after T"""
        for p in pids:
            self.kept.add(p)

    def run(self, pid, pts, t0=None, speed=5.0, acc=7.0, dec=5.5, kind='run', tag=None, end_speed=0.0):
        """velocity-continuous leg through pts (coach frame); waits (braking) until t0; returns the arrival time"""
        assert pid not in self.kept, pid
        mv = self.m[pid]
        v = list(self.vel.get(pid, (0.0, 0.0)))
        p = list(mv.pos)
        t = mv.t
        t_start = t0 if t0 is not None else t
        out = []

        def step(vdes):
            nonlocal t
            dv = (vdes[0] - v[0], vdes[1] - v[1])
            m = math.hypot(*dv)
            lim = acc * DT
            if m > lim:
                dv = (dv[0] * lim / m, dv[1] * lim / m)
            v[0] += dv[0]
            v[1] += dv[1]
            p[0] += v[0] * DT
            p[1] += v[1] * DT
            t = round(t + DT, 4)
            out.append([t, R4(p[0]), R4(p[1])])

        # wait for t0: brake to a stop where you are
        while t < t_start - 1e-9:
            if math.hypot(*v) < 1e-3:
                t = round(min(t_start, t + DT), 4)
                out.append([t, R4(p[0]), R4(p[1])])
                continue
            step((0.0, 0.0))
        pts = [pk.SPOTS[q] if isinstance(q, str) else q for q in pts]
        for i, q in enumerate(pts):
            last = i == len(pts) - 1
            for _ in range(4000):
                d = (q[0] - p[0], q[1] - p[1])
                dist = math.hypot(*d)
                if last:
                    sp = min(speed, max(end_speed, math.sqrt(2 * dec * max(dist - 0.02, 0.0))))
                    if dist < 0.05 and math.hypot(*v) < 0.25 + end_speed:
                        break
                else:
                    sp = speed
                    if dist < 0.7:
                        break
                vdes = (d[0] / max(dist, 1e-9) * sp, d[1] / max(dist, 1e-9) * sp) if dist > 1e-6 else (0.0, 0.0)
                step(vdes)
        if end_speed == 0.0:
            # bleed the remaining speed (bounded deceleration, no snap)
            for _ in range(200):
                if math.hypot(*v) < 0.02:
                    break
                step((0.0, 0.0))
            v[0] = v[1] = 0.0
        mv.wp.extend(out)
        mv.pos, mv.t = (p[0], p[1]), t
        self.vel[pid] = (v[0], v[1])
        mv.moves.append({'kind': kind, 't0': r3(t_start), 't1': r3(t), 'tag': tag})
        return t

    def drive(self, pid, pts, t1=None, speed=4.6, acc=6.0, dec=5.0, **kw):
        """live dribble along pts (holder); the dribble lasts to the arrival (or t1 if later)"""
        assert pid == self.holder, (pid, self.holder)
        t0 = max(self.tb, self.m[pid].t)
        self._hold_to(t0)
        end = self.run(pid, pts, speed=speed, acc=acc, dec=dec, kind='dribble', **kw)
        if t1 and t1 > end:
            self.m[pid].hold(t1)
            end = t1
        self.ball.append({'type': 'hold', 'player': pid, 'from': r3(t0), 'to': r3(end), 'dribble': True})
        self.tb = end
        self.dribbles.append((pid, r3(t0), r3(end)))
        return end

    def stand(self, pid, t):
        """player stays where he is until t (braking first if moving)"""
        if self.m[pid].t < t - 1e-6:
            self.run(pid, [self.m[pid].pos], t0=t)

    def _cut_dribble(self, t0):
        """a pass / shot off a live dribble that is still running: the dribble ends at t0"""
        e = self.ball[-1] if self.ball else None
        if e and e['type'] == 'hold' and e['to'] > t0 + 1e-6 and len(self.ball) > self.n_prefix_ball:
            assert e['from'] < t0, ('cut before the dribble starts', e, t0)
            e['to'] = r3(t0)
            self.tb = t0
            if self.dribbles and self.dribbles[-1][0] == e['player']:
                self.dribbles[-1] = (e['player'], self.dribbles[-1][1], r3(t0))

    def pass_(self, a, b, t0, **kw):
        self._cut_dribble(t0)
        return super().pass_(a, b, t0, **kw)

    def shot(self, pid, rel, **kw):
        self._cut_dribble(rel)
        return super().shot(pid, rel, **kw)

    def miss(self, pid, rel, **kw):
        self._cut_dribble(rel)
        return super().miss(pid, rel, **kw)

    def intercept(self, a, x, t0, fl=None, mark='steal', over=None):
        """a pass from a into the hands of defender x (turnover): engine pass with intercept=true"""
        assert a == self.holder
        self._cut_dribble(t0)
        self._hold_to(t0)
        pa, pb = self.pos(a, t0), self.pos(x, t0 + (fl or 0.5))
        d = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
        fl = fl or max(0.08, d / 9.0)
        t1 = r3(t0 + fl)
        self.ball.append({'type': 'pass', 'from': a, 'to': x, 't0': r3(t0), 't1': t1, 'style': 'chest', 'intercept': True, 'eyes': 0.35, **({'overTrap': over} if over else {})})
        self.holder, self.tb = x, t1
        self.marks[mark] = r3(t0)
        return t1

    # ------------------------------------------------------------------ output
    def finalize(self, end=None, tail=1.0):
        base = self.base
        END = r3(max([end or 0, self.tb + tail, base['duration'] if self.kept else 0]
                     + [mv.t + 0.3 for p, mv in self.m.items() if p not in self.kept]))
        END = self.finish(END)
        d = self.to_dict()
        # master tracks for the kept players (extended to the end)
        for p in self.kept:
            tr = [list(w[:3]) for w in base['tracks'][p]]
            if tr[-1][0] < END - 1e-9:
                tr.append([END, tr[-1][1], tr[-1][2]])
            d['tracks'][p] = tr
        # post-T ball rules on the authored events only (the prefix stays the master's)
        pre = d['ball'][:self.n_prefix_ball]
        tmp = {'ball': d['ball'][self.n_prefix_ball:], 'tracks': d['tracks']}
        if tmp['ball']:
            pk.secure_catches(tmp, self.secure_catch)
            pk.auto_hands(tmp)
            pk.no_catch_carry(tmp, self.secure_catch)
            pk.pullup_gather(tmp)
            pk.no_carry(tmp)
        d['ball'] = pre + tmp['ball']
        # actions: master before T (kept players: all of it), kit auto actions after T
        acts = {}
        for p in OFF + DEF:
            ba = base.get('actions', {}).get(p, [])
            if p in self.kept:
                a = [dict(x) for x in ba]
                if a and a[-1]['to'] < END:
                    a[-1]['to'] = END
                acts[p] = a
                continue
            a = []
            for x in ba:
                if x['from'] < self.T - 1e-9:
                    y = dict(x)
                    y['to'] = min(y['to'], self.T)
                    a.append(y)
            for x in d['actions'][p]:
                if x['to'] > self.T + 1e-9:
                    y = dict(x)
                    y['from'] = max(y['from'], self.T)
                    a.append(y)
            acts[p] = a
        d['actions'] = acts
        # engine flags / roster / screens of the master
        for k, v in base.items():
            if k not in ('id', 'title', 'duration', 'tracks', 'ball', 'actions', 'claims', 'marks', 'learnMeta', 'notes', 'zone', 'source', 'players', 'screens'):
                d[k] = copy.deepcopy(v)
        if 'zone' in base:
            d['zone'] = copy.deepcopy(base['zone'])
        else:
            d.pop('zone', None)
        d['players'] = copy.deepcopy(base['players'])
        d['screens'] = [s for s in base.get('screens', []) if s.get('to', 0) <= self.T]
        d['source'] = base.get('source', '') + f' | E2A Learn V005 situation branch: master prefix to {self.T} s, then authored (tools/learn_situations).'
        d['claims'] = self.claims
        d['marks'] = {k: v for k, v in self.marks.items()}
        d['learnMeta'] = {'branch_of': base['id'], 'diverge_at': self.T, 'kept': sorted(self.kept), 'dribbles': self.dribbles, 'shots': self.shots}
        d['notes'] = [f'Branch of master play {base["id"]} at {self.T} s (identical before).'] + self.notes
        return d


def master_branch(base, new_id, title):
    """a master play used as is (the lesson's own continuation)"""
    d = copy.deepcopy(base)
    d['source_master_id'] = base['id']
    d['id'] = new_id
    d['title'] = title
    return d


def _split_events(ev, T):
    """(events that end by T + the one across T cut to [.., T]), (the one across T cut to [T, ..] + events after T)"""
    pre, post = [], []
    for e in ev:
        t0, t1 = (e['from'], e['to']) if e['type'] == 'hold' else (e['t0'], e['t1'])
        if t1 <= T + 1e-9:
            pre.append(copy.deepcopy(e))
        elif t0 >= T - 1e-9:
            post.append(copy.deepcopy(e))
        else:
            if e['type'] != 'hold':
                raise ValueError(f'pause {T} inside a {e["type"]} event')
            a, b = copy.deepcopy(e), copy.deepcopy(e)
            a['to'] = round(T, 4)
            b['from'] = round(T, 4)
            for x, keep in ((a, lambda c: c < T - 0.05), (b, lambda c: c > T + 0.05)):
                if x.get('cross'):
                    x['cross'] = [c for c in x['cross'] if keep(c)]
                    if not x['cross']:
                        x.pop('cross')
            pre.append(a)
            post.append(b)
    return pre, post


def graft(base, sib, T, new_id, title, blend=0.6):
    """the master play `base` up to T, then the sibling master play `sib` (same set, a different decision); players
    whose positions differ at T are blended C1-continuously into the sibling's track over `blend` s (smoothstep weight:
    position and velocity of the base at T, the sibling's from T + blend)."""
    d = copy.deepcopy(sib)
    T = round(T, 4)
    tracks = {}
    for p, trb in base['tracks'].items():
        trs = sib['tracks'][p]
        out = cut_track(trb, T)
        grid = [w[0] for w in trs if T + 0.015 < w[0] <= T + blend + 1e-9]
        if len(grid) < 3:
            grid = [round(T + 0.04 * i, 4) for i in range(1, int(blend / 0.04) + 1)]
        for t in grid:
            u = min(1.0, (t - T) / blend)
            w = u * u * (3 - 2 * u)
            a, b = ppos(trb, t), ppos(trs, t)
            out.append([t, R4(a[0] + (b[0] - a[0]) * w), R4(a[1] + (b[1] - a[1]) * w)])
        tl = grid[-1]
        out += [list(w[:3]) for w in trs if w[0] > tl + 1e-9]
        if out[-1][0] < sib['duration'] - 1e-9:
            out.append([sib['duration'], out[-1][1], out[-1][2]])
        tracks[p] = out
    d['tracks'] = tracks
    pre, _ = _split_events(base['ball'], T)
    _, post = _split_events(sib['ball'], T)
    d['ball'] = pre + post
    acts = {}
    for p in sorted(set(base.get('actions', {})) | set(sib.get('actions', {}))):
        a = [dict(x, to=min(x['to'], T)) for x in base.get('actions', {}).get(p, []) if x['from'] < T - 1e-9]
        a += [dict(x, **{'from': max(x['from'], T)}) for x in sib.get('actions', {}).get(p, []) if x['to'] > T + 1e-9]
        acts[p] = a
    d['actions'] = acts
    d['marks'] = {**{k: v for k, v in base.get('marks', {}).items() if v <= T}, **{k: v for k, v in sib.get('marks', {}).items() if v > T}, 'decision': T}
    d['claims'] = [c for c in sib.get('claims', []) if not isinstance(c.get('at'), (int, float)) or c['at'] > T]
    d['id'], d['title'] = new_id, title
    d['source'] = sib.get('source', '') + f' | E2A Learn V005 situation branch: master {base["id"]} to {T} s, then master {sib["id"]} (C1 blend {blend} s, tools/learn_situations/sitlib.graft).'
    d['learnMeta'] = {'kind': 'graft', 'base': base['id'], 'sibling': sib['id'], 'diverge_at': T, 'blend': blend}
    return d


def _norm_tokens(x):
    import re
    return re.sub(r'[^a-z0-9 ]+', '', re.sub(r"[\u2019']", '', x.lower().replace('-', ' '))).split()


def find_quote(ep, quote, near, window=45.0):
    """start time (s) of `quote` in the narration words of master E2AL-<ep> closest to `near` (None if not found)"""
    for d in PROPS_DIRS:
        f = os.path.join(d, f'{ep}.json')
        if os.path.exists(f):
            W = json.load(open(f))['episode']['words']
            break
    else:
        return None
    toks, starts = [], []
    for w in W:
        for tk in _norm_tokens(w['text']):
            toks.append(tk)
            starts.append(w['start'])
    q = _norm_tokens(quote)
    best = None
    for i in range(len(toks) - len(q) + 1):
        if toks[i:i + len(q)] == q and abs(starts[i] - near) <= window:
            if best is None or abs(starts[i] - near) < abs(best - near):
                best = starts[i]
    return best
