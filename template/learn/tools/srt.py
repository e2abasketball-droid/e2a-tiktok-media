#!/usr/bin/env python3
"""E2A Learn: SRT captions from fitted narration words ({text,start,end,line}). Cues break at sentence ends and keep
<= 2 lines of <= 42 characters and 1.0-7.0 s (YouTube / web player captions; the master itself has no burned-in subtitles).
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
        sc = max(len(a), len(b))
        if best is None or sc < best[0]:
            best = (sc, a + '\n' + b)
    return best[1]


def fits(text, n=42):
    return all(len(l) <= n for l in wrap(text, n).split('\n'))


def main(wf, out):
    W = json.load(open(wf))
    cues, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        txt = ' '.join(x['text'] for x in cur)
        nxt = W[i + 1] if i + 1 < len(W) else None
        end_sent = w['text'].endswith(('.', '?', '!', ':'))
        # 2026-12-13 (E2AL-003 V3, audit S-SRT): the cue must still WRAP into 2 x 42, not only be <= 84 characters
        too_long = nxt is not None and not fits(txt + ' ' + nxt['text'])
        # SYS-6 (2026-12-13): a cue lasts <= 7.0 s (cut at the word boundary before it would)
        too_long = too_long or (nxt is not None and nxt['end'] - cur[0]['start'] > 7.0)
        new_line = nxt is not None and nxt.get('line') != w.get('line')
        if nxt is None or end_sent and len(txt) > 28 or too_long or new_line or (w['text'].endswith(',') and len(txt) > 60):
            # a cue cut only by length ends at its last comma (>= 20 characters in), the rest opens the next cue
            # (no orphan "play." cue of one word)
            ci = [j for j, x in enumerate(cur[:-1]) if x['text'].endswith(',') and len(' '.join(y['text'] for y in cur[:j + 1])) >= 20]
            if too_long and not (end_sent or new_line) and ci:
                j = ci[-1]
                head, cur = cur[:j + 1], cur[j + 1:]
                cues.append((head[0]['start'], head[-1]['end'], ' '.join(x['text'] for x in head)))
                continue
            cues.append((cur[0]['start'], w['end'], txt))
            cur = []
    with open(out, 'w') as f:
        for k, (a, b, t) in enumerate(cues, 1):
            nxt = cues[k][0] - 0.04 if k < len(cues) else b + 0.6
            e = max(b, min(b + 0.3, nxt))
            e = max(e, min(a + 1.0, nxt))          # SYS-6: >= 1.0 s on screen when the next cue leaves room
            f.write(f'{k}\n{ts(a)} --> {ts(min(e, a + 7.0))}\n{wrap(t)}\n\n')
    print(len(cues), 'cues')


if __name__ == '__main__':
    main(*sys.argv[1:3])
