#!/usr/bin/env python3
"""E2A Graphics Engine V2 · SHOWCASE V001, the internal film that shows what the engine can do. 9:16, 126 bpm, 112 beats = 53.3 s + 1.3 s.

  python3 tools/gev2/pieces/showcase.py /tmp/gev2/out/show/edit.json          then (cd template) scripts/gev2-bundle.sh, tools/gev2/edit_frames.py, scripts/gev2-export.mjs

beats    picture                                                        play, time                       camera                                            words
0-11     dark hall, two outlines, letters of light; lights on at 8      spain, before the first screen   a hand above the floor, creeping in               E2A (World Type)
11-16    lob over the defence and the finish                            spain, lob.release               low, from the baseline, rim in the picture        -
16-18    ten players, the captain in front                              lineup, wedge                    chest height, moving in                           01 PLAYERS
18-28    five bodies, one after the other (2 beats each)                lineup, row                      travels along the row and rests on every player   number, role, height
28-32    cloth, hand, shoe, face (1 beat each)                          lineup                           close                                             -
32-48    hand and ball, crossover, feet that stand, pull-up, net        iso (feet: hammer)               close, 0.3 to 0.6 of real time                    02 MOVEMENT
48-64    hammer: drive, help, screen, corner three                      hammer                           high three-quarter, contact, behind the shooter   03 SCREENS
64-80    superiority, closeout distance, freeze with options, finish    zone23, rotation                 tactical, low, slow walk around the frozen ball   04 SPACE
80-88    one play, eight worlds: a new world on every beat              rotation, drive                  ONE move that never stops                          05 ONE PLAY, EIGHT WORLDS
88-96    four cameras (2 beats each)                                    rotation, kick-out to three      with the pass, from above, over the shoulder, rim  -
96-108   old engine, a sweep of light, new engine: wide and close       spain, iso                       the same camera and the same second               BEFORE / NOW
108-end  logo, name                                                     -                                -                                                 GRAPHICS ENGINE V2, MORE THAN A GAME

Music: cinematic/cine-10. Its bars are played in the order 2-5, 8-15, 8-19, 18-21 (see FORM), so that its hits fall on the beats 8 (lights), 16, 32, 48, 64, 80 (eight
worlds), 104 and 112 (last stroke). To make the film for other plays: change the play ids and the marks in the table of shots below; cameras find their players themselves.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from beatfilm import ANIM, Film, Look, Stage, blend  # noqa: E402

SEQ = pathlib.Path('/tmp/gev2/seq')
FORM = [(8, 24), (32, 64), (32, 80), (72, 88)]
WORLDS = ['signatureV2', 'nightGlass', 'goldenHour', 'whiteLab', 'darkElite', 'tacticalPro', 'cinematic3d', 'hybridBroadcast']
HEIGHT = {'O1': '1.88', 'O2': '1.96', 'O3': '2.02', 'O4': '2.07', 'O5': '2.13'}          # metres, ATHLETES_V2.md
ROLE = {'O1': 'Point guard', 'O2': 'Shooting guard', 'O3': 'Small forward', 'O4': 'Power forward', 'O5': 'Center'}

F = Film(bpm=126, music=('music/cinematic/cine-10.mp3', FORM), tail=1.3)


def opening():
    dark = {'key': 0.0, 'hall': 0.03}
    # until the lights: the two outlines; afterwards the camera goes with the ball handler, who uses the screen
    turn = [(0, 57), (0.727, 54), (1, 31)]
    a = Look(['O1:core', 'X1:core'], yaw=turn, pitch=87, fov=38, tall=0.46, wide=0.74, at=(0.5, 0.66), calm=0.9, push=(1.2, 0.94), low=0.16)
    b = Look(['O1:core', 'O5:core'], yaw=turn, pitch=87, fov=38, tall=0.52, wide=0.80, at=(0.5, 0.58), calm=0.9, low=0.16)
    follow = blend(a, b, 7.8, 10.2)
    F.shot('dark', 0, 11, play='gev2-spain', time=[(0, 0.62), (7, 1.42), (8, 1.66), (11, 3.05)],
           cam=follow,
           style='signatureV2',
           house=[{'at': 0, 'rim': 0.55, **dark}, {'at': 1.5, 'rim': 1.0, **dark}, {'at': 7.86, 'rim': 1.0, **dark}, {'at': 8.0, 'rim': 1.0, 'key': 1.0, 'hall': 1.0}],
           fx=[{'fx': 'worldType', 'beats': [0, 11], 'args': {'lines': ['E2A'], 'fit': 0.68, 'fitAt': 1.9, 'at': [0, -0.6], 'z': 2.1, 'look': 'light', 'fromBeat': 1, 'everyBeat': 1, 'toBeat': 8, 'in': 0.02, 'out': 0.01, 'gleam': 0}}])
    F.shot('lob', 11, 16, play='gev2-spain', cut='whip', time=[(11, 'lob.catch-0.22'), (12.2, 'lob.catch+0.04'), (16, 'finish.make+0.14')],
           cam=Look(['O5', 'rim', [0, 1.4, 3.6]], yaw=(124, 150), pitch=92, fov=46, tall=0.76, wide=0.74, at=(0.5, 0.51), calm=0.6), style='signatureV2')


def players():
    row, wedge = 'gev2-lineup', 'gev2-lineup-wedge'
    if not (ANIM / f'{row}.anim.json').exists():
        return players_without_lineup()
    F.shot('team', 16, 18, play=wedge if (ANIM / f'{wedge}.anim.json').exists() else row, time=[(16, 0.9), (18, 1.7)],
           cam=Look(['O1:core'], yaw=(-7, 2), pitch=88, fov=52, tall=0.60, wide=0.96, at=(0.5, 0.56), push=(1.16, 1.0), low=0.3), style='cinematic3d')
    S = Stage.get(row)

    def along(S, sec, t_of):
        """the camera travels along the row and rests on each of the five: position is a staircase with soft steps"""
        import numpy as np
        P = np.array([S.points([f'O{i}:chest'], np.array([1.5]))[0].mean(0) for i in range(1, 6)])
        b = np.asarray(sec) / F.s(1) - 18
        k = np.clip((b + 0.35) / 2, 0, 4.999)
        i, u = np.floor(k).astype(int), k % 1
        go = np.clip((u - 0.0) / 0.34, 0, 1)
        go = go * go * (3 - 2 * go)
        x = np.where(i > 0, P[np.maximum(i - 1, 0), 0] * (1 - go) + P[i, 0] * go, P[0, 0])
        z = np.where(i > 0, P[np.maximum(i - 1, 0), 2] * (1 - go) + P[i, 2] * go, P[0, 2])
        o = []
        for j in range(len(b)):
            creep = 1 - 0.035 * (b[j] % 2) / 2
            o.append({'type': 'orbit', 'target': [float(x[j]), float(P[0, 1]), float(z[j]) + 0.02], 'dist': 2.75 * creep, 'pitch': 87, 'yaw': float(8 - 1.6 * b[j]), 'fov': 32})
        return o
    F.shot('five', 18, 28, play=row, time=[(18, 1.7), (28, 5.6)], cam=along, style='cinematic3d')
    F.shot('cloth', 28, 29, play=row, time=[(28, 2.0), (29, 2.3)], cam=Look(['O2:chest', 'O2:hips'], yaw=(26, 18), pitch=86, fov=26, tall=0.44, wide=0.95, at=(0.5, 0.52), calm=0.1), style='cinematic3d')
    F.shot('hand', 29, 30, play=row, time=[(29, 2.0), (30, 2.3)], cam=Look(['ball'], yaw=(-70, -76), pitch=84, fov=28, tall=0.44, wide=0.66, at=(0.46, 0.50), calm=0.1), style='cinematic3d')
    F.shot('shoe', 30, 31, play=row, time=[(30, 2.0), (31, 2.3)], cam=Look(['O1:feet'], yaw=(-62, -70), pitch=83, fov=28, tall=0.3, wide=0.6, at=(0.5, 0.6), calm=0.1, low=0.08), style='cinematic3d')
    F.shot('face', 31, 32, play=row, time=[(31, 'look.O4+0.4'), (32, 'look.O4+0.7')], cam=Look(['O4:face'], yaw=(14, 8), pitch=88, fov=26, tall=0.42, wide=0.8, at=(0.5, 0.46), calm=0.1), style='cinematic3d')
    for i in range(5):
        pass
    F.layer('lineup', 18, 28, y=0.105, size=150, items=[{'id': f'O{i + 1}', 'role': ROLE[f'O{i + 1}'], 'line': f"{HEIGHT[f'O{i + 1}']} m", 'at': round(F.s(2 * i), 4)} for i in range(5)])
    void = S
    del void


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
    F.shot('dribble', 32, 35, play='gev2-iso', time=[(32, 0.55), (35, 1.35)], cam=Look(['O2:handR', 'O2:knL', 'O2:knR', 'O2:toeL', 'O2:toeR'], yaw=(98, 86), pitch=84, fov=30, tall=0.60, wide=0.84, at=(0.5, 0.55), calm=0.6), style='signatureV2')
    F.shot('crossover', 35, 40, play='gev2-iso', time=[(35, 1.86), (36, 2.02), (39, 2.5), (40, 2.9)], cam=Look(['O2:core', 'X2:core', 'ball'], yaw=(98, 126), pitch=86, fov=34, tall=0.62, wide=0.90, at=(0.5, 0.55), calm=0.6), style='signatureV2')
    F.shot('feet', 40, 42, play='gev2-hammer', time=[(40, 'jab.start+0.05'), (42, 'jab.end+0.05')], cam=Look(['O1:toeR', 'O1:heelR', 'O1:anR'], yaw=(52, 40), pitch=84, fov=28, tall=0.9, wide=0.40, at=(0.52, 0.64), calm=0.35, low=0.08), style='signatureV2')
    F.shot('pullup', 42, 46, play='gev2-iso', time=[(42, 3.35), (44.6, 'shot.release-0.06'), (46, 'shot.release+0.22')], cam=Look(['O2:core', 'X2:core', 'ball'], yaw=(84, 62), pitch=88, fov=36, tall=0.64, wide=0.82, at=(0.5, 0.54), calm=0.6), style='signatureV2')
    F.shot('net', 46, 48, play='gev2-iso', cut='ballMatch', time=[(46, 'shot.make-0.12'), (48, 'shot.make+0.34')], cam=Look(['rim', [0, 1.575, 2.5]], yaw=(20, 12), pitch=103, fov=34, tall=0.40, wide=0.62, at=(0.5, 0.48)), style='signatureV2')


def screens():
    F.shot('hammer', 48, 54, play='gev2-hammer', time=[(48, 'drive.start+0.15'), (54, 'skip.release-0.08')], cam=Look(['O1:core', 'O4:core', 'X2:core', 'O2:core', 'ball'], yaw=(64, 72), pitch=(70, 67), fov=42, tall=0.68, wide=0.90, at=(0.5, 0.54), calm=1.0), style='signatureV2',
           effects=[{'effect': 'helpCommit', 'event': 'help_commit-5', 'beats': [2.0, 5.0]}])
    F.shot('contact', 54, 58, play='gev2-hammer', time=[(54, 'skip.release-0.05'), (56, 'contact.ham'), (58, 'contact.ham+0.18')], cam=Look(['O4:core', 'X2:core', 'O2:core'], yaw=(92, 82), pitch=85, fov=34, tall=0.56, wide=0.88, at=(0.5, 0.55)), style='signatureV2',
           effects=[{'effect': 'screenImpact', 'event': 'screen_impact-15', 'beats': [1.6, 3.9]}])
    F.shot('corner', 58, 64, play='gev2-hammer', time=[(58, 'skip.catch-0.12'), (60, 'shot.release-0.03'), (63, 'shot.make'), (64, 'shot.make+0.4')], cam=Look(['O2', 'rim'], yaw=(-64, -72), pitch=88, fov=46, tall=0.70, wide=0.74, at=(0.5, 0.52), low=0.4), style='signatureV2',
           effects=[{'effect': 'openShooter', 'event': 'open_shooter-17', 'beats': [0.2, 2.0]}])


def space():
    F.shot('overload', 64, 69, play='gev2-zone23', time=[(64, 'superiority-12.t0+0.05'), (69, 'superiority-12.t1-0.2')], cam=Look(['O2', 'O3', 'O5', 'X2', 'X4', 'X5'], yaw=(26, 6), pitch=(58, 62), fov=36, tall=0.6, wide=0.88, at=(0.5, 0.54), calm=1.0), style='tacticalPro',
           effects=[{'effect': 'superiority', 'event': 'superiority-12', 'beats': [0.3, 4.9]}])
    F.shot('closeout', 69, 72, play='gev2-rotation', time=[(69, 'closeout-19.t0+0.06'), (72, 'closeout-19.t1-0.14')], cam=Look(['X4:core', 'O3:core'], yaw=(56, 84), pitch=66, fov=36, tall=0.5, wide=0.86, at=(0.5, 0.52)), style='signatureV2',
           effects=[{'effect': 'closeoutDistance', 'event': 'closeout-19', 'beats': [0.1, 2.9]}])
    walk = Look(['O1:core', 'O4:core', 'O5:core', 'X4:core', 'X3:core'], yaw=[(0, 44), (0.62, 78), (1, 92)], pitch=62, fov=38, tall=0.60, wide=0.88, at=(0.5, 0.55), calm=0.9)
    finish = Look(['O4:core', 'ball', 'rim'], yaw=[(0, 60), (0.62, 88), (1, 138)], pitch=82, fov=40, tall=0.66, wide=0.80, at=(0.5, 0.52), calm=0.9)
    F.shot('read', 72, 80, play='gev2-zone23', time=[(72, 'DECISION-0.32'), (72.7, 'DECISION'), (77.0, 'DECISION+0.004'), (80, 'finish.make-0.12')], cam=blend(walk, finish, 76.6, 78.8), style='darkElite',
           effects=[{'effect': 'decisionTree', 'event': 'decision-28', 'beats': [0.75, 5.0], 'frozen': True}])


def worlds():
    F.shot('worlds', 80, 88, play='gev2-rotation', time=[(80, 'drive.start+0.05'), (88, 'kick.release-0.1')], cam=Look(['O2:core', 'ball'], yaw=(-104, -164), pitch=85, fov=36, tall=0.54, wide=0.8, at=(0.5, 0.56), calm=0.9),
           worlds=[(w, i) for i, w in enumerate(WORLDS)], overrides={'kits': {'O': 'navy', 'X': 'white'}})
    F.shot('withball', 88, 90, play='gev2-rotation', time=[(88, 'kick.release-0.06'), (90, 'kick.catch+0.05')], cam=Look(['O2:core', 'O4:core', 'ball'], yaw=(48, 62), pitch=86, fov=44, tall=0.6, wide=0.84, at=(0.5, 0.55)), style='signatureV2')
    F.shot('above', 90, 92, play='gev2-rotation', time=[(90, 'extra.release-0.05'), (92, 'extra.catch+0.1')], cam=Look(['ball', 'O4', 'O3', 'X4'], yaw=(20, 8), pitch=14, fov=40, tall=0.6, wide=0.8), style='signatureV2')
    F.shot('shoulder', 92, 94, play='gev2-rotation', time=[(92, 'shot.release-0.25'), (94, 'shot.release+0.55')], cam=Look(['O3:core', 'O3:handR', 'O3:handL', 'rim'], yaw=(-24, -32), pitch=88, fov=42, tall=0.70, wide=0.80, at=(0.5, 0.53)), style='signatureV2')
    F.shot('iron', 94, 96, play='gev2-rotation', time=[(94, 'shot.make-0.42'), (96, 'shot.make+0.3')], cam=Look(['rim', 'ball'], yaw=(-86, -78), pitch=60, fov=44, tall=0.4, wide=0.6, at=(0.46, 0.5)), style='signatureV2')


def before_now():
    """the old engine's pictures, a sweep of light, the new engine from the same place at the same second; the play runs on through the sweep"""
    for k, (name, b) in enumerate([('spain-wide', 96), ('iso-close', 102)]):
        d = SEQ / f'old-{name}'
        if not (d / 'README.json').exists():
            d = SEQ / 'old-spain-wide'
            print('showcase: no plates', name)
        J = json.loads((d / 'README.json').read_text())
        b1, T = b + 2.7, [(b + t * F.bpm / 60, p) for t, p in J['time']]
        F.shot(f'old{k}', b, b1, still={'src': f'gev2/seq/{d.name}/####.jpg', 'stillN': J['frames'], 'stillStep': 1, 'stillFrom': 0})
        F.shot(f'new{k}', b1, b + 6, play=J['play'], time=T, cam={'keys': J['camera'], 'zero': F.f(b) / F.fps}, cut={'type': 'goldSweep', 'frames': 14}, style='signatureV2')


def ending():
    """the ten players in the lit hall; on the last stroke the lights go out and the name stays"""
    wedge, lit, dark = 'gev2-lineup-wedge', {'key': 1.0, 'hall': 1.0, 'rim': 1.0}, {'key': 0.0, 'hall': 0.03, 'rim': 1.0}
    F.shot('end', 108, 112, play=wedge, time=[(108, 3.4), (112, 5.4)], cam=Look(['O1:core', 'O2:core', 'X1:core'], yaw=(5, -3), pitch=88, fov=44, tall=0.44, wide=0.80, at=(0.5, 0.72), push=(0.98, 1.10), low=0.16), style='signatureV2',
           house=[{'at': 0, **lit}, {'at': 3.88, **lit}, {'at': 4.0, **dark}])
    F.layer('closing', 109, None, line='Graphics Engine V2', ground=False, w=0.5, y=0.25, pace=1.25)


def words():
    C = [(16.3, 18.0, '01', 'Players'), (32.2, 35, '02', 'Movement'), (48.2, 51, '03', 'Screens'), (64.2, 67, '04', 'Space'), (80.2, 84, '05', 'One play, eight worlds'), (96.1, 98.4, '06', 'Before'), (98.9, 101.8, '06', 'Now'), (102.1, 104.4, '06', 'Before'), (104.9, 107.8, '06', 'Now')]
    for a, b, n, t in C:
        F.layer('chapter', a, b, n=n, title=t)


def sound():
    lib = 'template/public/sfx/e2a/'
    F.sound(lib + '04_deep_whooshes/whoosh_deep_a.flac', 98.7, -16, 0.35)
    F.sound(lib + '04_deep_whooshes/whoosh_deep_a.flac', 104.7, -16, 0.35)


if __name__ == '__main__':
    for part in (opening, players, movement, screens, space, worlds, before_now, ending, words, sound):
        part()
    F.write(sys.argv[1] if len(sys.argv) > 1 else '/tmp/gev2/out/show/edit.json')
