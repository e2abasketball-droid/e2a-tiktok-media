#!/usr/bin/env python3
"""E2A Lab Wave E integ3: cut planner default vs --vi-subjects, measured with ONE verifier on the same play range.

Per plan: re-project every output frame through the planned cameras (smart_camera.cam_at, the engine blend) and report
  vi_def_in_safe_pct   share of (frame, defender) pairs inside the strict 9:16 safe area, over the frames where a VI layer actually
                       references that defender (UNPADDED vi-refs windows: the moments the overlay is on screen)
  vi_def_in_frame_pct  same, inside the frame
  h_median_planned     median on-screen height (% of frame height) of the DEFAULT planner subjects (offence + ball side players)
  h_median_all10       median on-screen height of all 10 players

  python3 -I tools/lab/camera/vi_bench.py --play lab-lm-right-v2 --t0 1.9 --t1 5.9 --dur 4 \
      [--layers rotations,closeout,roles --budget 2] [--size-target 0.06] [--out bench.json]
"""
import argparse, json, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import smart_camera as sc  # noqa: E402
import cut_planner as cp  # noqa: E402


def measure(p, trk, pj, refs_any, aspect_key='9:16', fps=30):
    aspect = sc.ASPECTS[aspect_key]
    x0, x1, y0, y1 = sc._ndc_box(sc.SAFE[aspect_key])
    ids = sorted(trk.f[0]['P'].keys())
    act = ins = inf = 0
    per = {}
    h_pl, h_all = [], []
    for s in p['plan']:
        n = int(round(s['dur'] * fps))
        base = [x for x in s['subjects'] if '@' not in x]
        rl = sc.roles(pj, s['remap'][0][1], s['remap'][-1][1])
        for f in range(n):
            lt = f / fps
            pt = sc.remap_pt(s['remap'], lt)
            o = sc.cam_at(pj, s['camera'], lt, pt)
            h_pl += sc.player_h(o, sc.subject_points(base, trk, rl, pt, s['remap'][0][1]), aspect)
            h_all += sc.player_h(o, [(i, sc.body_pts(trk.pos(i, pt), trk.heights.get(i, 1.95))) for i in ids], aspect)
            for d, ws in refs_any.items():
                if not any(a - 1e-9 <= pt <= b + 1e-9 for a, b in ws):
                    continue
                q = [sc.project(o, x, aspect) for x in sc.body_pts(trk.pos(d, pt), trk.heights.get(d, 1.95))]
                ok_s = all(v[2] > 0 and x0 <= v[0] <= x1 and y0 <= v[1] <= y1 for v in q)
                ok_f = all(v[2] > 0 and abs(v[0]) <= 1 and abs(v[1]) <= 1 for v in q)
                act += 1; ins += ok_s; inf += ok_f
                r = per.setdefault(d, [0, 0]); r[0] += 1; r[1] += ok_s
    return {'vi_pairs': act, 'vi_def_in_safe_pct': round(100.0 * ins / max(1, act), 1), 'vi_def_in_frame_pct': round(100.0 * inf / max(1, act), 1),
            'per_defender_in_safe_pct': {d: round(100.0 * v[1] / max(1, v[0]), 1) for d, v in sorted(per.items())},
            'h_median_planned': round(100 * statistics.median(h_pl), 2), 'h_median_all10': round(100 * statistics.median(h_all), 2)}


def bench(play, t0, t1, dur, layers, budget=None, size_target=None):
    vis = {'layers': layers, 'budget': budget}
    a = cp.plan(play, t0, t1, dur, size_target=size_target)
    b = cp.plan(play, t0, t1, dur, size_target=size_target, vi_subjects=vis)
    pj, path = sc.load_play(play)
    trk = sc.Track(sc.dump_frames(path)); trk.play = pj
    refs = cp.vi_refs(path, layers, budget)['any']
    row = {'play': play, 't0': t0, 't1': t1, 'dur': dur, 'layers': layers, 'budget': budget, 'size_target': size_target, 'refs': refs}
    for tag, p in (('default', a), ('vi_subjects', b)):
        row[tag] = {**measure(p, trk, pj, refs), 'checks_pass': p['checks']['pass'],
                    'shots': [(s['id'], s['family'], s['chosen']['yaw'], s['chosen']['pitch'], s['chosen']['fov']) for s in p['plan']]}
    return row, a, b


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--play', required=True); ap.add_argument('--t0', type=float, required=True); ap.add_argument('--t1', type=float, required=True)
    ap.add_argument('--dur', type=float); ap.add_argument('--layers', default=','.join(cp.VI_DEFAULT_LAYERS)); ap.add_argument('--budget', type=int)
    ap.add_argument('--size-target', type=float); ap.add_argument('--out')
    a = ap.parse_args()
    row, pa, pb = bench(a.play, a.t0, a.t1, a.dur, a.layers.split(','), a.budget, a.size_target)
    print(json.dumps({k: row[k] for k in ('play', 'layers', 'budget', 'size_target', 'default', 'vi_subjects')}, indent=1))
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        json.dump({'row': row, 'plan_default': pa, 'plan_vi': pb}, open(a.out, 'w'), indent=1)


if __name__ == '__main__':
    main()
