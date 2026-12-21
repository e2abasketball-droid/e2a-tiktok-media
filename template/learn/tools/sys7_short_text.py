#!/usr/bin/env python3
"""SYS-7 short-text proposals (E2A Learn V005, 21 Dec 2026): check and apply shorter caption texts for captions that are
too short to read (words / 3.3 + 0.6 s, sys7_captions.py) and have no room to be held longer.

For each proposal {id, t, old, new | action: extend | retime} against the episode's CURRENT props:
  room      = next caption 'from' (or the next chapter/intro/outro card) - caption 'from'
  max_words = the most words that can be read in `room` (learn_qa tolerance 0.05 s)
  new_words / new_need; fits = new_need <= room + 0.05
  apply: text replaced and 'to' set to min(from + need, room end) (never shorter than before);
         action 'extend' only sets 'to'; 'retime' is reported, never applied (edit decision).
Frames to re-render per applied caption: [old_to - 0.3 s fade, new_to] widened to include the whole caption
([from - 0.3 s, max(old_to, new_to)]: the text itself changes on every frame it is shown).

  python3 learn/tools/sys7_short_text.py check  proposals.json --props E2AL-058=props.json ... [--md out.md] [--json out.json]
  python3 learn/tools/sys7_short_text.py apply  proposals.json --id E2AL-058 --props props.json --out props.new.json --report r.json
"""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sys7_captions as S  # noqa: E402

FADE = S.FADE


def caps_of(props):
    return sorted([o for o in props['learn'] if o.get('type') == 'caption'], key=lambda o: o['from'])


def room_of(props, c):
    caps = caps_of(props)
    i = caps.index(c)
    nx = caps[i + 1]['from'] if i + 1 < len(caps) else math.inf
    card = min([o['from'] for o in props['learn'] if o.get('type') in S.BLOCKERS and o['from'] > c['from'] + 1e-6] or [math.inf])
    return min(nx, card) - c['from']


def nwords(text):
    return S.words({'text': text})


def need_w(n):
    return n / S.CAP_WPS + S.CAP_BASE


def find(props, t, old=None):
    for c in caps_of(props):
        if abs(c['from'] - t) < 0.02 and (old is None or c.get('text') == old):
            return c
    return None


def check_one(props, p, fps=30):
    c = find(props, p['t'], p.get('old'))
    if c is None:
        return dict(p, status='NOT_FOUND', reason='caption with this start/text not in the props (different version?)')
    room = room_of(props, c)
    dur = c['to'] - c['from']
    ow = nwords(c.get('text', ''))
    r = dict(p, room=round(room, 3), dur=round(dur, 3), old_words=ow, old_need=round(need_w(ow), 3),
             max_words=max(0, math.floor((room - S.CAP_BASE + S.TOL) * S.CAP_WPS + 1e-9)))
    act = p.get('action', 'text')
    if act == 'retime':
        r['status'] = 'RETIME_REQUIRED'
        return r
    if act == 'extend':
        need = need_w(ow)
    else:
        nw = nwords(p['new'])
        need = need_w(nw)
        r['new_words'] = nw
        r['new_need'] = round(need, 3)
    r['fits'] = bool(need <= room + S.TOL)
    new_to = max(c['to'], min(c['from'] + need, c['from'] + room))
    r['new_to'] = round(new_to, 3)
    r['new_dur'] = round(new_to - c['from'], 3)
    r['meets_sys7'] = bool(new_to - c['from'] >= need - S.TOL)
    a = c['from'] - FADE if act != 'extend' else c['to'] - FADE
    r['frames'] = [max(0, math.floor(a * fps) - 1), math.ceil(max(c['to'], new_to) * fps) + 1]
    r['status'] = 'OK' if r['fits'] and r['meets_sys7'] else 'DOES_NOT_FIT'
    return r


def apply(props, proposals, eid, fps=30):
    rows = []
    for p in proposals:
        if p['id'] != eid:
            continue
        r = check_one(props, p, fps)
        if r['status'] == 'OK':
            c = find(props, p['t'], p.get('old'))
            if p.get('action', 'text') == 'text':
                c['text'] = p['new']
            c['to'] = r['new_to']
            r['applied'] = True
        rows.append(r)
    return rows


def md_table(rows):
    L = ['| Video | Start | Current text (words, on screen / needs) | Proposed | Words | Needs ≤ room | Status | Comment |',
         '|---|---|---|---|---|---|---|---|']
    for r in rows:
        t = r['t']
        new = r.get('new') or {'extend': '(same text, hold longer)', 'retime': '—'}.get(r.get('action'), '')
        if r.get('alt'):
            new += f" (alt: {r['alt']})"
        cur = f"{r.get('old')} ({r.get('old_words', '?')}, {r.get('dur', '?')} s / {r.get('old_need', '?')} s)"
        nw = r.get('new_words', r.get('old_words', ''))
        nd = r.get('new_need', r.get('old_need', ''))
        L.append(f"| {r['id']} | {int(t // 60)}:{t % 60:04.1f} | {cur} | {new} | {nw} | {nd} ≤ {r.get('room', '')} s | {r['status']} | {r.get('comment', '')} |")
    return '\n'.join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['check', 'apply'])
    ap.add_argument('proposals')
    ap.add_argument('--props', nargs='+', required=True, help='check: ID=path ...; apply: path')
    ap.add_argument('--id')
    ap.add_argument('--out')
    ap.add_argument('--report')
    ap.add_argument('--md')
    ap.add_argument('--json')
    ap.add_argument('--fps', type=float, default=30)
    a = ap.parse_args()
    P = json.load(open(a.proposals))['proposals']
    if a.cmd == 'check':
        pm = dict(x.split('=', 1) for x in a.props)
        cache = {}
        rows = []
        for p in P:
            if p['id'] not in pm:
                rows.append(dict(p, status='NO_PROPS'))
                continue
            props = cache.setdefault(p['id'], json.load(open(pm[p['id']])))
            rows.append(check_one(props, p, a.fps))
        for r in rows:
            print(r['id'], r['t'], r['status'], r.get('new_words'), r.get('new_need'), r.get('room'))
        if a.md:
            open(a.md, 'w').write(md_table(rows) + '\n')
        if a.json:
            json.dump(rows, open(a.json, 'w'), indent=1)
        bad = [r for r in rows if r['status'] in ('DOES_NOT_FIT', 'NOT_FOUND')]
        return 1 if bad else 0
    props = json.load(open(a.props[0]))
    rows = apply(props, P, a.id, a.fps)
    json.dump(props, open(a.out, 'w'), separators=(',', ':'))
    if a.report:
        json.dump({'id': a.id, 'props_in': a.props[0], 'rows': rows}, open(a.report, 'w'), indent=1)
    for r in rows:
        print(r['t'], r['status'], r.get('frames'), r.get('new'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
