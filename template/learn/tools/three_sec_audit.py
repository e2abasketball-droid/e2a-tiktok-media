#!/usr/bin/env python3
"""3-second rule audit for E2A Learn plays (FIBA OBR Art. 26) - audit SYS-1 / E2AL-003-S-3SEC.

Restricted area (Art. 2.5.3, lines included): |x| <= 2.45 m, y <= 5.80 m from the baseline (coach / engine frame, the
sign of x does not matter). For every OFFENSIVE player the counter runs while he is inside the area and his team controls
a live ball (holds and passes) and resets the moment both feet are out (sampled at the track rate).
Exceptions applied (whole remaining play): from the start of the first shooting action - a layup that follows its catch
directly (the action starts at the catch, the player gathers toward the rim) or a jump shot (its gather, t0 - 0.5 s).
After a shot the team no longer controls a live ball in the frontcourt for the rule.

  python3 learn/tools/three_sec_audit.py 'tactical/plays/e2al3-*.json' [--props props.json] [--max 3.0] [--target 2.8] [--json out.json]
Without --props every play is judged on its whole track (strict). With --props each run is clipped to the play time
that every shot of the edit actually shows (min..max of its remap), like the QA dwell report (play_s); the gate is the
worst visible run. Exit 1 if the gate exceeds --max; above --target = WARN.
"""
import argparse, glob, json, os, sys

HALF_W, DEPTH = 2.45, 5.80


def inside(x, y):
    return abs(x) <= HALF_W + 1e-9 and -0.5 <= y <= DEPTH + 1e-9


def shot_start(play):
    """time of the first shooting action (exception start), or the play end"""
    ball = play['ball']
    best = play['duration']
    for i, e in enumerate(ball):
        if e['type'] == 'layup':
            t = e['t0']
            prev = ball[i - 1] if i else None
            if prev and prev['type'] == 'hold' and prev.get('player') == e['player'] and not prev.get('dribble'):
                if prev['to'] - prev['from'] <= 1.2:      # catch -> gather -> layup is one continuous action
                    t = prev['from']
            best = min(best, t)
        elif e['type'] == 'shot':
            best = min(best, e['t0'] - 0.5)
    return best


def audit(play):
    t_end = shot_start(play)
    runs = []
    for pl in play['players']:
        if pl['team'] != 'O':
            continue
        tr = play['tracks'][pl['id']]
        cur = None
        for t, x, y in tr:
            if t > t_end + 1e-9:
                break
            if inside(x, y):
                if cur is None:
                    cur = {'player': pl['id'], 't0': t, 'ymin': y, 'ymax': y, 'xabs': abs(x)}
                cur['t1'] = t
                cur['ymin'], cur['ymax'] = min(cur['ymin'], y), max(cur['ymax'], y)
                cur['xabs'] = min(cur['xabs'], abs(x))
            elif cur is not None:
                runs.append(cur); cur = None
        if cur is not None:
            cur['t1'] = min(cur['t1'], t_end) if cur['t1'] < t_end else t_end
            runs.append(cur)
    for r in runs:
        r['dwell'] = round(r['t1'] - r['t0'], 3)
        for k in ('t0', 't1', 'ymin', 'ymax', 'xabs'):
            r[k] = round(r[k], 3)
    return t_end, runs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('patterns', nargs='+')
    ap.add_argument('--max', type=float, default=3.0)
    ap.add_argument('--target', type=float, default=2.8)
    ap.add_argument('--json')
    ap.add_argument('--props')
    a = ap.parse_args()
    shown = {}
    if a.props:
        ep = json.load(open(a.props))['episode']
        for sh in ep['shots']:
            rm = sh.get('remap') or []
            if rm:
                ps = [p for _, p in rm]
                shown.setdefault(sh['play'], []).append((sh['id'], min(ps), max(ps)))
    files = sorted({f for p in a.patterns for f in glob.glob(p)})
    out, bad, warn = {}, 0, 0
    for f in files:
        play = json.load(open(f))
        t_end, runs = audit(play)
        if a.props:
            vis = []
            for sid, lo, hi in shown.get(play['id'], []):
                for r in runs:
                    v = min(r['t1'], hi) - max(r['t0'], lo)
                    if v > 0:
                        vis.append({**r, 'shot': sid, 'shown': [round(lo, 3), round(hi, 3)], 'dwell_raw': r['dwell'], 'dwell': round(v, 3)})
            if play['id'] not in shown:
                continue
            runs = vis
        worst = max([r['dwell'] for r in runs] or [0.0])
        st = 'FAIL' if worst > a.max else 'WARN' if worst > a.target else 'PASS'
        bad += st == 'FAIL'; warn += st == 'WARN'
        long_ = [r for r in runs if r['dwell'] > 1.5]
        out[play['id']] = {'status': st, 'exception_from': round(t_end, 3), 'worst': worst, 'runs': long_}
        det = ', '.join(f"{r['player']} {r['dwell']:.2f}s [{r['t0']:.2f}-{r['t1']:.2f}]{' ' + r['shot'] if 'shot' in r else ''}" for r in sorted(long_, key=lambda r: -r['dwell'])[:3])
        print(f"{st:4} {play['id']:28} worst {worst:4.2f}s  (exception from {t_end:.2f})  {det}")
    print(f'\n{len(files)} plays: {len(files) - bad - warn} PASS, {warn} WARN (> {a.target}), {bad} FAIL (> {a.max})')
    if a.json:
        json.dump({'rule': 'FIBA Art. 26, restricted area |x|<=2.45, y<=5.80 incl. lines', 'max': a.max, 'target': a.target,
                   'plays': out}, open(a.json, 'w'), indent=1)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
