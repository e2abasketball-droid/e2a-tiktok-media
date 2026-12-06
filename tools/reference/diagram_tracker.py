#!/usr/bin/env python3
"""E2A multi-player tactical tracker for 2D diagram references (2026-12-05, Off-Ball Screen to Seal).

Tracks coloured numbered discs (offence / defence) and the ball emoji in a third-party diagram video, frame by frame,
with PERSISTENT identities (Hungarian assignment + constant-velocity prediction, gated), flags occluded / partial
markers, corrects discs cut by the right frame edge, converts pixels to court metres and samples every `--step` s.
The reference video and its frames are NEVER written to the repo: only numbers (positions in metres) are exported.

  python3 -I tools/reference/diagram_tracker.py --video REF.mp4 --config tools/reference/configs/offball-seal.json \
      --out template/tactical/episodes/offball-seal/reference/

Config (json): init_time, init {id: [px, py]} (offence ids start with 'O', defence with 'X'), t0, t1, step,
calibration {px_per_m, basket_px [x, y], basket_u}, o_rule ('green' default | 'blue' offence discs), edge_x (right frame edge column).
Court frame of the output: u = metres from the baseline towards half court, v = metres from the court's long axis,
+v = the UPPER side of the reference picture.
"""
import argparse, csv, glob, json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import linear_sum_assignment


def blobs(path, edge_x, o_rule='green'):
    a = np.array(Image.open(path).convert('RGB')).astype(int)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    out = {}
    om = ((B - G > 45) & (B > R + 80)) if o_rule == 'blue' else ((G > R + 35) & (G > B + 20))
    for name, m in (('O', om), ('X', (R > 130) & (G < 100) & (B < 90) & (R > G + 70))):
        lab, n = nd.label(nd.binary_opening(m, iterations=1))
        res = []
        for i in range(1, n + 1):
            ys, xs = np.nonzero(lab == i)
            if len(xs) < 30:
                continue
            cx = xs.min() + 14.0 if xs.max() >= edge_x - 2 else xs.mean()   # disc cut by the frame edge
            res.append((float(cx), float(ys.mean()), len(xs), bool(xs.max() >= edge_x - 2)))
        out[name] = res
    return out


def track(files, fps, cfg):
    init = cfg['init']; i0 = int(round(cfg['init_time'] * fps)); y0, y1 = cfg.get('court_rows', [110, 690])
    def run(order):
        pos = {k: np.array(v, float) for k, v in init.items()}; vel = {k: np.zeros(2) for k in init}; out = {}; prevb = None
        for i in order:
            o = blobs(files[i], cfg.get('edge_x', 384), cfg.get('o_rule', 'green')); rec = {}
            for team in 'OX':
                dets = [b for b in o[team] if b[2] > 200 and y0 < b[1] < y1]
                ids = [k for k in pos if k[0] == team]; pred = [pos[k] + vel[k] for k in ids]; used = set()
                if dets:
                    C = np.array([[np.hypot(p[0] - d[0], p[1] - d[1]) for d in dets] for p in pred])
                    for a, b in zip(*linear_sum_assignment(C)):
                        if C[a, b] < 25:
                            k = ids[a]; new = np.array(dets[b][:2]); vel[k] = 0.6 * vel[k] + 0.4 * (new - pos[k]); pos[k] = new; used.add(a)
                            q = 'edge' if dets[b][3] else ('partial' if dets[b][2] < 450 else 'ok')
                            rec[k] = {'x': round(new[0], 1), 'y': round(new[1], 1), 'q': q}
                for a, k in enumerate(ids):
                    if a in used:
                        continue
                    best = None
                    if dets:
                        dd = [np.hypot(pred[a][0] - d[0], pred[a][1] - d[1]) for d in dets]; j = int(np.argmin(dd))
                        best = dets[j] if dd[j] < 30 else None
                    pos[k] = pred[a] if best is None else 0.5 * pred[a] + 0.5 * np.array(best[:2]); vel[k] *= 0.5
                    rec[k] = {'x': round(float(pos[k][0]), 1), 'y': round(float(pos[k][1]), 1), 'q': 'occluded'}
            balls = [b for b in o['X'] if 30 < b[2] <= 200 and y0 < b[1] < y1]
            if balls and prevb is not None:
                balls.sort(key=lambda b: np.hypot(b[0] - prevb[0], b[1] - prevb[1]))
            rec['ball'] = {'x': round(balls[0][0], 1), 'y': round(balls[0][1], 1)} if balls else None
            if balls:
                prevb = balls[0][:2]
            out[i] = rec
        return out
    return {**run(range(i0, -1, -1)), **run(range(i0, len(files)))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True); ap.add_argument('--config', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args(); cfg = json.load(open(a.config)); os.makedirs(a.out, exist_ok=True)
    fps = cfg.get('fps', 60)
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(['ffmpeg', '-v', 'error', '-i', a.video, '-t', str(cfg['t1'] + 0.5), '-vf', f'fps={fps}', f'{td}/f_%05d.png'], check=True)
        files = sorted(glob.glob(f'{td}/f_*.png')); F = track(files, fps, cfg)
    cal = cfg['calibration']; S = cal['px_per_m']; BX, BY = cal['basket_px']; BU = cal['basket_u']
    uv = lambda x, y: (round(BU + (BX - x) / S, 2), round((BY - y) / S, 2))
    step = cfg.get('step', 0.1); rows = []; full = []
    n0, n1 = int(round(cfg['t0'] * fps)), int(round(cfg['t1'] * fps))
    for i in range(n0, n1 + 1):
        r = F[i]; t = round(i / fps, 3)
        rec = {'t': t, 'players': {k: {'u': uv(v['x'], v['y'])[0], 'v': uv(v['x'], v['y'])[1], 'q': v['q']} for k, v in r.items() if k != 'ball'},
               'ball': None if not r['ball'] else dict(zip(('u', 'v'), uv(r['ball']['x'], r['ball']['y'])))}
        full.append(rec)
        if abs((t - cfg['t0']) / step - round((t - cfg['t0']) / step)) < 1e-6:
            rows.append(rec)
    json.dump({'source': cfg.get('source', ''), 'fps': fps, 'calibration': cal, 'frame': 'u = m from baseline, v = m lateral (+ = upper side of the reference picture)',
               'samples': rows}, open(os.path.join(a.out, 'reference_tracking_0p1s.json'), 'w'), indent=0)
    json.dump({'fps': fps, 'samples': full}, open(os.path.join(a.out, 'reference_tracking_60fps.json'), 'w'))
    with open(os.path.join(a.out, 'reference_tracking_0p1s.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['t_ref_s', 'id', 'u_m', 'v_m', 'quality'])
        for r in rows:
            for k in sorted(r['players']):
                p = r['players'][k]; w.writerow([r['t'], k, p['u'], p['v'], p['q']])
            if r['ball']:
                w.writerow([r['t'], 'ball', r['ball']['u'], r['ball']['v'], 'emoji'])
    print('samples', len(rows), 'frames', len(full))


if __name__ == '__main__':
    main()
