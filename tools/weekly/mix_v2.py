#!/usr/bin/env python3
"""E2A Weekly audio mixer v2 (EP001 V002 redesign): voice always on top.

  python3 tools/weekly/mix_v2.py --voice vo.wav --music bed.wav [--sfx sfx.wav] --out-dir out/ \
      [--start 0 --dur 12] [--under-db 18 --gap-db 9] [--target -14]

Chain (measured, documented in produccion/E2A_WEEKLY_STANDARD.md §V2 audio):
  voice : high-pass 80 Hz -> de-esser -> gentle compressor (2.5:1, ~3-4 dB GR on peaks) -> never cut, padded or moved
  music : high-pass 35 Hz -> -4.5 dB pocket at 2.6 kHz (1.6 oct) + -2 dB at 1 kHz -> level set FROM THE VOICE
          (speech frames: music RMS = voice RMS - under_db; pauses/intro/outro: voice RMS - gap_db)
          automation with 140 ms look-ahead (pre-roll), 90 ms attack, 600 ms release, gaps < 0.35 s bridged (no pumping)
  master: fixed gain to target LUFS + true-peak limiter (TP <= -1.2 dBTP). No multiband, no overcompression.
Reports: LUFS / TP / LRA, voice-over-music in speech frames (median and p10, broadband and 300-4000 Hz),
mono fold-down loss, "small speaker" (HPF 250 Hz) voice dominance. Writes voice.wav, music.wav, sfx.wav, mix.wav.
"""
import argparse, json, os, subprocess, sys
import numpy as np

SR = 48000


def decode(path, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path]
    if af:
        cmd += ["-af", af]
    cmd += ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def write(path, x):
    x = np.ascontiguousarray(x, dtype=np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-",
                    "-c:a", "pcm_s24le", path], input=x.tobytes(), check=True)


def lufs(path):
    out = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    t = out[out.rfind("Summary:"):]
    return (float(t.split("I:")[1].split("LUFS")[0]), float(t.split("Peak:")[1].split("dBFS")[0]),
            float(t.split("LRA:")[1].split("LU")[0]))


def smooth(env, att, rel, fs=100):
    out = np.empty_like(env); g = env[0]
    a = np.exp(-1 / (att * fs)); r = np.exp(-1 / (rel * fs))
    for i, v in enumerate(env):
        g = a * g + (1 - a) * v if v > g else r * g + (1 - r) * v
        out[i] = g
    return out


def frame_db(x, hop):
    f = len(x) // hop
    return 20 * np.log10(np.sqrt(np.mean(x[:f * hop].reshape(f, hop) ** 2, axis=1)) + 1e-9)


def band(x, lo, hi):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    X[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(X, len(x))


VOICE_AF = "highpass=f=80,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-21dB:ratio=2.5:attack=8:release=140:makeup=2"
MUSIC_AF = "highpass=f=35,equalizer=f=2600:t=o:w=1.6:g=-4.5,equalizer=f=1000:t=o:w=1.2:g=-2"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", required=True); ap.add_argument("--music", required=True); ap.add_argument("--sfx")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--start", type=float, default=0.0); ap.add_argument("--dur", type=float)
    ap.add_argument("--voice-offset", type=float, default=0.0, help="video second where the voice file starts")
    ap.add_argument("--under-db", type=float, default=18.0, help="music RMS below voice RMS while speaking")
    ap.add_argument("--gap-db", type=float, default=9.0, help="music RMS below voice RMS in pauses / intro / outro")
    ap.add_argument("--music-db", type=float, default=0.0, help="extra trim on the music after automation")
    ap.add_argument("--fade-out", type=float, default=1.2); ap.add_argument("--target", type=float, default=-14.0)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)

    v = decode(a.voice, VOICE_AF); m = decode(a.music, MUSIC_AF)
    total = a.dur if a.dur else max(len(v) / SR + a.voice_offset, len(m) / SR)
    n = int(round(total * SR)); i0 = int(round(a.start * SR))
    voice = np.zeros((n, 2), np.float32)
    vo = int(round(a.voice_offset * SR)) - i0
    src0 = max(0, -vo); dst0 = max(0, vo); L = min(len(v) - src0, n - dst0)
    if L > 0:
        voice[dst0:dst0 + L] = v[src0:src0 + L]
    music = np.zeros((n, 2), np.float32); L = min(len(m) - i0, n); music[:L] = m[i0:i0 + L]

    hop = SR // 100; F = n // hop
    vdb = frame_db(voice[:, 0], hop); mdb = frame_db(music[:, 0], hop)
    speech = vdb > -45
    k = 35; sp = (np.convolve(speech.astype(float), np.ones(k) / k, mode="same") > 0.02).astype(np.float32)
    la = 14; sp = np.concatenate([sp[la:], np.zeros(la, np.float32)])          # 140 ms look-ahead / pre-roll
    act = smooth(sp, att=0.09, rel=0.60)
    v_ref = np.median(vdb[speech]) if speech.any() else -20.0                  # voice speaking level (dB RMS)
    m_ref = np.median(mdb[mdb > -70]) if (mdb > -70).any() else -20.0         # music source level
    tgt = (v_ref - a.gap_db) + ((v_ref - a.under_db) - (v_ref - a.gap_db)) * act   # target music RMS per frame
    gdb = tgt - m_ref + a.music_db
    g = 10 ** (np.interp(np.arange(n) / hop, np.arange(F), gdb) / 20)
    music *= g[:, None].astype(np.float32)
    fo = int(a.fade_out * SR)
    if a.fade_out > 0:
        music[-fo:] *= (np.linspace(1, 0, fo) ** 2)[:, None]
    fi = int(0.03 * SR); music[:fi] *= np.linspace(0, 1, fi)[:, None]

    sfx = np.zeros((n, 2), np.float32)
    if a.sfx:
        s = decode(a.sfx); L = min(len(s) - i0, n)
        if L > 0:
            sfx[:L] = s[i0:i0 + L]

    for name, x in (("voice", voice), ("music", music), ("sfx", sfx)):
        write(os.path.join(a.out_dir, f"{name}.wav"), x)
    tmp = os.path.join(a.out_dir, "_premix.wav"); write(tmp, voice + music + sfx)
    p_i, _, _ = lufs(tmp); gain = a.target - p_i
    out = os.path.join(a.out_dir, "mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                    f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=80:level=false,aresample=48000",
                    "-c:a", "pcm_s24le", out], check=True)
    os.remove(tmp)
    I, TP, LRA = lufs(out)

    # --- voice dominance measurements (speech frames only) ---
    vm = voice[:, 0]; mm = music[:, 0] + sfx[:, 0]
    d_bb = (frame_db(vm, hop) - frame_db(mm, hop))[speech[:F]]
    vb = band(vm, 300, 4000); mb = band(mm, 300, 4000)
    d_sb = (frame_db(vb, hop) - frame_db(mb, hop))[speech[:F]]
    vs = band(vm, 250, 8000); ms = band(mm, 250, 8000)
    d_small = (frame_db(vs, hop) - frame_db(ms, hop))[speech[:F]]
    mix = decode(out); mono = mix.mean(1)
    st_rms = np.sqrt(np.mean(mix ** 2)); mo_rms = np.sqrt(np.mean(mono ** 2))
    rep = dict(mix_lufs=I, true_peak=TP, lra=LRA, gain_db=round(gain, 2), dur=round(n / SR, 2),
               voice_over_music_db=dict(median=round(float(np.median(d_bb)), 1), p10=round(float(np.percentile(d_bb, 10)), 1)),
               speech_band_300_4k_db=dict(median=round(float(np.median(d_sb)), 1), p10=round(float(np.percentile(d_sb, 10)), 1)),
               small_speaker_db=dict(median=round(float(np.median(d_small)), 1), p10=round(float(np.percentile(d_small, 10)), 1)),
               music_above_voice_pct=round(float((d_bb < 0).mean() * 100), 2),
               mono_loss_db=round(float(20 * np.log10(mo_rms / st_rms + 1e-9)), 2),
               chains=dict(voice=VOICE_AF, music=MUSIC_AF, under_db=a.under_db, gap_db=a.gap_db))
    json.dump(rep, open(os.path.join(a.out_dir, "mix_report.json"), "w"), indent=1)
    print(json.dumps(rep))
    if a.dur is None and (not (a.target - 1 <= I <= a.target + 1) or TP > -1.0):
        sys.exit("loudness gate FAILED (target ±1 LUFS, TP <= -1)")


if __name__ == "__main__":
    main()
