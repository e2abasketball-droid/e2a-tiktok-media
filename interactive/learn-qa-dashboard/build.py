#!/usr/bin/env python3
"""E2A Learn QA dashboard: embed the learn_qa V3 aggregate into one offline HTML (dist/e2a-learn-qa-dashboard.html).

Source (in this repo): docs/e2a-learn/qa/_ALL_FINDINGS.json, written by template/learn/tools/learn_qa_batch.py
(warn+error rows with severity, confidence, verdict, class, evidence, master timestamps + per-video meta and info counts).
--full FILE uses the batch's --full-json instead (info rows included: larger, keep it out of the public repo).

Usage: python3 -I interactive/learn-qa-dashboard/build.py [--src JSON] [--full JSON] [--out HTML]   (exit 1 on invalid data)
"""
import argparse, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / 'docs' / 'e2a-learn' / 'qa' / '_ALL_FINDINGS.json'
CLASSES = ['critical error', 'minor technical error', 'possible improvement', 'false positive',
           'requires coach review', 'requires human audio review']
KEYS = ['episode', 't0', 't1', 'cat', 'code', 'severity', 'confidence', 'judge', 'verdict', 'class', 'who', 'shot', 'play', 'evidence']


def slim(rows, msg_max=220):
    """rows -> list of lists (column order KEYS) to keep the HTML small; evidence trimmed."""
    out = []
    for r in rows:
        ev = str(r.get('evidence', ''))
        out.append([r.get(k, '') if k != 'evidence' else (ev if len(ev) <= msg_max else ev[:msg_max - 1] + '…') for k in KEYS])
    return out


def validate(d):
    errs = []
    if not isinstance(d.get('videos'), dict) or not d['videos']:
        errs.append('no videos')
    for r in d.get('findings', []):
        if r.get('episode') not in d.get('videos', {}):
            errs.append(f"finding for unknown video {r.get('episode')}")
        if r.get('severity') not in ('info', 'warn', 'error'):
            errs.append(f"bad severity {r.get('severity')}")
        if r.get('severity') != 'info' and r.get('class') not in CLASSES:
            errs.append(f"warn+ row without a valid class: {r.get('episode')} {r.get('code')} {r.get('class')}")
        try:
            float(r.get('t0')), float(r.get('t1'))
        except (TypeError, ValueError):
            errs.append(f"bad timestamps {r.get('episode')} {r.get('code')}")
    return errs[:20]


def build(d, template):
    videos = {k: dict(title=v.get('title', ''), version=v.get('version', ''), duration=v.get('duration', 0),
                      shots=v.get('shots', 0), plays=v.get('plays', 0), info=v.get('info_counts', {}), script=v.get('script', False))
              for k, v in sorted(d['videos'].items())}
    data = dict(scanner=d.get('scanner', 'learn_qa V3'), classes=CLASSES, keys=KEYS, videos=videos, rows=slim(d['findings']),
                full=any(r.get('severity') == 'info' for r in d['findings']))
    js = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return template.replace('/*__DATA__*/null', js)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=str(SRC))
    ap.add_argument('--full')
    ap.add_argument('--out', default=str(HERE / 'dist' / 'e2a-learn-qa-dashboard.html'))
    a = ap.parse_args()
    d = json.load(open(a.full or a.src))
    errs = validate(d)
    if errs:
        print('INVALID:', *errs, sep='\n  ')
        sys.exit(1)
    html = build(d, (HERE / 'index.html').read_text())
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(html)
    print(f'[learn-qa-dashboard] {len(d["videos"])} videos · {len(d["findings"])} rows -> {a.out} ({len(html) // 1024} KB)')


if __name__ == '__main__':
    main()
