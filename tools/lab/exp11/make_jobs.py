#!/usr/bin/env python3
"""E2A Innovation Lab S2 / exp11: build the props of the Experimental Lab previews (gallery stills + clips).

    python3 -I tools/lab/exp11/make_jobs.py --out /tmp/lab/exp11/props
writes gallery.json (Exp11Gallery: one frame per still) and clip_terrain.json / clip_tree.json (Exp11Clip);
wave 3 (chrono33): cover.json (Chrono33Gallery: v33 chronophotography covers, with / without title, from covers.json)
and ghosts.json (Chrono33Gallery: legacy vs v33 ghosts, same play / camera, close-up).
Only reads canonical plays (template/tactical/plays); never writes them.
"""
import argparse
import json
import os

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
VARIANTS = ['lab-s2-pnr-drop', 'lab-s2-pnr-switch', 'lab-s2-pnr-blitz', 'lab-s2-pnr-hedge']


def orbit(target, dist, pitch, yaw, fov, at=0):
    return {'at': at, 'rig': {'type': 'orbit', 'target': target, 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}}


CAMS = {
    'ELEV': [orbit([0, 5.2, 0.8], 19, 40, 0, 38)],          # elevated broadcast, basket at the top
    'SIDE': [orbit([0.5, 4.6, 0.8], 14.5, 63, -38, 42)],    # low 3/4 angle: where volume reads (or not)
    'TREE': [orbit([1.4, 4.4, 0.5], 22, 26, 0, 50)],          # wide: every branch end in frame
    'TREE3Q': [orbit([1.4, 4.4, 0.5], 21, 42, -22, 50)],         # high, whole half court for the tree
}


def load(pid):
    return json.load(open(os.path.join(PLAYS, pid + '.json')))


def jobs():
    j = []
    for cam in ('ELEV', 'SIDE'):
        j.append(dict(name=f'E1_terrain_{cam}', mode='terrain', playId='spain-d-drop', t0=2.45, t1=2.45, rate=0, cams=CAMS[cam],
                      tag='EXP 1 · PRESSURE TERRAIN', legend='height = seconds the offence arrives first (rings 0.3 / 0.6 / 0.9 / 1.2 s)'))
        j.append(dict(name=f'E1_flat_{cam}', mode='flat', playId='spain-d-drop', t0=2.45, t1=2.45, rate=0, cams=CAMS[cam],
                      tag='EXP 1 · FLAT VIS3 (REFERENCE)', legend='same field, same instant: vis3 space layer D (gold edge 0.5 s)'))
        j.append(dict(name=f'E2_chrono_{cam}', mode='chrono', playId='spain-d-drop', t0=0.4, t1=2.6, rate=0, cams=CAMS[cam],
                      tag='EXP 2 · CHRONOPHOTOGRAPHY', legend='ghosts every ~1.2 m of path (not every N s); older = fainter'))
    j.append(dict(name='E2_chrono_blitz_ELEV', mode='chrono', playId='lab-s2-pnr-blitz', t0=1.35, t1=6.7, rate=0, cams=CAMS['ELEV'],
                  tag='EXP 2 · CHRONOPHOTOGRAPHY', legend='blitz -> pocket pass -> kick-out: the whole action in one frame'))
    for name, t1, cam in (('E3_tree_decision_TREE', 1.352, 'TREE'), ('E3_tree_mid_TREE3Q', 5.2, 'TREE3Q'), ('E3_tree_end_TREE', 8.3, 'TREE')):
        j.append(dict(name=name, mode='tree', playId='lab-s2-pnr-blitz', variantIds=VARIANTS, t0=1.352, t1=t1, rate=0, cams=CAMS[cam],
                      tag='EXP 3 · DECISION TREE', legend='4 coverages from the branch engine, shared prefix to the ball screen'))
    return j


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    js = jobs()
    ids = sorted({x['playId'] for x in js} | set(VARIANTS))
    plays = {i: load(i) for i in ids}
    json.dump({'plays': plays, 'jobs': js}, open(os.path.join(a.out, 'gallery.json'), 'w'))
    clip_t = dict(mode='terrain', playId='spain-d-drop', t0=0.3, t1=3.0, rate=0.6, hold=0.5,
                  cams=[orbit([0, 5.2, 0.8], 18, 44, 8, 38), orbit([0, 5.0, 0.8], 16, 52, -22, 40, at=3.0)],
                  tag='EXP 1 · PRESSURE TERRAIN', legend='height = seconds the offence arrives first')
    json.dump({'plays': {'spain-d-drop': plays['spain-d-drop']}, 'job': clip_t}, open(os.path.join(a.out, 'clip_terrain.json'), 'w'))
    clip_d = dict(mode='tree', playId='lab-s2-pnr-blitz', variantIds=VARIANTS, t0=1.352, t1=8.4, rate=1.4, hold=0.9, fly=True,
                  cams=CAMS['TREE'], tag='EXP 3 · DECISION TREE', legend='chosen branch: BLITZ')
    json.dump({'plays': {v: plays[v] for v in VARIANTS}, 'job': clip_d}, open(os.path.join(a.out, 'clip_tree.json'), 'w'))
    covers = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'covers.json')))
    cj = []
    for c in covers:
        base = {k: c[k] for k in ('playId', 't0', 't1', 'players', 'cover')}
        cj.append(dict(base, name=c['name'] + '_title', kicker=c['kicker'], title=c['title']))
        cj.append(dict(base, name=c['name'] + '_clean'))
    cp = {i: load(i) for i in sorted({c['playId'] for c in covers})}
    json.dump({'plays': cp, 'jobs': cj}, open(os.path.join(a.out, 'cover.json'), 'w'))
    close = [orbit([-0.9, 7.0, 0.9], 9.5, 58, -18, 40)]   # close 3/4: where the wave-2 ghosts read as flat silhouettes
    gj = [dict(name=f'G_{g}', playId='lab-s2-pnr-blitz', t0=1.35, t1=6.6, players=['O1', 'X5', 'X1', 'O5'], ghosts=g, cams=close,
               tag='CHRONO · ' + ('V33 GHOSTS' if g == 'v33' else 'WAVE-2 GHOSTS'),
               legend='team kits + numbers, translucent, older = fainter' if g == 'v33' else 'legacy rig, one flat team tint')
          for g in ('legacy', 'v33')]
    json.dump({'plays': {'lab-s2-pnr-blitz': plays['lab-s2-pnr-blitz']}, 'jobs': gj}, open(os.path.join(a.out, 'ghosts.json'), 'w'))
    court = []
    for sc in ('handball', 'futsal'):
        court.append(dict(scene=sc, orbit={'target': [0, 8.0, 0.5], 'dist': 44, 'pitch': 30, 'yaw': 0, 'fov': 44}, tag='EXP 4 · SPORT-AGNOSTIC'))
        court.append(dict(scene=sc, orbit={'target': [0, 7.0, 0.5], 'dist': 32, 'pitch': 58, 'yaw': -30, 'fov': 46}, tag='EXP 4 · SPORT-AGNOSTIC'))
    json.dump({'jobs': court}, open(os.path.join(a.out, 'court.json'), 'w'))
    print('\n'.join(f'{i}: {x["name"]}' for i, x in enumerate(js)))


if __name__ == '__main__':
    main()
