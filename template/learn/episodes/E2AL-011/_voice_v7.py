#!/usr/bin/env python3
"""E2AL-011 V7 narration fit (owner brief 28 Dec 2026: lines 12, 21, 59 from the V7 patch take, everything else as V4).
V4 header follows. E2AL-011 V4 narration fit (owner review 20 Dec 2026), from the E2AL-007 V4 method. Two takes, both NEVER regenerated:
  orig  public/e2al011/take-raw.mp3  (8 Dec, 4,970 cr)   words e2al011.words.json
  v4    public/e2al011/patch-v4.mp3  (20 Dec, 221 cr, flow FChx8dQZI5otaWyefDWh, gen JX8Mq8iMFF6ddVZ1H07V)
        words e2al011.patch-v4.words.json (TTS alignment)
script.json 'src' says, per V4 line, which take and which line it comes from (None = removed line: old mistake #5).
Fitted words keep the ORIGINAL line numbers (the edit anchors S(k) / W(k, word) do not move; line 49 has no words).

ROOT FIX for the splice remnants found in the 16 Dec audit: every line is cut out of its take at the quietest 20 ms
inside a silence that ffmpeg silencedetect MEASURED in the take itself, on both sides of the line (never at the TTS
alignment times, which run 0.2-0.35 s late). A line therefore always starts and ends inside its own breath, so no onset of
a dropped word can survive and no first word can be clipped. Gate: every cut <= -50 dBFS (+-40 ms), else the build fails.
Original lines that stay consecutive keep their original join (no cut when the 8 Dec fit had none). No time-stretch.

  python3 learn/episodes/E2AL-007/_voice_v4.py   (from template/)
"""
import json, os, re, subprocess, sys
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, D)
from _voice import load, silences, quietest, SR, LEAD, TAIL, PAUSES as P3, MID as MID3, norm  # noqa: E402

TAKES = {'orig': (os.path.join(T, 'public/e2al011/take-raw.mp3'), 'e2al011.words.json', 'lines_v3'),
         'v4': (os.path.join(T, 'public/e2al011/patch-v4.mp3'), 'e2al011.patch-v4.words.json', None),
         # V7 (28 Dec, 286 cr, flow XMYpEtz8OSLeXiJCpsAV, session rnpJc4uKM1hrZEp8H4eC, gen sUM5w3Ale6D2YQMS3Jd4): NEVER regenerate
         'v7': (os.path.join(T, 'public/e2al011/patch-v7.mp3'), 'e2al011.patch-v7.words.json', None)}
OUT = os.path.join(T, 'public/e2al011/voice.wav')
# V4 index == original index (line 49 removed). Pause after a V4 line = the 8 Dec pause after the line it stands for;
# the old line 48 now joins line 50 with its own 0.3 s.
P4 = {k: P3.get(k, 0.3) for k in range(len(json.load(open(os.path.join(D, 'script.json')))['lines']))}
# pauses inside a line after a word (incorrect clip -> correction): the 8 Dec ones, the new mistake #1 line from the patch
# same rhythm as the 8 Dec fit: lines 12 / 29 had no measured silence (no pause), line 46's 'lines.' pause fell on the line
# end (0.6 + 0.3); the new mistake #1 line gets 0.5 s more for its correction caption (reading time)
P4.update({12: 0.0, 29: 0.0, 46: 1.05, 45: 0.8})
P4.update(json.load(open(os.path.join(D, 'pauses_v7.json'))))   # V7: line 12 is a new patch line (normal pause), 58 longer (possession 2 at game speed)
P4 = {int(k): v for k, v in P4.items()}
MID4 = {('orig', k, w): p for (k, w), p in MID3.items() if k not in (45, 49)}
MID4[('v4', 1, 'outlet.')] = 0.6
FADE = int(0.006 * SR)


def lvl(x, c, w=0.04):
    seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
    return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)


def take_lines(name):
    path, wf, key = TAKES[name]
    sc = json.load(open(os.path.join(D, 'script.json')))
    lines = sc[key] if key else json.load(open(os.path.join(D, 'patch_%s.json' % name)))['lines']
    words = json.load(open(os.path.join(D, wf)))
    L, i = [], 0
    for _, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['w']) for w in seg] == [norm(t) for t in text.split()], (name, len(L))
        L.append(seg)
        i += n
    x = load(path)
    return x, L, silences(path), silences(path, d=0.1)


def cut_between(x, sil, sil_s, e, s, inside=False):
    cand = [(a, b) for a, b in sil if b > e - 0.45 and a < s + 0.45 and b - a >= 0.22]
    if not cand:
        cand = [(a, b) for a, b in sil_s if b > e - 0.3 and a < s + 0.3 and b - a >= 0.1]
    if not cand:
        return None
    a, b = min(cand, key=lambda ab: abs((ab[0] + ab[1]) / 2 - (e + s) / 2))
    q = (b - a) / 4
    return quietest(x, a + q, b - q)


def main():
    sc = json.load(open(os.path.join(D, 'script.json')))
    src = [tuple(s) for s in sc['src'] if s]
    vidx = [k for k, s in enumerate(sc['src']) if s]          # V4 index of each kept line (original numbering)
    TK = {k: take_lines(k) for k in TAKES}
    # line pieces [c0, c1] in their take (cut points inside measured silences)
    def bounds(name, k):
        x, L, sil, sil_s = TK[name]
        c0 = 0.0 if k == 0 else cut_between(x, sil, sil_s, L[k - 1][-1]['e'], L[k][0]['s'])
        c1 = len(x) / SR if k == len(L) - 1 else cut_between(x, sil, sil_s, L[k][-1]['e'], L[k + 1][0]['s'])
        return c0, c1
    pieces, report, problems = [], [], []
    i = 0
    while i < len(src):
        # group consecutive original lines (k, k+1, ...) whose 8 Dec join had no measured silence: keep them joined
        name, k = src[i]
        j = i
        segs = []
        while True:
            nm, kk = src[j]
            c0, c1 = bounds(nm, kk)
            if c0 is None or c1 is None:
                nxt = src[j + 1] if j + 1 < len(src) else None
                if c1 is None and nxt == (nm, kk + 1):
                    segs.append((j, nm, kk, c0, None))
                    j += 1
                    continue
                problems.append(('no measured silence', j, nm, kk, c0, c1))
            segs.append((j, nm, kk, c0, c1))
            break
        # assemble group: start = first c0, end = last c1, split at mid pauses
        x = TK[name][0]
        a, b = segs[0][3], segs[-1][4]
        Ls = TK[name][1]
        inner = []
        for (jj, nm, kk, _, _) in segs:
            for (mn, mk, mw), p in MID4.items():
                if mn == nm and mk == kk:
                    ws = Ls[kk]
                    q = [w['w'] for w in ws].index(mw)
                    c = cut_between(x, TK[nm][2], TK[nm][3], ws[q]['e'], ws[q + 1]['s'])
                    if c is None:
                        problems.append(('mid no silence', jj, mw))
                        continue
                    inner.append((c, p))
        inner = sorted(q for q in inner if a + 0.05 < q[0] < (b if b is not None else 1e9) - 0.05)
        cuts = [a] + [c for c, _ in inner] + [b]
        for n_, (u, v) in enumerate(zip(cuts, cuts[1:])):
            seg = x[int(round(u * SR)):int(round(v * SR))].copy()
            if len(seg) < 2 * FADE: print('EMPTY', name, segs, u, v); sys.exit(2)
            seg[:FADE] *= np.linspace(0, 1, FADE)
            seg[-FADE:] *= np.linspace(1, 0, FADE)
            pause = inner[n_][1] if n_ < len(inner) else None
            pieces.append({'take': name, 'from': u, 'to': v, 'audio': seg, 'lines': [s[0] for s in segs], 'pause': pause})
        last = segs[-1][0]
        nm_l, kk_l = src[last]
        nxt = src[last + 1] if last + 1 < len(src) else None
        if nxt == (nm_l, kk_l + 1) and nm_l == 'orig':
            p = P4.get(vidx[last], 0.0)
        else:
            p = P4.get(vidx[last], 0.3)
        if last == len(src) - 1:
            p = 0.0
        pieces[-1]['pause'] = p
        for (jj, nm, kk, c0, c1) in segs:
            report.append({'v4': jj, 'take': nm, 'line': kk, 'cut_in': None if c0 is None else round(c0, 4), 'cut_out': None if c1 is None else round(c1, 4),
                           'lvl_in': None if c0 in (None, 0.0) else lvl(TK[nm][0], c0), 'lvl_out': None if c1 is None or c1 >= len(TK[nm][0]) / SR - 1e-3 else lvl(TK[nm][0], c1)})
        i = last + 1
    loud = [r for r in report if (r['lvl_in'] or -99) > -50 or (r['lvl_out'] or -99) > -50]
    # assemble + words
    out = [np.zeros(int(LEAD * SR), np.float32)]
    t = LEAD
    fit = []
    done = set()
    for pc in pieces:
        nm = pc['take']
        for jj in pc['lines']:
            kk = src[jj][1]
            for wi, w in enumerate(TK[nm][1][kk]):
                key = (jj, wi)
                if key in done:
                    continue
                # a word belongs to this piece if its alignment midpoint is inside it, or (alignment drift) if this is the
                # last piece of its line / the word is before the next piece of the same line
                last_piece = not any(jj in q['lines'] and q['from'] >= pc['to'] - 1e-6 for q in pieces if q is not pc)
                mid = (w['s'] + w['e']) / 2
                if mid < pc['to'] or last_piece:
                    done.add(key)
                    fit.append({'text': w['w'], 'start': round(t + min(max(w['s'], pc['from']), pc['to'] - 0.05) - pc['from'], 3), 'end': round(t + max(min(w['e'], pc['to']), pc['from'] + 0.05) - pc['from'], 3), 'line': vidx[jj]})
        out.append(pc['audio'])
        t += len(pc['audio']) / SR
        out.append(np.zeros(int(round(pc['pause'] * SR)), np.float32))
        t += pc['pause']
    out.append(np.zeros(int(TAIL * SR), np.float32))
    y = np.concatenate(out)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', OUT],
                   input=y.astype(np.float32).tobytes(), check=True)
    nwords = sum(len(l[1].split()) for l in sc['lines'])
    order = all(fit[q]['start'] <= fit[q + 1]['start'] for q in range(len(fit) - 1))
    json.dump(fit, open(os.path.join(D, 'e2al011.fit.words.json'), 'w'))
    rep = {'voice_s': round(len(y) / SR, 3), 'pieces': len(pieces), 'words': len(fit), 'script_words': nwords, 'order': order,
           'loud_cuts': loud, 'problems': problems, 'lines': report}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {len(y)/SR:.2f} s, pieces {len(pieces)}, words {len(fit)}/{nwords}, order {order}, loud {len(loud)}, problems {problems}")
    if loud or problems or len(fit) != nwords:
        sys.exit(1)


if __name__ == '__main__':
    main()
