#!/usr/bin/env python3
"""E2A Lab cine2: Tactical3D / Tactical3DLandscape props for camera previews (stills A/B, the planned-cut clip).
  python3 -I tools/lab/camera/preview_props.py --play stack-a-three --remap '[[0,1.2],[3.8,5.0]]' --camera keys.json out.json
  python3 -I tools/lab/camera/preview_props.py --plan plan.json out.json          (multi-shot episode from cut_planner.py)
The play is used AS IS (canonical file) + the premium render options of gen_brand3d_props.py; silent, no subtitles, no overlays."""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.dirname(HERE))
from gen_brand3d_props import PREMIUM  # noqa: E402


def build(play_id, shots, dur, env='game'):
    play = json.load(open(os.path.join(ROOT, 'template/tactical/plays', play_id + '.json')))
    play.update(PREMIUM)
    ep = {'id': f'lab-cine2-{play_id}', 'title': 'LAB cine2 camera preview', 'fps': 30, 'voice': 'bhbs/silence.wav', 'tail': 0.0,
          'autoSfx': False, 'pinV2': True, 'env': env, 'athleteRenderer': 'v33', 'subtitleStyle': 'white', 'noSubtitles': True,
          'words': [{'text': '', 'start': 0, 'end': dur}], 'subtitleGroups': [1], 'subtitleHide': [[0, dur]], 'keywords': [],
          'gradeBottom': 0.1, 'look2': PREMIUM['look2'],
          'shots': [{'ov3': [], 'screen': [], 'sfx': [], 'play': 'A', **s} for s in shots], 'plays': {'A': play}}
    return {'episode': ep}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--play'); ap.add_argument('--remap')
    ap.add_argument('--camera'); ap.add_argument('--plan')
    a = ap.parse_args()
    if a.plan:
        p = json.load(open(a.plan))
        props = build(p['play'], p['shots'], p['dur'])
    else:
        rm = json.loads(a.remap); cam = json.load(open(a.camera)); cam = cam['keys'] if isinstance(cam, dict) else cam
        props = build(a.play, [{'id': 's0', 'name': 'preview', 'at': 0, 'remap': rm, 'camera': cam}], rm[-1][0])
    json.dump(props, open(a.out, 'w'))
    print(a.out)


if __name__ == '__main__':
    main()
