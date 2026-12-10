#!/usr/bin/env python3
"""Defensive Masterclass P1 - voice fit (0 credits): the ONE Nathaniel take (public/dm1/voice-raw.mp3) is cut only inside
measured pauses (ffmpeg silencedetect -38 dB) and digital silence is inserted so each demonstration has room.
Nothing inside a word is touched; 12 ms fades at every cut. Writes public/dm1/voice.wav + tactical/episodes/dm1/words.json.
  python3 tactical/episodes/dm1/_voice-dm1.py"""
import json, os, subprocess
import numpy as np

SR = 48000
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
EP = os.path.join(T, "tactical", "episodes", "dm1")
PUB = os.path.join(T, "public", "dm1")
# (cut time in the raw take inside a measured pause, inserted silence s, why)
GAPS = [(4.15, 0.90, "hook: five previews + BECOME A DEFENSIVE NIGHTMARE"),
        (9.62, 1.60, "tip 1 wrong: slow motion of the first step"),
        (11.95, 0.60, "tip 1 too far: the open jumper lands"),
        (15.35, 1.60, "tip 1 right: containment payoff"),
        (21.30, 1.40, "tip 2 wrong: the reach and the blow-by"),
        (24.50, 1.80, "tip 2 right: feet, hips, legal position"),
        (27.50, 1.00, "tip 3 wrong: the uncontested jumper"),
        (33.10, 0.80, "tip 3 right: contest replay"),
        (37.90, 1.20, "tip 4 wrong: the open middle lane"),
        (41.05, 1.00, "tip 4 right: hip direction guide in slow motion"),
        (43.60, 1.00, "tip 4 right: the drive goes to the help"),
        (48.35, 1.60, "tip 5 wrong: the lunge and the blow-by"),
        (53.30, 1.80, "tip 5 right: plant, deceleration, push-off"),
        (55.35, 1.00, "closing: all five together"),
        (57.33, 0.30, "closing: freeze before the steal")]
FADE = int(0.012 * SR)


def main():
    raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(PUB, "voice-raw.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                       capture_output=True, check=True).stdout, dtype=np.float32).copy()
    words = json.load(open(os.path.join(EP, "words-raw.json")))
    out, last, shift = [], 0, 0.0
    for t, g, _ in GAPS:
        # the cut must sit in real silence (Scribe can run 0.03-0.24 s late: the audio decides, word ends are clamped)
        i = int(round(t * SR))
        win = raw[i - int(0.04 * SR):i + int(0.04 * SR)]
        assert 20 * np.log10(np.sqrt(np.mean(win ** 2)) + 1e-9) < -38, ("cut not in silence", t)
        for w in words:
            if w["start"] < t < w["end"]:
                w["end"] = round(t - 0.01, 3)
        seg = raw[last:i].copy()
        if last:
            seg[:FADE] *= np.linspace(0, 1, FADE)
        seg[-FADE:] *= np.linspace(1, 0, FADE)
        out += [seg, np.zeros(int(round(g * SR)), np.float32)]
        last = i
    seg = raw[last:].copy()
    seg[:FADE] *= np.linspace(0, 1, FADE)
    out.append(seg)
    y = np.concatenate(out)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", os.path.join(PUB, "voice.wav")],
                   input=y.astype(np.float32).tobytes(), check=True)
    fit = []
    for w in words:
        sh = sum(g for t, g, _ in GAPS if t < w["start"])
        fit.append({"text": w["text"], "start": round(w["start"] + sh, 3), "end": round(w["end"] + sh, 3)})
    json.dump(fit, open(os.path.join(EP, "words.json"), "w"), indent=0)
    json.dump({"take": "voice-raw.mp3 (ElevenLabs flow GXyyGq12TLE7SAwfxQ7m, generation iXvk4pwkH3a23K4H3uiz, 1,383 cr)",
               "raw_s": round(len(raw) / SR, 3), "fit_s": round(len(y) / SR, 3), "gaps": GAPS},
              open(os.path.join(EP, "voice-edit-report.json"), "w"), indent=1)
    print("voice.wav", round(len(y) / SR, 3), "s; words", len(fit))


if __name__ == "__main__":
    main()
