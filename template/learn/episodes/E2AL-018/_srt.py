#!/usr/bin/env python3
"""E2AL-018 V2 SRT (audit C-018-3, S-SRT): the standard learn/tools/srt.py cues, then two fixes from the same fitted words:
  - no cue shorter than MIN_DUR s on screen (a one-word tail such as "direction." / "go." / "Turnover." joins its
    neighbour; if the joined text is too long it is re-split at the punctuation that keeps both halves readable)
  - every line <= 42 characters, at most 2 lines (a cue that cannot wrap is split at the punctuation nearest its middle)
Display end = last word + 0.3 s, never past the next cue - 0.04 s (same rule as srt.py).
  python3 learn/episodes/E2AL-018/_srt.py words.json out.srt"""
import json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
import srt as S  # noqa: E402

MIN_DUR, MAX_DUR, MAXL = 1.0, 7.0, 42
PUNCT = ('.', ',', ':', '?', '!', ';')


def text(ws):
    return ' '.join(w['text'] for w in ws)


def fits(ws):
    t = text(ws)
    if len(t) <= MAXL:
        return True
    return all(len(x) <= MAXL for x in S.wrap(t, MAXL).split('\n'))


def base_cues(W):
    """srt.py cue boundaries as word-index groups"""
    groups, cur = [], []
    for i, w in enumerate(W):
        cur.append(i)
        txt = text([W[k] for k in cur])
        nxt = W[i + 1] if i + 1 < len(W) else None
        end_sent = w['text'].endswith(('.', '?', '!', ':'))
        too_long = nxt is not None and len(txt) + 1 + len(nxt['text']) > S.MAXC
        new_line = nxt is not None and nxt.get('line') != w.get('line')
        if nxt is None or end_sent and len(txt) > 28 or too_long or new_line or (w['text'].endswith(',') and len(txt) > 60):
            groups.append(cur)
            cur = []
    return groups


def shown(W, g, nxt_start):
    a, b = W[g[0]]['start'], W[g[-1]]['end']
    return max(b, min(b + 0.3, nxt_start - 0.04)) - a


def best_split(W, g):
    """split a word group in two: both halves fit, prefer punctuation, then the longest shorter half"""
    best = None
    for i in range(1, len(g)):
        A, B = g[:i], g[i:]
        if not (fits([W[k] for k in A]) and fits([W[k] for k in B])):
            continue
        dA = W[A[-1]]['end'] - W[A[0]]['start']
        dB = W[B[-1]]['end'] - W[B[0]]['start']
        sc = (W[A[-1]]['text'].endswith(PUNCT), min(dA, dB))
        if best is None or sc > best[0]:
            best = (sc, A, B)
    return best


def fix(W, groups):
    changed = True
    while changed:
        changed = False
        # 1) lines: split a cue that cannot wrap into 2 x 42
        for n, g in enumerate(groups):
            if not fits([W[k] for k in g]):
                b = best_split(W, g)
                assert b, text([W[k] for k in g])
                groups[n:n + 1] = [b[1], b[2]]
                changed = True
                break
        if changed:
            continue
        # 1b) SYS-6: a cue shown longer than 7.0 s is split (punctuation first)
        for n, g in enumerate(groups):
            nxt = W[groups[n + 1][0]]['start'] if n + 1 < len(groups) else 1e9
            if shown(W, g, nxt) > MAX_DUR and len(g) > 1:
                b = best_split(W, g)
                assert b, text([W[k] for k in g])
                groups[n:n + 1] = [b[1], b[2]]
                changed = True
                break
        if changed:
            continue
        # 2) short cues: join the neighbour (previous first), re-split if needed
        for n, g in enumerate(groups):
            nxt = W[groups[n + 1][0]]['start'] if n + 1 < len(groups) else 1e9
            if shown(W, g, nxt) >= MIN_DUR:
                continue
            for m in ([n - 1, n + 1] if n > 0 else [n + 1]):
                if m < 0 or m >= len(groups):
                    continue
                lo, hi = min(m, n), max(m, n)
                j = groups[lo] + groups[hi]
                if fits([W[k] for k in j]):
                    groups[lo:hi + 1] = [j]
                    changed = True
                    break
                b = best_split(W, j)
                if b and min(W[x[-1]]['end'] + 0.3 - W[x[0]]['start'] for x in (b[1], b[2])) >= MIN_DUR:
                    groups[lo:hi + 1] = [b[1], b[2]]
                    changed = True
                    break
            if changed:
                break
    return groups


def main(wf, out):
    W = json.load(open(wf))
    groups = fix(W, base_cues(W))
    with open(out, 'w') as f:
        for k, g in enumerate(groups, 1):
            a, b = W[g[0]]['start'], W[g[-1]]['end']
            nxt = W[groups[k][0]]['start'] - 0.04 if k < len(groups) else b + 0.6
            f.write(f'{k}\n{S.ts(a)} --> {S.ts(max(b, min(b + 0.3, nxt)))}\n{S.wrap(text([W[x] for x in g]), MAXL)}\n\n')
    durs = [min(W[g[-1]]['end'] + 0.3, (W[groups[k + 1][0]]['start'] - 0.04) if k + 1 < len(groups) else 1e9) - W[g[0]]['start'] for k, g in enumerate(groups)]
    print(len(groups), 'cues, shortest', round(min(durs), 2), 's, longest', round(max(durs), 2), 's, longest line',
          max(len(x) for g in groups for x in S.wrap(text([W[k] for k in g]), MAXL).split('\n')))


if __name__ == '__main__':
    main(*sys.argv[1:3])
