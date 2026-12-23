#!/usr/bin/env python3
"""Numbers of both engines on the same five plays, for docs/graphics-engine-v2/COMPARISON.md. No render, no lock (the picture part reads finished cells), except `cost` and `tiers`.

  python3 tools/gev2/compare_numbers.py bodies [--old DIR] [--new DIR]     feet, bodies, ball: slide.py, behaviour.py, ball/validate.py on the baked motion of both engines
  python3 tools/gev2/compare_numbers.py framing                            old automatic framing (its two rules) against the smart camera in 15 shots (gev2-cam.mts check)
  python3 tools/gev2/compare_numbers.py pictures [cell ...]                contrast of the teams and the ball against the floor, crushed and blown pixels, lines and digits at 360 px
  python3 tools/gev2/compare_numbers.py cost                               seconds per frame of the same moving picture, both engines in one hold of the render lock
  python3 tools/gev2/compare_numbers.py tiers                              the same picture, old engine and the three tiers of the new one: seconds, memory, size of the file (four holds, 2 to 3 min)
  options: --json out.json

Old motion = V3.3 as the last reels render it: scripts/gev2-bake-v33.mts run on the production branch (DIR/<play>.v33.anim.json, default /tmp/gev2/anim-oldprod).
The judges were written while the new engine was built; they measure any file with the same rules and labels in a file are not trusted."""
import argparse, json, math, os, pathlib, shutil, subprocess, sys, tempfile, time

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import compare as K  # noqa: E402

OLD_ANIM = K.OLD_ANIM
PY = [sys.executable, '-W', 'ignore']


def judge(tool, f, *more):
    out = tempfile.mktemp(suffix='.json')
    subprocess.run(PY + [str(K.R / 'tools/gev2' / tool), str(f), '--json', out, *more], capture_output=True, text=True, env={**os.environ, 'OMP_NUM_THREADS': '1'})
    d = json.loads(pathlib.Path(out).read_text())
    os.remove(out)
    return d


def bodies(files):
    """{play: file} -> one line of figures over all plays"""
    T, codes = {'errors': 0, 'warnings': 0, 'overlap': 0, 'contest': [], 'knee': []}, {}
    add = lambda k, v: T.__setitem__(k, T.get(k, 0) + v)      # noqa: E731
    top = lambda k, v: T.__setitem__(k, max(T.get(k, 0), v))      # noqa: E731
    for pid, f in files.items():
        d = judge('motion/slide.py', f)[0]['total']
        for k in ('stances', 'slides2', 'slides4', 'feet_cross', 'shins_cross', 'limit_frames', 'pops', 'bone_pops', 'frozen_s'):
            add(k, d[k])
        for k in ('drift_max', 'plant_speed', 'palm_ball_p90', 'clone_share', 'in_step', 'wrist_jerk', 'pelvis_acc_max'):
            top(k, d[k])
        b = judge('ball/validate.py', f, '--play', str(K.PLAYS / f'{pid}.json'))
        T['errors'] += b['errors']
        T['warnings'] += b['warnings']
        for c, (e, w) in b['codes'].items():
            codes[c] = codes.get(c, 0) + e
        h = judge('motion/behaviour.py', f)[0]
        T['overlap'] += h['overlap_frames']
        T['contest'] += [c['hand'] for c in h['contests']]
        T['knee'] += [q['knee'] for q in h['finish'] if q['shot'] == 'layup']
    T['ball_codes'] = {k: v for k, v in codes.items() if v}
    return T


def framing(plays=K.FIVE, beats=('action', 'detail', 'payoff')):
    """every shot of the smart plan once with the old automatic framing: same seconds, same essential players"""
    rows = []
    for pid in plays:
        for m in K.camera_moments(pid, beats):
            r = {'play': pid, 'beat': m['beat'], 'ids': m['ids']}
            for w, cam in (('smart', m['spec']['camera']), *(('old, ' + k, v) for k, v in m['old_keys'].items())):
                f, g = tempfile.mktemp(suffix='.json'), tempfile.mktemp(suffix='.json')
                pathlib.Path(f).write_text(json.dumps(dict(m['spec'], camera=cam)))
                K.cam_tool('check', f, '--json', g)
                s = json.loads(pathlib.Path(g).read_text())['shots'][0]
                os.remove(f), os.remove(g)
                r[w] = s
            rows.append(r)
    return rows


# ---------------------------------------------------------------- pictures: the same measure on both engines, from their own bodies (no mask of the renderer needed)
def lab(a):
    import legibility as L
    return L.lab(L.linear(a))


def scene(engine, x):
    """bodies, ball and camera of a cell: projected points in shares of the frame (x right, y down), metres -> share at that depth"""
    from anim import Anim
    sys.path.insert(0, str(K.T / 'scripts'))
    import tactical_framing as F
    f = OLD_ANIM / f"{x['play']}.v33.anim.json" if engine == 'old' else K.ANIM / f"{x['play']}.anim.json"
    A = _cache.setdefault(str(f), None) or Anim.load(str(f))
    _cache[str(f)] = A
    rig = dict(x['cam'])
    if isinstance(rig['target'], dict):       # follow target: the same window mean as camera3d.ts
        g, P = rig['target'], K.play(x['play'])
        ids = g['follow'] if isinstance(g['follow'], list) else [g['follow']]
        at = lambda q, t: next(([a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u] for a, b in zip(q, q[1:]) for u in [(t - a[0]) / max(1e-9, b[0] - a[0])] if a[0] <= t <= b[0]), q[-1][1:3])      # noqa: E731
        w = g.get('window', 0.35)
        pts = [at(P['tracks'][i], min(P['duration'], max(0, x['t'] - w / 2 + w * k / 8))) for i in ids for k in range(9)]
        rig['target'] = [sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts), g.get('z', 1.0)]

    def project(p):
        u, v, d = F.project(rig, [float(q) for q in p], 1080 / 1920)
        return (u + 1) / 2, (1 - v) / 2, d
    scale = lambda d: 1 / (2 * d * math.tan(math.radians(rig['fov']) / 2))      # noqa: E731  (metres -> share of the HEIGHT)
    n = min(round(x['t'] * A.fps), A.n - 1) if hasattr(A, 'n') else round(x['t'] * A.fps)
    J = {i: {k: v[n] for k, v in A.joints(i).items()} for i in A.players}
    return J, A.ball.pos[n], project, scale


_cache = {}


def disc(D, p, r, W, H, fill):
    D.ellipse([p[0] * W - r, p[1] * H - r, p[0] * W + r, p[1] * H + r], fill=fill)


LIMBS = (('head', 'chest', 0.2), ('chest', 'pelvis', 0.27), ('hipL', 'knL', 0.17), ('hipR', 'knR', 0.17), ('knL', 'anL', 0.13), ('knR', 'anR', 0.13), ('anL', 'toeL', 0.11), ('anR', 'toeR', 0.11),
         ('shL', 'elL', 0.13), ('shR', 'elR', 0.13), ('elL', 'palmL', 0.13), ('elR', 'palmR', 0.13))


def picture_numbers(engine, x, file):
    im = K.picture(file, engine)
    out = {}
    a = np.asarray(im)
    out['blown'], out['crushed'] = 100 * float((a >= 254).all(-1).mean()), 100 * float((a <= 4).all(-1).mean())
    J, ball, project, scale = scene(engine, x)
    small = im.resize((360, 640), Image.LANCZOS)
    for size, pic in (('', im), ('360', small)):
        W, H = pic.size
        L = lab(np.asarray(pic))

        def limb(D, p, q, r, fill=255):
            p, q = project(p), project(q)
            w = max(1, round(2 * r * scale((p[2] + q[2]) / 2) * H))
            D.line([p[0] * W, p[1] * H, q[0] * W, q[1] * H], fill=fill, width=w)
            for k in (p, q):
                disc(D, k, w / 2, W, H, fill)
        masks, body = {}, np.zeros((H, W), bool)
        for i, j in J.items():
            m = Image.new('L', (W, H), 0)
            for p, q, r in LIMBS:
                limb(ImageDraw.Draw(m), j[p], j[q], r)
            masks[i] = (np.asarray(m) > 0, project(j['pelvis'])[2])
            body |= masks[i][0]
        q = project(ball)
        rb = 0.12 * scale(q[2]) * H
        m = Image.new('L', (W, H), 0)
        disc(ImageDraw.Draw(m), q, rb * 1.35, W, H, 255)
        body |= np.asarray(m) > 0
        # shirt of every player against what is directly beside him (0.3 m), only what no nearer body covers
        for t in 'OX':
            de = []
            for i, j in J.items():
                if i[0] != t:
                    continue
                c, n = Image.new('L', (W, H), 0), Image.new('L', (W, H), 0)
                limb(ImageDraw.Draw(c), j['chest'], j['pelvis'], 0.085)
                limb(ImageDraw.Draw(n), j['chest'], j['pelvis'], 0.45)
                c, n, all_ = np.asarray(c) > 0, (np.asarray(n) > 0) & ~body, 0
                all_ = c.sum()
                for k, (bm, z) in masks.items():
                    if k != i and z < masks[i][1]:
                        c = c & ~bm
                if all_ and c.sum() > 0.5 * all_ and c.sum() > 12 and n.sum() > 12:
                    de.append(float(np.linalg.norm(np.median(L[c], 0) - np.median(L[n], 0))))
            if de:
                out[f'{t}{size}'], out[f'{t}min{size}'] = float(np.median(de)), min(de)
        core, ring = Image.new('L', (W, H), 0), Image.new('L', (W, H), 0)
        disc(ImageDraw.Draw(core), q, rb * 0.6, W, H, 255)
        disc(ImageDraw.Draw(ring), q, rb * 2.6, W, H, 255)
        m, g = np.asarray(core) > 0, (np.asarray(ring) > 0) & ~body
        if m.sum() > 3 and g.sum() > 3:
            out[f'ball{size}'] = float(np.linalg.norm(np.median(L[m], 0) - np.median(L[g], 0)))
        if size == '360':      # digits: spread of lightness inside the shirt; lines: a floor line against the wood 0.25 m beside it
            sp = []
            for i, j in J.items():
                m = Image.new('L', (W, H), 0)
                limb(ImageDraw.Draw(m), j['chest'], j['chest'] * 0.45 + j['pelvis'] * 0.55, 0.11)
                v = L[..., 0][np.asarray(m) > 0]
                if len(v) > 25:
                    sp.append(float(np.percentile(v, 95) - np.percentile(v, 5)))
            out['digits360'] = float(np.median(sp)) if sp else None
            occ = body
            dl = []
            for p, off in [((X, 5.8, 0), (0, 0.25)) for X in np.linspace(-2.2, 2.2, 23)] + [((6.75 * math.sin(k), 1.575 + 6.75 * math.cos(k), 0), (0.25 * math.sin(k), 0.25 * math.cos(k))) for k in np.linspace(-1.1, 1.1, 45)]:
                u, v, _ = project(p)
                r, c = round(v * H), round(u * W)
                if not (3 <= r < H - 3 and 3 <= c < W - 3) or occ[r, c]:
                    continue
                u2, v2, _ = project((p[0] + off[0], p[1] + off[1], 0))
                r2, c2 = round(v2 * H), round(u2 * W)
                if 0 <= r2 < H and 0 <= c2 < W and not occ[r2, c2]:
                    dl.append(float(L[r - 1:r + 2, c - 1:c + 2, 0].max() - L[r2, c2, 0]))
            out['lines360'] = float(np.median(dl)) if dl else None
    return out


def cost(serve, n=14):
    """seconds per frame of the same moving pictures (plate `players`, 1080x1920, production settings) in both engines, one after the other in ONE hold of the render lock"""
    p, tmp, jobs = K.path('players'), pathlib.Path(tempfile.mkdtemp(dir=K.OUT)), []
    old = K.old_episode([{'play': p['play'], 'seconds': 2.0, 'time': p['time'], 'camera': p['camera']}])
    new = {'shots': [K.new_spec(dict(p, seconds=2.0))], 'fps': 30, 'width': 1080, 'height': 1920}
    for e, url, comp, props in (('old', K.OLD, 'Tactical3D', old), ('new', serve, 'Gev2Clip', new)):
        f = tmp / f'{e}.json'
        f.write_text(json.dumps({'serveUrl': url, 'comp': comp, 'props': props, 'dir': str(tmp), 'ext': 'jpg', 'frames': 'jpeg', 'scale': 1, 'budget': 38, 'pick': {20 + i: str(tmp / f'{e}{i}.jpg') for i in range(n)}}))
        jobs.append(f'node scripts/gev2-export.mjs --worker {f}')
    r = subprocess.run([str(K.R / 'tools/gev2/lock.sh'), 'sh', '-c', '; '.join(jobs)], cwd=K.T, capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if 's/frame' in l]
    load = os.getloadavg()[0]
    shutil.rmtree(tmp)
    return {e: l for e, l in zip(('old', 'new'), lines)} | {'load': f'{load:.1f} jobs waiting for 4 cores'}


def pss(root):
    """MB of memory of a process and all its children (shared pages counted once)"""
    kids, total = {}, 0
    for d in os.listdir('/proc'):
        if d.isdigit():
            try:
                kids.setdefault(int(pathlib.Path(f'/proc/{d}/stat').read_text().rsplit(')', 1)[1].split()[1]), []).append(int(d))
            except (OSError, IndexError):
                pass
    row = [root]
    for k in row:
        row += kids.get(k, [])
        try:
            total += next(int(l.split()[1]) for l in pathlib.Path(f'/proc/{k}/smaps_rollup').read_text().splitlines() if l.startswith('Pss:'))
        except (OSError, StopIteration):
            pass
    return total / 1024


# name -> engine, tier, scale of the finished picture, frames that are timed
TIERS = {'old': (None, 1, 14), 'DEVELOPMENT': ('DEVELOPMENT', 0.5, 14), 'PRODUCTION': ('PRODUCTION', 1, 14), 'CINEMATIC_GL': ('CINEMATIC_GL', 1, 4)}


def tiers(serve):
    """what a second of video costs: seconds per frame, seconds to the first picture, peak memory of browser and node, MB per second of the finished file (settings of the `reel` preset)"""
    reel, out = json.loads((K.T / 'src/gev2/edit/presets.json').read_text())['reel'], {}
    for name, (tier, scale, n) in TIERS.items():
        p, tmp = K.path('players'), pathlib.Path(tempfile.mkdtemp(dir=K.OUT))
        props = {'shots': [K.new_spec(dict(p, seconds=2.0)) | {'tier': tier}], 'fps': 30, 'width': 1080, 'height': 1920} if tier else K.old_episode([{'play': p['play'], 'seconds': 2.0, 'time': p['time'], 'camera': p['camera']}])
        job = tmp / 'job.json'
        job.write_text(json.dumps({'serveUrl': serve if tier else K.OLD, 'comp': 'Gev2Clip' if tier else 'Tactical3D', 'props': props, 'dir': str(tmp), 'ext': 'jpg', 'frames': 'jpeg', 'scale': scale, 'budget': 80,
                                   'pick': {20 + i: str(tmp / f'{i:03d}.jpg') for i in range(n)}}))
        run = subprocess.Popen([str(K.R / 'tools/gev2/lock.sh'), 'node', 'scripts/gev2-export.mjs', '--worker', str(job)], cwd=K.T, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        top = 0
        while run.poll() is None:
            top = max(top, pss(run.pid))
            time.sleep(0.5)
        line = next(l for l in run.stdout.read().splitlines() if 's/frame' in l)
        each, hold = float(line.split(': ')[1].split(' ')[0]), float(line.split('hold ')[1].split(' ')[0])
        film = tmp / 'x.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-framerate', '30', '-i', str(tmp / '%03d.jpg'), '-c:v', 'libx264', '-preset', reel['x264'], '-crf', str(reel['crf']), '-pix_fmt', 'yuv420p', str(film)], check=True)
        w, h = Image.open(tmp / '000.jpg').size
        out[name] = {'size': f'{w}x{h}', 's_per_frame': each, 'start_s': round(hold - each * (n - 1), 1), 'memory_MB': round(top), 'MB_per_s': round(film.stat().st_size / 1e6 / (n / 30), 2), 'load': round(os.getloadavg()[0], 1)}
        print(name, out[name], flush=True)
        shutil.rmtree(tmp)
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('cmd', choices=['bodies', 'framing', 'pictures', 'cost', 'tiers']), a.add_argument('names', nargs='*'), a.add_argument('--old', default=str(OLD_ANIM)), a.add_argument('--new', default=str(K.ANIM)), a.add_argument('--json'), a.add_argument('--serve', default='/tmp/gev2/bundle/compare')
    a = a.parse_args()
    f1 = lambda v: '-' if v is None else f'{v:.1f}'      # noqa: E731
    if a.cmd == 'bodies':
        R = {'old': bodies({p: pathlib.Path(a.old) / f'{p}.v33.anim.json' for p in K.FIVE}), 'new': bodies({p: pathlib.Path(a.new) / f'{p}.anim.json' for p in K.FIVE})}
        for k in R['old']:
            print(f'{k:16s}', *(json.dumps(R[e][k]) if not isinstance(R[e][k], float) else f'{R[e][k]:.3f}' for e in R), sep=' | ')
    elif a.cmd == 'cost':
        R = cost(a.serve)
        print('\n'.join(f'{k}: {v}' for k, v in R.items()))
    elif a.cmd == 'tiers':
        R = tiers(a.serve)
    elif a.cmd == 'framing':
        R, S = framing(), {}
        for r in R:
            say = f"{r['play'][5:]:9s}{r['beat']:8s}"
            for e in (*('old, ' + k for k in K.OLD_RULES), 'smart'):
                q = r[e]['players']
                v = {'height': 100 * np.mean([z['height'] for z in q]), 'smallest': 100 * min(z['height'] for z in q), 'inside': 100 * np.mean([z['inside'] for z in q]), 'hidden': 100 * np.mean([z['hidden'] for z in q]), 'ball': 100 * r[e]['ball']['inside']}
                S.setdefault(e, []).append(v)
                say += f" | {e}: " + ' '.join(f'{k} {x:.0f} %' for k, x in v.items())
            print(say)
        for e, L in S.items():
            print(f'mean of {len(L)} shots, {e}: ' + ', '.join(f'{k} {np.mean([v[k] for v in L]):.1f} %' for k in L[0]))
    else:
        import glob
        D, R = K.cells(), {}
        for n in a.names or ['wide', 'light-wide', 'light-close', 'dribble', 'crossover', 'screen']:
            for e in ('old', 'new'):
                F = sorted(glob.glob(str(K.OUT / 'cells' / f'{e}-{n}-??????????.jpg')), key=os.path.getmtime)
                if F:
                    R[f'{n} {e}'] = picture_numbers(e, D[n], F[-1])
                    print(f'{n:12s} {e}', ' '.join(f'{k} {f1(v)}' for k, v in R[f'{n} {e}'].items()))
        for e in ('old', 'new'):
            L = [v for k, v in R.items() if k.endswith(e)]
            print(f'median       {e}', ' '.join(f'{k} {np.median([v[k] for v in L if v.get(k) is not None]):.1f}' for k in ('O', 'X', 'ball', 'crushed', 'blown', 'digits360', 'lines360') if any(v.get(k) is not None for v in L)))
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(R, indent=1, default=float))


if __name__ == '__main__':
    main()
