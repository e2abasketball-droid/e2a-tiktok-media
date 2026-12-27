"""V006 Signature Campaign: per-shot VFX on the graded V006 intermediates (/tmp/ose6/pic/<sid>.mp4).
Compositor = V003/V005 v3fx (KLT+RANSAC plane tracking with people excluded, MediaPipe person mattes refined with a guided
filter, per-word reveals on the spoken syllables) with the E2A typography (Barlow Condensed 800 / Barlow Semi Condensed)."""
import sys, os, json, numpy as np, cv2, subprocess
sys.path.insert(0, '/tmp/ose6/scripts'); sys.path.insert(0, '/tmp/ose4/scripts'); sys.path.insert(0, '/tmp/ose2/edit')
import v6fx as V, tl6, build6, voice_edl6 as VE
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P = '/tmp/ose6/pic'; OUT = '/tmp/ose6/pic6'; SHEETS = '/tmp/ose6/fx'; MASKS = '/tmp/ose6/fx/masks'; os.makedirs(MASKS, exist_ok=True)
SH = {s[0]: s for s in tl6.shots()}
ORANGE = (243, 130, 15); WHITE = (246, 246, 244); INK = (16, 16, 18); NAVY = (11, 28, 61); GOLD = (201, 162, 77)
W6 = json.load(open('/tmp/ose6/voice/words6.json')); BY = {}
for w in W6: BY.setdefault(w['take'], []).append(w)
def T(tk, i): return BY[tk][i]['s']
def rA03(t): return round(VE.layout()['A03'] + VE.take_to_edited('A03', t), 3)
# measured on the take (gapfind): E 2.09, "two" 2.25, A 2.51 (vowel to 2.76); /s/ of Spain 3.215, its vowel 3.40
E_T, TWO_T, A_T, S_T, SV_T = rA03(2.09), rA03(2.25), rA03(2.51), rA03(3.215), rA03(3.40)

def shot(sid, src_dir=P):
    _, a, b, *_ = SH[sid]; fr = V.load(f'{src_dir}/{sid}.mp4'); assert len(fr) == b - a, (sid, len(fr), b - a)
    return fr, [(a + i) / 30 for i in range(len(fr))], a
def masks(sid, fr, tag=''): return V.person_masks(fr, f'{MASKS}/{sid}{tag}.npz')
def sheet(frames, name, idx=None):
    idx = idx if idx is not None else list(np.linspace(0, len(frames) - 1, 8).astype(int))
    cv2.imwrite(f'{SHEETS}/fx_{name}.jpg', cv2.cvtColor(np.hstack([cv2.resize(frames[i], (270, 480)) for i in idx]), cv2.COLOR_RGB2BGR))
def ease(p): p = float(np.clip(p, 0, 1)); return p * p * (3 - 2 * p)
def eout(p): p = float(np.clip(p, 0, 1)); return 1 - (1 - p) ** 3
def largest_person(m, dil=15):
    out = []
    for mk in m:
        nl, lab, stt, _ = cv2.connectedComponentsWithStats((mk > 90).astype(np.uint8))
        keep = 1 + int(np.argmax(stt[1:, cv2.CC_STAT_AREA])) if nl > 1 else 0
        km = cv2.dilate((lab == keep).astype(np.uint8), np.ones((dil, dil), np.uint8)); out.append((mk * km).astype(np.uint8))
    return np.stack(out)
def vignette_build(fr, times, t0, t1, k=0.45):
    """anticipation: edges darken progressively (no zoom), centre untouched."""
    yy, xx = np.mgrid[0:V.H, 0:V.W].astype(np.float32); r = np.sqrt(((xx - 540) / 620) ** 2 + ((yy - 900) / 1050) ** 2)
    base = np.clip((r - 0.35) / 0.75, 0, 1) ** 1.5
    out = []
    for f, t in zip(fr, times):
        w = ease((t - t0) / (t1 - t0)) * k
        out.append(np.clip(f.astype(np.float32) * (1 - base * w)[..., None], 0, 255).astype(np.uint8))
    return out

# ---------- S4b: anticipation on the overhead: E . 2 . A painted on the parquet on the spelled letters, players in front ----------
def fx_s4b():
    sid = 's4b'; fr, times, a = shot(sid); m = masks(sid, fr); ref = 20
    Hs, st = V.track(fr, ref, [(0, 0), (1080, 0), (1080, 1920), (0, 1920)], m); print(sid, 'floor track inliers min/med', min(st), int(np.median(st)))
    lines = [dict(text='E 2 A', size=190, weight=800, color=WHITE, gap_px=150, times=[E_T, TWO_T, A_T], lh=0.95)]
    layer, boxes = V.render_lines(lines); w, h = layer.shape[1] / 2, layer.shape[0] / 2
    quad = json.load(open(f'{SHEETS}/quad_s4b.json')) if os.path.exists(f'{SHEETS}/quad_s4b.json') else [[540 - w / 2, 1000 - h / 2], [540 + w / 2, 1000 - h / 2], [540 + w / 2, 1000 + h / 2], [540 - w / 2, 1000 + h / 2]]
    fr2 = vignette_build(fr, times, times[0], times[-1], k=0.5)
    out, _ = V.composite(fr2, m, Hs, layer, boxes, quad, times, dict(anim='rise', anim_dur=0.12, floor=True, texture=0.55, soft=0.6, opacity=0.88, fade_out=[times[-1] + 1, times[-1] + 2]))
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid)


# ---------- locked-off type compositor (V006): per-letter mask reveals, light sweep, occlusion, surface texture ----------
FONTS = {'c8': '/tmp/ose6/fonts/BarlowCondensed-800.ttf', 'c7': '/tmp/ose6/fonts/BarlowCondensed-700.ttf', 's6': '/tmp/ose6/fonts/BarlowSemiCondensed-600.ttf'}
def letter_layout(text, font, size, track=0.0):
    f = ImageFont.truetype(FONTS[font], size); x = 0; out = []
    for ch in text:
        adv = f.getlength(ch); out.append((ch, x, adv)); x += adv + track * size
    asc, desc = f.getmetrics(); bb = f.getbbox('H'); return f, out, x - track * size, asc, desc, bb
def draw_type(el, t, S=2):
    """el: text, font, size, color, x, y (top of cap height), track, t0, stagger, dur, reveal ('slide'|'fade'|'wipe'), align.
    Returns RGBA float32 at full res (straight alpha)."""
    f, L, w, asc, desc, bb = letter_layout(el['text'], el.get('font', 'c8'), int(el['size'] * S), el.get('track', 0.0))
    capT, capB = bb[1], bb[3]; ch_h = capB - capT
    x0 = el['x'] * S - (w / 2 if el.get('align', 'center') == 'center' else (w if el.get('align') == 'right' else 0)); y0 = el['y'] * S - capT
    img = Image.new('RGBA', (V.W * S, V.H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    col = tuple(el['color'])
    for k, (ch, lx, adv) in enumerate(L):
        if ch == ' ': continue
        p = (t - el['t0'] - k * el.get('stagger', 0.0)) / el.get('dur', 0.25)
        if p <= 0: continue
        e = eout(p); mode = el.get('reveal', 'slide')
        if mode == 'slide':                       # letter rises from behind its own baseline (mask = cap box)
            dy = (1 - e) * ch_h * 1.05
            g = Image.new('RGBA', (int(adv + 8 * S), int(ch_h + 4 * S)), (0, 0, 0, 0)); ImageDraw.Draw(g).text((2 * S - 0, -capT + dy + 2 * S), ch, font=f, fill=col + (255,))
            img.alpha_composite(g, (int(x0 + lx - 2 * S), int(y0 + capT - 2 * S)))
        elif mode == 'wipe':                      # left-to-right soft wipe per letter
            g = Image.new('RGBA', (int(adv + 8 * S), int(ch_h + 4 * S)), (0, 0, 0, 0)); ImageDraw.Draw(g).text((2 * S, -capT + 2 * S), ch, font=f, fill=col + (255,))
            a = np.asarray(g).astype(np.float32); ww = a.shape[1]; ramp = np.clip((e * (ww + 30 * S) - np.arange(ww)) / (30 * S), 0, 1)
            a[..., 3] *= ramp[None, :]; img.alpha_composite(Image.fromarray(a.astype(np.uint8)), (int(x0 + lx - 2 * S), int(y0 + capT - 2 * S)))
        else:
            d.text((x0 + lx, y0), ch, font=f, fill=col + (int(255 * e),))
    a = np.asarray(img.resize((V.W, V.H), Image.LANCZOS)).astype(np.float32) / 255
    if el.get('fade_out') and t > el['fade_out'][0]: a[..., 3] *= 1 - ease((t - el['fade_out'][0]) / (el['fade_out'][1] - el['fade_out'][0]))
    sw = el.get('sweep')                          # light sweep (t0, dur, angle-free diagonal band)
    if sw and sw[0] <= t <= sw[0] + sw[1]:
        q = (t - sw[0]) / sw[1]; yy, xx = np.mgrid[0:V.H, 0:V.W].astype(np.float32)
        c = (xx + 0.35 * yy) - (-400 + q * (V.W + 1100)); band = np.exp(-(c / 70) ** 2) * 0.55
        a[..., :3] = np.clip(a[..., :3] + band[..., None] * (1 - a[..., :3]), 0, 1)
    return a
def comp_type(frames, times, mattes, els, texture=0.12, grain=0.0, shadow=0.0):
    out = []
    for i, (f, t) in enumerate(zip(frames, times)):
        F = f.astype(np.float32) / 255; occ = V.refine(f, mattes[i]) if mattes is not None else 0
        for el in els:
            a = draw_type(el, t)
            if a[..., 3].max() <= 0: continue
            k = a[..., 3] * (1 - occ) * el.get('opacity', 1.0)
            col = a[..., :3]
            if texture:                                   # the wall's own light and grain show through the paint
                lum = cv2.GaussianBlur(F.mean(2), (0, 0), 1.2); hp = lum - cv2.GaussianBlur(lum, (0, 0), 6)
                col = np.clip(col * (1 + (hp * 3.0 * texture)[..., None]), 0, 1)
            if shadow:                                    # soft contact shadow so type sits in the space
                sh = cv2.GaussianBlur(a[..., 3], (0, 0), 14) * shadow * (1 - occ); F = F * (1 - sh[..., None])
            F = F * (1 - k[..., None]) + col * k[..., None]
        out.append((np.clip(F, 0, 1) * 255).astype(np.uint8))
    return out

def marcos_head(m):
    f0 = m[len(m) // 2]; rows = (f0 > 120).sum(1); htop = int(np.argmax(rows > 30))
    cols = np.where(f0[htop + 110] > 120)[0]; return htop, int(cols.min()), int(cols.max())

# ---------- SPAIN TEAM TOURS options (tests) ----------
def opt_A(save=True):
    """A monumental: SPAIN huge behind Marcos, letters rise from behind his head/shoulders on the /s/; TEAM | TOURS either side of his head."""
    sid = 's4c'; fr, times, a = shot(sid); m = largest_person(masks(sid, fr))
    htop, hx0, hx1 = marcos_head(m); cx = (hx0 + hx1) / 2; print('head', htop, hx0, hx1)
    fr = darken_top_v6(fr, times, times[0], times[-1] + 0.2, ymax=900, k=0.5)
    capH = 0.70 * 430                                       # Barlow Condensed cap height ~0.70 em
    ytop = htop + 70 - capH
    els = [dict(text='SPAIN', font='c8', size=430, color=ORANGE, x=540, y=ytop, track=0.01, t0=S_T - 0.01, stagger=0.035, dur=0.24, reveal='slide', sweep=(16.12, 0.45)),
           dict(text='TEAM', font='c8', size=118, color=WHITE, x=hx0 - 40, y=htop + 92, align='right', track=0.04, t0=T('A03', 9) - 0.02, stagger=0.02, dur=0.2, reveal='slide'),
           dict(text='TOURS', font='c8', size=118, color=WHITE, x=hx1 + 40, y=htop + 92, align='left', track=0.04, t0=T('A03', 10) - 0.02, stagger=0.02, dur=0.2, reveal='slide')]
    out = comp_type(fr, times, m, els, texture=0.15, shadow=0.0)
    if save: V.save(out, f'{OUT}/fx_s4c_A.mp4'); sheet(out, 's4c_A', [0, 3, 6, 10, 15, 20, 27, 34])
    return out
def darken_top_v6(fr, times, t0, t1, ymax=860, k=0.5, fade=0.12):
    g = np.clip(1 - np.linspace(1, 0, ymax) ** 1.6 * k, 0, 1).astype(np.float32); out = []
    for f, t in zip(fr, times):
        w = min(np.clip((t - t0) / fade, 0, 1), np.clip((t1 - t) / fade, 0, 1))
        if w <= 0: out.append(f); continue
        f = f.astype(np.float32); f[:ymax] *= (1 - (1 - g) * w)[:, None, None]; out.append(np.clip(f, 0, 255).astype(np.uint8))
    return out

# ---- canvas-space type (for perspective planes and footage-in-type) ----
def draw_type_c(el, t, cw, ch, S=2):
    """same as draw_type but on a cw x ch canvas (returns float32 RGBA cw x ch)."""
    oW, oH = V.W, V.H
    try:
        V.W, V.H = cw, ch; return draw_type(el, t, S)
    finally:
        V.W, V.H = oW, oH
def base_clip(tag, src, si, sp, n=35):
    p = f'/tmp/ose6/tests/base_{tag}.mp4'
    if not os.path.exists(p): subprocess.run(build6.shot_cmd('t' + tag, 0, n, src, si, sp, 1.0, None, p), check=True)
    return V.load(p)
S4C_TIMES = [(472 + i) / 30 for i in range(35)]

def opt_B(save=True):
    """B architectural: on the wide OSE court (real 0.5x) the edges of the black wall band trace themselves in light, SPAIN rises
    out of the floor line on that wall in true perspective (players and the hoop stanchion stay in front); TEAM TOURS on the parquet."""
    sys.path.insert(0, '/tmp/ose4/scripts'); import testC
    fr = base_clip('B', 'G4384', 9.0, 0.5); times = S4C_TIMES; m = V.person_masks(fr, f'{MASKS}/optB.npz'); ref = 17
    Hs, st = V.track(fr, ref, [(0, 0), (1080, 0), (1080, 1150), (0, 1150)], m); print('B track min/med', min(st), int(np.median(st)))
    band = np.float32([[0, 634], [1080, 614], [1080, 905], [0, 1030]])
    CW, CH = 1860, 600
    el = dict(text='SPAIN', font='c8', size=610, color=WHITE, x=CW / 2, y=CH - 0.70 * 610 - 44, track=0.02, t0=S_T - 0.02, stagger=0.04, dur=0.26, reveal='slide', sweep=(16.15, 0.5))
    stanchion = np.int32([[276, 640], [314, 640], [314, 805], [348, 812], [348, 1034], [272, 1034], [276, 805]])
    l_top = (band[0], band[1]); l_bot = (band[3], band[2])
    Mc = cv2.getPerspectiveTransform(np.float32([[0, 0], [CW, 0], [CW, CH], [0, CH]]), band)
    out = []
    for i, (f, t) in enumerate(zip(fr, times)):
        Hi = np.linalg.inv(Hs[i]); F = f.astype(np.float32) / 255
        occ = V.refine(f, m[i]); st_m = np.zeros((V.H, V.W), np.uint8)
        cv2.fillPoly(st_m, [np.int32(cv2.perspectiveTransform(stanchion.reshape(-1, 1, 2).astype(np.float32), Hi)[:, 0])], 255)
        occ = np.maximum(occ, cv2.GaussianBlur(st_m.astype(np.float32) / 255, (0, 0), 1.5))
        a = draw_type_c(el, t, CW, CH); A = cv2.warpPerspective(a, Hi @ Mc, (V.W, V.H), flags=cv2.INTER_LINEAR)
        k = A[..., 3] * (1 - occ) * 0.97
        lum = cv2.GaussianBlur(F.mean(2), (0, 0), 1.2); hp = lum - cv2.GaussianBlur(lum, (0, 0), 6)
        col = np.clip(A[..., :3] * (1 + (hp * 0.5)[..., None]), 0, 1)
        F = F * (1 - k[..., None]) + col * k[..., None]
        # light tracing the wall's own edges (left->right on top, right->left at the floor), then settling to a thin line
        p = eout((t - 15.70) / 0.30); fade = 1 - 0.65 * ease((t - 16.25) / 0.4)
        if p > 0:
            L = np.zeros((V.H, V.W), np.float32)
            for (q0, q1), rev in ((l_top, False), (l_bot, True)):
                a0, a1 = (q1, q0) if rev else (q0, q1); e = a0 + (a1 - a0) * p
                pts = cv2.perspectiveTransform(np.float32([a0, e]).reshape(-1, 1, 2), Hi)[:, 0]
                cv2.line(L, tuple(np.int32(pts[0] * 4)), tuple(np.int32(pts[1] * 4)), 1.0, 12, cv2.LINE_AA, shift=2)
            glow = cv2.GaussianBlur(L, (0, 0), 9) * 1.6; LL = np.clip(L + glow, 0, 1) * (1 - occ) * fade
            F = F * (1 - LL[..., None]) + np.float32(ORANGE)[None, None] / 255 * LL[..., None]
        out.append((np.clip(F, 0, 1) * 255).astype(np.uint8))
    # TEAM TOURS painted on the parquet (court homography from the court's own lines, testC)
    lines = [dict(text='TEAM TOURS', size=150, weight=800, color=ORANGE, gap_px=60, times=[T('A03', 9) - 0.02, T('A03', 10) - 0.02], lh=0.95)]
    layer, boxes = V.render_lines(lines); asp = layer.shape[0] / layer.shape[1]
    quad = testC.plane_quad((150.0, 1810.0), 7.4, 7.4 * asp); print('B floor quad', np.round(quad).tolist())
    Hf, _ = V.track(fr, ref, [(0, 1050), (1080, 1050), (1080, 1920), (0, 1920)], m)
    out, _ = V.composite(out, m, Hf, layer, boxes, quad, times, dict(anim='rise', anim_dur=0.18, floor=True, texture=0.6, soft=0.7, opacity=0.92, fade_out=[17.5, 17.6]))
    if save: V.save(out, f'{OUT}/fx_s4c_B.mp4'); sheet(out, 's4c_B', [0, 3, 6, 10, 15, 20, 27, 34])
    return out

def opt_C(save=True):
    """C cinematic brand reveal: the training footage plays INSIDE a giant SPAIN (frame outside darkened to navy), TEAM TOURS completes
    on the beat (16.02), then the letters open up into the full real footage for the cut."""
    fr = base_clip('C', 'G4356', 1.55, 1.0); times = S4C_TIMES
    el = dict(text='SPAIN', font='c8', size=560, color=(255, 255, 255), x=540, y=1080, track=0.015, t0=S_T - 0.03, stagger=0.035, dur=0.22, reveal='slide')
    el2 = [dict(text='TEAM', font='c8', size=128, color=WHITE, x=530, y=1520, align='right', track=0.06, t0=T('A03', 9) - 0.03, stagger=0.02, dur=0.2, reveal='slide'),
           dict(text='TOURS', font='c8', size=128, color=ORANGE, x=550, y=1520, align='left', track=0.06, t0=T('A03', 10) - 0.03, stagger=0.02, dur=0.2, reveal='slide')]
    navy = np.float32(NAVY) / 255; out = []
    for i, (f, t) in enumerate(zip(fr, times)):
        F = f.astype(np.float32) / 255
        a = draw_type(el, t)[..., 3]
        sc = 1.06 - 0.06 * ease((t - S_T) / 0.9)                     # type settles (the footage itself is never zoomed)
        open_p = ease((t - 16.62) / 0.26); sc *= 1 + 5.0 * open_p ** 2
        M = cv2.getRotationMatrix2D((540, 1215), 0, sc); a = cv2.warpAffine(a, M, (V.W, V.H))
        a = np.maximum(a, open_p)                                     # letters open into the full frame
        dark = F * 0.22 + navy * 0.5
        inside = np.clip(F * 1.18 + 0.04, 0, 1)
        F2 = dark * (1 - a[..., None]) + inside * a[..., None]
        edge = np.clip(cv2.dilate(a, np.ones((5, 5), np.uint8)) - a, 0, 1) * 0.75 * (1 - open_p)
        F2 = F2 * (1 - edge[..., None]) + edge[..., None]
        # thin orange rule under SPAIN + subtitle-free TEAM TOURS
        for e2 in el2:
            b = draw_type(e2, t); k = b[..., 3] * (1 - open_p); F2 = F2 * (1 - k[..., None]) + b[..., :3] * k[..., None]
        rp = eout((t - (T('A03', 9) - 0.1)) / 0.35) * (1 - open_p)
        if rp > 0: F2[1495:1501, int(540 - 300 * rp):int(540 + 300 * rp)] = np.float32(ORANGE) / 255
        out.append((np.clip(F2, 0, 1) * 255).astype(np.uint8))
    if save: V.save(out, f'{OUT}/fx_s4c_C.mp4'); sheet(out, 's4c_C', [0, 3, 6, 10, 15, 20, 27, 34])
    return out

def opt_D(save=True):
    """D editorial: a real frame of a drive to the rim (G4368) as sports photography: player cut out sharp in front, giant SPAIN between
    him and the softened gym, TEAM TOURS between thin rules; slow 2.5D parallax (layers move at different rates)."""
    fr = base_clip('D', 'G4368', 2.30, 1.0); times = S4C_TIMES
    ph = fr[6]; m = V.person_masks([ph], f'{MASKS}/optD.npz')[0]; occ = V.refine(ph, m)
    bg = cv2.GaussianBlur(ph, (0, 0), 7).astype(np.float32) / 255; bg = bg * 0.42 + np.float32(NAVY) / 255 * 0.32
    fg = ph.astype(np.float32) / 255
    el = dict(text='SPAIN', font='c8', size=420, color=WHITE, x=540, y=600, track=0.0, t0=S_T - 0.03, stagger=0.04, dur=0.26, reveal='slide')
    el2 = dict(text='TEAM TOURS', font='c8', size=110, color=ORANGE, x=540, y=1500, track=0.18, t0=T('A03', 9) - 0.03, stagger=0.025, dur=0.2, reveal='wipe')
    el3 = dict(text='E2A  \u00d7  OSE BARCELONA', font='s6', size=34, color=WHITE, x=540, y=1640, track=0.3, t0=T('A03', 10), stagger=0.0, dur=0.3, reveal='fade')
    out = []
    for i, t in enumerate(times):
        u = (t - times[0]) / (times[-1] - times[0])
        def sc(img, s, dy=0):
            M = cv2.getRotationMatrix2D((540, 960), 0, s); M[1, 2] += dy; return cv2.warpAffine(img, M, (V.W, V.H), borderMode=cv2.BORDER_REFLECT)
        B = sc(bg, 1.02 + 0.015 * u); Fg = sc(fg, 1.00 + 0.05 * u, -10 * u); Oc = sc(occ, 1.00 + 0.05 * u, -10 * u)
        a = draw_type(el, t); A = sc(a, 1.0 + 0.025 * u)
        X = B * (1 - A[..., 3:4]) + A[..., :3] * A[..., 3:4]
        X = X * (1 - Oc[..., None]) + Fg * Oc[..., None]
        for e in (el2, el3):
            b = draw_type(e, t); X = X * (1 - b[..., 3:4]) + b[..., :3] * b[..., 3:4]
        rp = eout((t - (T('A03', 9) - 0.12)) / 0.4)
        for yy in (1478, 1606):
            if rp > 0: X[yy:yy + 3, int(540 - 330 * rp):int(540 + 330 * rp)] = np.float32(WHITE) / 255 * 0.85
        out.append((np.clip(X, 0, 1) * 255).astype(np.uint8))
    if save: V.save(out, f'{OUT}/fx_s4c_D.mp4'); sheet(out, 's4c_D', [0, 3, 6, 10, 15, 20, 27, 34])
    return out

# ---------- gym-architecture type: light traces the wall band's edges, then the type rises out of the floor line ----------
def wall_type(fr, times, m, Hs, band, els, CW, CH, occluders=(), line_t0=None, line_dur=0.3, line_fade=None, opacity=0.97):
    Mc = cv2.getPerspectiveTransform(np.float32([[0, 0], [CW, 0], [CW, CH], [0, CH]]), np.float32(band))
    l_top = (np.float32(band[0]), np.float32(band[1])); l_bot = (np.float32(band[3]), np.float32(band[2])); out = []
    for i, (f, t) in enumerate(zip(fr, times)):
        Hi = np.linalg.inv(Hs[i]); F = f.astype(np.float32) / 255; occ = V.refine(f, m[i])
        for poly in occluders:
            st_m = np.zeros((V.H, V.W), np.uint8)
            cv2.fillPoly(st_m, [np.int32(cv2.perspectiveTransform(np.float32(poly).reshape(-1, 1, 2), Hi)[:, 0])], 255)
            occ = np.maximum(occ, cv2.GaussianBlur(st_m.astype(np.float32) / 255, (0, 0), 1.5))
        for el in els:
            a = draw_type_c(el, t, CW, CH)
            if a[..., 3].max() <= 0: continue
            A = cv2.warpPerspective(a, Hi @ Mc, (V.W, V.H), flags=cv2.INTER_LINEAR); k = A[..., 3] * (1 - occ) * opacity
            lum = cv2.GaussianBlur(F.mean(2), (0, 0), 1.2); hp = lum - cv2.GaussianBlur(lum, (0, 0), 6)
            col = np.clip(A[..., :3] * (1 + (hp * 0.5)[..., None]), 0, 1); F = F * (1 - k[..., None]) + col * k[..., None]
        if line_t0 is not None:
            p = eout((t - line_t0) / line_dur); fade = 1 - 0.65 * ease((t - line_fade[0]) / line_fade[1]) if line_fade else 1.0
            if p > 0:
                L = np.zeros((V.H, V.W), np.float32)
                for (q0, q1), rev in ((l_top, False), (l_bot, True)):
                    a0, a1 = (q1, q0) if rev else (q0, q1); e = a0 + (a1 - a0) * p
                    pts = cv2.perspectiveTransform(np.float32([a0, e]).reshape(-1, 1, 2), Hi)[:, 0]
                    cv2.line(L, tuple(np.int32(pts[0] * 4)), tuple(np.int32(pts[1] * 4)), 1.0, 12, cv2.LINE_AA, shift=2)
                glow = cv2.GaussianBlur(L, (0, 0), 9) * 1.6; LL = np.clip(L + glow, 0, 1) * (1 - occ) * fade
                F = F * (1 - LL[..., None]) + np.float32(ORANGE)[None, None] / 255 * LL[..., None]
        out.append((np.clip(F, 0, 1) * 255).astype(np.uint8))
    return out

def roto_reveal(fr_in, sid_out, n=7, direction=1):
    """V005 transition: the incoming shot appears BEHIND the outgoing players (outgoing footage continues n frames), then they dissolve."""
    s, a, b, src, si, sp, z, c, note = SH[sid_out]; tmp = f'/tmp/ose6/tmp/ext_{sid_out}_{n}.mp4'
    subprocess.run(build6.shot_cmd(sid_out, 0, n, src, si + (b - a) / 30 * sp, sp, z, c, tmp), check=True); xo = V.load(tmp)
    mo = V.person_masks(xo, f'{MASKS}/cont_{sid_out}.npz'); out = list(fr_in); xs = np.arange(V.W, dtype=np.float32)
    for k in range(n):
        p = (k + 1) / (n + 1); p = p * p * (3 - 2 * p)
        edge = (p * 1.3 - 0.15) * V.W; S = np.clip((xs - (V.W - edge) if direction < 0 else edge - xs) / 90 + 0.5, 0, 1)[None, :, None]
        per = V.refine(xo[k], mo[k])[..., None] * (1.0 if k < n - 2 else (0.45 if k == n - 2 else 0.0))
        Y = fr_in[k].astype(np.float32); X = xo[k].astype(np.float32); bg = Y * S + X * (1 - S)
        out[k] = np.clip(bg * (1 - per) + X * per, 0, 255).astype(np.uint8)
    return out

def fx_s1b():
    """E2A PRESENTS built into the black wall band of the OSE court (players and stanchion in front), on the two intro accents."""
    sid = 's1b'; fr, times, a = shot(sid); m = masks(sid, fr); ref = 16
    Hs, st = V.track(fr, ref, [(0, 0), (1080, 0), (1080, 1150), (0, 1150)], m); print(sid, 'wall track min/med', min(st), int(np.median(st)))
    band = [[0, 553], [1080, 537], [1080, 832], [0, 930]]; CW, CH = 1860, 560
    els = [dict(text='E2A', font='c8', size=520, color=WHITE, x=470, y=CH - 0.70 * 520 - 40, track=0.02, t0=1.29, stagger=0.045, dur=0.24, reveal='slide'),
           dict(text='PRESENTS', font='c7', size=150, color=ORANGE, x=900, y=CH - 0.70 * 150 - 46, align='left', track=0.22, t0=1.47, stagger=0.018, dur=0.2, reveal='slide')]
    stanchion = [[378, 560], [404, 560], [404, 760], [432, 768], [432, 930], [372, 930], [378, 760]]
    out = wall_type(fr, times, m, Hs, band, els, CW, CH, occluders=[stanchion], line_t0=1.02, line_dur=0.3, line_fade=(1.5, 0.35))
    out = roto_reveal(out, 's1a', 7, 1)
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid, [0, 4, 8, 12, 16, 20, 26, 32])

def fx_s4c():
    out = opt_B(save=False); V.save(out, f'{OUT}/fx_s4c.mp4'); sheet(out, 's4c', [0, 3, 6, 10, 15, 20, 27, 34])

def fx_s2a():
    """V005 kept: WHAT IF / YOUR / TEAM behind Alfred (his head occludes the base of TEAM; face never covered), now in Barlow."""
    sid = 's2a'; fr, times, a = shot(sid); m = masks(sid, fr)
    fr = darken_top_v6(fr, times, 2.56, 4.62, ymax=980, k=0.55, fade=0.2)
    lines = [dict(text='WHAT IF', size=64, weight=700, color=WHITE, track=0.24, gap_px=36, times=[T('A01', 0), T('A01', 1)], lh=1.1, gap=4),
             dict(text='YOUR', size=190, weight=800, color=WHITE, times=[T('A01', 2)], lh=0.9),
             dict(text='TEAM', size=330, weight=800, color=ORANGE, times=[T('A01', 3)], lh=0.9)]
    layer, boxes = V.render_lines(lines); w, h = layer.shape[1] / 2, layer.shape[0] / 2; x0, y0 = 540 - w / 2, 905 - h
    quad = [[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h]]
    out, _ = V.composite(fr, m, [np.eye(3)] * len(fr), layer, boxes, quad, times, dict(anim='rise', anim_dur=0.2, fade_out=[4.42, 4.62], soft=0.5, opacity=1.0))
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid, [0, 6, 12, 20, 30, 45, 60, 82])

def fx_s3c():
    sid = 's3c'; fr, times, a = shot(sid); m = masks(sid, fr); ref = 14
    lines = [dict(text='FACE NEW', size=118, weight=800, color=INK, times=[T('A02', 12), T('A02', 13)], lh=0.95),
             dict(text='OPPONENTS', size=164, weight=800, color=INK, times=[T('A02', 14)], lh=0.95)]
    quad = json.load(open(f'{SHEETS}/quad_s3c.json'))
    Hs, st = V.track(fr, ref, [(0, 300), (1080, 300), (1080, 1920), (0, 1920)], m); print(sid, 'floor track', min(st), int(np.median(st)))
    layer, boxes = V.render_lines(lines)
    out, _ = V.composite(fr, m, Hs, layer, boxes, quad, times, dict(anim='rise', anim_dur=0.18, fade_out=[10.83, 10.98], floor=True, texture=0.6, soft=0.7, opacity=0.9))
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid)

def fx_s3e():
    sid = 's3e'; fr, times, a = shot(sid); m = masks(sid, fr)
    lines = [dict(text='BASKETBALL', size=150, weight=800, color=WHITE, times=[12.02], lh=0.92),
             dict(text='CULTURE', size=220, weight=800, color=ORANGE, times=[T('A02', 20)], lh=0.92)]
    layer, boxes = V.render_lines(lines); w, h = layer.shape[1] / 2 * 0.92, layer.shape[0] / 2 * 0.92
    x0, y0 = 540 - w / 2, 1000 - h; quad = [[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h]]
    Hs, st = V.track(fr, 16, [(0, 250), (1080, 250), (1080, 900), (0, 900)], m); print(sid, 'wall track', min(st), int(np.median(st)))
    out, _ = V.composite(fr, m, Hs, layer, boxes, quad, times, dict(anim='rise', anim_dur=0.2, fade_out=[12.96, 13.1], soft=0.6, opacity=0.97))
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid)

def fx_s5c():
    fr, times, a = shot('s5c'); out = roto_reveal(fr, 's5b', 7, -1); V.save(out, f'{OUT}/fx_s5c.mp4'); sheet(out, 's5c', [0, 1, 2, 3, 4, 5, 6, 8])

def fx_s7c():
    """Speed ramp on sports B-roll only: real 1.0x through the gather, easing into real 0.5x (59.94p frames) for the take-off."""
    import srcs
    s, a, b, src, si, sp, z, c, note = SH['s7c']; n = b - a
    kt = [0.0, 0.18, 0.42, n / 30]; ks = [1.0, 1.0, 0.5, 0.5]
    tt = (np.arange(n) + 0.5) / 30; spd = np.interp(tt, kt, ks); s_rel = np.concatenate([[0], np.cumsum(spd[:-1] / 30)])
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{si - 0.10:.4f}', '-t', f'{s_rel[-1] + 0.3:.3f}', '-i', srcs.path(src),
                          '-vf', f'scale=1080:1920:flags=lanczos,lut3d=/tmp/ose2/grade/{src}.cube', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3); idx = np.minimum(np.round(s_rel * 59.94).astype(int), len(F) - 1)
    out = [F[i] for i in idx]; V.save(out, f'{OUT}/fx_s7c.mp4'); sheet(out, 's7c'); print('s7c ramp src span', round(float(s_rel[-1]), 3), 'last idx', idx[-1], 'of', len(F))

# ---------- S2b: court lines light up -> the free-throw circle lifts into a minimal globe -> route over the horizon to BARCELONA
#            -> the globe sinks back into the court. Natural Earth land/countries (world-atlas 2.0.2, ISC). No origin shown or named.
def topo_rings(path, obj, ids=None):
    d = json.load(open(path)); sc, tr = d['transform']['scale'], d['transform']['translate']; arcs = []
    for a in d['arcs']:
        x = y = 0; pts = []
        for dx, dy in a: x += dx; y += dy; pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
        arcs.append(np.array(pts))
    def ring(idx):
        out = []
        for k in idx:
            p = arcs[k] if k >= 0 else arcs[~k][::-1]; out.append(p if not out else p[1:])
        return np.concatenate(out)
    rings = []
    for g in d['objects'][obj]['geometries']:
        if ids is not None and str(g.get('id')) not in ids: continue
        polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']] if g['type'] == 'Polygon' else []
        for poly in polys:
            for r in poly: rings.append(ring(r))
    return rings
WA = '/tmp/ose6/dl/wa/package'
def ortho(lonlat, lon0, lat0):
    lo, la = np.radians(lonlat[:, 0] - lon0), np.radians(lonlat[:, 1]); p0 = np.radians(lat0)
    x = np.cos(la) * np.sin(lo); y = np.cos(p0) * np.sin(la) - np.sin(p0) * np.cos(la) * np.cos(lo)
    z = np.sin(p0) * np.sin(la) + np.cos(p0) * np.cos(la) * np.cos(lo); return x, y, z
def slerp_path(a, b, n=120):
    def v(ll): lo, la = np.radians(ll); return np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    A, B = v(a), v(b); om = np.arccos(np.clip(A @ B, -1, 1)); t = np.linspace(0, 1, n)[:, None]
    P = (np.sin((1 - t) * om) * A + np.sin(t * om) * B) / np.sin(om)
    return np.column_stack([np.degrees(np.arctan2(P[:, 1], P[:, 0])), np.degrees(np.arcsin(P[:, 2]))])
BCN = (2.17, 41.39)
def globe_layer(lon0, lat0, R, cx, cy, sy, LAND, SPAIN, arc_p, pin_p, lab_p, S=2):
    """RGBA float (full res) of the globe drawn at centre (cx,cy), radius R, vertical squash sy (1 = sphere, <1 = lying on the floor)."""
    img = Image.new('RGBA', (V.W * S, V.H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    def P(x, y): return (cx + x * R) * S, (cy - y * R * sy) * S
    # disc + graticule
    d.ellipse([(cx - R) * S, (cy - R * sy) * S, (cx + R) * S, (cy + R * sy) * S], fill=(11, 28, 61, 150), outline=(246, 246, 244, 170), width=int(2.2 * S))
    for lat in range(-60, 90, 30):
        ll = np.column_stack([np.arange(-180, 181, 3), np.full(121, lat)]); x, y, z = ortho(ll, lon0, lat0); vis = z > 0
        for k in range(len(x) - 1):
            if vis[k] and vis[k + 1]: d.line([P(x[k], y[k]), P(x[k + 1], y[k + 1])], fill=(246, 246, 244, 34), width=S)
    for lon in range(-180, 180, 30):
        ll = np.column_stack([np.full(61, lon), np.linspace(-90, 90, 61)]); x, y, z = ortho(ll, lon0, lat0); vis = z > 0
        for k in range(len(x) - 1):
            if vis[k] and vis[k + 1]: d.line([P(x[k], y[k]), P(x[k + 1], y[k + 1])], fill=(246, 246, 244, 34), width=S)
    for rings, fill, line in ((LAND, (246, 246, 244, 60), (246, 246, 244, 175)), (SPAIN, ORANGE + (200,), ORANGE + (255,))):
        for r in rings:
            x, y, z = ortho(r, lon0, lat0)
            if (z > 0).sum() < 2: continue
            nrm = np.sqrt(x ** 2 + y ** 2) + 1e-9; xx = np.where(z > 0, x, x / nrm); yy = np.where(z > 0, y, y / nrm)   # hidden points onto the limb
            pts = [P(a, b) for a, b in zip(xx, yy)]
            d.polygon(pts, fill=fill)
            for k in range(len(pts) - 1):
                if z[k] > 0 and z[k + 1] > 0: d.line([pts[k], pts[k + 1]], fill=line, width=int(1.3 * S))
    # route: from beyond the horizon (no origin), lifted great-circle arc, visible part only
    if arc_p > 0:                      # route arrives from off the globe (from "far away", no origin on the map) and lands on Barcelona
        x, y, z = ortho(np.array([BCN]), lon0, lat0); px, py = P(x[0], y[0])
        s0 = np.float32(P(-1.55, 1.30)); c0 = np.float32(P(-0.75, 1.55)); e0 = np.float32((px, py))
        tt = np.linspace(0, 1, 90)[:, None]; B = (1 - tt) ** 2 * s0 + 2 * (1 - tt) * tt * c0 + tt ** 2 * e0
        k1 = max(1, int(arc_p * (len(B) - 1)))
        for k in range(k1):
            al = int(255 * min(1.0, (k + 8) / 30))
            d.line([tuple(B[k]), tuple(B[k + 1])], fill=ORANGE + (al,), width=int(4 * S))
        hx, hy = B[k1]; d.ellipse([hx - 9 * S, hy - 9 * S, hx + 9 * S, hy + 9 * S], fill=(255, 236, 210, 255))
    if pin_p > 0:
        x, y, z = ortho(np.array([BCN]), lon0, lat0); px, py = P(x[0], y[0]); e = eout(pin_p)
        for rr, al in ((26 * (0.6 + 0.8 * e), int(120 * (1 - e) + 40)), (10, 255)):
            d.ellipse([px - rr * S, py - rr * S, px + rr * S, py + rr * S], outline=ORANGE + (al,), width=int(3 * S)) if rr > 12 else d.ellipse([px - rr * S, py - rr * S, px + rr * S, py + rr * S], fill=ORANGE + (255,), outline=(255, 255, 255, 255), width=int(2 * S))
        if lab_p > 0:
            f = ImageFont.truetype(FONTS['c8'], 64 * S); f2 = ImageFont.truetype(FONTS['s6'], 26 * S)
            tx, ty = px + 30 * S, py - 66 * S
            lab = Image.new('RGBA', img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lab)
            dl.text((tx, ty), 'BARCELONA', font=f, fill=(255, 255, 255, 255)); dl.text((tx + 3 * S, ty + 68 * S), 'S P A I N', font=f2, fill=ORANGE + (255,))
            a = np.asarray(lab).astype(np.float32); ww = int(tx + 420 * S); ramp = np.clip((tx + eout(lab_p) * 440 * S - np.arange(img.size[0])) / (30 * S), 0, 1)
            a[..., 3] *= ramp[None, :]; img.alpha_composite(Image.fromarray(a.astype(np.uint8)))
    return np.asarray(img.resize((V.W, V.H), Image.LANCZOS)).astype(np.float32) / 255

def fx_s2b():
    sid = 's2b'; fr, times, a = shot(sid); m = masks(sid, fr)
    LAND = topo_rings(f'{WA}/land-50m.json', 'land'); SPAIN = topo_rings(f'{WA}/countries-50m.json', 'countries', {'724'})
    SPAIN = [r for r in SPAIN if (r[:, 0].min() > -10) and (r[:, 1].min() > 35)]            # mainland + Balearics only
    floor = np.zeros((V.H, V.W), np.uint8); cv2.fillPoly(floor, [np.int32([[0, 735], [1080, 612], [1080, 1920], [0, 1920]])], 1)
    E0 = (420, 1125, 400, 0.72)            # free-throw circle as seen on the floor: centre x,y, radius, vertical squash
    G = (540, 990, 330, 1.0)               # globe standing up
    navy = np.float32(NAVY) / 255; out = []
    for i, (f, t) in enumerate(zip(fr, times)):
        F = f.astype(np.float32) / 255; occ = V.refine(f, m[i])
        up = ease((t - 5.55) / 0.40) * (1 - ease((t - 7.00) / 0.40))           # globe standing (1) vs lying in the court (0)
        bg = ease((t - 5.52) / 0.30) * (1 - ease((t - 7.02) / 0.36))           # cartographic backdrop
        glow = ease((t - 5.36) / 0.18) * (1 - 0.75 * bg) * (1 - ease((t - 7.25) / 0.2))
        # real court lines light up (per-frame: dark painted lines on the floor, players excluded)
        g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY); lines = ((g < 78) & (floor > 0)).astype(np.float32) * (1 - occ)
        lines = cv2.morphologyEx(lines, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        if glow > 0:
            L = np.clip(lines + cv2.GaussianBlur(lines, (0, 0), 7) * 2.2, 0, 1) * glow
            F = F * (1 - L[..., None] * 0.85) + np.float32(ORANGE)[None, None] / 255 * L[..., None] * 0.85 + L[..., None] * 0.12
        if bg > 0:
            B = cv2.GaussianBlur(F, (0, 0), 3) * 0.30 + navy * 0.42; F = F * (1 - bg) + B * bg
        if up > 0 or (5.5 < t < 7.45):
            k = up; cx = E0[0] + (G[0] - E0[0]) * k; cy = E0[1] + (G[1] - E0[1]) * k; R = E0[2] + (G[2] - E0[2]) * k; sy = E0[3] + (G[3] - E0[3]) * k
            q = ease((t - 5.6) / 1.2); lon0 = 46 - 36 * q; lat0 = 22 + 14 * q
            arc_p = eout((t - 5.95) / 0.70); pin_p = np.clip((t - 6.55) / 0.35, 0, 1); lab_p = np.clip((t - 6.62) / 0.3, 0, 1)
            al = ease((t - 5.55) / 0.15) * (1 - ease((t - 7.22) / 0.22))
            Gl = globe_layer(lon0, lat0, R, cx, cy, sy, LAND, SPAIN, arc_p, pin_p, lab_p)
            kk = Gl[..., 3] * al
            if up < 0.5: kk = kk * (1 - occ)                                      # lying in the court: players walk over it
            F = F * (1 - kk[..., None]) + Gl[..., :3] * kk[..., None]
        out.append((np.clip(F, 0, 1) * 255).astype(np.uint8))
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid, [2, 8, 14, 22, 32, 42, 52, 60])

# ---------- S6b: the whiteboard comes alive (drawn in marker on the privacy-blurred names column, board plane tracked, players in front)
#            half court -> five positions -> a coherent give-and-go: 1 passes to 2, cuts through the lane, gets it back at the rim.
def fx_s6b():
    sid = 's6b'; _, a, b, *_ = SH[sid]; fr = V.load('/tmp/ose6/pic/board_s6b.mp4'); times = [(a + i) / 30 for i in range(len(fr))]
    m = V.person_masks(fr, '/tmp/ose6/fx/s6b/mask.npz'); ref = 21
    Hs, st = V.track(fr, ref, [(0, 0), (1080, 0), (1080, 1450), (0, 1450)], m); print(sid, 'board track min/med', min(st), int(np.median(st)))
    X0, Y0, Wd, Hd = 640, 770, 400, 240
    def P_(x, y): return (X0 + x * Wd, Y0 + (1 - y) * Hd)            # y = 0 at the baseline (top of the board drawing = far court)
    th = np.linspace
    court = [[P_(0.0, 0.0), P_(1.0, 0.0)],                                                       # baseline
             [P_(0.36, 0.0), P_(0.36, 0.55), P_(0.64, 0.55), P_(0.64, 0.0)],                    # lane
             [P_(0.5 + 0.14 * np.cos(t), 0.55 + 0.2 * np.sin(t)) for t in th(0, np.pi, 30)],     # free-throw circle
             [P_(0.5 + 0.46 * np.cos(t), 0.10 + 0.70 * np.sin(t)) for t in th(0.0, np.pi, 60)],  # 3-point arc
             [P_(0.5 + 0.035 * np.cos(t), 0.10 + 0.055 * np.sin(t)) for t in th(0, 2 * np.pi, 24)]]
    POS = {1: (0.50, 0.93), 2: (0.90, 0.60), 3: (0.10, 0.60), 4: (0.95, 0.10), 5: (0.30, 0.28)}
    def bez(p0, p1, p2, n=30):
        t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * np.float32(p0) + 2 * (1 - t) * t * np.float32(p1) + t ** 2 * np.float32(p2)
    acts = [dict(pts=bez(P_(0.50, 0.90), P_(0.72, 0.86), P_(0.87, 0.64)), t0=22.80, t1=22.98, dash=True),     # pass 1 -> 2
            dict(pts=bez(P_(0.50, 0.88), P_(0.62, 0.55), P_(0.53, 0.16)), t0=22.98, t1=23.20, dash=False),    # cut 1 -> rim
            dict(pts=bez(P_(0.87, 0.57), P_(0.75, 0.30), P_(0.56, 0.17)), t0=23.20, t1=23.36, dash=True)]     # pass 2 -> 1 (give-and-go)
    INKC = np.float32((24, 30, 46)) / 255; ORC = np.float32((226, 104, 12)) / 255
    tc0, tc1 = 22.06, 22.62; L = [np.sum(np.linalg.norm(np.diff(np.float32(s), axis=0), axis=1)) for s in court]; tot = sum(L)
    fnum = ImageFont.truetype(FONTS['c8'], 15 * 8)
    out = []
    for i, f in enumerate(fr):
        t = times[i]; Mr = np.linalg.inv(Hs[i]); SS = 8
        A = np.zeros((V.H * 2, V.W * 2), np.uint8); O = np.zeros((V.H * 2, V.W * 2), np.uint8)
        def poly(arr, img, n_frac=1.0, width=11, dash=False):
            pts = cv2.perspectiveTransform(np.float32(arr).reshape(-1, 1, 2), Mr)[:, 0]
            seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)]); n = int(np.searchsorted(cum, n_frac * cum[-1])) + 1
            pp = np.int32(pts[:max(2, n)] * SS)
            if not dash: cv2.polylines(img, [pp], False, 255, width, cv2.LINE_AA, shift=2)
            else:
                for k in range(0, len(pp) - 1, 3): cv2.line(img, tuple(pp[k]), tuple(pp[min(k + 1, len(pp) - 1)]), 255, width, cv2.LINE_AA, shift=2)
            return pts[:max(2, n)]
        p = eout((t - tc0) / (tc1 - tc0)); budget = p * tot
        for s_, l in zip(court, L):
            if budget <= 0: break
            poly(s_, A, min(budget, l) / l); budget -= l
        for k, (num, (x, y)) in enumerate(POS.items()):                                # O markers pop in 22.56-22.80
            q = eout((t - (22.56 + 0.05 * k)) / 0.12)
            if q <= 0: continue
            c = cv2.perspectiveTransform(np.float32([[P_(x, y)]]), Mr)[0, 0]
            cv2.circle(A, tuple(np.int32(c * SS)), int(15 * q * SS), 255, 10, cv2.LINE_AA, shift=3)
            if q > 0.6:
                im = Image.new('L', (40 * SS, 40 * SS), 0); ImageDraw.Draw(im).text((20 * SS, 20 * SS), str(num), font=fnum, fill=255, anchor='mm')
                g = cv2.resize(np.asarray(im), (40, 40), interpolation=cv2.INTER_AREA); x0, y0 = int(c[0] - 20), int(c[1] - 20)
                sub = cv2.resize(g, (80, 80)); A[y0 * 2:y0 * 2 + 80, x0 * 2:x0 * 2 + 80] = np.maximum(A[y0 * 2:y0 * 2 + 80, x0 * 2:x0 * 2 + 80], sub)
        for ac in acts:
            q = eout((t - ac['t0']) / (ac['t1'] - ac['t0']))
            if q <= 0: continue
            pts = poly(ac['pts'], O, q, 12, ac['dash'])
            if q > 0.35:                                                                # arrow head
                d = pts[-1] - pts[-3]; d /= np.linalg.norm(d) + 1e-6; nrm = np.array([-d[1], d[0]])
                hd = [pts[-1] + d * 4, pts[-1] - d * 13 + nrm * 8, pts[-1] - d * 13 - nrm * 8]
                cv2.fillPoly(O, [np.int32(np.float32(hd) * SS)], 255, cv2.LINE_AA, shift=3)
        a1 = cv2.resize(A, (V.W, V.H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        o1 = cv2.resize(O, (V.W, V.H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        occ = V.refine(f, m[i]); F = f.astype(np.float32) / 255
        k1 = (a1 * (1 - occ) * 0.92)[..., None]; k2 = (o1 * (1 - occ) * 0.95)[..., None]
        F = F * (1 - k1) + INKC * k1; F = F * (1 - k2) + ORC * k2
        out.append((np.clip(F, 0, 1) * 255).astype(np.uint8))
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid, [0, 6, 12, 18, 24, 30, 36, 42])

# ---------- S6c: "around your players": position rings appear under five real players (tracked), behind their feet
def fx_s6c():
    sid = 's6c'; fr, times, a = shot(sid); m = masks(sid, fr); ref = 2
    seeds = [(190, 800), (660, 960), (920, 900), (960, 1190), (110, 1050)]               # torsos of #71, #22, red right, grey, red left (ref frame)
    G = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in fr]; tracks = {k: {ref: np.float32(s)} for k, s in enumerate(seeds)}
    for direction in (1, -1):
        rng = range(ref + 1, len(fr)) if direction > 0 else range(ref - 1, -1, -1)
        for k in tracks:
            cur = tracks[k][ref].copy(); prev_i = ref
            for i in rng:
                pts = (cur + np.float32([(dx, dy) for dx in (-14, 0, 14) for dy in (-14, 0, 14)])).reshape(-1, 1, 2)
                nxt, stt, _ = cv2.calcOpticalFlowPyrLK(G[prev_i], G[i], pts, None, winSize=(31, 31), maxLevel=3)
                ok = stt[:, 0] == 1
                if ok.sum() >= 3: cur = cur + np.median((nxt - pts)[ok, 0], axis=0)
                tracks[k][i] = cur.copy(); prev_i = i
    out = []
    for i, (f, t) in enumerate(zip(fr, times)):
        F = f.astype(np.float32) / 255; occ = V.refine(f, m[i]); R = np.zeros((V.H * 2, V.W * 2), np.float32)
        for k in tracks:
            q = eout((t - (23.47 + 0.06 * k)) / 0.2) * (1 - ease((t - 24.32) / 0.16))
            if q <= 0: continue
            x, y = tracks[k][i]; col = (m[i][:, max(0, int(x) - 45):int(x) + 45] > 128)
            ys = np.where(col[int(y):int(y) + 520].any(1))[0]; fy = int(y) + (ys.max() if len(ys) else 300)
            cv2.ellipse(R, (int(x * 2), int((fy - 6) * 2)), (int(76 * (0.6 + 0.4 * q) * 2), int(28 * (0.6 + 0.4 * q) * 2)), 0, 0, 360, q, 7, cv2.LINE_AA)
        R = cv2.resize(R, (V.W, V.H), interpolation=cv2.INTER_AREA); glow = cv2.GaussianBlur(R, (0, 0), 6) * 1.2
        K = np.clip(R + glow * 0.6, 0, 1) * (1 - occ)
        F = F * (1 - K[..., None]) + np.float32(ORANGE)[None, None] / 255 * K[..., None]
        out.append((np.clip(F, 0, 1) * 255).astype(np.uint8))
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid, [0, 3, 6, 10, 14, 20, 26, 31])


if __name__ == '__main__':
    for name in sys.argv[1:]: globals()[f'fx_{name}']()
