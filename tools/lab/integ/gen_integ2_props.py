#!/usr/bin/env python3
"""Wave D integ2 demo props: the Wave C pieces together in ONE real Tactical3D episode, all opt-in.

  * cameras: tools/lab/camera/cut_planner.py on the play range (approved families only; the plan's `shots` go in as is)
  * shot.vi: VI layers incl. the Wave C vi2 `rotations`, with `budget` (max simultaneous layers) and `deoverlap` (screen-space
    label de-overlap) -> passed through Tactical3D to VI3D (template/src/t3d/Tactical3D.tsx, viFor)
  * episode.stableOverlays = True (overlay stability)
  * silent: voice = the existing bhbs/silence.wav (no new voice, no audio generation); render with --muted

  python3 -I tools/lab/integ/gen_integ2_props.py OUT_DIR [--play lab-lm-right-v2 --t0 1.9 --t1 5.9 --dur 4.0]
  -> OUT_DIR/plan.json, OUT_DIR/integ2.props.json (comp IntegDemo, entry template/src/lab/integ/entry.tsx)
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'camera'))
sys.path.insert(0, os.path.dirname(HERE))
import cut_planner as cp  # noqa: E402
from preview_props import build  # noqa: E402

VI = {'layers': ['rotations', 'closeout', 'roles'], 'budget': 2, 'deoverlap': True, 'scale': 1.3}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out'); ap.add_argument('--play', default='lab-lm-right-v2')
    ap.add_argument('--t0', type=float, default=1.9); ap.add_argument('--t1', type=float, default=5.9)
    ap.add_argument('--dur', type=float, default=4.0); ap.add_argument('--rim-optional', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    p = cp.plan(a.play, a.t0, a.t1, a.dur, rim_optional=a.rim_optional)
    json.dump(p, open(os.path.join(a.out, 'plan.json'), 'w'), indent=1)
    shots = [{**s, 'vi': dict(VI), 'env': 'cinema', 'athleteRenderer': 'v33'} for s in p['shots']]
    props = build(p['play'], shots, p['dur'], env='cinema')
    props['episode'].update({'id': 'lab-integ2-' + a.play, 'title': 'LAB integ2: cut planner + VI budget/deoverlap/rotations',
                             'stableOverlays': True})
    json.dump(props, open(os.path.join(a.out, 'integ2.props.json'), 'w'))
    print(json.dumps({'shots': [(s['id'], s['at'], s['dur'], s['family'], s.get('chosen', {}).get('yaw')) for s in p['plan']],
                      'checks_pass': p['checks']['pass'], 'frames': round(p['dur'] * 30)}))


if __name__ == '__main__':
    main()
