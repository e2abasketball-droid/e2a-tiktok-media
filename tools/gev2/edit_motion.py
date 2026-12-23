#!/usr/bin/env python3
"""The whole edit as a MOVING SKETCH with its sound: simple figures, no browser, no render lock, a minute for a minute of film.

  python3 tools/gev2/edit_motion.py edit.json sketch.mp4 [--step 2] [--range 0-300] [--mute]
  python3 tools/gev2/edit_motion.py edit.json sketch.jpg --beats 126 [--cols 14]      one picture per beat

For everything that is a question of time: cuts on the music, how the camera moves, speed of the play, how long a word stands, where the light goes on.
Exact: cameras, time maps, cuts, house lights, words with their times, the plates of an old picture, the sound. Not shown: materials, faces, light, blur.
Kits and floor have the colours of the style. Graphics on the floor and arcs are not drawn, only named (small, bottom left)."""
import argparse, functools, json, multiprocessing, pathlib, re, subprocess, sys, tempfile

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tools/gev2/qc'))
import previs  # noqa: E402

T, PUB = R / 'template', R / 'template/public'
GOLD, WHITE, NAVY = (201, 162, 77), (255, 255, 255), (11, 28, 61)
WOOD = {'nightGlass': ((8, 14, 34), (14, 24, 60)), 'goldenHour': ((198, 132, 66), (84, 52, 30)), 'darkElite': ((96, 74, 58), (18, 28, 58)), 'whiteLab': ((226, 230, 238), (196, 206, 224)),
        'cinematic3d': ((112, 104, 112), (24, 34, 66)), 'tacticalPro': ((222, 184, 130), (36, 62, 122)), 'hybridBroadcast': ((132, 82, 48), (20, 30, 60))}
KIT = {'white': ((240, 240, 236), (214, 216, 220)), 'navy': ((40, 72, 138), (30, 54, 108)), 'gold': ((214, 172, 80), (186, 146, 62)), 'ice': ((196, 214, 236), (170, 190, 216)),
       'whiteGold': ((244, 238, 220), (222, 208, 176)), 'cobalt': ((44, 96, 190), (34, 76, 156)), 'midnight': ((26, 34, 62), (20, 26, 48))}
WEARS = {m[1]: (m[2], m[3]) for m in re.finditer(r"^  (\w+): \{name: .*?kits: \{O: '(\w+)', X: '(\w+)'\}", (T / 'src/gev2/styles.ts').read_text(), re.M)}      # style: kit of the attack, kit of the defence


@functools.lru_cache(None)
def anton(px):
    return ImageFont.truetype(str(PUB / 'anton.woff2'), px)


def timeline(edit):
    """slots, transitions and total from the same function the renderer uses"""
    defaults = {m[1]: int(m[2]) for m in re.finditer(r'^  (\w+): \{frames: (\d+)', (T / 'src/gev2/edit/transitions.ts').read_text(), re.M)}
    r = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '--input-type=module', '-e', "import {layout} from './src/gev2/edit/timeline.ts'; import fs from 'node:fs';"
                        'const [f, d] = process.argv.slice(1), E = JSON.parse(fs.readFileSync(f)); console.log(JSON.stringify(layout(E.shots, E.cuts, E.fps ?? 30, JSON.parse(d))))', edit, json.dumps(defaults)],
                       cwd=T, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-1500:])
    return json.loads(r.stdout)


def picks(TL, frames, fps):
    """for every film frame: [(shot, clip second)] (two of them inside a sweep) and how far the sweep is"""
    out = []
    for f in frames:
        t = next((t for t in TL['trans'] if t['from'] <= f < t['from'] + t['n']), None)
        on = [s for s in TL['slots'] if s['from'] <= f < s['from'] + s['n']]
        u = (f - t['from'] + 1) / (t['n'] + 1) if t else 1.0
        if t and t['type'] != 'goldSweep':
            on = [s for s in on if s['i'] == (t['i'] if u < 0.5 else t['i'] + 1)]
        elif not t:
            on = on[-1:]
        out.append(([(s['i'], (f - s['from']) / fps) for s in on], u))
    return out


def figures(edit, pairs):
    """the figures of these moments, from the camera tool (exact lens, bodies, ball)"""
    got = {}
    with tempfile.TemporaryDirectory() as d:
        for i in range(0, len(pairs), 400):
            q, out = pairs[i:i + 400], f'{d}/{i}.json'
            r = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs', 'scripts/gev2-cam.mts', 'previs', edit, out, '--at', ','.join(f'{k}:{c:.4f}' for k, c in q)],
                               cwd=T, capture_output=True, text=True)
            if r.returncode:
                sys.exit(r.stderr[-1500:])
            got.update(zip(q, json.load(open(out))))
    return got


def key(shot, c):
    """house lights: 0 = dark hall, 1 = full light"""
    K = shot.get('house') or []
    if not K:
        return 1.0
    for a, b in zip(K, K[1:]):
        if a['at'] <= c <= b['at']:
            return a['key'] + (b['key'] - a['key']) * (c - a['at']) / max(1e-6, b['at'] - a['at'])
    return K[0]['key'] if c < K[0]['at'] else K[-1]['key']


def one(shot, c, fig, W, H):
    if shot.get('still'):
        n = shot.get('stillFrom', 0) + min(shot.get('stillN', 1) - 1, int(c * 30) * shot.get('stillStep', 1))
        name = re.sub(r'#+', lambda m: str(n).zfill(len(m[0])), shot['still'])
        q = next((q for q in (PUB / name, pathlib.Path('/tmp', name)) if q.exists()), None)      # plates are not in the repository: /tmp/gev2/seq
        return Image.open(q).convert('RGB').resize((W, H)) if q else Image.new('RGB', (W, H), NAVY)
    wood = WOOD.get(shot.get('style'))
    previs.FLOOR = {'apron': (20, 34, 66), 'wood': wood[0] if wood else (196, 154, 104), 'paint': wood[1] if wood else (30, 50, 92)}
    kits = (shot.get('overrides') or {}).get('kits') or {}
    wears = dict(zip('OX', WEARS.get(shot.get('style'), ('navy', 'white'))), **{k: v for k, v in kits.items() if isinstance(v, str)})
    previs.KIT = {k: KIT.get(v, KIT['navy' if k == 'O' else 'white']) for k, v in wears.items()}
    gone = {k for k, v in (shot.get('players') or {}).items() if v.get('hide')}
    f = {**fig, 'need': False, 'bodies': [{**b, 'id': b['id'][0] + ' '} for b in fig['bodies'] if b['id'] not in gone]}      # no names, nobody paler: as in the film
    if 'ball' in gone:
        f.update(ball=[-9, -9, *fig['ball'][2:]], ballShadow=[])
    im = previs.draw(f, W, H, ss=1, label=False)
    d, u = ImageDraw.Draw(im), W / 540
    top = {b['id']: b['top'] for b in fig['bodies']}
    for l in shot.get('labels') or []:
        a, b = l.get('clip', (0, 1e9))
        if a <= c <= b:
            p = top.get(l['on'], (0.5, 0.2)) if isinstance(l.get('on'), str) else (0.5, 0.25)      # a word that stands on a point of the floor: middle of the picture
            d.text((min(0.8, max(0.2, p[0])) * W, max(0.08, p[1] - 0.05) * H), l['text'], font=anton(round(26 * u)), fill=WHITE, stroke_width=2, stroke_fill=NAVY, anchor='ms')
    names = [x['fx'] for x in [*(shot.get('fx') or []), *({'fx': q.get('fx', q.get('type', 'floor'))} for q in shot.get('floor') or [] if q.get('clip') and q['clip'][0] <= c <= q['clip'][1])]
             if not x.get('clip') or x['clip'][0] <= c <= x['clip'][1]]
    for x in shot.get('fx') or []:
        if x['fx'] == 'worldType' and x.get('clip', (0, 1e9))[0] <= c <= x.get('clip', (0, 1e9))[1] and x['args'].get('from', 0) <= c < x['args'].get('to', 1e9):
            g = x['args']
            word = ' '.join(g['lines'])
            shown = word[:1 + int((c - g.get('from', 0)) / g['every'])] if g.get('every') and c >= g.get('from', 0) else word if not g.get('every') else ''
            d.text((W / 2, 0.42 * H), ' '.join(shown), font=anton(round(150 * u)), fill=(236, 222, 190), anchor='mm')
    lit = key(shot, c)
    if lit < 1:
        im = ImageEnhance.Brightness(im).enhance(0.22 + 0.78 * lit)
        d = ImageDraw.Draw(im)
    if names:
        d.text((0.04 * W, 0.965 * H), ' · '.join(dict.fromkeys(names)), font=ImageFont.truetype(previs.FONT, round(11 * u)), fill=(235, 203, 131))
    return im


def picture(job):
    f, on, u, shots, figs, layers, fps, W, H = job
    im = one(shots[0], on[0][1], figs[0], W, H)
    if len(on) > 1:
        x = round(W * u)
        im.paste(one(shots[1], on[1][1], figs[1], W, H).crop((0, 0, x, H)), (0, 0))
        ImageDraw.Draw(im).rectangle([x - 5, 0, x, H], fill=GOLD)
    d, t, k = ImageDraw.Draw(im), f / fps, W / 540
    for l in layers:
        if not l.get('t0', 0) <= t <= l.get('t1', 1e9):
            continue
        a, s = l.get('args', {}), t - l.get('t0', 0)
        if l['type'] == 'chapter':
            d.text((0.07 * W, 0.145 * H), a['n'], font=anton(round(30 * k)), fill=GOLD, anchor='ls')
            d.text((0.145 * W, 0.145 * H), a['title'].upper(), font=anton(round(30 * k)), fill=WHITE, anchor='ls')
        elif l['type'] == 'lineup':
            q = [i for i in a['items'] if i['at'] <= s][-1]
            for y, words, px, col in ((0.70, re.sub(r'\D', '', q['id']), 0, GOLD), (0.745, q['role'].upper(), 30, WHITE), (0.80, q.get('line', ''), 54, GOLD)):
                if px:
                    d.text((0.08 * W, y * H), words, font=anton(round(px * k)), fill=col, stroke_width=2, stroke_fill=NAVY, anchor='ls')
        elif l['type'] == 'closing':
            if s > 0.5:
                logo = Image.open(PUB / 'brand/e2a-logo-2026.png').convert('RGBA')
                w = round(a.get('w', 0.5) * W)
                logo = logo.resize((w, round(logo.height * w / logo.width)))
                im.paste(logo, ((W - w) // 2, round(a.get('y', 0.25) * H - logo.height / 2)), logo)
            if s > 0.9:
                d.text((W / 2, a.get('y', 0.25) * H + 0.17 * H), a.get('line', '').upper(), font=anton(round(34 * k)), fill=GOLD, stroke_width=2, stroke_fill=NAVY, anchor='mm')
    return im


def raw(job):
    return picture(job).tobytes()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('edit'), p.add_argument('out'), p.add_argument('--step', type=int, default=2, help='every n-th frame of the film'), p.add_argument('--range')
    p.add_argument('--width', type=int, default=540), p.add_argument('--mute', action='store_true'), p.add_argument('--beats', type=float, help='sheet: beats per minute, one picture per beat'), p.add_argument('--cols', type=int, default=14)
    p.add_argument('--procs', type=int, default=2)
    a = p.parse_args()
    edit = str(pathlib.Path(a.edit).resolve())
    E, TL = json.load(open(edit)), timeline(edit)
    fps, total = E.get('fps', 30), TL['total']
    f0, f1 = (int(x) for x in a.range.split('-')) if a.range else (0, total - 1)
    sheet = a.out.endswith('.jpg')
    if sheet:
        beat = 60 / (a.beats or 120) * fps
        frames = [round((i + 0.5) * beat) for i in range(int(total / beat) + 1) if f0 <= round((i + 0.5) * beat) <= min(f1, total - 1)]
    else:
        frames = list(range(f0, min(f1, total - 1) + 1, a.step))
    W = (2000 // a.cols) - 3 if sheet else a.width
    H = 2 * round(W * 8 / 9)
    P = picks(TL, frames, fps)
    G = figures(edit, sorted({q for on, _ in P for q in on if not E['shots'][q[0]].get('still')}))
    slim = [{k: v for k, v in s.items() if k in ('style', 'overrides', 'players', 'labels', 'fx', 'floor', 'house', 'still', 'stillN', 'stillFrom', 'stillStep')} for s in E['shots']]
    jobs = ((f, on, u, [slim[k] for k, _ in on], [G.get(q) for q in on], E.get('layers', []), fps, W, H) for f, (on, u) in zip(frames, P))
    with multiprocessing.Pool(a.procs) as pool:
        if sheet:
            S = Image.new('RGB', ((W + 3) * a.cols, (H + 18) * -(-len(frames) // a.cols)), NAVY)
            D, ft = ImageDraw.Draw(S), ImageFont.truetype(previs.FONT, 10)
            for i, im in enumerate(pool.imap(picture, jobs, 8)):
                x, y = (i % a.cols) * (W + 3), (i // a.cols) * (H + 18)
                S.paste(im, (x, y + 16)), D.text((x + 2, y + 2), f"{int(frames[i] / beat)} {frames[i] / fps:.1f}s {E['shots'][P[i][0][-1][0]].get('id', '')}"[:W // 6], font=ft, fill=(235, 203, 131))
            S.save(a.out, quality=88)
            return print(a.out, S.size, len(frames), 'pictures')
        with tempfile.TemporaryDirectory() as d:
            sound = []
            if E.get('audio') and not a.mute:
                tracks = [{**t, 'src': str(next((q for q in (pathlib.Path(t['src']), R / t['src'], PUB / t['src']) if q.exists()), t['src']))} for t in E['audio']]
                pathlib.Path(d, 'a.json').write_text(json.dumps({'duration': len(frames) * a.step / fps, 'start': f0 / fps, 'total': total / fps, 'lufs': -14, 'tp': -1, 'tracks': tracks}))
                r = subprocess.run([sys.executable, str(R / 'tools/gev2/audio_finish.py'), f'{d}/a.json', f'{d}/a.wav'], capture_output=True, text=True)
                if r.returncode:
                    sys.exit(r.stderr[-1500:])
                print(r.stdout.strip().splitlines()[-1][:200])
                sound = ['-i', f'{d}/a.wav', '-c:a', 'aac', '-b:a', '160k', '-shortest']
            v = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{fps}/{a.step}', '-i', '-', *sound, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p',
                                  '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
            for b in pool.imap(raw, jobs, 8):
                v.stdin.write(b)
            v.stdin.close()
            print(a.out, (W, H), len(frames), 'pictures,', f'{len(frames) * a.step / fps:.2f} s, ffmpeg exit', v.wait())


if __name__ == '__main__':
    main()
