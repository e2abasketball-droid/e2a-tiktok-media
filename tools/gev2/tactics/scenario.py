#!/usr/bin/env python3
"""E2A Graphics Engine V2 / tactics: SCENARIO ENGINE.   compact JSON spec -> validated play JSON (existing engine format) + report.

  python3 tools/gev2/tactics/scenario.py tools/gev2/tactics/scenarios/gev2-iso.json [--out template/tactical/plays] [--report r.json] [-v]
  python3 tools/gev2/tactics/scenario.py --all

The spec says WHO does WHAT and WHEN for the offence (times may be expressions on other events: "help+0.25", "pnr.set+0.1"), and
which COVERAGE the defence plays. The defence itself is simulated (defense.py): the offence can read it ("pass 0.25 s after the
help commits") and the two are iterated until nothing changes any more. See docs/graphics-engine-v2/TACTICS_V2.md for the format.
"""
import argparse
import importlib.util
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from geo import DT, HOOP, PACE, PLAYS, F, c, dot, plan_run, unit, xy  # noqa: E402
import defense as D  # noqa: E402
import screens as S  # noqa: E402
import spacing as SP  # noqa: E402

SCEN = os.path.join(HERE, 'scenarios')
# look / motion flags of lab-lm-right-v4 (v33 compile, iqfull kit, straps garment, V4 motion): the current accepted look
FLAGS = {'turnSteps': True, 'turnStepsThr': 0.3, 'turnStepsAccel': 1.2, 'noCeiling': True, 'calmArms': True,
         'courtLook': {'matte': 1.0, 'logoFlip': True, 'paint': 'rgba(11,28,61,0.45)'}, 'squareUp': True, 'catchV2': 2, 'handBallClear': True,
         'v33': 'compile', 'realism': 3, 'v4': True, 'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull', 'garment': 'straps', 'v33look': 2,
         'v33arms2': True, 'v33shotRecover': 'relaxed', 'v33pivotRate': True, 'v33faceUp': True, 'v33legs': True, 'dribbleGuard': True}
MOVES = set(PACE) | {'move', 'jab'}
BALL_MOVES = {'dribble', 'drive', 'use', 'cross'}
SPEED = {'chest': 9.0, 'bounce': 7.4, 'overhead': 10.8, 'handoff': 2.5}
PICK = {'chest': 0.30, 'bounce': 0.30, 'overhead': 0.50, 'handoff': 0.10, 'shot': 0.50, 'layup': 0.62}


class Missing(Exception):
    pass


def load(path):
    """a scenario file; {"base": "base/x.json"} = one play with several reads: the branch adds its actions, checks and settings to the common part; an action with the id of a common one changes
    only what it names (the screener of one read stays longer)"""
    spec = json.load(open(path))
    if 'base' not in spec:
        return spec
    base = load(os.path.join(os.path.dirname(os.path.abspath(path)), spec.pop('base')))
    for k, v in spec.items():
        old = base.get(k)
        if k == 'actions' and isinstance(old, list):
            mine = {a.get('id'): a for a in v}
            old = [{**a, **mine.pop(a.get('id'), {})} for a in old]
            v = [a for a in v if a.get('id') in mine]
        base[k] = old + v if isinstance(old, list) and isinstance(v, list) else {**old, **v} if isinstance(old, dict) and isinstance(v, dict) else v
    return base


def ev(x, marks, guess=None):
    """number or expression on marks: "help+0.25", "max(pnr.set+0.2, 1.4)" """
    if isinstance(x, (int, float)):
        return float(x)
    names = sorted(set(re.findall(r'[A-Za-z_][\w.]*', x)) - {'min', 'max'}, key=len, reverse=True)
    s = x
    for i, nm in enumerate(names):
        if nm not in marks:
            if guess is not None:
                return float(guess)
            raise Missing(nm)
        s = re.sub(r'(?<![\w.])' + re.escape(nm) + r'(?![\w.])', f'({marks[nm]!r})', s)
    if not re.fullmatch(r'[\d\s.+\-*/(),eminax]*', s):
        raise ValueError(x)
    return float(eval(s, {'__builtins__': {}}, {'min': min, 'max': max}))


class Mover:
    def __init__(self, pid, at):
        self.id, self.pos, self.t, self.keys, self.late = pid, c(at), 0.0, [[0.0, round(at[0], 4), round(at[1], 4)]], []

    def go(self, t0, pts, pace, t1=None):
        if t0 < self.t - 1e-6:
            self.late.append(round(self.t - t0, 3))
            t0 = self.t
        keys, te, names = plan_run(self.pos, pts, t0, pace, t1)
        if not keys:
            return t0, t0, names
        if t0 > self.keys[-1][0] + 1e-6:
            self.keys.append([round(t0, 4), *self.keys[-1][1:]])
        self.keys += [k for k in keys[1:]]
        self.pos, self.t = complex(*self.keys[-1][1:]), te
        return t0, te, names

    def track(self, dur):
        k = [list(x) for x in self.keys]
        if k[-1][0] < dur - 1e-6:
            k.append([round(dur, 4), *k[-1][1:]])
        return k


def offence(spec, marks, spots, notes):
    """the attackers' tracks, ball events and screens for the current marks (defensive marks come from the last simulation)"""
    M = {o: Mover(o, v['at']) for o, v in spec['offence'].items()}
    mk = {k: v for k, v in marks.items() if k.split('.')[0] in ('beat', 'help', 'tag', 'contact', 'pass', 'free', 'out') or re.match(r'X\d', k)}
    screens, passes, finish, ballmoves, hands = [], [], None, [], []
    acts = spec['actions']
    for i, a in enumerate(acts):
        nm, do, who = a.get('id', f'a{i}'), a['do'], a.get('who')
        g = a.get('guess')
        if do in ('pass', 'handoff'):
            fr, to = a.get('from', who), a['to']
            style = 'handoff' if do == 'handoff' else a.get('style', 'chest')
            sp = a.get('speed', SPEED[style])
            ra, rb = lambda t: _at(M[fr], t), lambda t: _at(M[to], t)
            if 'catch' in a:
                t1 = ev(a['catch'], {**marks, **mk}, g)
                t0 = t1 - 0.5
                for _ in range(6):
                    t0 = t1 - max(0.2, abs(ra(t0) - rb(t1)) / sp)
            else:
                t0 = ev(a.get('start', 0), {**marks, **mk}, g)
                t1 = t0 + 0.5
                for _ in range(6):
                    t1 = t0 + max(0.2, abs(ra(t0) - rb(t1)) / sp)
            t0, t1 = round(t0, 3), round(t1, 3)
            e = {'type': 'pass', 'from': fr, 'to': to, 't0': t0, 't1': t1, 'style': style, 'eyes': a.get('eyes', 0.35)}
            if style in ('chest', 'bounce'):
                e['ballistic'] = True
            if style == 'overhead':
                e['arc'] = a.get('arc', 3.0)
            if a.get('lob'):
                e['lob'] = True                                      # high arc, caught above the head (motion/behave.py lob_catch)
            v = abs(rb(t1 + 0.03) - rb(t1 - 0.03)) / 0.06
            if v > 1.5:
                e['lead'] = True
            passes.append(e)
            mk[nm + '.release'], mk[nm + '.catch'] = t0, t1
            continue
        if do == 'dunk':                                                # two hands, from a catch on the move (motion/dunk.py draws the body)
            finish = dunk_finish(M[who], ev(a['make'], {**marks, **mk}, g), a, nm, mk, notes, float(spec['duration']))
            continue
        if do == 'fake':                                                # opt-in (ZB-09): a SHOT FAKE of the holder, feet set: the ball rises to the set point and comes back (V3.3 play.shotFake)
            m = M[who]
            t0 = round(max(ev(a.get('start', m.t), {**marks, **mk}, g), m.t), 3)
            t1 = round(t0 + float(a.get('dur', 0.45)), 3)
            m.t = max(m.t, t1)
            mk[nm + '.start'], mk[nm + '.end'] = t0, t1
            mk.setdefault('_fakes', []).append((who, t0, t1))
            if 'hold' in a:                                             # opt-in: his feet stay down from this mark (default: 0.3 s before his first fake)
                mk.setdefault('_hold', {})[who] = round(ev(a['hold'], {**marks, **mk}, g), 3)
            continue
        if do == 'target':                                              # opt-in (ZB-09): a post man shows his hands as a target (V3.3 'crash' stance = hands up at head height), feet where they are
            t0 = round(ev(a['start'], {**marks, **mk}, g), 3)
            t1 = round(ev(a['end'], {**marks, **mk}, a.get('guess_end')), 3)
            mk[nm + '.start'], mk[nm + '.end'] = t0, t1
            if t1 - t0 > 0.2:
                mk.setdefault('_targets', []).append((who, t0, t1))
            continue
        if do in ('shoot', 'layup', 'pullup'):
            t0 = round(ev(a['start'], {**marks, **mk}, g), 3)
            fl = a.get('flight', 0.4 if do == 'layup' else 1.05 if do == 'shoot' else 0.85)
            finish = {'type': 'layup' if do == 'layup' else 'shot', 'player': who, 't0': t0, 't1': round(t0 + fl, 3), 'make': a.get('make', True)}
            if finish['type'] == 'shot':
                q = _at(M[who], t0)
                if abs(q - HOOP) < 6.7 and not (abs(q.real) > 6.55):
                    finish['three'] = False
            if a.get('contested'):
                finish['contested'] = True
            if a.get('hand'):
                finish['hand'] = a['hand']
            if a.get('prefer'):                                     # opt-in: 'glass' | 'direct' for the layup solver (ball/shot.py layup)
                finish['prefer'] = a['prefer']
            mk[nm + '.release'], mk[nm + '.make'] = t0, finish['t1']
            continue
        m = M[who]
        t0 = ev(a.get('start', m.t), {**marks, **mk}, g)
        t1 = ev(a['end'], {**marks, **mk}, a.get('guess_end')) if 'end' in a else None
        pace = a.get('pace', PACE.get(do, 4.0))
        if do == 'screen':
            C = spots.get(nm) or c(a.get('spot') or a['near'])
            pts = [*a.get('via', []), xy(C)]
            if 'set' in a:                                          # arrive exactly then (as late as possible, never moving at contact)
                t1 = ev(a['set'], {**marks, **mk}, a.get('guess_set'))
            t0, te, names = m.go(t0, pts, pace, t1)
            mk[nm + '.start'], mk[nm + '.set'] = t0, te
            screens.append({'id': nm, 'kind': a.get('kind', 'ball'), 'who': who, 'on': a['on'], 'for': a['for'], 'start': t0, 'set': te,
                            'use': None, 'end': None, 'spot': C, 'angle': a.get('angle'), 'exit': a.get('exit'), 'exit_to': c(a['toward']) if 'toward' in a else None, 'a': a})
            m.t = te
            continue
        pts = [list(p) for p in a.get('path', [])] or [list(a['to'])]
        if 'rise' in a:
            pts += rise(pts[-1], **a['rise'])
        if do == 'use':
            s = next(x for x in screens if x['id'] == a['screen'])
            Dp = marks.get('_D.' + s['id'], s['spot'] + unit(HOOP - s['spot']) * 0.3 - 0.3)
            sh = S.shoulder(s['spot'], Dp, m.pos, c(pts[0]), a.get('clear', S.USER_CLEAR), s['kind'], s['angle'])
            s['shoulder'] = sh
            pts = [[*xy(sh), a.get('shoulder_speed', 3.6), 'shoulder'], *pts]
            if a.get('before'):
                pts = [list(p) for p in a['before']] + pts
            pts = S.go_round(m.pos, pts, s['spot'], Dp)
        t0, te, names = m.go(t0, pts, pace, t1)
        mk[nm + '.start'], mk[nm + '.end'] = t0, te
        for k, v in names.items():
            mk[f'{nm}.{k}'] = v
        if do == 'use':
            s['use'] = t0
            mk[s['id'] + '.use'] = t0
            mk[s['id'] + '.shoulder'] = names.get('shoulder', t0)
        if do in BALL_MOVES:
            ballmoves.append((who, t0, te))
            x = a.get('cross', [])
            hands += [(who, q) for q in (x if isinstance(x, list) else [x])]
    for s in screens:
        a = s.pop('a')
        if s['use'] is None:
            s['use'] = ev(a.get('use', s['set'] + 0.25), {**marks, **mk}, s['set'] + 0.25)
            mk[s['id'] + '.use'] = s['use']
        s['end'] = ev(a['leave'], {**marks, **mk}, s['use'] + 1.0) if 'leave' in a else s['use'] + S.KINDS[s['kind']]['leave']
        mk[s['id'] + '.end'] = s['end']
        if s['exit_to'] is None:
            s['exit_to'] = M[s['for']].pos
        s['ref'] = ev(a['ref'], {**marks, **mk}, s['set']) if 'ref' in a else s['set']
        s['want'] = c(a['want']) if 'want' in a else None
        s['exit_dir'] = unit(s['exit_to'] - _at(M[s['for']], s['use']))
        s['fixed'] = 'spot' in a
    for o, m in M.items():
        if m.late:
            notes.append(f'{o}: an action had to wait {max(m.late):.2f} s for the previous one')
    mk['_cross'] = sorted((round(ev(q, {**marks, **mk}, 0.0), 3), who) for who, q in hands)       # changes of the dribbling hand
    return M, mk, screens, passes, finish, ballmoves


RISE, FALL = 0.24, 0.36         # a layup of the V3.3 bodies: seconds in the air before and after the ball leaves the hand


def rise(p, speed=2.2, at=0.8, out=1.4, bend=10.0, curve=18.0):
    """the end of a run that finishes with a layup IN STRIDE ("rise": {} in the action that brings him there; the layup starts at <action>.rise). Nobody changes his speed over the floor while he
    is in the air, so the run may not end under the basket as if he stopped there: take-off, release and landing lie on one line past the ring, all at `speed` (m/s), then he runs out.
    at = metres from the ring at the release; out = metres until he stands (0.45: the ball falls on him; 0.7 straight on: he brakes in a lunge); bend = degrees by which the way out turns when
    he lands (+ = towards the baseline; from 14 on the turn is a spike); curve = degrees that he goes on turning in each third of the way out (0: he stops in the middle of the lane, behind the
    defenders). Names: <action>.jump, <action>.rise (start of the layup), <action>.land. The defaults are the best of 17 variants (docs/graphics-engine-v2/EXPERIMENT_LOG_V3_FINISH.md)"""
    e = unit(c(p) - HOOP)
    P = lambda s: xy(HOOP + e * (at - speed * s))                              # s = seconds from the release
    side = 1 if e.real > 0 else -1
    q, way = HOOP + e * (at - speed * FALL), []
    for k in range(3 if curve else 1):
        a = math.radians(side * (bend + k * curve))
        q = q - e * complex(math.cos(a), math.sin(a)) * out / (3 if curve else 1)
        way.append([*xy(q)])
    return [[*P(-RISE), speed, 'jump'], [*P(-RISE / 2), speed], [*P(0), speed, 'rise'], [*P(FALL / 3), speed], [*P(2 * FALL / 3), speed], [*P(FALL), speed, 'land'], *way]


# run of a two-hand dunk, measured from the solved body (gev2-spain-dunk): seconds from the make -> metres from the ring to the pelvis, on the line he comes from
DUNK_RUN = ((-0.795, 1.976), (-0.715, 1.69), (-0.615, 1.385), (-0.515, 1.145), (-0.415, 0.978), (-0.315, 0.841), (-0.215, 0.692), (-0.115, 0.583), (-0.015, 0.546), (0.085, 0.492),
            (0.185, 0.424), (0.285, 0.378), (0.385, 0.344), (0.585, 0.33), (0.785, 0.33))
DUNK_MARKS = {'plant': -0.61, 'takeoff': -0.40, 'hang': 0.065, 'letgo': 0.35, 'land': 0.785}


def dunk_finish(m, make, a, nm, mk, notes, dur):
    """the finisher runs the path of the dunk from 0.8 s before the ball is in the ring; his own path only has to bring him there"""
    make = round(make, 3)
    t0 = make + DUNK_RUN[0][0]
    p = _at(m, t0)
    e = unit(p - HOOP)
    off = abs(p - HOOP) - DUNK_RUN[0][1]
    if abs(off) > 0.12:
        notes.append(f'{m.id}: {abs(off):.2f} m too {"far from" if off > 0 else "near"} the ring 0.8 s before the dunk (needs {DUNK_RUN[0][1]:.2f} m): move the catch or the make')
    m.keys = [k for k in m.keys if k[0] < t0 - 0.02] + [[round(make + dt, 4), *xy(HOOP + e * r)] for dt, r in DUNK_RUN]
    m.pos, m.t = complex(*m.keys[-1][1:]), m.keys[-1][0]
    for k, v in DUNK_MARKS.items():
        mk[f'{nm}.{k}'] = make + v
    mk[nm + '.release'], mk[nm + '.make'] = make - 0.055, make
    f = {'type': 'layup', 'player': m.id, 't0': round(make - 0.055, 3), 't1': make, 'make': True, 'dunk': True, 'hands': 2, 'plan': {'splice': a.get('splice', -0.74)}}
    if a.get('contested'):
        f['contested'] = True
    return f


def _at(m, t):
    return complex(*F.EngineTrack(m.track(max(t + 1, m.t + 1))).pos(t))


def ball_events(spec, passes, finish, ballmoves, dur, cross=()):
    """possessions -> hold / dribble / pick-up / pass / shot events in the engine format. spec['hands'] = {'O2': 'R'} and the `cross` of the
    actions say which hand dribbles and on which bounce it changes; without them the engine takes the hand near the ball, as always"""
    out, who, ta = [], spec['ball'], 0.0
    first = {o: 1 if h == 'R' else -1 for o, h in spec.get('hands', {}).items()}
    ends = sorted(passes, key=lambda e: e['t0']) + ([finish] if finish else [])
    live0 = spec.get('live', True)
    for e in ends + [None]:
        tb = e['t0'] if e else dur
        if e is not None and e['type'] == 'pass' and e['from'] != who:
            raise ValueError(f"{e['from']} passes at {tb} but {who} has the ball")
        mv = [m for m in ballmoves if m[0] == who and m[1] < tb - 0.05 and m[2] > ta - 0.05]
        kind = 'layup' if e and e['type'] == 'layup' else 'shot' if e and e['type'] == 'shot' else e['style'] if e else None
        pick = PICK.get(kind, 0.0)
        if mv or (live0 and ta == 0.0):
            df = ta if (ta == 0.0 and live0) else max(ta, mv[0][1])
            # the pick-up of a finish starts when the last dribble move is almost over, never earlier than PICK before the release
            dt = tb - pick
            if dt - df > 0.3:
                if df - ta > 0.02:
                    out.append({'type': 'hold', 'player': who, 'from': round(ta, 3), 'to': round(df, 3)})
                d = {'type': 'hold', 'player': who, 'from': round(df, 3), 'to': round(dt, 3), 'dribble': True}
                mine = [t for t, w in cross if w == who]
                if who in first or mine:
                    d['hand'] = first.get(who, 1) * (-1) ** sum(t <= df for t in mine)
                    d['cross'] = [t for t in mine if df < t < dt]
                    if not d['cross']:
                        del d['cross']
                out.append(d)
                ta = dt
        if tb - ta > 1e-3:
            out.append({'type': 'hold', 'player': who, 'from': round(ta, 3), 'to': round(tb, 3)})
        if e is None:
            break
        out.append(e)
        if e['type'] != 'pass':
            break
        who, ta = e['to'], e['t1']
    return out


def simulate(spec, verbose=False, iters=10):
    """offence <-> defence fixed point"""
    marks, spots, notes = dict(spec.get('guess', {})), {}, []         # first guess of the moments the defence decides
    players = [{'id': o, 'team': 'O', 'role': v.get('role', 'Attacker')} for o, v in spec['offence'].items()] + \
              [{'id': x, 'team': 'X', 'role': v.get('role', 'Defender'), 'guards': v['guards']} for x, v in spec['defence'].items()]
    dur, info = float(spec['duration']), []
    for it in range(iters):
        notes = []
        M, mk, scr, passes, fin, bm = offence(spec, marks, spots, notes)
        tracks = {o: m.track(dur) for o, m in M.items()}
        ball = ball_events(spec, passes, fin, bm, dur, mk.get('_cross', ()))
        for s in scr:
            if s.get('shoulder') is not None:
                s['user_side'] = S.user_side(s['spot'], s['shoulder'])
            elif s['kind'] != 'ball':
                s['user_side'] = None
        ctx = D.Ctx(dur, tracks, ball, scr)
        cov = dict(spec.get('coverage', {}))
        if cov.get('flyby'):                                            # marks of the bite on a fake (defense.py: flyby)
            cov['flyby'] = {x: {**f, 'at': ev(f['at'], {**marks, **mk}, 0.0)} for x, f in cov['flyby'].items()}
        for key in ('bite32', 'rotate32'):                              # zone32 opt-ins (ZB-09): marks of the bite on a fake and of the central rotation
            if cov.get(key):
                cov[key] = {x: {**f, 'at': [ev(a, {**marks, **mk}, 99.0) for a in f['at']] if isinstance(f['at'], list) else ev(f['at'], {**marks, **mk}, 99.0)} for x, f in cov[key].items()}
        if cov.get('rim'):                                              # marks of the rotation to the rim (defense.py: rim)
            cov['rim'] = {x: {**f, 'at': ev(f['at'], {**marks, **mk}, 99.0)} for x, f in cov['rim'].items()}
        df = D.Defence(ctx, players, cov, {x: v['at'] for x, v in spec['defence'].items() if 'at' in v})
        rec = df.run()
        bumps = D.solid(rec, ctx)
        new = {**mk, **df.marks}
        moved = 0.0
        for s in scr:
            r = rec[s['on']][ctx.k(s['ref'])]
            new['_D.' + s['id']] = r
            if s['fixed']:
                continue
            q = S.spot(s['kind'], r, _at(M[s['for']], s['use']), s['exit_to'], s['want'], angle=s['angle'])
            old = spots.get(s['id'])
            if old is not None:
                q = old + (q - old) * (1.0 if it < 2 else 0.5)
                moved = max(moved, abs(q - old))
            else:
                moved = 9
            spots[s['id']] = q
        num = lambda m: {k: v for k, v in m.items() if not k.startswith('_')}
        a, b = num(marks), num(new)
        dt = 9.0 if set(a) != set(b) else max((abs(a[k] - b[k]) for k in b), default=0.0)
        marks = new
        info.append((it, round(dt, 3), round(moved, 3)))
        if verbose:
            print('  iteration', it, 'marks moved', round(dt, 3), 's, screens moved', round(moved, 3), 'm')
        if dt < 0.011 and moved < 0.02:
            break
    for d, o, t, m in bumps:
        notes.append(f'{o} runs into {d} at {t:.2f}: {d} is bumped {m:.2f} m off the path' + ('; bend the path of the attacker' if m > 0.2 and o in ctx.P else ''))
    return dict(bumps=bumps, M=M, marks=marks, screens=scr, ball=ball, tracks=tracks, ctx=ctx, df=df, rec=rec, players=players, notes=notes, iterations=info, finish=fin)


def spans(modes, pred, min_len=0.0):
    out, a = [], None
    for k, m in enumerate(modes + [None]):
        ok = m is not None and pred(k, m)
        if ok and a is None:
            a = k
        if not ok and a is not None:
            if (k - a) * DT >= min_len:
                out.append((round(a * DT, 3), round((k - 1) * DT, 3)))
            a = None
    return out


def engine_actions(R, dur):
    """poses for the body engine, derived from what every player is really doing"""
    ctx, df = R['ctx'], R['df']
    A = {}
    passes = [e for e in R['ball'] if e['type'] == 'pass']
    fin = R['finish']
    for o in ctx.P:
        cuts = []                                             # (from, to, type, face)
        for e in passes:
            if e['from'] == o:
                cuts.append((max(0, e['t0'] - e.get('eyes', 0.35)), e['t0'] + 0.22, 'face', e['to']))
            if e['to'] == o:
                cuts.append((max(0, e['t1'] - 0.45), e['t1'] + 0.12, 'catchReady', e['from']))
                nxt = next((x['t0'] for x in passes if x['from'] == o and x['t0'] > e['t1']), fin['t0'] if fin and fin['player'] == o else dur)
                cuts.append((e['t1'] + 0.12, max(e['t1'] + 0.14, nxt - 0.36), 'face', 'rim'))
        for s in R['screens']:
            if s['who'] == o:
                tc = df.contact.get(s['id'], s['use'])
                cuts.append((min(s['set'] + 0.2, max(s['set'] + 0.04, tc - 0.04)), s['end'], 'screen', s['on']))
        if fin and fin['player'] == o:
            cuts.append((max(0, fin['t0'] - 0.5), fin['t0'] + 0.6, 'face', 'rim'))
        for who, a, b in R['marks'].get('_targets', ()):         # opt-in 'target' actions: hands up, facing the ball
            if who == o:
                cuts.append((a, b, 'crash', 'ball'))
        cuts.sort()
        t, out = 0.0, []
        for a, b, ty, fa in cuts:
            a = max(a, t)
            if b - a < 0.04:
                continue
            if a - t > 0.04:
                out.append({'type': 'face', 'face': 'ball', 'from': round(t, 3), 'to': round(a, 3)})
            out.append({'type': ty, 'face': fa, 'from': round(a, 3), 'to': round(min(b, dur), 3)})
            t = min(b, dur)
        if dur - t > 0.04:
            out.append({'type': 'face', 'face': 'ball', 'from': round(t, 3), 'to': dur})
        if o in R.get('hands', ()):                              # the ball hangs from his body now: he looks at the rim, not at his own ball
            out = [x for a in out for x in rim_while_dribbling(a, [e for e in R['ball'] if e['type'] == 'hold' and e['player'] == o and e.get('dribble')])]
        A[o] = out
    for x in df.ids:
        P = R['rec'][x]
        sp = [abs(P[min(k + 1, len(P) - 1)] - P[max(0, k - 1)]) / (2 * DT) for k in range(len(P))]
        lab = []

        def front(k):                                         # goal side of the man with the ball? (somebody who chases from behind is not closing out)
            o = df_owner(ctx, k)
            return 0.0 if not o else dot(P[k] - ctx.P[o][min(k, ctx.n - 1)], unit(HOOP - ctx.P[o][min(k, ctx.n - 1)]))
        for k, m in enumerate(df.mode[x]):
            if lab and lab[-1][0] == 'closeout' and sp[k] > 1.45 and m in ('on-ball', 'closeout', 'zone', 'help') and front(k) > 0.2:
                lab.append(lab[-1])                               # a closeout is over when he has chopped his speed away, not before
                continue
            if fin and m not in ('boxout', 'late') and fin['t0'] - 0.12 <= k * DT <= fin['t0'] + 0.5 and abs(P[k] - ctx.P[fin['player']][min(k, ctx.n - 1)]) < 2.6:
                lab.append(('contest', fin['player']))
            elif m == 'closeout':
                near = abs(P[k] - (ctx.P[df_owner(ctx, k)][k] if df_owner(ctx, k) else P[k]))
                lab.append(('closeout', 'ball') if near < 2.4 and front(k) > 0.3 else ('face', 'ball'))
            elif m == 'contest' and df_owner(ctx, k):                 # zone32 bite32 (opt-in): hands up at the shooter on his shot fake
                lab.append(('contest', df_owner(ctx, k)))
            elif sp[k] > 2.6:
                o = df_owner(ctx, k)
                v = P[min(k + 1, len(P) - 1)] - P[max(0, k - 1)]
                away = o and dot(unit(v), unit(ctx.P[o][min(k, ctx.n - 1)] - P[k])) < -0.35
                lab.append(('free', '') if away and sp[k] > 3.0 else ('face', 'ball'))      # nobody backpedals at a sprint: he turns and runs
            elif m == 'help':
                lab.append(('help', 'ball'))
            else:
                lab.append(('stance', 'ball'))
        segs = []
        for k, l in enumerate(lab):
            if segs and segs[-1][2] == l:
                segs[-1][1] = k
            else:
                segs.append([k, k, l])
        ch = True
        while ch:                                             # no pose shorter than 0.24 s
            ch = False
            for i, s in enumerate(segs):
                if len(segs) > 1 and (s[1] - s[0]) * DT < 0.24:
                    j = i - 1 if i else 1
                    segs[j][0], segs[j][1] = min(segs[j][0], s[0]), max(segs[j][1], s[1])
                    segs.pop(i)
                    ch = True
                    break
            m2 = []
            for s in segs:
                if m2 and m2[-1][2] == s[2]:
                    m2[-1][1] = s[1]
                else:
                    m2.append(s)
            segs = m2
        out = []
        for i, (a, b, (ty, fa)) in enumerate(segs):
            t0, t1 = 0.0 if i == 0 else round(a * DT, 3), dur if i == len(segs) - 1 else round(segs[i + 1][0] * DT, 3)
            if ty != 'free':
                out.append({'type': ty, 'face': fa, 'from': t0, 'to': t1})
        for sid, t in df.contact.items():
            s = next(q for q in R['screens'] if q['id'] == sid)
            if s['on'] == x:
                out.append({'type': 'bump', 'from': round(t, 3), 'to': round(min(dur, t + 0.35), 3)})
        A[x] = sorted(out, key=lambda a: a['from'])
    return A


def rim_while_dribbling(a, holds):
    if a['type'] != 'face' or a['face'] != 'ball':
        return [a]
    cut = sorted({a['from'], a['to'], *(t for h in holds for t in (h['from'], h['to']) if a['from'] + 0.04 < t < a['to'] - 0.04)})
    return [{**a, 'from': t0, 'to': t1, 'face': 'rim' if any(h['from'] - 0.05 <= t0 and t1 <= h['to'] + 0.05 for h in holds) else 'ball'} for t0, t1 in zip(cut, cut[1:])]


def df_owner(ctx, k):
    return next((ctx.owner[j] for j in range(min(k, ctx.n - 1), -1, -1) if ctx.owner[j]), None)


def build(spec, verbose=False):
    R = simulate(spec, verbose)
    R['hands'] = spec.get('hands', {})
    dur = float(spec['duration'])
    tracks = dict(R['tracks'])
    for x in R['df'].ids:
        tracks[x] = D.to_track(R['rec'][x], dur)
    marks = {k: round(v, 3) for k, v in R['marks'].items() if not k.startswith('_')}
    key = []
    for kname, expr in spec.get('key_moments', {}).items():
        try:
            marks[kname] = round(ev(expr, R['marks']), 3)
            key.append(kname)
        except Missing as m:
            R['notes'].append(f'key moment {kname}: no event {m}')
    marks = {'start': 0.0, **dict(sorted(marks.items(), key=lambda kv: kv[1])), 'end': dur}
    play = {'id': spec['id'], 'title': spec['title'], 'duration': dur, 'concept': spec.get('concept', ''),
            'source': 'E2A Graphics Engine V2 scenario engine (tools/gev2/tactics); original E2A teaching play, FIBA half court.',
            **FLAGS, **spec.get('flags', {}), 'players': R['players'], 'tracks': tracks, 'ball': R['ball'], 'actions': engine_actions(R, dur),
            'claims': [], 'screens': [], 'marks': marks, 'coords': {'coach_to_engine': 'x = -sx, y = y', 'basket': [0, 1.575]},
            'gev2': {'scenario': spec['id'], 'teaches': spec.get('teaches', ''), 'target': spec.get('target', ''), 'key': key,
                     'coverage': spec.get('coverage', {}), 'options': spec.get('options', []), 'mistakes': spec.get('mistakes', []),
                     'camera': spec.get('camera', {}), 'reactions': R['df'].log,
                     'matchups_end': dict(R['df'].man),
                     'screens': [{k: (xy(v) if isinstance(v, complex) else round(v, 3) if isinstance(v, float) else v) for k, v in s.items()
                                  if k in ('id', 'kind', 'who', 'on', 'for', 'start', 'set', 'use', 'end', 'spot', 'exit')} for s in R['screens']]},
            'notes': ['Generated by tools/gev2/tactics/scenario.py from scenarios/%s.json.' % spec['id'], *R['notes']]}
    fakes = R['marks'].get('_fakes', [])
    if fakes:                                                         # opt-in shot fakes (ZB-09): V3.3 library33 reads play.shotFake + {type: 'fake'} on the holder
        play['shotFake'] = True
        for who, t0, t1 in fakes:
            acts = [x for x in play['actions'][who] if not (x['from'] < t1 and x['to'] > t0)]
            for x in play['actions'][who]:                            # an action that overlaps the fake keeps the part before and after it
                if x['from'] < t0 < x['to']:
                    acts.append({**x, 'to': t0})
                if x['from'] < t1 < x['to']:
                    acts.append({**x, 'from': t1})
            acts.append({'type': 'fake', 'face': 'rim', 'from': t0, 'to': t1})
            play['actions'][who] = sorted(acts, key=lambda x: x['from'])
        for who in sorted({w for w, _, _ in fakes}):                   # his feet stay where they are from just before his first fake until the ball leaves his hands (motion/compile.py)
            f0 = min(t0 for w, t0, _ in fakes if w == who)
            end = min((e['t0'] for e in play['ball'] if e['type'] in ('pass', 'shot', 'layup') and e.get('from', e.get('player')) == who and e['t0'] > f0), default=None)
            if end is not None:
                h0 = R['marks'].get('_hold', {}).get(who, round(f0 - 0.3, 3))
                play.setdefault('holdStill', {})[who] = [[h0, round(end - 0.04, 3)]]
    if 'shotClock' in spec:                                           # seconds on the shot clock at t = 0 of the play (the scene shows ceil(shotClock - t))
        play['shotClock'] = spec['shotClock']
    if spec.get('coverage', {}).get('scheme') == 'zone23':
        play['zone'] = {'type': '2-3', 'side': 'defence', 'areas': {'X1': 'top left', 'X2': 'top right', 'X3': 'low left', 'X4': 'low right', 'X5': 'middle'}}
    if spec.get('coverage', {}).get('scheme') == 'zone32':
        play['zone'] = {'type': '3-2', 'side': 'defence', 'areas': {'X1': 'top left', 'X2': 'top middle', 'X3': 'top right', 'X4': 'low left', 'X5': 'low right'}}
    if spec.get('coverage', {}).get('scheme') == 'zone212':
        play['zone'] = {'type': '2-1-2', 'side': 'defence', 'areas': {'X1': 'top left', 'X2': 'top right', 'X3': 'low right', 'X4': 'low left', 'X5': 'middle'}}
    return play, R


# ---------------------------------------------------------------- validation
def _lab(name):
    """A module of tools/lab/motion, loaded by path: tools/gev2/ball has its own `states`."""
    d = os.path.join(HERE, '..', '..', 'lab', 'motion')
    if d not in sys.path:
        sys.path.append(d)
    key = 'lab_motion_' + name
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, os.path.join(d, name + '.py'))
        sys.modules[key] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[key])
    return sys.modules[key]


def validate(play, spec=None):
    LP, ST = _lab('lint_play'), _lab('states')
    lint = LP.lint_dict(play)
    K, C = ST.classify(play)
    stf = ST.check(play, K, C)
    st = SP.State(play)
    rep = {'play': play['id'], 'duration': play['duration']}
    kin = {}
    for i in st.P:
        v = max(abs(x) for x in st.V[i])
        kin[i] = {'vmax': round(v, 2), 'acc': lint['stats'][i]['qc2_acc_max'], 'spike': lint['stats'][i]['testplay_acc_max']}
    rep['kinematics'] = kin
    rep['vmax'], rep['amax'] = max(k['vmax'] for k in kin.values()), max(k['acc'] for k in kin.values())
    rep['lint'] = {'errors': lint['errors'], 'warns': lint['warns'], 'findings': lint['findings']}
    rep['states'] = [f for f in stf]
    ids = list(st.P)
    gaps = []
    for a in range(len(ids)):
        for b in range(a + 1, len(ids)):
            m = min((abs(st.P[ids[a]][k] - st.P[ids[b]][k]), k) for k in range(st.n))
            gaps.append((round(m[0], 2), ids[a], ids[b], round(st.t[m[1]], 2)))
    gaps.sort()
    rep['min_gap'] = gaps[0]
    rep['close_pairs'] = [g for g in gaps if g[0] < 0.62]
    rep['screens'] = S.check(play)
    rep['spacing'] = SP.report(play)
    rep['reactions'] = play.get('gev2', {}).get('reactions', [])
    exp = []
    if spec:
        m = play['marks']
        at = lambda x: st.k(ev(x, m))
        for e in spec.get('expect', []):
            try:
                if 'order' in e:
                    ts = [ev(x, m) for x in e['order']]
                    ok, val = all(b > a - 1e-6 for a, b in zip(ts, ts[1:])), ' < '.join(f'{t:.2f}' for t in ts)
                elif 'open' in e:
                    k = at(e['at'])
                    d = min((abs(st.P[x][k] - st.P[e['open']][k]), x) for x in st.deff)
                    ok, val = e.get('min', 0) <= d[0] <= e.get('max', 99), f'{d[1]} {d[0]:.2f} m'
                elif 'lane' in e:
                    m1, d1 = SP.lane(st, e['lane'], at(e['at']))
                    ok, val = m1 >= e.get('min', 1.0), f'{d1} {m1:.2f} m from the line to the rim'
                elif 'near' in e:
                    k = at(e['at'])
                    d = abs(st.P[e['near'][0]][k] - st.P[e['near'][1]][k])
                    ok, val = e.get('min', 0) <= d <= e.get('max', 99), f'{d:.2f} m'
                elif 'moves' in e:                                     # nobody stands still outside while the ball drives
                    ka, kb = at(e.get('from', 0)), at(e.get('to', play['duration']))
                    d = {i: max(abs(st.P[i][k] - st.P[i][ka]) for k in range(ka, kb + 1)) for i in e['moves']}
                    ok, val = min(d.values()) >= e.get('min', 1.0), ', '.join(f'{i} {x:.2f} m' for i, x in d.items())
                elif 'who' in e:
                    r = next((x for x in rep['reactions'] if x['who'] == e['who'] and e['does'] in x['what']), None)
                    ok, val = r is not None, r and f"{r['what']} {r['stim']}+{r['delay']} s"
                elif 'screen' in e:
                    r = next((x for x in rep['screens'] if x['who'] == e['screen']), None)
                    ok, val = bool(r) and r['verdict'] == 'LEGAL' and r['contact'] is not None, r and f"{r['verdict']} contact {r['contact']} set {r['set_for']}"
                else:
                    ok, val = False, 'unknown check'
            except Missing as x:
                ok, val = False, f'no event {x}'
            exp.append({'says': e.get('says', ''), 'ok': bool(ok), 'value': val})
    rep['expected'] = exp
    late = [n for n in play['notes'] if 'had to wait' in n]
    rep['ok'] = (lint['errors'] == 0 and gaps[0][0] >= 0.5 and all(s['verdict'] == 'LEGAL' for s in rep['screens']) and all(e['ok'] for e in exp)
                 and rep['vmax'] <= 7.0 and not late)
    rep['notes'] = play['notes'][1:]
    return rep


def summary(rep):
    L = [f"{rep['play']}: {'PASS' if rep['ok'] else 'CHECK'}  vmax {rep['vmax']} m/s  amax {rep['amax']} m/s2  lint {rep['lint']['errors']} ERROR / {rep['lint']['warns']} WARN  "
         f"min gap {rep['min_gap']}"]
    for f in rep['lint']['findings']:
        L.append(f"  lint {f['cls']} {f['check']} {f['player']} {f['t0']:.2f}-{f['t1']:.2f} {f['value']} {f['what']}")
    for f in rep['states']:
        L.append(f"  state {f['level']} {f['code']} {f['player']} {f['t0']}-{f['t1']} {f['info']}")
    for s in rep['screens']:
        L.append(f"  screen {s['who']} on {s['on']} ({s['kind']}): {s['verdict']} set {s['set']} contact {s['contact']} still {s['set_for']} s, {s['distance']} m, gap at set {s['gap_at_set']}"
                 f"{' blind' if s['blind'] else ''}, user {s['user_clearance']} m, defender {s['defender']} {'; '.join(s['problems'] + s['warnings'])}")
    for r in rep['reactions']:
        L.append(f"  react {r['who']} {r['what']} | {r['stimulus']} at {r['stim']} + {r['delay']} s")
    for p in rep['spacing']['passes']:
        L.append(f"  pass {p['from']}->{p['to']} {p['t0']}-{p['t1']} {p['length']} m {p['speed']} m/s clear {p['clearance']} ({p['closest']}), at catch {p['defender_at_catch']} {p['distance_at_catch']} m")
    for w in rep['spacing']['warnings']:
        L.append(f"  spacing {w['code']} {w['t0']}-{w['t1']} {w['text']}")
    for e in rep['expected']:
        L.append(f"  expect {'ok  ' if e['ok'] else 'FAIL'} {e['says']} [{e['value']}]")
    L += ['  note ' + n for n in rep['notes']]
    return '\n'.join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('spec', nargs='*')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--out', default=PLAYS)
    ap.add_argument('--report')
    ap.add_argument('-v', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    files = a.spec or [os.path.join(SCEN, f) for f in sorted(os.listdir(SCEN)) if f.endswith('.json')]
    bad = 0
    for f in files:
        spec = load(f if os.path.exists(f) else os.path.join(SCEN, f + '.json'))
        play, R = build(spec, a.v)
        rep = validate(play, spec)
        rep['iterations'] = R['iterations']
        json.dump(play, open(os.path.join(a.out, spec['id'] + '.json'), 'w'), separators=(',', ':'))
        if a.report:
            json.dump(rep, open(a.report, 'w'), indent=1)
        print(summary(rep))
        bad += not rep['ok']
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
