#!/usr/bin/env python3
"""bi3r V02 voice assembly (0 credits). The TTS word timings drift late (V01: up to +0.33 s after 20 s), so they are
re-anchored on the take's own silences (ffmpeg silencedetect -40 dB, 0.1 s): every TTS pause >= 0.12 s is matched to the
nearest detected silence and both of its edges become anchors. Then editorial gaps (gaps.py) are opened between lines.
  python3 _voice-bi3r3.py --take take.mp3 --raw words-raw.json --out-wav voice.wav --out-words words.json"""
import argparse, json, os, re, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from gaps import GAP_AFTER  # noqa: E402
S = json.load(open(os.path.join(D, "script.json")))
KEYS = ["hook1", "hook2", "r1a", "r1b", "r2a", "r2s", "r2b", "r3a", "r3b", "close"]
LINE_N = [len(t.split()) for _, t in S["lines"]]
PAD = 0.06
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def silences(path):
    err = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", "silencedetect=noise=-40dB:d=0.1", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return list(zip(st, en))


def anchors(W, sil):
    A = [(W[0]["start"], W[0]["start"])]
    for a, b in zip(W, W[1:]):
        g0, g1 = a["end"], b["start"]
        if g1 - g0 < 0.12:
            continue
        mid = (g0 + g1) / 2
        best = min(sil, key=lambda s: abs((s[0] + s[1]) / 2 - mid), default=None)
        if best and abs((best[0] + best[1]) / 2 - mid) < 0.6:
            A += [(g0, best[0]), (g1, best[1])]
    A = sorted(set(A))
    out = [A[0]]
    for p in A[1:]:
        if p[0] > out[-1][0] + 1e-3 and p[1] > out[-1][1] + 1e-3:
            out.append(p)
    return out


def fixer(A):
    def fix(t):
        for (a, ra), (b, rb) in zip(A, A[1:]):
            if a <= t <= b:
                return ra + (rb - ra) * (t - a) / (b - a)
        return t + (A[-1][1] - A[-1][0])
    return fix


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--take"); ap.add_argument("--raw"); ap.add_argument("--out-wav"); ap.add_argument("--out-words")
    a = ap.parse_args()
    W = [w for w in json.load(open(a.raw)) if norm(w["text"])]
    want = [norm(x) for _, t in S["lines"] for x in t.split()]
    assert [norm(w["text"]) for w in W] == want, ([w["text"] for w in W], want)
    A = anchors(W, silences(a.take))
    if os.path.exists(os.path.join(D, "voice-anchors-manual.json")):
        # nearest-silence matching mis-paired 3 pauses on this take (TTS runs up to 0.35 s late after 22 s); the anchors
        # were then set by hand, in order, from the silencedetect list (checked 2026-12-06)
        A = [tuple(x) for x in json.load(open(os.path.join(D, "voice-anchors-manual.json")))]
    fix = fixer(A)
    for w in W:
        w["start"], w["end"] = round(fix(w["start"]), 3), round(fix(w["end"]), 3)
    # split the last TTS line in two editorial segments (recap panels between them)
    segs_w, i = [], 0
    for k, n in zip(KEYS, LINE_N):
        seg = W[i:i + n]; i += n
        if k == "close":
            segs_w += [("close1", seg[:5]), ("close2", seg[5:])]
        else:
            segs_w.append((k, seg))
    out, segs, t = [], [], 0.0
    for k, seg in segs_w:
        s, e = max(0.0, seg[0]["start"] - PAD), seg[-1]["end"] + PAD
        off = t - s
        out += [{"text": w["text"], "start": round(w["start"] + off, 3), "end": round(w["end"] + off, 3), "line": k} for w in seg]
        segs.append((s, e, t)); t += (e - s) + GAP_AFTER.get(k, 0.0)
    filt, labels = [], []
    for j, (s, e, at) in enumerate(segs):
        ms = int(round(at * 1000))
        filt.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={e - s - 0.02:.3f}:d=0.02,adelay={ms}|{ms}[s{j}]")
        labels.append(f"[s{j}]")
    filt.append("".join(labels) + f"amix=inputs={len(segs)}:normalize=0,apad=pad_dur=0.5[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.take, "-filter_complex", ";".join(filt), "-map", "[o]", "-ar", "48000", "-ac", "1", a.out_wav], check=True)
    json.dump(out, open(a.out_words, "w"), indent=0)
    json.dump({"anchors": A}, open(os.path.join(D, "voice-anchors-used.json"), "w"))
    print(json.dumps({"voice_end": round(t, 3), "words": len(out), "anchors": len(A), "segments": [[round(x, 3) for x in s] for s in segs]}))
