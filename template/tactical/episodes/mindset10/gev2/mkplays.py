#!/usr/bin/env python3
"""EP10 plays for the new engine: the originals with two small path corrections (same tactics, same seconds of passes, catches, shot).
 X2 trails O2 a little further back while O2 gathers for the skip (the ball went 8.5 cm into his head);
 xout2 only: the last 0.76 m of X4's recovery to O3 last a little longer (guard.py cannot solve a close-out that ends before the ball is caught)."""
import json, sys, os
src, dst, off, tag = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
sm = lambda x: (lambda u: u*u*(3-2*u))(min(1, max(0, x)))
def fine(w, dt=1/60):
    t, out, i = w[0][0], [], 0
    while t <= w[-1][0] + 1e-9:
        while i < len(w)-2 and w[i+1][0] < t: i += 1
        a, b = w[i], w[min(i+1, len(w)-1)]; f = 0 if b[0] <= a[0] else min(1, max(0, (t-a[0])/(b[0]-a[0])))
        out.append([round(t, 4), a[1]+f*(b[1]-a[1]), a[2]+f*(b[2]-a[2])]); t += dt
    out.append(w[-1]) if out[-1][0] < w[-1][0]-1e-4 else None
    return out
for n in ('ep10-fail', 'ep10-listen', 'xout2'):
    p = json.load(open(f'{src}/{n}.json')); p['id'] = f'{n}{tag}'
    w = p['tracks']['X2']
    if w[-1][0] < p['duration']: w.append([p['duration'], *w[-1][1:3]])
    p['tracks']['X2'] = [[t, round(x, 4), round(y + off*sm((t-1.95)/0.5)*(1-sm((t-3.0)/0.6)), 4)] for t, x, y in fine(w)]
    if n != 'xout2':                                          # he stays turned to the bench until the cut (he turned back to the ball inside the shot)
        a = p['actions']['X3']; last = a.pop(); assert last['type'] == 'stance'; a[-1]['to'] = p['duration']
        for x in a:
            if x['type'] == 'call': x['type'] = 'face'                                   # the arms come from `palms` below; here only the body turns to the bench
    if n == 'xout2':
        a, b, c = 4.539, 5.134, 5.40
        q = [[r[0] if r[0] <= a else a+(r[0]-a)*(c-a)/(b-a) if r[0] <= b else r[0], *r[1:3]] for r in p['tracks']['X4']]
        q = [r for r in q if r[0] <= c+1e-6] + [[t, *xy] for t, *xy in q if t > c+1e-6]
        q.sort(key=lambda r: r[0]); p['tracks']['X4'] = [[round(r[0], 4), r[1], r[2]] for r in q]
        q = p['tracks']['X4']
        if q[-1][0] < p['duration']: q.append([p['duration'], *q[-1][1:3]])
        p['tracks']['X4'] = [[t, round(x-0.13*sm((t-5.35)/0.45), 4), round(y-0.09*sm((t-5.35)/0.45), 4)] for t, x, y in fine(q)]      # half a step back: his arm was in O3's ball
        p['marks']['WING_RECOVERY_COMPLETE'] = c
    # body language of X3 in front of the bench (gest/gestures.py; bodies.py does not read this key). COACH = eyes of the coach on the sideline, beside the camera
    COACH = [9.05, 6.9, 1.75]
    if n == 'ep10-fail':     # exhale (7.38-8.68) is already in `actions`
        p['v33gesture'] = {'X3': [dict(g='shake', **{'from': 7.45, 'to': 8.45}), dict(g='palms', **{'from': 8.6, 'to': 10.38}, b=0.6), dict(g='gaze', at=COACH, **{'from': 8.6, 'to': 10.38}, b=0.6)]}
    if n == 'ep10-listen':
        p['v33gesture'] = {'X3': [dict(g='calm', **{'from': 6.9, 'to': 12.38}), dict(g='tap', **{'from': 8.3, 'to': 9.35}, b=0.36), dict(g='palms', **{'from': 10.4, 'to': 12.38}, b=0.6),
                                  dict(g='gaze', at=COACH, **{'from': 6.9, 'to': 12.38})]}
    json.dump(p, open(f'{dst}/{p["id"]}.json', 'w'))
