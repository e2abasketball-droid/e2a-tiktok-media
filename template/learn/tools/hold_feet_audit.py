"""BODY travel audit: in the baked bodies, a foot that lifts and lands somewhere else (> 6 cm) while its player holds the ball
without dribbling, after the legal gather (0.6 s if caught on the run; the passer's step after the release is outside the hold)."""
import sys, json, glob, base64, math
import numpy as np
sys.path.insert(0, '/home/user/br/tools')
from learn_rules import model as M
def f32(s, n): return np.frombuffer(base64.b64decode(s), dtype=np.float32)[:n]
tot = 0
anim_dir = sys.argv[2] if len(sys.argv) > 2 else '/tmp/e010v10/anim'
for f in sorted(glob.glob(sys.argv[1])):
    p = json.load(open(f)); pid = p['id']
    try: a = json.load(open(f'{anim_dir}/{pid}.anim.json'))
    except FileNotFoundError: continue
    n, fps = a['n'], a['fps']
    for e in p['ball']:
        if e['type'] != 'hold' or e.get('dribble'): continue
        k, t0, t1 = e['player'], e['from'], e['to']
        ft = f32(a['players'][k]['feet'], n * 8).reshape(n, 2, 4)
        tr = p['tracks'][k]
        v0 = math.dist(M.pos(tr, t0 - 0.05), M.pos(tr, t0 + 0.05)) / 0.1
        g = t0 + (0.6 if v0 > 0.6 else 0.15)
        A, B = int(g * fps), min(n - 1, int(t1 * fps) - 2)
        if B - A < 4: continue
        steps = []
        for j in range(2):
            c = ft[A:B + 1, j, 3]; xy = ft[A:B + 1, j, :2]
            up = np.where(c < 0.5)[0]
            if not len(up): continue
            # each airborne run: compare the position before lift and after landing
            runs = np.split(up, np.where(np.diff(up) > 1)[0] + 1)
            for r in runs:
                i0, i1 = max(0, r[0] - 1), min(len(c) - 1, r[-1] + 1)
                d = float(np.linalg.norm(xy[i1] - xy[i0]))
                if d > 0.06: steps.append(('LR'[j], round((A + r[0]) / fps, 2), round(d, 2)))
        if steps:
            tot += len(steps)
            print(f"{pid[7:]:16s} {k} hold {t0:.2f}-{t1:.2f}: {steps}")
print('steps with the ball', tot)
