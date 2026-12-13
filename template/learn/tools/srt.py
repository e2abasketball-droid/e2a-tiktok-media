#!/usr/bin/env python3
"""E2A Learn: SRT captions from fitted narration words ({text,start,end,line}). Cues break at sentence ends and keep
<= 2 lines of <= 42 characters, 1.0-7.0 s per cue (SYS-6) (YouTube / web player captions; the master itself has no burned-in subtitles).
  python3 learn/tools/srt.py words.json out.srt"""
import json, sys

MAXC = 84
MAXD, MIND = 7.0, 1.0      # SYS-6: cue duration 1.0-7.0 s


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
    """(13 Dec, E2AL-002 V4 audit S-SRT) the cue can really be shown as <= 2 lines of <= n characters"""
    if len(text) <= n:
        return True
    w = text.split()
    return any(len(' '.join(w[:i])) <= n and len(' '.join(w[i:])) <= n for i in range(1, len(w)))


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
        # SYS-6 (owner 13 Dec): a cue never lasts more than 7.0 s
        too_slow = nxt is not None and nxt['end'] - cur[0]['start'] > MAXD
        if nxt is None or end_sent and len(txt) > 28 or too_long or too_slow or new_line or (w['text'].endswith(',') and len(txt) > 60):
            cues.append((cur[0]['start'], w['end'], txt))
            cur = []
    stats = []
    with open(out, 'w') as f:
        for k, (a, b, t) in enumerate(cues, 1):
            nxt = cues[k][0] - 0.04 if k < len(cues) else b + 0.6
            e = max(b, min(b + 0.3, nxt))
            e = max(e, min(a + MIND, nxt))            # SYS-6: at least 1.0 s on screen when the next cue allows it
            f.write(f'{k}\n{ts(a)} --> {ts(e)}\n{wrap(t)}\n\n')
            stats.append((e - a, max(len(x) for x in wrap(t).split('\n')), wrap(t).count('\n') + 1))
    print(len(cues), 'cues; longest line', max(s[1] for s in stats), 'chars; max lines', max(s[2] for s in stats),
          '; duration', round(min(s[0] for s in stats), 2), '-', round(max(s[0] for s in stats), 2), 's')


if __name__ == '__main__':
    main(*sys.argv[1:3])
