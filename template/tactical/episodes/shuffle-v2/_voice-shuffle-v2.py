#!/usr/bin/env python3
"""SHUFFLE CUT V2 narration (owner brief 2026-11-28 20:09Z): ONE fresh take by the E2A narrator (Nathaniel
9rR45HW0vcBmpCbkc4m9, eleven_v4, generations_count 1, no voice settings, direction tags per line; 637 cr, flow
ssttvjJvWH9wE43Bxuml, generation 4QR6PvLQcpyQuR91UjcX; Scribe aligned 73 words, the bracketed direction tags fall in
measured silences (-86 dBFS), i.e. they were not spoken). Never regenerate this take.
No time-stretch, no pitch change: the take is split mid-gap and only silence is inserted (two edit beats: the full play in real
time after "This is the Shuffle Cut.", the make after "there's your layup!").
  python3 tactical/episodes/shuffle-v2/_voice-shuffle-v2.py -> public/shuffle-v2/voice.wav + shuffle-v2.words.json + voice-dynamics.json"""
import json, os, subprocess
import numpy as np
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
RAW = os.path.join(T, "public/shuffle-v2/nathaniel-shuffle-v2-take-raw.mp3")
GAPS = [(5.80, 0.70),           # after "Shuffle Cut.": the full play reaches the make in real time
        (10.85, 0.35),          # after "defender.": the screen is seen set before the cut
        (22.00, 0.60)]          # after "rim!": the make and the net land before the takeaway
F = int(0.015 * SR)
LINES = [("hook", "One screen. One cut. And the defense is already late!", 1.0, "A"),
         ("name", "This is the Shuffle Cut.", 0.5, "A"),
         ("swing", "The ball swings to the wing...", 0.0, "B"),
         ("sets", "and the big sets the back screen, right behind the defender.", 0.0, "B"),
         ("watch", "Now watch the cutter!", 0.5, "C"),
         ("explodes", "He changes pace... plants... and explodes off the screener's shoulder!", 1.0, "C"),
         ("chasing", "His defender is stuck chasing, a full step behind.", 0.5, "D"),
         ("rim", "The pass hits him in stride, and he's straight to the rim!", 1.0, "D"),
         ("speed", "Great offense isn't just about speed.", 0.0, "E"),
         ("timing", "It's about perfect timing.", 0.5, "E")]


def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def fade(s):
    s = s.copy()
    s[:F] *= np.linspace(0, 1, F)
    s[-F:] *= np.linspace(1, 0, F)
    return s


if __name__ == "__main__":
    v = load(RAW)
    cuts = [0.0] + [g[0] for g in GAPS] + [len(v) / SR]
    sil = [g[1] for g in GAPS] + [0.0]
    parts, offs, t = [], [], 0.0
    for (a, b), g in zip(zip(cuts, cuts[1:]), sil):
        seg = v[int(a * SR):int(b * SR)]
        offs.append((a, b, t))
        parts += [fade(seg), np.zeros(int(g * SR), np.float32)]
        t += len(seg) / SR + g
    y = np.concatenate(parts)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le",
                    os.path.join(T, "public/shuffle-v2/voice.wav")], input=y.tobytes(), check=True)
    raw = [w for w in json.load(open(os.path.join(D, "shuffle-v2.words-raw.json")))["words"] if w.get("type") == "word" and not w["text"].startswith("[") and not w["text"].endswith("]")]
    script = " ".join(l[1] for l in LINES).split()
    assert len(raw) == len(script), (len(raw), len(script))
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    out = []
    for w, s in zip(raw, script):
        assert norm(w["text"]) == norm(s), (w["text"], s)
        m = (w["start"] + w["end"]) / 2
        a, b, o = next(x for x in offs if x[0] <= m < x[1])
        out.append({"text": s, "start": round(w["start"] - a + o, 3), "end": round(w["end"] - a + o, 3)})   # script spelling and punctuation
    for i in range(len(out) - 1):
        out[i]["end"] = round(min(out[i]["end"], out[i + 1]["start"]), 3)
    json.dump(out, open(os.path.join(D, "shuffle-v2.words.json"), "w"), indent=0)
    json.dump({"lines": [[l[1], l[2], l[3]] for l in LINES]}, open(os.path.join(D, "voice-dynamics.json"), "w"), indent=1)
    print(f"voice {len(y) / SR:.2f} s, {len(out)} words, last ends {out[-1]['end']}")
