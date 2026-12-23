#!/usr/bin/env python3
"""Lab rebchain (S2 wave 6): CHAIN the offline rebound bake into the rebound itself.

wave 3 (rebound_bake.py) simulated the missed ball off the ring but stopped at the next ball event: nobody caught it.
This tool goes on until somebody does:

 1. simulate the miss (rebound_bake.simulate, analytic model: FIBA torus ring, board, floor, drag; deterministic)
 2. CATCH WINDOW: keys where the ball is 2.0-3.4 m high, at its apex or descending (vz <= +0.25 m/s), at least
    MIN_AFTER_RING s after the ring contact and outside the basket-interference zone (>= NO_TOUCH m from the ring axis)
 3. REBOUNDER = who reaches it first. For every candidate the start is the first moment, from shortly before the ring
    contact, that his track is at rest (a boxed-out / boxing-out player); the move to the catch spot (0.32 m behind the
    ball, on his side) must be FEASIBLE with tools/lab/motion/feasible.py (human start/brake/turn limits) and end
    TAKEOFF s before the catch (two-foot jump, apex = catch); the jump height H = (z_ball - Z_STAND) / H_GAIN must be
    <= --h-max (0.75 m). Earliest feasible catch wins (ties: the shorter move). Every candidate's verdict is reported.
 4. The winner's track gets the planned move + a standstill through the jump and the landing; the play gets a
    `reb` event (t0 = ring contact, t1 = catch, H, to, path = the simulated keys) and a hold from the catch.
 5. EXACT HANDS: the V3.3 body-derived catch point (chain_state.mts = the engine's own rebBallP(body(t1))) is solved
    against the ball: the catch spot moves by the xy residual and H by the z residual until they meet (< 1 cm), and
    the last residual is blended into the path's final REB_TAIL s, so the last key IS the catch point (no palm gap, no
    teleport). The legacy sampler (play.ts) follows the same keys and then lowers the ball to the hand spot (REB_SECURE).
Refuses (exit 2): ball goes in, nobody can reach a catch window, or the ball passes through a body before the catch.

  python3 -I tools/lab/shotarc/rebound_chain.py --play zone32d-c-shot-boxout --new-id my-reb [--hit 0.2 --hit-lat 0]
      [--candidates X4,X5,O4,O5] [--extend 6.0] [--h-max 0.75] [--report r.json] [--dry]
Library: chain(play, ...) -> (new_play, report); used by gen_rebchain_plays.py.
"""
import argparse
import copy
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'motion'))
import rebound_bake as rb  # noqa: E402
import feasible as fz  # noqa: E402

ROOT, TEMPLATE, PLAYS = rb.ROOT, rb.TEMPLATE, rb.PLAYS
WINDOW = (2.0, 3.4)      # m: catch window (ball centre height)
VZ_MAX = 0.25            # m/s: apex or descending
MIN_AFTER_RING = 0.25    # s: nobody catches the ball ON the ring
NO_TOUCH = 0.75          # m from the ring axis (horizontal): basket interference / cylinder
TAKEOFF = 0.30           # s: two-foot take-off before the apex (compile33 rebound jump)
LAND = 0.45              # s: standstill after the catch (landing)
Z_STAND = 2.12           # m: V3.3 overhead catch point with H = 0 (measured on reb2-open, chain_state.mts)
H_GAIN = 1.10            # m of catch height per m of jump H (measured: H 0 -> 2.12 m, H 0.5 -> 2.67 m)
H_MIN = 0.05             # m: smallest rebound jump (a catch lower than Z_STAND + H_GAIN * H_MIN is not an overhead catch)
BEHIND = 0.32            # m: catch spot behind the ball (arms reach forward to it)
BODY_R = 0.30            # m: ball through a body (xy) below BODY_Z before the catch = refused
BODY_Z = 1.95
REB_TAIL = 0.20          # s: final residual blended into the path's tail
MAX_RESIDUAL = 0.12      # m: larger hand-ball miss after the solve = refused (the tail blend would look like a nudge)
REST_V = 0.10            # m/s
LIMITS_USED = {}
ENGINE_HOOP = rb.C['HOOP']


def node(script, play):
    with tempfile.TemporaryDirectory() as td:
        tmp = os.path.join(td, 'p.json')
        json.dump(play, open(tmp, 'w'))
        r = subprocess.run(['node', '--import', os.path.join(ROOT, 'tools/lab/ball/json_hook.mjs'), '--experimental-strip-types',
                            os.path.join(HERE, script), tmp], cwd=TEMPLATE, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f'{script} failed: {r.stderr[-600:]}')
    return json.loads(r.stdout.strip().splitlines()[-1])


def speed(trk, t, h=0.01):
    a, b = trk.pos(t - h), trk.pos(t + h)
    return math.hypot(b[0] - a[0], b[1] - a[1]) / (2 * h)


def rest_start(trk, t_from, t_to, step=0.01):
    """first time in [t_from, t_to] at which the track is at rest (and stays at rest for 0.05 s)."""
    t = t_from
    while t <= t_to + 1e-9:
        if speed(trk, t) < REST_V and speed(trk, t + 0.05) < REST_V:
            return round(t, 3)
        t += step
    return None


def catch_window(keys, t_ring, events=()):
    """catch-window keys BEFORE the first floor contact (after it, it is a loose ball, not a rebound catch)."""
    t_floor = min([e[1] for e in events if e[0] == 'floor'] + [1e9])
    out = []
    for i in range(1, len(keys)):
        dt, x, y, z = keys[i]
        if dt >= t_floor or z <= rb.C['BALL_R'] + 0.01:
            break
        vz = (keys[i][3] - keys[i - 1][3]) / (keys[i][0] - keys[i - 1][0])
        if dt < MIN_AFTER_RING or not (WINDOW[0] <= z <= WINDOW[1]) or vz > VZ_MAX:
            continue
        if math.hypot(x - ENGINE_HOOP[0], y - ENGINE_HOOP[1]) < NO_TOUCH or y < rb.C['BOARD_Y'] + 0.15:
            continue
        out.append({'i': i, 't': round(t_ring + dt, 5), 'dt': dt, 'B': [x, y, z], 'vz': round(vz, 3)})
    return out


def spot_for(B, p0):
    dx, dy = B[0] - p0[0], B[1] - p0[1]
    d = math.hypot(dx, dy)
    if d < 0.1:   # already under it: stand on the court side of the ball (away from the board)
        dx, dy = B[0] - ENGINE_HOOP[0], B[1] - ENGINE_HOOP[1]
        d = math.hypot(dx, dy) or 1.0
    return [B[0] - dx / d * BEHIND, B[1] - dy / d * BEHIND]


def plan_for(trk, t_ring, tc, S, who, L=fz.LIMITS):
    """-> (ok, t_start, p0, plan|None, why)"""
    t_take = tc - TAKEOFF
    ts = rest_start(trk, t_ring - 0.2, t_take)
    if ts is None:
        return False, None, None, None, 'never at rest before the take-off'
    p0 = trk.pos(ts)
    d = math.hypot(S[0] - p0[0], S[1] - p0[1])
    if d < 0.03:
        return True, ts, p0, None, f'already there ({d:.2f} m)'
    if t_take - ts < 0.12:
        return False, ts, p0, None, f'{d:.2f} m to go, no time ({t_take - ts:.2f} s)'
    pl = fz.plan_move(tuple(p0), tuple(S), t_arrive=t_take, t_start=ts, L=L, who=who)
    return pl.feasible, ts, p0, pl, pl.explain()


def choose(play, keys, t_ring, candidates, h_max, events=(), t_after=-1.0, offset=None, L=fz.LIMITS):
    """-> (winner dict | None, verdicts)"""
    trk = {pid: fz.EngineTrack(play['tracks'][pid]) for pid in candidates}
    win = [w for w in catch_window(keys, t_ring, events) if w['t'] > t_after + 1e-9]
    verdicts = {}
    best = None
    for pid in candidates:
        first = None
        why, lead = 'no catch window sample', 9e9
        for w in win:
            H = (w['B'][2] - Z_STAND) / H_GAIN
            if H < H_MIN:
                why = f"ball too low for an overhead catch ({w['B'][2]:.2f} m)" if lead > 5 else why
                continue
            if H > h_max:
                why = f"ball too high ({w['B'][2]:.2f} m needs H {H:.2f} > {h_max})"
                continue
            p_now = trk[pid].pos(w['t'] - TAKEOFF)
            S = spot_for(w['B'], p_now) if offset is None else [w['B'][0] - offset[0], w['B'][1] - offset[1]]
            ok, ts, p0, pl, why_i = plan_for(trk[pid], t_ring, w['t'], S, pid, L)
            ld = pl.lead_needed if pl is not None else (0.0 if ok else 5.0)
            if ld < lead:
                why, lead = f"best try: catch at {w['t']:.2f} s: " + why_i, ld
            if ok:
                move = math.hypot(S[0] - p0[0], S[1] - p0[1])
                first = dict(w, player=pid, S=S, H=max(H_MIN, H), t_start=ts, p0=list(p0), move=round(move, 3), plan=why)
                break
        verdicts[pid] = ({'catch_t': first['t'], 'z': round(first['B'][2], 3), 'move_m': first['move'], 'H': round(first['H'], 3)}
                         if first else {'catch_t': None, 'why': why, 'lead_needed_s': round(lead, 3)})
        if first and (best is None or first['t'] < best['t'] - 1e-9 or (abs(first['t'] - best['t']) < 1e-9 and first['move'] < best['move'])):
            best = first
    return best, verdicts, len(win)


def measure_offset(play, q, keys, t_ring, tq, win, si):
    """xy offset of q's V3.3 catch point from his track position at tq (trial reb at the window key tq, H 0.4)."""
    w = min(win, key=lambda w: abs(w['t'] - tq))
    tp = copy.deepcopy(play)
    tp['ball'] = tp['ball'][:si + 1] + [
        {'type': 'reb', 'player': q, 't0': t_ring, 't1': round(w['t'], 5), 'H': 0.4},
        {'type': 'hold', 'player': q, 'from': round(w['t'], 5), 'to': tp['duration']}]
    P1 = node('chain_state.mts', tp)[0]['P1']
    pos = fz.EngineTrack(tp['tracks'][q]).pos(w['t'])
    return [P1[0] - pos[0], P1[1] - pos[1]]


def rewrite_track(wp, ts, p0, S, tc, t_end, who):
    """keys < ts kept (+ a rest key at ts), planned move to S arriving at tc - TAKEOFF, standstill at S to t_end."""
    keep = [list(k) for k in wp if k[0] < ts - 1e-6]
    if not keep or abs(keep[-1][1] - p0[0]) > 1e-6 or abs(keep[-1][2] - p0[1]) > 1e-6:
        keep.append([round(ts, 4), round(p0[0], 4), round(p0[1], 4)])
    d = math.hypot(S[0] - p0[0], S[1] - p0[1])
    if d >= 0.03:
        pl = fz.plan_move(tuple(p0), tuple(S), t_arrive=tc - TAKEOFF, t_start=ts, who=who)
        if not pl.feasible:   # the catch-point solve moved the spot a few cm: the qc2-safe profile (still < qc2 ERROR)
            pl = fz.plan_move(tuple(p0), tuple(S), t_arrive=tc - TAKEOFF, t_start=ts, L=fz.QC_SAFE, who=who)
            LIMITS_USED[who] = 'QC_SAFE'
        if not pl.feasible:
            raise RuntimeError(pl.explain())
        mv = [list(k) for k in pl.keys]
        if mv and abs(mv[0][0] - keep[-1][0]) < 1e-6:
            mv = mv[1:]
        keep += mv
        end = [keep[-1][1], keep[-1][2]]
    else:
        end = [keep[-1][1], keep[-1][2]]
    keep.append([round(t_end, 4), end[0], end[1]])
    return keep


def blend_tail(path, P1):
    k = path[-1]
    r = [P1[0] - k[1], P1[1] - k[2], P1[2] - k[3]]
    T = path[-1][0]
    out = []
    for q in path:
        w = max(0.0, min(1.0, (q[0] - (T - REB_TAIL)) / REB_TAIL))
        w = w * w * (3 - 2 * w)
        out.append([round(q[0], 5), round(q[1] + r[0] * w, 5), round(q[2] + r[1] * w, 5), round(q[3] + r[2] * w, 5)])
    return out, r


def chain(play, *, hit=None, hit_lat=None, candidates=None, gravity=True, h_max=0.75, sim_T=2.0, hold_to=None, iters=8, log=print):
    play = copy.deepcopy(play)
    if gravity:
        play['shotArc'] = 'gravity'
    si = next(i for i, e in enumerate(play['ball']) if e['type'] == 'shot' and e.get('make') is False)
    sh = play['ball'][si]
    if hit is not None:
        sh['hit'] = hit
    if hit_lat is not None:
        sh['hitLat'] = hit_lat
    sh.pop('missPath', None)
    play['ball'] = play['ball'][:si + 1]          # the chain owns everything after the miss
    play_in = copy.deepcopy(play)
    st = node('bake_state.mts', play)
    t_ring = st['t1']
    keys, events, made = rb.simulate(st['hit'], st['vIn'], min(sim_T, play['duration'] - t_ring))
    rep = {'t_ring': t_ring, 'hit': [round(c, 4) for c in st['hit']], 'v_in': [round(c, 3) for c in st['vIn']],
           'contacts': [e[0] + '@' + str(e[1]) for e in events[:8]], 'made_in_sim': made}
    if made:
        raise SystemExit('REFUSED: the simulated ball goes in')
    keys[0] = [0.0, *st['hit']]
    if candidates is None:
        candidates = [p['id'] for p in play['players'] if p['id'] != sh['player']]
    best0, verdicts, nwin = choose(play, keys, t_ring, candidates, h_max, events)
    rep['catch_window_samples'] = nwin
    # pass 2: every plausible candidate (a pass-1 catch, or short by < 0.35 s) gets his REAL body catch-point offset
    # measured (chain_state.mts with a trial reb event), and his earliest feasible catch is re-picked with it
    win_all0 = catch_window(keys, t_ring, events)
    best = None
    for q in candidates:
        v = verdicts[q]
        if v['catch_t'] is None and v.get('lead_needed_s', 9) > 0.35:
            continue
        tq = v['catch_t'] if v['catch_t'] is not None else win_all0[-1]['t']
        off = measure_offset(play, q, keys, t_ring, tq, win_all0, si)
        nb, vq, _ = choose(play, keys, t_ring, [q], h_max, events, offset=off)
        v['body_offset'] = [round(c, 3) for c in off]
        v['with_offset'] = vq[q]
        if nb is None:   # explosive first step: the qc2-safe profile (a0 = brake = 10 m/s^2, still ~30 % under qc2 ERROR)
            nb, vq, _ = choose(play, keys, t_ring, [q], h_max, events, offset=off, L=fz.QC_SAFE)
            v['with_offset_qc_safe'] = vq[q]
        if nb is not None and (best is None or nb['t'] < best['t'] - 1e-9 or (abs(nb['t'] - best['t']) < 1e-9 and nb['move'] < best['move'])):
            best = nb
    rep['candidates'] = verdicts
    if best is None:
        raise SystemExit('REFUSED: nobody can reach a catch window ' + json.dumps(verdicts))
    pid, tc = best['player'], best['t']
    team = {p['id']: p['team'] for p in play['players']}
    log(f"rebounder {pid} ({'offensive' if team[pid] == team[sh['player']] else 'defensive'}) catches at {tc:.3f} s, "
        f"z {best['B'][2]:.2f} m, move {best['move']:.2f} m from {best['t_start']:.2f} s")
    # body check: the ball must not go through anybody before the catch
    trk = {p['id']: fz.EngineTrack(play['tracks'][p['id']]) for p in play['players']}
    n_c = best['i']
    path = [[round(k[0], 5), round(k[1], 5), round(k[2], 5), round(k[3], 5)] for k in keys[:n_c + 1]]
    S, H = list(best['S']), best['H']
    wp0 = play['tracks'][pid]
    t_end = play['duration']
    reb = {'type': 'reb', 'player': pid, 't0': t_ring, 't1': round(tc, 5), 'H': round(H, 3)}
    hold = {'type': 'hold', 'player': pid, 'from': round(tc, 5), 'to': hold_to if hold_to is not None else t_end}
    play['ball'] += [reb, hold]
    LIMITS_USED.clear()
    win_all = catch_window(keys, t_ring, events)
    kidx = {round(w['t'], 5): w for w in win_all}

    def setup(tc_, S_, H_, arrive):
        """track: move to S_ arriving at `arrive` (then still), reb t1 = tc_, path to that key; -> body catch point P1"""
        play['tracks'][pid] = rewrite_track(wp0, best['t_start'], best['p0'], S_, arrive + TAKEOFF, t_end, pid)
        w = kidx[round(tc_, 5)]
        reb['t1'] = hold['from'] = round(tc_, 5)
        reb['H'] = round(H_, 3)
        reb['path'] = [[round(k[0], 5), round(k[1], 5), round(k[2], 5), round(k[3], 5)] for k in keys[:w['i'] + 1]]
        reb.pop('to', None)
        P1_ = node('chain_state.mts', play)[0]['P1']
        return P1_, [P1_[j] - reb['path'][-1][j + 1] for j in range(3)]

    try:
        P1, res = setup(tc, S, H, tc - TAKEOFF)
    except RuntimeError as ex:
        raise SystemExit(f'REFUSED: {ex}')
    arrive = tc - TAKEOFF
    log(f'  offset pick: t1 {tc:.3f} spot ({S[0]:.3f},{S[1]:.3f}) H {H:.3f} -> residual {math.hypot(*res) * 100:.1f} cm {[round(c, 3) for c in res]}')
    # (c) RETIME: the player is set at `arrive`; the catch may come later (he waits, then jumps): pick the window key
    # whose ball passes closest to his hands (xy), H from the height (linear model calibrated on the last solve)
    zc, Hc = P1[2], H
    cands = [w for w in win_all if tc - 1e-9 <= w['t'] <= tc + 0.15]
    best_x = (math.hypot(res[0], res[1]), tc, H)
    for w in cands[1:]:
        Hw = Hc + (w['B'][2] - zc) / H_GAIN
        if not (H_MIN <= Hw <= h_max):
            continue
        P1w, rw = setup(w['t'], S, Hw, arrive)
        if math.hypot(rw[0], rw[1]) < best_x[0] - 1e-4:
            best_x = (math.hypot(rw[0], rw[1]), w['t'], Hw)
    tc, H = best_x[1], best_x[2]
    # (d) jump height: solve z exactly (2-4 node solves)
    for it in range(iters):
        P1, res = setup(tc, S, H, arrive)
        log(f'  solve {it}: t1 {tc:.3f} H {H:.3f} -> residual {math.hypot(*res) * 100:.1f} cm {[round(c, 3) for c in res]}')
        if abs(res[2]) < 0.005:
            break
        H = H - res[2] / H_GAIN
        if not (H_MIN - 0.05 <= H <= h_max + 0.05):
            raise SystemExit(f'REFUSED: the catch needs H {H:.2f} m')
    path = reb['path']
    if math.hypot(*res) > MAX_RESIDUAL:
        raise SystemExit(f'REFUSED: the hands miss the ball by {math.hypot(*res) * 100:.1f} cm (> {MAX_RESIDUAL * 100:.0f} cm)')
    path, r = blend_tail(path, P1)
    reb['path'] = path
    reb['to'] = [round(c, 5) for c in P1]
    for p in play['players']:
        if p['id'] == pid:
            continue
        for k in path:
            if k[3] < BODY_Z:
                q = trk[p['id']].pos(t_ring + k[0])
                if math.hypot(k[1] - q[0], k[2] - q[1]) < BODY_R:
                    raise SystemExit(f"REFUSED: the ball goes through {p['id']} at {t_ring + k[0]:.2f} s before the catch")
    near = min((math.hypot(k[1] - trk[p['id']].pos(t_ring + k[0])[0], k[2] - trk[p['id']].pos(t_ring + k[0])[1]), p['id'])
               for p in play['players'] if p['id'] != pid for k in path if k[3] < 2.3)  if any(k[3] < 2.3 for k in path) else (None, None)
    rep.update({'rebounder': pid, 'kind': 'offensive' if team[pid] == team[sh['player']] else 'defensive',
                'possession': f"{team[sh['player']]} -> {team[pid]}", 'catch_t': round(tc, 4), 'catch_point': reb['to'],
                'H': reb['H'], 'spot': [round(c, 3) for c in S], 'move_from': best['p0'], 'move_start': best['t_start'],
                'final_residual_cm': round(math.hypot(*r) * 100, 2), 'move_limits': LIMITS_USED.get(pid, 'LIMITS'), 'path_keys': len(path),
                'closest_other_player_ball_below_2_3m': [round(near[0], 3), near[1]] if near[0] is not None else None})
    return play, rep


def finalize(play, tol=0.03):
    """after a generator adds events after the catch (pass, face actions): re-read the V3.3 catch point and blend the
    (few mm) residual into the path tail again, so the last key / `to` stay exactly the hands. -> residual (m)"""
    i, reb = next((i, e) for i, e in enumerate(play['ball']) if e['type'] == 'reb' and e.get('path'))
    P1 = node('chain_state.mts', play)[0]['P1']
    reb['path'], r = blend_tail(reb['path'], P1)
    reb['to'] = [round(c, 5) for c in P1]
    if math.hypot(*r) > tol:
        raise SystemExit(f'REFUSED: events after the catch moved the catch point by {math.hypot(*r) * 100:.1f} cm')
    return math.hypot(*r)


def extend(play, dur):
    """lengthen a play: every track stands at its last spot until dur (generators add the real moves)."""
    play = copy.deepcopy(play)
    for k, wp in play['tracks'].items():
        if wp[-1][0] < dur:
            wp.append([dur, wp[-1][1], wp[-1][2]])
    for acts in (play.get('actions') or {}).values():
        for a in acts:
            if abs(a.get('to', -1) - play['duration']) < 1e-6:
                a['to'] = dur
    play['duration'] = dur
    if 'end' in play.get('marks', {}):
        play['marks']['end'] = dur
    return play


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True)
    ap.add_argument('--new-id', required=True)
    ap.add_argument('--hit', type=float); ap.add_argument('--hit-lat', type=float)
    ap.add_argument('--candidates')
    ap.add_argument('--extend', type=float, help='lengthen the play to this duration first (s)')
    ap.add_argument('--h-max', type=float, default=0.75)
    ap.add_argument('--report'); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    src = a.play if a.play.endswith('.json') else os.path.join(PLAYS, a.play + '.json')
    dst = os.path.join(PLAYS, a.new_id + '.json')
    if os.path.exists(dst) and not a.dry:
        raise SystemExit(f'{dst} exists: new ids only')
    play = json.load(open(src))
    if a.extend:
        play = extend(play, a.extend)
    out, rep = chain(play, hit=a.hit, hit_lat=a.hit_lat, candidates=a.candidates.split(',') if a.candidates else None, h_max=a.h_max)
    out['id'] = a.new_id
    print(json.dumps(rep, indent=1))
    if a.report:
        json.dump(rep, open(a.report, 'w'), indent=1)
    if not a.dry:
        json.dump(out, open(dst, 'w'), indent=1)
        print('wrote', os.path.relpath(dst, ROOT))
    return 0


if __name__ == '__main__':
    sys.exit(main())
