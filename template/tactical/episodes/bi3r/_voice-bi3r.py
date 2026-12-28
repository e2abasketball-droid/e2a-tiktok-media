#!/usr/bin/env python3
"""bi3r voice assembly (0 credits): corrects the TTS word timings against the audio (silencedetect anchors; the TTS
alignment drifts up to +0.33 s after 20 s) and opens editorial gaps between lines (layup / three / switch / finish beats).
  python3 _voice-bi3r.py --take take.mp3 --out-wav voice.wav --out-words words.json"""
import argparse, json, os, subprocess
D = os.path.dirname(os.path.abspath(__file__))
# (tts s, real s) anchors measured with ffmpeg silencedetect (noise -40 dB, d 0.1) on the take, 2026-12-05
ANCH = [(0.08, 0.08), (2.04, 1.945), (2.32, 2.25), (3.52, 3.438), (3.82, 3.695), (4.72, 4.593), (4.96, 4.854), (5.4, 5.352),
        (5.52, 5.484), (6.8, 6.634), (6.96, 6.912), (7.6, 7.579), (7.68, 7.683), (9.76, 9.608), (10.133, 9.906), (13.4, 13.309),
        (13.667, 13.537), (15.686, 15.438), (15.756, 15.719), (18.762, 18.664), (19.029, 18.896), (20.962, 20.672),
        (21.042, 20.862), (22.562, 22.235), (22.864, 22.529), (23.722, 23.46), (23.762, 23.628), (24.642, 24.533),
        (25.018, 24.791), (26.802, 26.5)]
LINE_N = [6, 4, 4, 18, 11, 8, 11, 12, 4, 7]           # words per script line
KEYS = ["hook1", "hook2", "setup", "read1", "read2", "open2", "read3", "open3", "recap", "close"]
GAP_AFTER = {"hook2": 0.35, "setup": 0.25, "read1": 1.1, "open2": 1.2, "read3": 0.25, "open3": 0.8, "recap": 0.35}
PAD = 0.06                                              # keep this much of the silence on each side of a line


def fix(t):
    for (a, ra), (b, rb) in zip(ANCH, ANCH[1:]):
        if a <= t <= b:
            return ra + (rb - ra) * (t - a) / (b - a)
    return t + (ANCH[-1][1] - ANCH[-1][0])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--take"); ap.add_argument("--out-wav"); ap.add_argument("--out-words")
    a = ap.parse_args()
    W = json.load(open(os.path.join(D, "bi3r.words-raw.json")))
    for w in W:
        w["start"], w["end"] = round(fix(w["start"]), 3), round(fix(w["end"]), 3)
    out, segs, i, t = [], [], 0, 0.0
    for k, n in zip(KEYS, LINE_N):
        seg = W[i:i + n]; i += n
        s, e = max(0.0, seg[0]["start"] - PAD), seg[-1]["end"] + PAD
        off = t - s
        out += [{"text": w["text"], "start": round(w["start"] + off, 3), "end": round(w["end"] + off, 3), "line": k} for w in seg]
        segs.append((s, e, t)); t += (e - s) + GAP_AFTER.get(k, 0.0)
    assert i == len(W)
    filt, labels = [], []
    for j, (s, e, at) in enumerate(segs):
        ms = int(round(at * 1000))
        filt.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={e - s - 0.02:.3f}:d=0.02,adelay={ms}|{ms}[s{j}]")
        labels.append(f"[s{j}]")
    filt.append("".join(labels) + f"amix=inputs={len(segs)}:normalize=0,apad=pad_dur=0.5[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.take, "-filter_complex", ";".join(filt), "-map", "[o]", "-ar", "48000", "-ac", "1", a.out_wav], check=True)
    json.dump(out, open(a.out_words, "w"), indent=0)
    print(json.dumps({"voice_end": round(t, 3), "words": len(out), "segments": [[round(x, 3) for x in s] for s in segs]}))
