#!/usr/bin/env python3
"""E2A Weekly audio: voice (never cut/moved) + one music bed with voice-driven ducking + SFX stem -> stems + master.

  python3 tools/weekly/mix_episode.py --props template/weekly/episodes/ep001/props.json \
      --voice voice.mp3 --music music.mp3 --sfx-root template/public/sfx/e2a --out-dir out/

Writes: voice.wav, music.wav (ducked), sfx.wav (stems, 48 kHz stereo) and mix.wav (-14 LUFS integrated, TP <= -1 dBTP,
fixed gain + limiter only, owner rule 10). Then measure with ffmpeg ebur128 (printed).
Ducking: music sits `--bed-db` below its own level while the narrator speaks and rises `--gap-db` in pauses/intro/outro,
with smooth attack/release (no pumping). SFX gains come from the episode (props.sfx[].gain, dB).
No ball-bounce/crowd sounds: SFX only from the E2A library (rule 2, rule 12).
"""
import argparse, json, os, subprocess, sys
import numpy as np

SR = 48000

def decode(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()

def write(path, x, sr=SR):
    x = np.ascontiguousarray(x, dtype=np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(sr), "-i", "-", "-c:a", "pcm_s24le", path],
                   input=x.tobytes(), check=True)

def lufs(path):
    out = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = out[out.rfind("Summary:"):]
    i = float(tail.split("I:")[1].split("LUFS")[0]); tp = float(tail.split("Peak:")[1].split("dBFS")[0])
    lra = float(tail.split("LRA:")[1].split("LU")[0])
    return i, tp, lra

def smooth(env, att, rel):
    out = np.empty_like(env); g = env[0]
    a = np.exp(-1 / (att * 100)); r = np.exp(-1 / (rel * 100))   # env sampled at 100 Hz
    for i, v in enumerate(env):
        g = a * g + (1 - a) * v if v > g else r * g + (1 - r) * v
        out[i] = g
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--props", required=True); ap.add_argument("--voice", required=True); ap.add_argument("--music", required=True)
    ap.add_argument("--sfx-root", required=True); ap.add_argument("--out-dir", required=True)
    ap.add_argument("--bed-db", type=float, default=-17.0, help="music gain under speech (dB, relative to source)")
    ap.add_argument("--gap-db", type=float, default=-10.0, help="music gain in speech pauses / intro / outro")
    ap.add_argument("--voice-db", type=float, default=0.0); ap.add_argument("--target", type=float, default=-14.0)
    ap.add_argument("--music-fade-out", type=float, default=1.4)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    P = json.load(open(a.props)); dur = P["durationSec"]; n = int(round(dur * SR))
    v = decode(a.voice) * 10 ** (a.voice_db / 20)
    voice = np.zeros((n, 2), np.float32); voice[:min(n, len(v))] = v[:n]
    m = decode(a.music); music = np.zeros((n, 2), np.float32); music[:min(n, len(m))] = m[:n]
    # voice activity envelope at 100 Hz -> music gain curve
    hop = SR // 100; frames = n // hop
    rms = np.sqrt(np.mean(voice[:frames * hop, 0].reshape(frames, hop) ** 2, axis=1) + 1e-12)
    speech = (20 * np.log10(rms) > -42).astype(np.float32)
    # bridge tiny gaps between words (< 0.35 s) so the bed does not pump on every syllable
    k = 35; sp = np.convolve(speech, np.ones(k) / k, mode="same") > 0.02
    act = smooth(sp.astype(np.float32), att=0.08, rel=0.45)
    gdb = a.gap_db + (a.bed_db - a.gap_db) * act
    g = 10 ** (np.interp(np.arange(n) / hop, np.arange(frames), gdb) / 20)
    music *= g[:, None]
    fo = int(a.music_fade_out * SR); music[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 2
    fi = int(0.02 * SR); music[:fi] *= np.linspace(0, 1, fi)[:, None]
    sfx = np.zeros((n, 2), np.float32)
    for e in P.get("sfx", []):
        s = decode(os.path.join(a.sfx_root, e["id"] + ".flac")) * 10 ** (e.get("gain", -10) / 20)
        i0 = max(0, int(round(e["t"] * SR))); i1 = min(n, i0 + len(s))
        sfx[i0:i1] += s[:i1 - i0]
    for name, x in (("voice", voice), ("music", music), ("sfx", sfx)):
        write(os.path.join(a.out_dir, f"{name}.wav"), x)
    mix = voice + music + sfx
    tmp = os.path.join(a.out_dir, "_premix.wav"); write(tmp, mix)
    i0, tp0, _ = lufs(tmp)
    gain = a.target - i0
    out = os.path.join(a.out_dir, "mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=false,aresample=48000",
                    "-c:a", "pcm_s24le", out], check=True)
    os.remove(tmp)
    i, tp, lra = lufs(out)
    print(json.dumps({"premix_lufs": i0, "gain_db": round(gain, 2), "mix_lufs": i, "true_peak_dbfs": tp, "lra": lra,
                      "duration": dur, "sfx_events": len(P.get("sfx", []))}))
    if not (a.target - 1 <= i <= a.target + 1) or tp > -1.0:
        sys.exit("loudness gate FAILED (-14 ±1 LUFS, TP <= -1)")

if __name__ == "__main__":
    main()
