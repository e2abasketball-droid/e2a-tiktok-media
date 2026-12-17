#!/usr/bin/env python3
"""THE HIDDEN LAYUP V3 narration (owner brief 2026-11-28 23:55Z): ONE fresh take by the E2A narrator (Nathaniel
9rR45HW0vcBmpCbkc4m9, eleven_v4, generations_count 1, no voice settings, direction tags per line; 561 cr, flow
xRM0Ja95zyryxm7316Uq, generation 8xQKBxdADsK8uX6toxs0; Scribe dhnQyVOk3tgk0bO6Sqs9, 0 cr: the tags fall in silences).
Never regenerate this take. Cuts sit inside measured silences (silencedetect -38 dB).
No time-stretch, no pitch change: the take is split inside its own pauses and only silence is inserted.
  python3 tactical/episodes/hidden-layup/_voice-hidden-layup-v3.py -> public/hidden-layup-v3/voice.wav + hidden-layup-v3.words.json + voice-dynamics.json"""
import json, os, subprocess
import numpy as np
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
RAW = os.path.join(T, "public/hidden-layup-v3/nathaniel-hidden-layup-v3-take-raw.mp3")
OUT = "public/hidden-layup-v3"
GAPS = [(2.42, 0.30),           # after the hook: the hook frame lands
        (3.18, 0.40),           # after "Box set.": the box is shown before the first action
        (7.86, 0.50),           # after "follows.": O1 into the corner, the camera turns back to O4
        (14.33, 0.30),          # after "into five...": X4's plant against O5 (slow motion)
        (16.30, 0.50),          # after "long way around!": the separation is held in one shot
        (20.09, 1.20),          # after "Easy finish.": the make, then the replay starts
        (21.91, 1.00)]          # after "That's screen the screener.": the replay graphics land
TAIL = 0.9
F = int(0.015 * SR)
LINES = [("hook", "Watch how number four gets wide open.", 1.0, "A"),
         ("box", "Box set. Four sets the first screen.", 0.5, "A"),
         ("one", "One cuts to the corner, and his defender follows.", 0.0, "B"),
         ("real", "But the real target is the screener.", 0.0, "C"),
         ("now", "Now five screens for four.", 0.5, "C"),
         ("long", "His defender runs into five... and has to take the long way around!", 1.0, "D"),
         ("rim", "Four is already at the rim. One pass. Easy finish.", 1.0, "D"),
         ("thats", "That's screen the screener.", 0.0, "E"),
         ("sets", "The first screen sets up the second.", 0.5, "E")]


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
    sil = [g[1] for g in GAPS] + [TAIL]
    parts, offs, t = [], [], 0.0
    for (a, b), g in zip(zip(cuts, cuts[1:]), sil):
        seg = v[int(a * SR):int(b * SR)]
        offs.append((a, b, t))
        parts += [fade(seg), np.zeros(int(g * SR), np.float32)]
        t += len(seg) / SR + g
    y = np.concatenate(parts)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le",
                    os.path.join(T, OUT, "voice.wav")], input=y.tobytes(), check=True)
    raw, inside = [], False                 # drop the direction tags (multi-word tags too: "[low, building suspense]")
    for w in json.load(open(os.path.join(D, "hidden-layup-v3.words-raw.json")))["words"]:
        if w.get("type") != "word":
            continue
        if w["text"].startswith("["):
            inside = True
        if not inside:
            raw.append(w)
        if w["text"].endswith("]"):
            inside = False
    script = " ".join(l[1] for l in LINES).split()
    assert len(raw) == len(script), (len(raw), len(script))
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    out = []
    for w, s in zip(raw, script):
        assert norm(w["text"]) == norm(s), (w["text"], s)
        m = (w["start"] + w["end"]) / 2
        a, b, o = next(x for x in offs if x[0] <= m < x[1])
        out.append({"text": s, "start": round(w["start"] - a + o, 3), "end": round(w["end"] - a + o, 3)})
    for i in range(len(out) - 1):
        out[i]["end"] = round(min(out[i]["end"], out[i + 1]["start"]), 3)
    json.dump(out, open(os.path.join(D, "hidden-layup-v3.words.json"), "w"), indent=0)
    json.dump({"lines": [[l[1], l[2], l[3]] for l in LINES]}, open(os.path.join(D, "voice-dynamics.json"), "w"), indent=1)
    print(f"voice {len(y) / SR:.2f} s, {len(out)} words, last ends {out[-1]['end']}")
