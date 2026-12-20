#!/usr/bin/env python3
"""E2A Innovation Lab S2 - TEAM B vis3: props for the VIS3Lab composition (template/src/lab/vis3/entry.tsx).

    python3 tools/lab/vis3_gallery.py OUT_DIR [name-filter]   # OUT_DIR/<name>.json + jobs.txt
Each job = one still: one play, one REAL play time, one camera, one layer (or two) and one visual treatment (A/B/C).
The graphics are computed at render time by template/src/lab/vis3/{space,layers}.ts from the play's positions/velocities;
this script only chooses play, time, camera, layer and variant.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLAYS = os.path.join(ROOT, 'template', 'tactical', 'plays')


def play(pid):
    with open(os.path.join(PLAYS, pid + '.json')) as f:
        return json.load(f)


def overhead(target, dist=18.0, fov=46, yaw=0):
    """near top-down (pitch 14 deg from straight down), basket up: the tactical board view"""
    return [{'at': 0, 'rig': {'type': 'orbit', 'target': [target[0], target[1], 0.0], 'dist': dist, 'pitch': 14, 'yaw': yaw, 'fov': fov}}]


def low(target, dist=13.0, yaw=0, fov=50, pitch=74):
    """player height: camera ~2.4 m above the floor behind the action (what a broadcast / reel close shot sees)"""
    return [{'at': 0, 'rig': {'type': 'orbit', 'target': [target[0], target[1], 1.0], 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}}]


def mobile(target, dist=19, pitch=52, yaw=0, fov=48):
    """the Mobile-First reel camera (between the two)"""
    return [{'at': 0, 'rig': {'type': 'orbit', 'target': [target[0], target[1], 0.5], 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}}]


# concept -> (play, mark, dt, layer, extra, centre of interest, low-camera centre)
CONCEPTS = {
    'space': ('horns-rp-a-help', 'decision', 0.0, ['space'], {}, (0.8, 5.2), (1.2, 2.5)),
    'spot': ('veer2-switch', 'o1_reads_switch', 0.0, ['spotlight'], {'spot': {'player': 'O1', 'r': 1.5}}, (-1.5, 6.0), (-1.5, 4.5)),
    'sup': ('horns-rp-a-help', 'decision', 0.15, ['superiority'], {}, (1.0, 4.6), (1.2, 2.5)),
    'cones': ('lab-lm-wrong', 'PASS_WING', 0.05, ['cones'], {'focus': ['X2', 'X3', 'X4']}, (0.5, 4.5), (1.0, 2.2)),
}
VAR_NAME = {
    'space': {'A': 'floor glow', 'B': 'contour lines', 'C': 'dot field'},
    'spot': {'A': 'floor dim', 'B': 'screen vignette', 'C': 'dim + ring + light shaft'},
    'sup': {'A': 'soft bubble', 'B': 'links + rings', 'C': 'rings + big numeral'},
    'cones': {'A': 'filled sector', 'B': 'outline arc', 'C': 'gradient fan'},
}
LAYER_KEY = {'space': 'space', 'spot': 'spotlight', 'sup': 'superiority', 'cones': 'cones'}

# single-treatment showcase stills of the other layers (mobile camera)
SHOWCASE = [
    ('L01_mismatch_veer2', 'veer2-switch', 'o1_reads_switch', 0.4, ['mismatch'], {}, (-0.5, 4.5)),
    ('L02_gauge_window_chicagoB', 'chicago-b-backdoor', 'catch', -0.2, ['window'], {}, (-1.5, 3.2)),
    ('L03_wedge_chicagoB', 'chicago-b-backdoor', 'pindown', 0.45, ['wedge'], {}, (-3.0, 4.0)),
    ('L04_cut_space_chicagoB', 'chicago-b-backdoor', 'pass', 0.15, ['cut'], {}, (-1.5, 3.5)),
    ('L05_error_helplate_chicagoV3', 'chicago-v3-trail-drive', 'corner', 0.6, ['error'], {}, (0.0, 3.0)),
    ('L06_gauge_switch', 'veer2-switch', 'o1_reads_switch', 0.4, ['gauge'], {'pair': ['O1', 'X5']}, (-0.5, 5.0)),
    ('L07_space_plus_sup', 'horns-rp-a-help', 'decision', 0.15, ['space', 'superiority'], {}, (1.0, 4.6)),
]


def jobs():
    out = []
    for c, (pid, mk, dt, layers, extra, ctr, lctr) in CONCEPTS.items():
        p = play(pid)
        t = round(p['marks'][mk] + dt, 3)
        for camname, cam in (('top', overhead(ctr)), ('low', low(lctr))):   # baseline (no layer) for the phone metric
            out.append((f'C_{c}_0_{camname}', {'play': p, 't0': t, 't1': t, 'rate': 1, 'cams': cam, 'layers': []}, f'{c} baseline / {camname}'))
        for v in 'ABC':
            for camname, cam in (('top', overhead(ctr)), ('low', low(lctr))):
                out.append((f'C_{c}_{v}_{camname}', {'play': p, 't0': t, 't1': t, 'rate': 1, 'cams': cam, 'layers': layers,
                            'variant': {LAYER_KEY[c]: v}, **extra}, f'{c} {v} {VAR_NAME[c][v]} / {camname}'))
    for name, pid, mk, dt, layers, extra, ctr in SHOWCASE:
        p = play(pid)
        t = round(p['marks'][mk] + dt, 3)
        out.append((name, {'play': p, 't0': t, 't1': t, 'rate': 1, 'cams': mobile(ctr), 'layers': layers, **extra}, ' + '.join(layers)))
    return out


def main(out, filt=None):
    os.makedirs(out, exist_ok=True)
    lines = []
    for name, props, desc in jobs():
        if filt and not any(x in name for x in filt.split(',')):
            continue
        path = os.path.join(out, name + '.json')
        with open(path, 'w') as f:
            json.dump(props, f)
        lines.append(f'{name}\t{path}\t{props["play"]["id"]}\t{props["t0"]}\t{desc}')
    plays, gj = {}, []
    for name, props, desc in jobs():
        if filt and not any(x in name for x in filt.split(',')):
            continue
        plays[props['play']['id']] = props['play']
        gj.append({**{k: v for k, v in props.items() if k != 'play'}, 'playId': props['play']['id']})
    with open(os.path.join(out, 'gallery.json'), 'w') as f:
        json.dump({'plays': plays, 'jobs': gj}, f)   # VIS3Gallery: frame i = job i (same order as jobs.txt)
    with open(os.path.join(out, 'jobs.txt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print(f'{len(lines)} jobs -> {out}/jobs.txt')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
