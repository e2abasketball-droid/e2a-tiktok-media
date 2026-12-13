#!/usr/bin/env python3
"""E2A Learn: SRT captions from fitted narration words ({text,start,end,line}). Cues break at sentence ends and keep
<= 2 lines of <= 42 characters (YouTube / web player captions; the master itself has no burned-in subtitles).
2026-12-13 (E2AL audit S-SRT): every line <= 42 characters (a cue that cannot wrap is cut earlier), cues 1.0-7.0 s
(a word end stretched across an inserted pause is clamped to start + 0.9 s; a long cue breaks at a word; a short cue is
held up to the next cue or merged into it).
  python3 learn/tools/srt.py words.json out.srt"""
import json, sys

MAXC = 84
LINE = 42
MIN_D, MAX_D = 1.0, 7.0


def ts(t):
    h, r = divmod(max(0.0, t), 3600)
    m, s = divmod(r, 60)
    return f'{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}'.replace(',1000', ',999')


def wrap(text, n=LINE):
    if len(text) <= n:
        return text
    words, best = text.split(), None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        sc = max(len(a), len(b))
        if best is None or sc < best[0]:
            best = (sc, a + '\n' + b)
    return best[1]


def fits(text):
    return all(len(x) <= LINE for x in wrap(text).split('\n'))


def main(wf, out):
    W = [dict(w, end=min(w['end'], w['start'] + 0.9)) for w in json.load(open(wf))]
    cues, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        txt = ' '.join(x['text'] for x in cur)
        nxt = W[i + 1] if i + 1 < len(W) else None
        end_sent = w['text'].endswith(('.', '?', '!', ':'))
        too_long = nxt is not None and (len(txt) + 1 + len(nxt['text']) > MAXC or not fits(txt + ' ' + nxt['text'])
                                        or nxt['end'] - cur[0]['start'] > MAX_D)
        new_line = nxt is not None and nxt.get('line') != w.get('line')
        if nxt is None or end_sent and len(txt) > 28 or too_long or new_line or (w['text'].endswith(',') and len(txt) > 60):
            cues.append((cur[0]['start'], w['end'], txt))
            cur = []
    # short cues: merge into the next one when the text still wraps and the span stays <= MAX_D
    k = 0
    while k < len(cues) - 1:
        a, b, t = cues[k]
        if b - a < MIN_D and fits(t + ' ' + cues[k + 1][2]) and len(t) + 1 + len(cues[k + 1][2]) <= MAXC and cues[k + 1][1] - a <= MAX_D:
            cues[k:k + 2] = [(a, cues[k + 1][1], t + ' ' + cues[k + 1][2])]
            continue
        k += 1
    with open(out, 'w') as f:
        for k, (a, b, t) in enumerate(cues, 1):
            nxt = cues[k][0] - 0.04 if k < len(cues) else b + 0.6
            e = max(b, min(b + 0.3, nxt))
            if e - a < MIN_D:
                e = min(a + MIN_D, max(e, nxt))
            f.write(f'{k}\n{ts(a)} --> {ts(e)}\n{wrap(t)}\n\n')
    print(len(cues), 'cues')


if __name__ == '__main__':
    main(*sys.argv[1:3])
