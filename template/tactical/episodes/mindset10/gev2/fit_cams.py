#!/usr/bin/env python3
"""Same yaw, pitch and lens as V1; only aim and distance follow the players who matter in each moment (V1 cut some of them off). Writes cams_ep10.json.
  python fit_cams.py <repo>/template plates.json"""
import json, os, sys
T, pl = sys.argv[1:3]; sys.path.insert(0, T + '/scripts')
from tactical_framing import fit_orbit, body_pts
P = {k: json.load(open(f'{T}/tactical/plays/{n}-g.json')) for k, n in (('F', 'ep10-fail'), ('X', 'xout2'))}
S = {s['id']: s for s in json.load(open(pl))['episode']['shots']}
RIM = (0, 1.575, 3.05)
def at(pk, i, t):
    w = P[pk]['tracks'][i]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]: f = (t-a[0])/max(1e-9, b[0]-a[0]); return (a[1]+f*(b[1]-a[1]), a[2]+f*(b[2]-a[2]))
    return w[-1][1:3]
def play_t(rm, c): (a, pa), (b, pb) = rm[0], rm[-1]; return pa+(pb-pa)*(c-a)/(b-a)
# shot: [(clip s, seconds before/after that also count, players, rim?)], safe (l, r, t, b), dmax
SAFE = (.07, .07, .2, .25); TOP = (.07, .07, .16, .26)
Q = {'s1': ([(0, (0, .8), 'O2 X4 X3 O4', 1), (4.43, (-1, 0), 'O4 X3 X4', 1)], SAFE, 22),
     's2': ([(0, (0, .5), 'O2 X2 X3 O3', 0), (1.4, (-.4, .4), 'O2 X2 X3 X4', 0), (3.4, (-.3, .5), 'O2 X3 X4', 0), (5.4, (0, .3), 'O4 X3 X4', 1), (7.75, (-.4, 0), 'O4 X3 X4', 1)], SAFE, 29),
     's3': ([(0, (0, 0), 'O4 X3 O3 X4 O2', 0), (4.04, (0, 0), 'O4 X3 O3 X4 O2', 0)], TOP, 32),
     's5': ([(0, (0, .3), 'O2 X4 X3 O3', 0), (1.2, (-.2, .1), 'O2 X4 X3 O4', 0), (3.32, (-.3, 0), 'O4 X3 X4', 0)], TOP, 32),
     's7': ([(0, (0, .4), 'O2 X4 X3 O3', 0), (3.2, (-.5, 0), 'O2 X4 X3 O3', 0)], SAFE, 29),
     's8': ([(0, (0, .4), 'O2 X4 X3', 0), (1.9, (-.4, .1), 'O2 X4 X3', 0), (3.5, (-.1, .3), 'O4 X3 X4', 0), (5.01, (-.6, 0), 'O4 X3 X4 O3', 0)], SAFE, 29),
     's9': ([(0, (0, .5), 'O2 X4 X3 O3 O4', 0), (2.6, (-.3, .3), 'O2 X4 X3 O4', 0), (4.2, (0, .4), 'O4 X3 X4 O3', 0), (6.22, (-.8, 0), 'O4 X3 X4 O3', 0)], TOP, 34),
     's10': ([(0, (0, 0), 'O3 X4 X3 O4', 1), (4.47, (0, 0), 'O3 X4 X3 O4', 1)], (.07, .07, .31, .25), 28)}
out = {}
for i, (keys, safe, dmax) in Q.items():
    s = S[i]; c0, c1 = s['camera'][0]['rig'], s['camera'][-1]['rig']; D = s['remap'][-1][0]; ks = []
    for t, pad, ids, rim in keys:
        u = t/D; yaw = c0['yaw']+(c1['yaw']-c0['yaw'])*u; pts = [RIM] if rim else []
        for x in (pad[0], (pad[0]+pad[1])/2, pad[1]):
            for p in ids.split(): pts += body_pts(at(s['play'], p, play_t(s['remap'], min(D, max(0, t+x)))))
        f = fit_orbit(pts, yaw, c0['pitch'], c0['fov'], 9/16, safe=safe, dmin=13, dmax=dmax)
        if i in ('s3', 's10'): f['dist'] = round(f['dist']*(1.05 if t == 0 else 1), 3)
        ks.append(dict(at=t, rig=dict(type='orbit', **f), **({'ease': 'inOut'} if t else {})))
    lim = max(k['rig']['dist'] for k in ks)*.86                       # no big zooms inside a shot
    for k in ks: k['rig']['dist'] = max(k['rig']['dist'], round(lim, 3))
    out[i] = ks; print(i, [(k['at'], k['rig']['target'][:2], k['rig']['dist'], round(k['rig']['yaw'], 1)) for k in ks])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cams_ep10.json'), 'w'), indent=1)
