#!/usr/bin/env python3
"""2-1-2 ZONE ROTATIONS V1 narration: ONE Nathaniel take (eleven_v4, 1 generation, no voice settings, tags per line), the
hooks B and C recorded in the same take. Never regenerate. Lines are cut at measured silences and PLACED for the
picture (no time-stretch, no pitch change); the pass times are then FITTED to the placed words and written to
timing.json for the play spec (the basketball follows the words' timing, never the other way round for positions).

  python3 tactical/episodes/zone212rot/_voice-zone212rot.py   (needs public/zone212rot/take-raw.mp3 + zone212rot.words.json)
   -> public/zone212rot/voice-{A,B,C}.wav, zone212rot-{A,B,C}.words.json, timing.json, voice-edit-report.json
"""
import json, os, subprocess
import numpy as np
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
PUB = os.path.join(T, "public", "zone212rot")
RAW = os.path.join(PUB, "take-raw.mp3")
F = int(0.012 * SR)
LINES = [("hookA", "STOP chasing the ball."), ("space", "Defend the space."),
         ("wing", "Ball to the wing: the nearest guard steps out, the other protects the middle."),
         ("corner", "Into the corner? The low defender closes out, and the back line shifts across."),
         ("reverse", "Reverse the ball. Same rules, other side."), ("skip", "Skip it back? All five move together."),
         ("close", "Defend the space."), ("hookB", "Watch how five defenders move as one."),
         ("hookC", "This is what a connected zone looks like.")]
BODY = ["space", "wing", "corner", "reverse", "skip"]   # "close" is recorded but not used (keeps the reel under ~20 s)
# earliest start (s) of each line and minimum silence before it (chosen for the picture; no silence > 2.9 s)
EARLIEST = {"hook": 0.15, "space": 0.0, "wing": 4.9, "corner": 0.0, "reverse": 0.0, "skip": 0.0, "close": 0.0}
GAP = {"space": 0.16, "wing": 0.3, "corner": 0.3, "reverse": 0.3, "skip": 0.3, "close": 0.4}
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


def place(v, seg, clip, hook):
    order = [hook] + (BODY if hook == "hookA" else [k for k in BODY if k != "space"])
    parts, words_out, t, starts = [], [], 0.0, {}
    for n, k in enumerate(order):
        a, b = clip[k]
        lead = seg[k][0]["start"] - a
        kk = "hook" if k.startswith("hook") else k
        target = EARLIEST[kk] if n == 0 else max(words_out[-1]["end"] + GAP[k], EARLIEST[kk])
        if hook != "hookA" and k == "space":
            target = max(target, words_out[-1]["end"] + GAP[k])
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
    P[0] = find(words, "STOP")[0]["start"] + 0.3                                    # first pass leaves on STOP
    P[4] = find(words, "Ball to the wing")[3]["start"] + 0.05 - FLIGHT[4]          # O3 catches on "wing"
    for i in (1, 2, 3):
        P[i] = P[0] + (P[4] - P[0]) * i / 4                                          # the zone's first circuit, even rhythm
    P[5] = find(words, "protects the middle")[0]["start"]                           # to the corner; caught before "Into the corner?"
    P[6] = find(words, "and the back line")[0]["start"] - 0.05                      # skip O5 -> O2: "the back line shifts across"
    P[7] = find(words, "Same rules")[0]["start"] - 0.3                              # O2 -> O4: "same rules, other side"
    P[8] = find(words, "Skip it back")[0]["start"] - 0.1                            # skip O4 -> O3 on "Skip"
    P[9] = max(find(words, "move together")[0]["start"] - 0.3, P[8] + FLIGHT[8] + 0.5)
    P = [round(x, 3) for x in P]
    for i in range(1, 10):
        assert P[i] >= P[i - 1] + FLIGHT[i - 1] + 0.45, ("hold too short", i, P)
    end_need = find(words, "together.")[0]["end"] + 0.9
    return P, round(end_need, 3)


def main():
    v = load(RAW)
    words = json.load(open(os.path.join(D, "zone212rot.words.json")))
    seg, clip = segments(v, words)
    rep = {}
    for h in ("hookA", "hookB", "hookC"):
        y, w, st = place(v, seg, clip, h)
        m = h[-1]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le",
                        os.path.join(PUB, f"voice-{m}.wav")], input=y.astype(np.float32).tobytes(), check=True)
        json.dump(w, open(os.path.join(D, f"zone212rot-{m}.words.json"), "w"), indent=0)
        rep[m] = {"voice_s": round(len(y) / SR, 3), "line_start": st, "last_end": w[-1]["end"]}
        if m == "A":
            P, end_need = fit(w)
            json.dump({"release": P, "end_min": end_need}, open(os.path.join(D, "timing.json"), "w"), indent=1)
            rep["release"] = P
    json.dump(rep, open(os.path.join(D, "voice-edit-report.json"), "w"), indent=1)
    print(json.dumps(rep, indent=0))


if __name__ == "__main__":
    main()
