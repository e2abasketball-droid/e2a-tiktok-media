#!/usr/bin/env python3
"""E2A Innovation Lab - Visual Intelligence Wave C (vi2) gallery: each NEW concept on a real play at the SAME frame from two
cameras (overhead + player height) to show the graphics are court-anchored and camera-stable, plus label de-overlap and
the max-2-overlays budget (before / after).

    python3 tools/lab/vi2_gallery.py OUT_DIR       # OUT_DIR/gallery.props.json (VIGallery: frame i = still i), jobs.txt
    cd template && npx remotion bundle src/lab/vi/entry.tsx --out-dir /tmp/lab/vi2/bundle
    flock /tmp/lab/render.lock npx remotion render /tmp/lab/vi2/bundle VIGallery OUT --sequence --image-format=jpeg \
      --props=OUT_DIR/gallery.props.json --gl=swangle --concurrency=2 --timeout=240000 --browser-executable=<headless shell>
The graphics are computed at render time by template/src/lab/vi/analytics2.ts (+ analytics.ts); this script only picks play,
time, camera and layers.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLAYS = os.path.join(ROOT, 'template', 'tactical', 'plays')


def play(pid):
    with open(os.path.join(PLAYS, pid + '.json')) as f:
        return json.load(f)


def cam(ids, kind, dx=0.0, dy=0.0, yaw=0):
    """orbit pitch is measured from the vertical: overhead = pitch 8 (near top-down); player = pitch 77 at 12.5 m (camera ~2.8 m
    high, just above head height: lower than that the floor graphics are edge-on and nothing can be read)"""
    tgt = {'follow': ids, 'z': 0.5 if kind == 'overhead' else 1.2, 'offset': [dx, dy]}
    rig = {'type': 'orbit', 'target': tgt, 'dist': 21 if kind == 'overhead' else 12.5, 'pitch': 8 if kind == 'overhead' else 77,
           'yaw': yaw, 'fov': 50 if kind == 'overhead' else 52}
    return [{'at': 0, 'rig': rig}]


# name, play, t, layers, title, sub, note, follow ids, extra
CONCEPTS = [
    ('01_screen', 'e2al4-drop-good', 2.2, ['screen'], 'Ball screen', 'Solid = screen set. Dashed ring = where it will be set.',
     'Detected: screener still (< 1 m/s) within 1.4 m of the handler\'s defender.', ['O1', 'O5', 'X1'], {}),
    ('02_pnr_drop', 'e2al4-drop-good', 3.13, ['pnr'], 'PnR coverage: drop', 'The big stays below the screen.',
     'deep = screener\'s defender 2.2 m nearer the rim than the screener at the go; never touches the ball.', ['O1', 'O5', 'X5'], {}),
    ('03_pnr_hedge', 'e2al4-hedge-good', 3.1, ['pnr'], 'PnR coverage: hedge', 'Steps up, then owes the recovery (dashed).',
     'Both defenders near the ball 0.87 s, handler pushed away from the screen.', ['O1', 'O5', 'X5'], {}),
    ('04_pnr_switch', 'e2al4-switch-good', 3.3, ['pnr'], 'PnR coverage: switch', 'New matchups, solid lines.',
     'X1 nearer the screener, X5 on the handler for 1.33 s = SWITCH.', ['O1', 'O5', 'X1', 'X5'], {}),
    ('05_pnr_ice', 'e2al4-ice-good', 3.0, ['pnr'], 'PnR coverage: ice', 'Top side denied, sent to the baseline.',
     'Side PnR, X1 0.77 m above the handler, handler moves away from the screen.', ['O1', 'O5', 'X1', 'X5'], {}),
    ('06_pnr_blitz', 'e2al4-blitz-good', 3.0, ['pnr'], 'PnR coverage: blitz', 'Two on the ball.',
     'Both defenders within 1.6 m of the handler for 1.0 s while he kept coming.', ['O1', 'X1', 'X5'], {}),
    ('07_spacing_static', 'e2al7-mid-static', 1.6, ['corners'], 'Spacing on the drive', 'Corners filled. One player stands.',
     'Rule checks: corners occupied, no crowding, off-ball players near the drive must move.', ['O1', 'O2', 'O5'], {}),
    ('08_rotation_xout', 'e2al9-xout', 3.6, ['rotations'], 'Rotation: X-out', 'Solid = he is already rotating.',
     'Sequence detected from the frames: X4 TAG > X3 X-OUT.', ['X3', 'O4', 'X4', 'O2'], {}),
    ('09_rotation_tag', 'horns-rp-a-help', 7.7, ['rotations'], 'Rotation: tag the roller', 'The low man bumps the roll.',
     'X4 leaves O4 to tag O5 in the paint (horns-rp-a-help).', ['X4', 'O5', 'O4'], {}),
]
# before / after pairs (same camera): label de-overlap and the max-2 overlay budget
PAIRS = [
    ('10_labels', 'e2al4-hedge-good', 4.3, ['roles', 'rotations', 'pnr', 'screen'], 'Label de-overlap',
     ['X3', 'X5', 'O5', 'O1'], [{'deoverlap': False}, {'deoverlap': True}], ['BEFORE: labels clamped one by one', 'AFTER: de-overlap pass']),
    ('11_budget', 'e2al4-hedge-good', 3.2, ['screen', 'pnr', 'roles', 'rotations', 'lanes', 'attention', 'corners'], 'Max 2 overlays',
     ['O1', 'O5', 'X5', 'X1'], [{}, {'budget': 2}], ['BEFORE: 7 layers requested, all drawn', 'AFTER: budget picks 2 by priority']),
]


def main(out):
    os.makedirs(out, exist_ok=True)
    jobs, lines = [], []
    def add(name, pid, t, layers, cams, title, sub, note, extra):
        p = play(pid)
        props = {'play': p, 't0': t, 't1': t, 'rate': 1, 'cams': cams, 'layers': layers, 'title': title, 'sub': sub, 'note': note,
                 'scale': 1.3, **extra}
        jobs.append(props)
        lines.append(f'{len(jobs) - 1:02d}\t{name}\t{pid}\t{t}\t{",".join(layers)}\t{json.dumps(extra)}')
    for name, pid, t, layers, title, sub, note, ids, extra in CONCEPTS:
        add(name + '_A_overhead', pid, t, layers, cam(ids, 'overhead'), title, sub + ' (overhead)', note, {'deoverlap': True, **extra})
        add(name + '_B_player', pid, t, layers, cam(ids, 'player', yaw=0), title, sub + ' (player height)', note, {'deoverlap': True, **extra})
    for name, pid, t, layers, title, ids, extras, subs in PAIRS:
        for tag, ex, sub in zip(['before', 'after'], extras, subs):
            add(f'{name}_{tag}', pid, t, layers, [{'at': 0, 'rig': {'type': 'orbit', 'target': {'follow': ids, 'z': 0.5}, 'dist': 17, 'pitch': 55, 'yaw': 0, 'fov': 50}}],
                title, sub, 'Same play, same frame, same camera.', ex)
    with open(os.path.join(out, 'gallery.props.json'), 'w') as f:
        json.dump({'jobs': jobs}, f)
    with open(os.path.join(out, 'jobs.txt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print(f'{len(jobs)} jobs -> {out}/jobs.txt')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/lab/vi2/props')
