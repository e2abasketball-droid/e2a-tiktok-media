#!/usr/bin/env python3
"""Wave E integ3 demo props: integ2 (cut planner + shot.vi budget/deoverlap) + the two Wave E fixes, both opt-in:

  * shot.vi.ringFade = True   -> VI3D role / shot-window rings cross-fade on a state change (X4 LOW MAN -> RECOVER, no pop)
  * cut_planner vi_subjects   -> the defenders the active VI layers reference (low man, split, closeout defender...) are
                                 required camera subjects while their layer is on screen (same layers + budget as shot.vi)

  python3 -I tools/lab/integ/gen_integ3_props.py OUT_DIR [--play lab-lm-right-v2 --t0 1.9 --t1 5.9 --dur 4.0] [--no-vi-subjects]
  -> OUT_DIR/plan.json, OUT_DIR/integ3.props.json (comp IntegDemo, entry template/src/lab/integ/entry.tsx, render --muted)
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'camera'))
sys.path.insert(0, HERE)
import cut_planner as cp  # noqa: E402
from preview_props import build  # noqa: E402
from gen_integ2_props import VI as VI2  # noqa: E402

VI = {**VI2, 'ringFade': True}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out'); ap.add_argument('--play', default='lab-lm-right-v2')
    ap.add_argument('--t0', type=float, default=1.9); ap.add_argument('--t1', type=float, default=5.9)
    ap.add_argument('--dur', type=float, default=4.0); ap.add_argument('--no-vi-subjects', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    vis = None if a.no_vi_subjects else {'layers': VI['layers'], 'budget': VI.get('budget')}
    p = cp.plan(a.play, a.t0, a.t1, a.dur, vi_subjects=vis)
    json.dump(p, open(os.path.join(a.out, 'plan.json'), 'w'), indent=1)
    shots = [{**s, 'vi': dict(VI), 'env': 'cinema', 'athleteRenderer': 'v33'} for s in p['shots']]
    props = build(p['play'], shots, p['dur'], env='cinema')
    props['episode'].update({'id': 'lab-integ3-' + a.play, 'title': 'LAB integ3: VI ring fade + VI-aware cut planner subjects',
                             'stableOverlays': True})
    json.dump(props, open(os.path.join(a.out, 'integ3.props.json'), 'w'))
    print(json.dumps({'shots': [(s['id'], s['at'], s['dur'], s['family'], s['subjects']) for s in p['plan']],
                      'checks_pass': p['checks']['pass'], 'frames': round(p['dur'] * 30)}))


if __name__ == '__main__':
    main()
