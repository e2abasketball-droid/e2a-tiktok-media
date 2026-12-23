#!/usr/bin/env python3
"""E2A Graphics Engine V2 · editing layer: proof sheets and the demo piece (docs/graphics-engine-v2/EDIT.md).

  python3 tools/gev2/edit_sheets.py plates                  four finished frames of the engine (PRODUCTION): grounds for the sheets
  python3 tools/gev2/edit_sheets.py layers [name ...]       every title / graphic / identity element at phone size (360 px wide)
  python3 tools/gev2/edit_sheets.py transitions [name ...]  three frames of every transition
  python3 tools/gev2/edit_sheets.py formats                 the text layouts in 16:9 and 4:5, with the safe area drawn
  python3 tools/gev2/edit_sheets.py world [name ...]        World Type in the scene (real 3D renders; TIER, PX)
  python3 tools/gev2/edit_sheets.py spec demo > demo.json   the demo edit as JSON (render it with template/scripts/gev2-export.mjs)
  python3 tools/gev2/edit_sheets.py spec cuts > cuts.json   all transitions one after the other over the plates, with their names
  python3 tools/gev2/edit_sheets.py contact clip.mp4 out.jpg [0.4,1.5,2.7]   frames of a finished clip, 360 px wide like a phone
Environment: SERVE (bundle, default /tmp/gev2/bundle/edit), OUT (default /tmp/gev2/out/edit), SCALE. Renders go through tools/gev2/lock.sh.
MODE=jobs only writes the job files (for gev2-stills.mjs, when the queue is managed by hand), MODE=sheet only puts pictures that exist on the sheet.
The grounds are A4 athletes on the baked plays gev2-spain and gev2-hammer ($GEV2_ANIM when the bundle is made).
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
    mode = os.environ.get('MODE')
    if mode != 'sheet':
        f.write_text(json.dumps({'serveUrl': SERVE, 'comp': 'Gev2Edit', 'scale': scale, 'jobs': jobs}))
    if mode == 'jobs':
        print(f, file=sys.stderr)
    if mode:
        return [j['out'] for j in jobs if mode == 'sheet' and os.path.exists(j['out'])]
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
    if not files:
        return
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
    names = [n for n, j in zip(names, jobs) if j['out'] in ok]
    sheet(ok, names, 6 if len(ok) > 6 else max(3, len(ok)), (330, 587), OUT / ('sheet_transitions.jpg' if not only else 'sheet_transitions_part.jpg'))


def formats():
    """text layouts on the ground of the brand: the plates are 9:16 pictures, so nothing here is tied to a player"""
    pick = {'hook', 'chapter', 'number', 'subtitles', 'score', 'advantage', 'options', 'stats', 'replay', 'lower', 'player', 'closing'}
    jobs = []
    for fmt in ('learn', 'square'):
        for n, pl, ls, at in LAYERS:
            if n in pick:
                jobs.append({'props': {'format': fmt, 'guides': n != 'closing', 'shots': [{**plate(pl), 'still': 'navy'}], 'layers': [{'type': t, 't0': 0, 't1': 5, 'args': a} for t, a in ls]}, 'frame': round(at * 30), 'out': str(OUT / f'formats/{fmt}_{n}.jpg')})
    ok = run(jobs, 0.3, 'formats')
    for fmt, cell in (('learn', (480, 270)), ('square', (270, 338))):
        f = [x for x in ok if f'/{fmt}_' in x]
        if f:
            sheet(f, [Path(x).stem.split('_')[1] for x in f], 4 if fmt == 'learn' else 6, cell, OUT / f'sheet_{fmt}.jpg')


# World Type: name, second of the shot shown, shot
def worlds():
    std = lambda lines, **k: [{'fx': 'worldType', 'args': {'lines': lines, 'from': 0, 'fit': 0.94, 'fitAt': 1.0, **k}}]
    flo = lambda text, **k: [{'painter': 'worldTypeFloor', 'args': {'text': text, 'from': 0, 'fit': 0.96, 'fitAt': 1.0, **k}}]
    return {
        'signature': (1.0, shot('gev2-spain', 1.45, 3.45, dict(target=[-0.3, 5.2, 1.45], dist=9.2, pitch=81, yaw=10, fov=42), fx=std(['Spain']))),
        'light': (1.0, shot('gev2-hammer', 3.6, 5.6, dict(target=[2.0, 3.6, 1.6], dist=8.6, pitch=80, yaw=-20, fov=42), style='cinematic', fx=std(['Help'], look='light', at=[1.2, -1.0]))),
        'navy': (1.0, shot('gev2-iso', 1.6, 3.6, dict(target=[0.0, 4.4, 1.5], dist=9.4, pitch=80, yaw=-8, fov=42), style='whiteLab', fx=std(['One on', 'one'], look='navy', at=[0, -1.4], fit=0.8))),
        'gold': (1.0, shot('gev2-rotation', 2.0, 4.0, dict(target=[0.0, 4.6, 1.4], dist=9.4, pitch=80, yaw=24, fov=42), style='goldenHour', fx=std(['Rotate'], look='gold', at=[0, -1.9]))),
        'floor': (1.0, shot('gev2-spain', 2.4, 4.4, dict(target=[-0.2, 6.0, 0.8], dist=13.4, pitch=57, yaw=10, fov=42), floor=flo('The read', at=[0, 10.6]))),
        'rising': (0.42, shot('gev2-spain', 1.45, 3.45, dict(target=[-0.3, 5.2, 1.45], dist=9.2, pitch=81, yaw=10, fov=42), fx=std(['Spain']))),
    }


def world(only=()):
    """TIER and PX (size factor of the composition) come from the environment: DEVELOPMENT 0.5 to try, PRODUCTION for the proof"""
    tier, px, W = os.environ.get('TIER', 'PRODUCTION'), float(os.environ.get('PX', 0.6)), worlds()
    names = [n for n in W if not only or n in only]
    jobs = [{'props': {'tier': tier, 'px': px, 'shots': [W[n][1]]}, 'frame': round(W[n][0] * 30), 'out': str(OUT / f'world/{n}.jpg')} for n in names]
    ok = run(jobs, 1, 'world')
    sheet(ok, [Path(f).stem for f in ok], min(3, len(ok)), (540, 960), OUT / ('sheet_world.jpg' if not only else 'sheet_world_part.jpg'))


def demo():
    """the proof: two plays, three shots, World Type, one sports graphic at a time, subtitles, closing card. 10.4 s"""
    orbit = lambda at, target, dist, pitch, yaw, fov=42: {'at': at, 'rig': {'type': 'orbit', 'target': target, 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}, 'ease': 'inOut'}
    a = shot('gev2-spain', 0, 1, [orbit(0, [-0.05, 5.4, 1.45], 10.4, 81, 1), orbit(2.9, [-0.55, 5.4, 1.45], 9.0, 80.5, 5)], 2.9,
             fx=[{'fx': 'worldType', 'args': {'lines': ['Spain'], 'from': 0.1, 'fit': 0.96, 'fitAt': 1.5, 'at': [0, -1.1], 'yaw': 3}}], focus=[{'at': 0, 'on': [0, 3.0, 1.2], 'aperture': 0.07, 'range': 8}])
    a['time'] = [[0, 1.0], [1.6, 2.3], [2.9, 3.02]]
    b = shot('gev2-spain', 0, 1, [orbit(0, [-1.25, 5.6, 1.0], 14.2, 57, 4), orbit(3.8, [-1.3, 4.8, 1.0], 13.0, 60, 6)], 3.8)
    b['time'] = [[0, 2.95], [0.85, 3.62], [2.75, 3.92], [3.8, 4.62]]                       # nearly still while he decides
    c = shot('gev2-hammer', 0, 1, [orbit(0, [5.07, 1.35, 2.2], 5.0, 85.4, -69.5, 54), orbit(2.5, [4.9, 1.4, 2.35], 4.8, 86, -71, 53)], 2.5)   # over the shoulder of the shooter
    c['time'] = [[0, 4.3], [0.7, 4.95], [1.85, 6.15], [2.5, 6.75]]
    end = dict(shot('gev2-hammer', 6.4, 6.4, dict(target=[0, 4, 1], dist=12, pitch=60, yaw=0, fov=42), 2.1), still='navy')
    cue = lambda t0, t1, text: {'t0': t0, 't1': t1, 'text': text}
    return {'format': 'reel', 'fps': 30, 'tier': 'PRODUCTION', 'px': 0.5, 'shots': [a, b, c, end],
            'cuts': [{'after': 0, 'type': 'ballMatch'}, {'after': 1, 'type': 'typeWipe', 'args': {'text': 'Hammer'}}],
            'layers': [
                {'type': 'subtitles', 'args': {'cues': [cue(0.45, 1.45, 'Spain pick and roll.'), cue(1.55, 2.55, 'The roller gets\na screen too.'), cue(3.95, 5.65, 'The big steps up.\nThe roller is free.'), cue(6.35, 7.75, 'Drive, back screen,\ncorner three.')]}},
                {'type': 'pulse', 't0': 3.62, 't1': 4.2, 'args': {'on': 'O5'}},
                {'type': 'options', 't0': 3.75, 't1': 5.7, 'args': {'event': {'type': 'decision', 'players': ['O1']}}},
                {'type': 'distance', 't0': 6.35, 't1': 7.75, 'args': {'id': 'X2', 'from': 4.2, 'label': 'closeout'}},
                {'type': 'closing', 't0': 7.9, 'args': {}}],
            'audio': {'src': 'music/cinematic/cine-03.mp3', 'from': 4.03, 'fadeIn': 0.05, 'fadeOut': 0.9}}   # its drop (7.65 s) falls on the pulse




def contact(clip, out, seconds=''):
    fps = eval_rate(clip)
    n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', clip], capture_output=True, text=True, check=True).stdout.strip().strip(','))
    at = [min(n - 1, round(float(t) * fps)) for t in seconds.split(',')] if seconds else [round((i + 0.5) * n / 12) for i in range(12)]
    files = []
    tmp = OUT / 'contact'
    tmp.mkdir(parents=True, exist_ok=True)
    for f in at:
        o = tmp / f'{f:05d}.png'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', clip, '-vf', f'select=eq(n\\,{f})', '-frames:v', '1', str(o)], check=True)
        files.append(str(o))
    from PIL import Image
    w, h = Image.open(files[0]).size
    sheet(files, [f'{f / fps:.2f} s' for f in at], min(6, len(files)), (360, round(360 * h / w)), out)


def eval_rate(clip):
    a, b = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', clip], capture_output=True, text=True, check=True).stdout.strip().strip(',').split('/')
    return int(a) / int(b)


def reel():
    """every transition in motion, named; made of finished pictures, so it costs almost nothing. For the eye and for flash.py, not a model of an edit"""
    names = list(CUTS)
    frames = dict(goldSweep=12, navyCurtain=14, courtLine=13, ballMatch=14, whip=10, depthPush=12, focusShift=14, freezeFlash=12, jersey=14, typeWipe=14, playerMask=14, woodGrain=14, perspective=10, speedRamp=8)
    pics, order = list(PLATES), ['tac']
    for n in names:                                       # B of a cut is A of the next one: keep the plates of the table where that is possible
        want = CUTS[n][2]
        order.append(want if want != order[-1] else next(q for q in pics if q != order[-1]))
    n_in = [0] + [frames[n] for n in names]
    n_out = [frames[n] for n in names] + [0]
    shots = [plate(p, round((16 + a + b) / 30, 4)) for p, a, b in zip(order, n_in, n_out)]
    layers_, at = [], 0
    for i, s in enumerate(shots):
        k = round(s['duration'] * 30)
        if i < len(names):
            t = (at + k - frames[names[i]]) / 30
            layers_.append({'type': 'lower', 't0': round(max(0, t - 0.36), 3), 't1': round(t + frames[names[i]] / 30 + 0.12, 3), 'args': {'title': ''.join(' ' + c if c.isupper() else c for c in names[i]), 'y': 0.74}})
            at += k - frames[names[i]]
    return {'format': 'reel', 'fps': 30, 'px': 0.5, 'shots': shots, 'cuts': [{'after': i, 'type': n, 'args': CUTS[n][0]} for i, n in enumerate(names)], 'layers': layers_}


if __name__ == '__main__':
    cmd, rest = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
    {'plates': plates, 'layers': lambda: layers(rest), 'transitions': lambda: transitions(rest), 'formats': formats, 'world': lambda: world(rest), 'contact': lambda: contact(*rest), 'spec': lambda: print(json.dumps(reel() if rest[:1] == ['cuts'] else demo()))}.get(cmd, lambda: sys.exit(__doc__))()
