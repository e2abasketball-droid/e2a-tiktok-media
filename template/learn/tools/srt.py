#!/usr/bin/env python3
"""E2A Learn: SRT captions from fitted narration words ({text,start,end,line}). Cues break at sentence ends and keep
<= 2 lines of <= 42 characters (YouTube / web player captions; the master itself has no burned-in subtitles).
  python3 learn/tools/srt.py words.json out.srt [--maxdur 7.0]
--maxdur (opt-in, 2026-12-13 E2AL-006 V3 audit S-SRT): a cue never lasts longer than this (s); it breaks before the word
that would exceed it (and at a pause > 1.2 s inside the cue)."""
import json, sys

MAXC = 84


def ts(t):
    h, r = divmod(max(0.0, t), 3600)
    m, s = divmod(r, 60)
    return f'{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}'.replace(',1000', ',999')


def wrap(text, n=42):
    if len(text) <= n:
        return text
    words, best = text.split(), None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        sc = max(len(a), len(b))
        if best is None or sc < best[0]:
            best = (sc, a + '\n' + b)
    return best[1]


def main(wf, out, maxd=None):
    W = json.load(open(wf))
    if maxd is not None:   # a fitted word can 'end' after a long silence (game-speed clip): show it ~1 s at most
        W = [{**w, 'end': min(w['end'], w['start'] + 0.6 + 0.07 * len(w['text']))} for w in W]
    cues, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        txt = ' '.join(x['text'] for x in cur)
        nxt = W[i + 1] if i + 1 < len(W) else None
        end_sent = w['text'].endswith(('.', '?', '!', ':'))
        too_long = nxt is not None and len(txt) + 1 + len(nxt['text']) > MAXC
        new_line = nxt is not None and nxt.get('line') != w.get('line')
        too_slow = maxd is not None and nxt is not None and (nxt['end'] - cur[0]['start'] > maxd or nxt['start'] - w['end'] > 1.2)
        if nxt is None or end_sent and len(txt) > 28 or too_long or too_slow or new_line or (w['text'].endswith(',') and len(txt) > 60):
            cues.append((cur[0]['start'], w['end'], txt))
            cur = []
    with open(out, 'w') as f:
        for k, (a, b, t) in enumerate(cues, 1):
            nxt = cues[k][0] - 0.04 if k < len(cues) else b + 0.6
            e = max(b, min(b + 0.3, nxt))
            if maxd is not None:   # SYS-6: a cue lasts >= 1.0 s when the next one leaves room
                e = max(e, min(a + 1.0, nxt))
            f.write(f'{k}\n{ts(a)} --> {ts(e)}\n{wrap(t)}\n\n')
    print(len(cues), 'cues')


if __name__ == '__main__':
    a = sys.argv[1:]
    md = float(a[a.index('--maxdur') + 1]) if '--maxdur' in a else None
    main(a[0], a[1], md)
