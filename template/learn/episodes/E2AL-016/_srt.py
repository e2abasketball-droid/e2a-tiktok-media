#!/usr/bin/env python3
"""E2AL-016 V2 captions (audit S-SRT): every cue <= 2 lines of <= 42 characters, >= 1.0 s and <= 7.0 s on screen (SYS-6).
learn/tools/srt.py (shared) allowed 84-character cues whose balanced wrap still gave a 43-44 character line, and a
one-word cue ("hand.", 0.50 s). This builds the cues with the same sentence rules, checks the real wrapped lines, and
rebalances any short cue with its neighbour (split point that maximises the shorter cue, both cues must fit).
  python3 learn/episodes/E2AL-016/_srt.py [words.json] out.srt"""
import json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from srt import ts, wrap  # noqa: E402

N, MIN, MAXD = 42, 1.0, 7.0


def fits(txt):
    return all(len(l) <= N for l in wrap(txt, N).split('\n')) and wrap(txt, N).count('\n') <= 1


def text(ws):
    return ' '.join(w['text'] for w in ws)


def build(W):
    cues, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        txt = text(cur)
        nxt = W[i + 1] if i + 1 < len(W) else None
        end_sent = w['text'].endswith(('.', '?', '!', ':'))
        too_long = nxt is not None and (not fits(txt + ' ' + nxt['text']) or nxt['end'] - cur[0]['start'] > MAXD)
        new_line = nxt is not None and nxt.get('line') != w.get('line')
        if nxt is None or end_sent and len(txt) > 28 or too_long or new_line or (w['text'].endswith(',') and len(txt) > 60):
            cues.append(cur)
            cur = []
    return cues


def dur(ws):
    return ws[-1]['end'] - ws[0]['start']


def rebalance(cues):
    changed = True
    while changed:
        changed = False
        for k, c in enumerate(cues):
            if dur(c) >= MIN:
                continue
            for j in (k - 1, k + 1):            # neighbour in the same narration line first
                if not 0 <= j < len(cues) or cues[j][0].get('line') != c[0].get('line'):
                    continue
                a, b = (cues[j], c) if j < k else (c, cues[j])
                ws = a + b
                if fits(text(ws)) and dur(ws) <= MAXD:
                    best = (99, None)
                else:
                    best = (-1, None)
                    for s in range(1, len(ws)):
                        x, y = ws[:s], ws[s:]
                        if fits(text(x)) and fits(text(y)) and dur(x) <= MAXD and dur(y) <= MAXD:
                            sc = min(dur(x), dur(y)) + (0.4 if x[-1]['text'].endswith((',', '.')) else 0)
                            if sc > best[0]:
                                best = (sc, s)
                if best[0] < 0:
                    continue
                lo = min(j, k)
                cues[lo:lo + 2] = [ws] if best[1] is None else [ws[:best[1]], ws[best[1]:]]
                changed = True
                break
            if changed:
                break
    return cues


def main(wf, out):
    cues = rebalance(build(json.load(open(wf))))
    rows = []
    with open(out, 'w') as f:
        for k, c in enumerate(cues, 1):
            a, b = c[0]['start'], c[-1]['end']
            nxt = cues[k][0]['start'] - 0.04 if k < len(cues) else b + 0.6
            e = max(b, min(b + 0.3, nxt))
            t = wrap(text(c), N)
            rows.append((e - a, max(len(l) for l in t.split('\n')), t.count('\n') + 1))
            f.write(f'{k}\n{ts(a)} --> {ts(e)}\n{t}\n\n')
    print(len(cues), 'cues; shortest %.2f s, longest %.2f s, longest line %d chars, max lines %d' % (min(r[0] for r in rows), max(r[0] for r in rows), max(r[1] for r in rows), max(r[2] for r in rows)))


if __name__ == '__main__':
    args = sys.argv[1:]
    if len(args) == 1:
        args = [os.path.join(os.path.dirname(os.path.abspath(__file__)), 'e2al016.fit.words.json')] + args
    main(*args)
