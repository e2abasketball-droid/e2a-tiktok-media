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
    """best 2-line split with both lines <= n characters (None when the text cannot fit in 2 lines)"""
    if len(text) <= n:
        return text
    words, best = text.split(), None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        sc = max(len(a), len(b))
        if sc <= n and (best is None or sc < best[0]):
            best = (sc, a + '\n' + b)
    return best[1] if best else None


MAXDUR, MINDUR = 7.0, 1.0      # SYS-6 (13 Dec 2026, owner QA): cue <= 7.0 s, >= 1.0 s; lines <= 42 characters, <= 2 lines


def main(wf, out):
    W = json.load(open(wf))
    cues, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        txt = ' '.join(x['text'] for x in cur)
        nxt = W[i + 1] if i + 1 < len(W) else None
        end_sent = w['text'].endswith(('.', '?', '!', ':'))
        too_long = nxt is not None and (len(txt) + 1 + len(nxt['text']) > MAXC or wrap(txt + ' ' + nxt['text']) is None
                                        or nxt['end'] - cur[0]['start'] > MAXDUR)
        new_line = nxt is not None and nxt.get('line') != w.get('line')
        if nxt is None or end_sent and len(txt) > 28 or too_long or new_line or (w['text'].endswith(',') and len(txt) > 60):
            cues.append(cur)
            cur = []
    # orphan tail (E2AL-025 V2, SYS-6): a 1-2 word cue that cannot last MINDUR before the next one ('sideline.') takes the
    # last words of the previous cue of the same narration line, so both cues are readable
    for k in range(1, len(cues)):
        a, b = cues[k - 1], cues[k]
        nxt0 = cues[k + 1][0]['start'] if k + 1 < len(cues) else b[-1]['end'] + 9
        if len(b) <= 2 and nxt0 - b[0]['start'] < MINDUR + 0.04 and a[-1].get('line') == b[0].get('line') \
                and not a[-1]['text'].endswith(('.', '?', '!')):
            for n in (3, 2, 4, 1):
                if len(a) > n + 1 and wrap(' '.join(x['text'] for x in a[-n:] + b)):
                    cues[k - 1], cues[k] = a[:-n], a[-n:] + b
                    break
    cues = [(c[0]['start'], c[-1]['end'], ' '.join(x['text'] for x in c)) for c in cues]
    with open(out, 'w') as f:
        for k, (a, b, t) in enumerate(cues, 1):
            nxt = cues[k][0] - 0.04 if k < len(cues) else b + 0.6
            e = max(b, min(b + 0.3, nxt), min(a + MINDUR, nxt))
            e = min(e, a + MAXDUR)
            f.write(f'{k}\n{ts(a)} --> {ts(e)}\n{wrap(t) or t}\n\n')
    print(len(cues), 'cues')


if __name__ == '__main__':
    main(*sys.argv[1:3])
