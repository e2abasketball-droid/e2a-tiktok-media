#!/usr/bin/env python3
"""E2A Graphics Engine V2: comparison sheets from one instant of one play (same frame, same camera), so styles, lights, floors and
environments can be judged side by side. Bundle first (template/scripts/gev2-bundle.sh), then:

  tools/gev2/sheets.py styles  --cam tactical,hero --out /tmp/gev2/out/render          one row per camera, 8 styles
  tools/gev2/sheets.py lights  --cam hero                                              the 11 light presets on the signature style
  tools/gev2/sheets.py floors  --cam tactical                                          the 7 floors
  tools/gev2/sheets.py arenas  --cam wide                                              the 6 environments
  tools/gev2/sheets.py grades  --cam hero                                              the 7 grades + 3 finals
  tools/gev2/sheets.py finals  --cam tactical,hero                                     the three final directions
  tools/gev2/sheets.py materials                                                       close-ups: woods, paint, glass, leather, fabric, skin
Options: --anim gev2/anim/<file>.json --play <play.json> --t 1.55 --follow O1 --tier PRODUCTION --only a,b --cell 540 --clean (no floor graphics)"""
import argparse, json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AXES = {
    'finals': ['signatureV2', 'cinematic3d', 'tacticalPro'],
    'styles': ['signature', 'cinematic', 'tacticalStudio', 'darkElite', 'whiteLab', 'hybridBroadcast', 'nightGlass', 'goldenHour'],
    'lights': ['signature', 'arenaBroadcast', 'theatre', 'eliteCool', 'goldenHour', 'studioSoft', 'whiteLab', 'noirRim', 'daylight', 'fourPoint', 'corporate', 'signatureV2', 'cinematic3d', 'tacticalPro'],
    'floors': ['honeyMaple', 'clearMaple', 'naturalOak', 'smokedOak', 'darkWalnut', 'ash', 'mattMaple', 'whiteLab', 'charcoal', 'navyGlass'],
    'arenas': ['homeCourt', 'nightHouse', 'drawingRoom', 'proArena', 'darkArena', 'tacticalStudio', 'minimal', 'whiteLab', 'corporate'],
    'grades': ['signature', 'cinematic', 'studio', 'darkElite', 'whiteLab', 'broadcast', 'heritage', 'signatureV2', 'cinematic3d', 'tacticalPro'],
    'materials': ['honeyMaple', 'clearMaple', 'naturalOak', 'smokedOak', 'darkWalnut', 'ash', 'mattMaple', 'whiteLab', 'charcoal', 'navyGlass', 'paint', 'glass', 'leather', 'fabric navy', 'fabric white', 'skin dark', 'skin light'],
}
FIELD = {'lights': 'light', 'floors': 'court', 'arenas': 'arena', 'grades': 'grade'}


FLOOR_RIG = {'target': [2.3, 5.9, 0], 'dist': 2.6, 'pitch': 68, 'yaw': 24, 'fov': 40}


def material(n):
    """(orbit rig, overrides) of one close-up"""
    f = lambda who, z: {'follow': who, 'z': z}
    return {'paint': ({'target': [0.4, 2.6, 0], 'dist': 2.4, 'pitch': 62, 'yaw': 20, 'fov': 40}, {}), 'glass': ({'target': [0.1, 1.2, 3.35], 'dist': 3.0, 'pitch': 88, 'yaw': 28, 'fov': 40}, {}),
            'leather': ({'target': f('BALL', 0.0), 'dist': 0.85, 'pitch': 78, 'yaw': 20, 'fov': 26}, {}), 'fabric navy': ({'target': f('O1', 1.28), 'dist': 1.5, 'pitch': 80, 'yaw': 10, 'fov': 30}, {}),
            'fabric white': ({'target': f('X1', 1.3), 'dist': 1.5, 'pitch': 82, 'yaw': 200, 'fov': 30}, {}), 'skin dark': ({'target': f('O5', 1.72), 'dist': 1.5, 'pitch': 86, 'yaw': 200, 'fov': 26}, {}),
            'skin light': ({'target': f('O2', 1.72), 'dist': 1.5, 'pitch': 88, 'yaw': 10, 'fov': 26}, {})}.get(n, (FLOOR_RIG, {'court': {'wood': n}}))


def cams(a):
    f = lambda z: {'follow': a.follow, 'z': z}
    return {  # name: (default play second, orbit rig)
        'tactical': (2.95, {'target': [0, 3.6, 0.9], 'dist': 13.5, 'pitch': 52, 'yaw': 8, 'fov': 40}),
        'hero': (1.55, {'target': f(1.2), 'dist': 7.2, 'pitch': 85, 'yaw': 10, 'fov': 36}),
        'over': (2.4, {'target': [0, 5.2, 0], 'dist': 17, 'pitch': 9, 'yaw': 0, 'fov': 44}),
        'wide': (1.55, {'target': [0, 3.2, 2.2], 'dist': 14.5, 'pitch': 80, 'yaw': 14, 'fov': 46}),
        'low': (1.55, {'target': f(1.5), 'dist': 6.2, 'pitch': 93, 'yaw': 12, 'fov': 44}),
        'close': (2.65, {'target': f(1.05), 'dist': 4.4, 'pitch': 84, 'yaw': 200, 'fov': 32}),
    }


def materials(a, names, play):
    """square close-ups with the light and grade of --style"""
    t = a.t if a.t is not None else 2.45; base = {'anim': a.anim, 'play': play, 'style': a.style, 'tier': a.tier, 'duration': 1, 'width': 720, 'height': 720, 'time': [[0, t], [1, t + 0.001]], 'focus': False}
    ball = None
    if 'leather' in names:       # the camera follows players only: the ball is read from the baked file
        sys.path.insert(0, f'{ROOT}/tools/gev2')
        from anim import Anim
        an = Anim.load(os.path.join(os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'), os.path.basename(a.anim)))
        ball = [float(x) for x in an.ball.pos[int(round(t * an.fps))]]
    jobs = []
    for n in names:
        rig, over = material(n)
        if n == 'leather': rig = {**rig, 'target': ball}
        jobs.append({'frame': 0, 'out': f'{a.out}/material_{n.replace(" ", "-")}.jpg', 'props': {'spec': {**base, 'camera': [{'at': 0, 'rig': {'type': 'orbit', **rig}}], 'overrides': over}}})
    if not a.sheet_only:
        for i in range(0, len(jobs), 20):     # square and small: twenty in one hold of the lock
            jf = f'{a.out}/materials.jobs.json'; json.dump({'serveUrl': a.serve, 'comp': 'Gev2Still', 'scale': 1, 'jobs': jobs[i:i + 20]}, open(jf, 'w'))
            subprocess.run([f'{ROOT}/tools/gev2/lock.sh', 'node', 'scripts/gev2-stills.mjs', jf], cwd=f'{ROOT}/template', check=True); os.remove(jf)
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20); w, cols = 480, 4
    im = Image.new('RGB', (w * cols, (w + 34) * -(-len(jobs) // cols)), '#0B1C3D'); d = ImageDraw.Draw(im)
    for i, (n, j) in enumerate(zip(names, jobs)):
        x, y = (i % cols) * w, (i // cols) * (w + 34); im.paste(Image.open(j['out']).convert('RGB').resize((w, w), Image.LANCZOS), (x, y + 34)); d.text((x + 10, y + 5), n, fill='#C9A24D', font=font)
    im.save(f'{a.out}/sheet_materials.jpg', quality=90); print(f'{a.out}/sheet_materials.jpg', im.size)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('axis', choices=list(AXES))
    p.add_argument('--cam', default='tactical'); p.add_argument('--out', default='/tmp/gev2/out/render'); p.add_argument('--style', default='signature')
    p.add_argument('--anim', default='gev2/anim/spain-a-roll-ss.m2b.anim.json'); p.add_argument('--play', default='template/tactical/plays/spain-a-roll-ss.json')
    p.add_argument('--t', type=float); p.add_argument('--follow', default='O1'); p.add_argument('--tier', default='PRODUCTION'); p.add_argument('--only'); p.add_argument('--cell', type=int, default=540)
    p.add_argument('--serve', default='/tmp/gev2/bundle/v2'); p.add_argument('--clean', action='store_true'); p.add_argument('--sheet-only', action='store_true'); p.add_argument('--mark', default='O5', help='player whose ring and route are drawn')
    a = p.parse_args()
    play = json.load(open(a.play if os.path.isabs(a.play) else os.path.join(ROOT, a.play)))
    os.makedirs(a.out, exist_ok=True)
    names = a.only.split(',') if a.only else AXES[a.axis]
    jobs, rows = [], []
    if a.axis == 'materials': return materials(a, names, play)
    for c in a.cam.split(','):
        t, rig = cams(a)[c]
        t = a.t if a.t is not None else t
        row = []
        for n in names:
            over = {} if a.axis in ('styles', 'finals') else {'court': {'wood': n}} if a.axis == 'floors' else {FIELD[a.axis]: n}
            floor = [] if a.clean or c in ('hero', 'wide', 'close') else [{'painter': 'ring', 'args': {'id': a.mark}}, {'painter': 'route', 'args': {'id': a.mark, 'from': max(0, t - 0.9), 'to': t + 0.15, 'full': True}}]
            out = f'{a.out}/{a.axis}_{n}_{c}.jpg'
            jobs.append({'frame': 0, 'out': out, 'props': {'spec': {'anim': a.anim, 'play': play, 'style': n if a.axis in ('styles', 'finals') else a.style, 'tier': a.tier, 'duration': 1,
                                                                   'time': [[0, t], [1, t + 0.001]], 'camera': [{'at': 0, 'rig': {'type': 'orbit', **rig}}], 'floor': floor, 'overrides': over}}})
            row.append((n, out))
        rows.append((c, row))
    if not a.sheet_only:
        jf = f'{a.out}/{a.axis}.jobs.json'
        json.dump({'serveUrl': a.serve, 'comp': 'Gev2Still', 'scale': 1, 'jobs': jobs}, open(jf, 'w'))
        subprocess.run([f'{ROOT}/tools/gev2/lock.sh', 'node', 'scripts/gev2-stills.mjs', jf], cwd=f'{ROOT}/template', check=True)
        os.remove(jf)
    from PIL import Image, ImageDraw, ImageFont
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', max(12, a.cell // 22))
    except OSError: font = ImageFont.load_default()
    for c, row in rows:
        w, h = a.cell, round(a.cell * 16 / 9)
        cols = 4 if len(row) > 4 else len(row)
        im = Image.new('RGB', (w * cols, (h + 40) * -(-len(row) // cols)), '#0B1C3D')
        d = ImageDraw.Draw(im)
        for i, (n, f) in enumerate(row):
            x, y = (i % cols) * w, (i // cols) * (h + 40)
            im.paste(Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS), (x, y + 40))
            d.text((x + 12, y + 8), n, fill='#C9A24D', font=font)
        s = f'{a.out}/sheet_{a.axis}_{c}.jpg'
        im.save(s, quality=90)
        print(s, im.size)


if __name__ == '__main__':
    main()
