#!/usr/bin/env python3
"""E2A INNOVATION LAB - A4 reusable play catalogue (2026-12-19).

Registers EXISTING canonical play files (template/tactical/plays/*.json) per concept: id, file sha256, last commit that
touched it, duration, players, ball events, passes, screens, and the A2 suite result on the engine's own dump. It does
not create or rename plays (no duplicates of approved plays under another name). Output JSON is the single interface the
Interactive prototype (F) and episodes read: {concept -> [play records]}.

  python3 -I tools/lab/play_catalog.py --out catalog.json [--no-suite]
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
TEMPLATE = os.path.join(REPO, 'template')
sys.path.insert(0, HERE)
import run_ball_suite as suite  # noqa: E402

CONCEPTS = {
    'spain_pnr': ['spain-a-roll', 'spain-b-pop', 'spain-d-drop', 'spain-e-switch'],
    'hammer': ['hammer-a-skip', 'hammer-b-rim'],
    'elevator': ['elevator-a-chase', 'elevator-b-switch'],
    'horns': ['horns-rp-a-help', 'horns-rp-b-stay'],
    'chicago': ['chicago-v3-trail-drive', 'chicago-v3-under-three'],
    'floppy': ['floppy-a-curl', 'floppy-b-fade'],
    'pistol': ['pistol-a-under', 'pistol-b-over'],
    'slip': ['slip-a-dive', 'slip-b-pullup'],
    'zone_2_3': ['zone23-a-nail', 'zone23-b-skip', 'zone23-c-slow'],
    'diamond_press_1_2_1_1': ['e2al5-deny-good', 'e2al5-broken-good'],
}


def git(*a):
    return subprocess.run(['git', *a], cwd=REPO, capture_output=True, text=True).stdout.strip()


def record(pid, do_suite):
    path = os.path.join(TEMPLATE, 'tactical', 'plays', f'{pid}.json')
    if not os.path.exists(path):
        return {'play_id': pid, 'status': 'MISSING'}
    raw = open(path, 'rb').read(); P = json.loads(raw)
    ev = P.get('ball', [])
    rel = os.path.relpath(path, REPO)
    rec = {'play_id': pid, 'title': P.get('title', ''), 'file': rel, 'sha256': hashlib.sha256(raw).hexdigest()[:16],
           'last_commit': git('log', '-1', '--format=%h %cs', '--', rel) or 'unknown',
           'duration_s': P.get('duration'), 'players': [p['id'] for p in P.get('players', [])],
           'roles': {p['id']: p.get('role', '') for p in P.get('players', [])},
           'ball_events': len(ev), 'passes': sum(e['type'] == 'pass' for e in ev),
           'finish': next((e['type'] for e in ev if e['type'] in ('shot', 'layup')), None),
           'screens': len(P.get('screens', [])), 'engine': 'remotion-three (Tactical3D, template/src/tactical/play.ts)',
           'status': 'EXISTING (approval per episode memory, not by this catalogue)'}
    if do_suite:
        with tempfile.TemporaryDirectory() as td:
            dp = os.path.join(td, 'd.json')
            r = subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', path, dp, '60'],
                               cwd=TEMPLATE, capture_output=True)
            if r.returncode == 0:
                res = suite.results(path, dp)
                rec['a2_suite'] = {'pass': sum(res.values()), 'total': len(res), 'fail': sorted(k for k, v in res.items() if not v)}
            else:
                rec['a2_suite'] = 'DUMP_FAILED'
    return rec


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--no-suite', action='store_true')
    a = ap.parse_args()
    cat = {'schema': 'e2a.lab.play_catalog/v1', 'repo_head': git('rev-parse', '--short', 'HEAD'),
           'concepts': {c: [record(p, not a.no_suite) for p in ids] for c, ids in CONCEPTS.items()}}
    json.dump(cat, open(a.out, 'w'), indent=1)
    n = sum(len(v) for v in cat['concepts'].values())
    print(f'{len(cat["concepts"])} concepts, {n} plays -> {a.out}')


if __name__ == '__main__':
    main()
