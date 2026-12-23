#!/usr/bin/env python3
"""E2A Lab cine2: measured table, hand-authored camera vs smart v1 vs smart v2 (size-aware) on approved episode shots.

Same verifier, same subjects, same remap (the hand shot's own) for the three cameras. Hand cameras are read from the approved
episode edits (anchors resolved by episode_resolve.py) or, for horns-rp-a-help, from the Lab D02 hand pan of gen_brand3d_props.py.

  python3 -I tools/lab/camera/bench_size.py --size-target 0.06 --out /tmp/lab/cine2/bench.json [--aspect 9:16] [--only stack-a-three]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import smart_camera as sc  # noqa: E402
from episode_resolve import resolve_episode  # noqa: E402

EP = os.path.join(sc.ROOT, 'template', 'tactical', 'episodes')
# (play id, episode file, shot id); None = Lab D02 hand pan
CASES = [
    ('horns-rp-a-help', None, None),
    ('ddtr-a-roll', 'ddtr-main-a.json', 'real'),
    ('ddrag-a-pop', 'double-drag.json', 'hook'),
    ('chicago-v3-under-three', 'chicago-action-v3.json', '06-under'),
    ('stack-a-three', 'stack-pick-and-roll.json', 'caseA'),
    ('flex-a-elbow', 'flex-action.json', 'main'),
]
SUBJECTS = 'ball,handler,receiver,shooter,screener,rim'


def d02_hand(t0=2.2, t1=10.3, dur=8.6, kick=8.2, pan_x=2.8):
    """the hand pan of tools/lab/gen_brand3d_props.py (default output), rebuilt with the same numbers"""
    k = dur * (kick - t0) / (t1 - t0)
    c0 = {'type': 'orbit', 'target': [0, 6.2, 0.6], 'dist': 19.5, 'pitch': 56, 'yaw': 0, 'fov': 44}
    c1 = {'type': 'orbit', 'target': [pan_x, 5.8, 0.6], 'dist': 19.0, 'pitch': 55, 'yaw': 0, 'fov': 44}
    return [{'at': 0, 'rig': c0}, {'at': max(0.5, k - 1.6), 'rig': c0}, {'at': k + 0.4, 'rig': c1, 'ease': 'inOut'}, {'at': dur, 'rig': c1}], [[0, t0], [dur, t1]]


def case_shot(play_id, ep_file, shot_id):
    if ep_file is None:
        cam, remap = d02_hand()
        return cam, remap, 'gen_brand3d_props.py default hand pan'
    s = next(x for x in resolve_episode(os.path.join(EP, ep_file)) if x['id'] == shot_id)
    assert s['play_id'] == play_id
    return s['camera'], s['remap'], f'{ep_file}#{shot_id}'


def row(name, rep):
    return {'camera': name, 'pct_out_safe': rep['pct_out_safe'], 'pct_out_frame': rep['pct_out_frame'],
            'pct_core_out_safe': rep.get('pct_core_out_safe'), 'player_h_pct_median': rep['player_h_pct_median'],
            'player_h_pct_min_p10': rep['player_h_pct_min_p10'], 'player_px_mean': rep['player_px_mean'],
            'cam_speed_max_mps': rep['cam_speed_max_mps'], 'out_safe_subjects': rep['per_subject_out_safe_frames']}


def bench(size_target=0.06, aspect='9:16', only=None, core='ball,handler,live', with_plan=True, plan_rim_optional=False):
    out = []
    core_l = core.split(',')
    for play_id, ep_file, shot_id in CASES:
        if only and play_id not in only:
            continue
        pj, pp = sc.load_play(play_id)
        trk = sc.Track(sc.dump_frames(pp)); trk.play = pj
        cam, remap, src = case_shot(play_id, ep_file, shot_id)
        dur = remap[-1][0]
        spec = SUBJECTS.split(',')
        safe_at = sc.safe_fn(aspect)
        res = {'play': play_id, 'source': src, 'dur': round(dur, 2), 'remap': remap, 'rows': []}
        if aspect == '9:16':
            h = sc.verify(cam, remap, dur, trk, pj, spec, aspect, safe_at, core=core_l, action_screens=True)
            res['rows'].append(row('hand', h))
        for mode, st in (('smart v1', None), ('smart v2', size_target)):
            r = sc.solve(play_id, remap[0][1], remap[-1][1], dur, aspect, 'kickout', SUBJECTS, remap=remap, size_target=st,
                         core=core, action_screens=True)
            rep = sc.verify(r['keys'], remap, dur, trk, pj, spec, aspect, safe_at, core=core_l, action_screens=True)
            res['rows'].append({**row(mode, rep), 'family': r['chosen']['family'], 'yaw': r['chosen']['yaw'],
                                'pitch': r['chosen']['pitch'], 'fov': r['chosen']['fov']})
            res[mode.replace(' ', '_') + '_keys'] = r['keys']
        if with_plan:
            # cut planner on the same range + remap: per-shot cameras (v1), measured with the SAME subjects/core per shot
            import cut_planner as cp
            P = cp.plan(play_id, 0, 0, aspect=aspect, remap=remap, rim_optional=plan_rim_optional)
            agg, n = {}, 0
            hs, out_s, core_s, fr = [], 0.0, 0.0, 0.0
            for sh in P['plan']:
                rp = sc.verify(sh['camera'], sh['remap'], sh['dur'], trk, pj, spec, aspect, safe_at, core=core_l, action_screens=True)
                w = rp['frames']; n += w
                out_s += rp['pct_out_safe'] * w; core_s += rp['pct_core_out_safe'] * w; fr += rp['pct_out_frame'] * w
                hs.append((rp['player_h_pct_median'], rp['player_h_pct_min_p10'], w, rp['cam_speed_max_mps']))
            res['rows'].append({'camera': f"cut plan{' rim-optional' if plan_rim_optional else ''} ({len(P['plan'])} shots: {'+'.join(s['family'] for s in P['plan'])})",
                                'pct_out_safe': round(out_s / n, 2), 'pct_core_out_safe': round(core_s / n, 2), 'pct_out_frame': round(fr / n, 2),
                                'player_h_pct_median': round(sum(h * w for h, _, w, _ in hs) / n, 2),
                                'player_h_pct_min_p10': round(min(m for _, m, _, _ in hs), 2), 'player_px_mean': None,
                                'cam_speed_max_mps': max(v for *_, v in hs), 'out_safe_subjects': {}, 'plan_checks': P['checks']})
            res['plan'] = P['plan']
        out.append(res)
        print(play_id, json.dumps([{k: x[k] for k in ('camera', 'pct_out_safe', 'pct_core_out_safe', 'player_h_pct_median', 'player_h_pct_min_p10')} for x in res['rows']]), flush=True)
    return out


def markdown(results, size_target):
    lines = [f'| play (source, s) | camera | out of safe % (all subjects) | core out of safe % | out of frame % | player height median % | smallest key player p10 % | cam speed max m/s |',
             '|---|---|---|---|---|---|---|---|']
    for r in results:
        for x in r['rows']:
            lines.append(f"| {r['play']} ({r['source']}, {r['dur']}) | {x['camera']}{' (' + x['family'] + ' ' + str(x['pitch']) + ')' if 'family' in x else ''} | "
                         f"{x['pct_out_safe']} | {x['pct_core_out_safe']} | {x['pct_out_frame']} | {x['player_h_pct_median']} | {x['player_h_pct_min_p10']} | {x['cam_speed_max_mps']} |")
    lines.append('')
    lines.append('cut plan row: player height median = frame-weighted mean of the per-shot medians; smallest p10 = worst shot; '
                 'cam speed = max inside a shot (cuts excluded).')
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--size-target', type=float, default=0.06); ap.add_argument('--aspect', default='9:16', choices=list(sc.ASPECTS))
    ap.add_argument('--only'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    res = bench(a.size_target, a.aspect, a.only.split(',') if a.only else None)
    json.dump({'size_target': a.size_target, 'aspect': a.aspect, 'subjects': SUBJECTS, 'results': res}, open(a.out, 'w'), indent=1)
    md = markdown(res, a.size_target)
    open(a.out[:-5] + '.md', 'w').write(md + '\n')
    print(md)


if __name__ == '__main__':
    main()
