#!/usr/bin/env python3
"""E2A Learn: SRT captions from fitted narration words ({text,start,end,line}). Cues break at sentence ends and keep
<= 2 lines of <= 42 characters (YouTube / web player captions; the master itself has no burned-in subtitles).
  python3 learn/tools/srt.py words.json out.srt"""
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
        sc = max(len(a), len(b)) + (1000 if max(len(a), len(b)) > n else 0)
        if best is None or sc < best[0]:
            best = (sc, a + '\n' + b)
    return best[1]


def fits(text, n=42):
    """the cue can be shown as <= 2 lines of <= n characters (2026-12-13, E2AL-008 V3: a balanced split of an
    84-character cue could still give a 43-character line)"""
    if len(text) <= n:
        return True
    w = text.split()
    return any(len(' '.join(w[:i])) <= n and len(' '.join(w[i:])) <= n for i in range(1, len(w)))


MAXD, MIND = 7.0, 1.0


def timing_rules(groups):
    """SYS-6 (owner audit, 13 Dec 2026): cues last <= 7.0 s and >= 1.0 s. A cue whose words span more than 7 s is split
    at a word boundary; a cue that cannot be shown for 1 s (next cue too close) is merged into a neighbour when the merged cue still fits 2 x 42 characters
    and 7 s. Returns (start, end, text) tuples."""
    txt = lambda g: ' '.join(x['text'] for x in g)
    span = lambda g: g[-1]['end'] - g[0]['start']
    out, todo = [], list(groups)
    while todo:
        g = todo.pop(0)
        if span(g) > MAXD and len(g) > 1:
            k = min(range(1, len(g)), key=lambda i: abs((g[i]['start'] - g[0]['start']) - span(g) / 2))
            todo[:0] = [g[:k], g[k:]]
            continue
        out.append(g)
    i = 0
    while i < len(out):
        g = out[i]
        room = (out[i + 1][0]['start'] - 0.04 if i + 1 < len(out) else g[-1]['end'] + 0.6) - g[0]['start']
        if min(room, span(g) + 0.3) < MIND and room < MIND:  # cannot simply be shown longer
            for j in (i - 1, i + 1):
                if 0 <= j < len(out):
                    m = out[j] + g if j < i else g + out[j]
                    if fits(txt(m)) and span(m) <= MAXD:
                        out[min(i, j)] = m
                        del out[max(i, j)]
                        i = min(i, j) - 1
                        break
        i += 1
    return [(g[0]['start'], g[-1]['end'], txt(g)) for g in out]


def main(wf, out):
    W = json.load(open(wf))
    cues, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        txt = ' '.join(x['text'] for x in cur)
        nxt = W[i + 1] if i + 1 < len(W) else None
        end_sent = w['text'].endswith(('.', '?', '!', ':'))
        too_long = nxt is not None and (len(txt) + 1 + len(nxt['text']) > MAXC or not fits(txt + ' ' + nxt['text']))
        new_line = nxt is not None and nxt.get('line') != w.get('line')
        if nxt is None or end_sent and len(txt) > 28 or too_long or new_line or (w['text'].endswith(',') and len(txt) > 60):
            cues.append(list(cur))
            cur = []
    cues = timing_rules(cues)
    with open(out, 'w') as f:
        for k, (a, b, t) in enumerate(cues, 1):
            nxt = cues[k][0] - 0.04 if k < len(cues) else b + 0.6
            e = max(b, min(b + 0.3, nxt))
            if e - a < MIND:
                e = max(e, min(a + MIND, nxt))
            f.write(f'{k}\n{ts(a)} --> {ts(e)}\n{wrap(t)}\n\n')
    print(len(cues), 'cues')


if __name__ == '__main__':
    main(*sys.argv[1:3])
