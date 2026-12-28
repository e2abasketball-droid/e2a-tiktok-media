#!/usr/bin/env python3
"""ZONE 2-3 BREAKER V6 narration (owner brief V6.0, 2026-11-28): ONE take by the permanent E2A narrator (Nathaniel
9rR45HW0vcBmpCbkc4m9, eleven_v4, generations_count 1, no voice settings, direction tags per line; 637 cr, flow
ViwslUnjQyCRmCjNH0vh, generation N36XxaBwyW28rpmmnBia; Scribe 0 cr). The take holds the 9 lines of the final script
(Script A hook) + the alternative hook line (Script C) at the end. Never regenerate this take.
No time-stretch, no pitch change: the take is split at the quietest point of a measured gap and only silence is inserted.
  python3 tactical/episodes/zone23v6/_voice-zone23v6.py   -> public/zone23v6/voice-{A,C}.wav + zone23v6-{A,C}.words.json + voice-dynamics-{A,C}.json
  A = hook "Stop passing around the two-three zone!"   C = hook "One catch. Three ways to punish a two-three zone." """
import json, os, subprocess
import numpy as np
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
RAW = os.path.join(T, "public/zone23v6/nathaniel-zone23v6-take-raw.mp3")
F = int(0.012 * SR)
LINES = [("hook", "Stop passing around the two-three zone!", 1.0, "A"),
         ("zone", "Two up top. Three down low. They just shift.", 0.0, "B"),
         ("here", "Want to beat it? Get the ball HERE... at the free-throw line.", 0.5, "B"),
         ("choose", "Now the middle defender has to choose.", 0.0, "C"),
         ("shoot", "If he stays low... SHOOT IT!", 1.0, "D"),
         ("dump", "If he steps up... DUMP IT DOWN!", 1.0, "D"),
         ("kick", "And if the corner defender collapses... KICK IT OUT!", 1.0, "D"),
         ("reads", "One catch. Three reads.", 0.5, "E"),
         ("make", "Don't just move the ball. Make the zone choose.", 0.5, "E")]
ALT = ("hook", "One catch. Three ways to punish a two-three zone.", 1.0, "A")
# silence inserted AFTER the line (s): lets the picture breathe where the play needs it
GAP_AFTER = {"hook": 0.20, "zone": 0.40, "here": 0.40, "choose": 0.30, "shoot": 0.70, "dump": 0.70, "kick": 1.20, "reads": 1.00}


def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def quiet_split(v, a, b):
    """quietest 10 ms point between two words (a = end of one word, b = start of the next)"""
    i0, i1 = int(a * SR), int(b * SR)
    if i1 - i0 < int(0.03 * SR):
        return (a + b) / 2
    h = int(0.005 * SR)
    seg = v[i0:i1] ** 2
    e = np.convolve(seg, np.ones(2 * h) / (2 * h), mode="same")
    return (i0 + int(np.argmin(e[h:-h]) + h)) / SR


def silent_runs(v, thr=-55.0, min_ms=60):
    h = int(0.01 * SR)
    e = [20 * np.log10(np.sqrt((v[i:i + h] ** 2).mean()) + 1e-9) for i in range(0, len(v) - h, h)]
    runs, r0 = [], None
    for i, x in enumerate(e + [0.0]):
        if x < thr and r0 is None:
            r0 = i
        elif x >= thr and r0 is not None:
            if (i - r0) * 10 >= min_ms:
                runs.append((r0 / 100, i / 100))
            r0 = None
    return runs


def fade(s):
    s = s.copy()
    n = min(F, len(s) // 2)
    s[:n] *= np.linspace(0, 1, n)
    s[-n:] *= np.linspace(1, 0, n)
    return s


def main():
    v = load(RAW)
    words = json.load(open(os.path.join(D, "zone23v6.words.json")))   # Scribe words, tags removed (78)
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    allines = LINES + [("alt", ALT[1], ALT[2], ALT[3])]
    seg, i = {}, 0
    for k, text, *_ in allines:
        n = len(text.split())
        ws = words[i:i + n]
        assert [norm(w["text"]) for w in ws] == [norm(x) for x in text.split()], (k, [w["text"] for w in ws])
        seg[k] = (ws, text)
        i += n
    assert i == len(words), (i, len(words))
    keys = [k for k, *_ in allines]
    # Scribe word times run 0.03-0.24 s LATE against the audio (measured: silent runs < -55 dBFS). Each line boundary is
    # snapped to the measured silent run between the two lines; the split is the middle of that run and every word of a
    # line is shifted by the mean of its start/end corrections (so captions and cuts follow the real audio).
    runs = silent_runs(v)
    gap = {}
    for a, b in zip(keys, keys[1:]):
        lo, hi = seg[a][0][-1]["end"] - 0.40, seg[b][0][0]["start"] + 0.08
        cand = [r for r in runs if r[1] > lo and r[0] < hi]
        assert cand, (a, b)
        gap[(a, b)] = max(cand, key=lambda r: r[1] - r[0])
    start, end, shift = {keys[0]: 0.0}, {}, {}
    for a, b in zip(keys, keys[1:]):
        r = gap[(a, b)]
        end[a] = start[b] = (r[0] + r[1]) / 2
    end[keys[-1]] = len(v) / SR
    for i, k in enumerate(keys):
        corr = []
        if i > 0:
            corr.append(gap[(keys[i - 1], k)][1] - seg[k][0][0]["start"])
        if i < len(keys) - 1:
            corr.append(gap[(k, keys[i + 1])][0] - seg[k][0][-1]["end"])
        shift[k] = sum(corr) / len(corr)
    for k in keys:
        seg[k] = ([{**w, "start": w["start"] + shift[k], "end": w["end"] + shift[k]} for w in seg[k][0]], seg[k][1])
    bounds = {(a, b): start[b] for a, b in zip(keys, keys[1:])}
    report = {}
    for mode in ("A", "C"):
        order = (["alt"] if mode == "C" else ["hook"]) + [k for k, *_ in LINES[1:]]
        parts, words_out, t = [], [], 0.0
        for k in order:
            a, b = start[k], end[k]
            if k == "alt":   # the alt line opens the video: same lead-in as the A hook (0.10 s of silence)
                a = max(a, seg[k][0][0]["start"] - 0.10)
            if k == "hook":
                a = max(0.0, seg[k][0][0]["start"] - 0.10)
            x = v[int(a * SR):int(b * SR)]
            text = seg[k][1].split()
            for w, s in zip(seg[k][0], text):
                words_out.append({"text": s, "start": round(w["start"] - a + t, 3), "end": round(w["end"] - a + t, 3)})
            g = GAP_AFTER.get("hook" if k == "alt" else k, 0.0)
            parts += [fade(x), np.zeros(int(g * SR), np.float32)]
            t += len(x) / SR + g
        y = np.concatenate(parts)
        for j in range(len(words_out) - 1):
            words_out[j]["end"] = round(min(words_out[j]["end"], words_out[j + 1]["start"]), 3)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le",
                        os.path.join(T, f"public/zone23v6/voice-{mode}.wav")], input=y.tobytes(), check=True)
        json.dump(words_out, open(os.path.join(D, f"zone23v6-{mode}.words.json"), "w"), indent=0)
        lines = [ALT if mode == "C" else LINES[0]] + LINES[1:]
        json.dump({"lines": [[l[1], l[2], l[3]] for l in lines]}, open(os.path.join(D, f"voice-dynamics-{mode}.json"), "w"), indent=1)
        report[mode] = {"voice_s": round(len(y) / SR, 3), "words": len(words_out), "last_end": words_out[-1]["end"]}
    report["splits"] = {f"{a}|{b}": round(x, 3) for (a, b), x in bounds.items()}
    report["scribe_shift_s"] = {k: round(x, 3) for k, x in shift.items()}
    json.dump(report, open(os.path.join(D, "voice-edit-report.json"), "w"), indent=1)
    print(json.dumps(report))


if __name__ == "__main__":
    main()
