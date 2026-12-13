#!/usr/bin/env python3
"""E2AL-022 V2 SRT (SYS-6): learn/tools/srt.py, then any cue shorter than 1.0 s (a one-word sentence end squeezed by the
next cue) is merged into its neighbour when the result still fits (<= 2 lines of 42 characters, <= 7.0 s).
  python3 learn/episodes/E2AL-022/_srt.py OUT.srt"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, '..', '..', 'tools'))
import srt  # noqa: E402


def tsec(x):
    h, m, r = x.split(':')
    s, ms = r.split(',')
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def main(out):
    srt.main(os.path.join(D, 'e2al022.fit.words.json'), out)
    cues = []
    for b in open(out).read().strip().split('\n\n'):
        L = b.split('\n')
        a, c = L[1].split(' --> ')
        cues.append([tsec(a), tsec(c), ' '.join(L[2:])])
    i = 0
    while i < len(cues):
        a, b, t = cues[i]
        if b - a < 1.0:
            for j in (i - 1, i + 1):
                if 0 <= j < len(cues):
                    lo, hi = min(i, j), max(i, j)
                    txt = cues[lo][2] + ' ' + cues[hi][2]
                    if srt.wrap(txt) is not None and cues[hi][1] - cues[lo][0] <= srt.MAXDUR:
                        cues[lo] = [cues[lo][0], cues[hi][1], txt]
                        del cues[hi]
                        i = lo
                        break
            else:
                print('short cue left:', round(b - a, 2), t)
        i += 1
    with open(out, 'w') as f:
        for k, (a, b, t) in enumerate(cues, 1):
            f.write(f'{k}\n{srt.ts(a)} --> {srt.ts(b)}\n{srt.wrap(t) or t}\n\n')
    print(len(cues), 'cues after merge')


if __name__ == '__main__':
    main(sys.argv[1])
