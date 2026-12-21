#!/usr/bin/env python3
"""E2A Innovation Lab S2 wave 6 (right3d): SIZE-AWARE READ CAMERA for a wrong/right pair (9:16 overhead explain shot).

Problem (wave 5 demo3d): the overhead camera of record framed ALL TEN players + rim; in 9:16 the court WIDTH binds (both
corners 13.6 m apart), so players were ~6.1 % of the frame height and the lower half of the frame was empty court.

What this does (reuses smart_camera, does not re-implement it):
  * subjects = only the players of the READ, each one only while it matters (smart_camera '@' windows), e.g. the driver until
    the kick-out release + 0.3 s, the corner shooter from the moment the split defender has to choose; strong-side spacers
    and the top are context (they may leave the frame);
  * one approved camera: elevated family, yaw 0 (basket up, Visual System V2), pitch 56, fov 44 (no family search: the
    pair must look the same), smart_camera v2 size-aware solve (size_target, a strict 'core', relaxed margins for context);
  * measure(): re-projects every output frame (smart_camera.verify) and reports player height % of frame height for the
    read subjects AND for all ten players, so before/after numbers are comparable.

  python3 -I tools/lab/right3d/read_camera.py PLAY T0 T1 DUR --subjects 'ball,O2@0-3.3,X3,O3,O4,rim' [--target 0.09]
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'camera'))
import smart_camera as sc  # noqa: E402

# the one camera of the pair: a single member of the APPROVED elevated family (yaw 0 / pitch 56 / fov 44 are in its grid)
sc.FAMILIES.setdefault('elevated_read', {'approved': True, 'yaws': (0,), 'pitches': (56,), 'fovs': (44,)})
SAFE_V1 = (0.04, 0.10, 0.20, 0.31)   # Visual Standard band 384-1325 px (same as demo3d)
ALL10 = 'ball,O1,O2,O3,O4,O5,X1,X2,X3,X4,X5,rim'


def solve_read(play, remap, subjects, core, target=0.09, title_until=0.0, safe=SAFE_V1, zoom_rate=0.10):
    """camera keys (shot-local time) for one shot; remap [[lt, pt], ...]"""
    r = sc.solve(play, remap[0][1], remap[-1][1], remap[-1][0], '9:16', 'kickout', subjects, families=['elevated_read'],
                 title_until=title_until, safe=safe, size_target=target, core=core, remap=remap, zoom_rate=zoom_rate)
    return r['keys'], r['chosen']


def measure(keys, remap, play, subjects, title_until=0.0, safe=SAFE_V1):
    pj, pp = sc.load_play(play)
    trk = sc.Track(sc.dump_frames(pp)); trk.play = pj
    out = {}
    for name, spec in (('read', subjects), ('all10', ALL10)):
        r = sc.verify(keys, remap, remap[-1][0], trk, pj, spec.split(','), '9:16', sc.safe_fn('9:16', title_until, 0.25, safe))
        out[name] = {k: r[k] for k in ('player_h_pct_median', 'player_h_pct_min_p10', 'player_px_mean', 'pct_out_safe', 'pct_out_frame',
                                       'per_subject_out_frame_frames', 'cam_speed_max_mps', 'zoom_rate_max_per_s')}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('play'); ap.add_argument('t0', type=float); ap.add_argument('t1', type=float); ap.add_argument('dur', type=float)
    ap.add_argument('--subjects', required=True); ap.add_argument('--core', default='ball,handler,live')
    ap.add_argument('--target', type=float, default=0.09); ap.add_argument('--title-until', type=float, default=0.0)
    ap.add_argument('--out')
    a = ap.parse_args()
    rm = [[0.0, a.t0], [a.dur, a.t1]]
    keys, chosen = solve_read(a.play, rm, a.subjects, a.core, a.target, a.title_until)
    rep = {'keys': keys, 'chosen': chosen, 'measure': measure(keys, rm, a.play, a.subjects, a.title_until)}
    if a.out:
        json.dump(rep, open(a.out, 'w'), indent=1)
    print(json.dumps({'chosen': {k: chosen[k] for k in ('yaw', 'pitch', 'fov')}, 'measure': rep['measure']}, indent=1))


if __name__ == '__main__':
    main()
