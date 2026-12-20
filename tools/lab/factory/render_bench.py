#!/usr/bin/env python3
"""Render benchmark (Innovation Lab Research experiment C, Wave C factory2): s/frame of ONE short 3D clip under option sets.

Bundles once (bundle time measured apart), then renders the same frame range from the bundle for each config; every render
takes /tmp/lab/render.lock (flock) on its own, so other agents can interleave between configs. Wall time includes browser
start + composition evaluation; a 1-frame run per GL backend estimates that fixed overhead, so
  marginal s/frame = (wall(N) - wall(1)) / (N - 1).

  python3 -I tools/lab/factory/render_bench.py PROPS.json --out DIR [--entry src/lab/vi/entry.tsx --comp VILab3D --frames 45]
Writes DIR/bench.json with SSIM of each clip vs the PNG-frame reference (clips deleted unless --keep).
"""
import argparse
import fcntl
import json
import os
import shutil
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(REPO, 'template')
CHROME = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
LOCK = '/tmp/lab/render.lock'

# name, extra flags (all on top of --gl given per config)
CONFIGS = [
    ('c1 swangle jpeg', 'swangle', ['--concurrency=1']),
    ('c2 swangle jpeg', 'swangle', ['--concurrency=2']),
    ('c3 swangle jpeg', 'swangle', ['--concurrency=3']),
    ('c2 angle jpeg', 'angle', ['--concurrency=2']),
    ('c2 swangle png', 'swangle', ['--concurrency=2', '--image-format=png']),
    ('c2 swangle jpeg q60', 'swangle', ['--concurrency=2', '--jpeg-quality=60']),
    ('c2 swangle scale 0.5', 'swangle', ['--concurrency=2', '--scale=0.5']),
]


REF = 'c2 swangle png'   # PNG frames = no JPEG step before the encoder: quality reference for SSIM


def ssim(a, b):
    """mean SSIM (ffmpeg) of clip a vs reference b, a scaled to b's size (for --scale runs)"""
    p = subprocess.run(['ffmpeg', '-v', 'info', '-i', a, '-i', b, '-lavfi', '[0:v][1:v]scale2ref=flags=bicubic[x][r];[x][r]ssim', '-f', 'null', '-'],
                       capture_output=True, text=True)
    m = [l for l in p.stderr.splitlines() if 'SSIM' in l and 'All:' in l]
    return float(m[-1].split('All:')[1].split()[0]) if m else None


def locked(cmd, cwd):
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    t_req = time.monotonic()
    with open(LOCK, 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        t0 = time.monotonic()
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=3600)
        t1 = time.monotonic()
    return p, round(t0 - t_req, 1), round(t1 - t0, 2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('props')
    ap.add_argument('--out', required=True)
    ap.add_argument('--entry', default='src/lab/vi/entry.tsx')
    ap.add_argument('--comp', default='VILab3D')
    ap.add_argument('--frames', type=int, default=45)
    ap.add_argument('--only', help='comma list of config indexes')
    ap.add_argument('--keep', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {'props': a.props, 'comp': a.comp, 'frames': a.frames, 'cpu': os.cpu_count(), 'runs': []}
    bundle = os.path.join(a.out, 'bundle')
    t = time.monotonic()
    p = subprocess.run(['npx', 'remotion', 'bundle', a.entry, f'--out-dir={bundle}', '--log=warn'], cwd=TEMPLATE, capture_output=True, text=True)
    res['bundle_s'] = round(time.monotonic() - t, 1)
    if p.returncode:
        raise SystemExit('bundle failed: ' + p.stderr[-500:])
    base = ['npx', 'remotion', 'render', bundle, a.comp, None, f'--props={os.path.abspath(a.props)}', '--timeout=240000',
            f'--browser-executable={CHROME}', '--muted', '--log=warn']
    jobs = [(n, g, x, a.frames) for n, g, x in CONFIGS] + [(f'1-frame {g}', g, ['--concurrency=1'], 1) for g in ('swangle', 'angle')]
    if a.only:
        keep = {int(i) for i in a.only.split(',')}
        jobs = [j for i, j in enumerate(jobs) if i in keep]
    for name, gl, extra, nf in jobs:
        mp4 = os.path.join(a.out, name.replace(' ', '_') + '.mp4')
        cmd = list(base)
        cmd[5] = mp4
        cmd += [f'--gl={gl}', f'--frames=0-{nf - 1}', *extra]
        la0 = os.getloadavg()[0]
        p, wait, secs = locked(cmd, TEMPLATE)
        la1 = os.getloadavg()[0]
        ok = p.returncode == 0 and os.path.exists(mp4)
        row = {'config': name, 'gl': gl, 'flags': extra, 'frames': nf, 'ok': ok, 'wall_s': secs, 'wall_s_per_frame': round(secs / nf, 3),
               'lock_wait_s': wait, 'load1_start_end': [round(la0, 2), round(la1, 2)], 'mp4_bytes': os.path.getsize(mp4) if ok else None}
        if not ok:
            row['error'] = (p.stderr or p.stdout)[-400:]
        res['runs'].append(row)
        print(json.dumps(row), flush=True)
        row['_mp4'] = mp4 if ok else None
        json.dump(res, open(os.path.join(a.out, 'bench.json'), 'w'), indent=1)
    ref = next((r['_mp4'] for r in res['runs'] if r['config'] == REF and r['_mp4']), None)
    for r in res['runs']:
        if ref and r['_mp4'] and r['frames'] > 1 and r['_mp4'] != ref:
            r['ssim_vs_' + REF.replace(' ', '_')] = ssim(r['_mp4'], ref)
    for r in res['runs']:
        mp = r.pop('_mp4', None)
        if mp and not a.keep and os.path.exists(mp):
            os.remove(mp)
    one = {r['gl']: r['wall_s'] for r in res['runs'] if r['frames'] == 1 and r['ok']}
    for r in res['runs']:
        if r['ok'] and r['frames'] > 1 and r['gl'] in one:
            r['marginal_s_per_frame'] = round((r['wall_s'] - one[r['gl']]) / (r['frames'] - 1), 3)
    json.dump(res, open(os.path.join(a.out, 'bench.json'), 'w'), indent=1)
    shutil.rmtree(bundle, ignore_errors=True)


if __name__ == '__main__':
    main()
