#!/usr/bin/env python3
"""THE HIDDEN LAYUP narration (owner brief 2026-11-28 22:47Z): ONE fresh take by the E2A narrator (Nathaniel
9rR45HW0vcBmpCbkc4m9, eleven_v4, generations_count 1, no voice settings, direction tags per line; 585 cr, flow
Nr8Z7iXHdiFpVpgmCIRk, generation KGDkglGwR66TutKU5YVI; Scribe words OSf0acVvzbYeSht9826o: the bracketed tags fall in
measured silences (silencedetect -38 dB), i.e. they were not spoken). Never regenerate this take.
No time-stretch, no pitch change: the take is split inside its own pauses and only silence is inserted.
  python3 tactical/episodes/hidden-layup/_voice-hidden-layup.py -> public/hidden-layup/voice.wav + hidden-layup.words.json + voice-dynamics.json"""
import json, os, subprocess
import numpy as np
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
RAW = os.path.join(T, "public/hidden-layup/nathaniel-hidden-layup-take-raw.mp3")
GAPS = [(5.12, 1.30),           # after "inbound.": the box set is labelled player by player
        (8.96, 0.50),           # after "defenders.": X4's show on the corner cut is seen
        (11.90, 0.30),          # after "across...": O5's feet are set before the cut
        (16.20, 0.30),          # after "screen...": X4's contact lands
        (18.38, 1.80)]          # after "rim!": the make and the net, then the replay starts
TAIL = 1.2
F = int(0.015 * SR)
LINES = [("hook", "The first screen? That's not even the real play.", 1.0, "A"),
         ("name", "This is a screen-the-screener inbound.", 0.5, "A"),
         ("first", "Four sets the first screen, and the corner cut pulls two defenders.", 0.0, "B"),
         ("watch", "But watch the screener...", 0.0, "C"),
         ("five", "Five steps across...", 0.5, "C"),
         ("cutter", "and now FOUR is the cutter!", 1.0, "D"),
         ("into", "His defender runs straight into the second screen...", 0.5, "D"),
         ("rim", "and the inbounder finds him at the rim!", 1.0, "D"),
         ("thats", "That's screen-the-screener.", 0.0, "E"),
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
                    os.path.join(T, "public/hidden-layup/voice.wav")], input=y.tobytes(), check=True)
    raw, inside = [], False                 # drop the direction tags (multi-word tags too: "[low, building suspense]")
    for w in json.load(open(os.path.join(D, "hidden-layup.words-raw.json")))["words"]:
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
    json.dump(out, open(os.path.join(D, "hidden-layup.words.json"), "w"), indent=0)
    json.dump({"lines": [[l[1], l[2], l[3]] for l in LINES]}, open(os.path.join(D, "voice-dynamics.json"), "w"), indent=1)
    print(f"voice {len(y) / SR:.2f} s, {len(out)} words, last ends {out[-1]['end']}")
