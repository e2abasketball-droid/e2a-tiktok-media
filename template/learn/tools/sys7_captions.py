#!/usr/bin/env python3
"""SYS-7 reading time for E2A Learn captions, applied to an existing props file (no generator re-run).

SYS-7 (owner QA 13 Dec 2026, first implemented in the E2AL-017 V2 generator): a caption needs
    words / 3.3 + 0.6 s
on screen. A short caption KEEPS its 'from' (it is anchored to the voice) and is held longer, up to the next caption.
Whatever still cannot be read after that is only REPORTED (the fix would be a shorter text = editorial decision).

Word count = the learn_qa scanner's (S-CAP-SHORT): text (sub only with --with-sub) split on blanks, '·', '→' and '/'.

V004 additions (owner authorisation 20 Dec: "apply SYS-7 to captions that really need it"):
  --min-short S  only captions that miss the rule by >= S seconds are touched (default 0.10 s = 3 frames; a caption
                 1-2 frames short is not "really" too short to read)
  --min-gain G   an extension smaller than G seconds is not applied (default 0.15 s): it would not change readability
  A caption is never held over the next caption, nor under a chapter / intro / outro card that starts after its 'from'
  (a card that already cuts the caption short = blocked: the text must be shortened or the card moved).

  python3 learn/tools/sys7_captions.py props.json --out props.sys7.json [--report r.json] [--fps 30]

The report lists every short caption with its decision (applied / partial / blocked / marginal) and, for the applied
ones, the master frame range that must be re-rendered (the caption fade-out moves: [old_to - 0.3 s, new_to]).
"""
import argparse
import json
import math
import re
import sys

CAP_WPS = 3.3
CAP_BASE = 0.6
TOL = 0.05          # learn_qa tolerance (dur < need - 0.05 -> S-CAP-SHORT)
FADE = 0.3          # Caption fade-out in src/learn/E2ALearn.tsx
BLOCKERS = ('chapter', 'intro', 'outro')
r3 = lambda x: round(float(x), 3)


WITH_SUB = False    # learn_qa counts the main text only (the 55 confirmed findings); --with-sub = the 017 generator count


def words(c):
    txt = c.get('text', '')
    if not isinstance(txt, str):
        txt = ' '.join(txt)
    if WITH_SUB and c.get('sub'):
        txt += ' ' + c['sub']
    return len([w for w in re.split(r'[\s·→/]+', txt) if w])


def need_of(c):
    return words(c) / CAP_WPS + CAP_BASE


def apply_sys7(props, min_short=0.10, min_gain=0.15, fps=30):
    learn = props['learn']
    caps = sorted([o for o in learn if o.get('type') == 'caption'], key=lambda o: o['from'])
    rows = []
    for i, c in enumerate(caps):
        need = need_of(c)
        dur = c['to'] - c['from']
        if dur >= need - TOL:
            continue
        short = need - dur
        nx = caps[i + 1]['from'] if i + 1 < len(caps) else math.inf
        card = min([o['from'] for o in learn if o.get('type') in BLOCKERS and o['from'] > c['from'] + 1e-6] or [math.inf])
        limit = min(nx, card)
        target = min(c['from'] + need, limit)
        gain = target - c['to']
        row = {'from': r3(c['from']), 'to': r3(c['to']), 'text': c.get('text'), 'words': words(c), 'dur': r3(dur),
               'need': r3(need), 'short': r3(short), 'limit': 'next caption' if nx <= c['from'] + need else
               ('card' if card <= c['from'] + need else None)}
        if short < min_short - 1e-9:
            row['decision'] = 'marginal'          # < 3 frames: not really too short, left as is
        elif gain < min_gain - 1e-9:
            row['decision'] = 'blocked'           # no room before the next caption / card: needs a shorter text
        else:
            row['decision'] = 'applied' if target - c['from'] >= need - TOL else 'partial'
            row['new_to'] = r3(target)
            row['new_dur'] = r3(target - c['from'])
            row['frames'] = [max(0, math.floor((c['to'] - FADE) * fps) - 1), math.ceil(target * fps) + 1]
            c['to'] = r3(target)
        rows.append(row)
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('props')
    ap.add_argument('--out')
    ap.add_argument('--report')
    ap.add_argument('--min-short', type=float, default=0.10)
    ap.add_argument('--min-gain', type=float, default=0.15)
    ap.add_argument('--with-sub', action='store_true')
    ap.add_argument('--fps', type=float)
    a = ap.parse_args(argv)
    global WITH_SUB
    WITH_SUB = a.with_sub
    props = json.load(open(a.props))
    fps = a.fps or props.get('episode', {}).get('fps', 30)
    rows = apply_sys7(props, a.min_short, a.min_gain, fps)
    for r in rows:
        extra = f" -> {r['new_dur']:.2f}s frames {r['frames']}" if 'new_to' in r else ''
        print(f"{r['decision']:8s} {r['from']:8.3f} {r['dur']:.2f}s need {r['need']:.2f}s{extra}  {r['text']}")
    if a.out:
        json.dump(props, open(a.out, 'w'), separators=(',', ':'))
    if a.report:
        json.dump({'props': a.props, 'min_short': a.min_short, 'min_gain': a.min_gain, 'rows': rows}, open(a.report, 'w'), indent=1)
    return rows


if __name__ == '__main__':
    main()
    sys.exit(0)
