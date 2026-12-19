# E2A Badalona Dream Team V001 — picture compositor (1080x1920, 30 fps)
# Usage: python3 edit_v001.py OUT.mp4 [--clean] [--from S --to E] [--stills t1,t2,...]
import sys, json, subprocess, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
MEZ = '/tmp/bdl/mez'
FONTS = '/tmp/bdl/fonts'
NAVY = (11, 28, 61); GOLD = (201, 162, 77); WHITE = (255, 255, 255); OFFW = (244, 241, 234)
NARR0 = 9.95          # narration raw t=0 lands here
MARC0 = 51.82         # Marcos IMG_1124 src t=0 lands here
END = 59.9

args = sys.argv[1:]
OUT = args[0]
CLEAN = '--clean' in args
T_FROM = float(args[args.index('--from') + 1]) if '--from' in args else 0.0
T_TO = float(args[args.index('--to') + 1]) if '--to' in args else END
STILLS = [float(x) for x in args[args.index('--stills') + 1].split(',')] if '--stills' in args else None

def F(name, size): return ImageFont.truetype(f'{FONTS}/{name}.ttf', size)
TITLE = lambda s: F('BarlowCondensed-800', s)
SUB = lambda s: F('BarlowSemiCondensed-600', s)
LABEL = lambda s: F('BarlowSemiCondensed-700', s)

def ease(x): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def inout(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def win(t, a, b, fi=0.25, fo=0.2):
    if t < a or t > b: return 0.0
    return min(ease((t - a) / fi) if fi else 1, ease((b - t) / fo) if fo else 1)

# ---------------- shots ----------------
# (start, end, source, src_start, grade)
SHOTS = [
    (0.00, 10.00, '/tmp/bdl/comp/test_1103_1113.mp4', 0.00, 'stairs'),
    (10.00, 12.60, f'{MEZ}/IMG_1101.mp4', 0.20, 'roll'),
    (12.60, 17.85, f'{MEZ}/IMG_1129.mp4', 4.00, 'roll'),
    (17.85, 19.05, f'{MEZ}/IMG_1129.mp4', 16.0, 'roll'),
    (19.05, 20.20, f'{MEZ}/IMG_1120.mp4', 0.80, 'roll'),
    (20.20, 21.20, f'{MEZ}/IMG_1121.mp4', 1.00, 'roll'),
    (21.20, 22.50, f'{MEZ}/IMG_1131.mp4', 0.50, 'roll'),
    (22.50, 24.00, 'PHOTO_TEAM', 0, 'photo'),
    (24.00, 29.00, f'{MEZ}/IMG_1129.mp4', 22.0, 'roll'),
    (29.00, 33.00, f'{MEZ}/IMG_1120.mp4', 1.90, 'roll'),
    (33.00, 34.60, f'{MEZ}/IMG_1130.mp4', 0.60, 'roll'),
    (34.60, 39.40, f'{MEZ}/IMG_1121.mp4', 3.00, 'roll'),
    (39.40, 42.10, f'{MEZ}/IMG_1100.mp4', 4.00, 'roll'),
    (42.10, 43.80, f'{MEZ}/IMG_1099.mp4', 0.80, 'roll'),
    (43.80, 45.60, f'{MEZ}/IMG_1131.mp4', 2.80, 'roll'),
    (45.60, 50.35, f'{MEZ}/IMG_1132.mp4', 0.50, 'roll'),
    (50.35, 52.70, f'{MEZ}/IMG_1097.mp4', 0.80, 'roll'),
    (52.70, END, f'{MEZ}/IMG_1124.mp4', 52.70 - MARC0, 'marcos'),
]

ARCH = '/tmp/bdl/archive'
PHOTO_TEAM = Image.open(f'{ARCH}/Dream_Team_at_the_1992_Summer_Olympics.JPEG').convert('RGB')
PHOTO_JORDAN = Image.open(f'{ARCH}/Cazzaro_Jordan.jpg').convert('RGB')

def grade(arr, kind):
    a = arr.astype(np.float32) / 255.0
    if kind in ('roll', 'stairs', 'marcos'):
        # hable tonemap leaves the image slightly dark/flat: lift + gentle S-curve + saturation
        a = np.clip(a * 1.06 + 0.012, 0, 1)
        a = a + 0.10 * (a - 0.5) * (1 - np.abs(2 * a - 1))  # soft contrast
        lum = (a * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(-1, keepdims=True)
        a = lum + (a - lum) * 1.08
    return np.clip(a * 255, 0, 255)

def cover(img, w, h):
    s = max(w / img.width, h / img.height)
    im = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    x = (im.width - w) // 2; y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def frames_for(shot):
    a, b, src, s0, kind = shot
    n = int(round((b - a) * FPS))
    if src == 'PHOTO_TEAM':
        bg = np.asarray(cover(PHOTO_TEAM, W, H)).astype(np.float32)
        for i in range(n): yield bg
        return
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{s0:.3f}', '-i', src, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    last = None
    for i in range(n):
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            buf = last
        last = buf
        yield grade(np.frombuffer(buf, np.uint8).reshape(H, W, 3), kind)
    p.stdout.close(); p.wait()

# ---------------- overlay helpers ----------------
def text_w(d, s, f, track=0):
    if not s: return 0
    return d.textlength(s, font=f) + track * (len(s) - 1)

def draw_text(d, xy, s, f, fill, track=0, anchor='l', shadow=None):
    x, y = xy
    tw = text_w(d, s, f, track)
    if anchor == 'c': x -= tw / 2
    elif anchor == 'r': x -= tw
    if track == 0:
        if shadow: d.text((x + shadow[0], y + shadow[1]), s, font=f, fill=shadow[2])
        d.text((x, y), s, font=f, fill=fill)
        return
    for ch in s:
        if shadow: d.text((x + shadow[0], y + shadow[1]), ch, font=f, fill=shadow[2])
        d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + track

def darken(base, t, region, amount):
    # selective soft darkening of an area (y0,y1) — leaves the rest of the city visible
    y0, y1 = region
    yy = np.arange(H, dtype=np.float32)
    m = np.clip(np.minimum((yy - y0) / 220.0, (y1 - yy) / 220.0), 0, 1)
    m = inout(m) if np.isscalar(m) else m * m * (3 - 2 * m)
    base *= (1 - amount * m)[:, None, None]

def card(ov, img, cx, cy, w, t, t0, t1, label=None, credit=None, border=6):
    a = win(t, t0, t1, 0.30, 0.22)
    if a <= 0: return
    h = int(img.height * w / img.width)
    dy = int((1 - ease((t - t0) / 0.30)) * 46)
    im = img.resize((w, h), Image.LANCZOS)
    x0 = int(cx - w / 2); y0 = int(cy - h / 2) + dy
    sh = Image.new('L', (w + 120, h + 120), 0)
    ImageDraw.Draw(sh).rectangle((60, 75, 60 + w, 75 + h), fill=int(150 * a))
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    ov.paste((0, 0, 0, 255), (x0 - 60, y0 - 60), sh)
    fr = Image.new('RGBA', (w + 2 * border, h + 2 * border), OFFW + (int(255 * a),))
    ov.alpha_composite(fr, (x0 - border, y0 - border))
    ima = im.convert('RGBA'); ima.putalpha(int(255 * a))
    ov.alpha_composite(ima, (x0, y0))
    d = ImageDraw.Draw(ov)
    if label:
        f = LABEL(34)
        draw_text(d, (x0, y0 + h + border + 22), label, f, GOLD + (int(255 * a),), track=3)
    if credit:
        draw_text(d, (x0, y0 + h + border + (68 if label else 20)), credit, SUB(22), (235, 235, 235, int(200 * a)))

def kicker(d, x, y, s, a, color=GOLD, size=36, anchor='l'):
    draw_text(d, (x, y), s, LABEL(size), color + (int(255 * a),), track=4, anchor=anchor)

# ---------------- subtitles ----------------
def sub_groups():
    groups = []
    MERGE = {('nineteen', 'ninety-two.'): '1992.', ('forty-three', 'point', 'eight'): '43.8',
             ('one', 'hundred', 'seventeen'): '117', ('eighty-five,',): '85,'}
    def norm(words):
        out = []; i = 0
        while i < len(words):
            hit = None
            for k, v in MERGE.items():
                if tuple(w[2] for w in words[i:i + len(k)]) == k: hit = (len(k), v)
            if hit:
                out.append((words[i][0], words[i + hit[0] - 1][1], hit[1])); i += hit[0]
            else:
                out.append(tuple(words[i])); i += 1
        return [(s0, e0, t.replace('dream', 'Dream').replace('team.', 'Team.') if 'dream' in t or (t == 'team.' and out and out[-1][2] == 'dream') else t) for s0, e0, t in out]
    def add(words, offset, maxc=34):
        words = norm(words); cur = []
        for i, (s0, e0, t) in enumerate(words):
            cur.append((s0 + offset, e0 + offset, t))
            ln = len(' '.join(x[2] for x in cur))
            rest = []
            for w in words[i + 1:]:
                rest.append(w[2])
                if w[2].endswith(('.', '?')): break
            sentence_end = t.endswith(('.', '?'))
            nxt = words[i + 1] if i + 1 < len(words) else None
            gap = nxt and (nxt[0] - e0) > 0.6
            too_long = nxt and ln + len(nxt[2]) + 1 > maxc and len(rest) > 1
            comma = t.endswith(',') and ln > 14
            if sentence_end or gap or too_long or comma or not nxt:
                groups.append(cur); cur = []
    real = json.load(open('/tmp/bdl/words_by_clip.json'))
    A = [w for w in real['IMG_1103'] if 3.0 < w[0] < 6.3]
    B = [w for w in real['IMG_1113'] if 7.0 < w[0] < 13.5]
    M = [w for w in real['IMG_1124'] if 1.0 < w[0] < 5.8]
    add(A, -2.90)
    add(B, -3.71)
    narr = json.load(open('/tmp/bdl/voice/narr_words.json'))
    add([tuple(x) for x in narr], NARR0)
    add(M, MARC0)
    merged = []
    for g in groups:
        if merged and len(g) <= 2 and not merged[-1][-1][2].endswith(('.', '?')) and \
           len(' '.join(x[2] for x in merged[-1] + g)) <= 48:
            merged[-1] = merged[-1] + g
        else:
            merged.append(g)
    groups = merged
    out = []
    for g in groups:
        txt = ' '.join(x[2] for x in g)
        txt = txt.replace('nineteen ninety-two', '1992').replace('forty-three point eight', '43.8') \
                 .replace('one hundred seventeen', '117').replace('eighty-five', '85').replace('dream team', 'Dream Team').replace('Dream team', 'Dream Team')
        out.append([g[0][0] - 0.06, g[-1][1] + 0.12, txt])
    for i in range(len(out) - 1):
        out[i][1] = min(out[i][1], out[i + 1][0] - 0.02)
        if out[i + 1][0] - out[i][1] < 0.25: out[i][1] = out[i + 1][0] - 0.02
    return out

SUBS = sub_groups()

def draw_subs(ov, t):
    if CLEAN: return
    d = ImageDraw.Draw(ov)
    for a, b, txt in SUBS:
        if a <= t <= b:
            al = min(1, (t - a) / 0.08, (b - t) / 0.08)
            f = SUB(66)
            words = txt.split(); lines = [txt]
            if text_w(d, txt, f) > 860:
                best = None
                for k in range(1, len(words)):
                    l1, l2 = ' '.join(words[:k]), ' '.join(words[k:])
                    m = max(text_w(d, l1, f), text_w(d, l2, f))
                    if best is None or m < best[0]: best = (m, [l1, l2])
                lines = best[1]
            y = 1445 - (len(lines) - 1) * 40
            for ln in lines:
                lay = Image.new('RGBA', (W, 110), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                draw_text(ld, (W / 2, 14), ln, f, (0, 0, 0, int(150 * al)), anchor='c')
                lay = lay.filter(ImageFilter.GaussianBlur(5))
                ov.alpha_composite(lay, (0, int(y) - 10))
                d = ImageDraw.Draw(ov)
                draw_text(d, (W / 2, y), ln, f, OFFW + (int(255 * al),), anchor='c')
                y += 80

# ---------------- graphics per time ----------------
LOGO = Image.open('/home/user/e2a-tiktok-media/template/public/brand/e2a-logo-2026.png').convert('RGBA')

def graphics(base, t):
    # selective darkening happens on the float base before the overlay
    if 12.6 <= t < 17.85: darken(base, t, (330, 1460), 0.6 * win(t, 12.6, 17.85, 0.3, 0.2))
    if 17.85 <= t < 22.5: darken(base, t, (250, 1350), 0.62)
    if 22.5 <= t < 24.0: darken(base, t, (180, 700), 0.5)
    if 10.0 <= t < 12.6: darken(base, t, (300, 900), 0.5 * win(t, 10.0, 12.6, 0.5, 0.2))
    if 33.0 <= t < 34.6: darken(base, t, (150, 420), 0.4)
    if t >= 57.6: darken(base, t, (1180, 1560), 0.45 * win(t, 57.6, 99, 0.4, 0))
    if 24.0 <= t < 33.0: darken(base, t, (330, 1250), 0.66)
    if 34.6 <= t < 39.4: darken(base, t, (260, 1250), 0.66 * win(t, 34.6, 39.4, 0.4, 0.2))
    if 45.6 <= t < 50.35: darken(base, t, (380, 1250), 0.6 * win(t, 45.6, 50.35, 0.3, 0.2))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)

    # opening: present-day label

    # 1992 reveal
    a = win(t, 10.9, 12.55, 0.25, 0.2)
    if a:
        f = TITLE(300); s = '1992'
        reveal = ease((t - 10.9) / 0.35)
        lay = Image.new('RGBA', (W, 360), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        draw_text(ld, (W / 2, 0), s, f, WHITE + (int(255 * a),), anchor='c')
        mask = Image.new('L', (W, 360), 0); ImageDraw.Draw(mask).rectangle((0, int(360 * (1 - reveal)), W, 360), fill=255)
        lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.split()[3]), np.asarray(mask))))
        ov.alpha_composite(lay, (0, 360))
        kicker(d, W / 2, 735, 'BARCELONA OLYMPICS  ·  BADALONA', a, GOLD, 38, 'c')
        d.line((W / 2 - 80 * reveal, 800, W / 2 + 80 * reveal, 800), fill=GOLD + (int(255 * a),), width=3)

    # team photo card
    card(ov, PHOTO_TEAM, W / 2, 800, 560, t, 12.75, 17.8,
         label='BADALONA  ·  4 AUG 1992  ·  USA vs PUERTO RICO',
         credit='Photo: Ken Hackman, U.S. Air Force · public domain')
    if win(t, 12.75, 17.8):
        kicker(d, W / 2, 255, 'FIRST OLYMPICS WITH NBA PLAYERS', win(t, 13.6, 17.8, 0.3, 0.2), OFFW, 34, 'c')

    # names
    names = [(17.85, 19.05, 'MICHAEL', 'JORDAN', '#9'), (19.05, 20.2, 'MAGIC', 'JOHNSON', '#15'),
             (20.2, 21.2, 'LARRY', 'BIRD', '#7'), (21.2, 22.5, 'CHARLES', 'BARKLEY', '#14')]
    for a0, a1, n1, n2, num in names:
        a = win(t, a0, a1, 0.12, 0.08)
        if not a: continue
        dy = int((1 - ease((t - a0) / 0.22)) * 30)
        if n2 == 'JORDAN':
            card(ov, PHOTO_JORDAN, W / 2, 1010, 640, t, a0, a1 + 0.02, credit='Photo: Gapvenezia · CC BY-SA 3.0 · Wikimedia Commons')
            d = ImageDraw.Draw(ov)
            draw_text(d, (W / 2, 330 + dy), f'{n1} {n2}', TITLE(118), WHITE + (int(255 * a),), anchor='c')
            kicker(d, W / 2, 470 + dy, f'{num}  ·  USA  ·  1992', a, GOLD, 36, 'c')
        else:
            draw_text(d, (W / 2, 560 + dy), n1, TITLE(150), WHITE + (int(255 * a),), anchor='c')
            draw_text(d, (W / 2, 720 + dy), n2, TITLE(190), WHITE + (int(255 * a),), anchor='c')
            kicker(d, W / 2, 940 + dy, f'{num}  ·  USA  ·  1992', a, GOLD, 40, 'c')

    # THE DREAM TEAM on the full photo
    a = win(t, 22.62, 24.0, 0.2, 0.15)
    if a:
        draw_text(d, (W / 2, 290), 'THE DREAM TEAM', TITLE(150), WHITE + (int(255 * a),), anchor='c',
                  shadow=(0, 4, (0, 0, 0, int(120 * a))))
        draw_text(d, (W - 60, 1840), 'Photo: Ken Hackman, U.S. Air Force · public domain', SUB(22), (240, 240, 240, int(200 * a)), anchor='r')

    # 8-0
    a = win(t, 24.05, 25.75, 0.15, 0.15)
    if a:
        draw_text(d, (W / 2, 520), '8 – 0', TITLE(260), WHITE + (int(255 * a),), anchor='c')
        k = int(min(8, max(0, (t - 24.1) / 1.3 * 8 + 0.999)))
        for i in range(8):
            x = W / 2 - 4 * 70 + i * 70 + 10
            col = GOLD if i < k else (255, 255, 255)
            al = int((255 if i < k else 70) * a)
            d.rounded_rectangle((x, 860, x + 50, 880), 4, fill=col + (al,))
        kicker(d, W / 2, 920, '8 GAMES  ·  8 WINS', a, OFFW, 38, 'c')
    # +43.8
    a = win(t, 25.75, 29.0, 0.2, 0.2)
    if a:
        v = 43.8 * ease((t - 26.9) / 0.9) if t > 26.9 else 0.0
        draw_text(d, (W / 2, 500), f'+{v:.1f}', TITLE(270), WHITE + (int(255 * a),), anchor='c')
        kicker(d, W / 2, 850, 'AVG. WIN MARGIN', a, GOLD, 44, 'c')
        kicker(d, W / 2, 915, 'POINTS PER GAME', win(t, 26.0, 29.0, 0.3, 0.2), OFFW, 32, 'c')
    # 0 TIMEOUTS
    a = win(t, 29.25, 32.95, 0.2, 0.2)
    if a:
        draw_text(d, (W / 2, 470), '0', TITLE(320), WHITE + (int(255 * a),), anchor='c')
        draw_text(d, (W / 2, 850), 'TIMEOUTS', TITLE(120), WHITE + (int(255 * a),), anchor='c')
        kicker(d, W / 2, 1000, 'HEAD COACH CHUCK DALY', win(t, 29.7, 32.95, 0.3, 0.2), GOLD, 38, 'c')

    # present-day venue label
    a = win(t, 33.15, 34.55, 0.2, 0.2)
    if a: kicker(d, 80, 260, 'BADALONA  ·  TODAY', a, OFFW, 34)

    # scoreboard
    a = win(t, 35.1, 39.35, 0.25, 0.2)
    if a:
        x0, x1 = 170, 910
        kicker(d, W / 2, 470, 'OLYMPIC FINAL  ·  8 AUG 1992', a, GOLD, 36, 'c')
        rows = [('USA', '117', 35.2), ('CROATIA', '85', 35.9)]
        y = 560
        for team, sc, ts in rows:
            ra = win(t, ts, 39.35, 0.25, 0.2)
            d.line((x0, y, x1, y), fill=(255, 255, 255, int(110 * ra)), width=2)
            draw_text(d, (x0, y + 22), team, TITLE(110), WHITE + (int(255 * ra),))
            draw_text(d, (x1, y + 22), sc, TITLE(110), WHITE + (int(255 * ra),), anchor='r')
            y += 170
        d.line((x0, y, x1, y), fill=(255, 255, 255, int(110 * a)), width=2)
        ga = win(t, 38.6, 39.35, 0.18, 0.2)
        if ga:
            draw_text(d, (W / 2, y + 40), 'OLYMPIC GOLD', TITLE(96), GOLD + (int(255 * ga),), anchor='c')

    # 1992 -> 2004 timeline
    a = win(t, 45.7, 50.3, 0.25, 0.2)
    if a:
        p = ease((t - 45.8) / 0.9)
        xa, xb, y = 190, 890, 640
        d.line((xa, y, xa + (xb - xa) * p, y), fill=GOLD + (int(255 * a),), width=4)
        d.ellipse((xa - 12, y - 12, xa + 12, y + 12), fill=OFFW + (int(255 * a),))
        draw_text(d, (xa, y - 140), '1992', TITLE(100), WHITE + (int(255 * a),), anchor='c')
        if p > 0.98:
            d.ellipse((xb - 12, y - 12, xb + 12, y + 12), fill=GOLD + (int(255 * a),))
            draw_text(d, (xb, y - 140), '2004', TITLE(100), WHITE + (int(255 * a),), anchor='c')
        kicker(d, W / 2, y + 40, '12 YEARS LATER', win(t, 45.9, 50.3, 0.3, 0.2), OFFW, 36, 'c')
        b = win(t, 47.0, 50.3, 0.25, 0.2)
        if b:
            kicker(d, W / 2, 790, 'ATHENS 2004  ·  SEMIFINAL', b, GOLD, 38, 'c')
            c = win(t, 47.9, 50.3, 0.25, 0.2)
            draw_text(d, (W / 2, 860), 'ARGENTINA 89 – 81 USA', TITLE(104), WHITE + (int(255 * c),), anchor='c')

    # CTA at the very end (after Marcos' last word, he walks away)
    a = win(t, 57.95, END, 0.3, 0.0)
    if a:
        lg = LOGO.resize((150, int(LOGO.height * 150 / LOGO.width)), Image.LANCZOS)
        la = lg.copy(); la.putalpha(Image.fromarray((np.asarray(lg.split()[3]) * a).astype(np.uint8)))
        ov.alpha_composite(la, (int(W / 2 - 75), 250))
        kicker(d, W / 2, 1300, 'FOLLOW FOR MORE', a, OFFW, 40, 'c')
        draw_text(d, (W / 2, 1350), 'EUROPEAN BASKETBALL', TITLE(92), WHITE + (int(255 * a),), anchor='c',
                  shadow=(0, 3, (0, 0, 0, int(110 * a))))

    al = np.asarray(ov.split()[3]).astype(np.float32) / 255.0
    if al.max() > 0:
        sh = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255.0
        base *= (1 - 0.5 * sh)[..., None]
    draw_subs(ov, t)
    return ov

def composite(base, ov):
    o = np.asarray(ov).astype(np.float32)
    al = o[..., 3:4] / 255.0
    return np.clip(base * (1 - al) + o[..., :3] * al, 0, 255).astype(np.uint8)

def render():
    if STILLS:
        for ts in STILLS:
            shot = [s for s in SHOTS if s[0] <= ts < s[1]][0]
            s2 = (ts, ts + 1 / FPS, shot[2], shot[3] + (ts - shot[0]) if shot[2] != 'PHOTO_TEAM' else 0, shot[4])
            base = next(frames_for(s2)).copy()
            ov = graphics(base, ts)
            Image.fromarray(composite(base, ov)).save(f'{OUT}_{ts:05.2f}.png')
        return
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    fi = 0
    for shot in SHOTS:
        a, b = shot[0], shot[1]
        if b <= T_FROM or a >= T_TO: continue
        for i, fr in enumerate(frames_for(shot)):
            t = a + i / FPS
            if t < T_FROM or t >= T_TO: continue
            base = fr.copy()
            ov = graphics(base, t)
            enc.stdin.write(composite(base, ov).tobytes()); fi += 1
    enc.stdin.close(); enc.wait()
    print('frames', fi)

if __name__ == '__main__':
    render()
