#!/usr/bin/env python3
"""THE HIDDEN LAYUP V4 narration (owner brief 2026-11-29 11:37Z, two reads): ONE fresh take by the E2A narrator (Nathaniel
9rR45HW0vcBmpCbkc4m9, eleven_v4, generations_count 1, no voice settings, direction tags per line; 476 cr, flow
jdhVheEqVcoB3IGe9sIi, generation iSdTcVX0P6Pxn6JQA4qJ; Scribe qo6BSIVFhPl9uO18nSlA, 0 cr: the tags fall in silences).
Never regenerate this take. Cuts sit inside measured silences (silencedetect -38 dB).
No time-stretch, no pitch change: the take is split inside its own pauses and only silence is inserted.
  python3 tactical/episodes/hidden-layup-v4/_voice-hidden-layup-v4.py -> public/hidden-layup-v4/voice.wav + hidden-layup-v4.words.json + voice-dynamics.json"""
import json, os, subprocess
import numpy as np
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
RAW = os.path.join(T, "public/hidden-layup-v4/nathaniel-hidden-layup-v4-take-raw.mp3")
OUT = "public/hidden-layup-v4"
GAPS = [(2.27, 0.50),           # after the hook: the hook frame lands
        (4.36, 0.35),           # after "Four screens for one...": O1 exits
        (6.15, 0.40),           # after "five screens for four.": the second screen is set
        (8.33, 0.50),           # after "has to choose.": READ 1 card
        (10.09, 0.30),          # after "If X5 stays home...": X4 runs into O5
        (11.83, 1.40),          # after "four is open at the rim.": the layup, then the reset to the decision frame
        (14.39, 0.50),          # after "help on the cut...": the help is held (X5's route, the roll appears)
        (17.38, 1.30),          # after "HE's the one wide open!": catch and layup by O5
        (18.51, 0.10),          # between "Same action." and "Two finishes." (recap read 1 -> read 2)
        (19.64, 0.80)]          # after "Two finishes.": the recap lands before the lesson
TAIL = 1.4
F = int(0.015 * SR)
LINES = [("hook", "This action gives you two finishes.", 1.0, "A"),
         ("setup", "Box set. Four screens for one... then five screens for four.", 0.5, "A"),
         ("choose", "Now the defense has to choose.", 0.0, "B"),
         ("read1", "If X5 stays home... four is open at the rim.", 0.5, "C"),
         ("read2", "But if X5 jumps to help on the cut...", 0.0, "C"),
         ("roll", "five rolls, and now HE's the one wide open!", 1.0, "D"),
         ("same", "Same action. Two finishes.", 0.0, "E"),
         ("help", "Read the help.", 0.5, "E")]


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
    for w in json.load(open(os.path.join(D, "hidden-layup-v4.words-raw.json")))["words"]:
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
    json.dump(out, open(os.path.join(D, "hidden-layup-v4.words.json"), "w"), indent=0)
    json.dump({"lines": [[l[1], l[2], l[3]] for l in LINES]}, open(os.path.join(D, "voice-dynamics.json"), "w"), indent=1)
    print(f"voice {len(y) / SR:.2f} s, {len(out)} words, last ends {out[-1]['end']}")
