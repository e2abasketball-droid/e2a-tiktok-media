#!/usr/bin/env python3
"""bob3 narration (Baseline out-of-bounds, three reads; owner master prompt 2026-12-04): ONE take by the E2A narrator
(Nathaniel 9rR45HW0vcBmpCbkc4m9, eleven_v4, generations_count 1, no voice settings, direction tags per line).
Owner OK on the decision card 2026-12-04 12:30Z. 809 cr, flow nLcdrPAw8xWiY2vvnlH8, generation jJZFHUmucktxcdkC2kor.
Word timings come from the speech call itself (bob3.words-raw.json): no Scribe spend. NEVER regenerate this take.
The take holds hook A (main) and, at the end, hook B (trial). Both versions are cut from it.
Cuts sit inside measured silences (silencedetect -38 dB, 0.08 s). No time-stretch, no pitch change: only silence is inserted.
  python3 tactical/episodes/bob3/_voice-bob3.py A|B|C -> public/bob3/voice_{A,B,C}.wav (C = hook preview only) + bob3/words_{A,B}.json + voice-dynamics_{A,B}.json"""
import json, os, subprocess, sys
import numpy as np

SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
RAW = os.path.join(T, "public/bob3/nathaniel-bob3-take-raw.mp3")
F = int(0.015 * SR)
TAIL = 1.0
# key, raw segment (s), silence inserted after it (s), dynamics weight, dynamics section
SEG = {"hook": (0.00, 2.60, 0.25, 1.0, "A"), "promise": (2.60, 5.60, 0.00, 0.5, "A"), "setup": (5.60, 8.75, 0.00, 0.0, "B"),
       "read1": (8.75, 11.95, 0.90, 0.5, "B"),          # O2's layup lands
       "read2": (11.95, 18.05, 0.00, 0.0, "C"), "open2": (18.05, 19.75, 0.70, 1.0, "C"),   # the shot flies
       "read3": (19.75, 22.74, 0.30, 0.0, "D"),          # X5 commits to the switch
       "open3": (22.74, 25.65, 0.60, 1.0, "D"),          # O5's layup lands
       "lesson": (25.65, 28.47, 0.20, 0.0, "E"), "close": (28.47, 31.55, 0.00, 0.5, "E"),
       "hookB": (31.62, 35.24, 0.25, 1.0, "A"),
       "hookC": (25.65, 28.47, 0.25, 1.0, "A")}       # preview only: the lesson line used as a cold open
TEXT = {"hook": "STOP wasting your baseline inbounds.", "promise": "This one set gives you three ways to score.",
        "setup": "Ball on the left. Five sets a back screen for two.", "read1": "If his defender gets caught... two is open at the rim.",
        "read2": "If not, two clears through. Four and five screen back to back... and one comes flying off them.",
        "open2": "Wide open on the wing!", "read3": "But if five's defender switches out to stop the shot...",
        "open3": "five keeps going. Nobody's left at the rim!", "lesson": "Every screen here creates a second threat.",
        "close": "Run it. Read it. Save it for your next game.", "hookB": "The most dangerous player in this inbound isn't the first cutter.",
        "hookC": "Every screen here creates a second threat."}
BODY = ["promise", "setup", "read1", "read2", "open2", "read3", "open3", "lesson", "close"]


def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def fade(s):
    s = s.copy()
    s[:F] *= np.linspace(0, 1, F)
    s[-F:] *= np.linspace(1, 0, F)
    return s


def raw_words():
    res, inside = [], False            # drop the direction tags (multi-word tags too)
    for w in json.load(open(os.path.join(D, "bob3.words-raw.json")))["words"]:
        if w["text"].startswith("["):
            inside = True
        if not inside:
            res.append(w)
        if w["text"].endswith("]"):
            inside = False
    return res


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "A"
    order = [{"A": "hook", "B": "hookB", "C": "hookC"}[mode]] + BODY
    v = load(RAW)
    rw = raw_words()
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    parts, out, dyn, t = [], [], [], 0.0
    for k in order:
        a, b, gap, wgt, sec = SEG[k]
        seg = v[int(a * SR):int(b * SR)]
        ws = [w for w in rw if a <= (w["start"] + w["end"]) / 2 < b]
        script = TEXT[k].split()
        assert [norm(w["text"]) for w in ws] == [norm(x) for x in script], (k, [w["text"] for w in ws])
        out += [{"text": s, "start": round(w["start"] - a + t, 3), "end": round(w["end"] - a + t, 3)} for w, s in zip(ws, script)]
        dyn.append([TEXT[k], wgt, sec])
        parts += [fade(seg), np.zeros(int((gap if k != order[-1] else TAIL) * SR), np.float32)]
        t += len(seg) / SR + (gap if k != order[-1] else TAIL)
    for i in range(len(out) - 1):
        out[i]["end"] = round(min(out[i]["end"], out[i + 1]["start"]), 3)
    y = np.concatenate(parts)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le",
                    os.path.join(T, f"public/bob3/voice_{mode}.wav")], input=y.tobytes(), check=True)
    json.dump(out, open(os.path.join(D, f"words_{mode}.json"), "w"), indent=0)
    json.dump({"lines": dyn}, open(os.path.join(D, f"voice-dynamics_{mode}.json"), "w"), indent=1)
    print(f"mode {mode}: voice {len(y) / SR:.2f} s, {len(out)} words, last ends {out[-1]['end']}")
