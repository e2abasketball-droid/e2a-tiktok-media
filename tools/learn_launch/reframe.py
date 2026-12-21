"""16:9 E2A Learn master -> 9:16 free-reel candidate, WITHOUT re-rendering the 3D (0 credits, master audio reused).

Layout (1080x1920, one screen, one focus, no split screen / PiP):
  top band      E2A LEARN kicker + short title (Anton, white/gold) taken from the master's own chapter title
  panel         ONE view of the master: a crop window W x 1080 that follows the action, scaled to 1080 px wide
  captions      white minimal subtitles (Inter SemiBold, no box, no karaoke) from the master's narration words
  footer        source lesson line (Inter, gold)
  end card      ~2.6 s: CTA lines + E2A 2026 logo (file template/public/brand/e2a-logo-2026.png, never redrawn)

Crop track: every output frame -> master shot -> shot-local time -> play time (shot remap) -> camera orbit (same maths as the
renderer, template/scripts/tactical_framing.py) -> projected feet/head of all 10 players + ball. The window width W is fixed
per fragment (p95 of the action span + margins, clamped 1280..1920; >= 1760 -> full frame), its centre follows the action,
smoothed inside each shot (camera cuts are hard cuts anyway). When W = 1920 the panel is simply the whole master frame (the
"one wide view" fallback: everybody stays visible).

Audio: master audio [in, out] (no new voice), fade after the last word (never into the next word), silence over the end card,
one fixed gain to -14 LUFS + limiter (true peak <= -1 dBTP), measured again after encoding by qc.py.
"""
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import props_io as P

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(WT, 'template', 'scripts'))
import tactical_framing as TF  # noqa: E402

W_OUT, H_OUT, FPS = 1080, 1920, 30
MW, MH = 1920, 1080
NAVY, GOLD, DGOLD, WHITE = (11, 28, 61), (201, 162, 77), (169, 132, 47), (255, 255, 255)
LOGO = '/home/user/e2a-tiktok-media/template/public/brand/e2a-logo-2026.png'
ANTON_WOFF2 = '/home/user/e2a-tiktok-media/template/public/anton.woff2'
ANTON = '/tmp/v005launch/Anton.ttf'
INTER_SB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
INTER_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
INTER_M = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
PANEL_Y = 470            # top of the master panel
CAP_Y = 1395             # caption block centre line (below the panel, above the footer)
END_CARD_S = 2.6
MARGIN = 70              # px (master scale) kept around the action
W_MIN, W_FULL = 1280, 1760
CROP_MIN_SHARE = 0.70
FULL_H = 608            # 1920x1080 -> 1080x608


def anton_path():
    if not os.path.exists(ANTON):
        from fontTools.ttLib import TTFont
        os.makedirs(os.path.dirname(ANTON), exist_ok=True)
        f = TTFont(ANTON_WOFF2)
        f.flavor = None
        f.save(ANTON)
    return ANTON


def font(path, size):
    return ImageFont.truetype(path, size)


# ------------------------------------------------------------------ crop track
def shot_at(shots, t):
    cur = shots[0]
    for s in shots:
        if s['at'] <= t + 1e-6:
            cur = s
        else:
            break
    return cur


def ball_xy(play, pt):
    for ev in play.get('ball') or []:
        if not isinstance(ev, dict):
            break
        if ev.get('type') == 'hold' and ev['from'] - 1e-6 <= pt <= ev['to'] + 1e-6:
            return TF.pos_at(play['tracks'][ev['player']], pt), 1.1
        t0, t1 = ev.get('t0', 0), ev.get('t1', -1)
        if not (t0 <= pt <= t1):
            continue
        src = ev.get('from') or ev.get('player')
        if src not in play['tracks']:
            continue
        a = TF.pos_at(play['tracks'][src], t0)
        tgt = ev.get('to')
        b = TF.pos_at(play['tracks'][tgt], t1) if tgt in play['tracks'] else [0.0, 1.575]
        u = (pt - t0) / max(1e-6, t1 - t0)
        return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u], 1.5
    return None, 0


def action_box(ep, t):
    """(xmin, xmax, shot id) of the projected players + ball at master time t, master pixels; None if not computable"""
    s = shot_at(ep['shots'], t)
    play = ep['plays'].get(s.get('play')) if s.get('play') else None
    if not play or not s.get('camera'):
        return None, s['id']
    lt = t - s['at']
    pt = TF.remap_pt(s['remap'], lt) if s.get('remap') else lt
    try:
        cam = TF.cam_at(play, s['camera'], lt, pt)
    except Exception:
        return None, s['id']
    xs = []
    for pid, tr in play['tracks'].items():
        x, y = TF.pos_at(tr, pt)
        for z in (0.0, 1.95):
            nx, ny, d = TF.project(cam, (x, y, z), MW / MH)
            if d > 0 and abs(nx) < 3:
                xs.append((nx + 1) / 2 * MW)
    b, z = ball_xy(play, pt)
    if b:
        nx, ny, d = TF.project(cam, (b[0], b[1], z), MW / MH)
        if d > 0 and abs(nx) < 3:
            xs.append((nx + 1) / 2 * MW)
    if not xs:
        return None, s['id']
    return (max(0.0, min(xs)), min(float(MW), max(xs))), s['id']


FULL_TYPES = {'intro', 'chapter', 'diagram', 'table', 'summary', 'outro'}


def text_extent(o):
    """approximate horizontal extent (master px) of a master text overlay that must stay readable, or 'full'"""
    t = o.get('type')
    if t in FULL_TYPES:
        return 'full'
    if t == 'name':
        w = max(50 * len(o.get('text', '')), 17 * len(o.get('sub', '')), 200) + 80
        return (40.0, min(float(MW), 40.0 + w))
    if t == 'point':
        return (1100.0, 1880.0) if o.get('side') == 'right' else (40.0, 820.0)
    if t == 'caption':
        w = 23 * len(o.get('text', '')) + 120
        return (MW / 2 - w / 2, MW / 2 + w / 2)
    if t == 'verdict':
        return (MW / 2 - 330, MW / 2 + 330)
    return None


def crop_track(ep, t_in, n_frames, learn=()):
    """per frame: x0 of a W-wide window, or None = show the whole frame (a full-width card/panel is on screen, or the action +
    the master's own text cannot fit in W). The decision is made per SHOT, so framing only changes on the master's own cuts."""
    boxes = [action_box(ep, t_in + i / FPS) for i in range(n_frames)]
    spans = [b[1] - b[0] + 2 * MARGIN for b, _ in boxes if b]
    w = float(np.percentile(spans, 95)) if spans else MW
    w = MW if w >= W_FULL else max(W_MIN, int(math.ceil(w / 8) * 8))
    w = int(min(MW, w))
    need = []                      # per frame: (lo, hi) interval that must be inside the window, or 'full'
    for i, (b, _) in enumerate(boxes):
        t = t_in + i / FPS
        lo, hi = (b[0] - MARGIN, b[1] + MARGIN) if b else (MW / 2 - 200, MW / 2 + 200)
        full = w >= MW
        for o in learn:
            if o['from'] <= t < o['to']:
                e = text_extent(o)
                if e == 'full':
                    full = True
                elif e:
                    lo, hi = min(lo, e[0]), max(hi, e[1])
        need.append('full' if full or hi - lo > w else (max(0.0, lo), min(float(MW), hi)))
    sid = [s for _, s in boxes]
    full_shots = {sid[i] for i in range(n_frames) if need[i] == 'full'}
    out = []
    k = int(0.4 * FPS)
    for i in range(n_frames):
        if sid[i] in full_shots:
            out.append(None)
            continue
        lo, hi = i, i
        while lo > 0 and i - lo < k and sid[lo - 1] == sid[i]:
            lo -= 1
        while hi < n_frames - 1 and hi - i < k and sid[hi + 1] == sid[i]:
            hi += 1
        c = sum((need[j][0] + need[j][1]) / 2 for j in range(lo, hi + 1)) / (hi - lo + 1)
        x0 = min(max(c - w / 2, 0), MW - w)
        # hard constraint: this frame's required interval stays inside the window
        x0 = min(max(x0, need[i][1] - w), need[i][0])
        out.append(int(round(min(max(x0, 0), MW - w))))
    # consistency: a panel that keeps changing size reads badly; crop only when >= 70 % of the fragment can be cropped
    if sum(1 for x in out if x is not None) < CROP_MIN_SHARE * n_frames:
        out = [None] * n_frames
    cover = []
    for (b, _), x0 in zip(boxes, out):
        if b:
            cover.append(True if x0 is None else (b[0] >= x0 - 1 and b[1] <= x0 + w + 1))
    return w, out, {'width': w, 'frames': n_frames, 'frames_full_frame': sum(1 for x in out if x is None),
                    'frames_with_action_box': len(cover),
                    'action_fully_inside_pct': round(100.0 * sum(cover) / max(1, len(cover)), 1),
                    'span_p95_px': round(float(np.percentile(spans, 95)), 1) if spans else None}


# ------------------------------------------------------------------ text layers
def wrap(draw, text, fnt, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def base_canvas(spec):
    im = Image.new('RGB', (W_OUT, H_OUT), NAVY)
    d = ImageDraw.Draw(im)
    a = anton_path()
    # kicker
    d.text((72, 150), 'E2A LEARN', font=font(INTER_B, 34), fill=GOLD)
    d.rectangle([72, 200, 72 + 90, 205], fill=GOLD)
    # title (Anton, max 2 lines)
    f = font(a, 92)
    y = 232
    for i, line in enumerate(wrap(d, spec['title'].upper(), f, W_OUT - 144)[:2]):
        d.text((72, y), line, font=f, fill=GOLD if i == spec.get('title_gold_line', 1) else WHITE)
        y += 104
    # footer: source lesson (truthful, from the master)
    fs = font(INTER_M, 30)
    d.text((72, 1700), spec['source_line'], font=fs, fill=GOLD)
    d.text((72, 1745), spec.get('level_line', ''), font=fs, fill=(190, 198, 214))
    return im


def caption_layer(text):
    im = Image.new('RGBA', (W_OUT, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font(INTER_SB, 62)
    lines = wrap(d, text, f, W_OUT - 160)[:2]
    y = 130 - len(lines) * 40
    for line in lines:
        w = d.textlength(line, font=f)
        x = (W_OUT - w) / 2
        # soft shadow for legibility on navy (no box)
        d.text((x + 2, y + 3), line, font=f, fill=(0, 0, 0, 110))
        d.text((x, y), line, font=f, fill=WHITE + (255,))
        y += 80
    return im


def end_card(spec):
    im = Image.new('RGB', (W_OUT, H_OUT), NAVY)
    d = ImageDraw.Draw(im)
    logo = Image.open(LOGO).convert('RGBA')
    lw = 420
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(logo, ((W_OUT - lw) // 2, 430), logo)
    a = anton_path()
    y = 430 + logo.height + 90
    for i, line in enumerate(spec['cta']):
        f = font(a, 96 if i == 0 else 70)
        for l2 in wrap(d, line.upper(), f, W_OUT - 140):
            w = d.textlength(l2, font=f)
            d.text(((W_OUT - w) / 2, y), l2, font=f, fill=WHITE if i == 0 else GOLD)
            y += 112 if i == 0 else 86
        y += 24
    d.rectangle([(W_OUT - 120) // 2, y + 20, (W_OUT + 120) // 2, y + 26], fill=GOLD)
    return im


# ------------------------------------------------------------------ words / captions
def fragment_words(ep, t_in, t_out):
    ws = [w for w in ep['words'] if w['start'] >= t_in - 1e-3 and w['end'] <= t_out + 1e-3 and not re.fullmatch(r'\[.*\]', w['text'])]
    return [{'text': w['text'], 'start': round(w['start'] - t_in, 3), 'end': round(w['end'] - t_in, 3)} for w in ws]


def boundary_check(ep, t_in, t_out):
    """never cut mid-word: no word may straddle t_in or t_out; returns problems"""
    errs = []
    for w in ep['words']:
        if w['start'] < t_in < w['end']:
            errs.append('in %.3f cuts the word %r (%.3f-%.3f)' % (t_in, w['text'], w['start'], w['end']))
        if w['start'] < t_out < w['end']:
            errs.append('out %.3f cuts the word %r (%.3f-%.3f)' % (t_out, w['text'], w['start'], w['end']))
    return errs


# ------------------------------------------------------------------ audio
def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        raise RuntimeError(' '.join(cmd[:6]) + '\n' + r.stderr[-2000:])
    return r


def measure(path):
    e = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    s = e[e.rfind('Summary:'):]
    return float(re.search(r'I:\s*(-?[\d.]+) LUFS', s).group(1)), float(re.search(r'Peak:\s*(-?[\d.]+) dBFS', s).group(1))


def build_audio(src, t_in, dur_clip, last_word_end, next_word_start, total, out_wav, tmp):
    """master audio [t_in, t_in + dur_clip]; fade from last word end + 0.25 s to (next word start - 0.08) (max 0.9 s);
    silence to `total`; fixed gain to -14 LUFS, limiter at -2 dBFS sample peak (true peak checked after encode)."""
    raw = os.path.join(tmp, 'a_raw.wav')
    f0 = last_word_end + 0.25
    f1 = min(f0 + 0.9, (next_word_start - 0.08) if next_word_start else f0 + 0.9)
    fd = max(0.15, f1 - f0)
    run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % t_in, '-i', src, '-t', '%.3f' % (f0 + fd + 0.02), '-vn', '-ac', '2', '-ar', '48000', raw])
    af = 'afade=t=out:st=%.3f:d=%.3f,apad=whole_dur=%.3f' % (f0, fd, total)
    shaped = os.path.join(tmp, 'a_shaped.wav')
    run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af, '-t', '%.3f' % total, shaped])
    I, _ = measure(shaped)
    g = -14.0 - I
    run(['ffmpeg', '-v', 'error', '-y', '-i', shaped, '-af', 'volume=%.2fdB,alimiter=limit=0.79:level=false:attack=3:release=60' % g,
         '-ar', '48000', out_wav])
    I2, TP2 = measure(out_wav)
    return {'fade_start': round(f0, 3), 'fade_dur': round(fd, 3), 'gain_db': round(g, 2), 'pre_I': I, 'wav_I': I2, 'wav_TP': TP2}


# ------------------------------------------------------------------ main cut
def cut(spec, out_dir, tmp='/tmp/v005launch/work'):
    from tools.learn_reels import subtitles as SUB
    n = int(spec['episode'].split('-')[1])
    spec = dict(spec)
    spec.setdefault('source_line', 'From the lesson: %s' % spec.get('lesson', spec['episode']))
    spec.setdefault('level_line', 'Free sample · full lesson in E2A Learn')
    ep, props_path = P.load_props(n)
    src, version = P.master_source(n)
    if not src:
        raise RuntimeError('master of %s not in the project folder' % spec['episode'])
    t_in, t_out = spec['in'], spec['out']
    errs = boundary_check(ep, t_in, t_out)
    if errs:
        raise RuntimeError('; '.join(errs))
    words = fragment_words(ep, t_in, t_out)
    nxt = [w for w in ep['words'] if w['start'] >= t_out - 1e-3]
    next_start = (nxt[0]['start'] - t_in) if nxt else None
    dur_clip = t_out - t_in
    total = dur_clip + END_CARD_S
    os.makedirs(out_dir, exist_ok=True)
    tmp = os.path.join(tmp, spec['id'])
    os.makedirs(tmp, exist_ok=True)
    nf_clip = int(round(dur_clip * FPS))
    nf_total = int(round(total * FPS))
    learn = P.load_learn(n)
    w, xs, crop_info = crop_track(ep, t_in, nf_clip, learn)
    ph = int(round(MH * W_OUT / w))
    ph -= ph % 2
    if all(x is None for x in xs):
        ph = FULL_H
    # captions
    bl = SUB.blocks(words, maxw=4, tail=0.12)
    errs_cap = SUB.check(bl, words)
    open(os.path.join(out_dir, spec['id'] + '.en.srt'), 'w').write(SUB.srt(bl))
    cap_imgs = [caption_layer(b['text']) for b in bl]
    base = base_canvas(spec)
    endc = end_card(spec)
    # panel frame line
    audio = os.path.join(tmp, 'audio.wav')
    ainfo = build_audio(src, t_in, dur_clip, words[-1]['end'], next_start, total, audio, tmp)
    mp4 = os.path.join(out_dir, spec['id'] + '.mp4')
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', '%.3f' % t_in, '-i', src, '-t', '%.3f' % dur_clip, '-an', '-r', str(FPS),
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W_OUT, H_OUT), '-r', str(FPS),
                            '-i', '-', '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                            '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
                            '-shortest', mp4], stdin=subprocess.PIPE)
    fb = MW * MH * 3
    last = None
    short_reads = 0
    panel_top = PANEL_Y + max(0, (900 - ph) // 2)
    cap_top = panel_top + ph + 40
    for i in range(nf_total):
        if i < nf_clip:
            buf = dec.stdout.read(fb)
            if len(buf) == fb:
                last = np.frombuffer(buf, np.uint8).reshape(MH, MW, 3)
            else:
                short_reads += 1
            fr = last
            x0 = xs[min(i, len(xs) - 1)]
            im = base.copy()
            if x0 is None:          # whole master frame, centred in the panel area
                crop = Image.fromarray(fr).resize((W_OUT, FULL_H), Image.BILINEAR)
                im.paste(crop, (0, panel_top + (ph - FULL_H) // 2))
            else:
                crop = Image.fromarray(fr[:, x0:x0 + w]).resize((W_OUT, ph), Image.BILINEAR)
                im.paste(crop, (0, panel_top))
            d = ImageDraw.Draw(im)
            d.rectangle([0, panel_top - 6, W_OUT, panel_top - 1], fill=GOLD)
            t = i / FPS
            for b, ci in zip(bl, cap_imgs):
                if b['start'] <= t < b['end']:
                    im.paste(ci, (0, cap_top), ci)
                    break
        else:
            im = endc
        enc.stdin.write(im.tobytes())
    enc.stdin.close()
    enc.wait()
    while dec.stdout.read(fb):      # drain the decoder's last frame(s) (avoids a broken pipe)
        pass
    dec.stdout.close()
    dec.wait()
    meta = {'id': spec['id'], 'episode': spec['episode'], 'master_version': version, 'master_input': src.split('|')[0],
            'props': props_path, 'in': t_in, 'out': t_out, 'clip_s': round(dur_clip, 3), 'total_s': round(total, 3),
            'crop': crop_info, 'decoder_short_frames': short_reads, 'panel_height': ph, 'audio': ainfo, 'captions': len(bl), 'caption_errors': errs_cap,
            'words': len(words), 'text': ' '.join(w['text'] for w in words), 'mp4': mp4}
    json.dump(meta, open(os.path.join(out_dir, spec['id'] + '.cut.json'), 'w'), indent=2)
    return meta


if __name__ == '__main__':
    specs = json.load(open(sys.argv[1]))['fragments']
    out = sys.argv[2]
    ids = sys.argv[3:]
    for s in specs:
        if s.get('cut') and (not ids or s['id'] in ids):
            m = cut(s, os.path.join(out, s['id']))
            print(json.dumps({k: m[k] for k in ('id', 'clip_s', 'crop', 'audio', 'caption_errors')}))
