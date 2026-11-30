#!/usr/bin/env python3
"""3-2 ZONE IQ V5.0 narration (owner brief 2026-11-30 11:03Z): ONE take by the permanent E2A narrator (Nathaniel
9rR45HW0vcBmpCbkc4m9, eleven_v4, generations_count 1, no voice settings, direction tags per line; 670 cr, flow
cZ2Nmju1TuEzLRDRE7Z4, generation OYQvOLiw238MsHj1Frpw; Scribe 0 cr). The take holds the 9 master lines + 2 alternative
hooks. Never regenerate this take. Two edits of the SAME take: M = master (30-34 s), S = short (own structure).
No time-stretch, no pitch change: the take is split at the middle of measured silences and each line is PLACED so its
first word starts at a picture anchor (silence fills the rest).
  python3 tactical/episodes/zone32iq/_voice-zone32iq.py -> public/zone32iq/voice-{M,S}.wav + zone32iq-{M,S}.words.json + voice-dynamics-{M,S}.json"""
import json, os, subprocess
import numpy as np
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
RAW = os.path.join(T, "public/zone32iq/take-raw.mp3")
F = int(0.012 * SR)
LINES = [("hook", "This is how you break a three-two zone.", 1.0, "A"),
         ("shape", "Three up top. Two down low.", 0.0, "B"),
         ("move", "Move the ball... and flash your big to the high post.", 0.5, "B"),
         ("watch", "Now watch what happens when the defense reacts.", 0.0, "C"),
         ("help", "The help steps up...", 0.5, "C"),
         ("space", "and the space behind him opens.", 0.5, "D"),
         ("finish", "Time the cut, make the pass, and finish at the rim!", 1.0, "D"),
         ("recap", "Help steps up. Space opens. Baseline cut.", 0.0, "E"),
         ("close", "Attack the middle. Punish the rotation.", 0.5, "E"),
         ("alt1", "Stop shooting over the three-two zone. Go through the middle!", 1.0, "A"),
         ("alt2", "The three-two zone has a hole. Right here.", 1.0, "A")]
# video time (s) of the FIRST WORD of each line (picture anchors from the episode timeline)
PLACE = {"M": {"hook": 0.12, "shape": 2.80, "move": 6.45, "watch": 10.10, "help": 12.85, "space": 14.05, "finish": 16.25, "recap": 21.20, "close": 26.40},
         "S": {"alt1": 0.20, "move": 3.60, "help": 8.30, "space": 9.50, "finish": 11.70, "close": 16.40}}
TOTAL = {"M": 31.6, "S": 21.0}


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
    words = [{"text": w["word"], "start": w["start"], "end": w["end"]} for w in json.load(open(os.path.join(D, "zone32iq.words.json")))]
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
    for mode, place in PLACE.items():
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
            pad = place[k] - lead - t
            assert pad >= -1e-6, (mode, k, "overlaps the previous line by", -pad)
            parts.append(np.zeros(int(round(pad * SR)), np.float32))
            t += pad
            x = v[int(a * SR):int(b * SR)]
            line_t[k] = round(seg[k][0][0]["start"] - a + t, 3)
            for w, s_ in zip(seg[k][0], seg[k][1].split()):
                words_out.append({"text": s_, "start": round(w["start"] - a + t, 3), "end": round(w["end"] - a + t, 3)})
            parts.append(fade(x))
            t += len(x) / SR
        parts.append(np.zeros(int(round(max(0.0, TOTAL[mode] - t) * SR)), np.float32))
        y = np.concatenate(parts)
        for j in range(len(words_out) - 1):
            words_out[j]["end"] = round(min(words_out[j]["end"], words_out[j + 1]["start"]), 3)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le",
                        os.path.join(T, f"public/zone32iq/voice-{mode}.wav")], input=y.tobytes(), check=True)
        json.dump(words_out, open(os.path.join(D, f"zone32iq-{mode}.words.json"), "w"), indent=0)
        json.dump({"lines": [[dict((l[0], l[1]) for l in LINES)[k], meta[k][0], meta[k][1]] for k in order]},
                  open(os.path.join(D, f"voice-dynamics-{mode}.json"), "w"), indent=1)
        report[mode] = {"voice_s": round(len(y) / SR, 3), "words": len(words_out), "last_end": words_out[-1]["end"], "line_start": line_t}
    report["scribe_shift_s"] = {k: round(x, 3) for k, x in shift.items()}
    json.dump(report, open(os.path.join(D, "voice-edit-report.json"), "w"), indent=1)
    print(json.dumps(report, indent=0))


if __name__ == "__main__":
    main()
