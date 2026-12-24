#!/usr/bin/env python3
"""E2A Lab S2 / real3d - end-to-end demo builder with a SYNTHETIC STAND-IN PLATE (no authorised own footage with visible
FIBA landmarks yet: see docs/innovation-lab/research/A-pose-estimation.md and the real3d README).

    python3 -I tools/lab/real3d/build_demo.py --work /tmp/lab/real3d/demo [--plate-url http://127.0.0.1:8765/plate.mp4]

Steps (all outputs in --work, never in the repo):
 1. ground-truth play  = text2play(description) -> board_to_play + validators          (the "real game" we pretend to film)
 2. plate camera       = elevated handheld-like camera (stand height, slight roll)         (the "phone")
 3. operator clicks    = landmarks + feet projected through the TRUE camera + pixel noise (seeded; a human clicks the same)
 4. calibrate.solve    -> solved camera, reprojection error; compare with the truth (fov, position, angles)
 5. calibrate.snapshot -> players on the court; error vs the true positions at the freeze
 6. calibrate.reconstruct (measured start + coach continuation) -> validated play
 7. props for Real3DPlate (plate render) and Real3D (final composition)
"""
import argparse
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'bbintel'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'playbook'))
import calibrate as cal  # noqa: E402

GT_TEXT = ('1 has the ball at the top. 2 is in the right corner. 3 is on the left wing. 4 is in the left corner. 5 is at the right block. '
           '1 dribbles to the left slot. 5 sets a ball screen for 1. 1 uses the screen and passes to 2.')
CONTINUATION = '5 sets a ball screen for 1. 1 uses the screen and passes to 2.'
PLATE_CAM = {'pos': [1.2, 20.0, 7.0], 'target': [0.9, 4.6, 0.0], 'up': [0, 0, 1], 'fov': 70.0, 'roll': -1.8}
W, H = 1080, 1920
T_FREEZE, PLATE_IN, PLATE_OUT = 3.6, 1.8, 5.3      # ground-truth play seconds
CLICK_PX, FOOT_PX = 2.0, 4.0                        # operator noise (sigma, pixels at 1080x1920)
LM_NAMES = ['lane_baseline_left', 'lane_baseline_right', 'lane_ft_left', 'lane_ft_right', 'ft_circle_top', 'three_top',
            'three_break_left', 'three_break_right', 'baseline_corner_left', 'baseline_corner_right', 'three_baseline_left', 'three_baseline_right']


def frames_at(play_path, t, work):
    import board_to_play as b2p
    out = os.path.join(work, 'dump.json')
    b2p.dump_frames(play_path, out, hz=30)
    d = json.load(open(out))
    fr = d['frames'] if isinstance(d, dict) else d
    return min(fr, key=lambda f: abs(f['t'] - t))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', default='/tmp/lab/real3d/demo')
    ap.add_argument('--plate-url', default='http://127.0.0.1:8765/plate.mp4')
    ap.add_argument('--seed', type=int, default=7)
    a = ap.parse_args(argv)
    os.makedirs(a.work, exist_ok=True)
    import text2play as t2p
    import board_to_play as b2p
    rng = np.random.default_rng(a.seed)

    # 1 ground truth
    gt_dir = os.path.join(a.work, 'gt')
    pb = t2p.text_to_board(GT_TEXT, play_id='lab-real3d-gt', name='real3d ground truth (synthetic game)')
    rep = b2p.convert(pb, gt_dir)
    br = rep['branches'][0]
    print(f"[1] ground truth {br['id']}: validators {'PASS' if br['ok'] else 'FAIL'}")
    if not br['ok']:
        return 1
    gt_path = br['path']
    gt = json.load(open(gt_path))
    fr = frames_at(gt_path, T_FREEZE, a.work)
    truth = {pid: v[:2] for pid, v in fr['P'].items()}

    # 2-3 synthetic operator clicks through the TRUE plate camera
    P = np.array([[*cal.LANDMARKS[n], 0.0] for n in LM_NAMES])
    uv, depth = cal.project_cam3(PLATE_CAM, P, W, H)
    vis = [(n, p) for n, p, z in zip(LM_NAMES, uv, depth) if z > 0 and 20 < p[0] < W - 20 and 20 < p[1] < H - 20]
    lm = {'schema': 'e2a.real3d.landmarks/v1', 'image': {'w': W, 'h': H}, 'source': 'SYNTHETIC operator clicks (true camera + noise)',
          'points': [{'name': n, 'px': [round(float(p[0] + rng.normal(0, CLICK_PX)), 1), round(float(p[1] + rng.normal(0, CLICK_PX)), 1)]} for n, p in vis]}
    json.dump(lm, open(os.path.join(a.work, 'landmarks.json'), 'w'), indent=1)
    ids = sorted(truth)
    fuv, fd = cal.project_cam3(PLATE_CAM, np.array([[*truth[i], 0.0] for i in ids]), W, H)
    players = {'schema': 'e2a.real3d.players/v1', 'image': {'w': W, 'h': H}, 'holder': fr.get('h') or 'O1',
               'players': [{'id': i, 'foot': [round(float(p[0] + rng.normal(0, FOOT_PX)), 1), round(float(p[1] + rng.normal(0, FOOT_PX)), 1)]}
                           for i, p in zip(ids, fuv)]}
    off = [i for i, p in zip(ids, fuv) if not (0 <= p[0] <= W and 0 <= p[1] <= H)]
    json.dump(players, open(os.path.join(a.work, 'players.json'), 'w'), indent=1)
    print(f"[3] {len(vis)} landmarks visible, {len(ids)} players clicked (off-frame: {off or 'none'})")
    if off:
        print('    players off-frame cannot be clicked: move the plate camera'); return 1

    # 4 solve + compare with the truth
    calib = cal.solve(lm)
    json.dump(calib, open(os.path.join(a.work, 'calib.json'), 'w'), indent=1)
    c = calib['cam']
    tcam = cal.cam3_from_pose(*cal.cam3_to_pose(PLATE_CAM, W, H), W, H)
    cam_err = {'pos_m': round(float(np.linalg.norm(np.array(c['pos']) - PLATE_CAM['pos'])), 3), 'fov_deg': round(c['fov'] - PLATE_CAM['fov'], 3),
               'yaw_deg': round(c['orbit']['yaw'] - tcam['orbit']['yaw'], 3), 'pitch_deg': round(c['orbit']['pitch'] - tcam['orbit']['pitch'], 3),
               'roll_deg': round(c['orbit']['roll'] - tcam['orbit']['roll'], 3)}
    print(f"[4] calib {calib['quality']} reproj rms {calib['reprojection']['camera_rms_px']} px max {calib['reprojection']['camera_max_px']} px; "
          f"camera error vs truth {cam_err}")

    # 5 snapshot vs truth
    snap = cal.snapshot(calib, players)
    json.dump(snap, open(os.path.join(a.work, 'snapshot.json'), 'w'), indent=1)
    perr = {p['id']: round(math.hypot(p['court'][0] - truth[p['id']][0], p['court'][1] - truth[p['id']][1]), 3) for p in snap['players']}
    print(f"[5] player floor error vs truth (m): median {np.median(list(perr.values())):.3f}, max {max(perr.values()):.3f}  {perr}")

    # 6 reconstruction
    rec = cal.reconstruct(snap, CONTINUATION, os.path.join(a.work, 'recon'), play_id='lab-real3d-recon')
    rb = rec['report']['branches'][0]
    print(f"[6] reconstruction text: {rec['text']}\n    validators {'PASS' if rb['ok'] else 'FAIL'} (structure {rb.get('structure_errors')}, "
          f"human_fail {rb.get('human_fail')}, test-play rc {rb.get('test_play', {}).get('rc')}, ball suite rc {rb.get('ball_suite', {}).get('rc')}); "
          f"start override vs snapped spot (m): {rec['start_override_m']}")
    rplay = json.load(open(rb['path']))

    # 7 props
    plate_props = {'play': gt, 't0': PLATE_IN, 't1': PLATE_OUT, 'cam': PLATE_CAM, 'env': 'practice'}
    json.dump(plate_props, open(os.path.join(a.work, 'plate_props.json'), 'w'))
    sp = {p['id']: p for p in snap['players']}
    tags = [{'id': i, 'court': sp[i]['court'], 'team': sp[i]['team'],
             **({'number': '1', 'name': 'BALL'} if i == 'O1' else {'number': '5', 'name': 'SCREEN'} if i == 'O5' else {'number': '2', 'name': 'CORNER'} if i == 'O2' else {})}
            for i in ids]
    seg = {'freeze': 1.8, 'lines': 2.0, 'dissolveIn': 4.8, 'fly': 5.4, 'back': 9.2, 'dissolveOut': 9.9, 'resume': 10.4, 'end': 12.0}
    props = {'plateSrc': a.plate_url, 'plateIn': 0.0, 'plateFreeze': round(T_FREEZE - PLATE_IN, 4),
             'calib': c['orbit'], 'tactical': {'target': [-1.0, 5.0, 0.0], 'dist': 19.0, 'pitch': 40.0, 'yaw': 0.0, 'fov': 55.0, 'roll': 0.0},
             'play': rplay, 'playEnd': round(min(rplay['duration'], 5.2), 3), 'tags': tags,
             'passLane': {'from': 'O1', 'to': 'O2'},     # max 2 tactical overlays (Visual Standard v1): tags + pass lane; openSpace optional
             'seg': seg, 'calibLabel': f"FREEZE · CALIBRATED ({calib['reprojection']['camera_rms_px']:.1f} PX)",
             'footer': 'PRIVATE — image authorisation pending · synthetic stand-in plate'}
    # the plate composition frame 0 = gt t PLATE_IN, so the live part shows gt [PLATE_IN, T_FREEZE] and resumes at T_FREEZE
    json.dump(props, open(os.path.join(a.work, 'real3d_props.json'), 'w'))
    metrics = {'calib': calib['reprojection'], 'quality': calib['quality'], 'camera_error_vs_truth': cam_err, 'player_error_m': perr,
               'player_error_median_m': float(np.median(list(perr.values()))), 'reconstruction_ok': rb['ok'], 'gt_ok': br['ok'],
               'noise_px': {'landmarks': CLICK_PX, 'feet': FOOT_PX}, 'seed': a.seed, 'landmarks_used': [n for n, _ in vis]}
    json.dump(metrics, open(os.path.join(a.work, 'metrics.json'), 'w'), indent=1)
    print('[7] props + metrics written to', a.work)
    return 0 if (rb['ok'] and calib['quality'] != 'FAIL') else 1


if __name__ == '__main__':
    sys.exit(main())
