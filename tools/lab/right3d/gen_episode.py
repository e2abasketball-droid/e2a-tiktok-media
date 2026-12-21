#!/usr/bin/env python3
"""E2A Innovation Lab S2 wave 6 (right3d): ONE complete silent episode "WRONG -> REWIND TO THE FORK -> RIGHT" (Last Man,
split two), 1080x1920, Chicago grammar, the same opt-ins as the wave 5 showcase (tools/lab/demo3d/gen_showcase.py).

  plays     A = lab-demo3d-lm-wrong-garc (lab-lm-wrong-v4 + shotArc gravity, wave 5);
            B = lab-lm-right-v4 (lmpair clean pair, unchanged: it has NO jump shot, so no gravity copy is needed).
            Identical until FORK 2.429 s (checked by fork_identical() on the engine frame dumps, exit 1 if not).
  camera    OVERHEAD = tools/lab/right3d/read_camera.py: size-aware, frames only the players of the read (time windows),
            elevated yaw 0 / pitch 56 / fov 44 (approved family). The rewind lands on the wrong camera's FORK rig and the right
            overhead starts from that very rig (same overhead for both cases). OBLIQUE detail = smart_camera 'player' family
            (APPROVED, replaces the experimental diagonal family of wave 5; same side of the line: 180-degree rule kept).
  overlays  episode.stableOverlays; vis3 superiority B (supHold + nearLabels + deoverlap + avoidPlayers) -> xfade 0.4 -> space D;
            markers (red ONLY on X3 in the wrong case; white defence rings for the correct split / recovery); <= 2 tactical
            overlays at any instant (overlay_budget of gen_showcase, exit 1 if broken).
  labels    fixes vs wave 5: result word = 'stamp' instant (navy plate, gold edge, fully on from its first frame: no
            low-contrast fade-in on the wood); 'TOO EARLY.' moved to the top band (away from the shooter's feet).
  grammar   HOOK 0-4 s on the overhead -> overhead explain (wrong) -> oblique detail (wrong) -> REWIND to the fork ->
            same overhead (right) -> oblique detail (right) -> closing line + small logo.

  python3 -I tools/lab/right3d/gen_episode.py OUT_DIR
  -> OUT_DIR/episode.props.json (comp IntegDemo, entry template/src/lab/integ/entry.tsx, render --muted), episode.meta.json,
     frame-fit inputs (fit_episode.json + fit_words.json: node scripts/frame-fit.mts OUT/fit_episode.json OUT/fit_words.json)
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'demo3d'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'integ'))
import read_camera as rc  # noqa: E402  (also puts tools/lab/camera on sys.path)
import smart_camera as sc  # noqa: E402
from gen_showcase import overlay_budget, SPACE, SUP, lt_of  # noqa: E402
from gen_vis3int_props import cam_at, split_shot  # noqa: E402

PA, PB = 'lab-demo3d-lm-wrong-garc', 'lab-lm-right-v4'
RED, WHITE = '#D64545', '#FFFFFF'
FORK, KICK, CATCH = 2.429, 2.979, 3.904
SHOT, SHOT_IN = 4.404, 5.474                      # wrong only
CLOSEOUT, CLOSEOUT_SET, LOW_REC, LOW_HOME = 3.099, 4.579, 3.199, 5.674   # right only

# timeline (s)
OV_T0, OV_DUR = 0.3, 6.2           # wrong overhead: play 0.3 -> 4.404 (0.662x), hook title until 4.0
HOOK_END = 4.0
OBL_A = (2.3, 5.6, 3.7)            # wrong oblique: play 2.3 -> 5.6 in 3.7 s (0.89x)
REW_DUR = 1.2                      # rewind 5.474 -> FORK on the fork rig
RB_HOLD, RB_DUR = 0.6, 5.4         # right overhead: 0.6 s held on the fork, then FORK -> 5.674 (0.674x)
OBL_B = (2.9, 5.674, 3.6)          # right oblique: play 2.9 -> 5.674 in 3.6 s (0.77x)
CLOSE_DUR = 2.2
ZR = float(os.environ.get('RIGHT3D_ZR', '0.18'))   # max zoom rate (log/s) of the read camera; smart_camera default 0.10

SUBJ_A = 'ball,O2@0-3.2,X4,X3,O3@1.6-9,O4@2.1-9,rim'                # driver until release + 0.2 s, corner shooter from the choice
CORE_A = 'ball,handler,X3,O3@2.2-9,O4@2.3-9'
SUBJ_B = 'ball,O2@0-3.2,X4,X3,O3,O4,rim'
CORE_B = 'ball,handler,X3,X4,O3,O4'


def fork_identical(tol=1e-3):
    """both plays sample to the same positions (players + ball) on every dump frame before the fork"""
    fa = sc.dump_frames(sc.load_play(PA)[1])['frames']
    fb = sc.dump_frames(sc.load_play(PB)[1])['frames']
    worst = 0.0
    for a, b in zip(fa, fb):
        if a['t'] > FORK - 1e-6:
            break
        for pid in a['P']:
            worst = max(worst, abs(a['P'][pid][0] - b['P'][pid][0]), abs(a['P'][pid][1] - b['P'][pid][1]))
        worst = max(worst, max(abs(x - y) for x, y in zip(a['B'], b['B'])))
    return worst <= tol, round(worst, 6)


def build():
    shots = []
    # ---------------------------------------------------------------- 1 OVERHEAD, WRONG (hook + explain)
    rmA = [[0.0, OV_T0], [OV_DUR, SHOT]]
    keysA, chA = rc.solve_read(PA, rmA, SUBJ_A, CORE_A, 0.10, title_until=HOOK_END, zoom_rate=ZR)
    ovA = {'id': 's1', 'at': 0.0, 'play': 'A', 'remap': rmA, 'camera': keysA}
    s1a, s1b = split_shot(ovA, HOOK_END)
    r = s1a['remap']
    t_guess = lt_of(r, FORK)
    s1a.update({'name': 'Hook + overhead explain (wrong): drive 2v1, X3 between two shooters, X3 guesses', 'vis3': dict(SUP),
                'ov3': [{'type': 'marker', 'player': 'X3', 'team': 'defense', 'from': round(lt_of(r, 1.0), 3), 'to': round(t_guess - 0.25, 3)},
                        {'type': 'marker', 'player': 'X3', 'team': 'defense', 'color': RED, 'ripple': False,
                         'from': round(t_guess - 0.25, 3), 'to': HOOK_END}],
                'screen': [{'type': 'title', 'lines': ['ONE GUESS.', 'OPEN THREE.'], 'gold': [1], 'from': -0.6, 'to': HOOK_END - 0.1,
                            'y': 252, 'size': 96},
                           {'type': 'pin', 'player': 'X3', 'text': 'GUESSES', 'tone': 'tagRed', 'from': round(t_guess - 0.1, 3),
                            'to': HOOK_END - 0.05, 'size': 40}]})
    r = s1b['remap']
    d1b = round(OV_DUR - HOOK_END, 3)
    t_rel, t_catch = lt_of(r, KICK), lt_of(r, CATCH)
    s1b.update({'name': 'Overhead (wrong): open wing pocket, kick-out, catch-and-shoot gather', 'vis3': dict(SPACE),
                'ov3': [{'type': 'passLane', 'src': 'O2', 'dst': 'O3', 'color': WHITE, 'dstAt': CATCH,
                         'from': max(SPACE['xfade'], round(t_rel - 0.05, 3)), 'to': round(t_catch + 0.1, 3)}],
                'screen': [{'type': 'pin', 'player': 'O3', 'text': 'OPEN', 'tone': 'white', 'from': round(t_catch - 0.1, 3), 'to': d1b, 'size': 40}]})
    shots += [s1a, s1b]
    at = OV_DUR
    # ---------------------------------------------------------------- 2 OBLIQUE, WRONG (approved player-height family)
    p0, p1, du = OBL_A
    rm2 = [[0.0, p0], [du, p1]]
    oA = sc.solve(PA, p0, p1, du, '9:16', 'kickout', 'ball,O3,X3,rim', families=['player'], safe=rc.SAFE_V1, title_until=du)
    t_rel2, t_catch2, t_in2 = lt_of(rm2, KICK), lt_of(rm2, CATCH), lt_of(rm2, SHOT_IN)
    shots.append({'id': 's2', 'name': 'Oblique detail (wrong): replay of the guess, kick-out, the gravity-arc three', 'at': round(at, 4),
                  'play': 'A', 'remap': rm2, 'camera': oA['keys'],
                  'ov3': [{'type': 'marker', 'player': 'X3', 'team': 'defense', 'color': RED, 'from': 0.1, 'to': round(t_catch2, 3)},
                          {'type': 'passLane', 'src': 'O2', 'dst': 'O3', 'color': WHITE, 'dstAt': CATCH,
                           'from': round(t_rel2 - 0.05, 3), 'to': round(t_catch2 + 0.1, 3)},
                          {'type': 'marker', 'player': 'O3', 'team': 'attack', 'from': round(t_catch2 + 0.15, 3), 'to': du}],
                  'screen': [{'type': 'title', 'lines': ['TOO EARLY.'], 'gold': [], 'from': 0.1, 'to': round(t_catch2 - 0.2, 3), 'y': 252, 'size': 92},
                             {'type': 'stamp', 'text': 'OPEN THREE.', 'tone': 'gold', 'instant': True, 'from': round(t_in2 - 0.15, 3), 'to': du, 'y': 300}]})
    meta_obl = [oA['chosen']]
    at += du
    # ---------------------------------------------------------------- 3 REWIND to the fork (wrong play backwards, fork rig)
    fork_rig = cam_at(keysA, lt_of(rmA, FORK))
    shots.append({'id': 's3', 'name': 'Rewind to the fork', 'at': round(at, 4), 'play': 'A',
                  'remap': [[0.0, SHOT_IN], [REW_DUR, FORK]], 'camera': [{'at': 0.0, 'rig': fork_rig}],
                  'ov3': [], 'screen': [{'type': 'rewind', 'label': 'BACK TO THE FORK', 'from': 0.0, 'to': REW_DUR}]})
    at += REW_DUR
    # ---------------------------------------------------------------- 4 OVERHEAD, RIGHT (same overhead: starts on the fork rig)
    rmB = [[0.0, FORK], [RB_HOLD, FORK], [RB_DUR, LOW_HOME]]
    keysB, chB = rc.solve_read(PB, [[0.0, FORK], [RB_DUR - RB_HOLD, LOW_HOME]], SUBJ_B, CORE_B, 0.10, zoom_rate=ZR)
    keysB = [{'at': 0.0, 'rig': fork_rig}, {'at': RB_HOLD, 'rig': fork_rig, 'ease': 'linear'}] + \
            [{**k, 'at': round(k['at'] + RB_HOLD, 3), 'ease': 'linear'} for k in keysB[1:]]
    keysB[2]['ease'] = 'inOut'                        # leave the fork rig gently
    t_co, t_cs, t_lr, t_catchB = (lt_of([[RB_HOLD, FORK], [RB_DUR, LOW_HOME]], x) for x in (CLOSEOUT, CLOSEOUT_SET, LOW_REC, CATCH))
    shots.append({'id': 's4', 'name': 'Overhead (right): X3 splits two, closes out on the wing pass, the low man recovers', 'at': round(at, 4),
                  'play': 'B', 'remap': rmB, 'camera': keysB,
                  'ov3': [{'type': 'marker', 'player': 'X3', 'team': 'defense', 'from': 0.0, 'to': RB_DUR},
                          {'type': 'passLane', 'src': 'O2', 'dst': 'O3', 'color': WHITE, 'dstAt': CATCH,
                           'from': round(lt_of([[RB_HOLD, FORK], [RB_DUR, LOW_HOME]], KICK) - 0.05, 3), 'to': round(t_catchB + 0.1, 3)},
                          {'type': 'marker', 'player': 'X4', 'team': 'defense', 'from': round(t_catchB + 0.15, 3), 'to': RB_DUR}],
                  'screen': [{'type': 'title', 'lines': ['THE RIGHT READ:', 'SPLIT TWO.'], 'gold': [1], 'from': 0.0, 'to': round(t_co - 0.1, 3),
                              'y': 252, 'size': 88},
                             {'type': 'pin', 'player': 'X3', 'text': 'STAYS BETWEEN', 'tone': 'tag', 'from': 0.1, 'to': round(t_co - 0.05, 3), 'size': 40},
                             {'type': 'pin', 'player': 'X3', 'text': 'CLOSES OUT', 'tone': 'tag', 'from': round(t_co + 0.2, 3), 'to': round(t_cs + 0.3, 3), 'size': 40},
                             {'type': 'pin', 'player': 'X4', 'text': 'RECOVERS', 'tone': 'tag', 'from': round(t_cs + 0.4, 3), 'to': RB_DUR, 'size': 40}]})
    at += RB_DUR
    # ---------------------------------------------------------------- 5 OBLIQUE, RIGHT
    p0, p1, du = OBL_B
    rm5 = [[0.0, p0], [du, p1]]
    oB = sc.solve(PB, p0, p1, du, '9:16', 'kickout', 'ball,O3,X3,X4,O4,rim', families=['player'], safe=rc.SAFE_V1, title_until=du)
    t_catch5, t_home5 = lt_of(rm5, CATCH), lt_of(rm5, LOW_HOME)
    shots.append({'id': 's5', 'name': 'Oblique detail (right): the closeout on the wing, the low man back to the corner', 'at': round(at, 4),
                  'play': 'B', 'remap': rm5, 'camera': oB['keys'],
                  'ov3': [{'type': 'marker', 'player': 'X3', 'team': 'defense', 'from': 0.1, 'to': du},
                          {'type': 'marker', 'player': 'X4', 'team': 'defense', 'from': 0.4, 'to': du}],
                  'screen': [{'type': 'title', 'lines': ['READ THE PASS.'], 'gold': [], 'from': 0.1, 'to': round(t_catch5 + 0.6, 3), 'y': 252, 'size': 88},
                             {'type': 'stamp', 'text': 'BOTH COVERED.', 'tone': 'gold', 'instant': True, 'from': round(min(t_home5, du) - 1.3, 3), 'to': du, 'y': 300}]})
    meta_obl.append(oB['chosen'])
    at += du
    # ---------------------------------------------------------------- 6 CLOSE: frozen right ending on the right overhead's last rig
    end_rig = cam_at(keysB, RB_DUR) if keysB[-1]['at'] >= RB_DUR - 1e-6 else keysB[-1]['rig']
    shots.append({'id': 's6', 'name': 'Close: frozen right ending, the closing line', 'at': round(at, 4), 'play': 'B',
                  'remap': [[0.0, LOW_HOME], [CLOSE_DUR, LOW_HOME]], 'camera': [{'at': 0.0, 'rig': end_rig}],
                  'ov3': [{'type': 'marker', 'player': 'X3', 'team': 'defense', 'from': 0.0, 'to': CLOSE_DUR},
                          {'type': 'marker', 'player': 'X4', 'team': 'defense', 'from': 0.0, 'to': CLOSE_DUR}],
                  'screen': [{'type': 'freeze', 'from': 0.0, 'to': CLOSE_DUR},
                             {'type': 'title', 'lines': ["DON'T GUESS.", 'SPLIT TWO.'], 'gold': [1], 'from': 0.1, 'to': CLOSE_DUR, 'y': 252, 'size': 100},
                             {'type': 'logo', 'big': False, 'from': round(CLOSE_DUR - 1.1, 3), 'to': CLOSE_DUR}]})
    dur = round(at + CLOSE_DUR, 4)
    pa = json.load(open(os.path.join(REPO, 'template', 'tactical', 'plays', PA + '.json')))
    pb = json.load(open(os.path.join(REPO, 'template', 'tactical', 'plays', PB + '.json')))
    shots = [{'screen': [], 'sfx': [], **s, 'env': 'cinema', 'athleteRenderer': 'v33'} for s in shots]
    ep = {'id': 'lab-right3d-wrong-right', 'title': 'LAB right3d: Last Man split two, wrong -> rewind -> right', 'fps': 30,
          'voice': 'bhbs/silence.wav', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'subtitleStyle': 'white', 'noSubtitles': True, 'words': [{'text': '', 'start': 0, 'end': dur}], 'subtitleGroups': [1],
          'subtitleHide': [[0, dur]], 'keywords': [], 'gradeBottom': 0.1, 'stableOverlays': True, 'shots': shots,
          'plays': {'A': pa, 'B': pb}}
    meta = {'plays': {'A': PA, 'B': PB}, 'dur': dur, 'frames': round(dur * 30),
            'shots': [{'id': s['id'], 'at': s['at'], 'play': s['play'], 'remap': s['remap'], 'vis3': (s.get('vis3') or {}).get('layers'),
                       'yaw': s['camera'][0]['rig']['yaw'], 'pitch': s['camera'][0]['rig']['pitch'], 'fov': s['camera'][0]['rig']['fov']} for s in shots],
            'overhead_chosen': [chA, chB], 'oblique_chosen': meta_obl,
            'size': {'wrong_overhead': rc.measure(keysA, rmA, PA, SUBJ_A, HOOK_END),
                     'right_overhead': rc.measure(keysB, rmB, PB, SUBJ_B)}}
    return {'episode': ep}, meta


def fit_inputs(ep):
    """frame-fit.mts wants play ids (it loads tactical/plays/<id>.json) and a separate words file"""
    e = {k: v for k, v in ep.items() if k not in ('plays', 'words')}
    e['plays'] = {'A': PA, 'B': PB}
    return e, ep['words']


def write_spans(target, meta):
    """QC spans sidecar (episode.props.json -> episode.spans.json) = `spans.py derive --props episode.meta.json --format episode`
    (windows per play id; the rewind shot is a reversed window)"""
    sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'qc'))
    import spans as SP
    return SP.write_sidecar(target, meta, 'episode')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    ok, worst = fork_identical()
    if not ok:
        print('PLAYS DIFFER BEFORE THE FORK', worst, file=sys.stderr)
        sys.exit(1)
    props, meta = build()
    meta['fork_identical_max_dev_m'] = worst
    n, at = overlay_budget(props['episode'])
    meta['max_overlays'] = {'n': n, 'at': at}
    json.dump(props, open(os.path.join(a.out, 'episode.props.json'), 'w'))
    json.dump(meta, open(os.path.join(a.out, 'episode.meta.json'), 'w'), indent=1)
    write_spans(os.path.join(a.out, 'episode.props.json'), meta)
    fe, fw = fit_inputs(props['episode'])
    json.dump(fe, open(os.path.join(a.out, 'fit_episode.json'), 'w'))
    json.dump(fw, open(os.path.join(a.out, 'fit_words.json'), 'w'))
    print(json.dumps({k: meta[k] for k in ('dur', 'frames', 'max_overlays', 'fork_identical_max_dev_m')}))
    print(json.dumps({k: {m: (v[m]['player_h_pct_median'], v[m]['player_h_pct_min_p10']) for m in v} for k, v in meta['size'].items()}))
    if n > 2:
        print('OVERLAY BUDGET BROKEN', n, at, file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
