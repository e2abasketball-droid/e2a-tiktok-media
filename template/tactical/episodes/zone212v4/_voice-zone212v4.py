#!/usr/bin/env python3
"""2-1-2 ZONE V4 narration (owner brief 2026-11-30 22:47Z): ONE take, Nathaniel eleven_v4, 1,096 cr, flow
xgPyymIrPIftDbxe3Wr4, generation j0JZUICIeiZaVS3elHJB (Scribe 0 cr). Never regenerate. Modes: A = primary hook, B / C =
alternative hooks A / B from the same take. Adapted from the V3 script below.
V3 notes: 2-1-2 ZONE V3 narration (owner brief 2026-11-30 18:32Z): ONE NEW take by the permanent E2A narrator (Nathaniel
9rR45HW0vcBmpCbkc4m9, eleven_v4, generations_count 1, no voice settings, direction tags per line; 776 cr, flow
JPdxiUiw01porQ6xOCvj, generation ddlHBQBsjmfYS5W9yjlN; Scribe 0 cr, tags removed from the word list). Never regenerate.
Same method as V2 (_voice-zone212v4.py): split at measured silences, each line PLACED after the previous one + GAP chosen
for the picture. No time-stretch, no pitch change.
  python3 tactical/episodes/zone212v4/_voice-zone212v4.py -> public/zone212v4/voice-A.wav + zone212v4-A.words.json"""
import json, os, subprocess
import numpy as np
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
RAW = os.path.join(T, "public/zone212v4/take-raw.mp3")
F = int(0.012 * SR)
LINES = [("intro", "Want to BREAK a two-one-two zone?", 1.0, "A"),
         ("promise", "One wing pass. FOUR ways to punish it.", 1.0, "A"),
         ("form", "Two up, one in the middle, two down low.", 0.0, "B"),
         ("wing", "Get the ball to the wing, and make the defense choose.", 0.5, "C"),
         ("shoot", "If the low defender stays, and the top can't recover... SHOOT.", 1.0, "D"),
         ("dump", "But if the low defender flies out, punish the space behind him.", 1.0, "D"),
         ("middle", "If the middle defender drops... the HIGH POST opens.", 1.0, "D"),
         ("kick", "And if the top defender helps? Kick it out. Make them pay.", 1.5, "D"),
         ("recap", "Shoot. Dump. Middle. Kick.", 0.8, "E"),
         ("lesson", "One wing catch. Four reads.", 0.5, "E"),
         ("close", "That's how you attack a two-one-two zone.", 0.5, "E"),
         ("altA", "A two-one-two zone looks solid. Until you attack THIS gap.", 1.0, "A"),
         ("altB", "Struggling against a two-one-two zone? Watch what happens when the ball hits the wing.", 1.0, "A")]
HOOKS = {"A": ["intro", "promise"], "B": ["altA"], "C": ["altB"]}
BODY = ["form", "wing", "shoot", "dump", "middle", "kick", "recap", "lesson", "close"]
# silence (s) placed BEFORE each line: the picture needs it (layers lit, the wing pass, the shot flies, the reset)
GAP = {"promise": 0.15, "altA": 0.0, "altB": 0.0, "form": 0.45, "wing": 0.25, "shoot": 0.5, "dump": 1.5, "middle": 1.5,
       "kick": 1.9, "recap": 1.4, "lesson": 0.2, "close": 0.3}
FIRST = 0.30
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
    words = json.load(open(os.path.join(D, "zone212v4.words.json")))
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
            assert pad >= -1e-6, (mode, k, "overlaps the previous line by", -pad)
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
                        os.path.join(T, f"public/zone212v4/voice-{mode}.wav")], input=y.tobytes(), check=True)
        json.dump(words_out, open(os.path.join(D, f"zone212v4-{mode}.words.json"), "w"), indent=0)
        json.dump({"lines": [[dict((l[0], l[1]) for l in LINES)[k], meta[k][0], meta[k][1]] for k in order]},
                  open(os.path.join(D, f"voice-dynamics-{mode}.json"), "w"), indent=1)
        report[mode] = {"voice_s": round(len(y) / SR, 3), "words": len(words_out), "last_end": words_out[-1]["end"], "line_start": line_t}
    report["scribe_shift_s"] = {k: round(x, 3) for k, x in shift.items()}
    json.dump(report, open(os.path.join(D, "voice-edit-report.json"), "w"), indent=1)
    print(json.dumps(report, indent=0))


if __name__ == "__main__":
    main()
