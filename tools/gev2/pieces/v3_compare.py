#!/usr/bin/env python3
"""E2A Graphics Engine V3.0 · E2A_GRAPHICS_ENGINE_V21_VS_V3_COMPARISON: the same edit drawn by two engines, beside each other. About 50 s, 1080x1920, no music by default.

    python3 tools/gev2/pieces/v3_compare.py edit   --out D                       the source edit (no words, no graphics) + the scene table, written to D/src.json, D/scenes.json
    python3 tools/gev2/pieces/v3_compare.py render --out D --side v21|v3|light [--draft]     draws one side through the lock (gev2-export.mjs; --draft = every 14th frame, half size)
    python3 tools/gev2/pieces/v3_compare.py film   --out D [--draft] [--sheet x.jpg] [--table table.json] [--music music/cinematic/cine-05.mp3]
    python3 tools/gev2/pieces/v3_compare.py all    --out D [--draft]            the four steps one after the other (the ONE command; see docs/graphics-engine-v2/kit/V3_FILMS.md)

Sides: v21 = the V2.1 bundle (sources of b48dbcb, V2.1 bodies), v3 = the V3 bundle (this branch, V3 bodies), light = the V3 bundle, one shot in style F (hybridV3), the only scene
where the right half is not the same style: its title says so. Both halves of every other scene come from ONE edit file: same plays, cameras, lens, light, instant,
framing, length and size. The cameras are frozen numbers: the bench scenes keep the keys of bench21.py, the reel scenes the keys of the reel cut
(/tmp/gev2/reel21/edit_v001_final.json), the close-ups are solved once on the V2.1 bodies (--cam-bodies) and then written down. A camera solved on better bodies would hide
what has changed.

What the film shows: face, skin, uniform, hands at a catch, feet in a stop, dribble, defence, screen, shot, dunk, run, lay-up, three, inside finish, the whole play
(court, crowd), light, and the open problems (O1's long step round the first screen, the thigh touch at the second screen) at half speed. Labels say "V2.1" / "V3.0" and
what to look at; the last card lists measured figures (JSON, from bench_v3.py) with their verdict, worse ones included.
"""
import argparse
import json
import os
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / 'tools/gev2'), str(R / 'tools/gev2/pieces')]
FPS = 30
REEL = '/tmp/gev2/reel21/edit_v001_final.json'
BUNDLE = {'v21': '/tmp/gev3/films/bundle21', 'v3': '/tmp/gev3/films/bundle3', 'light': '/tmp/gev3/films/bundle3'}
TEMPLATE = {'v21': os.environ.get('GEV2_V21_TEMPLATE', '/tmp/gev3/films/v21src/template'), 'v3': str(R / 'template'), 'light': str(R / 'template')}
STRIP = ('floor', 'fx', 'labels', 'calm', 'effects', 'judge')         # graphics of the reel cut: not part of the realism comparison

#: the order of the film. kind: bench (scene of bench21.py), close (solved here, see CLOSE), reel (shot of the reel cut, film seconds a..b of that shot)
#: title, what to look at (one line, plain), speed word
SCENES = [
    ('reel', (1, 0.0, 1.0), 'Lay-up', 'The cut finish: V2.1 stops in the air and jumps straight up; V3 keeps its run (layup in stride)', 'REAL SPEED'),
    ('close', 'face', 'Face', 'Nose, beard in shade, skin tone, eyes', 'REAL SPEED'),
    ('close', 'jersey', 'Uniform', 'Number, cloth, the face of the defender', 'REAL SPEED'),
    ('close', 'catch', 'Hands', 'Catch: do the hands meet the ball without a jump?', 'HALF SPEED'),
    ('close', 'stop', 'Feet', 'Stop before the pull-up: the planted foot must not slide', 'HALF SPEED'),
    ('bench', 'iso', 'Dribble', 'Crossover, beaten defender, pull-up, net', 'REAL SPEED'),
    ('bench', 'spain', 'Screen', 'Ball screen, back screen, lob (the lob hand is unchanged)', 'REAL SPEED'),
    ('bench', 'drive', 'Defence', 'Drive, help, kick-out (defence behaviour unchanged)', 'REAL SPEED'),
    ('bench', 'shot', 'Shot', 'Catch, closeout, shot, net', 'REAL SPEED'),
    ('bench', 'dunk', 'Finish', 'Catch, take-off, wrists before the dunk, landing', 'REAL SPEED'),
    ('reel', (0, 0.0, 2.4), 'Run', 'Reel play: two screens; O1 runs round the first', 'REAL SPEED'),
    ('close', 'lunge', 'Still open', "O1's first step round the screen is still long (open); the thigh touch at 7.97 s is gone in V3", 'HALF SPEED'),
    ('reel', (7, 0.0, 2.8), 'Three', 'Last dribble, feet, wrist, arc, net', 'REAL SPEED'),
    ('reel', (10, 0.0, 2.3), 'Inside', 'The screener takes the paint and finishes', 'REAL SPEED'),
    ('reel', (3, 2.5, 8.5), 'Full play', 'Ten men, court, crowd: the whole zone moves', 'SAME TIME MAP'),
    ('light', 'light', 'Light', 'Default light is the same; V3 adds style F (option)', 'REAL SPEED'),
]
#: measured figures for the last card: V3_STATE.md, handover 1 (bench_v3.py). Replace with the frozen V3 numbers through --table
TABLE = {'title': 'What the\njudges measured', 'sub': 'bench_v3.py, V2.1 bodies against V3 bodies',
         'rows': [['Planted foot drift, bench (cm)', '2.52', '0.88', 'better'], ['Planted foot drift, reel (cm)', '1.38', '1.16', 'better'],
                  ['Hops and floats, bench + reel', '17', '0', 'better'], ['Judge alerts, bench + reel', '18', '1', 'better'],
                  ['Wrist before the dunk (deg)', '52.8', '22.1', 'better'], ['Bodies overlapping, reel (frames)', '16', '16', ''],
                  ['Crossed feet, reel', '5', '6', 'worse']],
         'note': 'Unchanged: defence behaviour, the lob hand,\nO1 round the screen. At phone size most of\nthe change is in feet and hands.'}


# ------------------------------------------------------------------------------------------------------------------ the source edit
def trim(shot, a, b):
    """seconds a..b of a shot of the reel cut: its camera keys (one per frame) and its time map, shifted to 0"""
    import tactical as T
    s = {k: v for k, v in shot.items() if k not in STRIP}
    n = int(round((b - a) * FPS))
    keys = sorted(shot['camera'], key=lambda q: q['at'])
    cam = []
    for f in range(n + 1):
        t = a + f / FPS
        k = min(keys, key=lambda q: abs(q['at'] - t))
        cam.append({**k, 'at': round(f / FPS, 5), 'ease': 'linear'})
    time = [[round(f / FPS, 5), round(T.play_at(shot['time'], a + f / FPS), 5)] for f in range(0, n + 1, 3)] + ([[round(n / FPS, 5), round(T.play_at(shot['time'], b), 5)]] if n % 3 else [])
    s.update(duration=round(n / FPS, 6), camera=cam, time=time)
    return s


def closeups(reel):
    """the close-ups, solved on the V2.1 bodies with the camera tools of beatfilm (one Film, one beat = one second); returns {name: shot}"""
    from beatfilm import Film, Look, Stage
    F = Film(bpm=60, tail=0)
    social = {'style': 'socialV21', 'look': 'social', 'shotClock': 14}
    five = 'gev2-lineup-five'
    y = Stage.get(five).play['gev2']['media']['yaw']['O4']
    hide = {q: {'hide': True} for q in ('O1', 'O2', 'O3', 'O5', 'ball')}
    at = 0.0

    def put(name, dur, **k):
        nonlocal at
        F.shot(name, at, at + dur, **k)
        at += dur
    put('face', 2.0, play=five, time=[(at, 'portrait+0.1'), (at + 2.0, 'portrait+2.1')], cam=Look(['O4:bust'], yaw=(y - 7, y + 4), pitch=88, fov=24, tall=0.54, wide=0.9, at=(0.5, 0.47), calm=0.6, push=(1.05, 0.96)), players=hide, **social)
    put('jersey', 1.5, play='gev2-iso', time=[(at, 'probe.start'), (at + 1.5, 'probe.start+1.5')], cam=Look(['O2:chest', 'O2:neck', 'O2:pelvis', 'X2:top'], yaw=(42, 54), pitch=85, fov=32, tall=0.42, wide=0.66, at=(0.5, 0.45), calm=1.0, hold=0.35), **social)
    put('catch', 2.4, play='gev2-rotation', time=[(at, 'extra.catch-0.6'), (at + 2.4, 'extra.catch+0.6')], cam=Look(['O3:handL', 'O3:handR', 'O3:chest', 'O3:head'], yaw=(166, 174), pitch=86, fov=28, tall=0.40, wide=0.62, at=(0.5, 0.45), calm=0.8, hold=0.5), **social)
    put('stop', 1.8, play='gev2-iso', time=[(at, 'drive.end-0.7'), (at + 1.8, 'drive.end+0.2')], cam=Look(['O2:feet', 'O2:knL', 'O2:knR'], yaw=(175, 185), pitch=84, fov=28, tall=0.42, wide=0.6, at=(0.5, 0.55), calm=0.8, low=0.14, hold=0.6), **social)
    # O1 round the first screen in the reel play: the yaw of the reel camera at that moment, closer
    s0 = reel['shots'][0]
    yaw = float(np.mean([k['rig']['yaw'] for k in s0['camera'] if 1.0 <= k['at'] <= 1.9]))
    put('lunge', 2.0, play='gev2-z212-cut', time=[(at, 7.1), (at + 2.0, 8.1)], cam=Look(['O1', 'X1:core', 'O2:core'], yaw=(yaw - 3, yaw + 3), pitch=84, fov=30, tall=0.62, wide=0.8, at=(0.5, 0.5), calm=0.8, hold=0.5, low=0.3),
        overrides=s0.get('overrides'), **social)
    E = F.build()
    out = {}
    for s in E['shots']:
        s.pop('cam', None)
        out[s['id']] = s
    return out


def build(cam_bodies):
    os.environ['GEV2_ANIM'] = cam_bodies           # beatfilm reads it at import: the close-up cameras are solved on these bodies
    import bench21
    reel = json.loads(pathlib.Path(REEL).read_text())
    bench, table = bench21.build('after')
    bench = {t['scene']: s for t, s in zip(table, bench['shots'])}
    close = closeups(reel)
    shots, scenes, light, at = [], [], None, 0
    for kind, key, title, look, speed in SCENES:
        if kind == 'bench':
            s = bench[key]
        elif kind == 'reel':
            i, a, b = key
            s = trim(reel['shots'][i], a, b)
        elif kind == 'close':
            s = close[key]
        else:       # light: the three of the reel at real speed, socialV21 on both halves; the right half is drawn again in style F
            s = trim(reel['shots'][7], 0.0, 2.0)
            light = {**json.loads(json.dumps(s)), 'style': 'hybridV3', 'overrides': {'kits': (s.get('overrides') or {}).get('kits', {})}}
        s = {k: v for k, v in s.items() if k not in STRIP}
        s['again'] = 'comparison film: every moment is shown once per scene, some plays twice'
        n = int(round(s['duration'] * FPS))
        scenes.append({'title': title, 'sub': look, 'speed': speed, 'range': [at, at + n], **({'right': 'light'} if kind == 'light' else {}), 'play': s['play']['id'] if isinstance(s.get('play'), dict) else None})
        shots.append(s)
        at += n
    src = {'format': 'reel', 'fps': FPS, 'tier': 'PRODUCTION', 'id': 'v3-compare-src', 'shots': shots}
    lt = {'format': 'reel', 'fps': FPS, 'tier': 'PRODUCTION', 'id': 'v3-compare-light', 'shots': [light]}
    return src, lt, scenes


# ------------------------------------------------------------------------------------------------------------------ drawing the sides
def render(out, side, draft, frames=None):
    """one side through the lock; draft = every 14th frame at half size (the frames of the full film are a separate folder)"""
    src = out / ('light.json' if side == 'light' else 'src.json')
    if side == 'v3' and (out / 'src_v3.json').exists():      # the V3 side carries the V3 look of the floor and basket (pieces/looks.json)
        src = out / 'src_v3.json'
    tag = 'draft' if draft else 'full'
    film = out / f'{side}_{tag}.mp4'
    cmd = ['node', 'scripts/gev2-export.mjs', str(src), str(film), '--preset', 'reel', '--serve', BUNDLE[side], '--frames', str(out / f'{side}_{tag}.frames'), '--budget', '85', '--segment', '45']
    if draft:
        cmd += ['--scale', '0.5', '--step', str(draft)]
    if frames:
        cmd += ['--range', frames]
    print(' '.join(cmd), f'(in {TEMPLATE[side]})', flush=True)
    return subprocess.run(cmd, cwd=TEMPLATE[side]).returncode


# ------------------------------------------------------------------------------------------------------------------ the film
def film(out, draft, table, music, sheet=None):
    import compare_film as CF
    from PIL import Image, ImageDraw
    scenes = json.loads((out / 'scenes.json').read_text())
    tag = 'draft' if draft else 'full'
    dirs = {q: out / f'{q}_{tag}.frames' for q in ('v21', 'v3', 'light')}
    step = draft or 1
    W, H, PW, PH, TOP, XL, XR = CF.W, CF.H, CF.PW, CF.PH, CF.TOP, CF.XL, CF.XR
    spec = {'left': {'name': 'V2.1'}, 'right': {'name': 'V3.0'}, 'title': ['V2.1', 'V3.0'], 'foot': 'E2A Innovation Lab. Internal comparison, not for publication.',
            'sub': 'Same plays, cameras, instant,\nframing and length. V3 side: V3\nfloor and basket. Difficult cases in.', 'table': table}
    S = CF.make(spec)
    T = [('title', None, 0)] * CF.TITLE
    for i, s in enumerate(scenes):
        a, b = s['range']
        T += [('scene', i, f) for f in range(a, b)]
    T += [('table', None, 0)] * CF.TABLE
    plates = {}

    def plate(i):
        if i not in plates:
            s = scenes[i]
            im = S['ground'].copy()
            d = ImageDraw.Draw(im)
            im.paste(S['logo'], (W - 40 - S['logo'].width, 44), S['logo'])
            d.text((56, 52), f'{i + 1} / {len(scenes)}', font=CF.font('inter', 34, 700), fill=CF.GOLD)
            d.text((54, 92), s['title'].upper(), font=CF.font('anton', 118), fill=CF.WHITE)
            g = CF.font('inter', 30, 800)
            y = TOP + PH + 30 + 24
            d.text((W - 24 - d.textlength(s['speed'], font=g), y), s['speed'], font=g, fill=CF.WHITE)
            d.text((56, y + 70), 'LOOK AT', font=g, fill=CF.GOLD)
            f = CF.font('inter', 46, 600)
            words, line, y = s['sub'].split(), '', y + 120
            for w in words:                                  # the line of the scene under the pictures, never over the margin
                if d.textlength(f'{line} {w}'.strip(), font=f) > W - 112:
                    d.text((56, y), line, font=f, fill=CF.WHITE)
                    line, y = w, y + 62
                else:
                    line = f'{line} {w}'.strip()
            d.text((56, y), line, font=f, fill=CF.WHITE)
            right = 'V3.0 · style F' if s.get('right') == 'light' else 'V3.0'
            for x, name, c in ((XL, 'V2.1', CF.QUIET), (XR, right, CF.GOLD)):
                d.text((x + 6, TOP - 60 + 30), name, font=CF.font('inter', 42, 800), fill=c)
                d.rectangle([x, TOP - 8 + 30, x + PW - 1, TOP - 4 + 30], fill=c)
            CF.foot(d, S)
            plates[i] = im
        return plates[i]

    def pic(folder, f, start):
        """frame f of a side; a draft has only every `step`-th frame: the nearest drawn one, never a picture of another scene"""
        g = f - f % step if draft else f        # the exporter draws frames 0, step, 2 step ... of the whole edit
        p = pathlib.Path(folder) / f'f{g:05d}.jpg'
        if not p.exists():
            im = Image.new('RGB', (PW, PH), (30, 30, 30))
            ImageDraw.Draw(im).text((20, 20), 'not drawn', fill=(200, 200, 200))
            return im
        return Image.open(p).convert('RGB').resize((PW, PH), Image.LANCZOS)

    def draw(item):
        kind, i, f = item
        if kind != 'scene':
            return S[kind]
        s, im = scenes[i], plate(i).copy()
        a = s['range'][0]
        im.paste(pic(dirs['v21'], f, a), (XL, TOP + 30))
        im.paste(pic(dirs['light'], f - a, 0) if s.get('right') == 'light' else pic(dirs['v3'], f, a), (XR, TOP + 30))
        return im

    print(f'{len(T)} frames, {len(T) / FPS:.2f} s')
    if sheet:
        pick = [CF.TITLE // 2] + [CF.TITLE + sum(q['range'][1] - q['range'][0] for q in scenes[:i]) + (s['range'][1] - s['range'][0]) // 2 for i, s in enumerate(scenes)] + [len(T) - 1]
        ims = [draw(T[k]).resize((360, 640), Image.LANCZOS) for k in pick]
        cols = 6
        sh = Image.new('RGB', (cols * 360, -(-len(ims) // cols) * 640))
        for n, im in enumerate(ims):
            sh.paste(im, (n % cols * 360, n // cols * 640))
        sh.save(sheet, quality=88)
        print(sheet)
    video = out / f'E2A_GRAPHICS_ENGINE_V21_VS_V3_COMPARISON{"_DRAFT" if draft else ""}.mp4'
    with tempfile.TemporaryDirectory() as tmp:
        silent = pathlib.Path(tmp) / 'v.mp4'
        size = f'{W // 2}x{H // 2}' if draft else f'{W}x{H}'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast' if draft else 'medium', '-crf', '23' if draft else '17',
                              '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', f'scale={size}:out_color_matrix=bt709:out_range=tv', '-movflags', '+faststart', str(silent)], stdin=subprocess.PIPE)
        last, data = None, b''
        for item in T:
            key = item if item[0] == 'scene' and not draft else (item[0], item[1], item[2] // step if item[0] == 'scene' else 0)
            if key != last:
                last, data = key, draw(item).tobytes()
            p.stdin.write(data)
        p.stdin.close()
        if p.wait():
            sys.exit('ffmpeg failed')
        if music:
            from audio_finish import finish
            wav = str(pathlib.Path(tmp) / 'a.wav')
            finish({'duration': len(T) / FPS, 'lufs': -14, 'tp': -1.5, 'tracks': [{'src': str(R / music), 'from': 0, 'at': 0, 'fadeIn': 0.03, 'fadeOut': 0.8}]}, wav)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', str(video)], check=True)
        else:
            subprocess.run(['cp', str(silent), str(video)], check=True)
    print(video, f'{video.stat().st_size / 1e6:.1f} MB')
    return video


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('step', choices=['edit', 'render', 'film', 'all'])
    q.add_argument('--out', default='/tmp/gev3/films/compare')
    q.add_argument('--side', choices=['v21', 'v3', 'light'])
    q.add_argument('--draft', nargs='?', const=14, type=int, default=0, help='every N-th frame (default 14) at half size')
    q.add_argument('--range', help='only these frames of the source edit, e.g. 120-125 (timing)')
    q.add_argument('--cam-bodies', default=os.environ.get('GEV2_ANIM_V21', '/tmp/gev3/films/anim21'), help='bodies the close-up cameras are solved on (V2.1)')
    q.add_argument('--table', help='JSON of the last card (title, sub, rows [[name, V2.1, V3, better|worse|""]], note); default: V3_STATE handover 1')
    q.add_argument('--music', help='a track of the repository library, e.g. music/cinematic/cine-05.mp3 (-14 LUFS); default: silent')
    q.add_argument('--sheet', help='contact sheet: one picture per scene')
    q.add_argument('--v21-bundle', default=BUNDLE['v21']), q.add_argument('--v3-bundle', default=BUNDLE['v3']), q.add_argument('--v21-template', default=TEMPLATE['v21'])
    a = q.parse_args()
    BUNDLE.update(v21=a.v21_bundle, v3=a.v3_bundle, light=a.v3_bundle)
    TEMPLATE['v21'] = a.v21_template
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.step in ('edit', 'all'):
        src, lt, scenes = build(a.cam_bodies)
        (out / 'src.json').write_text(json.dumps(src))
        import upgrade as UP
        (out / 'src_v3.json').write_text(json.dumps(UP.replay(UP.upgrade(src, 'v3')[0], R / 'template/tactical/plays/v3')[0]))      # V3: its floor and basket, and the v3 plays of the finishes (same ids and times)
        (out / 'light.json').write_text(json.dumps(lt))
        (out / 'scenes.json').write_text(json.dumps(scenes, indent=1))
        n = scenes[-1]['range'][1]
        for s in scenes:
            print(f"{s['title']:11} {s['play'] or '':16} frames {s['range'][0]:4}-{s['range'][1] - 1:<4} {s['speed']}")
        print(out / 'src.json', f'{n} frames to draw per side ({n / FPS:.1f} s), + {lt["shots"][0]["duration"]} s in style F')
    if a.step == 'render':
        sys.exit(render(out, a.side, a.draft, a.range))
    if a.step == 'all':
        for side in ('v21', 'v3', 'light'):
            if render(out, side, a.draft, a.range):
                sys.exit(f'{side}: the export failed')
    if a.step in ('film', 'all'):
        table = json.loads(pathlib.Path(a.table).read_text()) if a.table else TABLE
        film(out, a.draft, table, a.music, a.sheet)


if __name__ == '__main__':
    main()
