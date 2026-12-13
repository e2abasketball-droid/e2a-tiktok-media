"""screen-time 3-second dwell per shot of an E2A Learn props.json (what a viewer / frame-based QA sees)."""
import json, sys
P = json.load(open(sys.argv[1]))['episode']
def pos(tr, t):
    if t <= tr[0][0]: return tr[0][1:3]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / ((b[0] - a[0]) or 1); return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]
    return tr[-1][1:3]
def rm(r, l):
    if l <= r[0][0]: return r[0][1]
    for (a, pa), (b, pb) in zip(r, r[1:]):
        if a <= l <= b: return pa + (pb - pa) * (l - a) / ((b - a) or 1)
    return r[-1][1]
shots = P['shots']; out = []
for i, s in enumerate(shots):
    end = shots[i + 1]['at'] if i + 1 < len(shots) else s['at'] + s['remap'][-1][0]
    pl = P['plays'][s['play']]
    c0 = min([e.get('t0', e.get('from', 0)) for e in pl['ball']] or [0])
    sh = [e['t0'] for e in pl['ball'] if e['type'] in ('shot', 'layup', 'miss')] + ([pl['marks']['gather']] if 'gather' in pl.get('marks', {}) else [])
    c1 = min(sh) if sh else 1e9
    best = {}
    for k in ['O1', 'O2', 'O3', 'O4', 'O5']:
        run = b = 0.0; g = s['at']; prev = None
        while g < end:
            t = rm(s['remap'], g - s['at'])
            x, y = pos(pl['tracks'][k], t)
            moving = prev is None or abs(t - prev) > 1e-5
            if c0 <= t < c1 and abs(x) <= 2.60 and y <= 5.95:
                run += 1 / 30
            else:
                run = 0.0
            b = max(b, run); prev = t; g += 1 / 30
        if b > 0.5: best[k] = round(b, 2)
    if best and max(best.values()) > 2.8: out.append((s['id'], round(s['at'], 1), best))
for o in out: print(o)
print(len(out), 'shots with a screen-time dwell > 2.8 s (stills frozen in time count too)')
