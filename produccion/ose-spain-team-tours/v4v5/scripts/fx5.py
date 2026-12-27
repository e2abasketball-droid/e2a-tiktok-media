"""V005 Advanced Cinematic Motion: per-shot VFX on top of the common graded intermediates (/tmp/ose4/pic/<sid>.mp4).
Reuses the V003 compositor (v3fx): KLT+RANSAC plane tracking (people excluded), MediaPipe person mattes (guided-filter refined),
text rendered with per-word reveal on the spoken syllable, warped onto the plane with motion blur, people kept in front."""
import sys, os, json, numpy as np, cv2
sys.path.insert(0, '/tmp/ose2/v3'); sys.path.insert(0, '/tmp/ose4/scripts')
import v3fx as V, tl4
from PIL import Image, ImageDraw, ImageFont
P = '/tmp/ose4/pic'; OUT = '/tmp/ose4/pic5'; SHEETS = '/tmp/ose4/fx'
SH = {s[0]: s for s in tl4.shots()}
WORDS = json.load(open('/tmp/ose4/analysis/words_edit.json')); BY = {}
for w in WORDS: BY.setdefault(w['take'], []).append(w)
def T(tk, i): return BY[tk][i]['s']
ORANGE = (243, 130, 15); WHITE = (246, 246, 244); INK = (16, 16, 18)

def shot(sid):
    _, a, b, *_ = SH[sid]; fr = V.load(f'{P}/{sid}.mp4'); assert len(fr) == b - a
    return fr, [(a + i) / 30 for i in range(len(fr))], a
def masks(sid, fr): return V.person_masks(fr, f'/tmp/ose4/fx/masks/{sid}.npz')
def sheet(frames, name, idx=None):
    idx = idx if idx is not None else list(np.linspace(0, len(frames) - 1, 8).astype(int))
    cv2.imwrite(f'{SHEETS}/fx_{name}.jpg', cv2.cvtColor(np.hstack([cv2.resize(frames[i], (270, 480)) for i in idx]), cv2.COLOR_RGB2BGR))

def text_on_plane(sid, ref, region, lines, quad, cfg):
    fr, times, a = shot(sid); m = masks(sid, fr)
    Hs, st = V.track(fr, ref, region, m); print(sid, 'track inliers min/med', min(st), int(np.median(st)))
    layer, boxes = V.render_lines(lines)
    out, cs = V.composite(fr, m, Hs, layer, boxes, quad, times, cfg)
    return out, Hs, m, times

# ---------- S2a: WHAT IF / YOUR / TEAM behind Alfred (his hair occludes the base of TEAM; the face stays clear) ----------
def fx_s2a():
    sid = 's2a'; fr, times, a = shot(sid); m = masks(sid, fr)
    lines = [dict(text='WHAT IF', size=52, weight=700, color=WHITE, track=0.24, gap_px=36, times=[T('A01', 0), T('A01', 1)], lh=1.1, gap=4),
             dict(text='YOUR', size=150, weight=800, color=WHITE, times=[T('A01', 2)], lh=0.92),
             dict(text='TEAM', size=268, weight=800, color=ORANGE, times=[T('A01', 3)], lh=0.92)]
    layer, boxes = V.render_lines(lines)
    w, h = layer.shape[1] / 2, layer.shape[0] / 2; x0, y0 = 540 - w / 2, 905 - h          # base of TEAM sits behind the hair/forehead: the head occludes it, the face is never covered
    quad = [[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h]]
    Hs = [np.eye(3)] * len(fr)                                                                # locked-off camera
    cfg = dict(anim='rise', anim_dur=0.2, fade_out=[4.42, 4.62], soft=0.5, opacity=1.0)
    # soft top scrim so white type reads on the bright ceiling (drawn under the type, above the plate)
    out, _ = V.composite(fr, m, Hs, layer, boxes, quad, times, cfg)
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid, [0, 6, 12, 20, 30, 45, 60, 82])

# ---------- S2b: route from an unnamed origin -> BARCELONA marker -> becomes the real free-throw circle line ----------
def fx_s2b():
    sid = 's2b'; fr, times, a = shot(sid); m = masks(sid, fr); ref = 32
    Hs, st = V.track(fr, ref, [(0, 760), (1080, 760), (1080, 1920), (0, 1920)], m); print(sid, 'floor track inliers min/med', min(st), int(np.median(st)))
    f = fr[ref]; g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY); dark = (g < 70) & (m[ref] < 60)
    guide = np.float32([(774, 990), (850, 1080), (882, 1150), (870, 1240), (820, 1320), (720, 1385), (596, 1404), (426, 1402), (300, 1388), (213, 1366), (140, 1330), (99, 1295)])
    band = np.zeros(g.shape, np.uint8); cv2.polylines(band, [np.int32(guide)], False, 1, 44)
    pts = np.argwhere(dark & (band > 0))[:, ::-1].astype(np.float32)
    seg = np.diff(guide, axis=0); L = np.concatenate([[0], np.cumsum(np.linalg.norm(seg, axis=1))])
    def param(p):                       # arc-length parameter of the closest guide segment point
        best = (1e9, 0)
        for k in range(len(seg)):
            u = np.clip(np.dot(p - guide[k], seg[k]) / np.dot(seg[k], seg[k]), 0, 1); d = np.linalg.norm(p - (guide[k] + u * seg[k]))
            if d < best[0]: best = (d, L[k] + u * np.linalg.norm(seg[k]))
        return best[1]
    sp = np.array([param(p) for p in pts[::3]]); pp = pts[::3]
    bins = np.linspace(0, L[-1], 90); line = []
    for i in range(len(bins) - 1):
        s = pp[(sp >= bins[i]) & (sp < bins[i + 1])]
        if len(s) > 3: line.append(np.median(s, 0))
    line = np.float32(line); print(sid, 'court-line samples', len(line), 'from', len(pts), 'dark px')
    from scipy.ndimage import gaussian_filter1d
    line = np.stack([gaussian_filter1d(line[:, 0], 1.5, mode='nearest'), gaussian_filter1d(line[:, 1], 1.5, mode='nearest')], 1)
    P0 = line[0]
    route = V.bezier((-220, 700), (240, 360), tuple(P0), 160)
    t_r0, t_r1 = 5.38, 6.18; t_l0, t_l1 = 6.22, 7.10
    from scipy.ndimage import gaussian_filter1d as gf
    corners = None
    out = []
    font = ImageFont.truetype(V.FONT, 34); font.set_variation_by_axes([700])
    for i, frm in enumerate(fr):
        t = times[i]; Mr = np.linalg.inv(Hs[i])               # ref -> frame i
        A = np.zeros((V.H * 2, V.W * 2), np.uint8)               # 2x supersampled alpha of the orange graphics
        def proj(Q): return cv2.perspectiveTransform(np.float32(Q).reshape(-1, 1, 2), Mr)[:, 0]
        pr = np.clip((t - t_r0) / (t_r1 - t_r0), 0, 1); pr = 1 - (1 - pr) ** 2
        if pr > 0:
            e = proj([P0])[0]; p0 = np.float32((-60, 540)); p1 = np.float32((e[0] * 0.55, 300))
            R = V.bezier(tuple(p0), tuple(p1), tuple(e), 160); n = max(2, int(len(R) * pr)); on, off = 6, 4
            for k in range(n - 1):
                if (k % (on + off)) < on: cv2.line(A, tuple(np.int32(R[k] * 8)), tuple(np.int32(R[k + 1] * 8)), 255, 16, cv2.LINE_AA, shift=2)
            head = R[n - 1]; cv2.circle(A, tuple(np.int32(head * 8)), 7 * 8, 255, -1, cv2.LINE_AA, shift=2)
        pl = np.clip((t - t_l0) / (t_l1 - t_l0), 0, 1); pl = 1 - (1 - pl) ** 2
        G = np.zeros_like(A)
        if pl > 0:
            Lp = proj(line); n = max(2, int(len(Lp) * pl))
            cv2.polylines(G, [np.int32(Lp[:n] * 8)], False, 255, 26, cv2.LINE_AA, shift=2)
        mk = np.clip((t - t_r1) / 0.25, 0, 1)
        if mk > 0:
            c = proj([P0])[0]; r = 14 + 20 * (1 - (1 - mk) ** 3)
            cv2.circle(A, tuple(np.int32(c * 8)), int(r * 8), 255, 8, cv2.LINE_AA, shift=2)
            cv2.circle(A, tuple(np.int32(c * 8)), int(6 * 8), 255, -1, cv2.LINE_AA, shift=2)
        a1 = cv2.resize(A, (V.W, V.H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        g1 = cv2.resize(G, (V.W, V.H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        glow = cv2.GaussianBlur(g1, (0, 0), 9) * 0.9
        occ = V.refine(frm, m[i])
        fade = np.clip((7.467 - t) / 0.15, 0, 1)
        ka = np.clip(a1 * 0.95, 0, 1) * fade; kg = np.clip((g1 * 0.85 + glow * 0.5) * (1 - occ), 0, 1) * fade
        ff = frm.astype(np.float32) / 255; col = np.float32(ORANGE) / 255
        o = ff * (1 - ka[..., None]) + col * ka[..., None]
        o = o * (1 - kg[..., None] * 0.75) + np.clip(col * 1.15, 0, 1) * kg[..., None] * 0.75 + glow[..., None] * col * 0.25 * fade
        im = Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8))
        if mk > 0:                                               # BARCELONA label rides with the marker (screen-space type)
            d = ImageDraw.Draw(im, 'RGBA'); c = proj([P0])[0]; al = int(255 * min(1, mk * 1.4) * fade)
            txt = 'B A R C E L O N A'; tw = d.textlength(txt, font=font); tx, ty = c[0] - tw - 30, c[1] - 62
            d.text((tx + 2, ty + 3), txt, font=font, fill=(0, 0, 0, int(al * 0.55)))
            d.text((tx, ty), txt, font=font, fill=WHITE + (al,))
        out.append(np.asarray(im))
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid, [0, 10, 22, 27, 33, 40, 50, 63])

# ---------- S3c: FACE NEW / OPPONENTS painted on the parquet, players in front ----------
def fx_s3c():
    sid = 's3c'; fr, times, a = shot(sid); m = masks(sid, fr); ref = 14
    lines = [dict(text='FACE NEW', size=96, weight=800, color=INK, times=[T('A02', 12), T('A02', 13)], lh=0.95),
             dict(text='OPPONENTS', size=132, weight=800, color=INK, times=[T('A02', 14)], lh=0.95)]
    cfg = dict(anim='rise', anim_dur=0.18, fade_out=[10.83, 10.98], floor=True, texture=0.6, soft=0.7, opacity=0.9)
    quad = json.load(open(f'{SHEETS}/quad_s3c.json'))
    out, Hs, mm, _ = text_on_plane(sid, ref, [(0, 300), (1080, 300), (1080, 1920), (0, 1920)], lines, quad, cfg)
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid)


# ---------- shared helpers for V005 additions ----------
import subprocess, build4
def render_src(sid, n, si_shift):
    """n frames of a shot's source starting si_shift seconds (source time) after the shot's own in-point, graded like the shot."""
    s, a, b, src, si, sp, z, c, note = SH[sid]; tmp = f'/tmp/ose4/tmp/ext_{sid}_{n}_{si_shift:.3f}.mp4'
    cmd = build4.shot_cmd(sid, 0, n, src, si + si_shift, sp, z, c, tmp); subprocess.run(cmd, check=True)
    return V.load(tmp)
def darken_top(fr, times, t0, t1, ymax=860, k=0.5, fade=0.2):
    g = np.clip(1 - np.linspace(1, 0, ymax) ** 1.6 * k, 0, 1).astype(np.float32)
    out = []
    for f, t in zip(fr, times):
        w = min(np.clip((t - t0) / fade, 0, 1), np.clip((t1 - t) / fade, 0, 1))
        if w <= 0: out.append(f); continue
        f = f.astype(np.float32); f[:ymax] *= (1 - (1 - g) * w)[:, None, None]; out.append(np.clip(f, 0, 255).astype(np.uint8))
    return out

def fx_s2a2():
    """s2a with a baked top scrim (under the type) so WHAT IF / YOUR read on the bright ceiling."""
    sid = 's2a'; fr, times, a = shot(sid); m = masks(sid, fr)
    fr = darken_top(fr, times, 2.56, 4.62, ymax=980, k=0.55)
    lines = [dict(text='WHAT IF', size=52, weight=700, color=WHITE, track=0.24, gap_px=36, times=[T('A01', 0), T('A01', 1)], lh=1.1, gap=4),
             dict(text='YOUR', size=150, weight=800, color=WHITE, times=[T('A01', 2)], lh=0.92),
             dict(text='TEAM', size=268, weight=800, color=ORANGE, times=[T('A01', 3)], lh=0.92)]
    layer, boxes = V.render_lines(lines); w, h = layer.shape[1] / 2, layer.shape[0] / 2; x0, y0 = 540 - w / 2, 905 - h
    quad = [[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h]]
    out, _ = V.composite(fr, m, [np.eye(3)] * len(fr), layer, boxes, quad, times, dict(anim='rise', anim_dur=0.2, fade_out=[4.42, 4.62], soft=0.5, opacity=1.0))
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid, [0, 6, 12, 20, 30, 45, 60, 82])

def fx_s3e():
    """BASKETBALL / CULTURE on the back wall behind the seated team (heads in front)."""
    sid = 's3e'; fr, times, a = shot(sid); m = masks(sid, fr)
    lines = [dict(text='BASKETBALL', size=120, weight=800, color=WHITE, times=[12.02], lh=0.95),
             dict(text='CULTURE', size=176, weight=800, color=ORANGE, times=[T('A02', 20)], lh=0.95)]
    layer, boxes = V.render_lines(lines); w, h = layer.shape[1] / 2 * 0.92, layer.shape[0] / 2 * 0.92
    x0, y0 = 540 - w / 2, 1000 - h
    quad = [[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h]]
    Hs, st = V.track(fr, 16, [(0, 250), (1080, 250), (1080, 900), (0, 900)], m); print(sid, 'wall track min/med', min(st), int(np.median(st)))
    out, _ = V.composite(fr, m, Hs, layer, boxes, quad, times, dict(anim='rise', anim_dur=0.2, fade_out=[12.96, 13.1], soft=0.6, opacity=0.97))
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid)

def fx_s4c():
    """Option B (master): SPAIN huge behind Marcos; TEAM | TOURS with his head sitting in the word gap; E-2-A on the spelled letters."""
    import voice_edl as VE
    r = lambda t: round(VE.layout()['A03'] + VE.take_to_edited('A03', t), 3)
    sid = 's4c'; fr, times, a = shot(sid); m = masks(sid, fr)
    fr = darken_top(fr, times, 14.93, 17.333, ymax=900, k=0.6, fade=0.15)
    # keep only Marcos in the occlusion matte (the segmenter also fires on parts of the SKLZ figure on the wall)
    clean = []
    for mk in m:
        nl, lab, stt, _ = cv2.connectedComponentsWithStats((mk > 90).astype(np.uint8))
        keep = 1 + int(np.argmax(stt[1:, cv2.CC_STAT_AREA])) if nl > 1 else 0
        km = cv2.dilate((lab == keep).astype(np.uint8), np.ones((15, 15), np.uint8))
        clean.append((mk * km).astype(np.uint8))
    m = np.stack(clean)
    f0 = m[len(m) // 2]; rows = (f0 > 120).sum(1); htop = int(np.argmax(rows > 30))
    cols = np.where(f0[htop + 110] > 120)[0]; hx0, hx1 = int(cols.min()), int(cols.max()); print('head top', htop, 'head x', hx0, hx1)
    gap = (hx1 - hx0) + 80
    lines = [dict(text='E 2 A', size=60, weight=700, color=WHITE, track=0.3, times=[r(2.10), r(2.435), r(2.88)], lh=1.2, gap=6),
             dict(text='SPAIN', size=300, weight=800, color=ORANGE, times=[T('A03', 8) - 0.02], lh=0.9, gap=0),
             dict(text='TEAM TOURS', size=104, weight=800, color=WHITE, times=[T('A03', 9), T('A03', 10)], lh=1.0, gap_px=gap)]
    layer, boxes = V.render_lines(lines); w, h = layer.shape[1] / 2, layer.shape[0] / 2
    cx = (hx0 + hx1) / 2; x0, y0 = cx - w / 2, htop + 130 - h
    if x0 < 30: x0 = 30
    quad = [[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h]]; print('quad', np.round(quad).astype(int).tolist())
    out, _ = V.composite(fr, m, [np.eye(3)] * len(fr), layer, boxes, quad, times, dict(anim='rise', anim_dur=0.2, fade_out=[17.2, 17.333], soft=0.5, opacity=1.0))
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid, [0, 6, 14, 24, 34, 44, 56, 71])

def roto_reveal(sid_in, sid_out, n=7, direction=1):
    """Transition on the cut: the incoming shot is revealed BEHIND the outgoing players (outgoing footage continues for n frames),
    then the outgoing players dissolve; soft sweep edge with a touch of directional blur."""
    fr, times, a = shot(sid_in)
    xo = render_src(sid_out, n, (SH[sid_out][2] - SH[sid_out][1]) / 30 * SH[sid_out][5])
    mo = V.person_masks(xo, f'/tmp/ose4/fx/masks/cont_{sid_out}.npz')
    out = list(fr)
    xs = np.arange(V.W, dtype=np.float32)
    for k in range(n):
        p = (k + 1) / (n + 1); p = p * p * (3 - 2 * p)
        edge = (p * 1.3 - 0.15) * V.W; S = np.clip((xs - (V.W - edge) if direction < 0 else edge - xs) / 90 + 0.5, 0, 1)[None, :, None]
        per = V.refine(xo[k], mo[k])[..., None] * (1.0 if k < n - 2 else (0.45 if k == n - 2 else 0.0))
        Y = fr[k].astype(np.float32); X = xo[k].astype(np.float32)
        bg = Y * S + X * (1 - S)
        out[k] = np.clip(bg * (1 - per) + X * per, 0, 255).astype(np.uint8)
    return out

def fx_s1b():
    out = roto_reveal('s1b', 's1a', 7, 1); V.save(out, f'{OUT}/fx_s1b.mp4'); sheet(out, 's1b', [0, 1, 2, 3, 4, 5, 6, 8])
def fx_s5c():
    out = roto_reveal('s5c', 's5b', 7, -1); V.save(out, f'{OUT}/fx_s5c.mp4'); sheet(out, 's5c', [0, 1, 2, 3, 4, 5, 6, 8])


def fx_s6b():
    """Marker-ink half-court schema drawn on the (privacy-blurred) names column as Adria says 'so we design each program';
    YOUR PROGRAM lands on 'program'. Board plane tracked; the players in front stay in front. No arrows, no movements."""
    sid = 's6b'; _, a, b, *_ = SH[sid]; fr = V.load(f'{P}/fx_s6b.mp4'); times = [(a + i) / 30 for i in range(len(fr))]
    m = V.person_masks(fr, '/tmp/ose4/fx/s6b/mask.npz'); ref = 21
    Hs, st = V.track(fr, ref, [(0, 0), (1080, 0), (1080, 1450), (0, 1450)], m); print(sid, 'board track min/med', min(st), int(np.median(st)))
    X0, Y0, Wd, Hd = 650, 772, 380, 230
    def P_(x, y): return (X0 + x * Wd, Y0 + y * Hd)
    strokes = []
    strokes.append([P_(0.0, 0.05), P_(1.0, 0.05)])                                      # baseline
    strokes.append([P_(0.36, 0.05), P_(0.36, 0.62), P_(0.64, 0.62), P_(0.64, 0.05)])  # lane
    th = np.linspace(0, np.pi, 40); strokes.append([P_(0.5 + 0.14 * np.cos(t) * 1.0, 0.62 + 0.24 * np.sin(t)) for t in th])   # free-throw circle
    th = np.linspace(0.12, np.pi - 0.12, 60); strokes.append([P_(0.5 + 0.47 * np.cos(t), 0.16 + 0.80 * np.sin(t)) for t in th])  # 3-point arc
    th = np.linspace(0, 2 * np.pi, 24); strokes.append([P_(0.5 + 0.03 * np.cos(t), 0.16 + 0.05 * np.sin(t)) for t in th])     # rim
    L = [np.sum(np.linalg.norm(np.diff(np.float32(s), axis=0), axis=1)) for s in strokes]; tot = sum(L)
    t0, t1 = 22.40, 23.30; INKC = np.float32((24, 30, 46)) / 255
    font = ImageFont.truetype(V.FONT, 46); font.set_variation_by_axes([800])
    out = []
    for i, f in enumerate(fr):
        t = times[i]; Mr = np.linalg.inv(Hs[i]); p = np.clip((t - t0) / (t1 - t0), 0, 1); p = 1 - (1 - p) ** 1.6
        A = np.zeros((V.H * 2, V.W * 2), np.uint8); budget = p * tot
        for s, l in zip(strokes, L):
            if budget <= 0: break
            pts = cv2.perspectiveTransform(np.float32(s).reshape(-1, 1, 2), Mr)[:, 0]
            seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)]); take = min(budget, l) / l * cum[-1]
            n = int(np.searchsorted(cum, take)) + 1
            cv2.polylines(A, [np.int32(pts[:max(2, n)] * 8)], False, 255, 13, cv2.LINE_AA, shift=2); budget -= l
        a1 = cv2.resize(A, (V.W, V.H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        occ = V.refine(f, m[i]); k = (a1 * (1 - occ) * 0.92)[..., None]
        o = f.astype(np.float32) / 255 * (1 - k) + INKC * k
        im = Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8))
        q = np.clip((t - (T('A05', 7) - 0.03)) / 0.18, 0, 1)
        if False and q > 0:                                          # YOUR PROGRAM (moved to a 2D title above the board), written on the board plane above the schema
            lab = Image.new('RGBA', (520, 70), (0, 0, 0, 0)); ImageDraw.Draw(lab).text((0, 6), 'YOUR PROGRAM', font=font, fill=ORANGE + (255,))
            la = np.asarray(lab).astype(np.float32) / 255
            la[..., 3] *= np.clip((np.arange(520)[None, :] - (1 - q) * 520) / 40 + 1, 0, 1) * (1 - 0) if False else np.clip((q * 560 - np.arange(520)[None, :]) / 40, 0, 1)
            src = np.float32([[0, 0], [520, 0], [520, 70], [0, 70]])
            dst = cv2.perspectiveTransform(np.float32([[X0 + 2, Y0 + Hd + 6], [X0 + 2 + 380, Y0 + Hd + 6], [X0 + 2 + 380, Y0 + Hd + 57], [X0 + 2, Y0 + Hd + 57]]).reshape(-1, 1, 2), Mr)[:, 0]
            M = cv2.getPerspectiveTransform(src, dst)
            rgb = cv2.warpPerspective(la[..., :3] * la[..., 3:], M, (V.W, V.H)); al = cv2.warpPerspective(la[..., 3], M, (V.W, V.H)) * (1 - occ)
            base = np.asarray(im).astype(np.float32) / 255
            im = Image.fromarray((np.clip(base * (1 - al[..., None]) + rgb * (1 - occ)[..., None], 0, 1) * 255).astype(np.uint8))
        out.append(np.asarray(im))
    V.save(out, f'{OUT}/fx_{sid}.mp4'); sheet(out, sid, [0, 4, 10, 16, 22, 28, 34, 42])

def fx_s7c():
    """Speed ramp on the sports B-roll only: real 1.0x through the gather, easing into real 0.5x (59.94p frames) for the take-off."""
    s, a, b, src, si, sp, z, c, note = SH['s7c']; n = b - a
    import sys as _s; _s.path.insert(0, '/tmp/ose2/edit'); import srcs
    kt = [0.0, 0.18, 0.42, n / 30]; ks = [1.0, 1.0, 0.5, 0.5]
    tt = (np.arange(n) + 0.5) / 30; spd = np.interp(tt, kt, ks); s_rel = np.concatenate([[0], np.cumsum(spd[:-1] / 30)])
    si0 = 0.0; span = s_rel[-1] + 0.2
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{si0:.4f}', '-t', f'{span:.3f}', '-i', srcs.path(src),
                          '-vf', f'scale=1080:1920:flags=lanczos,lut3d=/tmp/ose2/grade/{src}.cube', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3); idx = np.minimum(np.round(s_rel * 59.94).astype(int), len(F) - 1)
    out = [F[i] for i in idx]; V.save(out, f'{OUT}/fx_s7c.mp4'); sheet(out, 's7c'); print('s7c ramp src span', round(float(s_rel[-1]), 3), 'last src frame', idx[-1])

if __name__ == '__main__':
    for name in sys.argv[1:]: globals()[f'fx_{name}']()
