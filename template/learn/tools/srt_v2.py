#!/usr/bin/env python3
"""E2A Learn SRT v2 (2026-12-13, E2AL-013 audit S-SRT / SYS-6). Same input as srt.py (fitted narration words
{text,start,end,line}); stricter output for YouTube / web players:
  - every cue = whole words of ONE sentence (or script line), <= 2 lines, EVERY line <= 42 characters (srt.py could
    leave a 43-45 character line when a cue had no balanced split);
  - every cue 1.0-7.0 s (SYS-6);
  - no orphan tails: a sentence is split into the fewest cues that fit, breaking after commas when possible, and a cue
    shorter than MIN_DUR is avoided (merged / extended into the following pause, never over the next cue).
  python3 learn/tools/srt_v2.py words.json out.srt      -> prints cues, longest line, shortest cue"""
import json, sys

MAXL, MIN_DUR, MAX_DUR, GAP = 42, 1.0, 7.0, 0.04


def ts(t):
    h, r = divmod(max(0.0, t), 3600)
    m, s = divmod(r, 60)
    ms = int(round((s - int(s)) * 1000))
    if ms == 1000:
        s, ms = int(s) + 1, 0
    return f'{int(h):02d}:{int(m):02d}:{int(s):02d},{ms:03d}'


def two_lines(words):
    """best <= 2-line layout with every line <= MAXL, or None"""
    t = ' '.join(words)
    if len(t) <= MAXL:
        return t
    best = None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        if len(a) <= MAXL and len(b) <= MAXL:
            sc = abs(len(a) - len(b)) - (8 if a.endswith(',') else 0)
            if best is None or sc < best[0]:
                best = (sc, a + '\n' + b)
    return best and best[1]


def sentences(W):
    out, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        nxt = W[i + 1] if i + 1 < len(W) else None
        if nxt is None or w['text'].endswith(('.', '?', '!')) or nxt.get('line') != w.get('line'):
            out.append(cur)
            cur = []
    return out


def split(S):
    """fewest cues; then prefer breaks after commas and cues >= MIN_DUR"""
    n = len(S)
    INF = (10 ** 9, 0)
    best = [INF] * (n + 1)
    prev = [0] * (n + 1)
    best[0] = (0, 0)
    for j in range(1, n + 1):
        for i in range(j):
            if best[i] == INF or two_lines([w['text'] for w in S[i:j]]) is None:
                continue
            pen = 0
            if j < n and not S[j - 1]['text'].endswith((',', ';', ':', '.', '?', '!')):
                pen += 2
            if S[j - 1]['end'] - S[i]['start'] < MIN_DUR:
                pen += 5
            if S[j - 1]['end'] - S[i]['start'] > MAX_DUR:
                continue                           # SYS-6: no cue longer than 7.0 s
            if len(' '.join(w['text'] for w in S[i:j])) < 20:
                pen += 1
            c = (best[i][0] + 1, best[i][1] + pen)
            if c < best[j]:
                best[j], prev[j] = c, i
    cuts, j = [], n
    while j > 0:
        cuts.append((prev[j], j))
        j = prev[j]
    return [S[a:b] for a, b in reversed(cuts)]


def main(wf, out):
    W = json.load(open(wf))
    groups = [c for S in sentences(W) for c in split(S)]
    # a very short sentence ('The chaser.') joins the next cue of the same script line when the pair still fits
    k = 0
    while k + 1 < len(groups):
        a, b = groups[k], groups[k + 1]
        if a[-1]['end'] - a[0]['start'] < MIN_DUR and a[-1].get('line') == b[0].get('line'):
            if two_lines([w['text'] for w in a + b]) is not None:
                groups[k:k + 2] = [a + b]
                continue
            re = split(a + b)                      # too long together: re-cut the pair ('The chaser. Pressures the ball,')
            if re[0][-1]['end'] - re[0][0]['start'] >= MIN_DUR:
                groups[k:k + 2] = re
        k += 1
    cues = [[g[0]['start'], g[-1]['end'], two_lines([w['text'] for w in g])] for g in groups]
    # extend into the following pause: >= MIN_DUR when the pause allows, +0.3 s reading tail otherwise
    for k, c in enumerate(cues):
        nxt = cues[k + 1][0] - GAP if k + 1 < len(cues) else c[1] + 0.6
        c[1] = min(max(c[1], min(max(c[0] + MIN_DUR, c[1] + 0.3), nxt)), max(c[1], c[0] + MAX_DUR))
    with open(out, 'w') as f:
        for k, (a, b, t) in enumerate(cues, 1):
            f.write(f'{k}\n{ts(a)} --> {ts(b)}\n{t}\n\n')
    longest = max(len(l) for c in cues for l in c[2].split('\n'))
    short = min(cues, key=lambda c: c[1] - c[0])
    print('longest cue', round(max(c[1] - c[0] for c in cues), 2), 's')
    print(len(cues), 'cues; longest line', longest, 'chars; shortest cue', round(short[1] - short[0], 2), 's at', round(short[0], 2), repr(short[2]))


if __name__ == '__main__':
    main(*sys.argv[1:3])
