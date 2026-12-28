#!/usr/bin/env python3
"""E2A DEFENSIVE MASTERCLASS score (2026-12-02, Part 1 V2 owner brief: "soundtrack redesign").
Synthesised from scratch with numpy (instruments from darktech_states.py / darkshuffle_states.py): no samples, no
third-party recordings, no AI music service, no credits. Original, owned by E2A, commercial use OK.
ONE identity: 136 BPM, D Phrygian (D - Eb - Bb - C), one reese bass voice and one 6-note MOTIF (D Eb D C Bb C).
Sections (plan["sections"] = [[t0, t1, kind, energy], ...]; the 16th grid restarts on every section start so each
section lands exactly on its narration cue):
  hook        aggressive dark UK garage / breakbeat: driving 2-step kick, tight clap, ghost snares, swung hats, rims,
              wobbling reese, the MOTIF on a gritty lead. Starts at frame 0.
  transition  the kick and the clap drop OUT; the pad and a filtered hat texture continue (no whoosh, no impact).
  calm        deep / minimal garage for the instruction: soft round kick always inside soft hats + rim (never alone:
              owner rule, nothing that reads as a ball bounce), deep sub, warm breathing pad, sparse plucks through a
              tape delay. `energy` 0..1 adds density fix by fix (more hats, plucks, a second pad voice).
  halftime    restrained half-time for the slow motion: no kick, sub drone, a soft reverbed clap on beat 3, ticks.
  tension     "But can you actually take the ball?": the MOTIF returns (filter opening across the section), dark
              reese, 16th hats; still no kick.
  outro       "Follow E2A for Part Two": the full kit returns on the word, the MOTIF on top, controlled (no drop, no
              riser); a final chord stab and a clean tail at the end.
  python3 tools/audio/dm_masterclass_score.py --plan plan.json --out score.wav [--stems dir]"""
import argparse, json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import darktech_states as dt  # noqa: E402
import darkshuffle_states as ds  # noqa: E402

SR = dt.SR
rng = np.random.default_rng(1202)
mtof, saw, fft_filt, onepole_lp, reverb, put, write = dt.mtof, dt.saw, dt.fft_filt, dt.onepole_lp, dt.reverb, dt.put, dt.write
PROG = [38, 39, 34, 36]            # D Eb Bb C (bar pairs)
MOTIF = [(0, 62, 2), (3, 63, 1), (6, 62, 2), (10, 60, 2), (12, 58, 2), (14, 60, 2)]   # (16th, midi, length in 16ths)


def kick_soft():
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    f = 48 + 70 * np.exp(-t / 0.025)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.14) * np.minimum(1, t / 0.002) * 0.7


def ghost_snare(vol=0.25):
    return dt.snare_ind(vol, int(0.12 * SR))


def lead(f, n, cut=2400):
    """gritty motif lead: two detuned saws + a square-ish sub-octave, plucky filter"""
    t = np.arange(n) / SR
    x = (saw(f * 0.997, n, rng.random()) + saw(f * 1.003, n, rng.random())) / 2 + 0.35 * np.sign(np.sin(2 * np.pi * f / 2 * t))
    x = onepole_lp(x, cut * (0.35 + 0.65 * np.exp(-t / 0.09)))
    env = np.minimum(1, t / 0.004) * np.minimum(1, (n / SR - t) / 0.02)
    return np.tanh(1.8 * x) * env * 0.5


def pluck(f, n):
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    return x * np.minimum(1, t / 0.003) * np.exp(-t / 0.18) * 0.5


def warm_pad(notes, n):
    t = np.arange(n) / SR
    x = np.zeros(n)
    for j, m in enumerate(notes):
        for d in (0.996, 1.004):
            x += saw(mtof(m) * d * (1 + 0.002 * np.sin(2 * np.pi * (0.09 + 0.02 * j) * t)), n, rng.random())
    x = fft_filt(x / (len(notes) * 2), 90, 1400)
    return x * np.minimum(1, t / 0.4) * np.minimum(1, (n / SR - t) / 0.4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--stems")
    ap.add_argument("--bpm", type=float, default=136)
    ap.add_argument("--swing", type=float, default=0.58)
    a = ap.parse_args()
    P = json.load(open(a.plan))
    dur = P["duration"]
    S = P["sections"]
    N = int((dur + 4) * SR)
    step = 60 / a.bpm / 4
    sw = (a.swing - 0.5) * 2 * step
    bar = 16 * step
    drums, perc, bass, lead_b, pad, plk, fx = (np.zeros(N) for _ in range(7))
    duck = np.ones(N)
    KH, KS = ds.kick_garage(), kick_soft()

    def sec(t):
        for s in S:
            if s[0] <= t < s[1]:
                return s
        return S[-1]

    def kick_at(buf, K, ts, g, depth):
        put(buf, K, ts, g)
        i = int(ts * SR)
        m = min(N - i, int(0.16 * SR))
        if m > 0:
            duck[i:i + m] = np.minimum(duck[i:i + m], 1 - depth * np.exp(-np.arange(m) / SR / 0.06))

    def reese_note(f, ln, ts, s, gain, cut=520):
        n = int(ln * step * SR)
        tt = np.arange(n) / SR
        wob = 900 * (0.5 + 0.5 * np.sin(2 * np.pi * tt / (2 * step) - np.pi / 2))
        env = np.minimum(1, tt / 0.006) * np.minimum(1, (n / SR - tt) / 0.03)
        put(bass, ds.reese(f, n, wob, cut) * env, ts, gain)

    # ------------------------------------------------ the 16th grid, restarted on every section start
    for s0, s1, kind, en in S:
        k = 0
        while True:
            t = s0 + k * step
            if t >= min(s1, dur):
                break
            s, b = k % 16, k // 16
            ts = t + (sw if s % 2 else 0.0)
            root = PROG[(int((t + 1e-6) / bar) // 2) % 4]
            f = mtof(root - 12)
            u = (t - s0) / max(1e-6, s1 - s0)          # progress through the section
            if kind in ("hook", "outro"):
                g = 1.0 if kind == "hook" else 0.85
                kicks = (0, 10) if b % 2 == 0 else (0, 7, 10)
                if s in kicks:
                    kick_at(drums, KH, ts, g, 0.7)
                if s in (4, 12):
                    put(drums, ds.clap_tight(), ts, 1.2 * g)
                if s in (7, 14) or (s == 15 and b % 2):  # breakbeat ghosts
                    put(drums, ghost_snare(0.3), ts, g)
                put(perc, dt.hat(0.26 if s % 2 else 0.18, open_=(s == 14)), ts, g)
                put(perc, ds.shaker(0.1), ts, g)
                if s in (3, 9):
                    put(perc, ds.rim(0.26), ts, g)
                ln = {0: 5, 7: 2, 10: 4}.get(s)
                if ln:
                    reese_note(f * (2 ** (3 / 12) if s == 7 and b % 4 == 3 else 1), ln, ts, s, 1.0 * g)
                for (m16, note, L) in MOTIF:
                    if s == m16:
                        put(lead_b, lead(mtof(note), int(L * step * SR * 0.92)), ts, 0.9 * g)
            elif kind == "transition":
                # kick and clap OUT; the hat texture keeps the pulse, filtered down
                if s % 2 == 0:
                    put(perc, fft_filt(dt.hat(0.2), 3000, 9000), ts, 1 - 0.6 * u)
            elif kind == "calm":
                if s in (0, 10):
                    kick_at(drums, KS, ts, 0.55 + 0.25 * en, 0.35)
                    put(perc, dt.hat(0.12), ts)                     # the kick is never alone
                if s in (4, 12):
                    put(drums, ds.rim(0.22), ts)
                    put(drums, fft_filt(ds.clap_tight(0.5), 900, 5000), ts, 0.25 + 0.25 * en)
                if s % 2 or en > 0.5:
                    put(perc, dt.hat(0.08 + 0.08 * en), ts)
                if en > 0.45 and s in (6, 14):
                    put(perc, ds.shaker(0.07), ts)
                if s == 0 and b % 2 == 0:                          # deep sub, two bars per chord
                    n = int(bar * 2 * SR)
                    tt = np.arange(n) / SR
                    sub = np.sin(2 * np.pi * f * tt) * np.minimum(1, tt / 0.03) * np.minimum(1, (n / SR - tt) / 0.2)
                    put(bass, sub, ts, 0.42)
                if s in (3, 11) and (b % 2 == 0 or en > 0.55):     # sparse plucks of the chord
                    nt = [root + 24, root + 31, root + 27][(s // 8 + b) % 3]
                    put(plk, pluck(mtof(nt), int(0.5 * SR)), ts, 0.35 + 0.25 * en)
            elif kind == "halftime":
                if s == 8:
                    put(drums, dt.clap_big(0.7), t, 0.9)
                if s % 4 == 0:
                    put(drums, dt.tick(0.18), t)
                if s == 0 and b % 2 == 0:
                    n = int(bar * 2 * SR)
                    tt = np.arange(n) / SR
                    put(bass, np.sin(2 * np.pi * f * tt) * np.minimum(1, tt / 0.05) * np.minimum(1, (n / SR - tt) / 0.3), t, 0.45)
            elif kind == "tension":
                put(perc, dt.hat(0.1 + 0.1 * u), ts)
                if s in (4, 12):
                    put(drums, ds.rim(0.25), ts)
                ln = {0: 6, 10: 4}.get(s)
                if ln:
                    reese_note(f, ln, ts, s, 0.7, cut=380 + 300 * u)
                for (m16, note, L) in MOTIF:
                    if s == m16:
                        put(lead_b, lead(mtof(note), int(L * step * SR * 0.92), cut=900 + 1500 * u), ts, 0.55 + 0.3 * u)
            k += 1
    # ------------------------------------------------ pads: warm chord per 2 bars where the section asks for it
    nb = int(np.ceil(dur / bar)) + 1
    for b in range(0, nb, 2):
        t0 = b * bar
        if t0 >= dur:
            break
        root = PROG[(b // 2) % 4]
        n = int(2 * bar * SR)
        tt = np.arange(n) / SR
        lvl = []
        for x in np.linspace(0, 2 * bar, 9):
            s0, s1, kind, en = sec(t0 + x)
            lvl.append({"hook": 0.35, "transition": 1.0, "calm": 0.6 + 0.3 * en, "halftime": 1.0, "tension": 0.7, "outro": 0.5}[kind])
        w = np.interp(tt, np.linspace(0, 2 * bar, 9), lvl)
        breath = 0.75 + 0.25 * np.sin(2 * np.pi * tt / bar - np.pi / 2)
        put(pad, warm_pad([root + 12, root + 15, root + 19, root + 22], n) * w * breath, t0)
    # plucks through a ping-pong tape delay (3/16)
    pL, pR = ds.pingpong(plk, 3 * step, fb=0.45, reps=5, hi=3600)
    # final chord stab on the last downbeat of the outro, clean tail
    last = S[-1]
    put(fx, dt.stab([PROG[0] + 24, PROG[0] + 27, PROG[0] + 31], int(0.9 * SR)), max(last[0], dur - 1.0), 0.6)
    e = int(dur * SR)
    fade = int(0.6 * SR)
    for x in (drums, perc, bass, lead_b, pad, pL, pR, fx):
        x[e:] = 0
        x[e - fade:e] *= np.linspace(1, 0, fade) ** 1.5
    bass_d = bass * duck
    d9 = int(0.009 * SR)
    percR = np.concatenate([np.zeros(d9), perc[:-d9]])
    leadR = np.concatenate([np.zeros(int(0.013 * SR)), lead_b[:-int(0.013 * SR)]])
    padR = np.concatenate([np.zeros(int(0.021 * SR)), pad[:-int(0.021 * SR)]])
    L = 0.9 * drums + 0.75 * perc + 0.62 * bass_d + 0.5 * lead_b + 0.55 * pad + 0.55 * pL + 0.5 * fx
    R = 0.9 * drums + 0.75 * percR + 0.62 * bass_d + 0.5 * leadR + 0.55 * padR + 0.55 * pR + 0.5 * fx
    L, R = L[:e], R[:e]
    pk = max(np.abs(L).max(), np.abs(R).max()) + 1e-9
    gain = 10 ** (-12 / 20) / pk
    write(a.out, L * gain, R * gain)
    if a.stems:
        os.makedirs(a.stems, exist_ok=True)
        for name, l_, r_ in (("drums", 0.9 * drums, 0.9 * drums), ("perc", 0.75 * perc, 0.75 * percR), ("bass", 0.62 * bass_d, 0.62 * bass_d),
                             ("lead", 0.5 * lead_b, 0.5 * leadR), ("pad", 0.55 * pad, 0.55 * padR), ("pluck", 0.55 * pL, 0.55 * pR), ("fx", 0.5 * fx, 0.5 * fx)):
            write(os.path.join(a.stems, f"{name}.wav"), l_[:e] * gain, r_[:e] * gain)
    print("score", a.out, f"{dur:.2f}s", "sections", [(round(s[0], 2), s[2]) for s in S])


if __name__ == "__main__":
    main()
