#!/usr/bin/env python3
"""THE X-OUT V2: Tactical Event Map (play events per branch + where each one lands on the edit) and a tactical preview list.
  python3 tactical/episodes/xout/v2/_export-xout2-data.py --meta /tmp/xo2/plates-meta.json --out E2A_The_X_Out_V2_Tactical_Event_Map.json"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xout2_lib import PL, inv, r3  # noqa: E402
import xout2_edit as XE  # noqa: E402
EV = ['BASELINE_DRIVE_COMMITMENT', 'LOW_MAN_HELP_START', 'LOW_MAN_HELP_ESTABLISHED', 'WEAK_WING_SINK_START', 'WEAK_WING_SINK_ESTABLISHED',
      'SKIP_PASS_RELEASE', 'CORNER_ROTATION_START', 'WING_ROTATION_START', 'CORNER_CATCH', 'CORNER_CLOSEOUT', 'WING_RECOVERY_COMPLETE']
ap = argparse.ArgumentParser(); ap.add_argument('--meta', required=True); ap.add_argument('--out', required=True); a = ap.parse_args()
meta = json.load(open(a.meta))
out = {'video': 'E2A_The_X_Out_Cinematic_V2_9x16_master.mp4', 'duration': XE.DUR, 'fps': 30,
       'roles': PL['X']['xoutRoles'], 'branches': {}, 'shots': [], 'voice': {'take': 'gen hBKWYnUNwmBob4TojugT', 'chunks': XE.CHUNKS},
       'coords': 'coach frame: x metres right of the basket line seen from half court, y from the baseline, rim (0, 1.575)'}
for k, name in (('F', 'XOUT_FAILED_ROTATION'), ('X', 'XOUT_SUCCESSFUL_ROTATION'), ('Q', 'XOUT_QUIZ')):
    m = PL[k]['marks']
    out['branches'][name] = {'play': PL[k]['id'], 'duration': PL[k]['duration'], 'events': {e: m[e] for e in EV if e in m},
                             'other_marks': {e: v for e, v in m.items() if e not in EV}, 'ball': PL[k]['ball']}
for s in meta['map']:
    m = PL[s['play']]['marks']
    ev = {}
    for e, t in m.items():
        lt = inv(s['remap'], t)
        if lt is not None:
            ev[e] = r3(s['edit'][0] + lt)
    out['shots'].append({'id': s['id'], 'name': s['name'], 'edit': s['edit'], 'play': PL[s['play']]['id'], 'remap': s['remap'], 'events_on_edit': ev})
json.dump(out, open(a.out, 'w'), indent=1)
print(a.out, len(out['shots']), 'shots')
