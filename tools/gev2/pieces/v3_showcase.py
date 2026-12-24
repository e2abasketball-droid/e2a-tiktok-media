#!/usr/bin/env python3
"""E2A Graphics Engine V3.0 · E2A_GRAPHICS_ENGINE_V3_REALISM_SHOWCASE_V001: the best of V3, 9:16, 126 bpm, 80 beats = 38.1 s + 1.3 s of closing card. No voice, no captions.

    GEV2_ANIM=<V3 bodies> python3 tools/gev2/pieces/v3_showcase.py <edit.json> [--style socialV21]       the edit
    cd template && node scripts/gev2-export.mjs <edit.json> <out.mp4> --preset reel --serve <V3 bundle>     the film (music placed and finished at -14 LUFS by the exporter)
    ... --scale 0.5 --step 14 = a draft sheet

Only what V3 really does better, on the plays the engine really plays: faces and skin (line-up portraits), feet that plant in a stop, hands that meet the ball at a catch,
the dunk wrists, and the reel plays (2-1-2 zone, white attack) at real speed. Nothing invented: no extra players, no crowd effects, no words over the pictures except the
title over the first face and the closing logo. Cameras: the frozen keys of the benchmark (bench21.py) and of the reel cut (/tmp/gev2/reel21/edit_v001_final.json) where a
shot of them fits; the close-ups are solved by beatfilm.Look on the bodies of $GEV2_ANIM. Music: music/cinematic/cine-10.mp3 (repository library, synthesised, no
ball or shoe sounds), its bars in the order 8-24, 32-80, 72-88 (the order of the V2 showcase), so its hits fall on beats 16, 32, 48, 64 and its last stroke on beat 80.

beats  picture                                                   play                camera
0-5    lob caught in the air, dunk, landing                      spain-dunk          benchmark `dunk`: low three-quarter, walks round him
5-16   three faces turn into the lens; title over the first      lineup-five         close, long lens (solved)
16-24  crossover, beaten defender, pull-up                       iso                 benchmark `iso`: court level, both bodies
24-28  the stop before the pull-up, 0.5x: the planted foot       iso                 30 cm over the floor (solved)
28-32  hands meet the ball at the catch, 0.5x                    rotation            chest height, close (solved)
32-44  the reel play: two screens, the free man, the lay-up      z212-cut            the reel cut, shots 1, 3, 2
44-54  ten men, the zone moves                                   z212-cut            the reel cut, shot 4 (tactical look, no floor graphics)
54-63  the three; the screener takes the paint                   z212-three, -inside the reel cut, shots 8, 11
63-74  catch, closeout, three; the screens of the Spain set      rotation, spain     behind the shooter (solved); benchmark `spain`
74-80  REPLAY of the dunk at 0.3x from under the basket          spain-dunk          from the floor (solved)
80-    closing card (logo)
"""
import argparse
import json
import os
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from beatfilm import Film, Look, Stage  # noqa: E402
import bench21  # noqa: E402
from v3_compare import REEL, STRIP, trim  # noqa: E402

BPM = 126
B = 60 / BPM
FORM = [(8, 24), (32, 80), (72, 88)]
F = Film(bpm=BPM, music=('music/cinematic/cine-10.mp3', FORM), tail=1.3)


def note(role, why, ids='', *allow):
    return {'role': role, 'why': why, 'essential': [{'ids': ids.split()}] if ids else [], 'allow': list(allow) or ['line', 'angle', 'flight', 'contact']}


def frozen(name, b0, b1, shot, again=None):
    """a finished shot (bench or reel): its own camera keys and time map, placed on beats b0..b1"""
    spec = {k: v for k, v in shot.items() if k not in STRIP + ('camera', 'time', 'duration', 'anim', 'play', 'intel', 'cam', 'again', 'id', 'fps')}
    if again:
        spec['again'] = again
    F.shot(name, b0, b1, play=shot['play']['id'], time=[(b0 + t / B, p) for t, p in shot['time']], cam={'keys': shot['camera'], 'zero': F.s(b0)}, judge=shot.get('cam') or note('action', name), **spec)


def bench(name, b0, b1, style, skip=0.0):
    """a scene of the benchmark: the same cameras as in the comparison film, `skip` seconds into it"""
    e, table = bench21.build('after', [name])
    s = e['shots'][0]
    return trim({**s, 'style': style}, skip, skip + F.s(b1 - b0)) | {'cam': s['cam']}


def real(b0, b1, mark):
    """time map at real speed from a mark on beat b0"""
    return [(b0, mark), (b1, f'{mark}+{F.s(b1 - b0):.4f}' if '-' not in mark[1:] else f"{mark.split('-')[0]}+{F.s(b1 - b0) - float(mark.split('-')[1]):.4f}")]


def build(style):
    social = {'style': style, 'look': 'social', 'shotClock': 14}
    reel = json.loads(pathlib.Path(REEL).read_text())['shots']
    # 0-5 the dunk
    frozen('dunk', 0, 5, bench('dunk', 0, 5, style))
    # 5-16 faces
    five = 'gev2-lineup-five'
    media = Stage.get(five).play['gev2']['media']['yaw']
    for who, b0, b1 in (('O4', 5, 8), ('O3', 8, 11), ('O5', 11, 16)):
        y = media[who]
        hide = {q: {'hide': True} for q in ('O1', 'O2', 'O3', 'O4', 'O5', 'ball') if q != who}
        F.shot(f'face{who[1]}', b0, b1, play=five, time=[(b0, 'portrait+0.1'), (b1, f'portrait+{0.1 + F.s(b1 - b0):.4f}')], players=hide, again='three men of the line-up, one after the other',
               cam=Look([f'{who}:bust'], yaw=(y - 7, y + 4), pitch=88, fov=24, tall=0.54, wide=0.9, at=(0.5, 0.47), calm=0.6, push=(1.05, 0.96)), judge=note('detail', 'a face that turns into the lens'), **social)
    F.layer('chapter', 5.4, 10.6, n='V3.0', title='Realism showcase')
    # 16-24 iso, 24-28 the stop, 28-32 the catch
    frozen('iso', 16, 24, bench('iso', 16, 24, style))
    F.shot('stop', 24, 28, play='gev2-iso', time=[(24, 'drive.end-0.75'), (28, f'drive.end+{F.s(4) / 2 - 0.75:.4f}')], again='the stop again, slow and close',
           cam=Look(['O2:feet', 'O2:knL', 'O2:knR'], yaw=(175, 185), pitch=84, fov=28, tall=0.42, wide=0.6, at=(0.5, 0.55), calm=0.8, low=0.14, hold=0.6), judge=note('detail', 'one shoe plants and carries the body, 0.5x'), **social)
    F.shot('catch', 28, 32, play='gev2-rotation', time=[(28, 'extra.catch-0.55'), (32, f'extra.catch+{F.s(4) / 2 - 0.55:.4f}')],
           cam=Look(['O3:handL', 'O3:handR', 'O3:chest', 'O3:head'], yaw=(166, 174), pitch=86, fov=28, tall=0.40, wide=0.62, at=(0.5, 0.45), calm=0.8, hold=0.5), judge=note('detail', 'both hands meet the ball, 0.5x'), **social)
    # 32-63 the reel plays, with the cameras of the reel cut
    frozen('run', 32, 37, trim(reel[0], 0.0, F.s(5)) | {'cam': reel[0].get('cam')})
    frozen('screens', 37, 42, trim(reel[2], 0.3, 0.3 + F.s(5)) | {'cam': reel[2].get('cam')}, again='the two screens in one picture')
    frozen('layup', 42, 44, trim(reel[1], 0.0, F.s(2)) | {'cam': reel[1].get('cam')}, again='the lay-up after the screens')
    frozen('zone', 44, 54, trim(reel[3], 2.5, 2.5 + F.s(10)) | {'cam': reel[3].get('cam')}, again='the whole play from above')
    frozen('three', 54, 59, trim(reel[7], 0.4, 0.4 + F.s(5)) | {'cam': reel[7].get('cam')}, again='another answer of the same play')
    frozen('inside', 59, 63, trim(reel[10], 0.4, 0.4 + F.s(4)) | {'cam': reel[10].get('cam')}, again='another answer of the same play')
    # 63-74 shot and screens of the benchmark
    F.shot('shot', 63, 68, play='gev2-rotation', time=real(63, 68, 'extra.catch-0.3'), again='the shot after the catch',
           cam=Look(['O3', 'rim', 'ball'], yaw=(-34, -40), pitch=88, fov=48, tall=0.74, wide=0.82, at=(0.5, 0.45), calm=0.9, hold=0.5, low=0.4), judge=note('action', 'catch, closeout, shot, net: over his shoulder', 'O3', 'flight', 'line', 'angle'), **social)
    frozen('spain', 68, 74, bench('spain', 68, 74, style))
    # 74-80 replay of the dunk
    F.shot('replay', 74, 80, play='gev2-spain-dunk', time=[(74, 'finish.make-0.46'), (77, 'finish.make'), (80, 'finish.make+0.306')], again='the dunk again, slow, from under the basket',
           cam=Look(['O5', 'rim', 'ball'], yaw=(153, 140), pitch=95, fov=46, tall=0.72, wide=0.70, at=(0.57, 0.46), calm=0.8, low=0.25), judge=note('hero', 'the same dunk from under the basket, 0.3x', 'O5', 'flight', 'contact', 'line', 'angle', 'replay'), **social)
    F.layer('replay', 74.15, 79.9)
    F.shot('card', 80, 80, still='navy')
    F.layer('closing', 80 - 0.25 / B, None, cover=0.36, logoAt=0.05, pace=1.45, w=0.62)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('out', nargs='?', default='/tmp/gev3/films/show/edit.json')
    a.add_argument('--style', default='socialV21', help='style of the social shots and of the benchmark scenes (styles.ts; hybridV3 = lighting F)')
    a = a.parse_args()
    print('bodies:', os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    build(a.style)
    E = F.write(a.out)
    for s in E['shots']:            # the closing card draws nothing in 3D, but it names a body file: one that is in every bundle of these films
        if s.get('still') == 'navy':
            s['anim'] = 'gev2/anim/gev2-spain-dunk.anim.json'
    pathlib.Path(a.out).write_text(json.dumps(E))


if __name__ == '__main__':
    sys.exit(main())
