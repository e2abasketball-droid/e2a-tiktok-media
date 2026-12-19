# E2A Badalona Dream Team V002 — picture compositor (1080x1920, 30 fps)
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
SHOTS = [
    (0.00, 10.00, '/tmp/bdl/v2/comp/stairs_1108_1113.mp4', 0.00, 'stairs'),
    (10.00, 12.60, f'{MEZ}/IMG_1101.mp4', 0.20, 'roll'),
    (12.60, 17.85, f'{MEZ}/IMG_1129.mp4', 4.00, 'roll'),
    (17.85, M(19.05), f'{MEZ}/IMG_1129.mp4', 16.0, 'roll'),
    (M(19.05), M(20.2), f'{MEZ}/IMG_1120.mp4', 0.80, 'roll'),
    (M(20.2), M(21.2), f'{MEZ}/IMG_1121.mp4', 1.00, 'roll'),
    (M(21.2), M(24.0), f'{MEZ}/IMG_1131.mp4', 0.50, 'roll'),
    (M(24.0), M(29.0), f'{MEZ}/IMG_1129.mp4', 22.0, 'roll'),
    (M(29.0), M(33.0), f'{MEZ}/IMG_1120.mp4', 1.90, 'roll'),
    (M(33.0), M(34.6), f'{MEZ}/IMG_1130.mp4', 0.60, 'roll'),
    (M(34.6), M(39.4), f'{MEZ}/IMG_1121.mp4', 3.00, 'roll'),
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
ROB = load(f'{ARCH}/Dream_Team_at_the_1992_Summer_Olympics.JPEG')          # PD, USA v Puerto Rico, Badalona
ROB_DETAIL = ROB.crop((430, 400, 980, 1088))                                # Robinson + ball, free throw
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

def frames_for(shot):
    a, b, src, s0, kind = shot
    n = int(round((b - a) * FPS))
    if kind == 'outro':
        p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{s0 - 1 / FPS:.3f}', '-i', src, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        last = grade(np.frombuffer(p, np.uint8).reshape(H, W, 3), 'roll')
        for i in range(n): yield last
        return
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{s0:.3f}', '-i', src, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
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
    base *= (1 - 0.55 * a * np.roll(sm, 18, axis=0))[..., None]
    fr = cv2.dilate(m, np.ones((9, 9), np.uint8))
    base[:] = base * (1 - (fr * a)[..., None]) + np.array(OFFW, np.float32) * (fr * a)[..., None]
    base[:] = base * (1 - (m * a)[..., None]) + warped * (m * a)[..., None]
    if p > 0.95:
        la = win(t, t_hold, t_back + 0.1, 0.25, 0.15)
        g = np.zeros((H, W), np.float32); g[677:757, 240:880] = np.linspace(0, 1, 80)[:, None]
        base *= (1 - 0.6 * la * g)[..., None]
        d = ImageDraw.Draw(ov)
        kicker(d, 262, 714, 'BADALONA  ·  OLYMPIC ARENA', la, GOLD, 28, track=4)
        draw_text(d, (860, 721), 'Photo: supplied by E2A', SUB(19), (240, 240, 240, int(190 * la)), anchor='r')

# ---------------- 2) 1992 ----------------
def year_1992(base, ov, t):
    a = win(t, 10.55, 12.55, 0.2, 0.25)
    if not a: return
    darken(base, (230, 980), 0.5 * a)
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
            ld.text((0, off - gtop + 2), ch, font=f, fill=WHITE + (int(255 * a),))
            ov.alpha_composite(lay, (int(x), y0 - CH - 6))
        x += cw
    # hide what pokes below the gold line (digits rise out of it)
    kicker(d, W / 2, y0 + 30, 'BARCELONA OLYMPICS  ·  BADALONA', win(t, 11.25, 12.55, 0.3, 0.25), OFFW, 34, 'c', 6)

# ---------------- 3) Robinson card: whole -> detail -> whole ----------------
def robinson(base, ov, t):
    a = win(t, 12.72, 17.80, 0.30, 0.22)
    if not a: return
    darken(base, (300, 1400), 0.6 * a)
    d = ImageDraw.Draw(ov)
    kicker(d, W / 2, 250, 'FIRST OLYMPICS WITH NBA PLAYERS', win(t, 13.3, 17.8, 0.3, 0.2), OFFW, 34, 'c', 4)
    w = 560; h = int(ROB.height * w / ROB.width); cx, cy = W / 2, 800
    dy = (1 - ease((t - 12.72) / 0.35)) * 50
    drift = (t - 12.72) * 3.0                     # slow parallax (no zoom)
    x0, y0 = cx - w / 2 - drift, cy - h / 2 + dy
    detail = 15.25 <= t < 16.62
    if detail:
        dw = w; dh = int(ROB_DETAIL.height * dw / ROB_DETAIL.width)
        paste_photo(ov, ROB_DETAIL, x0, cy - dh / 2 + dy, dw, dh, a)
        kicker(ImageDraw.Draw(ov), x0, cy + dh / 2 + 24, 'DAVID ROBINSON  ·  #5', a, OFFW, 30, track=3)
    else:
        paste_photo(ov, ROB, x0, y0, w, h, a)
        d = ImageDraw.Draw(ov)
        kicker(d, x0, y0 + h + 20, 'BADALONA  ·  4 AUG 1992', a, GOLD, 32, track=3)
        kicker(d, x0, y0 + h + 62, 'USA vs PUERTO RICO', a, OFFW, 30, track=3)
        draw_text(d, (x0, y0 + h + 104), 'Photo: Ken Hackman, U.S. Air Force · public domain', SUB(21), (235, 235, 235, int(190 * a)))

# ---------------- 4) legends ----------------
LEG = [  # (t_in, t_out, key, first, last, number, label)
    (17.88, M(18.93) + 0.02, 'JORDAN', 'MICHAEL', 'JORDAN', '9', 'USA  ·  1992'),
    (M(18.93) + 0.02, M(20.11) + 0.02, 'MAGIC', 'MAGIC', 'JOHNSON', '15', 'USA  ·  1992'),
    (M(20.11) + 0.02, M(21.12) + 0.02, 'BIRD', 'LARRY', 'BIRD', '7', 'USA  ·  1992'),
    (M(21.12) + 0.02, M(22.44) + 0.02, 'BARKLEY', 'CHARLES', 'BARKLEY', '14', 'USA  ·  1992'),
]
T_TEAM = M(22.44) + 0.04          # "The Dream Team" (word 'The' at ~23.67)
T_TEAM_END = M(23.98) - 0.06
def legend_geom(key):
    img = PLAYERS[key]
    if img.height > img.width:  # vertical (Bird)
        h = 820; w = int(img.width * h / img.height); y0 = 300
    else:
        w = 900; h = int(img.height * w / img.width); y0 = 780 - h // 2
    return img, w, h, (W - w) // 2, y0

def legends(base, ov, t):
    first, last = LEG[0][0], T_TEAM_END
    if not (first - 0.05 <= t <= last): return
    blur_base(base, 0.35 * win(t, first, last, 0.25, 0.25))
    darken(base, (180, 1420), 0.62 * win(t, first, last, 0.2, 0.25))
    d = ImageDraw.Draw(ov)
    for i, (t0, t1, key, fn, ln, num, lab) in enumerate(LEG):
        if not (t0 - 0.01 <= t <= t1 + 0.18): continue
        img, w, h, x0, y0 = legend_geom(key)
        kin = ease((t - t0) / 0.20)                                 # 6-frame kick
        kout = ease((t - t1) / 0.16) if t > t1 else 0.0
        a = kin * (1 - kout)
        if key == 'BARKLEY' and t > t1: a = kin * (1 - ease((t - t1) / 0.12))
        dx = (1 - kin) * 70 - kout * 50 + (t - t0) * 9            # entry kick + slow 2% parallax drift
        # dorsal texture (behind the photo, opposite drift)
        tx = Image.new('RGBA', (W, 1100), (0, 0, 0, 0)); td = ImageDraw.Draw(tx)
        draw_text(td, (W - 40 - (t - t0) * 14, 0), num, TITLE(980), GOLD + (int(46 * a),), anchor='r')
        ov.alpha_composite(tx, (0, 120))
        paste_photo(ov, img, x0 + dx, y0, w, h, a)
        d = ImageDraw.Draw(ov)
        yb = y0 + h + 26; xl = x0 + dx * 0.6
        kicker(d, xl, yb, fn, a, GOLD, 40, track=5)
        if w >= 700: kicker(d, x0 + w + dx * 0.6, yb + 4, f'#{num}  ·  {lab}', a, OFFW, 32, 'r', 3)
        else: kicker(d, x0 + w + dx * 0.6, yb + 4, f'#{num}', a, OFFW, 34, 'r', 3)
        draw_text(d, (xl - 4, yb + 38), ln, TITLE(150), WHITE + (int(255 * a),))
        draw_text(d, (x0 + w + dx * 0.6, yb + 148), 'Archive photo', SUB(20), (230, 230, 230, int(170 * a)), anchor='r')

def team(base, ov, t):
    if not (T_TEAM - 0.02 <= t <= T_TEAM_END + 0.2): return
    a = 1 - ease((t - T_TEAM_END) / 0.2) if t > T_TEAM_END else 1.0
    open_ = ease_io((t - T_TEAM) / 0.27)                         # centred horizontal mask, 8 frames
    w = 860; h = int(TEAM.height * w / TEAM.width); x0 = (W - w) // 2; y0 = 330
    paste_photo(ov, TEAM, x0, y0, w, h, a, mask_h=open_)
    d = ImageDraw.Draw(ov)
    ta = a * ease((t - T_TEAM - 0.16) / 0.25)
    if ta > 0:
        draw_text(d, (W / 2, 172 + (1 - ta) * 20), 'THE DREAM TEAM', TITLE(132), WHITE + (int(255 * ta),), anchor='c')
        kicker(d, W / 2, y0 + h + 20, 'USA BASKETBALL  ·  1992 OLYMPIC TEAM', ta, GOLD, 30, 'c', 4)
        draw_text(d, (x0 + w, y0 + h + 62), 'Archive photo', SUB(20), (230, 230, 230, int(170 * ta)), anchor='r')

# ---------------- 5) stats ----------------
T8 = M(23.98)        # "Eight games" (25.03)
T_AVG = M(25.68)     # "An average winning margin"
T_438 = M(27.10)     # "forty-three point eight"
T_DALY = M(29.14)    # "And coach Chuck Daly"
T_TOUT = M(31.94)      # "timeout"
def stats(base, ov, t):
    d = ImageDraw.Draw(ov)
    # 8-0 : expansion, 8 marks in fast succession (16th notes at 99 BPM), then locked
    a = win(t, T8 - 0.05, T_AVG - 0.08, 0.15, 0.15)
    if a:
        darken(base, (300, 1180), 0.64 * a)
        sc = 0.92 + 0.08 * ease((t - T8) / 0.35)
        f = TITLE(int(270 * sc))
        draw_text(d, (W / 2, 500 + (1 - sc) * 120), '8 – 0', f, WHITE + (int(255 * a),), anchor='c')
        k = int(clamp((t - T8 - 0.05) / (8 * 0.151)) * 8 + 0.0001)
        for i in range(8):
            x = W / 2 - 4 * 74 + i * 74 + 12
            on = i < k
            hgt = 22 if on else 22
            d.rounded_rectangle((x, 860, x + 50, 860 + hgt), 4, fill=(GOLD if on else WHITE) + (int((255 if on else 55) * a),))
        kicker(d, W / 2, 912, '8 GAMES  ·  8 WINS', a, OFFW, 38, 'c', 5)
    # +43.8 : horizontal sweep bar, left to right
    a = win(t, T_AVG - 0.08, T_DALY - 0.12, 0.2, 0.2)
    if a:
        darken(base, (300, 1180), 0.64 * a)
        x0, x1, y = 150, 930, 820
        kicker(d, x0, 470, 'AVG. WIN MARGIN', a, GOLD, 44, track=5)
        p = ease((t - T_438) / 1.0)
        v = 43.8 * p
        bar_end = x0 + (x1 - x0) * (43.8 / 50.0) * p
        d.rectangle((x0, y, x1, y + 34), fill=(255, 255, 255, int(40 * a)))
        d.rectangle((x0, y, bar_end, y + 34), fill=GOLD + (int(255 * a),))
        for k, val in enumerate([0, 10, 20, 30, 40, 50]):
            xx = x0 + (x1 - x0) * val / 50
            d.line((xx, y + 44, xx, y + 56), fill=(255, 255, 255, int(150 * a)), width=2)
            draw_text(d, (xx, y + 62), str(val), SUB(26), (235, 235, 235, int(170 * a)), anchor='c')
        na = a * ease((t - (T_438 - 0.12)) / 0.15)
        if na > 0: draw_text(d, (x0 - 6, 530), f'+{v:.1f}', TITLE(250), WHITE + (int(255 * na),))
        kicker(d, x1, 920, 'POINTS  ·  8 GAMES', win(t, T_438 + 0.6, T_DALY - 0.12, 0.3, 0.2), OFFW, 30, 'r', 4)
    # 0 TIMEOUTS : a gold line collapses to a point, then the 0 locks
    a = win(t, T_DALY - 0.12, M(33.0) - 0.05, 0.2, 0.2)
    if a:
        darken(base, (300, 1250), 0.64 * a)
        c = ease_io((t - (T_TOUT - 0.55)) / 0.5)
        half = 380 * (1 - c)
        d.line((W / 2 - half, 830, W / 2 + half, 830), fill=GOLD + (int(255 * a),), width=4)
        if c >= 1: d.ellipse((W / 2 - 7, 823, W / 2 + 7, 837), fill=GOLD + (int(255 * a),))
        z = ease((t - T_TOUT) / 0.18)
        if t < T_TOUT:
            draw_text(d, (W / 2, 470), '0', TITLE(320), (255, 255, 255, int(70 * a)), anchor='c')
        else:
            draw_text(d, (W / 2, 470 - (1 - z) * 12), '0', TITLE(320), WHITE + (int(255 * a),), anchor='c')
        draw_text(d, (W / 2, 860), 'TIMEOUTS', TITLE(118), WHITE + (int(255 * a),), anchor='c')
        kicker(d, W / 2, 1000, 'HEAD COACH  ·  CHUCK DALY', win(t, T_DALY + 0.2, M(33.0), 0.3, 0.2), GOLD, 36, 'c', 4)

# ---------------- 6) final 117-85 + gold ----------------
T_CRO = M(34.62); T_117 = M(35.36); T_85 = M(36.68); T_GOLD = M(38.70)
def final(base, ov, t):
    d = ImageDraw.Draw(ov)
    a = win(t, M(33.15), M(34.55), 0.2, 0.2)
    if a: kicker(d, 80, 260, 'BADALONA  ·  TODAY', a, OFFW, 34, track=4)
    a = win(t, M(35.0), M(39.35), 0.25, 0.22)
    if not a: return
    darken(base, (300, 1150), 0.62 * a)
    y = 640; x0, x1 = 90, 990
    kicker(d, W / 2, 520, 'GOLD MEDAL GAME  ·  8 AUG 1992', a, OFFW, 34, 'c', 4)
    gold = ease((t - T_GOLD) / 0.35)
    col = tuple(int(255 * (1 - gold) + c * gold) for c in GOLD)
    sweep = ease((t - M(35.0)) / 0.4)
    d.line((W / 2 - 450 * sweep, y, W / 2 + 450 * sweep, y), fill=col + (int(255 * a),), width=3)
    d.line((W / 2 - 450 * sweep, y + 210, W / 2 + 450 * sweep, y + 210), fill=col + (int(255 * a),), width=3)
    ua = win(t, T_CRO - 0.35, M(39.35), 0.2, 0.2)
    kicker(d, x0 + 10, y + 34, 'USA', ua, WHITE, 50, track=6)
    ca = win(t, T_CRO - 0.05, M(39.35), 0.2, 0.2)
    kicker(d, x1 - 10, y + 34, 'CROATIA', ca, WHITE, 50, 'r', 6)
    s1 = win(t, T_117 - 0.04, M(39.35), 0.12, 0.2); s2 = win(t, T_85 - 0.04, M(39.35), 0.12, 0.2)
    draw_text(d, (W / 2 - 48, y + 52), '117', TITLE(140), (col if gold else WHITE) + (int(255 * s1),), anchor='r')
    draw_text(d, (W / 2, y + 60), '–', TITLE(110), (255, 255, 255, int(200 * s1)), anchor='c')
    draw_text(d, (W / 2 + 48, y + 52), '85', TITLE(140), (255, 255, 255, int(255 * s2)), anchor='l')
    ga = win(t, T_GOLD, M(39.35), 0.2, 0.2)
    if ga:
        glow = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
        draw_text(gd, (W / 2, 40), 'OLYMPIC GOLD', TITLE(92), GOLD + (int(150 * ga),), anchor='c')
        ov.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12)), (0, y + 210))
        draw_text(d, (W / 2, y + 250), 'OLYMPIC GOLD', TITLE(92), GOLD + (int(255 * ga),), anchor='c')

# ---------------- 7) 1992 -> 2004 ----------------
def timeline(base, ov, t):
    a = win(t, M(45.7), M(50.3), 0.25, 0.22)
    if not a: return
    darken(base, (380, 1180), 0.55 * a)
    d = ImageDraw.Draw(ov)
    p = ease_io((t - M(45.8)) / 1.1)
    xa, xb, y = 160, 920, 640
    d.line((xa, y, xb, y), fill=(255, 255, 255, int(55 * a)), width=2)
    d.line((xa, y, xa + (xb - xa) * p, y), fill=GOLD + (int(255 * a),), width=4)
    for k, yr in enumerate([1996, 2000]):
        xx = xa + (xb - xa) * (k + 1) / 3
        if p * 3 >= k + 1:
            d.ellipse((xx - 5, y - 5, xx + 5, y + 5), fill=(255, 255, 255, int(200 * a)))
            draw_text(d, (xx, y + 18), str(yr), SUB(26), (235, 235, 235, int(160 * a)), anchor='c')
    d.ellipse((xa - 12, y - 12, xa + 12, y + 12), fill=OFFW + (int(255 * a),))
    draw_text(d, (xa, y - 130), '1992', TITLE(96), WHITE + (int(255 * a),), anchor='c')
    yr = int(1992 + 12 * p)
    hx = xa + (xb - xa) * p
    if p < 0.999:
        draw_text(d, (hx, y - 130), str(yr), TITLE(96), (255, 255, 255, int(120 * a * (p > 0.08))), anchor='c')
    else:
        d.ellipse((xb - 12, y - 12, xb + 12, y + 12), fill=GOLD + (int(255 * a),))
        draw_text(d, (xb, y - 130), '2004', TITLE(96), GOLD + (int(255 * a),), anchor='c')
    kicker(d, W / 2, y + 70, '12 YEARS LATER', win(t, M(45.95), M(50.3), 0.3, 0.2), OFFW, 34, 'c', 5)
    b = win(t, M(47.0), M(50.3), 0.25, 0.2)
    if b:
        kicker(d, W / 2, 800, 'ATHENS 2004  ·  SEMIFINAL', b, GOLD, 36, 'c', 5)
        c = win(t, M(47.9), M(50.3), 0.22, 0.2)
        draw_text(d, (W / 2, 860 + (1 - c) * 16), 'ARGENTINA 89 – 81 USA', TITLE(104), WHITE + (int(255 * c),), anchor='c')

# ---------------- 8) CTA + navy end hold ----------------
T_LASTWORD = MARC0 + 5.68
T_CTA = T_LASTWORD + 0.55
def outro(base, ov, t):
    if t >= T_OUTRO:
        n = ease_io((t - T_OUTRO) / 0.25)
        base[:] = base * (1 - n) + np.array(NAVY, np.float32) * n
    a = win(t, T_CTA, END + 1, 0.3, 0)
    if not a: return
    if t < T_OUTRO: darken(base, (1180, 1560), 0.45 * a)
    d = ImageDraw.Draw(ov)
    lg = LOGO.resize((150, int(LOGO.height * 150 / LOGO.width)), Image.LANCZOS)
    la = lg.copy(); la.putalpha(Image.fromarray((np.asarray(lg.split()[3]) * a).astype(np.uint8)))
    ov.alpha_composite(la, (int(W / 2 - 75), 250))
    kicker(d, W / 2, 1300, 'FOLLOW FOR MORE', a, OFFW, 40, 'c', 5)
    draw_text(d, (W / 2, 1350), 'EUROPEAN BASKETBALL', TITLE(92), WHITE + (int(255 * a),), anchor='c')

def graphics(base, t):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sign_fx(base, ov, t)
    arena_card(base, ov, t)
    year_1992(base, ov, t)
    robinson(base, ov, t)
    legends(base, ov, t)
    team(base, ov, t)
    stats(base, ov, t)
    final(base, ov, t)
    timeline(base, ov, t)
    outro(base, ov, t)
    al = np.asarray(ov.split()[3]).astype(np.float32) / 255.0
    if al.max() > 0:
        sh = cv2.GaussianBlur(al, (0, 0), 9)
        base *= (1 - 0.45 * sh)[..., None]
    draw_subs(ov, t)
    return ov

def composite(base, ov):
    o = np.asarray(ov).astype(np.float32); al = o[..., 3:4] / 255.0
    return np.clip(base * (1 - al) + o[..., :3] * al, 0, 255).astype(np.uint8)

def render():
    if STILLS:
        for ts in STILLS:
            shot = [s for s in SHOTS if s[0] <= ts < s[1]][0]
            s2 = (ts, ts + 1 / FPS, shot[2], shot[3] + (ts - shot[0]) if shot[4] != 'outro' else shot[3], shot[4])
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
