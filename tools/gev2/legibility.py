#!/usr/bin/env python3
"""E2A Graphics Engine V2: does this picture teach on a phone? Takes a finished frame and its measuring frame (same spec with
`"debug": "mask"` and the two mask kits) and measures what a viewer has to find: players against what is behind them, ball, digits. The same
numbers are taken again as a phone shows them: 45 % brightness, greyscale and deuteranopia; the picture sheet shows all versions.

  tools/gev2/legibility.py frame picture.jpg --mask mask.png [--sheet out.jpg] [--json out.json]
  tools/gev2/legibility.py styles --cam tactical,hero --out /tmp/gev2/out/look/leg      renders every style, table (.md, .json) + sheet
  tools/gev2/legibility.py lights | grades | floors | kits ...                          the same for one axis on --style (default signatureV2)
Options: --play gev2-spain --t 2.45 --only a,b --serve <bundle> --time (seconds per frame) --sheet-only (reuse the rendered frames)

What the numbers are (Lab = CIELAB of the display values, distance dE = euclidean):
  O / X      median dE between the cloth of a team and what lies directly around it (ring of 3 to 14 px, court or arena, no other body);
             worst = 10th percentile over patches of 48 px, the place where the silhouette gets lost; on_dark / on_light = the same
             median where the background is dark (paint, shadow, stands: L < 38) or light (boards)
  ratio      luminance contrast (Y1 + 0.05) / (Y2 + 0.05) of the same pair (WCAG formula)
  ball       dE and size of the ball (diameter in px at 1080 and at 360 px width)
  digits     height of the tallest number that can be seen, px at 360; dE digits / cloth
  clip       share of pixels at 254+ (blown) or under 4 (crushed) in all channels, %; cloth_clip = the same inside the cloth of a team
  L          mean lightness of the picture, 0..100
The limits in LIMITS are our own working values for a phone held at 30 cm (judgement, not a norm)."""
import argparse, json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIMITS = {'team': 18.0, 'worst': 8.0, 'ball': 25.0, 'ball360': 7.0, 'digits360': 9.0, 'digits': 30.0, 'clip': 1.0}
# Machado, Oliveira, Fernandes 2009, severity 1.0, linear RGB
DEUTER = np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]], np.float32)
VERSIONS = ('large', 'phone', 'dim45', 'grey', 'deuteranopia')


def linear(a):
    a = a.astype(np.float32) / 255
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def display(l):
    l = np.clip(l, 0, 1)
    return np.clip(np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055) * 255 + 0.5, 0, 255).astype(np.uint8)


def luminance(l):
    return l @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def lab(l):
    m = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]], np.float32)
    t = (l @ m.T) / np.array([0.95047, 1.0, 1.08883], np.float32)
    f = np.where(t > 0.008856, np.cbrt(np.maximum(t, 1e-9)), 7.787 * t + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def version(rgb, name):
    """what the eye gets (uint8 -> uint8); 'phone' = 360 px wide"""
    if name == 'phone':
        im = Image.fromarray(rgb)
        return np.asarray(im.resize((360, round(360 * im.size[1] / im.size[0])), Image.LANCZOS))
    l = linear(rgb)
    if name == 'dim45': return display(l * 0.45)
    if name == 'grey': return display(np.repeat(luminance(l)[..., None], 3, -1))
    if name == 'deuteranopia': return display(l @ DEUTER.T)
    return rgb


def classes(mask):
    """measuring frame -> boolean maps"""
    r, g, b = (mask[..., i].astype(int) for i in range(3))
    hi, lo = 190, 70
    d = {'O_cloth': (r > hi) & (g < lo) & (b < lo), 'O_digits': (r > hi) & (g < lo) & (b > hi), 'X_cloth': (g > hi) & (r < lo) & (b < lo), 'X_digits': (g > hi) & (r < lo) & (b > hi),
         'ball': (b > hi) & (r < lo) & (g < lo), 'floor': (b > 40) & (b < 110) & (r < 30) & (g < 30)}
    d['O_any'] = (r > 60) & (g < 60)
    d['X_any'] = (g > 60) & (r < 60)
    d['free'] = (r < 24) & (g < 24) & (b < 110)      # court or arena, nobody in front
    return d


def ring(inside, r0, r1):
    """pixels r0..r1 outside of a region"""
    d = ndi.distance_transform_edt(~inside)
    return (d >= r0) & (d <= r1)


def pairs(img_lab, y, a, b, cell=48, need=40):
    """per patch of the picture that holds enough of both regions: dE and luminance ratio of their means, lightness of the second region"""
    h, w = a.shape
    gy, gx = np.mgrid[0:h, 0:w]
    key = (gy // cell) * (w // cell + 1) + gx // cell
    n = key.max() + 1
    A = np.bincount(key[a], minlength=n); B = np.bincount(key[b], minlength=n)
    ok = (A >= need) & (B >= need)
    if not ok.any(): return np.zeros((0, 3))
    mean = lambda v, m, c: np.bincount(key[m], weights=v[m], minlength=n)[ok] / c[ok]
    dl = np.stack([mean(img_lab[..., i], a, A) - mean(img_lab[..., i], b, B) for i in range(3)], -1)
    ya, yb = mean(y, a, A), mean(y, b, B)
    return np.stack([np.linalg.norm(dl, axis=-1), (np.maximum(ya, yb) + 0.05) / (np.minimum(ya, yb) + 0.05), mean(img_lab[..., 0], b, B)], -1)


def stat(p):
    if len(p) == 0: return None
    med = lambda m: round(float(np.median(p[m, 0])), 1) if m.sum() > 1 else None
    return {'dE': round(float(np.median(p[:, 0])), 1), 'worst': round(float(np.percentile(p[:, 0], 10)), 1), 'ratio': round(float(np.median(p[:, 1])), 2), 'patches': int(len(p)), 'on_dark': med(p[:, 2] < 38), 'on_light': med(p[:, 2] >= 38)}


def numbers(digits):
    """heights in px of the numbers that can be seen (digits of one shirt are joined)"""
    lab_, n = ndi.label(ndi.binary_dilation(digits, iterations=6))
    hs = []
    for i, s in enumerate(ndi.find_objects(lab_)):
        m = digits[s] & (lab_[s] == i + 1)
        if m.sum() < 60: continue
        yy = np.where(m.any(1))[0]
        hs.append(int(yy.max() - yy.min() + 1))
    return sorted(hs, reverse=True)


def measure(rgb, mask):
    c = classes(mask)
    res = {'size': [int(rgb.shape[1]), int(rgb.shape[0])]}
    k = 360 / rgb.shape[1]
    around = {t: ring(c[f'{t}_any'], 3, 14) & c['free'] for t in 'OX'}
    near = {t: c[f'{t}_cloth'] for t in 'OX'}
    bm = c['ball']
    if bm.any():
        l, n = ndi.label(bm); big = np.argmax(ndi.sum(bm, l, range(1, n + 1))) + 1; bm = l == big
        yy, xx = np.where(bm); size = max(yy.max() - yy.min(), xx.max() - xx.min()) + 1
        res['ball'] = {'px': int(size), 'px360': round(size * k, 1)}
    ball_ring = ring(bm, 2, max(6, int(res.get('ball', {}).get('px', 20) * 0.45))) & ~c['ball'] if bm.any() else bm
    inner = ndi.binary_erosion(bm, iterations=2) if bm.any() else bm
    dig = {t: numbers(c[f'{t}_digits']) for t in 'OX'}
    top = max([h for t in 'OX' for h in dig[t]] or [0])
    res['digits'] = {'px': top, 'px360': round(top * k, 1), 'seen': [round(h * k, 1) for t in 'OX' for h in dig[t]]}
    res['views'] = {}
    for v in ('large', 'dim45', 'grey', 'deuteranopia'):
        img = version(rgb, v); li = linear(img); L = lab(li); y = luminance(li); q = {}
        for t in 'OX':
            q[t] = stat(pairs(L, y, near[t], around[t]))
            d = ndi.binary_erosion(c[f'{t}_digits'], iterations=1)
            q[f'{t}_digits'] = round(float(np.linalg.norm(L[d].mean(0) - L[near[t]].mean(0))), 1) if d.sum() > 80 and near[t].sum() > 80 else None
        if bm.any() and ball_ring.sum() > 30 and inner.sum() > 10:
            a, b = L[inner].mean(0), L[ball_ring].mean(0); ya, yb = y[inner].mean(), y[ball_ring].mean()
            q['ball'] = {'dE': round(float(np.linalg.norm(a - b)), 1), 'ratio': round(float((max(ya, yb) + 0.05) / (min(ya, yb) + 0.05)), 2)}
        res['views'][v] = q
    l = linear(rgb)
    res['blown'] = round(float((rgb >= 254).all(-1).mean() * 100), 3); res['crushed'] = round(float((rgb < 4).all(-1).mean() * 100), 2)
    # the same inside the cloth of each team: a dark kit without folds or a white one without weave has lost its material
    res['cloth_clip'] = {t: {'blown': round(float((rgb[near[t]] >= 254).all(-1).mean() * 100), 2), 'crushed': round(float((rgb[near[t]] < 4).all(-1).mean() * 100), 2)} for t in 'OX' if near[t].any()}
    res['meanL'] = round(float(lab(l)[..., 0].mean()), 1)
    fl = c['floor'] & ~ring(c['O_any'] | c['X_any'], 0, 2)
    if fl.any(): res['floorL'] = round(float(lab(l)[fl][:, 0].mean()), 1)
    res['notes'] = judge(res)
    return res


def judge(r):
    """what is below our own limits, in words"""
    n = []; v = r['views']
    for view, q in v.items():
        for t in 'OX':
            if q[t] and q[t]['dE'] < LIMITS['team']: n.append(f'{view}: team {t} dE {q[t]["dE"]}')
        if q.get('ball') and q['ball']['dE'] < LIMITS['ball'] * (0.5 if view in ('dim45', 'grey') else 1): n.append(f'{view}: ball dE {q["ball"]["dE"]}')
    if r.get('ball') and r['ball']['px360'] < LIMITS['ball360']: n.append(f'ball {r["ball"]["px360"]} px at 360')
    if r['digits']['px360'] and r['digits']['px360'] < LIMITS['digits360']: n.append(f'digits {r["digits"]["px360"]} px at 360')
    if r['blown'] > LIMITS['clip']: n.append(f'blown {r["blown"]} %')
    n += [f'cloth {t}: {k} {q[k]} %' for t, q in r['cloth_clip'].items() for k in q if q[k] > LIMITS['clip']]
    return n


def font(px):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, px)
    return ImageFont.load_default()


def sheet(rows, out, cell=300):
    """rows = [(name, rgb, result)]: one line per picture: large, 360 px (one to one), 45 %, grey, deuteranopia"""
    h = round(cell * 16 / 9); pw = 360; ph = 640; H = max(h, ph) + 46; W = cell * 4 + pw + 50
    S = Image.new('RGB', (W, H * len(rows)), '#0B1C3D'); d = ImageDraw.Draw(S); f, g = font(19), font(14)
    for i, (name, rgb, r) in enumerate(rows):
        y = i * H; v = r['views']; dig = r['digits']; b = r.get('ball', {})
        num = lambda t, w: '-' if not v[w][t] else f'{v[w][t]["dE"]:.0f}'
        d.text((10, y + 4), name, fill='#C9A24D', font=f)
        d.text((10, y + 27), f'O/X against background dE: normal {num("O", "large")}/{num("X", "large")}   45 % {num("O", "dim45")}/{num("X", "dim45")}   grey {num("O", "grey")}/{num("X", "grey")}   deuteranopia {num("O", "deuteranopia")}/{num("X", "deuteranopia")}'
               f'     ball {b.get("px360", "-")} px, digits {dig["px360"]} px at 360     blown {r["blown"]} %  crushed {r["crushed"]} %', fill='#E8E4DA', font=g)
        x = 0
        for name_ in VERSIONS:
            im = Image.fromarray(version(rgb, name_))
            if name_ == 'phone': S.paste(im.crop((0, 0, pw, ph)), (x + 10, y + 46)); x += pw + 20; continue
            S.paste(im.resize((cell, h), Image.LANCZOS), (x, y + 46)); d.text((x + 6, y + 50), name_, fill='#FFFFFF', font=g, stroke_width=2, stroke_fill='#000000'); x += cell + 7
    S.save(out, quality=90)
    return out


# ------------------------------------------------------------------------------------------------ render a whole axis
AXES = {
    'styles': ['signatureV2', 'cinematic3d', 'tacticalPro', 'signature', 'cinematic', 'tacticalStudio', 'darkElite', 'whiteLab', 'hybridBroadcast', 'nightGlass', 'goldenHour', 'socialV21', 'tacticalV21'],
    'lights': ['signatureV2', 'cinematic3d', 'tacticalPro', 'signature', 'arenaBroadcast', 'theatre', 'eliteCool', 'goldenHour', 'studioSoft', 'whiteLab', 'noirRim', 'daylight', 'fourPoint', 'corporate', 'socialV21', 'tacticalV21'],
    'grades': ['signature', 'cinematic', 'studio', 'darkElite', 'whiteLab', 'broadcast', 'heritage', 'signatureV2', 'cinematic3d', 'tacticalPro', 'socialV21', 'tacticalV21'],
    'floors': ['honeyMaple', 'clearMaple', 'naturalOak', 'smokedOak', 'darkWalnut', 'ash', 'mattMaple', 'whiteLab', 'charcoal', 'navyGlass', 'courtMaple', 'courtMatt'],
    'kits': ['navy', 'white', 'whiteGold', 'gold', 'ice', 'charcoal', 'midnight', 'cobalt'],
}
OVER = {'lights': lambda n: {'light': n}, 'grades': lambda n: {'grade': n}, 'floors': lambda n: {'court': {'wood': n}}, 'kits': lambda n: {'kits': {'O': n, 'X': n}}, 'styles': lambda n: {}}
CAMS = {
    'tactical': {'target': [0, 5.0, 1.0], 'dist': 13.5, 'pitch': 58, 'yaw': 14, 'fov': 42},
    'hero': {'target': {'follow': 'O1', 'z': 1.2}, 'dist': 7.2, 'pitch': 84, 'yaw': 10, 'fov': 36},
    'top': {'target': [0, 5.2, 0], 'dist': 17, 'pitch': 9, 'yaw': 0, 'fov': 44},
}


def spec(a, name, cam, mask=False):
    over = OVER[a.axis](name)
    if mask: over = {**over, 'kits': {'O': 'maskO', 'X': 'maskX'}}
    s = {'anim': f'gev2/anim/{a.play}.anim.json', 'play': json.load(open(f'{ROOT}/template/tactical/plays/{a.play}.json')), 'style': name if a.axis == 'styles' else a.style, 'tier': a.tier, 'duration': 1,
         'time': [[0, a.t], [1, a.t + 0.001]], 'camera': [{'at': 0, 'rig': {'type': 'orbit', **CAMS[cam]}}], 'overrides': over}
    if mask: s['debug'] = 'mask'
    return s


def axis(a):
    os.makedirs(a.out, exist_ok=True)
    names = a.only.split(',') if a.only else AXES[a.axis]
    cams = a.cam.split(',')
    if not a.sheet_only:
        jobs = [{'frame': 0, 'out': f'{a.out}/mask_{c}.png', 'props': {'spec': spec(a, names[0], c, True)}} for c in cams]
        jobs += [{'frame': 0, 'out': f'{a.out}/{a.axis}_{n}_{c}.jpg', 'props': {'spec': spec(a, n, c)}} for n in names for c in cams]
        step = 10 if len(jobs) > 12 else 12     # one hold of the render lock stays around 90 s
        for i in range(0, len(jobs), step):
            jf = f'{a.out}/{a.axis}.{os.getpid()}.jobs.json'
            json.dump({'serveUrl': a.serve, 'comp': 'Gev2Still', 'jobs': jobs[i:i + step]}, open(jf, 'w'))
            subprocess.run([f'{ROOT}/tools/gev2/lock.sh', 'node', 'scripts/gev2-stills.mjs', jf], cwd=f'{ROOT}/template', check=True)
            os.remove(jf)
    table = {}; kept = f'{a.out}/times_{a.axis}.json'
    sec = times(a, names, cams[0]) if a.time else json.load(open(kept)) if os.path.exists(kept) else {}
    for c in cams:
        mask = np.asarray(Image.open(f'{a.out}/mask_{c}.png').convert('RGB')); rows = []
        for n in names:
            rgb = np.asarray(Image.open(f'{a.out}/{a.axis}_{n}_{c}.jpg').convert('RGB')); r = measure(rgb, mask); r.update({'seconds': sec[n]} if n in sec else {}); table[f'{n}/{c}'] = r; rows.append((f'{n} · {c}', rgb, r))
        print(sheet(rows if not a.sheet_rows else rows[:a.sheet_rows], f'{a.out}/legibility_{a.axis}_{c}.jpg'))
    json.dump(table, open(f'{a.out}/legibility_{a.axis}.json', 'w'), indent=1)
    md = markdown(table)
    open(f'{a.out}/legibility_{a.axis}.md', 'w').write(md)
    print(md)


def frame_times(log, count):
    """render log of a clip with `count` shots -> best finished frame per shot in ms; frame 0 (it may be printed twice) builds shaders and does not count"""
    shots, prev = [], None
    for l in log.splitlines():
        m = re.search(r'gev2 frame (\d+): (\d+) ms', l)
        if not m: continue
        f, ms = int(m[1]), int(m[2])
        if f == 0 and prev != 0: shots.append([])
        if f and shots: shots[-1].append(ms)
        prev = f
    return [min(s) for s in shots] if len(shots) == count and all(shots) else None


def times(a, names, cam):
    """seconds of one finished frame per preset (three frames each), kept in times_<axis>.json. The machine is shared: compare presets of one run
    with each other, not runs"""
    res = {}
    for i in range(0, len(names), 7):
        part = names[i:i + 7]; shots = [{**spec(a, n, cam), 'fps': 30, 'duration': 0.1, 'profile': True} for n in part]
        jf = f'{a.out}/{a.axis}.{os.getpid()}.time.json'; json.dump({'fps': 30, 'shots': shots}, open(jf, 'w'))
        r = subprocess.run([f'{ROOT}/tools/gev2/lock.sh', 'node', 'scripts/gev2-clip.mjs', jf, f'{a.out}/time', '--serve', a.serve], cwd=f'{ROOT}/template', capture_output=True, text=True)
        os.remove(jf); ms = frame_times(r.stdout, len(part))
        if not ms: print('times: unexpected log', r.stdout[-600:], r.stderr[-300:], file=sys.stderr); continue
        res.update({n: round(m / 1000, 2) for n, m in zip(part, ms)})
    json.dump(res, open(f'{a.out}/times_{a.axis}.json', 'w'), indent=1); print('seconds per frame', res, flush=True)
    return res


def markdown(table):
    g = lambda q, k: '-' if not q else q[k]
    clip = lambda r, t: '-' if t not in r['cloth_clip'] else round(sum(r['cloth_clip'][t].values()), 2)
    L = ['| picture | O dE (worst) | O dark / light | O ratio | X dE (worst) | X dark / light | X ratio | ball dE | dim O/X | grey O/X | deut O/X | digits px@360 | ball px@360 | blown % | crushed % | cloth clipped O/X % | L | s/frame |', '|' + '---|' * 18]
    for n, r in table.items():
        v = r['views']; q = v['large']; t = lambda w: '/'.join(str(g(v[w][k], 'dE')) for k in 'OX')
        L.append(f"| {n} | {g(q['O'], 'dE')} ({g(q['O'], 'worst')}) | {g(q['O'], 'on_dark')} / {g(q['O'], 'on_light')} | {g(q['O'], 'ratio')} | {g(q['X'], 'dE')} ({g(q['X'], 'worst')}) | {g(q['X'], 'on_dark')} / {g(q['X'], 'on_light')} | {g(q['X'], 'ratio')} | {g(q.get('ball'), 'dE')} | {t('dim45')} | {t('grey')} | {t('deuteranopia')} | {r['digits']['px360']} | {r.get('ball', {}).get('px360', '-')} | {r['blown']} | {r['crushed']} | {clip(r, 'O')}/{clip(r, 'X')} | {r['meanL']} | {r.get('seconds', '-')} |")
    return '\n'.join(L) + '\n'


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('axis', choices=['frame', *AXES]); p.add_argument('picture', nargs='?')
    p.add_argument('--mask'); p.add_argument('--sheet'); p.add_argument('--json')
    p.add_argument('--cam', default='tactical'); p.add_argument('--out', default='/tmp/gev2/out/look/leg'); p.add_argument('--style', default='signatureV2'); p.add_argument('--play', default='gev2-spain')
    p.add_argument('--t', type=float, default=2.45); p.add_argument('--tier', default='PRODUCTION'); p.add_argument('--only'); p.add_argument('--serve', default='/tmp/gev2/bundle/v2'); p.add_argument('--sheet-only', action='store_true'); p.add_argument('--sheet-rows', type=int); p.add_argument('--time', action='store_true', help='also measure seconds per frame')
    a = p.parse_args()
    if a.axis != 'frame': return axis(a)
    if not a.picture or not a.mask: sys.exit('frame needs a picture and --mask')
    rgb = np.asarray(Image.open(a.picture).convert('RGB')); mask = Image.open(a.mask).convert('RGB')
    if mask.size != (rgb.shape[1], rgb.shape[0]): mask = mask.resize((rgb.shape[1], rgb.shape[0]), Image.NEAREST)
    r = measure(rgb, np.asarray(mask))
    if a.sheet: print(sheet([(os.path.basename(a.picture), rgb, r)], a.sheet))
    if a.json: json.dump(r, open(a.json, 'w'), indent=1)
    print(json.dumps(r, indent=1))


if __name__ == '__main__':
    main()
