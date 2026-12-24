#!/usr/bin/env python3
"""The sheets of the final report for the owner: Spanish captions, E2A palette, Anton + Inter, built on the cells of tools/gev2/compare.py.

  python3 tools/gev2/legibility.py styles --serve <bundle> --out $GEV2_LEG        first, for 09 and 10: frames and figures of the look laboratory (the same with `lights`)
  python3 tools/gev2/compare_final.py all [--serve <bundle>]                      the eleven sheets -> $GEV2_FINAL (default /tmp/gev2/out/w4compare/final)
  python3 tools/gev2/compare_final.py 04 05 ...                                   only these; pictures that exist already are not rendered again
  python3 tools/gev2/compare_final.py cells <cell ...> [--old] [--dev]            single pictures (--old: old engine; --dev: half size, DEVELOPMENT, to judge a camera)

ANTES = Tactical3D with the settings of the last reels (compare.py: V3.3 with every fix, look2, its own grade), AHORA = Gev2Clip at tier PRODUCTION: the same play file, second and camera
keys. Only 06 has two cameras (that is its subject). Figures: compare_numbers.py (bodies, framing, pictures, cost) and legibility.py; whoever changes bodies or looks runs them again."""
import argparse, hashlib, json, math, os, pathlib, subprocess, sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import compare as K  # noqa: E402
from compare import C, joint, orbit, pair, stand  # noqa: E402

FINAL = pathlib.Path(os.environ.get('GEV2_FINAL', '/tmp/gev2/out/w4compare/final'))
LEG = pathlib.Path(os.environ.get('GEV2_LEG', '/tmp/gev2/out/w4compare/leg'))
S, H, Z, I, Q = 'gev2-spain', 'gev2-hammer', 'gev2-zone23', 'gev2-iso', 'gev2-rotation'
NAVY, GOLD, DEEP, WHITE, QUIET, SOFT = '#0B1C3D', '#C9A24D', '#A9842F', '#FFFFFF', '#9FB0CC', '#D5DCEA'
DRIVE = [2.25 + 0.16 * i for i in range(8)]       # crossover and first steps of O2 past his defender
SLIDE = [1.10 + 0.12 * i for i in range(8)]       # lateral slide of the wing defender of the zone, nobody in front of him


def cells():
    D = K.cells()
    foot = lambda pid, t, w, s: [(a + b) / 2 for a, b in zip(joint(pid, t, w, 'an' + s), joint(pid, t, w, 'toe' + s))]      # noqa: E731
    D['m-jersey'] = C(S, 1.0, orbit(joint(S, 1.0, 'O3', 'chest'), 1.9, 84, 30, 28))
    mid = lambda pid, t, w, a, b: [(p + q) / 2 for p, q in zip(joint(pid, t, w, a), joint(pid, t, w, b))]      # noqa: E731
    D['m-skin'] = C(Z, 0.6, orbit(mid(Z, 0.6, 'O1', 'shR', 'elR'), 1.6, 82, 150, 28))
    hand = joint(Z, 0.6, 'O1', 'palmR', -0.05)
    D['fingers'] = C(Z, 0.6, orbit([hand[0] + 0.08, hand[1] - 0.045, hand[2]], 1.5, 80, 150, 26))       # 9 cm beside the palm: hand and whole ball in both engines
    D['m-shoe'] = C(S, 1.0, orbit(foot(S, 1.0, 'O3', 'R'), 1.35, 78, 80, 28))
    D['m-ball'] = C(H, 4.6, orbit(joint(H, 4.6, 'O2', 'palmR', -0.02), 1.45, 78, 118, 26))
    D['m-net'] = C(S, 1.0, orbit([0, 1.575, 2.86], 2.5, 97, 28, 30))
    D['m-floor'] = C(S, 1.0, orbit([2.35, 5.65, 0.02], 2.3, 66, 32, 34))
    for i, t in enumerate(DRIVE):
        D[f'drive{i}'] = C(I, K.r3(t), orbit(pair(['O2'], 0.98, 0.5), 5.6, 78, 100, 32))
    for i, t in enumerate(SLIDE):
        D[f'slide{i}'] = C(Z, K.r3(t), orbit(pair(['X4'], 0.92, 0.5), 5.2, 74, 12, 32))
    for n, cam in (('route', orbit([-0.95, 4.55, 0.9], 14.4, 57, 8, 36)), ('trail', orbit([-0.95, 4.35, 1.5], 13.2, 64, 12, 38))):      # the roller comes away from the left edge
        D[n] = dict(D[n], cam=cam)
    # help and read of the hammer (one story: the helper leaves his man, the pass goes to the corner), seen along the pass; who and what the options are worth comes from the events of the play
    ev = lambda kind: next(e for e in K.intel(H)['events'] if e['type'] == kind)      # noqa: E731
    paint, light, word = (lambda p, **a: {'painter': p, 'args': a}), (lambda fx, **a: {'fx': fx, 'args': a}), (lambda text, on, role='attack', **k: dict(text=text, on=on, role=role, **k))
    lift, read = ev('help_commit'), ev('decision')
    d, _, man = lift['players']
    me, worth = read['players'][0], {q['option']: q['value'] for q in read['geometry']['options']}
    to, t = read['geometry']['taken'].split()[1], K.r3(K.play(H)['marks']['skip.release'] - 0.11)
    D['help'] = C(H, 3.0, orbit([-0.8, 1.75, 0.9], 12.6, 58, 100, 36), old=[K.soft(d, K.CYAN), K.O('arrow3d', player=d, t0=lift['t0'], t1=lift['t1'], color=K.CYAN, width=0.2, draw=0.3, consume=True), K.soft(man, '#FFFFFF')],
                  old_screen=[K.pin(d, 'HELP', 'white')], floor=[paint('helpCommit', d=d, man=man, t0=lift['t0'], t1=lift['t1'])], labels=[word('HELP', d, 'defence')])
    D['read'] = C(H, t, orbit([1.7, 1.9, 0.9], 15.0, 60, 100, 36), age=2.7, old=[K.pulse(me), *K.dashed(H, me, to, t), *K.dashed(H, me, [0, 1.575], t, dim=True)], old_screen=[K.pin(to, 'CORNER'), K.pin(me, 'DRIVE', 'white')],
                  floor=[paint('decisionTree', **{'from': me, 'options': [{'to': 'rim', 'value': worth['drive'], 'kind': 'drive'}, {'to': to, 'value': worth[f'pass {to}'], 'kind': 'pass', 'over': True}], 'taken': 1, 'step': 0.42, 'lock': 1.6})],
                  fx=[light('passArc', **{'from': me, 'to': to, 'taken': True, 'delay': 0.54, 'lock': 1.6})], labels=[word('DRIVE', [0, 1.775], 'space', px=38), word('CORNER', to, px=38)],
                  calm=[{'players': [me, to, d], 'at': [[0, 1.575, 0.9]], 'r': 1.35, 'k': 1}])
    return D


# ---------------------------------------------------------------- figures that stand in the captions: measured on the bodies of today, never typed
def measured(kind):
    """compare_numbers.py bodies | framing, kept until a motion file changes (bodies 25 s, framing 50 s, no render)"""
    key = hashlib.sha1(json.dumps([(K.ANIM / f'{p}.anim.json').stat().st_mtime for p in K.FIVE]).encode()).hexdigest()[:10]
    f = K.OUT / f'numbers-{kind}-{key}.json'
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        print(f'measuring {kind} ...', flush=True)
        subprocess.run([sys.executable, str(K.R / 'tools/gev2/compare_numbers.py'), kind, '--json', str(f)], check=True, stdout=subprocess.DEVNULL)
    return json.loads(f.read_text())


def megabytes(folder):
    return math.ceil(sum(f.stat().st_size for f in (K.T / 'public' / folder).rglob('*') if f.is_file()) / 2 ** 20)      # as `du -sm` counts


def es(v, unit='', digits=0):
    """a figure as it is written in Spanish"""
    return f'{v:.{digits}f}'.replace('.', ',') + (f'\u00a0{unit}' if unit else '')


# ---------------------------------------------------------------- page
def font(name, px, weight=None):
    f = ImageFont.truetype(str(K.T / 'public' / f'{name}.woff2'), px)
    if weight:
        f.set_variation_by_axes([weight])
    return f


def wrap(text, f, width):
    out = []
    for part in text.split('\n'):
        line = ''
        for w in part.split():
            if line and f.getlength(f'{line} {w}') > width:
                out.append(line)
                line = w
            else:
                line = f'{line} {w}'.strip()
        out.append(line)
    return out


class Page:
    """a sheet that grows downwards: head, rows of pictures with small labels, notes at the foot"""

    def __init__(self, n, title, sub, W=2160, m=56):
        self.W, self.m, self.u = W, m, W / 2160
        self.S = Image.new('RGB', (W, 9000), NAVY)
        self.d, u = ImageDraw.Draw(self.S), self.u
        big = font('anton', round(150 * u))
        self.d.text((m, 34 * u), n, font=big, fill=GOLD)
        x = m + self.d.textlength(n, font=big) + 34 * u
        self.d.text((x, 34 * u), title.upper(), font=big, fill=WHITE)
        logo = Image.open(K.T / 'public/brand/e2a-logo-2026.png').convert('RGBA')
        h = round(190 * u)
        logo = logo.resize((round(logo.width * h / logo.height), h), Image.LANCZOS)
        self.S.paste(logo, (W - m - logo.width, round(36 * u)), logo)
        y, f = 232 * u, font('inter', round(44 * u), 500)
        for line in wrap(sub, f, W - 2 * m - logo.width - 40 * u):
            self.d.text((m, y), line, font=f, fill=SOFT)
            y += 58 * u
        self.y = round(y + 26 * u)

    def text(self, x, y, s, px, weight, fill):
        self.d.text((x, y), s, font=font('inter', round(px * self.u), weight), fill=fill)

    def row(self, groups, gap=8, between=40, tag=True, caption=46, limit=None):
        """groups = [(caption, [(tag, picture), ...]), ...]: all pictures of a row get the same height and fill the width; ANTES is quiet, everything else gold"""
        u, W, m = self.u, self.W, self.m
        gap, between = round(gap * u), round(between * u)
        n = sum(len(p) for _, p in groups)
        free = W - 2 * m - between * (len(groups) - 1) - gap * (n - len(groups))
        h = free / sum(im.width / im.height for _, p in groups for _, im in p)
        if limit and h > limit * u:
            h = limit * u
        x, y0 = float(m), self.y
        top = round(60 * u) if tag else 0
        deepest = 0
        for cap, pics in groups:
            x0, old = x, False
            for label, im in pics:
                w = h * im.width / im.height
                a, b = round(x), round(x + w)
                old = old if label[:1].isdigit() else label.startswith('ANTES')      # a time belongs to the engine named at the head of its row
                if tag and label:
                    self.text(a, y0, label, 38, 800, QUIET if old else GOLD)
                    self.d.rectangle([a, y0 + top - round(8 * u), b - 1, y0 + top - round(4 * u)], fill='#5B6C8E' if old else GOLD)
                self.S.paste(im.resize((b - a, round(h)), Image.LANCZOS), (a, y0 + top))
                x = x + w + gap
            x = x - gap + between
            if cap:
                f = font('inter', round(caption * u), 600)
                lines = wrap(cap, f, x - between - x0)
                for i, line in enumerate(lines):
                    self.d.text((x0, y0 + top + round(h) + (12 + 50 * i * caption / 40) * u), line, font=f, fill=WHITE)
                deepest = max(deepest, len(lines))
        self.y = round(y0 + top + h + (12 + 50 * deepest * caption / 40 + 30) * u if deepest else y0 + top + h + 18 * u)

    def notes(self, *blocks):
        """blocks = [(heading, text)]: what is better, where the old engine wins. Side by side, a thin gold line above"""
        u, W, m = self.u, self.W, self.m
        self.d.rectangle([m, self.y + 6 * u, W - m, self.y + 9 * u], fill=DEEP)
        y0, g = self.y + 34 * u, 60 * u
        w = (W - 2 * m - g * (len(blocks) - 1)) / len(blocks)
        end = y0
        for i, (head, text) in enumerate(blocks):
            x, y = m + i * (w + g), y0
            self.text(x, y, head, 42, 800, GOLD if i == 0 else SOFT)
            y += 62 * u
            f = font('inter', round(40 * u), 500)
            for line in wrap(text, f, w):
                self.d.text((x, y), line, font=f, fill=WHITE if i == 0 else SOFT)
                y += 54 * u
            end = max(end, y)
        self.y = round(end + 26 * u)

    def save(self, name, most=1_450_000):
        FINAL.mkdir(parents=True, exist_ok=True)
        f = FINAL / f'{name}.jpg'
        im = self.S.crop((0, 0, self.W, min(self.y, self.S.height)))
        for q in (92, 90, 88, 86, 84, 82, 79, 76, 72, 68, 60):
            im.save(f, quality=q, optimize=True, progressive=True)
            if f.stat().st_size <= most:
                break
        print(f'{f}: {im.width} x {im.height}, {f.stat().st_size / 1e6:.2f} MB, quality {q}')


ALL = (0, 0, 1, 1)


class Pics:
    """pictures of cells, asked for by name; everything a sheet needs is rendered in one go"""

    def __init__(self, serve, D):
        self.serve, self.D, self.have = serve, D, {}

    def get(self, old=(), new=(), scale=1.0):
        size = (round(1080 * scale), round(1920 * scale))
        if old:
            self.have.update({('old', k): v for k, v in K.old_cells(list(old), self.D, scale).items()})
        if new:
            self.have.update({('new', k): v for k, v in K.new_cells(self.serve, list(new), self.D, size=size).items()})
        return self

    def __call__(self, engine, name, box=ALL):
        return K.picture(self.have[engine, name], engine, box)

    def pair(self, name, box=ALL, box_old=None):
        return [('ANTES', self('old', name, box_old or box)), ('AHORA', self('new', name, box))]


# ---------------------------------------------------------------- sheets
def s01(P):
    five = [f'p{i}' for i in range(1, 6)]
    P.get(['body-o', 'body-x', 'face', 'fingers', *five], ['body-o', 'body-x', 'face', 'fingers', *five])
    p = Page('01', 'Jugadores', 'La misma jugada, el mismo segundo y la misma cámara en los dos motores.')
    p.row([('Recepción en la esquina', P.pair('body-o', (0.02, 0.1, 0.98, 0.94))), ('Defensor en la ayuda', P.pair('body-x', (0.02, 0.1, 0.98, 0.94)))])
    p.row([('Cara, pelo y barba', P.pair('face', (0.05, 0.27, 0.95, 0.69))), ('La mano que bota: dedos y palma', P.pair('fingers', (0.05, 0.27, 0.95, 0.69)))])
    box = (0.08, 0.08, 0.92, 0.95)
    p.row([('', [(f'ANTES · {i + 1}', P('old', n, box)) for i, n in enumerate(five)])])
    p.row([('Antes, un mismo cuerpo con otro número. Ahora, cinco físicos: base, escolta, alero, ala-pívot y pívot, cada uno con su cara, peinado y accesorios.', [(f'AHORA · {i + 1}', P('new', n, box)) for i, n in enumerate(five)])])
    p.notes(('LO QUE MEJORA', 'Proporciones de jugador real, cinco físicos distintos, dedos que agarran, dorsal y ribete propios de E2A.'),
            ('DÓNDE GANA EL ANTIGUO', 'De cerca, la camiseta blanca destaca más sobre el fondo que la azul. En un primer plano, la cara nueva sigue siendo de videojuego.'))
    p.save('01_jugadores')


def s02(P):
    P.get(['wide', 'floor', 'basket', 'hall'], ['wide', 'floor', 'basket', 'hall', 'wide@cinematic3d', 'wide@tacticalPro'])
    p = Page('02', 'Pistas', 'Pista, canasta y pabellón. La misma cámara en los dos motores.')
    p.row([('Media pista', P.pair('wide', (0, 0.02, 1, 0.86))), ('Canasta', P.pair('basket', (0, 0.02, 1, 0.86)))])
    p.row([('El suelo de cerca', P.pair('floor', (0, 0.06, 1, 0.8))), ('El pabellón', P.pair('hall', (0, 0.26, 1, 1)))])
    low = (0, 0.12, 1, 0.74)
    p.row([('', [('AHORA · Signature', P('new', 'wide', low)), ('AHORA · Cinematic', P('new', 'wide@cinematic3d', low)), ('AHORA · Tactical Pro', P('new', 'wide@tacticalPro', low))])])
    p.notes(('LO QUE MEJORA', 'Una pista que se reconoce como E2A: zona azul, línea dorada, logo, lema, barniz con reflejo y público. Tres acabados de la misma pista: diario, cine y explicación.'),
            ('DÓNDE GANA EL ANTIGUO', 'Su pabellón vacío no compite con la jugada: esa calma ahora solo la da Tactical Pro. Las letras del pabellón obligan a colocar los títulos con cuidado.'))
    p.save('02_pistas')


LOOKS = (('Signature', ''), ('Cinematic', '@cinematic3d'), ('Tactical Pro', '@tacticalPro'))


def s03(P):
    two = ['light-close', 'light-wide']
    P.get(two, [c + k for c in two for _, k in LOOKS])
    p = Page('03', 'Iluminación', 'La luz de antes y los tres acabados nuevos, de cerca y desde la cámara táctica. Las cifras: cuánto se separa cada color de lo que tiene al lado. Más es mejor.')
    seen = {}
    for c in two:
        L = [('ANTES', 'old', c)] + [(f'AHORA · {n}', 'new', c + k) for n, k in LOOKS]
        q = seen[c] = [contrast(e, P.D[c], P(e, x)) for _, e, x in L]
        p.row([(f"ataque {v['O']:.0f} · defensa {v['X']:.0f}\nbalón {v['ball']:.0f}", [(n, P(e, x, (0, 0.08, 1, 0.92)))]) for v, (n, e, x) in zip(q, L)], between=8, caption=38)
    a, b, c = seen['light-close'], seen['light-wide'], 'O'
    p.notes(('LO QUE MEJORA', 'Una luz principal que da volumen, bordes dorados y azules, sombras que pegan los pies al suelo. En la cámara táctica, el ataque y el balón se separan más del fondo.' if min(v[c] for v in b[1:]) > b[0][c] and min(v['ball'] for v in b[1:]) > b[0]['ball']
             else 'Una luz principal que da volumen, bordes dorados y azules, sombras que pegan los pies al suelo.'),
            ('DÓNDE GANA EL ANTIGUO', f"Su luz plana no esconde nada y, de cerca, su ataque blanco destaca más ({a[0][c]:.0f}) que el azul ({a[1][c]:.0f}). En Cinematic la defensa se pierde sobre la zona azul: solo para ganchos y finales."))
    p.save('03_iluminacion')


MATERIALS = (('m-jersey', 'Camiseta: malla, dorsal y ribete', (0.12, 0.27, 0.88, 0.74)), ('m-skin', 'Piel: tono, brillo y músculo', (0, 0.2, 1, 0.82)), ('m-shoe', 'Zapatilla: suela, cordones y calcetín', (0.02, 0.24, 0.98, 0.835)),
             ('m-ball', 'Balón: cuero, costuras y dedos', (0, 0.3, 1, 0.92)), ('m-net', 'Aro y red: cuerda con grosor', (0.06, 0.22, 0.94, 0.766)), ('m-floor', 'Suelo: tablas, barniz y pintura', (0, 0.2, 1, 0.82)))


def s04(P):
    P.get([m[0] for m in MATERIALS], [m[0] for m in MATERIALS])
    p = Page('04', 'Materiales', 'El mismo recorte de los dos motores, muy de cerca.')
    for i in (0, 2, 4):
        p.row([(cap, P.pair(n, box)) for n, cap, box in MATERIALS[i:i + 2]])
    p.notes(('LO QUE MEJORA', 'Cada material responde a la luz a su manera: la tela tiene trama y pliegues, la piel no es de plástico y el barniz refleja lo que tiene encima.'),
            ('DÓNDE GANA EL ANTIGUO', f"Su balón, más claro, se encuentra antes en los planos cercanos. Sus materiales planos también pesan menos: {megabytes('players3d')}\u00a0MB de archivos frente a {megabytes('gev2')}."))
    p.save('04_materiales')


def s05(P):
    a, b = [f'drive{i}' for i in range(8)], [f'slide{i}' for i in range(8)]
    P.get(a + b, a + b, 0.5)
    p = Page('05', 'Movimiento', 'Ocho posturas seguidas de la misma acción. La cámara acompaña al jugador.')
    word = lambda e, t: ('ANTES' if e == 'old' else 'AHORA') + f' · {t:.2f} s'.replace('.', ',')      # noqa: E731
    for names, times, cap, box in ((a, DRIVE, 'Cambio de mano y salida al aro: una postura cada 0,16 s', (0.16, 0.2, 0.98, 0.85)), (b, SLIDE, 'Desplazamiento defensivo lateral: una postura cada 0,12 s', (0.09, 0.22, 0.91, 0.87))):
        for e in ('old', 'new'):
            p.row([(cap if e == 'new' else '', [('ANTES' if e == 'old' else 'AHORA', P(e, n, box)) if i == 0 else (f'{times[i] - times[0]:.2f} s'.replace('.', ','), P(e, n, box)) for i, n in enumerate(names)])])
    N = measured('bodies')
    a, b = N['old'], N['new']
    p.notes(('LO QUE MEJORA', f"Movimiento capturado de personas reales. El pie apoyado se queda en su sitio: en cinco jugadas resbala {es(100 * b['drift_max'], 'cm', 1)} como mucho; antes, {es(100 * a['drift_max'], 'cm')}. Y el defensor trabaja con las manos."),
            ('DÓNDE GANA EL ANTIGUO', f"Sus muñecas son más tranquilas y su palma queda algo más cerca del balón: a {es(100 * a['palm_ball_p90'], 'cm')}, frente a {es(100 * b['palm_ball_p90'], 'cm')}." if a['palm_ball_p90'] < b['palm_ball_p90'] else 'Sus muñecas son más tranquilas: las nuevas se mueven con más nervio.'))
    p.save('05_movimiento')


MOMENTS = ((S, 'action', 'La acción: los dos bloqueos'), (H, 'detail', 'El detalle: un bloqueo libera al tirador'), (Q, 'payoff', 'El tiro: quién lanza y quién llega'), (S, 'payoff', 'El final: anotar entre dos defensores'))


def s06(P):
    D, L = P.D, []
    for pid, beat, cap in MOMENTS:
        m = next(q for q in K.camera_moments(pid, (beat,)) if q['beat'] == beat)
        n = f'{pid[5:]}-{beat}'
        D[f'cam-{n}-old'], D[f'cam-{n}-now'] = C(pid, m['t'], m['old']), C(pid, m['t'], m['smart'])
        L.append((cap, n))
    P.get([f'cam-{n}-old' for _, n in L], [f'cam-{n}-now' for _, n in L])
    p = Page('06', 'Cámara', 'El mismo segundo con el encuadre automático de cada motor. Es la única lámina en la que cambia la cámara: ese es su tema.')
    box = (0, 0.06, 1, 0.9)
    for i in (0, 2):
        p.row([(cap, [('ANTES', P('old', f'cam-{n}-old', box)), ('AHORA', P('new', f'cam-{n}-now', box))]) for cap, n in L[i:i + 2]])
    R = measured('framing')
    mean = lambda v: 100 * sum(v) / len(v)      # noqa: E731
    tall = lambda w: mean([sum(q['height'] for q in r[w]['players']) / len(r[w]['players']) for r in R])      # noqa: E731
    ball = lambda w: mean([r[w]['ball']['inside'] for r in R])      # noqa: E731
    z = 'old, zone overload'
    p.notes(('LO QUE MEJORA', f"La cámara sabe quién importa en cada momento: sus jugadores ocupan de media el {es(tall('smart'), '%')} de la altura; antes, el {es(tall(z), '%')} ({len(R)} planos de cinco jugadas)."),
            ('DÓNDE GANA EL ANTIGUO', f"Quieta y abierta, casi nunca pierde el balón: está en cuadro el {es(ball(z), '%')} del tiempo, frente al {es(ball('smart'), '%')} de la nueva. Para presentar un sistema entero sigue siendo la buena."))
    p.save('06_camara')


FX = (('trail', 'Balón en el aire: se ve su recorrido', (0, 0.06, 1, 0.82)), ('impact', 'Contacto del bloqueo: el suelo lo marca', (0, 0.045, 1, 0.805)), ('free', 'Jugador libre: luz sobre él', (0, 0.14, 1, 0.9)), ('calm', 'Atención: el resto baja de luz', (0, 0.12, 1, 0.88)))


def s07(P):
    P.get([f[0] for f in FX], [f[0] for f in FX])
    p = Page('07', 'Efectos', 'El mismo momento y la misma idea, con los efectos de cada motor.')
    for i in (0, 2):
        p.row([(cap, P.pair(n, box)) for n, cap, box in FX[i:i + 2]])
    p.notes(('LO QUE MEJORA', 'Los efectos son luz dentro de la pista: los jugadores los tapan, el suelo los refleja y solo salen cuando hay algo que contar.'),
            ('DÓNDE GANA EL ANTIGUO', 'Sus marcas planas se ven con cualquier fondo. Las nuevas piden un suelo oscuro o bajar la luz del resto.'))
    p.save('07_efectos')


TAC = (('who', 'Quién tiene el balón y quién le defiende', (0, 0.145, 1, 0.945)), ('route', 'La continuación hacia el aro', (0, 0.05, 1, 0.85)), ('help', 'La ayuda: quién sale y a quién deja', (0, 0.1, 1, 0.9)), ('read', 'La lectura: aro o esquina', (0, 0.15, 1, 0.975)))


def s08(P):
    P.get([f[0] for f in TAC], [f[0] for f in TAC])
    p = Page('08', 'Representación táctica', 'La misma idea de juego, dibujada por los dos motores.')
    for i in (0, 2):
        p.row([(cap, P.pair(n, box)) for n, cap, box in TAC[i:i + 2]])
    p.notes(('LO QUE MEJORA', 'El gráfico sale de la jugada: distancias, ayudas y pases medidos, no colocados a ojo. Los pases suben por el aire y el bueno se fija en dorado.'),
            ('DÓNDE GANA EL ANTIGUO', 'Una placa blanca con letra azul se lee sobre cualquier fondo, y la línea discontinua del pase posible es más sobria. Se mantienen en los vídeos aprobados.'))
    p.save('08_representacion_tactica')


# ---------------------------------------------------------------- the look laboratory (frames and figures of legibility.py)
STYLES = (('signatureV2', 'Signature', 'El de diario: sirve para casi todos los reels', 1), ('cinematic3d', 'Cinematic', 'Ganchos, portadas y finales de jugada', 1), ('tacticalPro', 'Tactical Pro', 'Explicar una jugada con gráficos', 1),
          ('hybridBroadcast', 'Hybrid Broadcast', 'Situaciones de partido, con marcador', 0), ('darkElite', 'Dark Elite', 'Perfil de un jugador y scouting', 0), ('whiteLab', 'White Lab', 'Técnica paso a paso', 0),
          ('nightGlass', 'Night Glass', 'Espacios y datos', 0), ('goldenHour', 'Golden Hour', 'Cierres e historias: no para explicar', 0),
          ('signature', 'Signature 2.0', 'Primera versión del de diario', 0), ('cinematic', 'Theatre', 'Primera versión del de cine', 0), ('tacticalStudio', 'Tactical Studio', 'Primera versión del de explicar', 0),
          ('socialV21', 'Social V2.1', 'Reels con caras legibles', 0), ('tacticalV21', 'Tactical V2.1', 'Explicar con la sala visible', 0))
LIGHTS = (('signatureV2', 'Signature', 'La de casa: equilibrada', 1), ('cinematic3d', 'Cinematic', 'Un foco fuerte, sombras largas', 1), ('tacticalPro', 'Tactical Pro', 'Pareja, sombras cortas', 1), ('arenaBroadcast', 'Televisión', 'La más clara', 0), ('eliteCool', 'Élite', 'Blanco neutro, grada oscura', 0),
          ('theatre', 'Teatro', 'Cálida, grada a oscuras', 0), ('goldenHour', 'Hora dorada', 'Todo naranja: para cierres', 0), ('daylight', 'Luz de día', 'Sombras que cruzan la pista', 0), ('studioSoft', 'Estudio', 'Suave, poco carácter', 0), ('noirRim', 'Contraluz', 'Siluetas: solo un gancho', 0),
          ('corporate', 'Corporativa', 'Suave, para presentaciones', 0), ('fourPoint', 'Cuatro focos', 'Pabellón pequeño', 0), ('whiteLab', 'Laboratorio', 'Para el suelo blanco', 0), ('signature', 'Signature 1', 'Primera versión', 0),
          ('socialV21', 'Social V2.1', 'Reels con caras legibles', 0), ('tacticalV21', 'Tactical V2.1', 'Explicar con la sala visible', 0))
LIMIT = {'O': 18, 'X': 18, 'ball': 25}      # legibility.py, LIMITS: our own working values for a phone


def gallery(p, axis, names, cols, box, figures=None):
    """grid of the same frame in every entry of an axis; returns the free place after the last one: (x, y, width)"""
    u, W, m = p.u, p.W, p.m
    g = 24 * u
    w = (W - 2 * m - g * (cols - 1)) / cols
    x = y = 0
    for i, (n, name, use, final) in enumerate(names):
        im = K.picture(LEG / f'{axis}_{n}_tactical.jpg', 'new', box)
        h = w * im.height / im.width
        deep = h + 172 * u
        x, y = m + (i % cols) * (w + g), p.y + (i // cols) * deep
        p.S.paste(im.resize((round(w), round(h)), Image.LANCZOS), (round(x), round(y)))
        if final:
            p.d.rectangle([x, y, x + w - 1, y + 6 * u], fill=GOLD)
        k = 40 if cols < 5 else 34
        p.text(x, y + h + 10 * u, name, k, 800, GOLD if final else WHITE)
        f = font('inter', round((30 if cols < 5 else 25) * u), 500)
        for j, line in enumerate(wrap(use, f, w)[:2]):
            p.d.text((x, y + h + (62 + 38 * j if cols < 5 else 54 + 32 * j) * u), line, font=f, fill=SOFT)
        if figures:
            q = figures[n]
            f, xx, yy = font('inter', round(27 * u), 700), x, y + h + 92 * u
            for word, key in (('at', 'O'), ('def', 'X'), ('bal', 'ball')):
                low = q[key] < LIMIT[key]
                s = f'{word} {int(q[key]) if low else round(q[key])}' + (' bajo' if low else '')      # 24,8 is not 25
                p.d.text((xx, yy), s, font=f, fill=QUIET if low else WHITE)
                xx += p.d.textlength(s, font=f) + 18 * u
    n = len(names)
    free = (m + (n % cols) * (w + g), p.y + (n // cols) * deep, w) if n % cols else None
    p.y = round(p.y + -(-n // cols) * deep)
    return free


def legend(p, free, head, lines, px=32):
    x, y, w = free
    p.text(x, y, head, 40, 800, GOLD)
    y, f = y + 62 * p.u, font('inter', round(px * p.u), 500)
    for part in lines:
        for line in wrap(part, f, w):
            p.d.text((x, y), line, font=f, fill=WHITE)
            y += px * 1.36 * p.u
        y += 18 * p.u


def s09(P):
    p = Page('09', 'Estilos', f'La misma jugada y la misma cámara en los {len(STYLES)} estilos. En dorado, los tres finales.')
    free = gallery(p, 'styles', STYLES, 4, (0, 0.12, 1, 0.9))
    legend(p, free, 'CÓMO ELEGIR', ['Un reel normal: Signature.', 'Hay que explicar con líneas y nombres: Tactical Pro.', 'Hay que parar el dedo: Cinematic, y luego volver a Signature.', 'Los demás, para series propias. La pista y el logo son siempre los de E2A.'])
    p.save('09_estilos')


def s10(P):
    T = json.loads((LEG / 'legibility_lights.json').read_text())
    F = {n: {'O': T[f'{n}/tactical']['views']['large']['O']['dE'], 'X': T[f'{n}/tactical']['views']['large']['X']['dE'], 'ball': T[f'{n}/tactical']['views']['large']['ball']['dE']} for n, *_ in LIGHTS}
    p = Page('10', 'Luces', f'{len(LIGHTS)} montajes de luz sobre la misma escena: solo cambian las lámparas. En dorado, las tres elegidas.')
    free = gallery(p, 'lights', LIGHTS, 5, (0, 0.12, 1, 0.9), F)
    legend(p, free, 'LAS CIFRAS', ['Cuánto se separa del fondo el color de cada cosa: at = camiseta del ataque, def = de la defensa, bal = balón.', 'Más es mejor. Para un móvil pedimos 18 a los equipos y 25 al balón.'], 27)
    p.save('10_luces')


def dim(im, view):
    import legibility as L
    import numpy as np
    a = np.asarray(im)
    return im if view == 'normal' else Image.fromarray(L.version(a, 'grey') if view == 'grey' else L.display(L.linear(a) * 0.4))


def contrast(engine, x, im):
    """figures of a picture that is in memory: shirts and ball against what is directly beside them, the same measure for both engines (compare_numbers.py)"""
    import compare_numbers as N
    keep, K.picture = K.picture, lambda *a, **k: im
    try:
        q = N.picture_numbers(engine, x, '')
    finally:
        K.picture = keep
    return q


def s11(P):
    P.get(['light-wide'], ['light-wide' + k for _, k in LOOKS])
    cols = [('ANTES', 'old', 'light-wide')] + [(n.upper(), 'new', 'light-wide' + k) for n, k in LOOKS]
    p = Page('11', 'En el móvil', 'La cámara táctica a tamaño real de teléfono: 360 puntos de ancho.', W=4 * 360 + 3 * 22 + 2 * 42, m=42)
    good = {}
    for view, cap in (('normal', 'Pantalla normal'), ('dim', 'Pantalla al 40 % de brillo, en la calle'), ('grey', 'En grises: lo que queda sin el color')):
        pics, said = [], []
        for name, e, c in cols:
            im = dim(P(e, c), view)
            q = contrast(e, P.D[c.partition('@')[0]], im)
            pics.append((name, im.resize((360, 640), Image.LANCZOS).crop((0, 40, 360, 560))))
            said.append([(word, q[key + '360'], LIMIT[key]) for word, key in (('ataque', 'O'), ('defensa', 'X'), ('balón', 'ball'))])
            good[view, name] = all(v >= limit for _, v, limit in said[-1])
            print(view, name, {k: round(v, 1) for k, v in q.items() if v is not None and k in ('O', 'X', 'ball', 'O360', 'X360', 'ball360', 'Omin360', 'Xmin360')})
        p.text(p.m, p.y, cap, 44, 700, WHITE)
        p.y = round(p.y + 66 * p.u)
        p.row([('', pics)], gap=22 / p.u)
        f = font('inter', round(28 * p.u), 600)
        for i, figures in enumerate(said):
            x = p.m + i * 382
            for j, (word, v, limit) in enumerate(figures):
                s = f'{word} {int(v) if v < limit else round(v)}'
                p.d.text((x, p.y - 6 * p.u), s, font=f, fill=WHITE if v >= limit else '#7387AB')
                x += p.d.textlength(s, font=f)
                if j < 2:
                    p.d.text((x, p.y - 6 * p.u), ' · ', font=f, fill='#7387AB')
                    x += p.d.textlength(' · ', font=f)
        p.y = round(p.y + 62 * p.u)
    only = [n for n, *_ in cols if good['normal', n] and good['grey', n]] == ['TACTICAL PRO']      # said only when it is measured
    p.notes(('LAS CIFRAS', 'Cuánto se separa cada color de lo que tiene al lado. Más es mejor. En gris azulado, las que se quedan cortas: menos de 18 en los equipos o de 25 en el balón.'),
            ('QUÉ USAR', 'Para explicar, Tactical Pro' + (': el único que cumple en pantalla normal y en grises' if only else '') + '. En Signature el balón queda justo: si importa, se marca. En Cinematic se pierde la defensa: solo para ganchos y finales.'))
    p.save('11_movil')


SHEETS = {'01': s01, '02': s02, '03': s03, '04': s04, '05': s05, '06': s06, '07': s07, '08': s08, '09': s09, '10': s10, '11': s11}


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('what', nargs='+'), a.add_argument('--serve', default='/tmp/gev2/bundle/w4compare'), a.add_argument('--dev', action='store_true'), a.add_argument('--old', action='store_true')
    a.add_argument('--scale', type=float, default=1.0)
    a = a.parse_args()
    D = cells()
    if a.what[0] == 'cells':
        names, half = a.what[1:], 0.5 if a.dev else a.scale
        if a.old:
            got = K.old_cells(names, D, half)
        else:
            got = K.new_cells(a.serve, names, D, tier='DEVELOPMENT' if a.dev else 'PRODUCTION', size=(round(1080 * half), round(1920 * half)))
        return print(json.dumps({k: str(v) for k, v in got.items()}, indent=1))
    P = Pics(a.serve, D)
    for n in list(SHEETS) if a.what == ['all'] else a.what:
        SHEETS[n[:2]](P)


if __name__ == '__main__':
    main()
