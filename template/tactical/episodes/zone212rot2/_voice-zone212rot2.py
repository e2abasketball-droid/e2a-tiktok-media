#!/usr/bin/env python3
"""2-1-2 ZONE ROTATIONS V2 narration (owner brief 2026-12-05 10:35Z): ONE Nathaniel take (599 cr, eleven_v4, 1 generation,
no voice settings, tags per line), hooks B and C in the same take. Never regenerate. Lines are cut at measured silences
and PLACED (no time-stretch); the body lines sit at the SAME absolute times for every hook (one shared play), and the
pass releases are FITTED to the hook-A words -> timing.json for tactical/specs/_gen-zone212rot.py --id zone212rot2.

  python3 tactical/episodes/zone212rot2/_voice-zone212rot2.py
   -> public/zone212rot2/voice-{A,B,C}.wav, zone212rot2-{A,B,C}.words.json, timing.json, voice-edit-report.json
"""
import json, os, subprocess
import numpy as np
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
PUB = os.path.join(T, "public", "zone212rot2")
RAW = os.path.join(PUB, "take-raw.mp3")
F = int(0.012 * SR)
LINES = [("hookA", "One pass. Watch the whole zone shift."),
         ("corner1", "Into the corner, the low defender steps out. Ball back out, everyone recovers."),
         ("wing", "To the wing, the nearest guard closes, while the middle protects."),
         ("corner2", "Other corner? Same rule, and the back line shifts across."),
         ("reverse", "Reverse the ball, and the entire defense adjusts together."),
         ("hookB", "Stop watching the ball. Watch the defense."), ("hookC", "Five defenders. One connected system.")]
BODY = ["corner1", "wing", "corner2", "reverse"]
HOOK_AT = 0.3                      # first word; the 2-1-2 formation reveal plays 0.0-0.9 under it
GAP = {"corner1": 0.3, "wing": 0.3, "corner2": 0.25, "reverse": 0.3}
FLIGHT = [0.55, 0.55, 0.55, 0.55, 0.55, 0.55, 0.85, 0.55, 0.9, 0.55]
TAIL = 0.8


def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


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


def segments(v, words):
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    seg, i = {}, 0
    for k, text in LINES:
        n = len(text.split())
        ws = words[i:i + n]
        assert [norm(w["text"]) for w in ws] == [norm(x) for x in text.split()], (k, [w["text"] for w in ws])
        seg[k] = ws
        i += n
    assert i == len(words), (i, len(words))
    keys = [k for k, _ in LINES]
    runs = silent_runs(v)
    cut = {}
    for a, b in zip(keys, keys[1:]):
        lo, hi = seg[a][-1]["end"] - 0.4, seg[b][0]["start"] + 0.08
        cand = [r for r in runs if r[1] > lo and r[0] < hi]
        cut[(a, b)] = max(cand, key=lambda r: r[1] - r[0]) if cand else (seg[a][-1]["end"], seg[b][0]["start"])
    clip = {}
    for j, k in enumerate(keys):
        a = 0.0 if j == 0 else (cut[(keys[j - 1], k)][0] + cut[(keys[j - 1], k)][1]) / 2
        b = len(v) / SR if j == len(keys) - 1 else (cut[(k, keys[j + 1])][0] + cut[(k, keys[j + 1])][1]) / 2
        a = max(a, seg[k][0]["start"] - 0.25)
        b = min(b, seg[k][-1]["end"] + 0.35)
        clip[k] = (a, b)
    return seg, clip


def place(v, seg, clip, hook, fixed=None):
    """hook at HOOK_AT; body lines after it (hook A) or at the hook-A absolute starts (fixed, hooks B/C)"""
    order = [hook] + BODY
    parts, words_out, t, starts = [], [], 0.0, {}
    for n, k in enumerate(order):
        a, b = clip[k]
        lead = seg[k][0]["start"] - a
        if n == 0:
            target = HOOK_AT
        elif fixed:
            target = fixed[k]
            assert target >= words_out[-1]["end"] + 0.15, ("hook overlaps the body", hook, k)
        else:
            target = words_out[-1]["end"] + GAP[k]
        target = max(target, t + lead)
        pad = target - lead - t
        parts.append(np.zeros(int(round(pad * SR)), np.float32))
        t += pad
        starts[k] = round(t + lead, 3)
        for w, s_ in zip(seg[k], dict(LINES)[k].split()):
            words_out.append({"text": s_, "start": round(w["start"] - a + t, 3), "end": round(w["end"] - a + t, 3)})
        parts.append(fade(v[int(a * SR):int(b * SR)]))
        t += (int(b * SR) - int(a * SR)) / SR
    parts.append(np.zeros(int(round(TAIL * SR)), np.float32))
    for j in range(len(words_out) - 1):
        words_out[j]["end"] = round(min(words_out[j]["end"], words_out[j + 1]["start"]), 3)
    return np.concatenate(parts), words_out, starts


def find(words, phrase, after=0.0):
    n = lambda s: "".join(c for c in s.lower() if c.isalnum())
    ph = [n(x) for x in phrase.split()]
    for i in range(len(words) - len(ph) + 1):
        if words[i]["start"] >= after and [n(w["text"]) for w in words[i:i + len(ph)]] == ph:
            return words[i:i + len(ph)]
    raise KeyError(phrase)


def fit(words):
    """pass release times (engine s = video s) from the hook-A words (see docs/02-TIMELINE.md)"""
    P = [0.0] * 10
    f = lambda ph, k=0: find(words, ph)[k]["start"]
    P[0] = max(0.85, f("One pass", 1) + 0.25)                                       # ONE PASS: O1 -> O2 after the 2-1-2 reveal
    P[1] = f("Into the corner", 2) + 0.1 - FLIGHT[1]                                # O2 -> O4 caught on "corner"
    P[2] = f("Ball back out") - 0.1                                                 # O4 -> O2 "ball back out"
    P[3] = max(f("everyone recovers") - 0.1, P[2] + FLIGHT[2] + 0.5)                # O2 -> O1 "everyone recovers"
    P[4] = max(f("To the wing", 2) + 0.05 - FLIGHT[4], P[3] + FLIGHT[3] + 0.5)      # O1 -> O3 caught on "wing"
    P[5] = max(f("Other corner?", 1) + 0.05 - FLIGHT[5], P[4] + FLIGHT[4] + 0.6)    # O3 -> O5 caught on "corner?"
    P[6] = max(f("and the back line") - 0.05, P[5] + FLIGHT[5] + 0.5)               # skip O5 -> O2: back line shifts
    P[7] = max(f("Reverse the ball") - 0.1, P[6] + FLIGHT[6] + 0.5)                 # O2 -> O4 "reverse the ball"
    P[8] = max(f("entire defense") - 0.25, P[7] + FLIGHT[7] + 0.5)                  # skip O4 -> O3
    P[9] = max(f("together.") - 0.2, P[8] + FLIGHT[8] + 0.5)                        # O3 -> O1, the zone resets
    P = [round(x, 3) for x in P]
    for i in range(1, 10):
        assert P[i] >= P[i - 1] + FLIGHT[i - 1] + 0.45, ("hold too short", i, P)
    end_need = max(find(words, "together.")[0]["end"] + 0.9, P[9] + FLIGHT[9] + 1.6)
    return P, round(end_need, 3)


def main():
    v = load(RAW)
    words = json.load(open(os.path.join(D, "zone212rot2.words.json")))
    seg, clip = segments(v, words)
    rep, fixed = {}, None
    for h in ("hookA", "hookB", "hookC"):
        y, w, st = place(v, seg, clip, h, fixed)
        m = h[-1]
        if m == "A":
            fixed = {k: st[k] - (seg[k][0]["start"] - clip[k][0]) * 0 for k in BODY}
            fixed = {k: st[k] for k in BODY}
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le",
                        os.path.join(PUB, f"voice-{m}.wav")], input=y.astype(np.float32).tobytes(), check=True)
        json.dump(w, open(os.path.join(D, f"zone212rot2-{m}.words.json"), "w"), indent=0)
        rep[m] = {"voice_s": round(len(y) / SR, 3), "line_start": st, "last_end": w[-1]["end"]}
        if m == "A":
            P, end_need = fit(w)
            json.dump({"release": P, "end_min": end_need}, open(os.path.join(D, "timing.json"), "w"), indent=1)
            rep["release"], rep["end_min"] = P, end_need
    json.dump(rep, open(os.path.join(D, "voice-edit-report.json"), "w"), indent=1)
    print(json.dumps(rep, indent=0))


if __name__ == "__main__":
    main()
