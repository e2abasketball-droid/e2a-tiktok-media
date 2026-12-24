#!/usr/bin/env python3
"""E2A Graphics Engine V2: the kit (docs/graphics-engine-v2/kit). Short recipes instead of long JSON: names of plays, looks, lights, kits and cameras.

  python3 tools/gev2/kit.py list                                     what the kit has and what it is for
  python3 tools/gev2/kit.py expand recipe.json edit.json             recipe -> complete edit (Gev2Edit) for the linter, the sheets and the exporter
                                                                     (--shot 1: only that shot as a Gev2Spec, for gev2-clip.mjs and for Cycles;
                                                                      --photo cover.jpg: this picture instead of the 3D of the first shot, titles on top)
  python3 tools/gev2/kit.py sheet luces out.jpg --serve <bundle>     one quick real picture of every entry: looks | luces | camaras | equipaciones
                                                                     (--style tacticalPro, --play gev2-iso, --t 2.4: other look, play or second)
  python3 tools/gev2/kit.py colours '#0E5A4A' '#F3EFE4'              can two jerseys be told apart without colour (sun, colour-blind viewer)?
A shot of a recipe is a shot of an edit (EDIT.md) in which these keys are short:
  "play": "gev2-spain"      play, tactical events and baked bodies of template/tactical/plays and $GEV2_ANIM
  "look" "light" "kits"     a name of looks.json, luces.json, equipaciones.json
  "view"                    a name of camaras.json, or {"preset": "elevated", ...parameters of CAMERA.md}: solved with the time map of the shot
Everything else is merged on top, so any field of a spec can be written by hand. Bodies: $GEV2_ANIM or /tmp/gev2/anim.
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

R = Path(__file__).resolve().parents[2]
KIT, TPL = R / 'docs/graphics-engine-v2/kit', R / 'template'
CAM = ['node', '--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs', 'scripts/gev2-cam.mts']
SETS = {'look': 'looks', 'light': 'luces', 'kits': 'equipaciones'}


def load(name):
    return json.loads((KIT / f'{name}.json').read_text())


def merge(a, b):
    """b on top of a, objects are joined key by key"""
    if not (isinstance(a, dict) and isinstance(b, dict)):
        return b
    return {**a, **{k: merge(a[k], v) if k in a else v for k, v in b.items()}}


def pick(name, key):
    d = load(name)
    if key not in d:
        sys.exit(f'{name}.json has no "{key}". There are: {", ".join(d)}')
    return d[key]


def camera(play, view, shot):
    """keys of a camera preset for this shot; the camera command chooses angle, distance and lens"""
    P = {k: v for k, v in view.items() if k != 'preset'}
    P.setdefault('seconds', shot['duration'])
    if shot.get('time'):
        P['time'] = shot['time']
    with tempfile.NamedTemporaryFile(suffix='.json') as f:
        r = subprocess.run([*CAM, 'preset', play, view['preset'], f.name, json.dumps(P)], cwd=TPL, capture_output=True, text=True)
        if r.returncode:
            sys.exit((r.stderr or r.stdout)[-1200:])
        s = json.load(open(f.name))
    return {'camera': s['camera'], 'time': s['time'], 'cam': s['cam']}


def shot(s, note=print):
    s = dict(s)
    play, base = s.pop('play', None), {}
    for k, name in SETS.items():
        if k in s:
            base = merge(base, pick(name, s.pop(k))['shot'])
    view = s.pop('view', None)
    if isinstance(view, str):
        e = pick('camaras', view)
        base, view = merge(base, e.get('shot', {})), e.get('view')
    if isinstance(play, str):
        f = TPL / 'tactical/plays' / f'{play}.json'
        if not f.exists():
            sys.exit(f'no play {play} in template/tactical/plays')
        base['play'], base['anim'] = json.loads(f.read_text()), f'gev2/anim/{play}.anim.json'
        i = f.with_suffix('.intel.json')
        if i.exists():
            base['intel'] = json.loads(i.read_text())
    if view and not s.get('still'):
        base = merge(camera(play, view, s), base)
    return merge(base, s)


def expand(recipe):
    E = {k: v for k, v in recipe.items() if not k.startswith('_')}
    E['shots'] = [shot(s) for s in recipe['shots']]
    return E


def photo(E, file):
    """the first shot shows a finished picture (Cycles, a frame that was retouched) and keeps its titles; the picture travels inside the JSON"""
    f = Path(file)
    if not f.exists():
        sys.exit(f'no picture {f}')
    kind = {'.jpg': 'jpeg', '.jpeg': 'jpeg', '.png': 'png'}[f.suffix.lower()]
    E['shots'][0]['still'] = f'data:image/{kind};base64,' + base64.b64encode(f.read_bytes()).decode()
    return E


def lightness(h):
    """L* of a colour, 0 black to 100 white"""
    c = [int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    y = sum(w * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for w, v in zip((.2126, .7152, .0722), c))
    return 116 * y ** (1 / 3) - 16 if y > .008856 else 903.3 * y


def colours(a, b):
    """difference in lightness; 25 and more is clearly apart (ATHLETES_V2.md, Kits)"""
    d = abs(lightness(a) - lightness(b))
    print(f'{a} L {lightness(a):.0f}, {b} L {lightness(b):.0f}: difference {d:.0f}  {"OK" if d >= 25 else "TOO CLOSE: change one jersey (25 or more)"}')
    return d


def sheet(name, out, a):
    """every entry once, as a shot of 0.2 s of one edit: DEVELOPMENT tier at half size, one start of the browser"""
    from PIL import Image, ImageDraw, ImageFont
    D, S = load(name), []
    for k, e in D.items():
        play, dur = e.get('play', a.play), 0.2
        t = a.t if 'play' not in e else 3.9
        r = {'play': play, 'look': a.style, 'duration': dur, 'time': [[0, t], [dur, t + 0.1]]}
        if name == 'camaras':
            # the preset is solved for four seconds around the moment, the picture is taken in the middle of them
            v = e.get('view')
            c = camera(play, v, {'duration': 4, 'time': [[0, t - 2], [4, t + 2]]}) if v else None
            r = merge(r, e.get('shot', {}))
            if c:
                near = min(c['camera'], key=lambda q: abs(q['at'] - 2))
                r['camera'] = [{'at': 0, 'rig': near['rig']}]
        else:
            r = merge(r, {**e['shot'], 'camera': [{'at': 0, 'rig': {'type': 'orbit', 'target': {'follow': 'O1', 'z': 1.05}, 'dist': 9.5, 'pitch': 66, 'yaw': 16, 'fov': 38}}]})
            if 'style' in e['shot']:
                r.pop('look')
        S.append(shot(r))
    with tempfile.TemporaryDirectory(prefix='gev2-kit-') as d:
        (Path(d) / 'edit.json').write_text(json.dumps({'format': 'reel', 'fps': 30, 'shots': S}))
        r = subprocess.run([sys.executable, str(R / 'tools/gev2/edit_frames.py'), f'{d}/edit.json', f'{d}/raw.jpg', '--frames', ','.join(str(6 * i + 3) for i in range(len(S))), '--serve', a.serve, '--keep', f'{d}/f'],
                           capture_output=True, text=True)
        pics = sorted(Path(d, 'f').glob('f*.jpg'))
        if len(pics) != len(S):
            sys.exit(f'{len(pics)} of {len(S)} pictures\n{r.stdout[-600:]}\n{r.stderr[-1800:]}')
        cols = min(a.cols, len(S))
        w = 2000 // cols
        h = round(w * 16 / 9)
        im, font = Image.new('RGB', (w * cols, (h + 26) * -(-len(S) // cols)), '#0B1C3D'), ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17)
        dr = ImageDraw.Draw(im)
        for i, (k, p) in enumerate(zip(D, pics)):
            x, y = (i % cols) * w, (i // cols) * (h + 26)
            im.paste(Image.open(p).convert('RGB').resize((w - 3, h), Image.LANCZOS), (x, y + 26))
            dr.text((x + 5, y + 3), k, font=font, fill='#EBCB83')
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        im.save(out, quality=90)
    print(f'{out}: {len(S)} entries of {name}.json')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('cmd', choices=['list', 'expand', 'sheet', 'colours'])
    p.add_argument('src', nargs='?')
    p.add_argument('out', nargs='?')
    p.add_argument('--serve', default='/tmp/gev2/bundle/v2')
    p.add_argument('--style', default='signatureV2')
    p.add_argument('--play', default='gev2-under')
    p.add_argument('--t', type=float, default=2.45)
    p.add_argument('--cols', type=int, default=7)
    p.add_argument('--shot', type=int, help='expand: only this shot (1 = first) as a spec')
    p.add_argument('--photo', help='expand: picture instead of the 3D render of the first shot')
    a = p.parse_args()
    if a.cmd == 'list':
        for n in ('looks', 'luces', 'camaras', 'equipaciones', 'exportar'):
            print(f'\n{n}.json')
            for k, e in load(n).items():
                print(f'  {k:16s} {e["para"]}')
    elif a.cmd == 'expand':
        E = expand(json.loads(Path(a.src).read_text()))
        E = photo(E, a.photo) if a.photo else E
        n, sec = len(E['shots']), sum(s['duration'] for s in E['shots'])
        if a.shot:
            s = E['shots'][a.shot - 1]
            E, n, sec = {'id': Path(a.out).stem, 'fps': E.get('fps', 30), 'tier': E.get('tier', 'PRODUCTION'), **s}, 1, s['duration']
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(E))
        print(f'{a.out}: {n} shots, {sec:.1f} s, {os.path.getsize(a.out) // 1024} KB')
    elif a.cmd == 'colours':
        sys.exit(colours(a.src, a.out) < 25)
    else:
        sheet(a.src, a.out, a)


if __name__ == '__main__':
    main()
