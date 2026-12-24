#!/usr/bin/env python3
"""E2A Graphics Engine V2 · SHOWCASE V001, the internal film that shows what the engine can do. 9:16, 126 bpm, 112 beats = 53.3 s + 1.3 s.

  python3 tools/gev2/pieces/showcase.py /tmp/gev2/out/show/edit.json          then (cd template) scripts/gev2-bundle.sh, tools/gev2/edit_frames.py, scripts/gev2-export.mjs

beats    picture                                                        play, time                       camera                                            words
0-11     dark hall, two outlines, letters of light; lights on at 8      spain-dunk, until the screen     above the floor, creeping; then with the ball     E2A (World Type)
11-16    lob over the defence, two-hand dunk, he hangs on the ring      spain-dunk, lob.catch            low, from the baseline; large at the catch        -
16-19    media day: five outlines, then the light; who is how tall      lineup-five, group               chest height, long lens, moving in                01 PLAYERS, five heights
19-29    five portraits, 2 beats each; the head turns into the lens     lineup-five, portrait            same place, lens and height for all: size is real  position, height; his number stands behind him
29-32    cloth and number, hand on the ball, face (1 beat each)         lineup-five                      close, walking a little round the thing            -
32-48    hand and ball, crossover, foot that stands, pull-up, net       iso (foot: hammer)               close, 0.3 to 0.9 of real time                    02 MOVEMENT
48-64    drive and help, the screen, corner three                       hammer                           high three-quarter, side view of the hit, over the shooter   03 SCREENS
64-72    distance of the closeout; one side of the zone is flooded      rotation, zone23                 from the baseline, tactical                       04 SPACE
72-80    the ball stands still, three options, the one he takes         zone23, DECISION                 slow walk around the play, low under the rim      SHOT, CORNER, LOB
80-88    the same step in eight worlds, one beat each                   rotation, drive                  the same camera eight times                       05 ONE PLAY, EIGHT WORLDS, name of each world
88-96    four cameras (2 beats each)                                    rotation, kick-out to three      with the pass, from above, over the shoulder, rim  -
96-108   old engine, a sweep of light, new engine: wide and close       spain, iso                       the same camera and the same second               06 BEFORE / NOW
108-end  the ten players; on the last stroke the lights go out          line-up, wedge                   standing back                                     logo, GRAPHICS ENGINE V2, MORE THAN A GAME

Bodies: $GEV2_ANIM (default /tmp/gev2/anim); the line-ups come from tools/gev2/motion/lineup.py --formation all.
Music: cinematic/cine-10. Its bars are played in the order 2-5, 8-15, 8-19, 18-21 (see FORM), so that its hits fall on the beats 8 (lights), 16, 32, 48, 64, 80 (eight
worlds), 104 and 112 (last stroke). To make the film for other plays: change the play ids and the marks in the table of shots below; cameras find their players themselves.
"""
import json
import math
import os
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from beatfilm import ANIM, Film, Look, Stage, blend, ride  # noqa: E402

SEQ = pathlib.Path(os.environ.get('GEV2_SEQ', '/tmp/gev2/seq'))
FORM = [(8, 24), (32, 64), (32, 80), (72, 88)]
WORLDS = [('signatureV2', 'Signature'), ('nightGlass', 'Night glass'), ('goldenHour', 'Golden hour'), ('darkElite', 'Dark elite'), ('whiteLab', 'White lab'), ('cinematic3d', 'Cinematic'), ('tacticalPro', 'Tactical'), ('hybridBroadcast', 'Broadcast')]
HEIGHT = {'O1': '1.88', 'O2': '1.96', 'O3': '2.02', 'O4': '2.07', 'O5': '2.13'}          # metres, ATHLETES_V2.md
LIGHT = 'tacticalPro'             # style of the portraits and close-ups: a calm wall, every skin tone reads


def note(role, why, ids='', *allow):
    """for the camera checker: what the shot is for, who must be complete in it, which rules it breaks on purpose"""
    return {'role': role, 'why': why, 'essential': [{'ids': ids.split()}] if ids else [], 'allow': list(allow)}


CLOSE = note('detail', 'a detail that must hold in close-up', '', 'line', 'angle', 'flight', 'contact')
ROLE = {'O1': 'Point guard', 'O2': 'Shooting guard', 'O3': 'Small forward', 'O4': 'Power forward', 'O5': 'Center'}

F = Film(bpm=126, music=('music/cinematic/cine-10.mp3', FORM), tail=1.3)


def opening():
    dark = {'key': 0.0, 'hall': 0.03}
    # until the lights: the two outlines; afterwards the camera goes with the ball handler, who uses the screen
    turn = [(0, 57), (0.62, 54), (1, 36)]
    a = Look(['O1:core', 'X1:core'], yaw=turn, pitch=87, fov=38, tall=0.46, wide=0.74, at=(0.5, 0.66), calm=0.9, push=(1.2, 0.94), low=0.16)
    b = Look(['O1:core', 'O5:core'], yaw=turn, pitch=87, fov=38, tall=0.52, wide=0.80, at=(0.5, 0.58), calm=0.9, low=0.16)
    c = Look(['O1:core', 'X5:core'], yaw=turn, pitch=87, fov=38, tall=0.50, wide=0.78, at=(0.5, 0.57), calm=0.7, low=0.16)
    follow = blend(blend(a, b, 7.8, 9.4), c, 8.4, 11.6)         # him and his man, the screen, him and the next defender
    dunk = (ANIM / 'gev2-spain-dunk.anim.json').exists()         # the same play with a two-hand dunk (tools/gev2/motion/dunk.py)
    spain = 'gev2-spain-dunk' if dunk else 'gev2-spain'
    F.shot('dark', 0, 11, play=spain, time=[(0, 'pnr.set-1.12'), (7, 'pnr.set-0.32'), (8, 'pnr.set-0.08'), (11, 'pnr.end+0.03')],          # the lights go on when the screen stands
           cam=follow,
           style='signatureV2',
           house=[{'at': 0, 'rim': 1.7, 'key': 0.0, 'hall': 0.12}, {'at': 2, 'rim': 1.35, 'key': 0.0, 'hall': 0.06}, {'at': 7.86, 'rim': 1.2, **dark}, {'at': 8.0, 'rim': 1.0, 'key': 1.0, 'hall': 1.0}],      # the first frame is a picture: two lit edges and the lamps in the varnish
           fx=[{'fx': 'worldType', 'beats': [0, 11], 'args': {'lines': ['E2A'], 'fit': 0.68, 'fitAt': 1.9, 'at': [0, -0.6], 'z': 1.86, 'look': 'light', 'fromBeat': 1, 'everyBeat': 1, 'toBeat': 8, 'in': 0.02, 'out': 0.01, 'gleam': 0}}],
           judge=note('action', 'the ball handler in the dark, then with him to the screen', 'O1', 'contact', 'flight'))
    F.shot('lob', 11, 16, play=spain, cut='whip',
           time=[(11, 'lob.catch-0.22'), (12.2, 'lob.catch+0.14'), (14, 'finish.make'), (14.8, 'finish.make+0.10'), (16, 'finish.letgo+0.02')] if dunk else [(11, 'lob.catch-0.22'), (12.2, 'lob.catch+0.04'), (16, 'finish.make+0.14')],
           cam=blend(Look(['O5', 'ball'], yaw=(136, 150), pitch=92, fov=46, tall=0.60, wide=0.72, at=(0.5, 0.56), calm=0.9), Look(['O5', 'rim', [0, 1.4, 3.6]], yaw=(136, 150), pitch=93, fov=46, tall=0.80, wide=0.76, at=(0.5, 0.51), calm=0.9), 11.6, 14.4),      # large at the catch, then up with him
           style='signatureV2',
           judge=note('action', 'the whip goes with the lob to the rim', 'O5', 'contact', 'flight', 'line'))


SET = {         # media day: a dark set without a basket, navy glass under the feet, one warm key, gold and cool rim (light preset `mediaDay`)
    'arena': {'kind': 'minimal', 'bg': '#0A1733', 'bgTop': '#02050C', 'basket': False}, 'light': 'mediaDay', 'grade': 'signatureV2', 'dof': {'aperture': 0.12, 'range': 0.5},
    'court': {'wood': 'navyGlass', 'line': '#0E2A4B', 'key': '', 'apron': '', 'circle': '', 'surround': '#0C2240', 'logo': {'center': 0, 'apron': 0, 'key': 0}, 'word': '', 'identity': {'inlay': '', 'motto': 0, 'stain': 0}, 'halo': 0,
              'varnish': {'lobe': 0.06, 'sheen': 0.5, 'mirror': 1.2}}}
NUM = {'O1': '4', 'O2': '11', 'O3': '23', 'O4': '8', 'O5': '15'}
OPEN = {'O1': (1.25, 1.0, 1.5), 'O2': (0.70, 0.62, 0.8), 'O3': (1.0, 1.0, 1.1), 'O4': (1.45, 1.05, 1.9), 'O5': (1.12, 1.0, 1.2)}      # key, rims, fill of his portrait: a photographer opens the light for dark skin


def players():
    """media day: the five together (who is how tall), then one after the other in front of his number, then what he is made of"""
    five = 'gev2-lineup-five'
    if not (ANIM / f'{five}.anim.json').exists():
        return players_without_lineup()
    S = Stage.get(five)
    media = S.play['gev2']['media']
    look = dict(style='signatureV2', overrides=SET)
    alone = lambda who: {q: {'hide': True} for q in [*ROLE, *(['ball'] if who != 'O1' else [])] if q != who}      # noqa: E731   the ball belongs to the captain
    F.shot('team', 16, 19, play=five, time=[(16, 1.1), (19, 2.55)], cam=Look(['O1:core', 'O1:elR', 'ball', 'O2:core', 'O3:core', 'O4:core', 'O5:core', 'O5:elL', 'O5:elR'], yaw=(-5, 3), pitch=90, fov=28, tall=0.62, wide=0.93, at=(0.5, 0.50), push=(1.05, 1.0), low=0.3), **look,
           house=[{'at': 0, 'key': 0.0, 'rim': 1.5, 'hall': 0.25}, {'at': 0.8, 'key': 0.0, 'rim': 1.5, 'hall': 0.25}, {'at': 1.0, 'key': 1.0, 'rim': 1.0, 'hall': 1.5}],      # five outlines, then the light
           judge=note('intro', 'five different bodies, the same light, real heights', 'O1 O2 O3 O4 O5', 'size'))
    for i in range(1, 6):               # the same height, distance and lens for everybody: who is taller stands higher in the picture
        b, me = 17 + 2 * i, f'O{i}'
        x, y = (float(v) for v in S.points([f'{me}:pelvis'], [4.8])[0].mean(0)[:2])
        yaw, dist, h = media['yaw'][me], media['dist'], media['height']

        def portrait(S, sec, t_of, x=x, y=y, yaw=yaw):
            n = len(sec)
            return [{'type': 'orbit', 'target': [round(x, 4), round(y, 4), 1.24], 'dist': round(dist + 0.12 - 0.24 * k / n, 4), 'pitch': 91.0, 'yaw': round(yaw + (1.6 if yaw < 0 else -1.6) * (2 * k / n - 1), 3), 'fov': 26} for k in range(n)]
        back = [round(x + 2.7 * math.sin(math.radians(yaw)), 3), round(y - 2.7 * math.cos(math.radians(yaw)), 3)]
        F.shot(f'five{i}', b, b + 2, play=five, time=[(b, 'portrait+0.1'), (b + 2, 'portrait+1.0524')], cam=portrait, **look, players=alone(me), house=[dict(zip(('key', 'rim', 'hall'), OPEN[me]), at=0)],
               fx=[{'fx': 'worldType', 'args': {'lines': [NUM[me]], 'at': back, 'fit': 0.98, 'maxH': 2.75, 'top': 2.75, 'colors': {'front': '#0A1D3F', 'side': '#D9A642', 'rough': 0.55, 'glow': 0.06, 'sideGlow': 0.55}, 'from': -0.1, 'in': 0.05, 'stagger': 0, 'gleam': 0}}],
               judge=note('detail', 'one body, his number, position and height', '', 'angle', 'line'))
    solo = lambda who: dict(look, players=alone(who))      # noqa: E731

    def close(what, yaw, dist, pitch=89, fov=26, dx=0.0, dz=0.0, t=5.5):
        """a close-up at a fixed distance: the lens walks a little round the thing (metres to the right and up from it)"""
        def cam(S, sec, t_of):
            p, n = S.points([what], [t])[0].mean(0), len(sec)
            r = [-math.cos(math.radians(yaw[0])), -math.sin(math.radians(yaw[0]))]
            return [{'type': 'orbit', 'target': [round(float(p[0]) + dx * r[0], 4), round(float(p[1]) + dx * r[1], 4), round(float(p[2]) + dz, 4)], 'dist': round(dist * (1 - 0.04 * k / n), 4), 'pitch': pitch, 'yaw': round(yaw[0] + (yaw[1] - yaw[0]) * k / n, 3), 'fov': fov} for k in range(n)]
        return cam
    F.shot('cloth', 29, 30, play=five, time=[(29, 5.4), (30, 5.7)], cam=close('O2:chest', (-30, -24), 1.75, dz=-0.02), **solo('O2'), judge=CLOSE)
    F.shot('hand', 30, 31, play=five, time=[(30, 5.4), (31, 5.7)], cam=close('ball', (-34, -26), 1.45, pitch=86), **solo('O1'), judge=CLOSE)
    F.shot('face', 31, 32, play=five, time=[(31, 5.2), (32, 5.5)], cam=Look(['O5:face'], yaw=(20, 15), pitch=89, fov=26, tall=0.50, wide=0.8, at=(0.5, 0.47), calm=0.1), **solo('O5'), judge=CLOSE)
    F.layer('heights', 17.05, 18.9, px=40, items=[{'id': f'O{i}', 'text': f"{HEIGHT[f'O{i}']} m", 'z': round(float(HEIGHT[f'O{i}']) + (0.16 if i in (1, 5) else 0.10), 2)} for i in range(1, 6)])
    F.layer('lineup', 19, 29, num=False, stack=True, px=74, y=0.70, items=[{'id': f'O{i + 1}', 'role': ROLE[f'O{i + 1}'], 'line': f"{HEIGHT[f'O{i + 1}']} m", 'at': round(F.s(2 * i), 4)} for i in range(5)])


def players_without_lineup():
    """until the line-up exists: calm moments of the plays, one body per beat pair"""
    A = [('gev2-spain', 'O1', 0.7, -160, 'signatureV2'), ('gev2-iso', 'O2', 0.9, -140, 'signatureV2'), ('gev2-rotation', 'O3', 5.25, 150, 'signatureV2'), ('gev2-rotation', 'O4', 4.0, 40, 'signatureV2'), ('gev2-spain', 'O5', 1.7, -40, 'signatureV2')]
    F.shot('team', 16, 18, play='gev2-zone23', time=[(16, 0.2), (18, 1.0)], cam=Look(['O1', 'O2', 'O3', 'O4', 'O5'], yaw=(160, 168), pitch=80, fov=40, tall=0.5, wide=0.96), style='cinematic3d')
    for i, (p, who, t, yaw, st) in enumerate(A):
        F.shot(f'five{i + 1}', 18 + 2 * i, 20 + 2 * i, play=p, time=[(18 + 2 * i, t), (20 + 2 * i, t + 0.35)], cam=Look([f'{who}:upper'], yaw=(yaw, yaw + 8), pitch=86, fov=30, tall=0.55, wide=0.8, at=(0.5, 0.46)), style='cinematic3d')
    D = [('cloth', 'gev2-iso', 'O2:chest', 1.0, 0, 0.3), ('hand', 'gev2-spain', 'O1:handR', 0.8, -150, 0.3), ('shoe', 'gev2-hammer', 'O1:feet', 0.5, -150, 0.3), ('face', 'gev2-spain', 'X1:face', 0.8, 20, 0.42)]
    for i, (n, p, w, t, yaw, tall) in enumerate(D):
        F.shot(n, 28 + i, 29 + i, play=p, time=[(28 + i, t), (29 + i, t + 0.2)], cam=Look([w], yaw=(yaw, yaw + 6), pitch=84, fov=26, tall=tall, wide=0.85, calm=0.1), style='cinematic3d')


def movement():
    lost = round(Stage.get('gev2-iso').t('drive.cross-0.02'), 3)
    F.shot('dribble', 32, 35, play='gev2-iso', time=[(32, 'probe.start+0.15'), (35, 'drive.start-0.07')], cam=Look(['O2:handR', 'ball', 'O2:knR', 'O2:toeR', 'O2:chest'], yaw=(136, 128), pitch=86, fov=30, tall=0.74, wide=0.80, at=(0.5, 0.56), calm=0.9, hold=0.7, low=0.24), style='signatureV2',          # from the side of the ball: hand, ball and number towards us
           judge=CLOSE)
    F.shot('crossover', 35, 40, play='gev2-iso', time=[(35, 'drive.cross-0.43'), (36, 'drive.cross-0.27'), (39, 'drive.cross+0.21'), (40, 'drive.cross+0.61')], cam=blend(Look(['O2', 'X2:core', 'ball'], yaw=(98, 126), pitch=86, fov=34, tall=0.62, wide=0.86, at=(0.5, 0.55), calm=0.9), Look(['O2', 'ball'], yaw=(98, 126), pitch=86, fov=34, tall=0.62, wide=0.86, at=(0.52, 0.55), calm=0.9), 36.8, 40.2), style='signatureV2',
           judge={**note('detail', 'the ball changes the hand, the defender loses his balance', '', 'angle'), 'essential': [{'ids': ['O2', 'X2'], 't0': 0, 't1': lost}, {'ids': ['O2'], 't0': lost, 't1': 99}]})          # he is beaten: he may leave the picture
    F.shot('feet', 40, 42, play='gev2-hammer', time=[(40, 'jab.start+0.05'), (42, 'jab.end-0.04')], cam=Look(['O1:toeR', 'O1:heelR', 'O1:anR'], yaw=(50, 42), pitch=82, fov=28, tall=0.9, wide=0.18, at=(0.54, 0.66), calm=0.4, hold=1, low=0.24), style='signatureV2',
           judge=CLOSE)
    F.shot('pullup', 42, 46, play='gev2-iso', time=[(42, 'beat.O2+0.29'), (44.6, 'shot.release-0.06'), (46, 'shot.release+0.22')], cam=Look(['O2', 'X2:chest', 'ball'], yaw=(84, 62), pitch=88, fov=36, tall=0.66, wide=0.78, at=(0.5, 0.53), calm=0.7, lead=0.08), style='signatureV2',
           judge=note('detail', 'stop, rise, release', 'O2', 'flight'))
    F.shot('net', 46, 48, play='gev2-iso', cut='ballMatch', time=[(46, 'shot.make-0.12'), (48, 'shot.make+0.34')], cam=Look(['rim', [0, 1.575, 2.5]], yaw=(20, 12), pitch=103, fov=34, tall=0.40, wide=0.62, at=(0.5, 0.48)), style='signatureV2',
           judge=CLOSE)


def screens():
    F.shot('hammer', 48, 54, play='gev2-hammer', time=[(48, 'drive.start+0.15'), (54, 'skip.release-0.08')], cam=Look(['O1:core', 'O4:core', 'X2:core', 'O2:core', 'ball'], yaw=(64, 72), pitch=(56, 49), fov=42, tall=0.74, wide=0.90, at=(0.5, 0.54), calm=1.0), style='signatureV2',
           effects=[{'effect': 'helpCommit', 'event': 'help_commit-5', 'beats': [2.0, 5.0]}],
           judge=note('tactical', 'drive, help comes, the weak side moves', 'O1 O4 X2 O2'))
    F.shot('contact', 54, 57, play='gev2-hammer', time=[(54, 'contact.ham-0.27'), (55, 'contact.ham-0.02'), (57, 'contact.ham+0.20')], cam=Look(['O4:core', 'X2:core'], yaw=(152, 163), pitch=88, fov=42, tall=0.84, wide=0.92, at=(0.5, 0.54), calm=0.8, push=(1.06, 0.99)), style='signatureV2',      # side view from the baseline, 3.2 m: both faces, chest of the screener on the back of the defender
           effects=[{'effect': 'screenImpact', 'event': 'screen_impact-15', 'beats': [0.25, 2.95]}],
           judge=note('detail', 'the screener stands, the defender runs into him', 'O4 X2', 'flight', 'contact', 'line'))
    F.shot('corner', 57, 64, play='gev2-hammer', time=[(57, 'skip.catch-0.48'), (58.4, 'skip.catch'), (60, 'shot.release-0.03'), (63, 'shot.make'), (64, 'shot.make+0.4')], cam=Look(['O2', 'rim', 'ball'], yaw=(-66, -70), pitch=90, fov=62, tall=0.82, wide=0.80, at=(0.5, 0.48), low=0.4, calm=0.9, hold=0.6), style='signatureV2',
           effects=[{'effect': 'openShooter', 'event': 'open_shooter-17', 'beats': [1.1, 3.4], 'drop': ['contestClock']}],
           judge=note('action', 'catch and shot over his shoulder', 'O2', 'flight', 'line'))


def space():
    """distance is time; then one possession: one side is flooded, the ball stands still, the lob on the other side is open, the finish (the same kits all through)"""
    F.shot('closeout', 64, 67, play='gev2-rotation', time=[(64, 'closeout-19.t0+0.06'), (67, 'closeout-19.t1-0.14')], cam=Look(['X4:core', 'O3:core'], yaw=(170, 150), pitch=66, fov=36, tall=0.52, wide=0.84, at=(0.5, 0.54)), style='signatureV2',
           effects=[{'effect': 'closeoutDistance', 'event': 'closeout-19', 'beats': [0.1, 2.9]}],
           judge=note('detail', 'two bodies and the distance the defender still has to run', 'O3 X4', 'flight', 'line', 'size'))
    F.shot('overload', 67, 72, play='gev2-zone23', time=[(67, 'superiority-12.t0+0.05'), (72, 'superiority-12.t1-0.2')], cam=Look(['O2', 'O3', 'O5', 'X2', 'X4', 'X5'], yaw=(26, 6), pitch=(58, 62), fov=36, tall=0.6, wide=0.88, at=(0.5, 0.54), calm=1.0), style='tacticalPro', overrides={'kits': {'O': 'gold', 'X': 'ice'}},
           effects=[{'effect': 'superiority', 'event': 'superiority-12', 'beats': [0.35, 4.8]}],
           judge=note('tactical', 'three attackers on one side pull three of the zone over', 'O3 O5 X4 X5'))
    F.shot('read', 72, 78, play='gev2-zone23', time=[(72, 'DECISION-0.32'), (72.7, 'DECISION'), (77.0, 'DECISION+0.004'), (78, 'dump.release+0.10')],
           cam=Look(['O1:core', 'O3:core', 'O4:core', 'rim'], yaw=(-64, -94), pitch=(64, 58), fov=40, tall=0.74, wide=0.84, at=(0.5, 0.56), calm=0.9), style='darkElite',
           effects=[{'effect': 'decisionTree', 'event': 'decision-28', 'beats': [0.75, 5.0], 'frozen': True,
                     'place': {'SHOT': {'dx': 0, 'dy': 104, 'at': 'feet'}}}],          # under the ring: the arc of the lob crosses the place above it
           judge=note('tactical', 'the ball stands still, the three options appear: all of them in the picture', 'O1 O3 O4', 'flight'))
    F.shot('paid', 78, 80, play='gev2-zone23', time=[(78, 'dump.catch-0.12'), (80, 'finish.make-0.1')], cam=Look(['O4', 'ball', 'rim'], yaw=(-162, -148), pitch=87, fov=64, tall=0.74, wide=0.80, at=(0.5, 0.52), calm=0.7), style='darkElite',
           judge=note('action', 'the option that was open', 'O4', 'flight', 'line', 'size'))


def worlds():
    # the same step eight times: same frames of the play, same camera, one beat each; only the world is another one
    a, b = (Stage.get('gev2-rotation').t(f'drive.start+{q}') for q in (0.34, 0.46))
    one = Look(['O2', 'ball'], yaw=(-112, -116), pitch=86, fov=34, tall=0.56, wide=0.8, at=(0.5, 0.54), calm=3, hold=1, push=(1.03, 0.99)).solve(Stage.get('gev2-rotation'), np.arange(17) / 30, lambda q: a + (b - a) * np.asarray(q, float) * F.bpm / 60)
    for i, (w, name) in enumerate(WORLDS):
        F.shot(f'world{i + 1}', 80 + i, 81 + i, play='gev2-rotation', time=[(80 + i, a), (81 + i, b)], cam=lambda S, sec, t_of: one[:len(sec)], style=w,          # solved once: not even the size may jump
               overrides={'kits': {'O': 'navy', 'X': 'white'}}, judge=note('detail', 'the same step in eight worlds: the jump IS the idea', 'O2', 'angle', 'flight', 'line'))
    F.shot('withball', 88, 90, play='gev2-rotation', time=[(88, 'kick.release+0.07'), (90, 'kick.catch-0.13')], cam=ride('O4', back=2.2, side=0.62, up=0.3, fov=50), style='signatureV2',
           judge=note('detail', 'the camera flies with the pass', '', 'line', 'flight', 'speed'))
    F.shot('above', 90, 92, play='gev2-rotation', time=[(90, 'extra.release-0.05'), (92, 'extra.catch+0.1')], cam=Look(['ball', 'O4', 'O3'], yaw=(20, 8), pitch=14, fov=40, tall=0.62, wide=0.7, calm=0.9), style='signatureV2',
           judge=note('aerial', 'the extra pass seen from above', 'O4 O3', 'flight'))
    F.shot('shoulder', 92, 94, play='gev2-rotation', time=[(92, 'shot.release-0.25'), (94, 'shot.release+0.55')], cam=Look(['O3', 'rim'], yaw=(-32, -40), pitch=90, fov=46, tall=0.76, wide=0.82, at=(0.5, 0.52)), style='signatureV2',
           judge=note('detail', 'over the shoulder of the shooter', 'O3', 'flight', 'line'))
    F.shot('iron', 94, 96, play='gev2-rotation', time=[(94, 'shot.make+0.0'), (96, 'shot.make+0.28')], cam=Look(['rim', [0, 1.575, 2.5]], yaw=(36, 24), pitch=37, fov=46, tall=0.30, wide=0.42, at=(0.5, 0.46), hold=1), style='signatureV2',
           judge=CLOSE)


def before_now():
    """the old engine's pictures, a sweep of light, the new engine from the same place at the same second; the play runs on through the sweep"""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    from compare import stale
    for k, (name, b) in enumerate([('spain-wide', 96), ('iso-close', 102)]):
        d = SEQ / f'old-{name}'
        if stale(name):
            print(f'showcase: old pictures of another version of the play: python3 tools/gev2/compare.py plates {name}')
        if not (d / 'README.json').exists():
            d = SEQ / 'old-spain-wide'
            print('showcase: no plates', name)
        J = json.loads((d / 'README.json').read_text())
        b1, T = b + 2.7, [(b + t * F.bpm / 60, p) for t, p in J['time']]
        F.shot(f'old{k}', b, b1, still={'src': f'gev2/seq/{d.name}/####.jpg', 'stillN': J['frames'], 'stillStep': 1, 'stillFrom': 0})
        F.shot(f'new{k}', b1, b + 6, play=J['play'], time=T, cam={'keys': J['camera'], 'zero': F.f(b) / F.fps}, cut={'type': 'goldSweep', 'frames': 14}, style='signatureV2', overrides={'kits': {'O': 'whiteGold', 'X': 'navy'}},   # the colours of the old pictures
               judge=note('tactical' if k == 0 else 'action', 'the camera of the old picture', 'O1 O5' if k == 0 else 'O2 X2', 'line', 'flight'))


def ending():
    """the ten players in the lit hall; on the last stroke the lights go out and the name stays"""
    wedge, lit, dark = 'gev2-lineup-wedge', {'key': 1.0, 'hall': 1.0, 'rim': 1.0}, {'key': 0.0, 'hall': 0.03, 'rim': 1.0}
    F.shot('end', 108, 112, play=wedge, time=[(108, 3.4), (112, 5.4)], cam=Look(['O1:core', 'O2:core', 'X1:core'], yaw=(5, -3), pitch=88, fov=44, tall=0.44, wide=0.80, at=(0.5, 0.72), push=(0.98, 1.10), low=0.16), style='signatureV2',
           house=[{'at': 0, **lit}, {'at': 3.88, **lit}, {'at': 4.0, **dark}],
           judge=note('intro', 'the ten players, the name', ''))
    F.layer('closing', 109, None, line='Graphics Engine V2', ground=False, w=0.46, y=0.24, pace=1.25)          # the words end 2 % above the heads


def words():
    C = [(16.2, 18.7, '01', 'Players'), (32.2, 35, '02', 'Movement'), (48.1, 50.4, '03', 'Screens'), (64.1, 66.3, '04', 'Space'), (80.1, 83.95, '05', 'One play, eight worlds'), (96.1, 98.4, '06', 'Before'), (98.9, 101.8, '06', 'Now'), (102.1, 104.4, '06', 'Before'), (104.9, 107.8, '06', 'Now')]
    for a, b, n, t in C:
        F.layer('chapter', a, b, n=n, title=t, **({'scrim': 0.25} if n == '02' else {}))          # his head stands in the shade of this title: it would look transparent
    F.layer('lineup', 80, 88, num=False, px=60, y=0.186, scrim=False, items=[{'id': 'O2', 'role': name, 'at': round(F.s(i), 4), **({'ink': 'navy'} if w == 'whiteLab' else {})} for i, (w, name) in enumerate(WORLDS)])          # under the title, drawn after its shade


def sound():
    """five quiet events, each with a reason; music carries the rest. No ball, no shoes"""
    F.sound('05_risers/riser_3s_subtle.flac', 8, -19, 'end')               # the hall before the lights
    F.sound('06_shutters/shutter_a.flac', 72.7, -15)                       # the play stands still
    F.sound('04_deep_whooshes/whoosh_deep_a.flac', 98.7, -17)              # old engine -> new engine
    F.sound('04_deep_whooshes/whoosh_deep_a.flac', 104.7, -17)
    F.sound('01_impacts/impact_reveal_tail.flac', 112, -17)                # lights out, the name stays


if __name__ == '__main__':
    for part in (opening, players, movement, screens, space, worlds, before_now, ending, words, sound):
        part()
    F.write(sys.argv[1] if len(sys.argv) > 1 else '/tmp/gev2/out/show/edit.json')
