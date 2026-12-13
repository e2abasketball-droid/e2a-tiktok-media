#!/usr/bin/env python3
"""E2AL-009 V4 SRT (audit 13 Dec, S-SRT): same cue logic as learn/tools/srt.py, plus two guarantees the shared tool does
not give: every line <= 42 characters (the shared wrap could leave 43-46) and no cue shorter than 1.0 s (an orphan word
such as 'deep.' joins the previous cue, or takes the last words of it).
  python3 learn/episodes/E2AL-009/_srt.py learn/episodes/E2AL-009/e2al009.fit.words.json out.srt"""
import json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from srt import ts  # noqa: E402

N, MIN_DUR = 42, 1.0


def wrap2(text):
    """best split into <= 2 lines of <= N chars, or None"""
    if len(text) <= N:
        return text
    words, best = text.split(), None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        if len(a) <= N and len(b) <= N and (best is None or max(len(a), len(b)) < best[0]):
            best = (max(len(a), len(b)), a + '\n' + b)
    return best and best[1]


def txt(ws):
    return ' '.join(w['text'] for w in ws)


def cues_of(W):
    cues, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        t = txt(cur)
        nxt = W[i + 1] if i + 1 < len(W) else None
        end_sent = w['text'].endswith(('.', '?', '!', ':'))
        too_long = nxt is not None and wrap2(t + ' ' + nxt['text']) is None
        new_line = nxt is not None and nxt.get('line') != w.get('line')
        if nxt is None or end_sent and len(t) > 28 or too_long or new_line or (w['text'].endswith(',') and len(t) > 60):
            cues.append(cur)
            cur = []
    # no cue under MIN_DUR: join the previous cue (same script line) or take its last words
    out = []
    for c in cues:
        if out and c[-1]['end'] - c[0]['start'] < MIN_DUR and out[-1][-1].get('line') == c[0].get('line'):
            p = out[-1]
            if wrap2(txt(p + c)):
                out[-1] = p + c
                continue
            while len(p) > 1 and c[-1]['end'] - c[0]['start'] < MIN_DUR and wrap2(txt([p[-1]] + c)):
                c = [p.pop()] + c
        out.append(c)
    return out


def main(wf, out):
    cues = [(c[0]['start'], c[-1]['end'], txt(c)) for c in cues_of(json.load(open(wf)))]
    with open(out, 'w') as f:
        for k, (a, b, t) in enumerate(cues, 1):
            nxt = cues[k][0] - 0.04 if k < len(cues) else b + 0.6
            f.write(f'{k}\n{ts(a)} --> {ts(max(b, min(b + 0.3, nxt)))}\n{wrap2(t)}\n\n')
    print(len(cues), 'cues')


if __name__ == '__main__':
    main(*sys.argv[1:3])
