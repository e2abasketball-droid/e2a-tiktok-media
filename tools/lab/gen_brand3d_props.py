#!/usr/bin/env python3
"""E2A Lab D02: props for the LabBrand3D composition = one validated play + one brand config. No per-client code.
  python3 -I tools/lab/gen_brand3d_props.py <brand.json> <crest staticFile path> <out_props.json> [--play horns-rp-a-help]
  [--smart-camera [--smart-subjects ball,handler,receiver,rim,O5] [--smart-action kickout]]  (opt-in, Lab Project 05)
  [--camera-json keys.json]  (opt-in: use these episode camera keys as they are, e.g. for A/B comparisons)
The play is used AS IS from template/tactical/plays (validated canonical file); only render options are added."""
import argparse, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# render options of the current premium 3D look (same set as the Studio V4/V5 3D plates); motion/realism only, no tactics
PREMIUM = {'turnSteps': True, 'turnStepsThr': 0.3, 'turnStepsAccel': 1.2, 'noCeiling': True, 'calmArms': True, 'squareUp': True,
           'catchV2': 2, 'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True, 'motionTune': {'capLeg': 0.93},
           'garment': 'straps', 'v33look': 2, 'v33arms2': True, 'v33shotRecover': 'relaxed', 'v33pivotRate': True, 'v33faceUp': True,
           'v33dribbleVar': True, 'v33autoClip': False, 'dribbleGuard': True,
           'look2': {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92}}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('brand'); ap.add_argument('crest'); ap.add_argument('out')
    ap.add_argument('--play', default='horns-rp-a-help'); ap.add_argument('--t0', type=float, default=2.2)
    ap.add_argument('--t1', type=float, default=10.3); ap.add_argument('--dur', type=float, default=8.6)
    ap.add_argument('--kick', type=float, default=8.2, help='play time of the decisive pass')
    ap.add_argument('--pan-x', type=float, default=2.8, help='camera target x after the pass (m)')
    ap.add_argument('--title', default='Read the help'); ap.add_argument('--kicker', default='Horns · roll and pop')
    ap.add_argument('--smart-camera', action='store_true', help='opt-in: solve the camera with tools/lab/camera/smart_camera.py')
    ap.add_argument('--smart-subjects', default='ball,handler,receiver,rim', help='required subjects for --smart-camera')
    ap.add_argument('--smart-action', default='kickout'); ap.add_argument('--camera-json', help='opt-in: camera keys file')
    a = ap.parse_args()
    brand = json.load(open(a.brand))
    play = json.load(open(os.path.join(ROOT, 'template/tactical/plays', a.play + '.json')))
    play.update(PREMIUM)
    # portrait cannot hold the whole half court at a readable size, so the camera starts centred on the horns set and
    # pans (no zoom) to the side of the kick-out before the pass: the shooter and the rim stay in frame through the shot.
    # (first render pushed in and lost the shooter; a static wide shot made players too small)
    kick = a.dur * (a.kick - a.t0) / (a.t1 - a.t0)
    c0 = {'type': 'orbit', 'target': [0, 6.2, 0.6], 'dist': 19.5, 'pitch': 56, 'yaw': 0, 'fov': 44}
    c1 = {'type': 'orbit', 'target': [a.pan_x, 5.8, 0.6], 'dist': 19.0, 'pitch': 55, 'yaw': 0, 'fov': 44}
    cam = [{'at': 0, 'rig': c0}, {'at': max(0.5, kick - 1.6), 'rig': c0}, {'at': kick + 0.4, 'rig': c1, 'ease': 'inOut'}, {'at': a.dur, 'rig': c1}]
    if a.camera_json:
        cam = json.load(open(a.camera_json))
        cam = cam['keys'] if isinstance(cam, dict) else cam
    elif a.smart_camera:
        import sys
        sys.path.insert(0, os.path.join(ROOT, 'tools', 'lab', 'camera'))
        from smart_camera import solve
        # the title block of LabBrand3D (top 260-480 px) is on screen until 3.9 s: keep subjects below it
        r = solve(a.play, a.t0, a.t1, a.dur, '9:16', a.smart_action, a.smart_subjects, title_until=3.9)
        cam = r['keys']
        print('smart camera', r['chosen'], 'out-of-safe %', r['report']['pct_out_safe'])
    # 2026-12-20 Lab P10 (opt-in): brand.v2.accent_weight adds max 2 tactical overlays (Visual Standard v1) in the
    # identity accent: a ring on the screener-roller O5 and the kick-out pass lane O1 -> O4 (horns plays). Weight changes
    # ring style and lane width. Without v2.accent_weight the shot keeps ov3 = [] as before.
    ov3 = []
    aw = (brand.get('v2') or {}).get('accent_weight')
    if aw and a.play.startswith('horns'):
        acc = brand['secondary']  # the accent of every identity (silver, orange, royal blue, volt): readable on wood
        ring = {'light': {'lite': True, 'size': 1.0}, 'regular': {'size': 1.0}, 'bold': {'size': 1.25, 'pulse': True}}[aw]
        lane_w = {'light': 1.0, 'regular': 1.3, 'bold': 1.7}[aw]
        ov3 = [{'from': 0.8, 'to': max(1.0, kick - 0.2), 'type': 'ring', 'player': 'O5', 'color': acc, **ring},
               {'from': max(0.5, kick - 0.9), 'to': kick + 1.4, 'type': 'passLane', 'src': 'O1', 'dst': 'O4', 'color': acc, 'travel': 0.6, 'dstAt': a.kick, 'w': lane_w}]
    ep = {'id': f"lab-d02-{brand['client_id'].lower()}-{a.play}", 'title': f"LAB D02 white-label 3D | {brand['name']}", 'fps': 30,
          'voice': 'bhbs/silence.wav', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': 'game', 'athleteRenderer': 'v33',
          'subtitleStyle': 'white', 'noSubtitles': True, 'words': [{'text': '', 'start': 0, 'end': a.dur}], 'subtitleGroups': [1],
          'subtitleHide': [[0, a.dur]], 'keywords': [], 'gradeBottom': 0.1, 'look2': PREMIUM['look2'],
          'shots': [{'id': 's0', 'name': 'single branded wide', 'at': 0.0, 'play': 'A', 'remap': [[0, a.t0], [a.dur, a.t1]],
                     'camera': cam, 'ov3': ov3, 'screen': [], 'sfx': []}],
          'plays': {'A': play}}
    json.dump({'episode': ep, 'brand': brand, 'crest': a.crest, 'title': a.title, 'kicker': a.kicker}, open(a.out, 'w'))
    print(a.out, ep['id'], f"{a.dur}s")

if __name__ == '__main__':
    main()
