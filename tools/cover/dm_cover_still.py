#!/usr/bin/env python3
"""E2A Defensive Masterclass cover template, stage 1: clean 3D still (2026-12-02).

Builds a one-shot props file from an episode's props (same plays, same V2 athleteFix look), with NO overlays,
NO subtitles, NO screen text, a frozen play time and a cover camera, then renders `npx remotion still` for every
candidate in a cover config. With "matte": true it also renders the same frame with athleteFix.matte (no court,
pure green background), which stage 2 (dm_cover_compose.py) turns into the player mask for the depth-of-field.

Usage (from template/):
  python3 ../tools/cover/dm_cover_still.py ../tools/cover/configs/dm-part01.json --out <dir> [--only <name>]
Config keys: episode_props, composition, bundle, candidates[{name, play, t, follow?, z, dist, pitch, yaw, fov,
scale?, matte?}].
"""
import argparse, copy, json, os, subprocess, sys

HEADLESS = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('config'); ap.add_argument('--out', required=True); ap.add_argument('--only')
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    os.makedirs(a.out, exist_ok=True)
    src = json.load(open(cfg['episode_props']))
    for c in cfg['candidates']:
        if a.only and c['name'] != a.only:
            continue
        ep = copy.deepcopy(src['episode'])
        end = ep['words'][-1]['end'] + ep['tail']
        ep['subtitleHide'] = [[0, end + 1]]
        ep['gradeBottom'] = c.get('gradeBottom', 0.0)
        ep['shots'] = [{
            'id': 'cover', 'scene': 'COVER', 'name': 'cover still', 'at': 0.0, 'play': c['play'],
            'remap': [[0, c['t']], [end, c['t']]],
            'camera': [{'at': 0, 'rig': {'type': 'orbit', 'target': {'follow': c.get('follow', ['X1', 'O1']), 'z': c['z'], 'window': 0.45},
                                          'dist': c['dist'], 'pitch': c['pitch'], 'yaw': c['yaw'], 'fov': c['fov']}}],
            'ov3': [], 'screen': [], 'transition': 'cut'}]
        for matte in ([False, True] if c.get('matte', cfg.get('matte', False)) else [False]):
            ep['athleteFix'] = {**(ep.get('athleteFix') or {}), 'matte': matte}
            tag = c['name'] + ('-matte' if matte else '')
            pp = os.path.join(a.out, f'props-{tag}.json')
            json.dump({'episode': ep}, open(pp, 'w'))
            png = os.path.join(a.out, f'still-{tag}.png')
            cmd = ['npx', 'remotion', 'still', cfg['bundle'], cfg['composition'], png, f'--props={pp}', '--frame=20',
                   '--gl=swangle', f'--browser-executable={HEADLESS}', '--timeout=240000', '--image-format=png', f"--scale={c.get('scale', 1)}"]
            print('remotion still', tag, flush=True)
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode:
                print(r.stdout[-1500:], r.stderr[-1500:]); sys.exit(1)
            print('  ->', png)


if __name__ == '__main__':
    main()
