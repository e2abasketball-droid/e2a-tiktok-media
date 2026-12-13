#!/usr/bin/env python3
"""E2A Learn on-screen reading-time audit (2026-12-13, E2AL-019 V2, S-READ): every caption (+ sub), verdict, badge, tag
and point-panel item must stay on screen >= words / 3.0 + 0.6 s (point items: from their reveal to the panel end).
  python3 learn/tools/read_time_audit.py props.json [--wps 3.0]      exit 1 when a text is too short"""
import json, sys, argparse

ap = argparse.ArgumentParser(); ap.add_argument('props'); ap.add_argument('--wps', type=float, default=3.0)
a = ap.parse_args()
d = json.load(open(a.props))
rows = []
for i in d['learn']:
    if i['type'] in ('caption', 'verdict', 'badge', 'tag'):
        t = i.get('text') or i.get('label') or i.get('title') or ''
        rows.append((i['type'], i['from'], i['to'], t + (' ' + i['sub'] if i.get('sub') else '')))
    elif i['type'] == 'point':
        rows += [('point', it['at'], i['to'], it['text']) for it in i['items']]
bad = 0
for ty, f, t, txt in rows:
    need = len(txt.replace('·', ' ').split()) / a.wps + 0.6
    if t - f < need - 1e-6:
        bad += 1
        print(f'SHORT {ty:8s} {f:7.2f} on {t - f:.2f} s, needs {need:.2f}  {txt}')
print(f'{len(rows)} texts, {bad} short')
sys.exit(1 if bad else 0)
