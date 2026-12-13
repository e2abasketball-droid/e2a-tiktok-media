#!/usr/bin/env python3
"""E2A Learn: SRT captions from fitted narration words ({text,start,end,line}), V4 rules (13 Dec 2026, E2AL-001 audit F-009).

Changes against srt.py (kept for old deliveries):
  - a cue never runs across a sentence end (no 'read / it together' splits into the next cue);
  - inside a long sentence it breaks at a comma / colon / semicolon, else at the longest pause between words;
  - <= 2 lines x 42 characters, line break at punctuation near the middle, never after an article / preposition;
  - the cue ends 0.3 s after its last word (never stretched over a silence), <= 7 s; if the reading speed is above
    17 characters/s the end is extended into the following silence (gap to the next cue >= 0.04 s), >= 1.0 s on screen;
  - US spelling for the text (owner decision 13 Dec 2026: memorise -> memorize, recognise -> recognize, ...).
  python3 learn/tools/srt_v4.py words.json out.srt [--report report.json]
"""
import json, re, sys

MAXL, MAXC, CPS, MAXD, MIND = 42, 84, 17.0, 7.0, 1.0
US = {'memorise': 'memorize', 'recognise': 'recognize', 'organise': 'organize', 'realise': 'realize', 'centre': 'center',
      'defence': 'defense', 'offence': 'offense', 'colour': 'color', 'favour': 'favor', 'practise': 'practice',
      'analyse': 'analyze', 'metre': 'meter', 'metres': 'meters', 'behaviour': 'behavior', 'neighbour': 'neighbor'}
WEAK = {'a', 'an', 'the', 'of', 'to', 'in', 'on', 'at', 'and', 'or', 'but', 'for', 'with', 'from', 'by', 'into', 'is'}


def us(t):
    def rep(m):
        w = m.group(0)
        lo = w.lower()
        for k, v in US.items():
            if lo.startswith(k):
                r = v + lo[len(k):]
                return r.capitalize() if w[0].isupper() else r
        return w
    return re.sub(r"[A-Za-z]+", rep, t)


def ts(t):
    ms = int(round(max(0.0, t) * 1000))
    h, r = divmod(ms, 3600000)
    m, r = divmod(r, 60000)
    s, ms = divmod(r, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


def wrap(text):
    if len(text) <= MAXL:
        return text
    words, best = text.split(), None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        if len(a) > MAXL or len(b) > MAXL:
            continue
        sc = abs(len(a) - len(b))
        if a[-1] in ',;:.': sc -= 12
        if words[i - 1].lower().strip(',.') in WEAK: sc += 25
        if best is None or sc < best[0]:
            best = (sc, a + '\n' + b)
    return best[1] if best else text


def split(ws):
    """split one sentence (list of words) into cues of <= MAXC characters"""
    txt = ' '.join(w['text'] for w in ws)
    if len(txt) <= MAXC or len(ws) < 2:
        return [ws]
    best = None
    for i in range(1, len(ws)):
        a, b = ' '.join(w['text'] for w in ws[:i]), ' '.join(w['text'] for w in ws[i:])
        if len(a) < 12 or len(b) < 12:
            continue
        sc = abs(len(a) - len(b)) / 10.0 - (ws[i]['start'] - ws[i - 1]['end']) * 20
        if ws[i - 1]['text'][-1] in ',;:': sc -= 6
        if ws[i - 1]['text'].lower().strip(',') in WEAK: sc += 8
        if max(len(a), len(b)) > MAXC: sc += 3
        if best is None or sc < best[0]:
            best = (sc, i)
    if not best:
        return [ws]
    i = best[1]
    return split(ws[:i]) + split(ws[i:])


def main(wf, out, rep=None):
    W = json.load(open(wf))
    sents, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        nxt = W[i + 1] if i + 1 < len(W) else None
        if nxt is None or w['text'].endswith(('.', '?', '!')) or nxt.get('line') != w.get('line'):
            sents.append(cur)
            cur = []
    groups = [g for s in sents for g in split(s)]
    # the fitted timeline stretches the last word over the silence inserted after it (E2AL-001 'speed.' 254.5 -> 262.3 s):
    # a spoken word lasts at most ~0.09 s per character + 0.35 s
    wend = lambda w: min(w['end'], w['start'] + 0.35 + 0.09 * len(w['text']))
    cues = [[g[0]['start'], wend(g[-1]), us(' '.join(w['text'] for w in g))] for g in groups]
    for k, c in enumerate(cues):
        nxt = cues[k + 1][0] - 0.04 if k + 1 < len(cues) else c[1] + 1.5
        end = min(c[1] + 0.3, nxt)
        need = max(MIND, len(c[2]) / CPS)
        if end - c[0] < need:
            end = min(nxt, c[0] + need)
        c[1] = max(c[1], min(end, c[0] + MAXD))      # never before the last word, <= 7 s unless the speech is longer
    # SYS-6: a cue still shorter than MIND (blocked by the next one) is merged with its neighbor when the text fits
    k = 0
    while k < len(cues):
        c = cues[k]
        if c[1] - c[0] < MIND - 1e-6:
            if k + 1 < len(cues) and len(c[2]) + 1 + len(cues[k + 1][2]) <= MAXC:
                cues[k:k + 2] = [[c[0], cues[k + 1][1], c[2] + ' ' + cues[k + 1][2]]]
                continue
            if k > 0 and len(cues[k - 1][2]) + 1 + len(c[2]) <= MAXC:
                cues[k - 1:k + 1] = [[cues[k - 1][0], c[1], cues[k - 1][2] + ' ' + c[2]]]
                k -= 1
                continue
        k += 1
    stats = []
    with open(out, 'w') as f:
        for k, (a, b, t) in enumerate(cues, 1):
            f.write(f'{k}\n{ts(a)} --> {ts(b)}\n{wrap(t)}\n\n')
            stats.append({'n': k, 'dur': round(b - a, 2), 'chars': len(t), 'cps': round(len(t) / max(0.01, b - a), 1),
                          'lines': wrap(t).count('\n') + 1, 'maxline': max(len(x) for x in wrap(t).split('\n'))})
    worst = max(stats, key=lambda s: s['cps'])
    print(len(cues), 'cues; max cps', worst['cps'], '(cue', worst['n'], '); max dur', max(s['dur'] for s in stats),
          '; max line', max(s['maxline'] for s in stats), '; over 17 cps:', sum(s['cps'] > CPS for s in stats))
    if rep:
        json.dump(stats, open(rep, 'w'), indent=0)


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[1], a[a.index('--report') + 1] if '--report' in a else None)
