#!/usr/bin/env python3
"""E2A Innovation Lab - Visual Intelligence 2.0 gallery: props for the VILab3D composition (src/lab/vi/entry.tsx).

    python3 tools/lab/vi_gallery.py OUT_DIR   # OUT_DIR/<name>.props.json (VILab3D), gallery.props.json (VIGallery), jobs.txt
    cd template && npx remotion bundle src/lab/vi/entry.tsx --out-dir /tmp/lab/vi3d/bundle
    flock /tmp/lab/render.lock npx remotion render /tmp/lab/vi3d/bundle VIGallery OUT --sequence --image-format=png \
      --props=OUT_DIR/gallery.props.json --gl=swangle --concurrency=2 --timeout=240000 --browser-executable=<headless shell>
Each job = one still of ONE system (one visual idea at a time) on a real play at a real play time. The graphics are computed
by template/src/lab/vi/analytics.ts at render time; this script only chooses play, time, camera and layer.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLAYS = os.path.join(ROOT, 'template', 'tactical', 'plays')


def play(pid):
    with open(os.path.join(PLAYS, pid + '.json')) as f:
        return json.load(f)


def orbit(target, dist=17.5, pitch=48, yaw=0, fov=38):
    return [{'at': 0, 'rig': {'type': 'orbit', 'target': target, 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}}]


def follow(ids, dist=15.0, pitch=55, yaw=0, fov=45, dx=0.0, dy=0.0):
    """camera centred on the players the system is about (engine follow target = their smoothed centroid)"""
    return [{'at': 0, 'rig': {'type': 'orbit', 'target': {'follow': ids, 'z': 0.5, 'offset': [dx, dy]}, 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}}]


# framed with /tmp fit search: every player (feet and head) inside x 50..1030, y 520..1650 px of the 1080x1920 frame
CAM_A = orbit([0.0, 5.5, 0.5], dist=23, pitch=60, yaw=0, fov=55)    # basket up, behind the offence (Mobile-First standard)
CAM_B = orbit([0.0, 4.6, 0.5], dist=26, pitch=50, yaw=28, fov=55)   # second angle for the anchoring check

JOBS = [
    # name, play, mark/time, layers, title, sub, note, cam, extra
    ('01_lanes_horns', 'horns-rp-a-help', ('kickOut', -0.15), ['lanes'], 'Passing lanes',
     'Solid = the pass he makes. Dashed = the options.',
     'OPEN / RISKY / CAN BE PICKED from defender distance to the lane + closing speed vs ball arrival time.', follow(['O1', 'O4', 'O5'], 21, dx=0.9), {}),
    ('02_roles_lm_right', 'lab-lm-right', ('SPLIT_SET', 0.15), ['roles'], 'Rotation roles',
     'Low man helps. The split guards two.', 'Roles computed from positions relative to ball, rim and matchups.', follow(['X3', 'X4', 'O3', 'O4'], 19.5, dx=-0.9), {}),
    ('02b_roles_lm_right_camB', 'lab-lm-right', ('SPLIT_SET', 0.15), ['roles'], 'Rotation roles',
     'Same frame, second camera: still anchored.', 'World-space floor graphics: they stay on the players from any angle.', follow(['X3', 'X4', 'O3', 'O4'], 21, pitch=48, yaw=-30), {}),
    ('03_guess_lm_wrong', 'lab-lm-wrong', ('PASS_WING', -0.08), ['roles'], 'The guess',
     'He leaves the split before the pass.', 'GUESS = running at the helper\'s man while the ball is still held.', follow(['X3', 'X4', 'O3', 'O4'], 19.5, dx=-0.9), {}),
    ('04_advantage_lm', 'lab-lm-right', ('SPLIT_SET', 0.15), ['advantage'], 'Two shooters, one defender',
     '2 v 1 behind the help.', 'Weak-side attackers vs weak-side defenders not committed to the ball.', follow(['X3', 'O3', 'O4'], 14), {}),
    ('05_closeout_lm_right', 'lab-lm-right', ('WING_CATCH', -0.35), ['closeout'], 'Closeout in time',
     'He leaves on the pass.', 'Time to contest = reaction + acceleration to 6.5 m/s, vs catch + 0.5 s.', follow(['X3', 'O3'], 12.5), {}),
    ('06_closeout_lm_wrong', 'lab-lm-wrong', ('WING_CATCH', -0.35), ['closeout'], 'Closeout too late',
     'He guessed the corner.', 'Same model, same moment: red = the contest cannot arrive in time.', follow(['X3', 'O3'], 12.5), {}),
    ('07_shot_horns', 'horns-rp-a-help', ('popRelease', -0.05), ['shot'], 'Shot window',
     'Geometry, not a probability.', 'Ring radius = nearest defender distance. Status from distance + closing speed.', follow(['O4', 'X4'], 13), {}),
    ('08_attention_lm_wrong', 'lab-lm-wrong', ('PASS_WING', 0.05), ['attention'], 'Body orientation',
     'Where the hips point. Not where the eyes look.', 'Cone = +/-75 deg around the body heading. Gold: ball and man inside. Red: ball outside.', follow(['X3', 'X4', 'O2'], 22, dx=0.8),
     {'focus': ['X3', 'X4', 'X2']}),
    ('09_spacing_spain', 'spain-d-drop', ('ballscreen', 0.3), ['spacing', 'drive'], 'Spacing',
     'Crowded pairs and open driving lanes.', 'Pairs < 2.8 m flagged. Driving lane open if no defender within 1.2 m.', follow(['O1', 'O5', 'X5'], 13), {}),
]


def main(out):
    os.makedirs(out, exist_ok=True)
    jobs, gallery = [], []
    for name, pid, (mk, dt), layers, title, sub, note, cam, extra in JOBS:
        p = play(pid)
        t = round(p['marks'][mk] + dt, 3)
        props = {'play': p, 't0': t, 't1': t, 'rate': 1, 'cams': cam, 'layers': layers, 'title': title, 'sub': sub, 'note': note, **extra}
        path = os.path.join(out, name + '.props.json')
        with open(path, 'w') as f:
            json.dump(props, f)
        gallery.append(props)
        jobs.append(f'{name}\t{path}\t{pid}\t{t}\t{",".join(layers)}')
    with open(os.path.join(out, 'gallery.props.json'), 'w') as f:
        json.dump({'jobs': gallery}, f)   # VIGallery: frame i = job i (one render for every still)
    with open(os.path.join(out, 'jobs.txt'), 'w') as f:
        f.write('\n'.join(jobs) + '\n')
    print(f'{len(jobs)} jobs -> {out}/jobs.txt')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/lab/vi3d/props')
