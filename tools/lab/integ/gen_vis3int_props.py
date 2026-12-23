#!/usr/bin/env python3
"""Lab S2 wave 2 vis3int demo props: cut-planned camera (tools/lab/camera/cut_planner.py) on a real play through Tactical3D,
with the new opt-in shot.vis3: open space look D first, then numerical superiority look B (labels de-overlapped, bodies as
obstacles), + episode.stableOverlays. The planner's first shot is split (same camera keys, continuous remap: no visible cut) at
--switch play time so the vis3 layer changes on the 2v1 read, not mid-flight.

  python3 -I tools/lab/integ/gen_vis3int_props.py OUT_DIR [--play lab-s2-pnr-hedge --t0 2.0 --t1 8.0 --dur 6.0 --switch 5.8]
  -> OUT_DIR/plan.json, OUT_DIR/vis3int.props.json (comp IntegDemo, entry template/src/lab/integ/entry.tsx, render --muted)

Wave 3 vis3polish (opt-in): --polish adds the fixes for the wave-2 QC defects: vis3.xfade 0.4 s on the incoming superiority
shot (space fades out instead of vanishing at 3.8 s), supHold (minimum hold of the superiority group, no 3v2 -> 3v1 -> 3v2
re-read) and nearLabels (no-room-below label goes sideways, not 600 px up) -> OUT_DIR/vis3polish.props.json.
"""
import argparse, copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'camera'))
import cut_planner as cp  # noqa: E402
from preview_props import build  # noqa: E402

SPACE = {'layers': ['space'], 'look': {'space': 'D'}, 'scale': 1.3}
SUP = {'layers': ['superiority'], 'look': {'superiority': 'B'}, 'scale': 1.3, 'deoverlap': True, 'avoidPlayers': True}


def lerp_rig(a, b, u):
    out = copy.deepcopy(b)
    for k in ('dist', 'pitch', 'yaw', 'fov'):
        if isinstance(a.get(k), (int, float)) and isinstance(b.get(k), (int, float)):
            out[k] = round(a[k] + (b[k] - a[k]) * u, 4)
    if isinstance(a.get('target'), list) and isinstance(b.get('target'), list):
        out['target'] = [round(x + (y - x) * u, 4) for x, y in zip(a['target'], b['target'])]
    return out


def cam_at(keys, lt):
    """rig at shot-local time lt (only valid for linear-eased orbit keys with a fixed target, as the planner writes them)"""
    if lt <= keys[0]['at']:
        return copy.deepcopy(keys[0]['rig'])
    for a, b in zip(keys, keys[1:]):
        if a['at'] <= lt <= b['at']:
            assert b.get('ease', 'inOut') == 'linear', 'split needs linear camera keys'
            return lerp_rig(a['rig'], b['rig'], (lt - a['at']) / max(1e-6, b['at'] - a['at']))
    return copy.deepcopy(keys[-1]['rig'])


def split_shot(s, L):
    """split one planner shot at shot-local time L into two shots with the same picture (camera + remap continuous)"""
    (l0, p0), (l1, p1) = s['remap'][0], s['remap'][-1]
    assert len(s['remap']) == 2 and l0 == 0
    pL = p0 + (p1 - p0) * L / l1
    rig = cam_at(s['camera'], L)
    a = {**s, 'id': s['id'] + 'a', 'remap': [[0.0, p0], [L, round(pL, 4)]],
         'camera': [k for k in s['camera'] if k['at'] < L] + [{'at': L, 'rig': rig, 'ease': 'linear'}]}
    b = {**s, 'id': s['id'] + 'b', 'at': round(s['at'] + L, 4), 'remap': [[0.0, round(pL, 4)], [round(l1 - L, 4), p1]],
         'camera': [{'at': 0.0, 'rig': rig}] + [{**k, 'at': round(k['at'] - L, 4)} for k in s['camera'] if k['at'] > L]}
    return a, b


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out'); ap.add_argument('--play', default='lab-s2-pnr-hedge')
    ap.add_argument('--t0', type=float, default=2.0); ap.add_argument('--t1', type=float, default=8.0)
    ap.add_argument('--dur', type=float, default=6.0); ap.add_argument('--switch', type=float, default=5.8)
    ap.add_argument('--polish', action='store_true', help='wave 3: xfade + supHold + nearLabels (opt-in fixes)')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    p = cp.plan(a.play, a.t0, a.t1, a.dur)
    json.dump(p, open(os.path.join(a.out, 'plan.json'), 'w'), indent=1)
    fam = {b['id']: b['family'] for b in p['plan']}
    shots = []
    for s in p['shots']:
        (l0, p0), (l1, p1) = s['remap'][0], s['remap'][-1]
        if p0 < a.switch < p1:
            x, y = split_shot(s, round((a.switch - p0) / (p1 - p0) * l1, 4))
            shots += [{**x, 'vis3': dict(SPACE)}, {**y, 'vis3': dict(SUP)}]
        else:
            shots.append({**s, 'vis3': dict(SPACE if p1 <= a.switch else {**SUP, 'scale': 1.0 if fam.get(s['id']) == 'player' else 1.3})})
    if a.polish:
        for s in shots:
            if 'superiority' in s['vis3']['layers']:
                s['vis3'] = {**s['vis3'], 'xfade': 0.4, 'supHold': True, 'nearLabels': True}
    shots = [{**s, 'env': 'cinema', 'athleteRenderer': 'v33'} for s in shots]
    props = build(p['play'], shots, p['dur'], env='cinema')
    props['episode'].update({'id': 'lab-vis3int-' + a.play, 'title': 'LAB vis3int: shot.vis3 space D -> superiority B, cut planner',
                             'stableOverlays': True})
    if a.polish:
        props['episode'].update({'id': 'lab-vis3polish-' + a.play, 'title': 'LAB vis3polish: xfade + supHold + nearLabels'})
    json.dump(props, open(os.path.join(a.out, 'vis3polish.props.json' if a.polish else 'vis3int.props.json'), 'w'))
    print(json.dumps({'shots': [(s['id'], s['at'], s['remap'], s['vis3']['layers']) for s in shots],
                      'checks_pass': p['checks']['pass'], 'frames': round(p['dur'] * 30)}))


if __name__ == '__main__':
    main()
