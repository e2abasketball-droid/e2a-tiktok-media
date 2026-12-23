#!/usr/bin/env python3
"""E2A Graphics Engine V2 · editing layer: proof sheets and the demo piece (docs/graphics-engine-v2/EDIT.md).

  python3 tools/gev2/edit_sheets.py plates                  four finished frames of the engine (PRODUCTION): grounds for the sheets
  python3 tools/gev2/edit_sheets.py layers [name ...]       every title / graphic / identity element at phone size (360 px wide)
  python3 tools/gev2/edit_sheets.py transitions [name ...]  three frames of every transition
  python3 tools/gev2/edit_sheets.py world                   World Type in the scene (real 3D renders)
  python3 tools/gev2/edit_sheets.py spec demo > demo.json   the demo edit as JSON (render it with template/scripts/gev2-export.mjs)
Environment: SERVE (bundle, default /tmp/gev2/bundle/edit), OUT (default /tmp/gev2/out/edit), SCALE. Renders go through tools/gev2/lock.sh.
"""
import json, os, shutil, subprocess, sys
from pathlib import Path

R = Path(__file__).resolve().parents[2]
SERVE = os.environ.get('SERVE', '/tmp/gev2/bundle/edit')
OUT = Path(os.environ.get('OUT', '/tmp/gev2/out/edit'))
PLAYS = R / 'template/tactical/plays'


def shot(play, t0, t1, cam, dur=None, embed=True, **k):
    d = round(dur if dur is not None else t1 - t0, 3)
    keys = cam if isinstance(cam, list) else [{'at': 0, 'rig': {'type': 'orbit', **cam}}]
    load = lambda p: json.loads((PLAYS / p).read_text())
    return {'anim': f'gev2/anim/{play}.anim.json', 'play': load(f'{play}.json'), 'intel': load(f'{play}.intel.json'), 'style': 'signature', 'duration': d, 'time': [[0, t0], [d, t1]], 'camera': keys, **k}


PLATES = {  # name: play, play second, camera
    'tac': ('gev2-spain', 2.95, dict(target=[0, 4.6, 1.0], dist=14.0, pitch=56, yaw=14, fov=42)),
    'dec': ('gev2-spain', 3.88, dict(target=[-0.6, 4.9, 1.0], dist=13.2, pitch=60, yaw=10, fov=42)),
    'ham': ('gev2-hammer', 4.5, dict(target=[2.2, 3.6, 1.2], dist=12.5, pitch=66, yaw=-22, fov=42)),
    'hero': ('gev2-spain', 2.45, dict(target=[-0.4, 6.6, 1.25], dist=7.4, pitch=78, yaw=12, fov=42)),
}


def run(jobs, scale, name):
    f = OUT / f'_{name}.json'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({'serveUrl': SERVE, 'comp': 'Gev2Edit', 'scale': scale, 'jobs': jobs}))
    r = subprocess.run([str(R / 'tools/gev2/lock.sh'), 'node', 'scripts/gev2-stills.mjs', str(f)], cwd=R / 'template', capture_output=True, text=True)
    bad = [l for l in r.stdout.splitlines() if not l.startswith('ok')]
    print('\n'.join(l[:900] for l in bad) or f'{name}: {len(jobs)} stills', file=sys.stderr)
    return [j['out'] for j in jobs if os.path.exists(j['out'])]


def plate(name, dur=6.0, slow=0.0):
    """a shot that shows a finished frame: the camera, the play second and the bodies behind the graphics are those of the picture"""
    play, t, cam = PLATES[name]
    s = shot(play, t, t + 0.001, cam, dur, still=f'gev2/plates/{name}.jpg')
    if slow:
        s['time'] = [[0, t - 1.4 * slow], [2.8, t + 1.4 * slow]]
    return s


def plates():
    jobs = [{'props': {'tier': 'PRODUCTION', 'shots': [shot(p, t, t + 0.5, cam)]}, 'frame': 0, 'out': str(OUT / f'plates/{n}.jpg')} for n, (p, t, cam) in PLATES.items()]
    run(jobs, 1, 'plates')


def use_plates():
    d = Path(SERVE) / 'public/gev2/plates'
    d.mkdir(parents=True, exist_ok=True)
    for n in PLATES:
        shutil.copy(OUT / f'plates/{n}.jpg', d / f'{n}.jpg')


# name, plate, layers (type, args), second shown
LAYERS = [
    ('hook', 'hero', [('hook', {'lines': ['Spain', 'pick & roll'], 'kicker': 'Euro actions', 'accent': 1})], 1.4),
    ('chapter', 'tac', [('chapter', {'n': '02', 'title': 'The back screen', 'sub': 'The big is never alone'})], 1.4),
    ('word', 'tac', [('word', {'text': 'Late', 'sub': 'The tag starts from the corner', 'y': 0.62})], 1.4),
    ('number', 'dec', [('number', {'value': 2.7, 'decimals': 1, 'unit': 'M', 'label': 'from the help to his man'})], 1.4),
    ('subtitles', 'dec', [('subtitles', {'cues': [{'t0': 0, 't1': 3, 'text': 'The help is late,\nso the lob is open.'}]})], 1.4),
    ('callout', 'dec', [('callout', {'on': 'O5', 'text': 'Free', 'sub': '2.7 m from his defender', 'dx': 0.16, 'dy': -0.10})], 1.4),
    ('score', 'tac', [('score', {'home': {'name': 'NAVY', 'score': 71}, 'away': {'name': 'WHITE', 'score': 70}, 'period': 'Q4', 'clock': 18.4, 'shot': 14, 'ball': 'home', 'at': 0})], 1.4),
    ('shotClock', 'dec', [('shotClock', {'from': 8.4, 'at': 0})], 1.4),
    ('player', 'hero', [('player', {'id': 'O1', 'line': 'Attacks the hip of the screener'})], 1.6),
    ('speed', 'dec', [('speed', {'id': 'O5'})], 1.4),
    ('distance', 'dec', [('distance', {'id': 'O1', 'from': 1.7, 'label': 'since the screen', 'dx': -0.12, 'dy': 0.10})], 1.4),
    ('possession', 'ham', [('possession', {'label': 'Seconds on the ball'})], 1.4),
    ('advantage', 'tac', [('advantage', {'event': 'advantage'})], 1.8),
    ('options', 'dec', [('options', {'event': {'type': 'decision', 'players': ['O1']}})], 2.2),
    ('stats', 'ham', [('stats', {'title': 'The hammer in numbers', 'rows': [{'label': 'Closeout of 10', 'value': 4.7, 'max': 5, 'text': '4.7 M'}, {'label': 'Short at the catch', 'value': 4.0, 'max': 5, 'text': '4.0 M'}, {'label': 'Time to shoot', 'value': 1.0, 'max': 5, 'text': '1.0 S'}], 'source': 'Measured in this play'})], 1.6),
    ('replay', 'hero', [('replay', {})], 1.4),
    ('lower', 'ham', [('lower', {'title': 'Weak side hammer', 'sub': 'Drive, back screen, corner three'})], 1.4),
    ('logo', 'hero', [('logo', {})], 1.9),
    ('closing', 'ham', [('closing', {'line': 'Read it. Then play it.'})], 2.4),
    ('mark', 'hero', [('mark', {})], 1.4),
    ('goldReveal', 'ham', [('goldReveal', {})], 0.62),
    ('pulse', 'dec', [('pulse', {'on': 'O5'})], 0.17),
    ('track', 'dec', [('track', {'on': 'O5', 'seconds': 1.3})], 1.4),
    ('decision', 'dec', [('decision', {'event': {'type': 'decision', 'players': ['O1']}})], 1.8),
]
CUTS = {  # args, plate of A, plate of B
    'goldSweep': ({}, 'tac', 'dec'), 'navyCurtain': ({'logo': True}, 'hero', 'ham'), 'courtLine': ({}, 'tac', 'ham'), 'ballMatch': ({}, 'hero', 'dec'), 'whip': ({'dir': 1}, 'dec', 'ham'),
    'depthPush': ({'at': 'O1', 'to': 'O1'}, 'tac', 'hero'), 'focusShift': ({}, 'hero', 'tac'), 'freezeFlash': ({}, 'hero', 'dec'), 'jersey': ({'num': '15'}, 'tac', 'ham'), 'typeWipe': ({'text': 'The read'}, 'tac', 'dec'),
    'playerMask': ({'id': 'O1'}, 'hero', 'ham'), 'woodGrain': ({}, 'tac', 'ham'), 'perspective': ({'at': 'O1', 'to': 'O1'}, 'hero', 'tac'), 'speedRamp': ({'at': 'O1', 'to': 'O5'}, 'tac', 'dec'),
}


def sheet(files, names, cols, cell, out, label=34):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(str(next(Path('/usr/share/fonts').rglob('Inter-SemiBold.otf'), '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')), 20)
    w, h = cell
    rows = (len(files) + cols - 1) // cols
    S = Image.new('RGB', (cols * (w + 8) + 8, rows * (h + label + 8) + 8), '#081126')
    d = ImageDraw.Draw(S)
    for i, f in enumerate(files):
        x, y = 8 + (i % cols) * (w + 8), 8 + (i // cols) * (h + label + 8)
        d.text((x + 4, y + 5), names[i], font=font, fill='#EBCB83')
        S.paste(Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS), (x, y + label))
    S.save(out, quality=90)
    print(out)


def layers(only=()):
    use_plates()
    todo = [l for l in LAYERS if not only or l[0] in only]
    jobs = []
    for n, pl, ls, at in todo:
        jobs.append({'props': {'shots': [plate(pl, slow=0.5 if n == 'replay' else 0)], 'layers': [{'type': t, 't0': 0, 't1': 5, 'args': a} for t, a in ls]}, 'frame': round(at * 30), 'out': str(OUT / f'layers/{n}.jpg')})
    ok = run(jobs, float(os.environ.get('SCALE', 0.5)), 'layers')
    sheet(ok, [Path(f).stem for f in ok], min(6, len(ok)), (360, 640), OUT / ('sheet_layers.jpg' if not only else 'sheet_layers_part.jpg'))


def transitions(only=()):
    use_plates()
    jobs, names = [], []
    frames = dict(goldSweep=12, navyCurtain=14, courtLine=13, ballMatch=14, whip=10, depthPush=12, focusShift=14, freezeFlash=12, jersey=14, typeWipe=14, playerMask=14, woodGrain=14, perspective=10, speedRamp=8)
    for n, (args, a, b) in CUTS.items():
        if only and n not in only:
            continue
        k = frames[n]
        for q in (0.25, 0.5, 0.75):
            f = min(k - 1, max(0, round(q * (k + 1)) - 1))
            jobs.append({'props': {'shots': [plate(a, 2.0), plate(b, 2.0)], 'cuts': [{'after': 0, 'type': n, 'args': args}]}, 'frame': 60 - k + f, 'out': str(OUT / f'cuts/{n}_{int(q * 100)}.jpg')})
            names.append(f'{n}  {f + 1}/{k}')
    ok = []
    for i in range(0, len(jobs), 21):  # two short holds of the lock instead of a long one
        ok += run(jobs[i:i + 21], float(os.environ.get('SCALE', 0.34)), f'cuts{i}')
    sheet(ok, names, 6 if len(ok) > 6 else max(3, len(ok)), (330, 587), OUT / ('sheet_transitions.jpg' if not only else 'sheet_transitions_part.jpg'))


if __name__ == '__main__':
    cmd, rest = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
    {'plates': plates, 'layers': lambda: layers(rest), 'transitions': lambda: transitions(rest)}.get(cmd, lambda: sys.exit(__doc__))()
