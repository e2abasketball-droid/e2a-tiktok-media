#!/usr/bin/env python3
"""E2A INNOVATION LAB - Basketball Motion State machine (session 2, motion6, 2026-12-21).

Per-player motion STATES derived from a play file (tracks sampled exactly as the engine draws them: feasible.EngineTrack ==
play.ts posAt) + its ball events + its actions, a TRANSITION TABLE of allowed state changes, and TIMING RULES. The checker
reports illegal / unnatural transitions per play (no node, no render, ~0.3 s per play).

  python3 -I tools/lab/motion/states.py template/tactical/plays/horns-rp-a-help.json [--json out.json] [--timeline]
  python3 -I tools/lab/motion/states.py --catalog [--recent] [--md table.md] [--json all.json]

States (17 + 'hold' = ball held without dribbling):
  offence  idle run sprint dribble change-direction pass receive shoot jump set-screen roll pop cut hold
  defence  idle run sprint stance slide closeout recover change-direction
Priority: ball events > actions > kinematics. Thresholds below are literature-scale estimates (not fitted to data).

Rules (code, level, what):
  ILLEGAL_TRANSITION  ERROR  a state change not in ALLOWED (e.g. idle -> sprint in one frame, shoot -> sprint)
  SHORT_STATE         WARN   a state shorter than MIN_DUR (flicker = robotic / disconnected move)
  SUDDEN_STOP         ERROR/WARN  run/sprint -> idle with mean braking > 14 / > 9 m/s^2
  SUDDEN_START        ERROR/WARN  idle -> run/sprint with mean acceleration > 14 / > 9 m/s^2
  ORIENTATION_SNAP    ERROR  the direction of travel turns > 100 deg in < 0.2 s at > 2.5 m/s (no stop, no plant)
  SCREEN_NOT_SET      ERROR  the screener is still moving (> 0.3 m/s) less than 0.15 s before contact (moving screen)
  SCREEN_MOVING       WARN   the screener moves > 0.5 m/s during his screen action
  CATCH_SHOOT_GATHER  ERROR/WARN  catch -> shot release < 0.25 / < 0.40 s (no time to gather, square up, load)
  SHOT_ON_THE_RUN     WARN   jump-shot release at > 2.0 m/s (layups excluded)
  CATCH_AT_SPRINT     WARN   receiver > 4.5 m/s at the catch (unnatural catch)
  CLOSEOUT_NO_CHOP    ERROR/WARN  closeout ends at > 2.5 / > 1.6 m/s (sprint, then chop steps expected)
  CARRY               ERROR  ball held without dribble while the holder travels > 1.2 m outside gather windows
  STATIC_DEFENDER     WARN   a defender stands still > 1.0 s while the ball AND his man move
"""
import argparse
import glob
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import feasible as F  # noqa: E402

HZ = 30
HOOP = (0.0, 1.575)
THREE = 6.75
V_IDLE, V_SPRINT = 0.3, 4.5

OFF_STATES = ['idle', 'run', 'sprint', 'dribble', 'change-direction', 'pass', 'receive', 'shoot', 'jump', 'set-screen',
              'roll', 'pop', 'cut', 'hold']
DEF_STATES = ['idle', 'run', 'sprint', 'stance', 'slide', 'closeout', 'recover', 'change-direction']
STATES = sorted(set(OFF_STATES) | set(DEF_STATES))

MOVE = {'run', 'sprint', 'cut', 'roll', 'pop', 'change-direction'}
_any_off = set(OFF_STATES)
# allowed transitions (from -> to). Everything not listed is ILLEGAL_TRANSITION.
ALLOWED = {
    'idle': {'run', 'dribble', 'pass', 'receive', 'shoot', 'jump', 'set-screen', 'hold', 'stance', 'slide', 'closeout',
             'roll', 'pop', 'cut', 'recover', 'change-direction'},
    'run': {'idle', 'sprint', 'change-direction', 'dribble', 'pass', 'receive', 'shoot', 'jump', 'set-screen', 'cut', 'roll',
            'pop', 'hold', 'stance', 'slide', 'closeout', 'recover'},
    'sprint': {'run', 'change-direction', 'cut', 'roll', 'receive', 'dribble', 'pass', 'jump', 'closeout', 'recover',
               'stance', 'slide', 'hold'},
    'change-direction': {'run', 'sprint', 'idle', 'cut', 'roll', 'pop', 'dribble', 'receive', 'pass', 'stance', 'slide',
                         'closeout', 'recover', 'hold', 'set-screen'},
    'dribble': {'pass', 'shoot', 'jump', 'hold', 'receive'},           # hold = pick-up (gather)
    'hold': {'pass', 'shoot', 'jump', 'dribble', 'idle', 'run'},      # idle/run: the ball leaves (other event ends)
    'pass': {'idle', 'run', 'sprint', 'cut', 'roll', 'pop', 'set-screen', 'change-direction', 'receive'},
    'receive': {'hold', 'dribble', 'pass', 'shoot', 'jump', 'idle', 'run'},
    'shoot': {'idle', 'run', 'receive', 'cut'},
    'jump': {'idle', 'run', 'receive', 'cut'},
    'set-screen': {'idle', 'run', 'roll', 'pop', 'cut', 'receive', 'set-screen', 'change-direction'},
    'roll': {'idle', 'run', 'sprint', 'receive', 'change-direction', 'set-screen', 'cut'},
    'pop': {'idle', 'run', 'receive', 'change-direction', 'set-screen'},
    'cut': {'idle', 'run', 'sprint', 'receive', 'change-direction', 'set-screen'},
    'stance': {'slide', 'run', 'closeout', 'recover', 'idle', 'change-direction'},
    'slide': {'stance', 'run', 'sprint', 'closeout', 'recover', 'idle', 'change-direction'},
    'closeout': {'stance', 'slide', 'idle', 'run', 'recover'},
    'recover': {'stance', 'slide', 'closeout', 'run', 'idle', 'change-direction'},
}
# minimum believable duration of a state once entered (s)
MIN_DUR = {'change-direction': 0.10, 'set-screen': 0.30, 'closeout': 0.35, 'slide': 0.15, 'roll': 0.30, 'pop': 0.30,
           'cut': 0.30, 'sprint': 0.15, 'recover': 0.15}
RULES = ['ILLEGAL_TRANSITION', 'SHORT_STATE', 'SUDDEN_STOP', 'SUDDEN_START', 'ORIENTATION_SNAP', 'SCREEN_NOT_SET',
         'SCREEN_MOVING', 'CATCH_SHOOT_GATHER', 'SHOT_ON_THE_RUN', 'CATCH_AT_SPRINT', 'CLOSEOUT_NO_CHOP', 'CARRY',
         'STATIC_DEFENDER']
T = dict(acc_err=14.0, acc_warn=9.0, snap_deg=100.0, snap_dt=0.2, snap_v=2.5, screen_set=0.15, screen_v=0.3,
         screen_move=0.5, gather_err=0.25, gather_warn=0.40, shot_run=2.0, catch_sprint=4.5, chop_err=2.5, chop_warn=1.6,
         carry=1.2, static_s=1.0, static_v=0.15, ball_moving=1.0, man_moving=1.0)


def resolve(p):
    if os.path.exists(p):
        return p
    q = os.path.join(PLAYS, f'{p}.json')
    if os.path.exists(q):
        return q
    raise SystemExit(f'play not found: {p}')


def team_of(play):
    return {p['id']: p.get('team', p['id'][0]) for p in play['players']}


# ------------------------------------------------------------------ sampling
class Kin:
    """positions / velocities of every player at HZ, sampled with the engine's own spline."""

    def __init__(self, play, hz=HZ):
        self.hz = hz
        self.dur = float(play['duration'])
        self.n = int(round(self.dur * hz)) + 1
        self.t = [i / hz for i in range(self.n)]
        self.pos, self.vel = {}, {}
        for p in play['players']:
            pid = p['id']
            wp = play['tracks'].get(pid)
            if not wp:
                continue
            E = F.EngineTrack(wp)
            P = [E.pos(t) for t in self.t]
            V = []
            for i in range(self.n):
                a, b = max(0, i - 1), min(self.n - 1, i + 1)
                dt = (b - a) / hz
                V.append(((P[b][0] - P[a][0]) / dt, (P[b][1] - P[a][1]) / dt))
            self.pos[pid], self.vel[pid] = P, V

    def speed(self, pid, i):
        v = self.vel[pid][i]
        return math.hypot(*v)

    def idx(self, t):
        return max(0, min(self.n - 1, int(round(t * self.hz))))


def ball_xy(play, K, i):
    """approximate ball floor position (holder hand ~ centre, passes linear, shots to the hoop)."""
    t = K.t[i]
    for e in play.get('ball', []):
        ty = e['type']
        if ty == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6 and e['player'] in K.pos:
            return K.pos[e['player']][i], e['player']
        if ty in ('pass', 'shot', 'layup', 'reb') and e['t0'] <= t <= e['t1']:
            u = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
            if ty == 'pass':
                a, b = K.pos.get(e['from'], [HOOP])[K.idx(e['t0'])], K.pos.get(e['to'], [HOOP])[K.idx(e['t1'])]
            elif ty == 'reb':
                a, b = HOOP, K.pos.get(e['player'], [HOOP])[K.idx(e['t1'])]
            else:
                a, b = K.pos.get(e['player'], [HOOP])[K.idx(e['t0'])], HOOP
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), None
    return None, None


def ball_track(play, K):
    xy = [ball_xy(play, K, i)[0] for i in range(K.n)]
    sp = []
    for i in range(K.n):
        a, b = max(0, i - 1), min(K.n - 1, i + 1)
        if xy[a] is None or xy[b] is None:
            sp.append(0.0)
        else:
            sp.append(math.dist(xy[a], xy[b]) * K.hz / max(1, b - a))
    return xy, sp


# ------------------------------------------------------------------ classification
def _hdg(v):
    return math.atan2(v[1], v[0])


def _wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def dist_hoop(p):
    return math.dist(p, HOOP)


def moving(sp, on=0.4, off=0.25):
    """hysteresis on speed (m/s): starts moving above `on`, stops below `off` (no idle/run flicker at ~V_IDLE)."""
    out, m = [], False
    for s in sp:
        m = s > on if not m else s >= off
        out.append(m)
    return out


def classify(play, K=None):
    """-> (K, {pid: [state per frame]})"""
    K = K or Kin(play)
    team = team_of(play)
    ev = play.get('ball', [])
    acts = play.get('actions') or {}
    out = {}
    for pid in K.pos:
        off = team.get(pid) == 'O' or (team.get(pid) not in ('X', 'D') and pid.startswith('O'))
        sp = [K.speed(pid, i) for i in range(K.n)]
        mv = moving(sp)
        st = ['idle' if not m else 'sprint' if s >= V_SPRINT else 'run' for s, m in zip(sp, mv)]
        # change of direction: travel direction turns > 45 deg within 0.3 s at > 2 m/s
        w = int(0.15 * K.hz)
        for i in range(w, K.n - w):
            if sp[i - w] > 2.0 and sp[i + w] > 2.0:
                dh = abs(_wrap(_hdg(K.vel[pid][i + w]) - _hdg(K.vel[pid][i - w])))
                if dh > math.radians(45):
                    st[i] = 'change-direction'
        # runs (engine rest-to-rest) of offence without the ball toward the rim = cut
        if off:
            for r in F.engine_runs(play['tracks'][pid]):
                i0, i1 = K.idx(r['t'][0]), K.idx(r['t'][-1])
                if i1 - i0 < 3:
                    continue
                pk = max(sp[i0:i1 + 1])
                if pk > 3.0 and dist_hoop(K.pos[pid][i0]) - dist_hoop(K.pos[pid][i1]) > 1.5:
                    for i in range(i0, i1 + 1):
                        if st[i] in ('run', 'sprint'):
                            st[i] = 'cut'
        # actions
        for a in acts.get(pid, []):
            ty = a.get('type')
            i0, i1 = K.idx(a.get('from', 0)), K.idx(a.get('to', K.dur))
            if ty == 'screen':
                for i in range(i0, i1 + 1):
                    st[i] = 'set-screen'
                # after the screen: roll (to the rim) or pop (away / out to the arc) until he stops
                j = i1 + 1
                while j < K.n and sp[j] < V_IDLE and j < i1 + int(0.5 * K.hz):
                    j += 1
                k = j
                while k < K.n and sp[k] >= V_IDLE:
                    k += 1
                if k - j >= 3:
                    d0, d1 = dist_hoop(K.pos[pid][j]), dist_hoop(K.pos[pid][min(k, K.n - 1)])
                    lab = 'roll' if d1 < d0 - 0.5 and d1 < 4.5 else 'pop'
                    for i in range(j, k):
                        if st[i] != 'change-direction':
                            st[i] = lab
            elif ty in ('stance', 'contest', 'help', 'deny', 'topLock', 'blitz', 'trap', 'chin', 'bump', 'hide', 'boxout'):
                tgt = a.get('face')
                for i in range(i0, i1 + 1):
                    s = sp[i]
                    if not mv[i]:
                        st[i] = 'stance'
                    elif s > 3.2:
                        st[i] = 'recover' if st[i] != 'change-direction' else st[i]
                    else:
                        lateral = True
                        if tgt in K.pos:
                            to = K.pos[tgt][i]; me = K.pos[pid][i]
                            ang = abs(_wrap(_hdg(K.vel[pid][i]) - math.atan2(to[1] - me[1], to[0] - me[0])))
                            lateral = 0.6 < ang < 2.55
                        st[i] = 'slide' if lateral else 'recover'
            elif ty == 'closeout':
                for i in range(i0, i1 + 1):
                    st[i] = 'closeout'
        # ball events (highest priority)
        for e in ev:
            ty = e['type']
            if ty == 'hold' and e['player'] == pid:
                i0, i1 = K.idx(e['from']), K.idx(e['to'])
                for i in range(i0, i1 + 1):
                    st[i] = 'dribble' if e.get('dribble') else 'hold'
        for e in ev:
            if e['type'] == 'shot' and e['player'] == pid:
                for i in range(K.idx(e['t0'] - 0.25), K.idx(e['t0'] + 0.2) + 1):
                    st[i] = 'shoot'
            if e['type'] == 'layup' and e['player'] == pid:
                for i in range(K.idx(e['t0'] - 0.15), K.idx(e['t0'] + 0.25) + 1):
                    st[i] = 'jump'
        for e in ev:
            ty = e['type']
            if ty == 'pass' and e.get('from') == pid:
                for i in range(K.idx(e['t0'] - 0.15), K.idx(e['t0'] + 0.1) + 1):
                    st[i] = 'pass'
            if ty in ('pass', 'reb') and e.get('to', e.get('player')) == pid:
                for i in range(K.idx(e['t1'] - 0.15), K.idx(e['t1'] + 0.15) + 1):
                    st[i] = 'receive'
        if not off:
            st = ['stance' if s == 'hold' else s for s in st]
        out[pid] = st
    return K, out


def segments(states, K):
    seg = []
    for i, s in enumerate(states):
        if seg and seg[-1]['s'] == s:
            seg[-1]['i1'] = i
        else:
            seg.append({'s': s, 'i0': i, 'i1': i})
    for g in seg:
        g['t0'], g['t1'] = round(K.t[g['i0']], 3), round(K.t[g['i1']], 3)
        g['dur'] = round((g['i1'] - g['i0'] + 1) / K.hz, 3)
    return seg


# ------------------------------------------------------------------ checker
def check(play, K=None, S=None):
    if S is None:
        K, S = classify(play, K)
    team = team_of(play)
    ev = play.get('ball', [])
    acts = play.get('actions') or {}
    find = []

    def f(code, level, pid, t0, t1, info):
        find.append({'code': code, 'level': level, 'player': pid, 't0': round(t0, 2), 't1': round(t1, 2), 'info': info})

    for pid, st in S.items():
        seg = segments(st, K)
        sp = [K.speed(pid, i) for i in range(K.n)]
        for a, b in zip(seg, seg[1:]):
            if b['s'] not in ALLOWED.get(a['s'], set()) and a['s'] != b['s']:
                f('ILLEGAL_TRANSITION', 'ERROR', pid, a['t1'], b['t0'], f"{a['s']} -> {b['s']}")
        for k, g in enumerate(seg):
            md = MIN_DUR.get(g['s'])
            if md and g['dur'] < md - 1e-6 and 0 < k < len(seg) - 1:
                f('SHORT_STATE', 'WARN', pid, g['t0'], g['t1'], f"{g['s']} lasts {g['dur']:.2f} s (< {md})")
        # sudden stop / start: from a moving frame to idle (and back), mean acceleration over the change
        for i in range(1, K.n):
            if st[i] == 'idle' and st[i - 1] in MOVE:
                j = i - 1
                while j > 0 and sp[j - 1] > sp[j] and i - j < int(0.6 * K.hz):
                    j -= 1
                v, dt = sp[j], (i - j) / K.hz
                acc = (v - sp[i]) / max(dt, 1 / K.hz)
                if v > 2.0 and acc > T['acc_warn']:
                    f('SUDDEN_STOP', 'ERROR' if acc > T['acc_err'] else 'WARN', pid, K.t[j], K.t[i],
                      f'{v:.1f} m/s -> stop in {dt:.2f} s ({acc:.1f} m/s^2)')
            if st[i - 1] == 'idle' and st[i] in MOVE:
                j = i
                while j < K.n - 1 and sp[j + 1] > sp[j] and j - i < int(0.6 * K.hz):
                    j += 1
                v, dt = sp[j], (j - i + 1) / K.hz
                acc = (v - sp[i - 1]) / dt
                if v > 2.0 and acc > T['acc_warn']:
                    f('SUDDEN_START', 'ERROR' if acc > T['acc_err'] else 'WARN', pid, K.t[i - 1], K.t[j],
                      f'0 -> {v:.1f} m/s in {dt:.2f} s ({acc:.1f} m/s^2)')
        # orientation snap
        w = max(1, int(T['snap_dt'] * K.hz / 2))
        i = w
        while i < K.n - w:
            if sp[i - w] > T['snap_v'] and sp[i + w] > T['snap_v'] and min(sp[i - w:i + w + 1]) > 1.0:
                dh = math.degrees(abs(_wrap(_hdg(K.vel[pid][i + w]) - _hdg(K.vel[pid][i - w]))))
                if dh > T['snap_deg']:
                    f('ORIENTATION_SNAP', 'ERROR', pid, K.t[i - w], K.t[i + w], f'travel direction turns {dh:.0f} deg in '
                      f'{2 * w / K.hz:.2f} s at {sp[i]:.1f} m/s')
                    i += 2 * w
                    continue
            i += 1
        # screens
        for a in acts.get(pid, []):
            if a.get('type') != 'screen':
                continue
            i0, i1 = K.idx(a['from']), K.idx(a['to'])
            tgt = a.get('face') if a.get('face') in K.pos else None
            if tgt is None:
                h = next((e['player'] for e in ev if e['type'] == 'hold' and e['from'] <= a['from'] <= e['to']), None)
                tgt = h if h in K.pos and h != pid else None
            if tgt is None:
                continue
            # contact = the screen action's start (authored moment the screen is hit; = Motion V5 screen-arrival rule)
            ic = i0
            j = ic
            while j > 0 and sp[j] <= T['screen_v']:
                j -= 1
            set_for = (ic - j) / K.hz if (j > 0 or sp[0] > T['screen_v']) else 9.0
            if set_for < T['screen_set'] - 1e-6:
                f('SCREEN_NOT_SET', 'ERROR', pid, K.t[j], K.t[ic], f'set only {set_for:.2f} s before contact with {tgt} '
                  f'at {K.t[ic]:.2f} s (needs >= {T["screen_set"]})')
            mv = max(sp[i0:i1 + 1])
            if mv > T['screen_move']:
                f('SCREEN_MOVING', 'WARN', pid, K.t[i0], K.t[i1], f'moves up to {mv:.2f} m/s during the screen')
    # ball-event timing rules
    catches = {}
    for e in ev:
        if e['type'] in ('pass', 'reb'):
            r = e.get('to', e.get('player'))
            catches.setdefault(r, []).append(e['t1'])
            if r in K.pos:
                v = K.speed(r, K.idx(e['t1']))
                if v > T['catch_sprint']:
                    f('CATCH_AT_SPRINT', 'WARN', r, e['t1'], e['t1'], f'catches at {v:.1f} m/s')
    for e in ev:
        if e['type'] not in ('shot', 'layup') or e['player'] not in K.pos:
            continue
        p = e['player']
        prev = [c for c in catches.get(p, []) if c <= e['t0'] + 1e-6]
        drib = any(h['type'] == 'hold' and h['player'] == p and h.get('dribble') and h['to'] > (prev[-1] if prev else -1)
                   and h['to'] <= e['t0'] + 1e-6 for h in ev)
        if e['type'] == 'shot' and prev and not drib:
            g = e['t0'] - prev[-1]
            if g < T['gather_warn']:
                f('CATCH_SHOOT_GATHER', 'ERROR' if g < T['gather_err'] else 'WARN', p, prev[-1], e['t0'],
                  f'catch -> release {g:.2f} s')
        if e['type'] == 'shot':
            v = K.speed(p, K.idx(e['t0']))
            if v > T['shot_run']:
                f('SHOT_ON_THE_RUN', 'WARN', p, e['t0'], e['t0'], f'jump shot released at {v:.1f} m/s')
    # carry: held (no dribble) and travelling, outside the gather windows (0.25 s after a catch, 0.45 s before a release)
    for e in ev:
        if e['type'] != 'hold' or e.get('dribble') or e['player'] not in K.pos:
            continue
        p = e['player']
        a, b = e['from'] + 0.25, e['to'] - 0.45
        nxt = next((q for q in ev if q is not e and q.get('t0', q.get('from', -1)) >= e['to'] - 1e-6), None)
        if nxt is not None and nxt['type'] == 'layup':
            b = e['to'] - 0.8      # gather + two steps
        if b - a < 0.1:
            continue
        pa, pb = K.pos[p][K.idx(a)], K.pos[p][K.idx(b)]
        path = sum(math.dist(K.pos[p][i], K.pos[p][i + 1]) for i in range(K.idx(a), K.idx(b)))
        if path > T['carry']:
            f('CARRY', 'ERROR', p, a, b, f'travels {path:.2f} m holding the ball without dribbling')
    # closeouts
    for pid, st in S.items():
        for g in segments(st, K):
            if g['s'] != 'closeout':
                continue
            sp = [K.speed(pid, i) for i in range(g['i0'], g['i1'] + 1)]
            pk = max(sp)
            # arrival = the moment the closeout run comes to rest (or the end of the window)
            k = next((i for i in range(len(sp)) if i > sp.index(pk) and sp[i] < V_IDLE), len(sp) - 1)
            end = max(sp[max(0, k - int(0.2 * K.hz)):k + 1]) if k > 0 else sp[0]
            if pk > 2.0 and end > T['chop_warn']:
                f('CLOSEOUT_NO_CHOP', 'ERROR' if end > T['chop_err'] else 'WARN', pid, g['t0'], g['t1'],
                  f'arrives at {end:.1f} m/s (peak {pk:.1f}); chop steps want <= {T["chop_warn"]}')
    # static defenders
    for r in static_defender_spans(play, K, S):
        f('STATIC_DEFENDER', 'WARN', r['player'], r['t0'], r['t1'], f"stands {r['dur']:.1f} s while the ball and {r['man']} move")
    find.sort(key=lambda x: (x['t0'], x['player']))
    return find


def assignments(play):
    return {p['id']: p['guards'] for p in play['players'] if p.get('guards')}


def static_mask(play, K, pid, bsp=None):
    """frames where defender pid is static while the ball and his man both move."""
    asg = assignments(play)
    man = asg.get(pid)
    if bsp is None:
        bsp = ball_track(play, K)[1]
    m = []
    for i in range(K.n):
        s = K.speed(pid, i) < T['static_v']
        b = bsp[i] > T['ball_moving']
        mm = man in K.pos and K.speed(man, i) > T['man_moving']
        m.append(s and b and mm)
    return m, man


def static_defender_spans(play, K, S=None):
    team = team_of(play)
    bsp = ball_track(play, K)[1]
    out = []
    for pid in K.pos:
        if team.get(pid) == 'O':
            continue
        m, man = static_mask(play, K, pid, bsp)
        i = 0
        while i < K.n:
            if m[i]:
                j = i
                while j + 1 < K.n and m[j + 1]:
                    j += 1
                d = (j - i + 1) / K.hz
                if d >= T['static_s']:
                    out.append({'player': pid, 'man': man, 't0': K.t[i], 't1': K.t[j], 'dur': d})
                i = j + 1
            else:
                i += 1
    return out


def analyse(play):
    K, S = classify(play)
    find = check(play, K, S)
    counts = {r: 0 for r in RULES}
    for x in find:
        counts[x['code']] += 1
    trans = {}
    for pid, st in S.items():
        for a, b in zip(segments(st, K), segments(st, K)[1:]):
            trans[f"{a['s']}>{b['s']}"] = trans.get(f"{a['s']}>{b['s']}", 0) + 1
    occ = {s: 0 for s in STATES}
    for st in S.values():
        for s in st:
            occ[s] += 1
    return {'play': play.get('id'), 'findings': find, 'counts': counts,
            'errors': sum(x['level'] == 'ERROR' for x in find), 'warns': sum(x['level'] == 'WARN' for x in find),
            'transitions': trans, 'state_seconds': {s: round(n / K.hz, 2) for s, n in occ.items() if n},
            'timeline': {pid: [(g['s'], g['t0'], g['t1']) for g in segments(st, K)] for pid, st in S.items()}}


RECENT = ['horns-rp-a-help-v2', 'horns-rp-a-help-v3', 'horns-rp-a-help-gf', 'horns-rp-b-stay-v2', 'horns-rp-b-stay-v3',
          'horns-rp-b-stay-gf', 'lab-lm-right-v2', 'lab-lm-right-v3', 'lab-lm-wrong-v2', 'e2al5-deny-good-gf',
          'e2al5-broken-good-gf', 'e2al-c3-good-gf']


def catalog_ids(recent=False):
    import play_catalog as pc
    ids = [p for v in pc.CONCEPTS.values() for p in v]
    if recent:
        ids += [r for r in RECENT if os.path.exists(os.path.join(PLAYS, f'{r}.json'))]
    return ids


SHORT = {'ILLEGAL_TRANSITION': 'ILL', 'SHORT_STATE': 'SHRT', 'SUDDEN_STOP': 'STOP', 'SUDDEN_START': 'STRT',
         'ORIENTATION_SNAP': 'SNAP', 'SCREEN_NOT_SET': 'SCR', 'SCREEN_MOVING': 'SCRM', 'CATCH_SHOOT_GATHER': 'GATH',
         'SHOT_ON_THE_RUN': 'SRUN', 'CATCH_AT_SPRINT': 'CSPR', 'CLOSEOUT_NO_CHOP': 'CHOP', 'CARRY': 'CARRY',
         'STATIC_DEFENDER': 'STAT'}


def md_table(rows):
    h = '| play | ERR | WARN | ' + ' | '.join(SHORT[r] for r in RULES) + ' |\n'
    h += '|' + '---|' * (3 + len(RULES)) + '\n'
    tot = {r: 0 for r in RULES}
    for r in rows:
        h += f"| {r['play']} | {r['errors']} | {r['warns']} | " + ' | '.join(str(r['counts'][k]) for k in RULES) + ' |\n'
        for k in RULES:
            tot[k] += r['counts'][k]
    h += f"| **total ({len(rows)})** | **{sum(r['errors'] for r in rows)}** | **{sum(r['warns'] for r in rows)}** | " + \
        ' | '.join(str(tot[k]) for k in RULES) + ' |\n'
    return h


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('play', nargs='?')
    ap.add_argument('--catalog', action='store_true'); ap.add_argument('--recent', action='store_true')
    ap.add_argument('--plays', nargs='*'); ap.add_argument('--md'); ap.add_argument('--json')
    ap.add_argument('--timeline', action='store_true'); ap.add_argument('-q', action='store_true')
    a = ap.parse_args()
    if a.catalog or a.plays:
        ids = a.plays or catalog_ids(a.recent)
        rows = [analyse(json.load(open(resolve(p)))) for p in ids]
        t = md_table(rows)
        print(t)
        if a.md:
            open(a.md, 'w').write(t)
        if a.json:
            json.dump(rows, open(a.json, 'w'), indent=1)
        return 0
    if not a.play:
        ap.error('give a play or --catalog')
    r = analyse(json.load(open(resolve(a.play))))
    if not a.q:
        for x in r['findings']:
            print(f"{x['level']:5} {x['code']:18} {x['player']:4} {x['t0']:6.2f}-{x['t1']:6.2f}  {x['info']}")
        if a.timeline:
            for pid, tl in r['timeline'].items():
                print(pid, ' '.join(f'{s}[{t0:.1f}-{t1:.1f}]' for s, t0, t1 in tl))
        print(f"{r['play']}: {r['errors']} ERROR, {r['warns']} WARN")
    if a.json:
        json.dump(r, open(a.json, 'w'), indent=1)
    return 1 if r['errors'] else 0


if __name__ == '__main__':
    sys.exit(main())
