#!/usr/bin/env python3
"""Props for the integration demo comp IntegDemo (template/src/lab/integ/entry.tsx).

The episode goes through the REAL Tactical3D composition with the two opt-in Lab switches:
  episode.stableOverlays = True  (overlay stability, docs/innovation-lab/overlay-stability)
  shot.vi = {layers: [...]}       (Visual Intelligence hook, docs/innovation-lab/INTEGRATION.md)
plus optional screen-space MG callouts anchored to a 3D player (template/src/lab/project3d.ts).

  python3 tools/lab/integ/gen_integ_props.py OUT_DIR      # writes vi_right.props.json, vi_wrong.props.json, mg_wrong.props.json
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PLAYS = os.path.join(ROOT, 'template', 'tactical', 'plays')

PT0, PT1, DUR = 1.6, 5.0, 3.6          # play 1.6 -> 5.0 s shown in 3.6 s (rate 0.944): split set, kick, catch, closeout
CAM = [{'at': 0, 'rig': {'type': 'orbit', 'target': {'follow': ['X3', 'X4', 'O3', 'O4'], 'z': 0.5, 'offset': [-0.9, 0.0]},
                         'dist': 19.5, 'pitch': 55, 'yaw': 0, 'fov': 45}}]   # = the VI gallery camera of still 02 (LOW MAN was clipped)


def load(pid):
    with open(os.path.join(PLAYS, pid + '.json')) as f:
        return json.load(f)


def frame_of_play_time(pt, fps=30):
    """composition frame where the (linear) remap shows play time pt"""
    return round((pt - PT0) / (PT1 - PT0) * DUR * fps)


def episode(pid, layers, vi=True):
    shot = {'id': 's1', 'at': 0, 'name': 'vi', 'play': pid, 'remap': [[0, PT0], [DUR, PT1]], 'camera': CAM, 'ov3': [],
            'env': 'cinema', 'athleteRenderer': 'v33'}
    if vi:
        shot['vi'] = {'layers': layers, 'scale': 1.3}
    return {'id': f'integ-{pid}', 'title': 'integration demo', 'fps': 30, 'voice': 'hidden-layup/voice.wav',
            'words': [{'text': 'vi', 'start': 0, 'end': DUR}], 'tail': 0, 'plays': {pid: load(pid)}, 'shots': [shot],
            'noSubtitles': True, 'stableOverlays': True, 'env': 'cinema', 'athleteRenderer': 'v33'}


def main(out):
    os.makedirs(out, exist_ok=True)
    layers = ['roles', 'closeout', 'shot']
    jobs = {
        'vi_right': {'episode': episode('lab-lm-right', layers)},
        'vi_wrong': {'episode': episode('lab-lm-wrong', layers)},
        # MG callout anchored to O3 (the open shooter in the wrong rotation), VI off: screen-space library on a 3D player
        'mg_wrong': {'episode': episode('lab-lm-wrong', [], vi=False),
                     'mg': [{'kind': 'open', 'player': 'O3', 'from': round((3.3 - PT0) / (PT1 - PT0) * DUR, 3), 'dur': 2.0, 'label': 'OPEN'}]},
    }
    for k, v in jobs.items():
        with open(os.path.join(out, k + '.props.json'), 'w') as f:
            json.dump(v, f)
    marks = load('lab-lm-right')['marks']
    info = {'frames': round(DUR * 30), 'lowman_frame': frame_of_play_time(marks['SPLIT_SET'] + 0.15),
            'closeout_frame': frame_of_play_time(marks['WING_CATCH'] - 0.35), 'mg_frame': frame_of_play_time(4.12)}
    print(json.dumps(info))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/lab/integ/props')
