#!/usr/bin/env python3
"""E2A Innovation Lab S2 wave 5 (demo3d): NEXT-GEN ENGINE SHOWCASE props. One clean play, silent, 1080x1920, Visual Standard v1
look (v33 athletes, env cinema), Chicago-format grammar, with this session's opt-in improvements switched on together:

  play      lab-demo3d-lm-wrong-garc = lab-lm-wrong-v4 (lmpair clean pair, gates.py PASS) + play.shotArc 'gravity' (shotarc)
            turn_budget --validate on the source: 0 yaw ERROR, no ramp needed (realism clamp, peaks <= 688 deg/s)
  camera    cut planner (tools/lab/camera/cut_planner.py) checks for the overhead window; camera of record = smart_camera.solve
            elevated family with ALL TEN players + rim inside the 384-1325 px band (the planner's own framing dropped the corner
            shooters); split at the beat change with the same camera keys (continuous remap: no visible cut); oblique detail =
            smart_camera.solve diagonal family (yaw -35, EXPERIMENTAL family, flagged); 180-degree rule kept (yaw 0 -> -35)
  overlays  episode.stableOverlays; shot.vis3 superiority look B (drive 2v1, supHold + nearLabels + deoverlap + avoidPlayers)
            -> xfade 0.4 -> space look D (open wing pocket) (vis3polish);
            Visual Standard markers (attack gold ring, defence white segmented; red ONLY for X3, the defender at fault);
            <= 2 tactical overlays at any instant (checked by overlay_budget() below, exit 1 if broken)
  grammar   HOOK text 0-4 s -> OVERHEAD explain -> OBLIQUE detail (replay of the guess) -> closing QUESTION + small logo

  python3 -I tools/lab/demo3d/gen_showcase.py OUT_DIR [--look2]
  -> OUT_DIR/showcase.props.json (comp IntegDemo, entry template/src/lab/integ/entry.tsx, render --muted), OUT_DIR/showcase.meta.json
"""
import argparse
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'camera'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'integ'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab'))
import cut_planner as cp  # noqa: E402
import smart_camera as sc  # noqa: E402
from gen_vis3int_props import cam_at, split_shot  # noqa: E402

PLAY = 'lab-demo3d-lm-wrong-garc'
RED = '#D64545'      # defence error only (owner rule 4)
GOLD = '#C9A24D'
WHITE = '#FFFFFF'
# play marks (lab-lm-wrong-v4): LOWMAN_HELP 0.88, GUESS 2.429, kick 2.979, catch 3.904, shot 4.404, shot_in 5.474, end 6.674
GUESS, KICK, CATCH, SHOT, SHOT_IN = 2.429, 2.979, 3.904, 4.404, 5.474

# clip timeline (s)
OV_T1, OV_DUR = 4.0, 5.95          # overhead: play 0 -> 4.0 over 5.95 s (0.672x), cut on the catch-and-shoot gather (release - 0.4 s)
HOOK_END = 4.0                     # beat change (split, same camera): hook, drive 2v1 + the guess | open space + kick-out
OBL_P0, OBL_P1, OBL_DUR = 2.2, 5.6, 4.4   # oblique replay of the guess -> make (0.773x)
HOOK_PRE = -0.6                    # hook title already fully on at frame 0 (anchor before the clip start; retention)
CLOSE_DUR = 1.9                    # closing question on the frozen guess frame (elevated camera)

SPACE = {'layers': ['space'], 'look': {'space': 'D'}, 'scale': 1.3, 'xfade': 0.4}
SUP = {'layers': ['superiority'], 'look': {'superiority': 'B'}, 'scale': 1.6, 'deoverlap': True, 'avoidPlayers': True,
       'xfade': 0.4, 'supHold': True, 'nearLabels': True}
ALL10 = 'ball,O1,O2,O3,O4,O5,X1,X2,X3,X4,X5,rim'
SAFE_V1 = (0.04, 0.10, 0.20, 0.31)   # l, r, top, bottom fractions: band 384-1325 px (Visual Standard frame-fit; a 1500 px bottom was tried: width binds, players got smaller 6.15 -> 5.78 %)
TACTICAL_OV3 = ('marker', 'ring', 'route', 'passLane', 'screen', 'openSpace', 'separation', 'deny')


def lt_of(remap, pt):
    """shot-local time of play time pt on a 2-key linear remap"""
    (l0, p0), (l1, p1) = remap[0], remap[-1]
    return round(l0 + (pt - p0) / (p1 - p0) * (l1 - l0), 3)


def build(look2=False):
    play = json.load(open(os.path.join(REPO, 'template', 'tactical', 'plays', PLAY + '.json')))
    if look2:
        from gen_brand3d_props import PREMIUM
        play['look2'] = PREMIUM['look2']
    # 1 OVERHEAD explain. The cut planner (cut_planner.plan) is run for its constraint checks (no cut in flight, families,
    # 180-degree rule); its elevated framing follows ball/handler/receiver only and lost the corner shooters (frame-fit: O4 out
    # of frame on every frame), so the camera of record is smart_camera.solve on the same family with ALL TEN players + rim
    # inside the Visual Standard band (top 384 / bottom 1325 px, title band until 4.0 s).
    plan = cp.plan(PLAY, 0.0, OV_T1, OV_DUR, title_until=HOOK_END)
    assert len(plan['shots']) == 1 and plan['checks']['pass'], plan['checks']
    sol = sc.solve(PLAY, 0.0, OV_T1, OV_DUR, '9:16', 'kickout', ALL10, families=['elevated'], title_until=HOOK_END, safe=SAFE_V1)
    ov = {**plan['shots'][0], 'camera': sol['keys'], 'chosen': sol['chosen']}
    s1a, s1b = split_shot(ov, HOOK_END)
    shots = []
    # 1a HOOK (0 - 4.0): the drive draws the low man (vis3 superiority B: the 2v1, supHold + nearLabels), X3 is alone between
    # two shooters ... and guesses (his marker turns red: the defender at fault)
    r = s1a['remap']
    t_help, t_guess = lt_of(r, 0.88), lt_of(r, GUESS)
    shots.append({**s1a, 'name': 'Hook + overhead explain: the drive 2v1, X3 between two shooters, X3 guesses',
                  'vis3': dict(SUP),
                  'ov3': [{'type': 'marker', 'player': 'X3', 'team': 'defense', 'from': round(t_help + 0.3, 3), 'to': round(t_guess - 0.25, 3)},
                          {'type': 'marker', 'player': 'X3', 'team': 'defense', 'color': RED, 'ripple': False,
                           'from': round(t_guess - 0.25, 3), 'to': HOOK_END}],
                  'screen': [{'type': 'title', 'lines': ['ONE GUESS.', 'OPEN THREE.'], 'gold': [1], 'from': HOOK_PRE, 'to': HOOK_END - 0.1,
                              'y': 252, 'size': 96},
                             {'type': 'pin', 'player': 'X3', 'text': 'GUESSES', 'tone': 'tagRed', 'from': round(t_guess - 0.1, 3),
                              'to': HOOK_END - 0.05, 'size': 40}]})
    # 1b OPEN SPACE (4.0 - gather): superiority fades out, the wing pocket fades in (vis3 space D, xfade), kick-out lane in flight
    r = s1b['remap']
    t_rel, t_catch = lt_of(r, KICK), lt_of(r, CATCH)
    shots.append({**s1b, 'name': 'Overhead: open space at the wing (vis3 space D), kick-out, catch',
                  'vis3': dict(SPACE),
                  'ov3': [{'type': 'passLane', 'src': 'O2', 'dst': 'O3', 'color': WHITE, 'dstAt': CATCH,
                           'from': round(t_rel - 0.05, 3), 'to': round(t_catch + 0.1, 3)}],
                  'screen': [{'type': 'pin', 'player': 'O3', 'text': 'OPEN', 'tone': 'white', 'from': round(t_catch - 0.1, 3),
                              'to': round(OV_DUR - HOOK_END, 3), 'size': 40}]})
    # 2 OBLIQUE detail: replay from the guess, diagonal camera, X3 red, the kick-out, the gravity-arc three
    obl = sc.solve(PLAY, OBL_P0, OBL_P1, OBL_DUR, '9:16', 'kickout', 'ball,O3,X3,rim', families=['diagonal'], experiments=True,
                   safe=SAFE_V1)
    at2 = round(OV_DUR, 4)
    rm2 = [[0.0, OBL_P0], [OBL_DUR, OBL_P1]]
    t_rel2, t_catch2, t_in2 = lt_of(rm2, KICK), lt_of(rm2, CATCH), lt_of(rm2, SHOT_IN)
    shots.append({'id': 's2', 'name': 'Oblique detail: replay of the guess, kick-out, catch-and-shoot (gravity arc)', 'at': at2,
                  'play': 'A', 'remap': rm2, 'camera': obl['keys'], 'camera_family': obl['chosen'],
                  'ov3': [{'type': 'marker', 'player': 'X3', 'team': 'defense', 'color': RED, 'from': 0.15, 'to': round(t_catch2, 3)},
                          {'type': 'passLane', 'src': 'O2', 'dst': 'O3', 'color': WHITE, 'dstAt': CATCH,
                           'from': round(t_rel2 - 0.05, 3), 'to': round(t_catch2 + 0.1, 3)},
                          {'type': 'marker', 'player': 'O3', 'team': 'attack', 'from': round(t_catch2 + 0.15, 3), 'to': round(t_in2 + 0.3, 3)}],
                  'screen': [{'type': 'title', 'lines': ['TOO EARLY.'], 'gold': [], 'from': 0.15, 'to': round(t_rel2 + 0.4, 3), 'y': 1310, 'size': 92},
                             {'type': 'pin', 'player': 'O3', 'text': 'OPEN', 'tone': 'white', 'from': round(t_catch2 + 0.2, 3),
                              'to': round(t_catch2 + 1.0, 3), 'size': 40},
                             {'type': 'chip', 'text': 'THREE.', 'tone': 'gold', 'align': 'left', 'size': 64,
                              'from': round(t_in2 - 0.2, 3), 'to': OBL_DUR, 'y': 1230}]})
    # 3 CLOSE: back to the guess frame (frozen), elevated camera of that instant, the open pocket + X3 red, the question, logo
    lg = lt_of(ov['remap'], GUESS)
    rig = cam_at(ov['camera'], lg)
    at3 = round(OV_DUR + OBL_DUR, 4)
    shots.append({'id': 's3', 'name': 'Close: frozen guess frame, the question', 'at': at3, 'play': 'A',
                  'remap': [[0.0, GUESS], [CLOSE_DUR, GUESS]], 'camera': [{'at': 0.0, 'rig': rig}],
                  'vis3': {**SPACE, 'xfade': 0.3},
                  'ov3': [{'type': 'marker', 'player': 'X3', 'team': 'defense', 'color': RED, 'from': 0.1, 'to': CLOSE_DUR}],
                  'screen': [{'type': 'freeze', 'from': 0.0, 'to': CLOSE_DUR},
                             {'type': 'title', 'lines': ['GUESS', 'OR SPLIT?'], 'gold': [1], 'from': 0.15, 'to': CLOSE_DUR, 'y': 252, 'size': 100},
                             {'type': 'logo', 'big': False, 'from': round(CLOSE_DUR - 1.0, 3), 'to': CLOSE_DUR}]})
    dur = round(at3 + CLOSE_DUR, 4)
    for s in shots:
        s.setdefault('sfx', [])
    for s in shots:
        s.pop('camera_family', None)
    shots = [{**s, 'env': 'cinema', 'athleteRenderer': 'v33'} for s in shots]
    ep = {'id': 'lab-demo3d-showcase', 'title': 'LAB demo3d: next-gen engine showcase (Last Man, wrong read)', 'fps': 30,
          'voice': 'bhbs/silence.wav', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'subtitleStyle': 'white', 'noSubtitles': True, 'words': [{'text': '', 'start': 0, 'end': dur}], 'subtitleGroups': [1],
          'subtitleHide': [[0, dur]], 'keywords': [], 'gradeBottom': 0.1, 'stableOverlays': True,
          'shots': [{'screen': [], 'play': 'A', **s} for s in shots], 'plays': {'A': play}}
    meta = {'play': PLAY, 'dur': dur, 'frames': round(dur * 30), 'look2': look2,
            'shots': [{'id': s['id'], 'at': s['at'], 'remap': s['remap'], 'vis3': (s.get('vis3') or {}).get('layers'),
                       'yaw': s['camera'][0]['rig']['yaw'], 'pitch': s['camera'][0]['rig']['pitch']} for s in shots],
            'planner_checks': plan['checks'], 'overhead_chosen': ov.get('chosen'), 'oblique_chosen': obl['chosen'],
            'oblique_report': obl['report']}
    return {'episode': ep}, meta


def overlay_budget(ep, fps=30):
    """max simultaneous tactical overlays per frame = live ov3 tactical items + vis3 layers (a fading-out previous layer counts)"""
    worst, at = 0, None
    shots = ep['shots']
    for i, s in enumerate(shots):
        d = (shots[i + 1]['at'] if i + 1 < len(shots) else ep['words'][-1]['end']) - s['at']
        prev = shots[i - 1] if i else None
        xf = max((s.get('vis3') or {}).get('xfade', 0), ((prev or {}).get('vis3') or {}).get('xfade', 0))
        for k in range(int(round(d * fps))):
            lt = k / fps
            n = sum(1 for o in s.get('ov3', []) if o['type'] in TACTICAL_OV3 and o['from'] <= lt < o.get('to', 1e9))
            cur = set((s.get('vis3') or {}).get('layers', []))
            n += len(cur)
            if prev and lt < xf:
                n += len(set((prev.get('vis3') or {}).get('layers', [])) - cur)
            if n > worst:
                worst, at = n, (s['id'], round(lt, 3))
    return worst, at


def write_spans(target, meta):
    """QC spans sidecar (showcase.props.json -> showcase.spans.json; the render of it goes next to it) =
    `spans.py derive --props showcase.meta.json --format demo3d --key <play id>`"""
    sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'qc'))
    import spans as SP
    return SP.write_sidecar(target, meta, 'demo3d', key=meta['play'])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out'); ap.add_argument('--look2', action='store_true', help='premium look2 lights/AO/ss1.5 (slower render)')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    props, meta = build(a.look2)
    worst, at = overlay_budget(props['episode'])
    meta['max_overlays'] = {'n': worst, 'at': at}
    json.dump(props, open(os.path.join(a.out, 'showcase.props.json'), 'w'))
    json.dump(meta, open(os.path.join(a.out, 'showcase.meta.json'), 'w'), indent=1)
    write_spans(os.path.join(a.out, 'showcase.props.json'), meta)
    print(json.dumps({k: meta[k] for k in ('play', 'dur', 'frames', 'shots', 'max_overlays')}))
    if worst > 2:
        print('OVERLAY BUDGET BROKEN', worst, at, file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
