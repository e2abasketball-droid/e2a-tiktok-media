#!/usr/bin/env python3
"""E2A INNOVATION LAB - ball STATE MACHINE + legality validator (2026-12-20, Project 02 Advanced Ball Physics).

Input: a play (template/tactical/plays/*.json) + the engine dump of what the renderer draws
(template/scripts/dump-play-frames.mts: frames[t, P{id:[x,y,vx,vy,heading,facing]}, B[x,y,z], h, fl]).
Optional: --feet <file> from tools/lab/ball/dump_feet33.mts (V3.3 solved feet -> FIBA steps from real foot plants).

Per frame it assigns ONE state and ONE owner (ideas ported from learn/tools/ball_state_audit33.mts, e0967w branch:
one owner per frame, FLOOR/FLOAT/PALM/LOOSE/CATCH families):
  HELD, CATCH (first 0.20 s after a pass/rebound arrives), DRIBBLE (phase down/up, floor contact, hand side L/R),
  PASS_RELEASE (first 0.10 s of a pass), PASS_FLIGHT, SHOT_RELEASE, SHOT_FLIGHT, REBOUND (ball off the ring into a
  rebounder, play event 'reb'), LOOSE (nobody owns it, no flight, not after a make), SCORED (after a made basket).
Then it walks the timeline as a possession state machine and emits legality errors:
  DOUBLE_DRIBBLE        DRIBBLE after the same player ended a dribble (HELD) in the same possession (FIBA art. 24.1.3)
  TRAVEL                held-ball segments checked with tools/lab/ball/fiba_travel.py (gather / 0-step / 2 steps / pivot)
  TELEPORT              owner changes without PASS / REBOUND / STEAL (intercepted pass) / loose-ball recovery near the ball
  WRONG_RECEIVER        after a pass the ball is owned by someone other than the pass target
  CATCH_MISS            the ball's last flight frame is > 0.75 m from the receiver (ownership snapped)
  FLOATING_BALL         HELD/CATCH/DRIBBLE frame with the ball > 0.95 m from the owner's centre
  DRIBBLE_NO_FLOOR      a dribble with no floor contact for > 0.75 s while moving > 1 m/s, or > 1.6 s at all
  PASS_THROUGH_DEFENDER a pass in flight (< 2.3 m high) whose floor projection passes < 0.35 m from an opponent centre
  RECOVERY_FAR          a LOOSE ball picked up by a player > 1.0 m from it
  PHANTOM_SCORE         SCORED although the ball did not reach the ring (xy > 0.35 m or z outside 2.6..3.5 m at t1)
  RELEASE_BY_NON_OWNER  a pass/shot starts from a player who did not own the ball just before
Each error carries level (FAIL/WARN) and basis: 'provable' (exact from the dump/events), 'bound' (conservative
anatomical bound), 'heuristic' (model), 'feet' (solved V3.3 feet). Flags only, never edits; not proof of natural motion.

  python3 -I tools/lab/ball/ball_state.py --play P.json --dump D.json --out timeline.json [--feet F.json] [--md r.md]
"""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fiba_travel as ft  # noqa: E402

HOOP = (0.0, 1.575, 3.05)
L = dict(release=0.10, catch=0.20, floor_z=0.25, holder=0.95, arrive=0.75, lane=0.35, lane_z=2.3, recover=1.0,
         drib_gap_move=0.75, drib_gap=1.6, score_xy=0.35)
STATES = ['HELD', 'CATCH', 'DRIBBLE', 'PASS_RELEASE', 'PASS_FLIGHT', 'SHOT_RELEASE', 'SHOT_FLIGHT', 'REBOUND', 'LOOSE',
          'SCORED']
POSSESSED = ('HELD', 'CATCH', 'DRIBBLE')


def classify(play, dump):
    """-> list of frame dicts {t, s, o, ...}."""
    F = dump['frames']
    ev = play['ball']
    holds = [e for e in ev if e['type'] == 'hold']
    flights = [e for e in ev if e['type'] in ('pass', 'shot', 'layup', 'reb')]
    makes = [e for e in ev if e['type'] in ('shot', 'layup') and e.get('make')]
    arrivals = [(e['t1'], e['to'] if e['type'] == 'pass' else e['player']) for e in ev if e['type'] in ('pass', 'reb')]
    out = []
    for i, f in enumerate(F):
        t, B, h, fl = f['t'], f['B'], f['h'], f['fl']
        r = {'t': t, 'o': h}
        if fl:
            e = next((q for q in flights if q['t0'] - 1e-6 <= t <= q['t1'] + 1e-6
                      and (q['type'] == fl or (fl == 'shot' and q['type'] == 'reb'))), None)
            if e is None:
                e = next((q for q in flights if q['t0'] - 1e-6 <= t <= q['t1'] + 1e-6), None)
            r['o'] = None
            if e is not None and e['type'] == 'reb':
                r['s'] = 'REBOUND'
            elif fl == 'pass':
                r['s'] = 'PASS_RELEASE' if e is not None and t - e['t0'] < L['release'] else 'PASS_FLIGHT'
            else:
                r['s'] = 'SHOT_RELEASE' if e is not None and t - e['t0'] < L['release'] else 'SHOT_FLIGHT'
            if e is not None:
                r['ev'] = ev.index(e)
        elif h:
            e = next((q for q in holds if q['player'] == h and q['from'] - 1e-6 <= t <= q['to'] + 1e-6), None)
            drib = bool(e and e.get('dribble'))
            if drib:
                z0 = F[i - 1]['B'][2] if i else B[2]
                p = f['P'][h]
                hd = p[4]
                side = math.cos(hd) * (B[1] - p[1]) - math.sin(hd) * (B[0] - p[0])   # > 0 = ball on the LEFT
                r.update(s='DRIBBLE', ph='down' if B[2] < z0 else 'up', floor=int(B[2] < L['floor_z']),
                         hand='L' if side > 0 else 'R')
            else:
                last = max((a for a in arrivals if a[1] == h and a[0] <= t + 1e-6), default=None, key=lambda a: a[0])
                r['s'] = 'CATCH' if last is not None and t - last[0] < L['catch'] else 'HELD'
            if e is None:
                r['no_event'] = True
        else:
            made = next((m for m in makes if t >= m['t1'] - 1e-6), None)
            r['s'] = 'SCORED' if made is not None else 'LOOSE'
        out.append(r)
    return out


def segments(frames):
    seg = []
    for r in frames:
        if seg and seg[-1]['state'] == r['s'] and seg[-1]['owner'] == r['o']:
            seg[-1]['t1'] = r['t']
        else:
            seg.append({'state': r['s'], 'owner': r['o'], 't0': r['t'], 't1': r['t']})
    return seg


def validate(play, dump, frames, feet=None):
    F, fps = dump['frames'], dump['fps']
    ev = play['ball']
    team = {p['id']: p.get('team', p['id'][0]) for p in play['players']}
    errs = []

    def err(code, t, who, info, level='FAIL', basis='provable', t1=None):
        e = {'code': code, 't': round(t, 3), 'who': who, 'level': level, 'basis': basis, 'info': info}
        if t1 is not None:
            e['t1'] = round(t1, 3)
        errs.append(e)

    # ---- frame-level: floating ball, owner/event mismatch
    run = None
    for r, f in zip(frames, F):
        if r['s'] in POSSESSED:
            d = math.dist(f['B'][:2], f['P'][r['o']][:2])
            if d > L['holder']:
                if run is None:
                    run = [r['t'], r['t'], r['o'], d]
                else:
                    run[1], run[3] = r['t'], max(run[3], d)
                continue
        if run:
            err('FLOATING_BALL', run[0], run[2], f'ball up to {run[3]:.2f} m from the owner', t1=run[1]); run = None
    if run:
        err('FLOATING_BALL', run[0], run[2], f'ball up to {run[3]:.2f} m from the owner', t1=run[1])

    # ---- possession state machine over owner changes
    poss = None          # {'player', 'dribbled', 'ended', 't'}
    last_owner, via, i_prev = None, 'start', None
    for i, r in enumerate(frames):
        s, o = r['s'], r['o']
        if s in ('PASS_RELEASE', 'SHOT_RELEASE') and (i == 0 or frames[i - 1]['s'] not in ('PASS_RELEASE', 'SHOT_RELEASE')):
            e = ev[r['ev']] if 'ev' in r else None
            rel = e.get('from', e.get('player')) if e else None
            prev_o = frames[i - 1]['o'] if i else None
            if e is not None and prev_o is not None and rel != prev_o:
                err('RELEASE_BY_NON_OWNER', r['t'], rel, f'{e["type"]} by {rel} but the ball was owned by {prev_o}')
            if e is not None and e['type'] == 'pass':
                via = ('pass', e)
            elif e is not None:
                via = ('shot', e)
            poss = None
        elif s == 'REBOUND' and 'ev' in r:
            via = ('reb', ev[r['ev']])
            poss = None
        elif s == 'LOOSE' and (i == 0 or frames[i - 1]['s'] != 'LOOSE'):
            if via[0] != 'shot':
                via = ('loose', None)
            else:
                via = ('loose_after_shot', via[1])
            poss = None
        if o is None:
            continue
        if o != last_owner or poss is None:
            # a NEW owner appears: justify it
            if last_owner is not None and frames[i - 1]['o'] == last_owner and o != last_owner:
                err('TELEPORT', r['t'], o, f'ball jumps from {last_owner} to {o} without a pass/rebound/steal')
            elif via and via[0] == 'pass':
                e = via[1]
                if o != e['to']:
                    err('WRONG_RECEIVER', r['t'], o, f'pass {e["from"]}->{e["to"]} ends owned by {o}')
                elif team.get(o) != team.get(e['from']) and not e.get('intercept'):
                    err('PASS_TO_OPPONENT', r['t'], o, f'pass {e["from"]}->{o} lands with an opponent (no intercept flag)',
                        level='WARN')
            elif via and via[0] == 'reb':
                if o != via[1]['player']:
                    err('WRONG_RECEIVER', r['t'], o, f'rebound for {via[1]["player"]} owned by {o}')
            elif via and via[0] in ('loose', 'loose_after_shot', 'shot'):
                fb = F[i - 1]['B'] if i else F[i]['B']      # where the free ball WAS, before the owner snapped to it
                d = math.dist(fb[:2], F[i]['P'][o][:2])
                if d > L['recover'] or fb[2] > 3.2:
                    err('RECOVERY_FAR' if via[0] != 'shot' else 'TELEPORT', r['t'], o,
                        f'{o} gains the ball {d:.2f} m from it (z {fb[2]:.2f})')
            poss = {'player': o, 'dribbled': False, 'ended': None}
            last_owner = o
            via = None
        # dribble legality inside the possession
        if s == 'DRIBBLE':
            if poss['ended'] is not None and (i == 0 or frames[i - 1]['s'] != 'DRIBBLE'):
                err('DOUBLE_DRIBBLE', r['t'], o, f'{o} dribbles again after ending his dribble at {poss["ended"]:.2f} s '
                    '(FIBA 24.1.3)')
            poss['dribbled'] = True
        elif s in ('HELD', 'CATCH') and poss['dribbled'] and poss['ended'] is None:
            poss['ended'] = r['t']

    # ---- dribble floor contact
    segs = segments(frames)
    for sg in segs:
        if sg['state'] != 'DRIBBLE':
            continue
        fr = [(r, f) for r, f in zip(frames, F) if sg['t0'] <= r['t'] <= sg['t1']]
        last, worst, worst_mv = fr[0][0]['t'], 0.0, 0.0
        for r, f in fr:
            if r.get('floor'):
                last = r['t']
            gap = r['t'] - last
            worst = max(worst, gap)
            if math.hypot(*f['P'][sg['owner']][2:4]) > 1.0:
                worst_mv = max(worst_mv, gap)
        if worst > L['drib_gap'] or worst_mv > L['drib_gap_move']:
            err('DRIBBLE_NO_FLOOR', sg['t0'], sg['owner'], f'longest time without a floor contact {worst:.2f} s '
                f'({worst_mv:.2f} s while moving)', t1=sg['t1'])
        sg['hand_changes'] = sum(1 for (a, _), (b, _) in zip(fr, fr[1:]) if a.get('hand') != b.get('hand'))

    # ---- passes: lane, arrival
    for k, e in enumerate(ev):
        if e['type'] != 'pass':
            continue
        fl = [(r, f) for r, f in zip(frames, F) if r.get('ev') == k]
        if not fl:
            continue
        if e.get('style') != 'handoff':
            opp = [p for p in team if team[p] != team.get(e['from']) and p != e['to']]
            hit = None
            for r, f in fl:
                if not (e['t0'] + 0.05 <= r['t'] <= e['t1'] - 0.05) or f['B'][2] > L['lane_z']:
                    continue
                for p in opp:
                    d = math.dist(f['B'][:2], f['P'][p][:2])
                    if d < L['lane'] and (hit is None or d < hit[2]):
                        hit = (r['t'], p, d)
            if hit:
                err('PASS_THROUGH_DEFENDER', hit[0], hit[1], f'pass {e["from"]}->{e["to"]} flies {hit[2]:.2f} m from '
                    f'{hit[1]} without a deflection/steal')
        f1 = fl[-1][1]
        d = math.dist(f1['B'][:2], f1['P'][e['to']][:2])
        if d > L['arrive']:
            err('CATCH_MISS', e['t1'], e['to'], f'ball arrives {d:.2f} m from {e["to"]} (ownership snapped)')

    # ---- scoring geometry
    for e in ev:
        if e['type'] in ('shot', 'layup') and e.get('make'):
            f = F[max(0, min(len(F) - 1, int(round(e['t1'] * fps))))]
            dxy = math.dist(f['B'][:2], HOOP[:2])
            if dxy > L['score_xy'] or not 2.6 <= f['B'][2] <= 3.5:
                err('PHANTOM_SCORE', e['t1'], e['player'], f'made {e["type"]} but the ball is {dxy:.2f} m from the ring '
                    f'at z {f["B"][2]:.2f}')

    # ---- travel on held segments (FIBA art. 25)
    travel = []
    i = 0
    while i < len(segs):
        sg = segs[i]
        if sg['state'] not in ('HELD', 'CATCH'):
            i += 1
            continue
        j = i
        while j + 1 < len(segs) and segs[j + 1]['state'] in ('HELD', 'CATCH') and segs[j + 1]['owner'] == sg['owner']:
            j += 1
        prev = segs[i - 1] if i else None
        nxt = segs[j + 1] if j + 1 < len(segs) else None
        gk = ('start' if prev is None else 'pickup' if prev['state'] == 'DRIBBLE' and prev['owner'] == sg['owner']
              else 'catch' if prev['state'].startswith('PASS') else 'rebound' if prev['state'] == 'REBOUND' else 'recovery')
        t_end = segs[j]['t1']
        if nxt is None:
            ek = 'end'
        elif nxt['state'] == 'DRIBBLE':
            ek = 'dribble'; t_end = nxt['t0']
        elif nxt['state'] == 'PASS_RELEASE':
            ek = 'pass'; t_end = nxt['t0']
        elif nxt['state'] == 'SHOT_RELEASE':
            k = next((r.get('ev') for r in frames if r['t'] >= nxt['t0'] - 1e-6 and 'ev' in r), None)
            ek = ev[k]['type'] if k is not None else 'shot'; t_end = nxt['t0']
        else:
            ek = 'end'
        res = ft.analyse(F, sg['owner'], sg['t0'], t_end, ek, gk, ft.feet_index(feet, sg['owner']))
        travel.append(res)
        if res['verdict'] == 'TRAVEL':
            err('TRAVEL', res['t_gather'], sg['owner'], '; '.join(res['reasons']), basis=res['basis'], t1=res['t_end'])
        elif res['verdict'] == 'WARN':
            err('TRAVEL', res['t_gather'], sg['owner'], '; '.join(res['reasons']), level='WARN', basis=res['basis'],
                t1=res['t_end'])
        i = j + 1
    return sorted(errs, key=lambda e: e['t']), travel, segs


def run(play, dump, feet=None):
    frames = classify(play, dump)
    errs, travel, segs = validate(play, dump, frames, feet)
    counts = {s: sum(1 for r in frames if r['s'] == s) for s in STATES}
    return {'schema': 'e2a.lab.ball_state/v1', 'play': play.get('id'), 'fps': dump['fps'],
            'feet': bool(feet), 'state_frames': counts,
            'fail': sorted({e['code'] for e in errs if e['level'] == 'FAIL'}),
            'warn': sorted({e['code'] for e in errs if e['level'] == 'WARN'}),
            'errors': errs, 'travel_segments': travel, 'segments': segs, 'frames': frames}


def to_md(res):
    md = [f"# E2A Lab ball state machine - {res['play']}", '',
          f"FAIL: {', '.join(res['fail']) or 'none'} | WARN: {', '.join(res['warn']) or 'none'} | feet data: "
          f"{'V3.3 solved feet' if res['feet'] else 'no (centre-of-mass heuristics)'}", '',
          '## Segments', '', '| t0 | t1 | state | owner |', '|---|---|---|---|']
    md += [f"| {s['t0']:.2f} | {s['t1']:.2f} | {s['state']} | {s['owner'] or '-'} |" for s in res['segments']]
    md += ['', '## Errors', '', '| t | code | level | basis | who | info |', '|---|---|---|---|---|---|']
    md += [f"| {e['t']:.2f} | {e['code']} | {e['level']} | {e['basis']} | {e['who']} | {e['info']} |" for e in res['errors']]
    md += ['', '## Held-ball segments (FIBA art. 25)', '', '| player | gather | t | end | mode | verdict | basis | detail |',
           '|---|---|---|---|---|---|---|---|']
    for s in res['travel_segments']:
        det = {k: s[k] for k in ('steps_est', 'steps_lower', 'steps_feet', 'pivot_max_m', 'path_m') if k in s}
        md.append(f"| {s['player']} | {s['gather']} | {s['t_gather']:.2f}-{s['t_end']:.2f} | {s['end']} | {s['mode']} | "
                  f"{s['verdict']} | {s['basis']} | {json.dumps(det)} |")
    return '\n'.join(md) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True); ap.add_argument('--dump', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--feet'); ap.add_argument('--md')
    a = ap.parse_args()
    play = json.load(open(a.play)); dump = json.load(open(a.dump))
    feet = json.load(open(a.feet)) if a.feet else None
    res = run(play, dump, feet)
    json.dump(res, open(a.out, 'w'))
    if a.md:
        open(a.md, 'w').write(to_md(res))
    print(f"{res['play']}: FAIL {res['fail'] or '-'} WARN {res['warn'] or '-'}")
    sys.exit(1 if res['fail'] else 0)


if __name__ == '__main__':
    main()
