#!/usr/bin/env python3
"""DESTROY THE 2-3 ZONE narration (owner brief 2026-12-01 20:07Z): ONE take, Nathaniel eleven_v4, 1,353 cr, flow
5lk26MAYeNNqthXdltMw, generation SgxxdWF6AQ3cFraqXO4L (Scribe 0 cr, tag words removed). Never regenerate.
Modes: A = primary hook (main Reel), B / C = alternative hooks recorded at the end of the same take (C = trial reel).
Same method as the 2-1-2 V4 voice edit: split at measured silences, each line PLACED after the previous one + GAP chosen
for the picture. No time-stretch, no pitch change.
  python3 tactical/episodes/bsdive23/_voice-bsdive23.py -> public/bsdive23/voice-{A,B,C}.wav + bsdive23-{A,B,C}.words.json"""
import json, os, subprocess
import numpy as np
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
RAW = os.path.join(T, "public/bsdive23/take-raw.mp3")
F = int(0.012 * SR)
LINES = [("hook1", "STOP passing around the two-three zone.", 1.0, "A"),
         ("hook2", "Drag the middle defender OUT of the paint... then punish the space BEHIND him.", 0.5, "A"),
         ("setup", "One goes to the top. Three sinks to keep the floor spaced.", 0.0, "B"),
         ("loop", "Four loops across... and pins the top defender.", 0.0, "B"),
         ("base", "Two runs the baseline, and screens the back line.", 0.0, "B"),
         ("gap", "Now One attacks the gap. Watch the middle of the zone...", 0.0, "C"),
         ("step", "The middle defender HAS to step up.", 0.5, "C"),
         ("trig", "THAT is the trigger.", 1.0, "C"),
         ("dive", "Five dives into the space behind him.", 1.0, "D"),
         ("pass", "One hard diagonal pass. Catch. Finish.", 1.0, "D"),
         ("timing", "But the timing is everything. Don't dive early.", 0.5, "E"),
         ("wait", "Wait for him to step up... then attack the space he just left.", 0.5, "E"),
         ("close", "Stop playing around the zone. Make it choose.", 1.0, "E"),
         ("iq", "That's Basketball IQ.", 0.5, "E"),
         ("altB", "STOP letting the two-three zone sit comfortably in the paint. Make the middle step up... then attack behind it.", 1.0, "A"),
         ("altC", "Want a layup against a two-three zone? Move ONE defender... and attack the space he leaves.", 1.0, "A")]
HOOKS = {"A": ["hook1", "hook2"], "B": ["altB"], "C": ["altC"]}
BODY = ["setup", "loop", "base", "gap", "step", "trig", "dive", "pass", "timing", "wait", "close", "iq"]
# silence (s) placed BEFORE each line: what the picture needs (zone lit, the pin lands, the trigger freeze, the dive, the replay)
GAP = {"hook2": 0.25, "altB": 0.0, "altC": 0.0, "setup": 0.35, "loop": 0.15, "base": 0.15, "gap": 0.35, "step": 0.2,
       "trig": 0.25, "dive": 0.3, "pass": 0.1, "timing": 0.9, "wait": 0.2, "close": 0.5, "iq": 0.35}
FIRST = 0.25
TAIL = 1.0


def placements(start, end, seg):
    out = {}
    for mode, hook in HOOKS.items():
        order = hook + BODY
        t, place = FIRST, {}
        for k in order:
            if k != hook[0]:
                t += GAP[k]
            place[k] = round(t, 3)
            t += seg[k][0][-1]["end"] - seg[k][0][0]["start"]
        out[mode] = place
    return out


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
    words = json.load(open(os.path.join(D, "bsdive23.words.json")))
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    seg, i = {}, 0
    for k, text, *_ in LINES:
        n = len(text.split())
        ws = words[i:i + n]
        assert [norm(w["text"]) for w in ws] == [norm(x) for x in text.split()], (k, [w["text"] for w in ws])
        seg[k] = (ws, text)
        i += n
    assert i == len(words), (i, len(words))
    keys = [k for k, *_ in LINES]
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
    meta = {k: (lv, sec) for k, _, lv, sec in LINES}
    report = {}
    PL = placements(start, end, seg)
    for mode, place in PL.items():
        order = list(place)
        parts, words_out, t, line_t = [], [], 0.0, {}
        for n, k in enumerate(order):
            a, b = start[k], end[k]
            lead = seg[k][0][0]["start"] - a
            if lead > 0.25:   # keep at most 0.25 s of the silence before the first word
                a = seg[k][0][0]["start"] - 0.25
                lead = 0.25
            tail = b - seg[k][0][-1]["end"]
            if tail > 0.35:
                b = seg[k][0][-1]["end"] + 0.35
            if n > 0:   # first word = previous line's last word + GAP, but never inside the previous clip's tail
                place[k] = round(max(words_out[-1]["end"] + GAP[k], t + lead), 3)
            pad = place[k] - lead - t
            assert pad >= -1e-3, (mode, k, "overlaps the previous line by", -pad)
            pad = max(0.0, pad)
            parts.append(np.zeros(int(round(pad * SR)), np.float32))
            t += pad
            x = v[int(a * SR):int(b * SR)]
            line_t[k] = round(seg[k][0][0]["start"] - a + t, 3)
            for w, s_ in zip(seg[k][0], seg[k][1].split()):
                words_out.append({"text": s_, "start": round(w["start"] - a + t, 3), "end": round(w["end"] - a + t, 3)})
            parts.append(fade(x))
            t += len(x) / SR
        parts.append(np.zeros(int(round(TAIL * SR)), np.float32))
        y = np.concatenate(parts)
        for j in range(len(words_out) - 1):
            words_out[j]["end"] = round(min(words_out[j]["end"], words_out[j + 1]["start"]), 3)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le",
                        os.path.join(T, f"public/bsdive23/voice-{mode}.wav")], input=y.tobytes(), check=True)
        json.dump(words_out, open(os.path.join(D, f"bsdive23-{mode}.words.json"), "w"), indent=0)
        json.dump({"lines": [[dict((l[0], l[1]) for l in LINES)[k], meta[k][0], meta[k][1]] for k in order]},
                  open(os.path.join(D, f"voice-dynamics-{mode}.json"), "w"), indent=1)
        report[mode] = {"voice_s": round(len(y) / SR, 3), "words": len(words_out), "last_end": words_out[-1]["end"], "line_start": line_t}
    report["scribe_shift_s"] = {k: round(x, 3) for k, x in shift.items()}
    json.dump(report, open(os.path.join(D, "voice-edit-report.json"), "w"), indent=1)
    print(json.dumps(report, indent=0))


if __name__ == "__main__":
    main()
