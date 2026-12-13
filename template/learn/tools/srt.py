#!/usr/bin/env python3
"""E2A Learn: SRT captions from fitted narration words ({text,start,end,line}). Cues break at sentence ends and keep
<= 2 lines of <= 42 characters (YouTube / web player captions; the master itself has no burned-in subtitles).
  python3 learn/tools/srt.py words.json out.srt [max_seconds]
max_seconds (2026-12-13 opt-in, E2AL-005 V4 audit S-SRT: a 7.2 s cue): a cue longer than that is split in two at the
punctuation (else the word gap) nearest its middle; default off = previous output byte-identical.
  python3 learn/tools/srt.py words.json out.srt 7 wide   (2026-12-13 opt-in, E2AL-019 V2 S-SRT: also split a cue whose
  wrap still has a line > 42 characters; pass 0 as max_seconds to use only 'wide')"""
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


def _split_long(cues, W, maxdur):
    res = []
    for a, b, t in cues:
        ws = [w for w in W if a - 1e-6 <= w['start'] and w['end'] <= b + 1e-6]
        if b - a <= maxdur or len(ws) < 4:
            res.append((a, b, t))
            continue
        mid = (a + b) / 2
        cand = range(1, len(ws) - 1)
        punct = [i for i in cand if ws[i]['text'].endswith(('.', ',', ':', '?', '!', ';'))]
        i = min(punct or cand, key=lambda i: abs(ws[i]['end'] - mid))
        A, B = ws[:i + 1], ws[i + 1:]
        res += _split_long([(A[0]['start'], A[-1]['end'], ' '.join(w['text'] for w in A)),
                            (B[0]['start'], B[-1]['end'], ' '.join(w['text'] for w in B))], W, maxdur)
    return res


def _split_wide(cues, W):
    """a cue whose 2-line wrap still has a line > 42 characters is split in two at the punctuation nearest its middle"""
    res = []
    for a, b, t in cues:
        ws = [w for w in W if a - 1e-6 <= w['start'] and w['end'] <= b + 1e-6]
        if all(len(x) <= 42 for x in wrap(t).split('\n')) or len(ws) < 4:
            res.append((a, b, t))
            continue
        mid = len(t) / 2
        cand = range(1, len(ws) - 1)
        punct = [i for i in cand if ws[i]['text'].endswith(('.', ',', ':', '?', '!', ';'))]
        i = min(punct or cand, key=lambda i: abs(len(' '.join(w['text'] for w in ws[:i + 1])) - mid))
        A, B = ws[:i + 1], ws[i + 1:]
        res += _split_wide([(A[0]['start'], A[-1]['end'], ' '.join(w['text'] for w in A)),
                            (B[0]['start'], B[-1]['end'], ' '.join(w['text'] for w in B))], W)
    return res


def main(wf, out, maxdur=None, wide=None):
    maxdur = float(maxdur) if maxdur and maxdur != '0' else None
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
    if maxdur:
        cues = _split_long(cues, W, maxdur)
    if wide:
        cues = _split_wide(cues, W)
    with open(out, 'w') as f:
        for k, (a, b, t) in enumerate(cues, 1):
            nxt = cues[k][0] - 0.04 if k < len(cues) else b + 0.6
            f.write(f'{k}\n{ts(a)} --> {ts(max(b, min(b + 0.3, nxt)))}\n{wrap(t)}\n\n')
    print(len(cues), 'cues')


if __name__ == '__main__':
    main(*sys.argv[1:5])
