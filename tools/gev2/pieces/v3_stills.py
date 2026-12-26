#!/usr/bin/env python3
"""E2A Graphics Engine V3.0 · stills and comparison sheets for the visual showcase (folder 03 VISUAL SHOWCASE).

    python3 tools/gev2/pieces/v3_stills.py stills     --out D [--draft] [--style socialV21]   12 stills of V3, 1080x1920 JPG (q 95), one per moment of STILLS
    python3 tools/gev2/pieces/v3_stills.py characters --out D [--draft]       the five line-up portraits, V2.1 above, V3.0 below, same frame, camera and light
    python3 tools/gev2/pieces/v3_stills.py light      --out D [--draft]       one frame of the reel play in the six lighting styles A-F of styles.ts (V3 bundle)
    python3 tools/gev2/pieces/v3_stills.py movement   --out D [--draft]       movement strips V2.1 against V3 (tools/gev2/follow.py --vs): the stop, the catch, O1 round the screen
    python3 tools/gev2/pieces/v3_stills.py all        --out D [--draft]

Every picture is drawn by the engine through the lock (scripts/gev2-export.mjs); nothing is retouched, sheets only scale and label. A still is a shot of 3 frames in which
the play stands still (the time map holds one play second), so the exporter takes its first frame (--step 3). Cameras: beatfilm.Look, solved on the V3 bodies for the
stills, on the V2.1 bodies for the sheets (both halves use the same numbers). Bundles and bodies: --v21 / --v3 (defaults = the round-2 test folders, see V3_FILMS.md).
"""
import argparse
import json
import os
import pathlib
import subprocess
import sys

R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / 'tools/gev2/pieces'), str(R / 'tools/gev2')]
FPS, N = 30, 3                       # frames per still shot
LIGHT = [('A', 'broadcastV3', 'Broadcast'), ('B', 'cinematic3d', 'Cinematic 3D'), ('C', 'socialV21', 'Social V2.1'), ('D', 'hyperrealV3', 'Hyperreal'), ('E', 'tacticalV21', 'Tactical V2.1'), ('F', 'hybridV3', 'Hybrid (choice)')]
REEL_KITS = {'kits': {'O': 'white', 'X': 'navy'}, 'court': {'key': '#1B466F', 'apron': '#17406A', 'circle': '#1B466F'}}


def stills_list(Look, media):
    """(file name, play, play second, camera, extra spec): the best moments of V3. Faces first, then hands and feet, then the plays"""
    hide = lambda who: {q: {'hide': True} for q in ('O1', 'O2', 'O3', 'O4', 'O5', 'ball') if q != who}      # noqa: E731
    face = lambda who: Look([f'{who}:bust'], yaw=media[who] - 2, pitch=88, fov=24, tall=0.54, wide=0.9, at=(0.5, 0.47))      # noqa: E731
    return [
        ('01_face_O4', 'gev2-lineup-five', 'portrait+1.4', face('O4'), {'players': hide('O4')}),
        ('02_face_O3', 'gev2-lineup-five', 'portrait+1.4', face('O3'), {'players': hide('O3')}),
        ('03_face_O5', 'gev2-lineup-five', 'portrait+1.4', face('O5'), {'players': hide('O5')}),
        ('04_hands_catch', 'gev2-rotation', 'extra.catch+0.03', Look(['O3:handL', 'O3:handR', 'O3:chest', 'O3:head'], yaw=170, pitch=86, fov=28, tall=0.40, wide=0.62, at=(0.5, 0.45)), {}),
        ('05_feet_stop', 'gev2-iso', 'drive.end-0.6', Look(['O2:feet', 'O2:knL', 'O2:knR'], yaw=180, pitch=84, fov=28, tall=0.42, wide=0.6, at=(0.5, 0.55), low=0.14), {}),
        ('06_crossover', 'gev2-iso', 'CROSSOVER', Look(['O2', 'X2:core', 'ball'], yaw=44, pitch=86, fov=40, tall=0.62, wide=0.78, at=(0.5, 0.45), low=0.3), {}),
        ('07_dunk', 'gev2-spain-dunk', 'finish.make-0.04', Look(['O5', 'rim', 'ball'], yaw=110, pitch=84, fov=42, tall=0.72, wide=0.72, at=(0.5, 0.45), low=0.4), {}),
        ('08_dunk_under', 'gev2-spain-dunk', 'finish.make', Look(['O5', 'rim', 'ball'], yaw=146, pitch=95, fov=46, tall=0.72, wide=0.70, at=(0.57, 0.46), low=0.25), {}),
        ('09_screens', 'gev2-z212-cut', 'contact.s1', Look(['O1', 'X1:core', 'O2:core', 'ball'], yaw=None, pitch=84, fov=34, tall=0.62, wide=0.84, at=(0.5, 0.5), low=0.3), {'overrides': REEL_KITS}),
        ('10_three_release', 'gev2-z212-three', 'shot.release+0.03', None, {'overrides': REEL_KITS}),
        ('11_shot_rotation', 'gev2-rotation', 'shot.release+0.05', Look(['O3', 'rim', 'ball'], yaw=-36, pitch=88, fov=48, tall=0.74, wide=0.82, at=(0.5, 0.45), low=0.4), {}),
        ('12_zone_from_above', 'gev2-z212-cut', 'free', None, {'overrides': REEL_KITS, 'look': 'tactical'}),
    ]


def reel_cam(i, sec):
    """camera of shot i of the reel cut at its film second `sec` (frozen numbers, the camera of the reel)"""
    from v3_compare import REEL
    s = json.loads(pathlib.Path(REEL).read_text())['shots'][i]
    return min(s['camera'], key=lambda k: abs(k['at'] - sec))['rig'], s


def edit_of(items, bodies, style):
    """items: (name, play, play second, Look | rig dict, spec) -> an edit of still shots, each N frames long"""
    from beatfilm import Stage
    shots, stage = [], {}
    for name, play, t, cam, spec in items:
        S = stage.setdefault(play, Stage(play, anim=pathlib.Path(bodies) / f'{play}.anim.json'))
        sec = S.t(t)
        if not isinstance(cam, dict):
            import numpy as np
            rig = cam.solve(S, np.array([0.0, 1 / FPS]), lambda q: np.full(len(np.atleast_1d(q)), sec))[0]
        else:
            rig = cam
        shot = {'anim': f'gev2/anim/{play}.anim.json', 'play': S.play, **({'intel': S.intel} if S.intel else {}), 'style': style, 'fps': FPS, 'shotClock': 14, 'duration': N / FPS,
                'time': [[0, round(sec, 4)], [N / FPS, round(sec, 4)]], 'camera': [{'at': 0, 'ease': 'linear', 'rig': rig}], 'again': 'stills: one frozen moment each', 'id': name,
                'cam': {'role': 'detail', 'why': name, 'essential': [], 'allow': ['line', 'angle', 'flight', 'contact', 'replay', 'size']}}
        shot.update({k: v for k, v in spec.items() if k != 'style'})
        if spec.get('style'):
            shot['style'] = spec['style']
        shots.append(shot)
    return {'format': 'reel', 'fps': FPS, 'tier': 'PRODUCTION', 'id': 'v3-stills', 'shots': shots}


def v3look(edit):
    """the V3 side carries the V3 look (floor, basket, cloth folds, muscles, hair: pieces/looks.json) and the v3 plays of the finishes"""
    import upgrade as UP
    e = UP.replay(UP.upgrade(edit, 'v3')[0], R / 'template/tactical/plays/v3')[0]
    for s in e['shots']:                 # portraits: the muscle relief (skin.ts RELIEF) breaks the shoulder into lit facets in close-ups (24 Dec, frames 111/180 of the showcase)
        if 'face' in str(s.get('id', '')) and isinstance((s.get('overrides') or {}).get('body'), dict):
            s['overrides']['body']['muscle'] = 0
    return e


def draw(edit, out, name, bundle, template, draft):
    """renders the first frame of every shot; returns the list of picture paths"""
    p = out / f'{name}.json'
    p.write_text(json.dumps(edit))
    frames = out / f'{name}{"_draft" if draft else ""}.frames'
    cmd = ['node', 'scripts/gev2-export.mjs', str(p), str(out / f'{name}.mp4'), '--preset', 'reel', '--serve', bundle, '--frames', str(frames), '--step', str(N), '--budget', '85']
    if draft:
        cmd += ['--scale', '0.5']
    print(' '.join(cmd), f'(in {template})', flush=True)
    r = subprocess.run(cmd, cwd=template, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'{name}: export failed\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}')
    return [frames / f'f{i * N:05d}.jpg' for i in range(len(edit['shots']))]


def label(im, text, sub=None, px=40):
    from PIL import ImageDraw, ImageFont
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(R / 'template/public/inter.woff2'), px)
    f.set_variation_by_axes([800])
    d.rectangle([0, 0, im.width, int(px * (2.6 if sub else 1.6))], fill=(11, 28, 61))
    d.text((14, int(px * 0.25)), text, font=f, fill=(201, 162, 77))
    if sub:
        g = ImageFont.truetype(str(R / 'template/public/inter.woff2'), int(px * 0.75))
        g.set_variation_by_axes([600])
        d.text((14, int(px * 1.4)), sub, font=g, fill=(250, 250, 247))
    return im


def grid(rows, out, cell=(432, 768)):
    """rows of (picture, label, sub) -> one sheet"""
    from PIL import Image
    cols = max(len(r) for r in rows)
    sheet = Image.new('RGB', (cols * cell[0], len(rows) * cell[1]), (11, 28, 61))
    for y, row in enumerate(rows):
        for x, (pic, text, sub) in enumerate(row):
            im = Image.open(pic).convert('RGB').resize(cell, Image.LANCZOS)
            sheet.paste(label(im, text, sub, 30), (x * cell[0], y * cell[1]))
    sheet.save(out, quality=92)
    print(out, sheet.size)


def stills(a):
    from beatfilm import Look, Stage
    media = Stage('gev2-lineup-five', anim=pathlib.Path(a.v3_bodies) / 'gev2-lineup-five.anim.json').play['gev2']['media']['yaw']
    items = []
    for name, play, t, cam, spec in stills_list(Look, media):
        if name == '09_screens':
            rig, _ = reel_cam(0, 1.6)
            cam.yaw = rig['yaw']
        if name == '10_three_release':
            cam, _ = reel_cam(7, 0.6)            # the camera of the reel cut, near the release
        if name == '12_zone_from_above':
            cam, _ = reel_cam(3, 6.4)
        items.append((name, play, t, cam, {**spec, **({'style': 'tacticalV21'} if name.startswith('12') else {})}))
    pics = draw(v3look(edit_of(items, a.v3_bodies, a.style)), a.out, 'stills', a.v3_bundle, str(R / 'template'), a.draft)
    final = a.out / ('stills_draft' if a.draft else 'stills')
    final.mkdir(exist_ok=True)
    from PIL import Image
    for (name, *_), p in zip(items, pics):
        Image.open(p).convert('RGB').save(final / f'E2A_GEV3_STILL_{name}.jpg', quality=95)
    grid([[(p, n.split('_', 1)[1].replace('_', ' '), None) for (n, *_), p in zip(items[k:k + 6], pics[k:k + 6])] for k in (0, 6)], a.out / f'stills_contact{"_draft" if a.draft else ""}.jpg', (360, 640))


def characters(a):
    from beatfilm import Look, Stage
    S = Stage('gev2-lineup-five', anim=pathlib.Path(a.v21_bodies) / 'gev2-lineup-five.anim.json')
    media = S.play['gev2']['media']['yaw']
    hide = lambda who: {q: {'hide': True} for q in ('O1', 'O2', 'O3', 'O4', 'O5', 'ball') if q != who}      # noqa: E731
    items = [(f'face_{w}', 'gev2-lineup-five', 'portrait+1.4', Look([f'{w}:bust'], yaw=media[w] - 2, pitch=88, fov=24, tall=0.54, wide=0.9, at=(0.5, 0.47)), {'players': hide(w)}) for w in ('O1', 'O2', 'O3', 'O4', 'O5')]
    items += [('five', 'gev2-lineup-five', 'group+1.2', Look(['O1:core', 'O2:core', 'O3:core', 'O4:core', 'O5:core'], yaw=25, pitch=88, fov=30, tall=0.62, wide=0.9, at=(0.5, 0.475), low=0.5), {})]
    e = edit_of(items, a.v21_bodies, 'socialV21')            # one edit for both: the cameras are solved once
    p21 = draw(e, a.out, 'characters_v21', a.v21_bundle, a.v21_template, a.draft)
    p3 = draw(v3look(e), a.out, 'characters_v3', a.v3_bundle, str(R / 'template'), a.draft)
    grid([[(p, 'V2.1', n.replace('face_', '')) for (n, *_), p in zip(items, p21)], [(p, 'V3.0', n.replace('face_', '')) for (n, *_), p in zip(items, p3)]], a.out / f'sheet_characters{"_draft" if a.draft else ""}.jpg')


def light(a):
    rig, s = reel_cam(7, 1.0)                     # the three of the reel play, from the camera of the reel cut
    play_sec = float(__import__('numpy').interp(1.0, [k[0] for k in s['time']], [k[1] for k in s['time']]))
    items = [(f'{k}_{st}', 'gev2-z212-three', play_sec, rig, {'style': st, 'overrides': {'kits': REEL_KITS['kits']}}) for k, st, _ in LIGHT]
    e = edit_of(items, a.v3_bodies, 'socialV21')
    pics = draw(e, a.out, 'light', a.v3_bundle, str(R / 'template'), a.draft)
    grid([[(p, f'{k} · {st}', name) for (k, st, name), p in zip(LIGHT[r:r + 3], pics[r:r + 3])] for r in (0, 3)], a.out / f'sheet_light{"_draft" if a.draft else ""}.jpg')


def movement(a):
    """three strips from the comparison film's source edit: the frames are drawn here only where a strip needs them (every 0.2 s), into their own folders"""
    cmp_dir = pathlib.Path(a.compare)
    scenes = {s['title']: s for s in json.loads((cmp_dir / 'scenes.json').read_text())}
    strips = [('Feet', 'O2', 'the stop: does the planted foot stay?', '1.5'), ('Hands', 'O3', 'the catch: hands meet the ball?', '0.95'), ('Still open', 'O1+X1', 'O1 round the screen, thigh touch', '1.35')]      # metres shown around the middle of the body
    tag = '_draft' if a.draft else ''
    from v3_compare import BUNDLE, TEMPLATE
    for side in ('v21', 'v3'):
        for title, *_ in strips:
            f0, f1 = scenes[title]['range']
            src = cmp_dir / ('src_v3.json' if side == 'v3' and (cmp_dir / 'src_v3.json').exists() else 'src.json')
            cmd = ['node', 'scripts/gev2-export.mjs', str(src), str(cmp_dir / f'move_{side}.mp4'), '--preset', 'reel', '--serve', getattr(a, f'{side}_bundle'), '--frames', str(cmp_dir / f'move_{side}{tag}.frames'),
                   '--range', f'{f0}-{f1 - 1}', '--step', '6', '--budget', '85'] + (['--scale', '0.5'] if a.draft else [])
            print(' '.join(cmd), flush=True)
            if subprocess.run(cmd, cwd=TEMPLATE[side] if side == 'v21' else str(R / 'template'), capture_output=True).returncode:
                sys.exit(f'movement {side} {title}: export failed')
    for title, who, why, reach in strips:
        f0, f1 = scenes[title]['range']
        out = a.out / f'sheet_movement_{title.lower().replace(" ", "_")}{tag}.jpg'
        cmd = ['python3', str(R / 'tools/gev2/follow.py'), str(cmp_dir / 'src.json'), str(cmp_dir / f'move_v21{tag}.frames'), str(out), who, f'{f0 / FPS:.4f}', f'{(f0 + (f1 - f0 - 1) // 6 * 6) / FPS:.4f}',
               '--step', '0.2', '--reach', reach, '--vs', str(cmp_dir / ('src_v3.json' if (cmp_dir / 'src_v3.json').exists() else 'src.json')), str(cmp_dir / f'move_v3{tag}.frames'), '--high', '420']
        r = subprocess.run(cmd, env={**os.environ, 'GEV2_ANIM': a.v21_bodies}, capture_output=True, text=True)
        print(r.stdout.strip() or r.stderr[-800:], f'(upper row V2.1, lower row V3.0: {why})')


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('what', choices=['stills', 'characters', 'light', 'movement', 'all'])
    q.add_argument('--out', default='/tmp/gev3/films/stills')
    q.add_argument('--draft', action='store_true', help='half size')
    q.add_argument('--style', default='socialV21', help='style of the stills (hybridV3 = lighting F)')
    q.add_argument('--v21-bodies', default='/tmp/gev3/films/anim21')
    q.add_argument('--v3-bodies', default='/tmp/gev3/films/anim3')
    q.add_argument('--v21-bundle', default='/tmp/gev3/films/bundle21')
    q.add_argument('--v3-bundle', default='/tmp/gev3/films/bundle3')
    q.add_argument('--v21-template', default='/tmp/gev3/films/v21src/template')
    q.add_argument('--compare', default='/tmp/gev3/films/compare', help='folder of v3_compare.py edit (src.json, scenes.json)')
    a = q.parse_args()
    a.out = pathlib.Path(a.out)
    a.out.mkdir(parents=True, exist_ok=True)
    for w in (['stills', 'characters', 'light', 'movement'] if a.what == 'all' else [a.what]):
        {'stills': stills, 'characters': characters, 'light': light, 'movement': movement}[w](a)


if __name__ == '__main__':
    main()
