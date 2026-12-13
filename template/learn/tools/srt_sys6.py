#!/usr/bin/env python3
"""E2A Learn: SRT captions from fitted narration words ({text,start,end,line}), with the audit timing rules
(13 Dec 2026, E2AL-012 audit S-SRT; same purpose as learn/tools/srt.py, kept separate so the episodes already delivered
with srt.py are not changed by accident):
  - every line <= 42 characters, at most 2 lines per cue
  - a cue never spans a pause in the voice (> 0.9 s between two words): no 14 s cue over a silent game sequence
  - a cue lasts 1.0 - 7.0 s: short tails ('the rim.') are merged into the previous cue when it fits, otherwise the
    cue is held up to 1.0 s (never over the next one); long cues are split at word boundaries
  - cues break at sentence ends (and at long clauses), never across two script lines
  python3 learn/tools/srt_sys6.py words.json out.srt [--report report.json]"""
import json, sys

MAXL = 42           # characters per line
MAXC = 2 * MAXL     # per cue
GAP = 0.9           # a pause longer than this ends the cue
MIN_D, MAX_D = 1.0, 7.0


def ts(t):
    ms = int(round(max(0.0, t) * 1000))
    h, r = divmod(ms, 3600_000)
    m, r = divmod(r, 60_000)
    s, ms = divmod(r, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


def wrap(text, n=MAXL):
    """balanced split into <= 2 lines of <= n characters; None if impossible"""
    if len(text) <= n:
        return [text]
    words, best = text.split(), None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        if len(a) > n or len(b) > n:
            continue
        sc = abs(len(a) - len(b))
        if best is None or sc < best[0]:
            best = (sc, [a, b])
    return best[1] if best else None


def text_of(ws):
    return ' '.join(w['text'] for w in ws)


def fits(ws):
    return wrap(text_of(ws)) is not None and ws[-1]['end'] - ws[0]['start'] <= MAX_D


def split_cue(ws):
    """split a word list into cues that fit (2 x 42 chars, <= 7 s), preferring punctuation, balanced"""
    if fits(ws):
        return [ws]
    best = None
    for i in range(1, len(ws)):
        a, b = ws[:i], ws[i:]
        pen = 0 if a[-1]['text'].endswith((',', '.', ':', ';', '?', '!')) else 3
        sc = pen + abs(len(text_of(a)) - len(text_of(b))) / 10 + (0 if fits(a) else 50) + (0 if fits(b) else 50)
        if best is None or sc < best[0]:
            best = (sc, i)
    i = best[1]
    return split_cue(ws[:i]) + split_cue(ws[i:])


def build(W):
    groups, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        nxt = W[i + 1] if i + 1 < len(W) else None
        txt = text_of(cur)
        end_sent = w['text'].endswith(('.', '?', '!', ':'))
        if (nxt is None or nxt.get('line') != w.get('line') or nxt['start'] - w['end'] > GAP
                or (end_sent and len(txt) > 28) or (w['text'].endswith(',') and len(txt) > 60)
                or len(txt) + 1 + len(nxt['text']) > MAXC):
            groups.append(cur)
            cur = []
    cues = []
    for g in groups:
        cues += split_cue(g)
    # short cues: merge into the previous one (same script line, no pause between, still fits), else into the next
    out = []
    for c in cues:
        if out and c[-1]['end'] - c[0]['start'] < MIN_D:
            p = out[-1]
            if p[-1].get('line') == c[0].get('line') and c[0]['start'] - p[-1]['end'] <= GAP and fits(p + c):
                out[-1] = p + c
                continue
        out.append(c)
    res = []
    for k, c in enumerate(out):
        nxt = out[k + 1][0]['start'] - 0.04 if k + 1 < len(out) else c[-1]['end'] + 0.6
        a, b = c[0]['start'], c[-1]['end']
        b = max(b, min(b + 0.3, nxt))          # small tail for reading
        if b - a < MIN_D:
            b = min(a + MIN_D, max(b, nxt))
        res.append((a, b, wrap(text_of(c)) or [text_of(c)]))
    return res


def main(wf, out, report=None):
    cues = build(json.load(open(wf)))
    with open(out, 'w') as f:
        for k, (a, b, lines) in enumerate(cues, 1):
            f.write(f'{k}\n{ts(a)} --> {ts(b)}\n' + '\n'.join(lines) + '\n\n')
    d = [b - a for a, b, _ in cues]
    rep = {'cues': len(cues), 'max_line_chars': max(len(l) for _, _, ls in cues for l in ls),
           'max_lines': max(len(ls) for _, _, ls in cues), 'min_dur': round(min(d), 3), 'max_dur': round(max(d), 3),
           'short_cues': [(round(a, 2), round(b - a, 2), ' / '.join(ls)) for a, b, ls in cues if b - a < MIN_D - 1e-6],
           'long_cues': [(round(a, 2), round(b - a, 2)) for a, b, _ in cues if b - a > MAX_D + 1e-6],
           'long_lines': [l for _, _, ls in cues for l in ls if len(l) > MAXL]}
    if report:
        json.dump(rep, open(report, 'w'), indent=1)
    print(json.dumps({k: v for k, v in rep.items()}, ensure_ascii=False))


if __name__ == '__main__':
    a = sys.argv[1:]
    rp = a[a.index('--report') + 1] if '--report' in a else None
    main(a[0], a[1], rp)
