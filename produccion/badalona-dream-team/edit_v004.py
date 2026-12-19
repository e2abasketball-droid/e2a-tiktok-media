# E2A Badalona Dream Team V004 — picture compositor (1080x1920, 30 fps)
# Usage: python3 edit_v002.py OUT.mp4 [--clean] [--from S --to E] [--stills t1,t2,...]
# V002 = V001 structure + 1108 stairs take, sign light on "arena", arena photo card, player photo system,
#        real team photo, reworked stats/final/timeline, Marcos close + navy end hold.
import sys, json, subprocess, math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
MEZ = '/tmp/bdl/mez'; FONTS = '/tmp/bdl/fonts'; IN = '/tmp/bdl/v2/in'; ARCH = '/tmp/bdl/archive'
NAVY = (11, 28, 61); GOLD = (201, 162, 77); DGOLD = (169, 132, 47); WHITE = (255, 255, 255); OFFW = (244, 241, 234)

# ---- timing: V001 master time -> V002 time (short pauses added between the four names) ----
GAPS = [(18.93, 0.25), (20.11, 0.25), (21.12, 0.25), (22.44, 0.30)]
def M(t): return t + sum(d for c, d in GAPS if t >= c)
NARR0 = 9.95                     # raw narration t=0 (V001 placement, before gaps)
MARC0 = M(51.82)                 # Marcos IMG_1124 src t=0  (=52.87)
MARC_END_SRC = 6.85              # he starts looking away at ~6.9 s: cut before
T_OUTRO = MARC0 + MARC_END_SRC   # navy end hold starts
END = round(T_OUTRO + 1.0, 3)
A0, CUT_IN, CUT_OUT = 0.95, 3.668, 3.93   # IMG_1108 left take (see compose_stairs_v2.py)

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

def clamp(x): return min(max(x, 0.0), 1.0)
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def win(t, a, b, fi=0.25, fo=0.2):
    if t < a or t > b: return 0.0
    return min(ease((t - a) / fi) if fi else 1, ease((b - t) / fo) if fo else 1)

# ---------------- shots ----------------
# camera-operator finger at the bottom edge of IMG_1121 (src 0.00-4.37): crop px from the bottom, constant per shot
FIX1 = int(os.environ.get('FIX1', 72)); FIX2 = int(os.environ.get('FIX2', 104))
SHOTS = [
    (0.00, 10.00, '/tmp/bdl/v2/comp/stairs_1108_1113.mp4', 0.00, 'stairs'),
    (10.00, 12.60, f'{MEZ}/IMG_1101.mp4', 0.20, 'roll'),
    (12.60, 17.85, f'{MEZ}/IMG_1129.mp4', 4.00, 'roll'),
    (17.85, M(19.05), f'{MEZ}/IMG_1129.mp4', 16.0, 'roll'),
    (M(19.05), M(20.2), f'{MEZ}/IMG_1120.mp4', 0.80, 'roll'),
    (M(20.2), M(21.2), f'{MEZ}/IMG_1121.mp4', 1.00, 'roll', FIX1),
    (M(21.2), M(24.0), f'{MEZ}/IMG_1131.mp4', 0.50, 'roll'),
    (M(24.0), M(29.0), f'{MEZ}/IMG_1129.mp4', 22.0, 'roll'),
    (M(29.0), M(33.0), f'{MEZ}/IMG_1120.mp4', 1.90, 'roll'),
    (M(33.0), M(34.6), f'{MEZ}/IMG_1130.mp4', 0.60, 'roll'),
    (M(34.6), M(39.4), f'{MEZ}/IMG_1121.mp4', 3.00, 'roll', FIX2),
    (M(39.4), M(42.1), f'{MEZ}/IMG_1100.mp4', 4.00, 'roll'),
    (M(42.1), M(43.8), f'{MEZ}/IMG_1099.mp4', 0.80, 'roll'),
    (M(43.8), M(45.6), f'{MEZ}/IMG_1131.mp4', 2.80, 'roll'),
    (M(45.6), M(50.35), f'{MEZ}/IMG_1132.mp4', 0.50, 'roll'),
    (M(50.35), M(52.7), f'{MEZ}/IMG_1097.mp4', 0.80, 'roll'),
    (M(52.7), T_OUTRO, f'{MEZ}/IMG_1124.mp4', M(52.7) - MARC0, 'marcos'),
    (T_OUTRO, END, f'{MEZ}/IMG_1124.mp4', MARC_END_SRC, 'outro'),
]

# ---------------- photos ----------------
def load(p): return Image.open(p).convert('RGB')
RINGS = load(f'{IN}/rings.jpg')   # owner upload ed2b9a64-image.jpg: Dream Team holding the Olympic rings (554x554)
ARENA = load(f'{IN}/arena_ext_1280.jpg')
PLAYERS = {
    'JORDAN': load(f'{IN}/jordan.png'), 'MAGIC': load(f'{IN}/magic.jpg'),
    'BIRD': load(f'{IN}/bird.webp'), 'BARKLEY': load(f'{IN}/barkley.jpg'),
}
TEAM = load(f'{IN}/team.jpg')
LOGO = Image.open('/home/user/e2a-tiktok-media/template/public/brand/e2a-logo-2026.png').convert('RGBA')

def sharpen(im, amt=80): return im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=amt, threshold=2))
_rs = {}
def rs(img, w, h, key=None):
    k = (id(img), w, h)
    if k not in _rs:
        r = img.resize((w, h), Image.LANCZOS)
        if img.width < w * 0.95: r = sharpen(r, 70)
        _rs[k] = r
    return _rs[k]

def grade(arr, kind):
    a = arr.astype(np.float32) / 255.0
    a = np.clip(a * 1.06 + 0.012, 0, 1)
    a = a + 0.10 * (a - 0.5) * (1 - np.abs(2 * a - 1))
    lum = (a * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(-1, keepdims=True)
    a = lum + (a - lum) * 1.08
    return np.clip(a * 255, 0, 255)

def fix_vf(c):
    if not c: return []
    h = H - c; w = int(round(W * h / H / 2)) * 2
    return ['-vf', f'crop={w}:{h}:{(W - w) // 2}:0,scale={W}:{H}:flags=lanczos']
def frames_for(shot):
    a, b, src, s0, kind = shot[:5]; vf = fix_vf(shot[5] if len(shot) > 5 else 0)
    n = int(round((b - a) * FPS))
    if kind == 'outro':
        p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{s0 - 1 / FPS:.3f}', '-i', src, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        last = grade(np.frombuffer(p, np.uint8).reshape(H, W, 3), 'roll')
        for i in range(n): yield last
        return
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{s0:.3f}', '-i', src, '-frames:v', str(n)] + vf + ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    last = None
    for i in range(n):
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: buf = last
        last = buf
        yield grade(np.frombuffer(buf, np.uint8).reshape(H, W, 3), kind)
    p.stdout.close(); p.wait()

# ---------------- drawing helpers ----------------
def text_w(d, s, f, track=0):
    if not s: return 0
    return d.textlength(s, font=f) + track * (len(s) - 1)

def draw_text(d, xy, s, f, fill, track=0, anchor='l'):
    x, y = xy; tw = text_w(d, s, f, track)
    if anchor == 'c': x -= tw / 2
    elif anchor == 'r': x -= tw
    if track == 0: d.text((x, y), s, font=f, fill=fill); return
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + track

def kicker(d, x, y, s, a, color=GOLD, size=36, anchor='l', track=4):
    if a > 0: draw_text(d, (x, y), s, LABEL(size), color + (int(255 * a),), track=track, anchor=anchor)

def darken(base, region, amount, feather=220):
    if amount <= 0: return
    y0, y1 = region; yy = np.arange(H, dtype=np.float32)
    m = np.clip(np.minimum((yy - y0) / feather, (y1 - yy) / feather), 0, 1); m = m * m * (3 - 2 * m)
    base *= (1 - amount * m)[:, None, None]

def blur_base(base, amount):
    if amount <= 0: return
    b = cv2.GaussianBlur(base, (0, 0), 18)
    base[:] = base * (1 - amount) + b * amount

def paste_photo(ov, img, x0, y0, w, h, a, border=4, shadow=True, mask_h=None):
    """photo with thin off-white border and soft shadow; mask_h = visible fraction of a centred horizontal band"""
    if a <= 0: return
    x0, y0 = int(round(x0)), int(round(y0))
    if shadow:
        sh = Image.new('L', (w + 140, h + 140), 0)
        ImageDraw.Draw(sh).rectangle((70, 88, 70 + w, 88 + h), fill=int(160 * a))
        ov.paste((0, 0, 0, 255), (x0 - 70, y0 - 70), sh.filter(ImageFilter.GaussianBlur(30)))
    im = rs(img, w, h).convert('RGBA')
    fr = Image.new('RGBA', (w + 2 * border, h + 2 * border), OFFW + (int(255 * a),))
    alpha = Image.new('L', (w, h), int(255 * a))
    fa = Image.new('L', (w + 2 * border, h + 2 * border), int(255 * a))
    if mask_h is not None:
        vis = int(h * mask_h / 2)
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rectangle((0, h // 2 - vis, w, h // 2 + vis), fill=int(255 * a)); alpha = m
        m2 = Image.new('L', (w + 2 * border, h + 2 * border), 0)
        ImageDraw.Draw(m2).rectangle((0, h // 2 + border - vis - border, w + 2 * border, h // 2 + border + vis + border), fill=int(255 * a)); fa = m2
    fr.putalpha(fa); ov.alpha_composite(fr, (x0 - border, y0 - border))
    im.putalpha(alpha); ov.alpha_composite(im, (x0, y0))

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
            if hit: out.append((words[i][0], words[i + hit[0] - 1][1], hit[1])); i += hit[0]
            else: out.append(tuple(words[i])); i += 1
        return out
    def add(words, maxc=34):
        words = norm(words); cur = []
        for i, (s0, e0, t) in enumerate(words):
            cur.append((s0, e0, t))
            ln = len(' '.join(x[2] for x in cur))
            rest = []
            for w in words[i + 1:]:
                rest.append(w[2])
                if w[2].endswith(('.', '?')): break
            nxt = words[i + 1] if i + 1 < len(words) else None
            if t.endswith(('.', '?')) or (nxt and nxt[0] - e0 > 0.6) or (nxt and ln + len(nxt[2]) + 1 > maxc and len(rest) > 1) \
               or (t.endswith(',') and ln > 14) or not nxt:
                groups.append(cur); cur = []
    real = json.load(open('/tmp/bdl/words_by_clip.json'))
    A = []
    for w in real['IMG_1108']:
        s0, e0, tx = w[0], w[1], w[2]
        if not (1.5 < s0 < 4.5) or tx == 'game': continue
        f = (lambda s: s - A0) if s0 < CUT_IN else (lambda s: s - CUT_OUT + (CUT_IN - A0))
        A.append((f(s0), f(e0), tx))
    B = [(w[0] - 3.71, w[1] - 3.71, w[2]) for w in real['IMG_1113'] if 7.0 < w[0] < 13.5]
    Mw = [(w[0] + MARC0, w[1] + MARC0, w[2]) for w in real['IMG_1124'] if 1.0 < w[0] < 5.8]
    narr = [(M(a + NARR0), M(b + NARR0), t) for a, b, t in json.load(open('/tmp/bdl/voice/narr_words.json'))]
    for part in (A, B, narr, Mw): add(part)
    merged = []
    for g in groups:
        if merged and len(g) <= 2 and not merged[-1][-1][2].endswith(('.', '?')) and len(' '.join(x[2] for x in merged[-1] + g)) <= 48:
            merged[-1] = merged[-1] + g
        else: merged.append(g)
    out = []
    for g in merged:
        txt = ' '.join(x[2] for x in g)
        txt = txt.replace('dream team', 'Dream Team').replace('Dream team', 'Dream Team').replace('dream Team', 'Dream Team')
        out.append([g[0][0] - 0.06, g[-1][1] + 0.12, txt])
    for i in range(len(out) - 1):
        out[i][1] = min(out[i][1], out[i + 1][0] - 0.02)
        if out[i + 1][0] - out[i][1] < 0.25: out[i][1] = out[i + 1][0] - 0.02
    return out

SUBS = sub_groups()
SUB_Y = 1445

def draw_subs(ov, t):
    if CLEAN: return
    for a, b, txt in SUBS:
        if not (a <= t <= b): continue
        al = min(1, (t - a) / 0.08, (b - t) / 0.08)
        f = SUB(66); d = ImageDraw.Draw(ov)
        words = txt.split(); lines = [txt]
        if text_w(d, txt, f) > 860:
            best = None
            for k in range(1, len(words)):
                l1, l2 = ' '.join(words[:k]), ' '.join(words[k:])
                m = max(text_w(d, l1, f), text_w(d, l2, f))
                if best is None or m < best[0]: best = (m, [l1, l2])
            lines = best[1]
        y = SUB_Y - (len(lines) - 1) * 40
        for ln in lines:
            lay = Image.new('RGBA', (W, 130), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            draw_text(ld, (W / 2, 24), ln, f, (0, 0, 0, int(120 * al)), anchor='c')
            wide = lay.filter(ImageFilter.GaussianBlur(14))           # discreet local shade for light concrete
            tight = lay.filter(ImageFilter.GaussianBlur(4))
            ov.alpha_composite(wide, (0, int(y) - 20)); ov.alpha_composite(tight, (0, int(y) - 20))
            ov.alpha_composite(tight, (0, int(y) - 20))
            d = ImageDraw.Draw(ov)
            draw_text(d, (W / 2, y), ln, f, OFFW + (int(255 * al),), anchor='c')
            y += 80

# ---------------- 1) sign light + arena card ----------------
SIGN = np.float32([[493, 170], [841, 102], [844, 243], [497, 305]])
T_ARENA = 3.97          # stressed syllable of "arena" (B's word 3.88-4.16 in the edit)
CARD_R = np.float32([[240, 330], [880, 330], [880, 757], [240, 757]])   # 640x427, clear of both faces
_sign_mask = None
def sign_masks(base):
    global _sign_mask
    if _sign_mask is None:
        quad = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(quad, SIGN.astype(np.int32), 1)
        inner = cv2.erode(quad, np.ones((9, 9), np.uint8))
        lum = base.mean(-1)
        letters = ((lum > 120) & (inner > 0)).astype(np.float32)
        letters = cv2.GaussianBlur(letters, (0, 0), 0.8)
        _sign_mask = (quad.astype(np.float32), letters)
    return _sign_mask

def perimeter_pts(q, p):
    """points along the sign perimeter (TL->TR->BR->BL->TL) up to fraction p"""
    segs = [(q[i], q[(i + 1) % 4]) for i in range(4)]
    L = [np.linalg.norm(b - a) for a, b in segs]; tot = sum(L); need = p * tot; pts = [tuple(q[0])]
    for (a, b), l in zip(segs, L):
        if need <= 0: break
        f = min(1, need / l); pts.append(tuple(a + (b - a) * f)); need -= l
    return pts

def sign_fx(base, ov, t):
    if not (3.70 <= t <= 4.95): return
    quad, letters = sign_masks(base)
    ant = clamp((t - 3.78) / 0.17)                              # anticipation 3.78-3.95
    rev = ease((t - T_ARENA) / 0.22) * (1 - ease((t - 4.55) / 0.25))   # reveal, hold, exit
    pulse = math.exp(-((t - (T_ARENA + 0.08)) / 0.075) ** 2)  # 4-6 frame luminance peak
    # local contrast on the panel during anticipation
    if ant > 0:
        q3 = quad[..., None]; mean = 45.0
        base[:] = base * (1 - q3) + np.clip(mean + (base - mean) * (1 + 0.25 * ant * (1 - ease((t - 4.6) / 0.3)))
                                            , 0, 255) * q3
    # letters light up (warm white), tiny bloom kept inside a small area around the panel
    lv = 0.55 * rev + 0.45 * pulse
    if lv > 0:
        L3 = letters[..., None]
        warm = np.array([255, 246, 226], np.float32)
        base[:] = base * (1 - L3 * lv * 0.85) + warm * (L3 * lv * 0.85)
        glow = cv2.GaussianBlur(letters, (0, 0), 7) * quad
        glow2 = cv2.GaussianBlur(quad, (0, 0), 10) * (1 - quad)   # very small fall-off outside the panel
        base[:] = np.clip(base + (glow[..., None] * 90 * lv + glow2[..., None] * 22 * rev) * np.array([1.0, 0.86, 0.58], np.float32), 0, 255)
    d = ImageDraw.Draw(ov)
    # thin gold border following the perspective: traced during the anticipation, full on the reveal
    ba = (ant if t < T_ARENA else 1.0) * (1 - ease((t - 4.55) / 0.25))
    if ba > 0:
        pts = perimeter_pts(SIGN, ant if t < T_ARENA else 1.0)
        d.line([(x, y) for x, y in pts], fill=GOLD + (int(235 * min(1, ba * 1.4)),), width=3, joint='curve')
    # sweep line crossing the panel (perspective-correct, left to right)
    sp = (t - T_ARENA) / 0.30
    if 0 <= sp <= 1:
        top = SIGN[0] + (SIGN[1] - SIGN[0]) * sp; bot = SIGN[3] + (SIGN[2] - SIGN[3]) * sp
        lay = Image.new('RGBA', (W, 420), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.line((tuple(top), tuple(bot)), fill=(255, 236, 190, int(200 * math.sin(math.pi * sp))), width=5)
        lay = lay.filter(ImageFilter.GaussianBlur(2.2)); ov.alpha_composite(lay, (0, 0))

def arena_card(base, ov, t):
    t_in, t_hold, t_back, t_end = 4.32, 4.62, 5.95, 6.28
    if not (t_in <= t <= t_end): return
    if t < t_hold: p = ease_io((t - t_in) / (t_hold - t_in))
    elif t > t_back: p = 1 - ease_io((t - t_back) / (t_end - t_back))
    else: p = 1.0
    q = SIGN * (1 - p) + CARD_R * p
    a = clamp(p * 3)
    src = np.asarray(ARENA).astype(np.float32)
    sh, sw = src.shape[:2]
    Mx = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]]), q.astype(np.float32))
    warped = cv2.warpPerspective(src, Mx, (W, H), flags=cv2.INTER_LINEAR)
    m = cv2.warpPerspective(np.ones((sh, sw), np.float32), Mx, (W, H), flags=cv2.INTER_LINEAR)
    # shadow + thin off-white frame
    sm = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)), (0, 0), 22)
    base *= (1 - 0.38 * a * np.roll(sm, 18, axis=0))[..., None]
    fr = cv2.dilate(m, np.ones((3, 3), np.uint8)) * 0.55
    base[:] = base * (1 - (fr * a)[..., None]) + np.array(OFFW, np.float32) * (fr * a)[..., None]
    base[:] = base * (1 - (m * a)[..., None]) + warped * (m * a)[..., None]

# ---------------- 2) 1992 ----------------
def year_1992(base, ov, t):
    a = win(t, 10.55, 12.55, 0.2, 0.25)
    if not a: return
    darken(base, (300, 920), 0.38 * a)
    d = ImageDraw.Draw(ov)
    line_p = ease((t - 10.55) / 0.35)
    y0 = 760                                      # baseline the digits rise from
    d.line((W / 2 - 330 * line_p, y0, W / 2 + 330 * line_p, y0), fill=GOLD + (int(255 * a),), width=4)
    f = TITLE(310); s = '1992'
    total = text_w(d, s, f); x = W / 2 - total / 2
    bb = f.getbbox('1992'); gtop, gbot = bb[1], bb[3]
    CH = gbot - gtop + 16                                  # canvas ends at the gold line: digits rise out of it
    for i, ch in enumerate(s):
        cw = d.textlength(ch, font=f)
        r = ease((t - 10.95 - i * 0.07) / 0.30)
        if r > 0:
            off = int((1 - r) * CH)
            lay = Image.new('RGBA', (int(cw) + 20, CH), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.text((7, off - gtop + 6 + 2), ch, font=f, fill=DGOLD + (int(255 * a),))   # depth layer
            g = ease((t - 11.62 - i * 0.04) / 0.30); col = tuple(int(255 * (1 - g) + c * g) for c in GOLD)
            ld.text((0, off - gtop + 2), ch, font=f, fill=col + (int(255 * a),))
            ov.alpha_composite(lay, (int(x), y0 - CH - 6))
        x += cw
    # hide what pokes below the gold line (digits rise out of it)

# ---------------- V003 archive card system ----------------
# One card language for every archive photo: clean photo, 2 px warm hairline, soft directional shadow
# (light comes from the upper left in the Badalona footage), no captions, no credits under the images.
_shadow = {}
def card_layer(img, x0, y0, w, h, a, line=(244, 241, 234), line_a=0.55):
    """full-frame RGBA layer with one archive card"""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if a <= 0: return lay
    x0, y0 = int(round(x0)), int(round(y0))
    k = (w, h)
    if k not in _shadow:
        sh = Image.new('L', (w + 160, h + 160), 0)
        ImageDraw.Draw(sh).rectangle((80, 80, 80 + w, 80 + h), fill=255)
        _shadow[k] = sh.filter(ImageFilter.GaussianBlur(26))
    sh = _shadow[k].point(lambda v: int(v * 0.42 * a))
    lay.paste((0, 0, 0, 255), (x0 - 80 + 10, y0 - 80 + 16), sh)
    im = rs(img, w, h).convert('RGBA'); im.putalpha(int(255 * a))
    lay.alpha_composite(im, (x0, y0))
    ImageDraw.Draw(lay).rectangle((x0 - 1, y0 - 1, x0 + w, y0 + h), outline=line + (int(255 * line_a * a),), width=2)
    return lay

def clip_alpha(lay, mask):
    """multiply the layer alpha by a float mask (H, W) in 0..1"""
    al = np.asarray(lay.split()[3]).astype(np.float32) * mask
    lay.putalpha(Image.fromarray(al.astype(np.uint8)))
    return lay

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def edge_mask(kind, p, soft=2.0):
    """reveal masks driven by one moving edge (p 0..1)
    'diag' : edge parallel to the roof line of IMG_1129 (slope 0.29), moving down
    'left' : vertical edge entering from the right, moving left (new image on the right side)
    'up'   : horizontal edge rising from the bottom (Bird: upward shot trajectory)"""
    if kind == 'diag':
        e = -260 + (H + 520) * p; d = e + 0.29 * (XX - W / 2) - YY
    elif kind == 'left':
        e = W * (1 - p); d = XX - e
    elif kind == 'up':
        e = H * (1 - p); d = YY - e
    else:
        return np.ones((H, W), np.float32)
    return np.clip(d / soft + 0.5, 0, 1)

def edge_line(ov, kind, p, a, box):
    """thin gold leading edge, only inside the card box (x0, y0, x1, y1)"""
    if a <= 0 or p <= 0.01 or p >= 0.99: return
    x0, y0, x1, y1 = [int(round(v)) for v in box]; d = ImageDraw.Draw(ov)
    col = GOLD + (int(230 * a * math.sin(math.pi * p) ** 0.5),)
    if kind == 'left':
        x = W * (1 - p)
        if x0 <= x <= x1: d.line((x, y0 - 18, x, y1 + 18), fill=col, width=3)
    elif kind == 'up':
        y = H * (1 - p)
        if y0 <= y <= y1: d.line((x0 - 18, y, x1 + 18, y), fill=col, width=3)
    elif kind == 'diag':
        e = -260 + (H + 520) * p
        ya = e + 0.29 * (x0 - W / 2); yb = e + 0.29 * (x1 - W / 2)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).line((x0, ya, x1, yb), fill=col, width=3)
        m = np.zeros((H, W), np.float32); m[max(0, y0):min(H, y1), max(0, x0):min(W, x1)] = 1
        ov.alpha_composite(clip_alpha(lay, m))

# ---------------- 3) first archive photo: the Dream Team holding the Olympic rings ----------------
T_RINGS = 12.70                 # "For the first time ever" (12.67)
T_JORDAN = 17.70                # V004: swap completes before the 'Michael Jordan' subtitle (17.92)
RW = 940; RX = (W - RW) // 2; RY = 430
def rings(base, ov, t):
    if not (T_RINGS - 0.3 <= t <= T_JORDAN + 0.32): return
    a = 1.0
    bg = win(t, T_RINGS - 0.1, T_JORDAN + 0.3, 0.3, 0.25)
    darken(base, (360, 1440), 0.34 * bg)
    d = ImageDraw.Draw(ov)
    # separate editorial title, kept from V002 (not a caption: it sits above, apart from the photo)
    kicker(d, W / 2, 330, 'FIRST OLYMPICS WITH NBA PLAYERS', win(t, 13.25, T_JORDAN - 0.05, 0.25, 0.15), OFFW, 34, 'c', 4)
    p_in = ease_io((t - T_RINGS) / 0.36)                       # 11-frame architectural reveal (roof-line angle)
    if p_in <= 0: return
    drift = -(t - T_RINGS) * 4.0                               # slow parallax of the card only
    lay = card_layer(RINGS, RX + drift, RY, RW, RW, a)
    m = edge_mask('diag', p_in, 3.0)
    p_out = ease_io((t - T_JORDAN) / 0.18)
    if p_out > 0: m = m * (1 - edge_mask('left', p_out, 2.0))
    ov.alpha_composite(clip_alpha(lay, m))
    edge_line(ov, 'diag', p_in, 1.0, (RX + drift, RY, RX + drift + RW, RY + RW))

# ---------------- 4) legends: one motion sequence ----------------
LEG = [  # (t_in, t_out, key, number, entry)
    (T_JORDAN, 19.20, 'JORDAN', '9', 'left'),        # lateral mask swap from the rings photo
    (19.20, 20.50, 'MAGIC', '15', 'cut'),    # precise cut on the name
    (20.50, M(21.12) + 0.02, 'BIRD', '7', 'up'),       # rising edge, follows the shot's upward path
    (M(21.12) + 0.02, M(22.44) + 0.02, 'BARKLEY', '14', 'beat'), # solid entry on the beat
]
T_TEAM = M(22.44) + 0.04          # "The Dream Team" ('The' 23.64 in the edit)
T_TEAM_END = M(23.98) - 0.06
def legend_geom(key):
    img = PLAYERS[key]
    if img.height > img.width:  # vertical (Bird): full image, Badalona margins breathe left/right
        h = 860; w = int(img.width * h / img.height); y0 = 330
    else:
        w = 940; h = int(img.height * w / img.width); y0 = 820 - h // 2
    return img, w, h, (W - w) // 2, y0

def legends(base, ov, t):
    first, last = LEG[0][0], T_TEAM + 0.2
    if not (first - 0.05 <= t <= last): return
    bg = win(t, first - 0.3, T_TEAM_END, 0.3, 0.25)
    blur_base(base, 0.22 * bg)
    darken(base, (200, 1420), 0.36 * bg)
    for i, (t0, t1, key, num, entry) in enumerate(LEG):
        nxt = LEG[i + 1] if i + 1 < len(LEG) else None
        end = (nxt[0] + 0.30) if nxt else T_TEAM + 0.16
        if not (t0 - 0.01 <= t <= end): continue
        img, w, h, x0, y0 = legend_geom(key)
        drift = (t - t0) * 7.0                              # 2-3 % lateral parallax over the hold
        sc = 1.0
        if entry == 'beat': sc = 1.0 + 0.03 * (1 - ease((t - t0) / 0.2))   # 6-frame settle, card only
        ww, hh = int(w * sc), int(h * sc)
        xx, yy = x0 - (ww - w) / 2 - drift, y0 - (hh - h) / 2
        # faint dorsal number in the free space above the card (one per player, never competing)
        da = win(t, t0 + 0.05, t1 + 0.05, 0.2, 0.12)
        if da > 0:
            tx = Image.new('RGBA', (W, 560), (0, 0, 0, 0))
            draw_text(ImageDraw.Draw(tx), (W - 70 + drift * 0.6, -40), num, TITLE(470), GOLD + (int(30 * da),), anchor='r')
            ov.alpha_composite(tx, (0, 120))
        lay = card_layer(img, xx, yy, ww, hh, 1.0)
        m = np.ones((H, W), np.float32)
        if entry in ('left', 'up'):
            p = ease_io((t - t0) / 0.18); m = edge_mask(entry, p, 2.0)
        elif entry == 'cut':
            m = m * (t >= t0)
        else:
            m = m * clamp((t - t0) / 0.07)
        if nxt:                                               # the next card's mask removes this one
            nt0, nent = nxt[0], nxt[4]
            if t >= nt0:
                if nent in ('left', 'up'): m = m * (1 - edge_mask(nent, ease_io((t - nt0) / 0.18), 2.0))
                else: m = m * 0
        else:                                                 # Barkley -> team: quick fade under the growing team frame
            m = m * (1 - clamp((t - T_TEAM) / 0.14))
        ov.alpha_composite(clip_alpha(lay, m))
        if entry in ('left', 'up'):
            edge_line(ov, entry, ease_io((t - t0) / 0.18), 1.0, (xx, yy, xx + ww, yy + hh))

# ---------------- the Dream Team: whole photo from the first frame, frame grows; then collapses to a line ----------------
TW = 760; TH = int(TEAM.height * TW / TEAM.width); TCX, TCY = W / 2, 300 + TH / 2
T_COLLAPSE = T_TEAM_END - 0.10
T8 = M(23.98)        # "Eight games" (word 25.14)
MARKS_Y = 905
def team(base, ov, t):
    if not (T_TEAM - 0.02 <= t <= T8 + 0.12): return
    d = ImageDraw.Draw(ov)
    g = ease_io((t - T_TEAM) / 0.30)
    s = 0.80 + 0.20 * g                                       # whole photo always visible: no head is ever cut
    if t < T_COLLAPSE:
        w, h = int(TW * s), int(TH * s)
        lay = card_layer(TEAM, TCX - w / 2, TCY - h / 2, w, h, clamp((t - T_TEAM) / 0.06))
        ov.alpha_composite(lay)
    else:                                                     # photo leaves first, its frame becomes the 8-0 line
        c = ease_io((t - T_COLLAPSE) / (T8 + 0.10 - T_COLLAPSE))
        pa = 1 - clamp((t - T_COLLAPSE) / 0.08)
        if pa > 0: ov.alpha_composite(card_layer(TEAM, TCX - TW / 2, TCY - TH / 2, TW, TH, pa))
        x0 = TCX - TW / 2 + (240 - (TCX - TW / 2)) * c; x1 = TCX + TW / 2 + (840 - (TCX + TW / 2)) * c
        y0 = TCY - TH / 2 + (MARKS_Y - 2 - (TCY - TH / 2)) * c; y1 = TCY + TH / 2 + (MARKS_Y + 2 - (TCY + TH / 2)) * c
        d.rectangle((x0, y0, x1, y1), outline=GOLD + (int(255 * min(1, c * 3)),), width=3)
    ta = ease((t - T_TEAM - 0.14) / 0.22) * (1 - ease((t - T_COLLAPSE) / 0.12))
    if ta > 0:
        draw_text(d, (W / 2, 150 + (1 - ta) * 18), 'THE DREAM TEAM', TITLE(124), WHITE + (int(255 * ta),), anchor='c')

# ---------------- 5) stats ----------------
T_AVG = M(25.68)     # "An average winning margin" (26.73)
T_438 = M(27.10)     # "forty-three" (28.24)
T_DALY = M(29.14)    # "And coach Chuck Daly" (30.20)
T_WINS = 26.12       # "wins"
T_TOUT = 33.36       # "timeout" (33.40)
def local_shade(base, box, amount, feather=160):
    """soft local shade behind data only (not a uniform dark band)"""
    if amount <= 0: return
    x0, y0, x1, y1 = box
    mx = np.clip(np.minimum((XX[0] - x0) / feather, (x1 - XX[0]) / feather), 0, 1)
    my = np.clip(np.minimum((YY[:, 0] - y0) / feather, (y1 - YY[:, 0]) / feather), 0, 1)
    m = np.outer(my * my * (3 - 2 * my), mx * mx * (3 - 2 * mx))
    base *= (1 - amount * m)[..., None]

def stats(base, ov, t):
    d = ImageDraw.Draw(ov)
    # 8-0: the score reads first, then the 8 marks fire on 16ths along the team frame's line; last one on "wins"
    a = win(t, T8 + 0.04, T_AVG - 0.08, 0.13, 0.15)
    if a:
        local_shade(base, (60, 330, 1020, 1040), 0.46 * a)
        draw_text(d, (W / 2, 520), '8 – 0', TITLE(290), WHITE + (int(255 * a),), anchor='c')
        step = (T_WINS - 25.14) / 7
        x_start = W / 2 - (8 * 74 - 22) / 2
        for i in range(8):
            x = x_start + i * 74
            on = clamp((t - (25.14 + i * step)) / 0.06)
            pulse = math.exp(-((t - (25.14 + i * step) - 0.05) / 0.06) ** 2)
            d.rounded_rectangle((x, MARKS_Y - 11 - 3 * pulse, x + 52, MARKS_Y + 11 + 3 * pulse), 4,
                                fill=GOLD + (int(255 * a * on),), outline=(255, 255, 255, int(90 * a * (1 - on))), width=2)
        kicker(d, W / 2, 955, '8 GAMES  ·  8 WINS', a * clamp((t - T_WINS + 0.1) / 0.2), OFFW, 36, 'c', 5)
    # +43.8: precise gold fill, counter done in ~0.4 s, then held well before the end of the sentence
    a = win(t, T_AVG - 0.08, T_DALY - 0.12, 0.18, 0.18)
    if a:
        local_shade(base, (40, 400, 1040, 1060), 0.46 * a)
        x0, x1, y = 120, 960, 905
        kicker(d, x0, 500, 'AVG. WIN MARGIN', a, GOLD, 44, track=5)
        p = ease((t - (T_438 - 0.02)) / 0.40)
        d.rectangle((x0, y - 7, x1, y + 7), fill=(255, 255, 255, int(46 * a)))
        if p > 0: d.rectangle((x0, y - 7, x0 + (x1 - x0) * (43.8 / 50.0) * p, y + 7), fill=GOLD + (int(255 * a),))
        for val in (0, 25, 50):
            xx = x0 + (x1 - x0) * val / 50
            d.line((xx, y + 16, xx, y + 28), fill=(255, 255, 255, int(150 * a)), width=2)
            draw_text(d, (xx, y + 34), str(val), SUB(26), (235, 235, 235, int(170 * a)), anchor='c')
        if p > 0: draw_text(d, (x0 - 8, 560), f'+{43.8 * p:.1f}', TITLE(260), WHITE + (int(255 * a * clamp(p * 4)),))
        kicker(d, x1, 975, 'POINTS  ·  8 GAMES', a * clamp((t - T_438 - 0.5) / 0.25), OFFW, 30, 'r', 4)
    # 0 TIMEOUTS: a solid 0 from the first frame, a thin clock ring runs down; the ring closes on "timeout"
    a = win(t, T_DALY - 0.12, M(33.0) - 0.05, 0.16, 0.2)
    if a:
        local_shade(base, (100, 330, 980, 1140), 0.46 * a)
        cx, cy, r = W / 2, 640, 235
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, int(60 * a)), width=4)
        run = clamp((t - (T_DALY + 0.1)) / (T_TOUT - T_DALY - 0.1))
        if run < 1:
            d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * (1 - run), fill=GOLD + (int(230 * a),), width=6)
        else:
            k = math.exp(-((t - T_TOUT - 0.08) / 0.12) ** 2)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD + (int(255 * a * (0.35 + 0.65 * k)),), width=6)
        draw_text(d, (cx, cy - 205), '0', TITLE(330), WHITE + (int(255 * a),), anchor='c')
        draw_text(d, (W / 2, 905), 'TIMEOUTS', TITLE(118), WHITE + (int(255 * a),), anchor='c')
        kicker(d, W / 2, 1045, 'HEAD COACH  ·  CHUCK DALY', win(t, 30.85, M(33.0), 0.25, 0.2), GOLD, 36, 'c', 4)

# ---------------- 6) the final: original E2A scoreboard placed in the gate shot ----------------
T_BEAT = 35.30; T_CRO = 35.64; T_117 = 36.36; T_85 = 37.80; T_GOLD = 39.70; T_FIN_END = M(39.35)
def final(base, ov, t):
    d = ImageDraw.Draw(ov)
    a = win(t, M(33.15), M(34.55), 0.2, 0.2)
    if a: kicker(d, 80, 260, 'BADALONA  ·  TODAY', a, OFFW, 34, track=4)
    a = win(t, 35.62, T_FIN_END, 0.22, 0.22)
    if not a: return
    local_shade(base, (40, 470, 1040, 1110), 0.42 * a)
    yT, yB = 610, 960
    sweep = ease((t - 35.62) / 0.35)
    d.line((W / 2 - 440 * sweep, yT, W / 2 + 440 * sweep, yT), fill=(255, 255, 255, int(200 * a)), width=3)
    d.line((W / 2 - 440 * sweep, yB, W / 2 + 440 * sweep, yB), fill=(255, 255, 255, int(200 * a)), width=3)
    kicker(d, W / 2, 545, 'GOLD MEDAL GAME  ·  1992', a, OFFW, 34, 'c', 5)
    kicker(d, 110, 650, 'USA', a * ease((t - 35.70) / 0.15), WHITE, 60, track=6)
    kicker(d, W - 110, 650, 'CROATIA', a * ease((t - T_CRO) / 0.15), WHITE, 60, 'r', 6)
    s1 = a * ease((t - (T_117 - 0.03)) / 0.12); s2 = a * ease((t - (T_85 - 0.03)) / 0.12)
    g = ease((t - T_GOLD) / 0.30)
    col1 = tuple(int(255 * (1 - g) + c * g) for c in GOLD)
    if s1 > 0: draw_text(d, (W / 2 - 52, 715 + (1 - s1) * 14), '117', TITLE(200), col1 + (int(255 * s1),), anchor='r')
    if s2 > 0:
        draw_text(d, (W / 2, 735 + (1 - s2) * 14), '–', TITLE(150), (255, 255, 255, int(220 * s2)), anchor='c')
        draw_text(d, (W / 2 + 52, 715 + (1 - s2) * 14), '85', TITLE(200), WHITE + (int(255 * s2),), anchor='l')
    if g > 0:                                             # gold baseline grows from the centre on "Olympic gold"
        d.line((W / 2 - 440 * g, yB, W / 2 + 440 * g, yB), fill=GOLD + (int(255 * a),), width=5)
        kicker(d, W / 2, yB + 26, 'OLYMPIC GOLD', a * g, GOLD, 40, 'c', 6)

# ---------------- 7) 1992 -> 2004 on the skyline shot ----------------
def timeline(base, ov, t):
    a = win(t, M(45.7), M(50.3), 0.22, 0.22)
    if not a: return
    local_shade(base, (0, 380, 1080, 1100), 0.30 * a, 260)
    d = ImageDraw.Draw(ov)
    p = ease_io((t - M(45.8)) / 1.1)
    xa, xb, y = 160, 920, 640
    d.line((xa, y, xb, y), fill=(255, 255, 255, int(60 * a)), width=2)
    d.line((xa, y, xa + (xb - xa) * p, y), fill=(255, 255, 255, int(235 * a)), width=4)
    for k, yr in enumerate([1996, 2000]):
        xx = xa + (xb - xa) * (k + 1) / 3
        if p * 3 >= k + 1:
            d.ellipse((xx - 5, y - 5, xx + 5, y + 5), fill=(255, 255, 255, int(200 * a)))
            draw_text(d, (xx, y + 18), str(yr), SUB(28), (235, 235, 235, int(170 * a)), anchor='c')
    d.ellipse((xa - 11, y - 11, xa + 11, y + 11), fill=OFFW + (int(255 * a),))
    draw_text(d, (xa, y - 124), '1992', TITLE(92), WHITE + (int(255 * a),), anchor='c')
    hx = xa + (xb - xa) * p
    if p < 0.999:
        if p > 0.08: draw_text(d, (hx, y - 124), str(int(1992 + 12 * p)), TITLE(92), (255, 255, 255, int(110 * a)), anchor='c')
    else:
        k = ease((t - (M(45.8) + 1.1)) / 0.2)
        d.ellipse((xb - 13, y - 13, xb + 13, y + 13), fill=GOLD + (int(255 * a),))
        draw_text(d, (xb - 10, y - 150 - 10 * k), '2004', TITLE(int(92 + 30 * k)), GOLD + (int(255 * a),), anchor='c')
    kicker(d, W / 2, y + 74, '12 YEARS LATER', win(t, M(45.95), M(50.3), 0.3, 0.2), OFFW, 34, 'c', 5)
    b = win(t, M(47.0), M(50.3), 0.25, 0.2)
    if b:
        kicker(d, W / 2, 810, 'ATHENS 2004  ·  SEMIFINAL', b, OFFW, 36, 'c', 5)
        c = win(t, M(47.9), M(50.3), 0.18, 0.2)
        draw_text(d, (W / 2, 866 + (1 - c) * 14), 'ARGENTINA 89 – 81 USA', TITLE(108), WHITE + (int(255 * c),), anchor='c')

# ---------------- 8) close: gold accent + navy veil rising from the ground line, CTA ~1 s ----------------
T_LASTWORD = MARC0 + 5.68
T_CTA = T_OUTRO + 0.10
def outro(base, ov, t):
    d = ImageDraw.Draw(ov)
    if t >= T_OUTRO:
        v = ease_io((t - T_OUTRO) / 0.32)
        edge = H - (H + 200) * v                                  # veil rises from the bottom
        m = np.clip((YY[:, 0] - edge) / 200, 0, 1) * 0.80
        base[:] = base * (1 - m)[:, None, None] + np.array(NAVY, np.float32) * m[:, None, None]
    a = win(t, T_CTA, END + 1, 0.22, 0)
    if not a: return
    lw = int(220 * ease((t - T_CTA) / 0.35))
    d.line((W / 2 - lw, 1545, W / 2 + lw, 1545), fill=GOLD + (int(255 * a),), width=3)
    lg = LOGO.resize((170, int(LOGO.height * 170 / LOGO.width)), Image.LANCZOS)
    la = lg.copy(); la.putalpha(Image.fromarray((np.asarray(lg.split()[3]) * a).astype(np.uint8)))
    ov.alpha_composite(la, (int(W / 2 - 85), 1330))
    kicker(d, W / 2, 1575, 'FOLLOW FOR MORE', a, OFFW, 40, 'c', 5)
    draw_text(d, (W / 2, 1625), 'EUROPEAN BASKETBALL', TITLE(92), WHITE + (int(255 * a),), anchor='c')

# ================= V004 overrides (defined after the V003 blocks, so these win) =================
DALY = Image.open('/tmp/bdl/v4/in/daly_head.png').convert('RGBA')      # head cut from the owner's photo (daly_cutout.py)
MEDAL = load('/tmp/bdl/v4/in/medal.jpg')                                  # owner photo: Barcelona 1992 Olympic medal, held in a hand
MEDAL_C = (535, 640); MEDAL_R = 330                                       # medal centre in the photo; circular window incl. fingertips
DALY_LAYOUT = os.environ.get('DALY_LAYOUT', 'B')

# ---- 1992: the whole year rises at once (never a partial number), then a short light sweep turns it gold ----
def year_1992(base, ov, t):
    a = win(t, 10.55, 12.55, 0.2, 0.25)
    if not a: return
    darken(base, (300, 920), 0.34 * a)
    d = ImageDraw.Draw(ov)
    y0 = 760
    line_p = ease((t - 10.55) / 0.30)
    d.line((W / 2 - 330 * line_p, y0, W / 2 + 330 * line_p, y0), fill=GOLD + (int(255 * a),), width=4)
    f = TITLE(310); s = '1992'
    bb = f.getbbox(s); gtop, gbot = bb[1], bb[3]; CH = gbot - gtop + 16
    total = text_w(d, s, f)
    r = ease((t - 10.95) / 0.27)                                 # 8 frames, all digits together
    if r <= 0: return
    g = ease_io((t - 11.55) / 0.30)                              # white -> gold
    col = tuple(int(255 * (1 - g) + c * g) for c in GOLD)
    off = int((1 - r) * CH)
    lay = Image.new('RGBA', (int(total) + 30, CH), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.text((8, off - gtop + 8), s, font=f, fill=DGOLD + (int(255 * a),))
    ld.text((0, off - gtop + 2), s, font=f, fill=col + (int(255 * a),))
    sp = (t - 11.50) / 0.40                                      # one diagonal light sweep across the digits
    if 0 <= sp <= 1:
        al = np.asarray(lay.split()[3]).astype(np.float32)
        xx = np.arange(lay.width)[None, :] + 0.35 * np.arange(lay.height)[:, None]
        band = np.exp(-((xx - (-80 + (lay.width + 160) * sp)) / 26) ** 2) * math.sin(math.pi * sp)
        hl = Image.new('RGBA', lay.size, (255, 246, 220, 0)); hl.putalpha(Image.fromarray((al * band * 0.75).astype(np.uint8)))
        lay.alpha_composite(hl)
    ov.alpha_composite(lay, (int(W / 2 - total / 2), y0 - CH - 6))

# ---- 8-0 and +43.8: final values from the first frame; only marks / bar animate ----
def stats(base, ov, t):
    d = ImageDraw.Draw(ov)
    a = win(t, T8 + 0.04, T_AVG - 0.08, 0.13, 0.15)
    if a:
        local_shade(base, (60, 330, 1020, 1040), 0.46 * a)
        draw_text(d, (W / 2, 520), '8 – 0', TITLE(290), WHITE + (int(255 * a),), anchor='c')
        x_start = W / 2 - (8 * 74 - 22) / 2
        for i in range(8):                                       # short sweep on "Eight wins", last mark on "wins"
            x = x_start + i * 74
            on = clamp((t - (25.88 + i * 0.042)) / 0.05)
            d.rounded_rectangle((x, MARKS_Y - 11, x + 52, MARKS_Y + 11), 4,
                                fill=GOLD + (int(255 * a * on),), outline=(255, 255, 255, int(90 * a * (1 - on))), width=2)
        kicker(d, W / 2, 955, 'UNBEATEN  ·  8 GAMES', a * clamp((t - 26.18) / 0.2), OFFW, 36, 'c', 5)
    a = win(t, T_AVG - 0.08, T_DALY - 0.10, 0.18, 0.10)
    if a:
        local_shade(base, (40, 400, 1040, 1060), 0.46 * a)
        x0, x1, y = 120, 960, 905
        kicker(d, x0, 500, 'AVG. WIN MARGIN', a, GOLD, 44, track=5)
        draw_text(d, (x0 - 8, 560), '+43.8', TITLE(260), WHITE + (int(255 * a),))     # true value, no counter
        p = ease_io((t - (T_AVG + 0.25)) / 1.25)                 # bar lands on "forty-three point eight"
        shrink = ease_io((t - (T_DALY - 0.42)) / 0.30)           # exit: bar folds into the centre (-> clock ring)
        cx = W / 2
        L = x0 + (cx - x0) * shrink; Rr = x1 - (x1 - cx) * shrink
        d.rectangle((L, y - 7, Rr, y + 7), fill=(255, 255, 255, int(46 * a)))
        fe = x0 + (x1 - x0) * (43.8 / 50.0) * p
        if p > 0: d.rectangle((max(L, x0), y - 7, min(Rr, fe), y + 7), fill=GOLD + (int(255 * a),))
        ta = a * (1 - shrink)
        for val in (0, 25, 50):
            xx = x0 + (x1 - x0) * val / 50
            d.line((xx, y + 16, xx, y + 28), fill=(255, 255, 255, int(150 * ta)), width=2)
            draw_text(d, (xx, y + 34), str(val), SUB(26), (235, 235, 235, int(170 * ta)), anchor='c')
        kicker(d, x1, 975, 'POINTS PER GAME', ta * clamp((t - 28.4) / 0.25), OFFW, 30, 'r', 4)

# ---- Chuck Daly + 0 TIMEOUTS ----
T_COACH = 30.38; T_NEVER = 31.64; T_TOUT = 32.98; T_DALY_END = 34.00
def daly(base, ov, t):
    a = win(t, T_DALY - 0.10, T_DALY_END, 0.14, 0.16)
    if not a: return
    d = ImageDraw.Draw(ov)
    if DALY_LAYOUT == 'A':
        hw = 330; hx, hy = 70, 440; cx, cy, r = 760, 650, 190; ty = 880; tcx = 760
        shade_box = (0, 360, 1080, 1060)
    else:
        hw = 330; hx, hy = 86, 165; cx, cy, r = 600, 705, 178; ty = 905; tcx = 600
        shade_box = (0, 120, 1080, 1040)
    hh = int(DALY.height * hw / DALY.width)
    local_shade(base, shade_box, 0.40 * a, 220)
    ph = ease((t - T_COACH) / 0.32) * a                          # tonal separation behind the head (soft, no halo)
    if ph > 0:
        hcx, hcy = hx + hw / 2, hy + hh / 2
        rr = np.hypot((XX - hcx) / (hw * 0.95), (YY - hcy) / (hh * 0.85))
        base *= (1 - 0.38 * ph * np.clip(1.2 - rr, 0, 1) ** 1.5)[..., None]
    # clock ring: track draws in from the folded bar, gold sweep on "never", one soft pulse on "timeout"
    tr = ease_io((t - (T_DALY - 0.12)) / 0.30)
    if tr > 0: d.arc((cx - r, cy - r, cx + r, cy + r), 90, 90 + 360 * tr, fill=(255, 255, 255, int(70 * a)), width=4)
    sw = ease_io((t - T_NEVER) / 0.42)
    if sw > 0:
        k = math.exp(-((t - T_TOUT - 0.10) / 0.12) ** 2)
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * sw, fill=GOLD + (int(255 * a * (0.85 + 0.15 * k)),), width=6 + int(3 * k))
    za = a * ease((t - (T_DALY - 0.02)) / 0.16)
    draw_text(d, (cx, cy - 158), '0', TITLE(256), WHITE + (int(255 * za),), anchor='c')
    draw_text(d, (tcx, ty), 'TIMEOUTS', TITLE(104), WHITE + (int(255 * za),), anchor='c')
    # head: soft rise-in on "coach Chuck Daly", no motion afterwards apart from 1 px/s drift
    p = ease((t - T_COACH) / 0.32)
    if p > 0:
        head = rs(DALY, hw, hh).copy()
        al = np.asarray(head.split()[3]).astype(np.float32)
        yy = np.arange(hh, dtype=np.float32)[:, None]
        reveal = np.clip((hh * (1.15 * p) - (hh - yy)) / 40 + 0.0, 0, 1)        # mask opens from the chin upwards
        head.putalpha(Image.fromarray((al * reveal * a).astype(np.uint8)))
        ox, oy = hx - (t - T_COACH) * 1.0, hy + (1 - p) * 14
        sh = Image.new('RGBA', head.size, (0, 0, 0, 0)); sh.putalpha(head.split()[3].point(lambda v: int(v * 0.45)))
        sh = sh.filter(ImageFilter.GaussianBlur(16))
        ov.alpha_composite(sh, (int(ox + 10), int(oy + 16))); ov.alpha_composite(head, (int(ox), int(oy)))
        # editorial line connecting coach and number, drawn on "never", dissolves first at the exit
        lp = ease_io((t - T_NEVER) / 0.30) * (1 - ease((t - (T_DALY_END - 0.30)) / 0.15))
        if lp > 0:
            if DALY_LAYOUT == 'A':
                x0l, y0l = ox + hw + 14, oy + hh * 0.62; x1l, y1l = cx - r - 14, cy
            else:
                x0l, y0l = ox + hw * 0.62, oy + hh + 16; x1l, y1l = cx - r * 0.72, cy - r * 0.72
            d.line((x0l, y0l, x0l + (x1l - x0l) * lp, y0l + (y1l - y0l) * lp), fill=GOLD + (int(220 * a),), width=3)

# ---- final: full score first, then the score compacts upwards and the medal takes the stage ----
T_MEDAL = 38.70; T_FIN_END = 40.42; T_MEDAL_IN = 39.00
def final(base, ov, t):
    d = ImageDraw.Draw(ov)
    a = win(t, M(33.15), M(34.55), 0.2, 0.2)
    if a: kicker(d, 80, 260, 'BADALONA  ·  TODAY', a, OFFW, 34, track=4)
    a = win(t, 35.62, T_FIN_END, 0.22, 0.10)
    if not a: return
    c = ease_io((t - T_MEDAL) / 0.34)                            # 0 = full scoreboard, 1 = compact strip on top
    local_shade(base, (40, int(470 - 300 * c), 1040, int(1110 + 30 * c)), 0.42 * a)
    yT, yB = 610 - 400 * c, 960 - 700 * c
    sweep = ease((t - 35.62) / 0.35)
    wl = 440 - 60 * c
    d.line((W / 2 - wl * sweep, yT, W / 2 + wl * sweep, yT), fill=(255, 255, 255, int(200 * a * (1 - c))), width=3)
    d.line((W / 2 - wl * sweep, yB, W / 2 + wl * sweep, yB), fill=(255, 255, 255, int(200 * a)), width=3)
    kicker(d, W / 2, 545 - 400 * c, 'GOLD MEDAL GAME  ·  1992', a * (1 - c), OFFW, 34, 'c', 5)
    ls = int(60 - 18 * c); ss = int(200 - 110 * c)
    kicker(d, 110 + 20 * c, 650 - 440 * c + 12 * c, 'USA', a * ease((t - 35.70) / 0.15), WHITE, ls, track=6)
    kicker(d, W - 110 - 20 * c, 650 - 440 * c + 12 * c, 'CROATIA', a * ease((t - T_CRO) / 0.15), WHITE, ls, 'r', 6)
    s1 = a * ease((t - (T_117 - 0.03)) / 0.12); s2 = a * ease((t - (T_85 - 0.03)) / 0.12)
    gap = 52 - 22 * c; ys = 715 - 540 * c
    if s1 > 0: draw_text(d, (W / 2 - gap, ys + (1 - s1) * 14), '117', TITLE(ss), WHITE + (int(255 * s1),), anchor='r')
    if s2 > 0:
        draw_text(d, (W / 2, ys + 20 - 8 * c + (1 - s2) * 14), '–', TITLE(int(150 - 80 * c)), (255, 255, 255, int(220 * s2)), anchor='c')
        draw_text(d, (W / 2 + gap, ys + (1 - s2) * 14), '85', TITLE(ss), WHITE + (int(255 * s2),), anchor='l')
    if c <= 0: return
    # medal: circular window on the real photo (fingers included, nothing cut out of the medal), directional light pass
    D = 600; cxm, cym = W / 2, 640
    src = MEDAL.crop((MEDAL_C[0] - MEDAL_R, MEDAL_C[1] - MEDAL_R, MEDAL_C[0] + MEDAL_R, MEDAL_C[1] + MEDAL_R))
    m = ease_io((t - T_MEDAL_IN) / 0.32)
    if m <= 0: return
    img = rs(src, D, D).copy().convert('RGBA')
    yy, xx = np.mgrid[0:D, 0:D].astype(np.float32)
    rr = np.hypot(xx - D / 2, yy - D / 2)
    circ = np.clip((D / 2 * m - rr) / 1.5, 0, 1)                 # iris opens from the centre
    sp = (t - (T_MEDAL_IN + 0.26)) / 0.55                            # light follows the relief once, diagonally
    if 0 <= sp <= 1:
        band = np.exp(-(((xx + yy * 0.6) - (-200 + (D * 1.6 + 400) * sp)) / 60) ** 2) * math.sin(math.pi * sp)
        arr = np.asarray(img).astype(np.float32)
        lum = arr[..., :3].mean(-1, keepdims=True) / 255
        arr[..., :3] = np.clip(arr[..., :3] + band[..., None] * lum * np.array([70, 58, 30]), 0, 255)
        img = Image.fromarray(arr.astype(np.uint8))
    out_a = 1 - ease((t - (T_FIN_END - 0.12)) / 0.12)
    img.putalpha(Image.fromarray((circ * 255 * out_a).astype(np.uint8)))
    shl = Image.new('L', (D + 120, D + 120), 0); ImageDraw.Draw(shl).ellipse((60, 60, 60 + D * m, 60 + D * m), fill=int(150 * out_a))
    shl = shl.filter(ImageFilter.GaussianBlur(28))
    ov.paste((0, 0, 0, 255), (int(cxm - D * m / 2 - 60 + 10), int(cym - D * m / 2 - 60 + 18)), shl)
    ov.alpha_composite(img, (int(cxm - D / 2), int(cym - D / 2)))
    if m > 0.98:
        d = ImageDraw.Draw(ov)
        d.ellipse((cxm - D / 2 - 6, cym - D / 2 - 6, cxm + D / 2 + 6, cym + D / 2 + 6), outline=GOLD + (int(200 * out_a),), width=3)
    g = ease((t - T_GOLD) / 0.25)
    if g > 0:
        kicker(ImageDraw.Draw(ov), W / 2, cym + D / 2 + 34, 'OLYMPIC GOLD', a * g * out_a, GOLD, 46, 'c', 8)

# ---- 1992 -> 2004: no counting years; the head travels, 2004 locks on "Athens" ----
def timeline(base, ov, t):
    a = win(t, M(45.7), M(50.3), 0.22, 0.22)
    if not a: return
    local_shade(base, (0, 380, 1080, 1100), 0.24 * a, 280)
    d = ImageDraw.Draw(ov)
    p = ease_io((t - 46.70) / 1.15)                               # "Twelve years later" -> lands on "Athens" (47.96)
    xa, xb, y = 160, 920, 640
    d.line((xa, y, xb, y), fill=(255, 255, 255, int(60 * a)), width=2)
    d.line((xa, y, xa + (xb - xa) * p, y), fill=(255, 255, 255, int(235 * a)), width=4)
    for k, yr in enumerate([1996, 2000]):
        xx = xa + (xb - xa) * (k + 1) / 3
        if p * 3 >= k + 1:
            d.ellipse((xx - 5, y - 5, xx + 5, y + 5), fill=(255, 255, 255, int(200 * a)))
            draw_text(d, (xx, y + 18), str(yr), SUB(28), (235, 235, 235, int(170 * a)), anchor='c')
    d.ellipse((xa - 11, y - 11, xa + 11, y + 11), fill=OFFW + (int(255 * a),))
    draw_text(d, (xa, y - 124), '1992', TITLE(92), WHITE + (int(255 * a),), anchor='c')
    hx = xa + (xb - xa) * p
    if p < 0.999:
        d.ellipse((hx - 8, y - 8, hx + 8, y + 8), fill=(255, 255, 255, int(255 * a * (p > 0.02))))
    else:
        k = ease((t - (46.70 + 1.15)) / 0.2)
        d.ellipse((xb - 13, y - 13, xb + 13, y + 13), fill=GOLD + (int(255 * a),))
        draw_text(d, (xb - 10, y - 150 - 10 * k), '2004', TITLE(int(92 + 30 * k)), GOLD + (int(255 * a * k),), anchor='c')
    kicker(d, W / 2, y + 74, '12 YEARS LATER', win(t, 46.70, M(50.3), 0.3, 0.2), OFFW, 34, 'c', 5)
    b = win(t, M(47.0), M(50.3), 0.25, 0.2)
    if b:
        kicker(d, W / 2, 810, 'ATHENS 2004  ·  SEMIFINAL', b, OFFW, 36, 'c', 5)
        c2 = win(t, 48.95, M(50.3), 0.18, 0.2)
        draw_text(d, (W / 2, 866 + (1 - c2) * 14), 'ARGENTINA 89 – 81 USA', TITLE(108), WHITE + (int(255 * c2),), anchor='c')

# ---- close: CTA on the real shot, light ground gradient only (no navy card) ----
T_CTA = T_LASTWORD + 0.70
def outro(base, ov, t):
    d = ImageDraw.Draw(ov)
    g = ease_io((t - (T_CTA - 0.15)) / 0.40)
    if g > 0:
        m = np.clip((YY[:, 0] - 1060) / 520, 0, 1) ** 1.2 * 0.82 * g
        base[:] = base * (1 - m)[:, None, None] + np.array(NAVY, np.float32) * m[:, None, None]
    a = win(t, T_CTA, END + 1, 0.24, 0)
    if not a: return
    lw = int(200 * ease((t - T_CTA) / 0.35))
    d.line((W / 2 - lw, 1545, W / 2 + lw, 1545), fill=GOLD + (int(255 * a),), width=3)
    lg = LOGO.resize((150, int(LOGO.height * 150 / LOGO.width)), Image.LANCZOS)
    la = lg.copy(); la.putalpha(Image.fromarray((np.asarray(lg.split()[3]) * a).astype(np.uint8)))
    ov.alpha_composite(la, (int(W / 2 - 75), 1360))
    kicker(d, W / 2, 1575, 'FOLLOW FOR MORE', a, OFFW, 40, 'c', 5)
    draw_text(d, (W / 2, 1625), 'EUROPEAN BASKETBALL', TITLE(92), WHITE + (int(255 * a),), anchor='c')

def graphics(base, t):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sign_fx(base, ov, t)
    arena_card(base, ov, t)
    year_1992(base, ov, t)
    rings(base, ov, t)
    legends(base, ov, t)
    team(base, ov, t)
    stats(base, ov, t)
    daly(base, ov, t)
    final(base, ov, t)
    timeline(base, ov, t)
    outro(base, ov, t)
    al = np.asarray(ov.split()[3]).astype(np.float32) / 255.0
    if al.max() > 0:
        sh = cv2.GaussianBlur(al, (0, 0), 9)
        base *= (1 - 0.22 * sh)[..., None]
    draw_subs(ov, t)
    return ov

def composite(base, ov):
    o = np.asarray(ov).astype(np.float32); al = o[..., 3:4] / 255.0
    return np.clip(base * (1 - al) + o[..., :3] * al, 0, 255).astype(np.uint8)

def render():
    if STILLS:
        for ts in STILLS:
            shot = [s for s in SHOTS if s[0] <= ts < s[1]][0]
            s2 = (ts, ts + 1 / FPS, shot[2], shot[3] + (ts - shot[0]) if shot[4] != 'outro' else shot[3], shot[4]) + tuple(shot[5:])
            base = next(frames_for(s2)).copy()
            if 3.70 <= ts <= 4.95:   # sign letters mask is built from the clean plate
                sign_masks(next(frames_for((0, 1 / FPS, SHOTS[0][2], 3.5, 'stairs'))).copy())
            ov = graphics(base, ts)
            Image.fromarray(composite(base, ov)).save(f'{OUT}_{ts:05.2f}.png')
        return
    sign_masks(next(frames_for((0, 1 / FPS, SHOTS[0][2], 3.5, 'stairs'))).copy())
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
            base = fr.copy(); ov = graphics(base, t)
            enc.stdin.write(composite(base, ov).tobytes()); fi += 1
    enc.stdin.close(); enc.wait()
    print('frames', fi, 'END', END)

if __name__ == '__main__':
    render()
