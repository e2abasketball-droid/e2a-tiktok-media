"""What every player has to do: root path, facing target, situation per frame. Built from the play file (tactics) and the V3.3 bake."""
import numpy as np

from anim import Rig
from library import BALL, DEF, FREE, GAME, HANDL, HANDR, HOLD, IDLE, JUMP, LAYUP, SHOOT
from mx import gauss, qconj, qmul, smooth01, wrap, yaw_of
from track import sample_track
from plan import HOLD as SCREENED, bump, plan_paths        # HOLD of the library is a label of clips
import guard as GD

RIM = np.array([0.0, 1.575])


def changes(p):
    r = Rig.get(p.rig)
    return qmul(p.q, qconj(np.broadcast_to(r.R, p.q.shape)))


def rle_expand(r, n):
    out = [None] * n
    for k, (i, v) in enumerate(r):
        e = r[k + 1][0] if k + 1 < len(r) else n
        for f in range(i, min(e, n)):
            out[f] = v
    return out


class Query:
    pass


def build_queries(play, base):
    """per player: root (n,2) tactical path, yaw target, speed, situation flags"""
    n, fps = base.n, base.fps
    T = np.minimum(np.arange(n) / fps, play['duration'])
    tr = {p['id']: sample_track(play['tracks'][p['id']], T) for p in play['players']}
    tr0 = tr
    tr, react, hits, sets = plan_paths(play, tr, n)          # landing space, vertical jumps: small, smooth changes of the authored tracks
    tr = GD.paths(play, tr, n, hits, sets)                                   # size-ups, answers of the defender, close-outs that sprint, small steps of who waits
    ball = base.ball.pos
    G = GD.read(play, tr, ball, n)                                           # who defends the ball, helps, closes out, waits
    holder = rle_expand(base.ball.holder_rle, n)
    acts = play.get('actions') or {}
    ev = play['ball']
    end = max([e['t1'] for e in ev if e['type'] in ('shot', 'layup')] + [-1.0])
    out = {}
    for p in play['players']:
        pid, team = p['id'], p['team']
        q = Query()
        q.id, q.team, q.sc = pid, team, base.players[pid].sc
        q.root, q.root0, q.react, q.guard = tr[pid], tr0[pid], react[pid], G[pid]
        q.hits = [(s, c) for s, k, _, _, c in hits if k == pid]
        q.sets = sets[pid]
        q.touched = [c for s, _, _, _, c in hits if s == pid]
        v = np.gradient(gauss(q.root, 4), axis=0) * fps
        q.vel, q.speed = v, np.linalg.norm(v, axis=1)
        qc = changes(base.players[pid])
        q.v33 = qc
        q.v33yaw = np.unwrap(yaw_of(qc[:, 0]))
        q.v33chest = np.unwrap(yaw_of(qc[:, 2]))
        # look direction of the tactics
        look = np.zeros((n, 2))
        face = [None] * n
        for a in acts.get(pid, []):
            if a.get('face') is not None:
                for f in range(int(np.ceil(a['from'] * fps - 1e-6)), min(n, int(a['to'] * fps) + 1)):
                    face[f] = a['face']
        for f in range(n):
            fc = face[f] if face[f] is not None else (p.get('guards') or 'ball' if team == 'X' else 'ball')
            if isinstance(fc, (int, float)):
                look[f] = q.root[f] + [np.cos(fc), np.sin(fc)]
            elif fc in tr:
                look[f] = tr[fc][f]
            elif fc == 'rim':
                look[f] = RIM
            else:
                look[f] = ball[f, :2]
        q.act = lambda kind, t, acts=acts.get(pid, []): any(a['type'] == kind and a['from'] - 1e-6 <= t <= a['to'] + 1e-6 for a in acts)
        d = look - q.root
        far = np.linalg.norm(d, axis=1) > 0.5
        ly = np.arctan2(d[:, 1], d[:, 0])
        # hold the last good direction when the target is on top of the player
        for f in range(1, n):
            if not far[f]:
                ly[f] = ly[f - 1]
        q.look = np.unwrap(ly)
        path = np.arctan2(v[:, 1], v[:, 0])
        q.has_ball = np.array([h == pid for h in holder])
        # ---- dribble / hold / pass / shot windows
        F = lambda t: int(round(t * fps))
        q.dribble = np.zeros(n, bool); q.holdb = np.zeros(n, bool)
        q.events, q.passes, q.guards = [], {round(e['t0'], 3): e['to'] for e in ev if e['type'] == 'pass'}, p.get('guards')
        q.held = []
        for i, e in enumerate(ev):
            if e['type'] == 'hold' and e['player'] == pid and not e.get('dribble') and i + 1 < len(ev) and ev[i + 1]['type'] != 'hold':
                q.held.append((e['from'], ev[i + 1]['t0']))
            if e['type'] == 'hold' and e['player'] == pid:
                (q.dribble if e.get('dribble') else q.holdb)[F(e['from']):F(e['to']) + 1] = True
            elif e['type'] == 'pass' and e['from'] == pid:
                q.events.append(('pass', e['t0'], e['t1'], e.get('style', 'chest')))
            elif e['type'] == 'pass' and e['to'] == pid:
                q.events.append(('catch', e['t1'], e['t0'], e.get('style', 'chest')))
            elif e['type'] in ('shot', 'layup') and e['player'] == pid:
                q.events.append((e['type'], e['t0'], e['t1'], ''))
            elif e['type'] == 'reb' and e['player'] == pid:
                q.events.append(('reb', e['t1'], e['t0'], ''))
        q.screen = np.array([q.act('screen', t) or q.act('screen', t + 0.45) for t in T])      # he arrives wide, he does not widen afterwards
        q.stance = np.array([q.act('stance', t) for t in T])
        q.contest = np.array([q.act('contest', t) for t in T])
        q.target = np.array([q.act('crash', t) for t in T])           # opt-in (ZB-09 scenario 'target'): a post man's hands up, the V3.3 arms are kept
        for r in q.react:                       # the reaction to a shot is planned (behave.py): no V3.3 contest arms there
            q.contest[max(0, r['f0'] - 60):r['f0'] + 60] = False
        q.over = T > end + 0.5 if end > 0 else np.zeros(n, bool)
        # ---- facing target
        if team == 'X':
            # a defender off the ball opens his chest between his man and the ball (he sees both); he does not stand with his back to it
            bd = ball[:, :2] - q.root
            db = np.unwrap(wrap(np.arctan2(bd[:, 1], bd[:, 0]) - q.look))
            db = db - 2 * np.pi * np.round(np.median(db) / (2 * np.pi))
            opn = np.sign(db) * np.clip(0.5 * (np.abs(db) - np.radians(24)), 0, np.radians(72))
            opn = np.where(np.linalg.norm(bd, axis=1) < 1.6, 0, opn) * (1 - smooth01((q.speed - 1.6) / 1.6))
            q.look = q.look + gauss(np.where(q.contest | q.over, 0, opn)[:, None], 14)[:, 0]
            sp = q.speed
            lim = np.radians(np.where(struck(q, n), np.interp(sp, [0, 1.2, 2.6, 3.6, 4.6], TURN_HIT), np.interp(sp, [0, 1.2, 2.6, 3.6, 4.6], TURN)))
            y = np.zeros(n)
            for f in range(n):
                off = wrap(q.look[f] - path[f])
                y[f] = path[f] + np.clip(off, -lim[f], lim[f]) if sp[f] > 0.35 else q.look[f]
            y = np.unwrap(y)
            y = gauss(y[:, None], 9)[:, 0]
            y = over_the_top(y, q, tr, n)
        else:
            y = q.v33yaw.copy()
            y = gauss(y[:, None], 6)[:, 0]
        q.yaw = y
        out[pid] = q
    return out, T, tr


SIDE, BLIND = 62.0, 140.0          # degrees between his pelvis and the screener: he opens to the first one; beyond the second one he is hit from behind and cannot


def over_the_top(y, q, tr, n):
    """the man who defends the ball sees the screen coming beside him: he opens the hips towards it, near knee past the screener, and goes over the top. With the
    screener square at his side or half behind him thigh meets thigh and the two trunks never touch"""
    for s, c in q.hits:
        k = slice(c - 6, c + SCREENED)
        if q.guard.team != 'X' or q.guard.on[k].mean() < 0.5:
            continue
        d = tr[s] - q.root
        a = wrap(np.arctan2(d[:, 1], d[:, 0]) - y)
        m = float(np.median(np.degrees(np.abs(a[k]))))
        if m > BLIND:
            continue
        sg = np.sign(np.median(a[k]))
        more = np.clip(sg * a - np.radians(SIDE), 0, np.radians(75)) * bump(n, c - 8, c + SCREENED + 10, 24, 30)
        y = y + sg * gauss(more[:, None], 6)[:, 0]
    return y


def struck(q, n):
    """(n,) a defender runs into a screen: screening.py was built and judged on the choice of frames and the turns of V2, they stay there"""
    x = np.zeros(n, bool)
    for _, c in q.hits:
        x[max(0, c - 40):c + 40] = True
    return x


def tag_cost(q, n):
    """(n, 11) cost per tag bit profile -> function(tagarray) giving cost rows; compact: list of (frame mask, dict)"""
    prof = []
    hit = struck(q, n)
    for f in range(n):
        if hit[f] and not q.over[f]:
            prof.append('hitrun' if q.speed[f] > 3.4 else 'hitset' if q.speed[f] < 1.1 else 'hit')
        elif q.dribble[f] or (q.has_ball[f] and not q.holdb[f]):
            prof.append('drib')
        elif q.holdb[f] or q.has_ball[f]:
            prof.append('hold')
        elif q.team == 'X':
            prof.append('defrun' if q.speed[f] > 3.4 else ('relax' if q.over[f] else 'stance' if q.speed[f] < 1.1 else 'def'))
        elif q.screen[f] and q.speed[f] < 1.0:
            prof.append('screen')
        elif q.speed[f] < 0.5:
            prof.append('relax' if q.over[f] else 'ready')
        else:
            prof.append('free')
    return prof


TURN = (180, 180, 105, 60, 26)     # degrees between the way of a defender and his pelvis at 0, 1.2, 2.6, 3.6 and 4.6 m/s
TURN_HIT = (180, 180, 100, 45, 18)  # the same while he runs into a screen
NOBALL = 40.0      # nobody without the ball moves with frames captured from somebody who dribbles: hands low, eyes down (audit T06 to T08)
PROFILE = {  # cost added per frame situation and database tag (squared-sigma units, per second)
    'drib': {FREE: 2.2, BALL: 0.0, HOLD: 1.6, DEF: 6.0, SHOOT: 3.0, LAYUP: 3.0, IDLE: 1.0},
    'hold': {FREE: 2.0, BALL: 1.6, HOLD: 0.0, DEF: 5.0, SHOOT: 1.5, LAYUP: 3.0, IDLE: 0.6},
    'def': {FREE: 2.0, BALL: 5.0, HOLD: 9.0, DEF: 0.0, SHOOT: 14.0, LAYUP: 14.0, IDLE: 5.0},
    'stance': {FREE: 9.0, BALL: 9.0, HOLD: 9.0, DEF: 0.0, SHOOT: 12.0, LAYUP: 12.0, IDLE: 9.0},
    'defrun': {FREE: 0.0, BALL: 3.4, HOLD: 8.0, DEF: 0.6, SHOOT: 14.0, LAYUP: 14.0, IDLE: 2.0},
    'screen': {FREE: 0.8, BALL: 3.0, HOLD: 0.2, DEF: 2.4, SHOOT: 3.0, LAYUP: 12.0, IDLE: 0.4},
    'ready': {FREE: 0.6, BALL: 3.0, HOLD: 0.0, DEF: 5.0, SHOOT: 4.0, LAYUP: 12.0, IDLE: 0.5},
    'relax': {FREE: 0.2, BALL: 3.0, HOLD: 1.0, DEF: 1.6, SHOOT: 3.0, LAYUP: 6.0, IDLE: 0.0},
    'free': {FREE: 0.0, BALL: 3.2, HOLD: 4.0, DEF: 2.2, SHOOT: 12.0, LAYUP: 12.0, IDLE: 0.4},
}


PROFILE['hit'], PROFILE['hitrun'], PROFILE['hitset'] = PROFILE['def'], PROFILE['defrun'], PROFILE['stance']


def tag_table(tags):
    """cost of every distinct tag value for every profile"""
    vals, inv = np.unique(tags, return_inverse=True)
    tab = {}
    for k, pr in PROFILE.items():
        c = np.zeros(len(vals))
        for i, v in enumerate(vals):
            cs = [pr[b] for b in pr if v & b]
            c[i] = min(cs) if cs else 4.0
            if v & BALL and k not in ('drib', 'hold', 'hit', 'hitrun', 'hitset'):
                c[i] = max(c[i], NOBALL)
        tab[k] = c[inv].astype(np.float32)
    return tab
