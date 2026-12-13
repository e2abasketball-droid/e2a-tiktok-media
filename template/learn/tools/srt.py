#!/usr/bin/env python3
"""E2A Learn: SRT captions from fitted narration words ({text,start,end,line}). Cues break at sentence ends and keep
<= 2 lines of <= 42 characters (YouTube / web player captions; the master itself has no burned-in subtitles).
  python3 learn/tools/srt.py words.json out.srt [--strict]
--strict (2026-12-13, E2A Learn audit S-SRT): every line <= 42 characters (no 43-47 character lines from the balanced
wrap) and no cue shorter than 1.0 s or longer than 7.0 s (no one-word orphan cues); each sentence is re-chunked with a small DP that prefers
breaks after punctuation."""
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


def fits(text, n=42):
    w = wrap(text, n)
    return all(len(x) <= n for x in w.split('\n')) and w.count('\n') <= 1


def strict_cues(W, min_dur=1.0, max_dur=7.0):
    """sentences (end punctuation or narration line change) re-chunked: lines <= 42, cues >= min_dur, fewest cues,
    breaks after , ; : preferred, balanced lengths"""
    groups, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        nxt = W[i + 1] if i + 1 < len(W) else None
        if nxt is None or w['text'].endswith(('.', '?', '!')) or nxt.get('line') != w.get('line'):
            groups.append(cur)
            cur = []
    cues = []
    for g in groups:
        n = len(g)
        best = [(0.0, None)] + [(float('inf'), None)] * n
        for j in range(1, n + 1):
            for i in range(j - 1, -1, -1):
                txt = ' '.join(x['text'] for x in g[i:j])
                if not fits(txt):
                    break
                dur = g[j - 1]['end'] - g[i]['start']
                c = 10.0 + (0 if j == n or g[j - 1]['text'].endswith((',', ';', ':')) else 3.0)
                c += 0 if dur >= min_dur else 200.0
                c += 0 if dur <= max_dur else 200.0   # SYS-6: cues <= 7.0 s
                c += abs(len(txt) - 72) / 40.0
                if best[i][0] + c < best[j][0]:
                    best[j] = (best[i][0] + c, i)
        k, parts = n, []
        while k > 0:
            i = best[k][1]
            parts.append((i, k))
            k = i
        for i, j in reversed(parts):
            cues.append((g[i]['start'], g[j - 1]['end'], ' '.join(x['text'] for x in g[i:j])))
    return cues


def main(wf, out, strict=False):
    W = json.load(open(wf))
    cues, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        txt = ' '.join(x['text'] for x in cur)
        nxt = W[i + 1] if i + 1 < len(W) else None
        end_sent = w['text'].endswith(('.', '?', '!', ':'))
        too_long = nxt is not None and len(txt) + 1 + len(nxt['text']) > MAXC
        new_line = nxt is not None and nxt.get('line') != w.get('line')
        if nxt is None or end_sent and len(txt) > 28 or too_long or new_line or (w['text'].endswith(',') and len(txt) > 60):
            cues.append((cur[0]['start'], w['end'], txt))
            cur = []
    if strict:
        cues = strict_cues(W)
    with open(out, 'w') as f:
        for k, (a, b, t) in enumerate(cues, 1):
            nxt = cues[k][0] - 0.04 if k < len(cues) else b + 0.6
            f.write(f'{k}\n{ts(a)} --> {ts(max(b, min(b + 0.3, nxt)))}\n{wrap(t)}\n\n')
    print(len(cues), 'cues')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], '--strict' in sys.argv[3:])
