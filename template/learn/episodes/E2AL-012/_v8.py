#!/usr/bin/env python3
"""E2AL-012 V8 = V7 + spoken intros for chapters 1, 3, 5, 8, 10, 12 (MASTER PROMPT v2 §18: every chapter card is
introduced by the narration saying its title). Plays, look and existing narration untouched; no 3D re-render.

  * ONE Nathaniel patch generation with the 6 titles (eleven_v4, no voice settings, 132 cr, flow cVwOHiGyOn1LR5b3dJFB
    gen nLa40tH8uNZ7j7fstoyU) = public/e2al012/patch-v8.mp3. NEVER regenerate.
  * Each of those chapter cards is held 39 frames (1.3 s = two beats of the 92 BPM bed) on its fully built frame (first
    beat >= card + 1.0 s): the picture freezes on the card, the bed repeats exactly those two beats (cut on the beat
    grid, 10 ms crossfades), so voice and picture after the hold keep their sync (+1.3 s per chapter, +7.8 s total).
  * The title is laid on at card + 0.10 s, level matched to the chapter-opening lines (active RMS -14.8 dB, limiter
    -2.5 dB like V7). It ends >= 0.8 s before the chapter's first line.
  python3 learn/episodes/E2AL-012/_v8.py <V7 master.mp4> <V7 mix.wav> <out dir>       (from template/)
  -> out/E2AL-012_V8_mix.wav, out/E2AL-012_V8_master.mp4, out/v8_map.json (old -> new time map); updates meta + props.
"""
import json, os, subprocess, sys
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR, FPS = 48000, 30
PATCH = os.path.join(T, 'public/e2al012/patch-v8.mp3')
MUSIC = os.path.join(T, 'public/e2al012/music.mp3')
# chapter n -> speech span in patch-v8.mp3 (measured silences)
SEG = {1: (0.06, 2.30), 3: (2.62, 4.56), 5: (4.92, 6.70), 8: (7.06, 9.03), 10: (9.31, 11.40), 12: (11.66, 13.58)}
HOLD = 39                     # frames
BEAT, PHASE = 60 / 92, 0.0913  # bed grid measured on music.mp3
LEAD = 0.10
TARGET = -14.8


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def active(s):
    n = int(0.02 * SR); f = s[:len(s) // n * n].reshape(-1, n); r = np.sqrt((f ** 2).mean(1)); r = r[r > 1e-3]
    return 20 * np.log10(np.sqrt((r ** 2).mean()))


def limit(seg):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
                         'alimiter=limit=-2.5dB:level=disabled:attack=1:release=60:asc=1', '-f', 'f32le', '-'],
                         input=seg.tobytes(), capture_output=True, check=True).stdout, dtype=np.float32).copy()


def fade(a, n, out=False):
    r = np.linspace(1, 0, n, dtype=np.float32) if out else np.linspace(0, 1, n, dtype=np.float32)
    return a * r


def main(master, mixp, out):
    os.makedirs(out, exist_ok=True)
    meta_p = os.path.join(D, 'e2al012.meta.json'); meta = json.load(open(meta_p))
    words = json.load(open(os.path.join(D, 'e2al012.fit.words.json')))
    cards = {c['n']: c['start'] for c in meta['chapters']}
    mix, mus, pat = load(mixp), load(MUSIC), load(PATCH)
    # music.mp3 decodes a few ms early against the bed inside the mix (mp3 decoder delay): align by cross-correlation
    a0, L = int(71.5 * SR), int(0.1 * SR)
    seg, ref = mus[a0 - L:a0 + SR + L], mix[a0:a0 + SR]
    nf = 1 << int(np.ceil(np.log2(len(seg) + len(ref))))
    xc = np.fft.irfft(np.fft.rfft(seg, nf) * np.conj(np.fft.rfft(ref, nf)), nf)[:len(seg) - len(ref)]
    lag = int(np.argmax(xc)) - L
    mus = np.concatenate([mus[lag:], np.zeros(max(lag, 0), np.float32)]) if lag >= 0 else np.concatenate([np.zeros(-lag, np.float32), mus])
    mus = mus[:len(mix)] if len(mus) >= len(mix) else np.concatenate([mus, np.zeros(len(mix) - len(mus), np.float32)])
    # music gain inside the mix, fitted on the music-only stretch of every card (no voice there in V7)
    num = den = 0.0
    for n in SEG:
        a, b = int((cards[n] + 0.1) * SR), int((cards[n] + 1.7) * SR)
        num += float(np.dot(mix[a:b], mus[a:b])); den += float(np.dot(mus[a:b], mus[a:b]))
    gm = float(num / den)
    holds = []
    for n in sorted(SEG):
        c = cards[n]
        tb = PHASE + np.ceil((c + 1.0 - PHASE) / BEAT) * BEAT
        f = int(round(tb * FPS))          # frame shown during the hold; the hold is inserted after it
        first = min(w['start'] for w in words if w['start'] > c)
        holds.append(dict(n=n, card=c, frame=f, at=(f + 1) / FPS, first=first))
    # audio
    H = HOLD / FPS; nh = int(round(H * SR)); xf = int(0.01 * SR)
    parts, last = [], 0
    for h in holds:
        j = int(round(h['at'] * SR))
        chunk = gm * mus[j:j + nh + xf].copy()          # the two beats that follow, music only
        parts.append(mix[last:j])
        ins = chunk[:nh].copy()
        ins[:xf] = fade(ins[:xf], xf) + fade(mix[j:j + xf], xf, True)    # seam in
        parts.append(ins)
        last = j
        h['rms_check'] = round(float(20 * np.log10(np.sqrt((mix[j - nh:j] ** 2).mean()) + 1e-9)), 1)
    parts.append(mix[last:])
    new = np.concatenate(parts)
    # seam out: crossfade the end of each insert into the resumed mix
    off = 0
    for h in holds:
        j = int(round(h['at'] * SR)) + off + nh
        tail = gm * mus[int(round(h['at'] * SR)) + nh:int(round(h['at'] * SR)) + nh + xf]
        new[j:j + xf] = fade(tail, xf, True) + fade(new[j:j + xf], xf)
        off += nh
    # titles
    def shift(t):
        return t + H * sum(1 for h in holds if h['at'] <= t + 1e-9)
    rep = []
    for h in holds:
        s0, s1 = SEG[h['n']]
        seg = pat[int(s0 * SR):int(s1 * SR)].copy()
        g = 10 ** ((TARGET - active(seg)) / 20); seg = limit(seg * g)
        seg[:xf] = fade(seg[:xf], xf); seg[-4 * xf:] = fade(seg[-4 * xf:], 4 * xf, True)
        t0 = shift(h['card']) + LEAD
        k = int(round(t0 * SR)); new[k:k + len(seg)] += seg
        end = t0 + len(seg) / SR
        rep.append(dict(chapter=h['n'], card_new=round(shift(h['card']), 3), title=[round(t0, 3), round(end, 3)],
                        first_line_new=round(shift(h['first']), 3), gap=round(shift(h['first']) - end, 2),
                        hold_frame=h['frame'], gain_db=round(float(20 * np.log10(g)), 2)))
    mixo = os.path.join(out, 'E2AL-012_V8_mix.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', mixo],
                   input=new.tobytes(), check=True)
    # video: frame-exact pieces encoded alike (input seek + re-encode), hold = one frame looped, then concat copy
    vo = os.path.join(out, 'E2AL-012_V8_master.mp4')
    wd = os.path.join(out, 'seg'); os.makedirs(wd, exist_ok=True)
    enc = ['-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
           '-r', str(FPS), '-video_track_timescale', '15360']
    total = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries',
                                'stream=nb_read_packets', '-of', 'csv=p=0', master], capture_output=True, text=True).stdout)
    lst, last = [], 0
    bounds = [h['frame'] for h in holds] + [total - 1]
    for i, f in enumerate(bounds):
        sp = os.path.join(wd, f's{i:02d}.mp4')   # pieces are kept: delete out/seg to re-encode the picture
        if not os.path.exists(sp): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{last / FPS:.6f}', '-i', master, '-frames:v', str(f + 1 - last)]
                       + enc + [sp], check=True)
        lst.append(sp); last = f + 1
        if i < len(holds):
            png = os.path.join(wd, f'h{i:02d}.png')
            hp = os.path.join(wd, f'h{i:02d}.mp4')
            if not os.path.exists(hp):
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{f / FPS:.6f}', '-i', master, '-frames:v', '1', png], check=True)
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', png, '-frames:v', str(HOLD)]
                           + enc + [hp], check=True)
            lst.append(hp)
    open(os.path.join(wd, 'list.txt'), 'w').write(''.join(f"file '{x}'\n" for x in lst))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(wd, 'list.txt'), '-i', mixo,
                    '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-ar', '48000',
                    '-movflags', '+faststart', vo], check=True)
    json.dump(dict(hold_frames=HOLD, music_gain=gm, music_lag_samples=lag, holds=holds, titles=rep), open(os.path.join(out, 'v8_map.json'), 'w'), indent=1)
    for c in meta['chapters']:
        c['start'] = round(shift(c['start']), 3)
    meta['duration'] = round(meta['duration'] + H * len(holds), 3)
    meta['v8_holds'] = [dict(after_v7_frame=h['frame'], frames=HOLD, chapter=h['n']) for h in holds]
    json.dump(meta, open(meta_p, 'w'), indent=1)
    print(json.dumps(rep, indent=0)); print('music gain', round(gm, 4))


if __name__ == '__main__':
    main(*sys.argv[1:4])
