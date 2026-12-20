#!/usr/bin/env python3
"""E2A INNOVATION LAB - ball: FIBA travelling rules for a held ball (2026-12-20).

FIBA Official Basketball Rules 2018+ (art. 25 Travelling; 2018 text kept in 2020/2022/2024 editions), as applied here:
  25.2.1  STANDING catch (both feet on the floor): either foot may be the PIVOT foot; once one foot lifts the other is
          the pivot. To START A DRIBBLE the ball must leave the hand(s) before the pivot foot is lifted. Passing/shooting:
          the pivot foot may be lifted, but must not return to the floor before the ball is released.
  25.2.2  GATHER while PROGRESSING (moving catch, or the pick-up that ends a dribble): the foot (or feet) on the floor at
          the gather is the "0-step" and does not count; the player may then take TWO steps to stop, pass or shoot.
          A player who starts a dribble after a moving gather must release the ball before the SECOND step.
          After a one-foot landing on step 1, that foot is the pivot; a player may not touch the floor consecutively with
          the same foot after the gather.
  Travelling = moving the pivot foot / a third step / lifting the pivot foot before the dribble starts / sliding etc.

TWO EVIDENCE MODES (always reported in `basis`):
  'feet'       real foot plants from the V3.3 solved bodies (tools/lab/ball/dump_feet33.mts --compile, the same
               athleteV33 path the v33 renderer draws). Step = a foot that goes unplanted->planted >= 0.15 m from where
               it lifted; two feet landing within 2 frames = one step. PROVABLE relative to the rendered feet (not to a
               real athlete: the solver itself is an approximation).
  'bound'      centre-of-mass only (the engine dump has NO feet). A conservative anatomical bound: one step cannot move
               the body centre more than MAX_STEP (1.7 m), the 0-step stride contributes <= ZERO_STEP_LEN (0.6 m), and a
               pivoting player's centre stays within PIVOT_R (1.0 m) of the spot where he caught. Exceeding it means the
               rule MUST have been broken (given those assumptions): reported FAIL with basis 'bound'.
  'heuristic'  step-rhythm model: after a moving gather every STEP_T = 0.32 s spent moving (speed >= V_STILL) on the
               ground is one step (gather/layup steps and running steps last ~0.30-0.35 s); shots/layups: the last
               AIR_SHOT = 0.30 s before the release is the jump, not a step.
               steps_est >= 2.5 (rounds to 3) -> TRAVEL (heuristic); 2.2..2.5 -> WARN. Never call it proof.
"""
import math

V_STILL = 0.5          # m/s: below this the player is standing (pivot rules)
MAX_STEP = 1.7         # m: longest centre displacement for one step (bound mode)
ZERO_STEP_LEN = 0.6    # m: centre travel during the 0-step after the gather
PIVOT_R = 1.0          # m: centre distance from the catch spot that a pivot cannot exceed (bound)
PIVOT_WARN = 0.6       # m: centre distance from the spot that suggests the pivot foot left (heuristic)
AIR_SHOT = 0.30        # s: jump before a shot/layup release (not a step)
STEP_MIN = 0.15        # m: a foot landing at least this far from its lift spot is a step (feet mode)
STEP_CLEAR = 0.25      # m: below this a pivot-foot relocation is reported WARN ('shuffle'), not FAIL (solver noise band)
RUN_V, RUN_S = 1.3, 0.30


STEP_T = 0.32          # s per step after a moving gather (heuristic)


def _speed(f, pid):
    p = f['P'][pid]
    return math.hypot(p[2], p[3])


def _seg(frames, t0, t1):
    return [f for f in frames if t0 - 1e-6 <= f['t'] <= t1 + 1e-6]


def gather_speed(frames, pid, tg):
    s = [_speed(f, pid) for f in _seg(frames, tg - 0.1, tg)]
    return sum(s) / len(s) if s else 0.0


def analyse(frames, pid, tg, t_end, end_kind, gather_kind, feet=None):
    """One held segment of `pid` from the gather/catch tg to t_end (release, dribble start or end of clip).
    end_kind: pass | shot | layup | dribble | end. gather_kind: catch | pickup | rebound | start | recovery.
    feet: optional {t: [[gx,gy,planted,support],[...]]} for this player (feet mode). Returns a result dict."""
    v0 = gather_speed(frames, pid, tg)
    moving = v0 >= V_STILL
    ground_end = t_end - (AIR_SHOT if end_kind in ('shot', 'layup') else 0.0)
    seg = _seg(frames, tg, max(tg, ground_end))
    res = {'player': pid, 't_gather': round(tg, 3), 't_end': round(t_end, 3), 'gather': gather_kind, 'end': end_kind,
           'mode': 'moving' if moving else 'standing', 'v_gather': round(v0, 2), 'verdict': 'LEGAL', 'basis': 'heuristic',
           'reasons': []}
    x0, y0 = (_seg(frames, tg, tg) or frames[:1])[0]['P'][pid][:2]
    if abs(x0) > 7.5 or y0 < 0 or y0 > 28.0:
        res.update(verdict='N/A', basis='rule', mode='throw-in')
        res['reasons'].append('holder out of bounds: throw-in (art. 17), travelling rules do not apply')
        return res
    if feet:
        fr = _feet_mode(feet, tg, t_end, moving, end_kind)
        if fr is not None:
            res.update(fr)
            return res
    if not seg:
        return res
    fps_dt = (seg[1]['t'] - seg[0]['t']) if len(seg) > 1 else 1 / 60
    spot = seg[0]['P'][pid][:2]

    def fail(basis, why):
        res['verdict'], res['basis'] = 'TRAVEL', basis
        res['reasons'].append(why)

    def warn(why):
        if res['verdict'] == 'LEGAL':
            res['verdict'] = 'WARN'
        res['reasons'].append(why)

    if moving:
        # progressing: count steps until the player stops (speed < V_STILL for >= 0.15 s) or the ground phase ends
        steps, path, still, t_stop = 0.0, 0.0, 0.0, None
        prev = seg[0]
        for f in seg[1:]:
            sp = _speed(f, pid)
            still = still + fps_dt if sp < V_STILL else 0.0
            if still >= 0.15:
                t_stop = f['t'] - still
                break
            steps += fps_dt / STEP_T
            path += math.dist(f['P'][pid][:2], prev['P'][pid][:2])
            prev = f
        lower = max(0, math.ceil((path - ZERO_STEP_LEN) / MAX_STEP - 1e-9))
        res.update(steps_est=round(steps, 2), steps_lower=lower, path_m=round(path, 2),
                   t_stop=None if t_stop is None else round(t_stop, 3))
        if end_kind == 'dribble' and steps >= 2.0:
            fail('heuristic', f'dribble started after the second step (~{steps:.1f} steps since the gather; 25.2.2)')
        if lower > 2:
            fail('bound', f'{path:.2f} m covered after the gather needs >= {lower} steps (max 2 + 0-step; 25.2.2)')
        elif steps >= 2.5:
            fail('heuristic', f'~{steps:.1f} steps after the gather (step-rhythm model; legal 0-step + 2)')
        elif steps >= 2.2:
            warn(f'~{steps:.1f} steps after the gather: borderline (step-rhythm model)')
        if t_stop is not None:      # stopped: from here on it is a pivot around the stop spot
            spot = next(f for f in seg if f['t'] >= t_stop - 1e-6)['P'][pid][:2]
            seg = [f for f in seg if f['t'] >= t_stop]
        else:
            return res
    # standing (or after a stop): pivot ring around the spot
    far = max((math.dist(f['P'][pid][:2], spot) for f in seg), default=0.0)
    run, worst = 0.0, 0.0
    for f in seg:
        run = run + fps_dt if _speed(f, pid) > RUN_V else 0.0
        worst = max(worst, run)
    res['pivot_max_m'] = round(far, 2)
    if end_kind == 'dribble':
        d_start = math.dist(_seg(frames, t_end, t_end)[0]['P'][pid][:2], spot) if _seg(frames, t_end, t_end) else far
        if d_start > PIVOT_R:
            fail('bound', f'dribble starts {d_start:.2f} m from the pivot spot: the pivot foot lifted first (25.2.1)')
        elif d_start > PIVOT_WARN:
            fail('heuristic', f'dribble starts {d_start:.2f} m from the pivot spot: pivot foot very likely lifted first')
    if far > PIVOT_R:
        fail('bound', f'centre {far:.2f} m from the pivot spot (> {PIVOT_R} m): the pivot foot moved (25.2.1)')
    elif worst > RUN_S:
        fail('heuristic', f'runs {worst:.2f} s at > {RUN_V} m/s while holding after the stop/catch')
    elif far > PIVOT_WARN:
        warn(f'centre {far:.2f} m from the pivot spot: check the pivot foot visually')
    return res


def _feet_mode(feet, tg, t_end, moving, end_kind):
    """feet: sorted list of (t, [[gx,gy,planted,support],[...]]) for the player. None if no usable foot data."""
    rows = [(t, q) for t, q in feet if tg - 1e-6 <= t <= t_end + 1e-6 and len(q) == 2]
    if len(rows) < 2:
        return None
    out = {'basis': 'feet', 'verdict': 'LEGAL', 'reasons': []}
    planted = [bool(rows[0][1][i][2]) for i in (0, 1)]
    planted0 = list(planted)
    lift = [None if planted[i] else 'air' for i in (0, 1)]
    landings, last_land_t, pivot = [], None, None
    lifted_first = None
    for t, q in rows[1:]:
        now = [bool(q[i][2]) for i in (0, 1)]
        for i in (0, 1):
            if planted[i] and not now[i]:
                lift[i] = q[i][:2]
                if lifted_first is None:
                    lifted_first = (i, t)
            if not planted[i] and now[i]:
                dd = None if lift[i] in ('air', None) else math.dist(q[i][:2], lift[i])
                if dd is None or dd >= STEP_MIN:
                    if last_land_t is not None and t - last_land_t <= 2.5 / 30 and landings and landings[-1]['foot'] != i:
                        landings[-1]['foot'] = 'both'
                    else:
                        landings.append({'t': round(t, 3), 'foot': i, 'd': None if dd is None else round(dd, 2)})
                        last_land_t = t
                lift[i] = None
        planted = now
    out['landings'] = landings
    if moving:
        steps = len(landings)
        out['steps_feet'] = steps
        if end_kind == 'dribble' and steps >= 2:
            out.update(verdict='TRAVEL'); out['reasons'].append(f'dribble started after the 2nd step ({steps} landings; 25.2.2)')
        if steps > 2:
            first = landings[0]['foot']
            third = landings[2]
            if first == 'both' or third['foot'] == first or third['foot'] == 'both':
                small = third['d'] is not None and third['d'] < STEP_CLEAR
                out.update(verdict='WARN' if small and out['verdict'] == 'LEGAL' else ('TRAVEL' if not small else out['verdict']))
                out['reasons'].append(f'{steps} steps after the gather (feet), 3rd at {third["t"]} s by the pivot foot, '
                                      f'{third["d"]} m (25.2.2){" - small shuffle, check visually" if small else ""}')
            # 3rd landing by the free foot after a 1-2 stop = a legal pivot
    else:
        # standing catch: the first foot to lift is the free foot, the other one is the pivot.
        # playfix (2026-12-20): that holds only if BOTH feet are on the floor at the catch. With ONE foot planted and the
        # other in the air (horns-rp-b-stay O5: the solver never plants foot 1 during the hold), the planted foot is
        # the only possible pivot; the old rule called the airborne foot the pivot and missed the planted foot lifting
        # and relanding 0.32 m away before the release (25.2.1).
        if planted0.count(True) == 1:
            pv = planted0.index(True)
            lifted_first = lifted_first or (1 - pv, rows[0][0])
        elif lifted_first is not None:
            pv = 1 - lifted_first[0]
        if lifted_first is not None:
            # a foot that was in the air at the catch completes the landing (d None): not a pivot move
            moves = [l for l in landings if l['foot'] in (pv, 'both') and l['d'] is not None]
            pl_t = next((t for t, q in rows if not q[pv][2]), None)
            big = [l for l in moves if l['d'] >= STEP_CLEAR]
            if big:
                out.update(verdict='TRAVEL')
                out['reasons'].append(f'pivot foot {pv} relanded {big[0]["d"]} m away at {big[0]["t"]} s (25.2.1)')
            elif moves:
                if out['verdict'] == 'LEGAL':
                    out['verdict'] = 'WARN'
                out['reasons'].append(f'pivot foot {pv} shuffles {moves[0]["d"]} m at {moves[0]["t"]} s (< {STEP_CLEAR} m: check visually)')
            if end_kind == 'dribble' and pl_t is not None and pl_t < t_end - 1e-6:
                out.update(verdict='TRAVEL'); out['reasons'].append(f'pivot foot lifted at {pl_t:.2f} s before the dribble started (25.2.1)')
    return out


def feet_index(feet_json, pid):
    """feet dump (dump_feet33.mts) -> sorted [(t, feet)] for one player, or None."""
    if not feet_json:
        return None
    rows = [(f['t'], f['feet'].get(pid) or []) for f in feet_json['frames']]
    return rows if any(len(q) == 2 for _, q in rows) else None
