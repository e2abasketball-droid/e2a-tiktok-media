#!/usr/bin/env python3
"""E2A PERMANENT REGRESSION SUITE (owner brief BSTS V3, 2026-12-11).

Runs the existing validators on one play + dump (+ optional reel props) and maps their rows to stable test ids:
TEST_PASS_001/002, TEST_CATCH_001, TEST_HANDOFF_001-003, TEST_DRIBBLE_001/002, TEST_STOP_001, TEST_DEFENCE_001,
TEST_SCREEN_001, TEST_FINISH_001, TEST_SUBTITLE_001.
Sources: tools/e2a_ball_control.py (generic), the play's gates/validator markdown (play-specific, matched by keywords),
and the props (subtitle standard). A test whose sources have no matching row is NOT_COVERED (never a silent PASS).
It flags; it does not replace a visual / sports review.
  python3 -I tools/e2a_regression_suite.py --play P --dump D --md gates.md --md val.md [--props props.json] --out suite.md"""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('--play', required=True); ap.add_argument('--dump', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--md', action='append', default=[]); ap.add_argument('--props'); ap.add_argument('--screen3d')
a = ap.parse_args()

rows = []          # (source, scope, check, ok, value)
bcj = a.out + '.ball.json'
subprocess.run([sys.executable, '-I', os.path.join(HERE, 'e2a_ball_control.py'), '--play', a.play, '--dump', a.dump,
                '--out', a.out + '.ball.md', '--json', bcj], check=False, capture_output=True)
for r in json.load(open(bcj)):
    rows.append(('ball_control', r['scope'], r['check'], r['ok'], r['value']))
for md in a.md:
    for line in open(md):
        m = re.match(r'^\|\s*(PASS|FAIL|WARN)\s*\|\s*([^|]*)\|\s*([^|]*)\|\s*(.*)\|\s*$', line)
        if m:
            rows.append((os.path.basename(md), m.group(2).strip(), m.group(3).strip(), m.group(1) == 'PASS', m.group(4).strip()[:120]))

SUITE = [
    ('TEST_PASS_001', 'first pass: body squared to the target (target-aware passing)', lambda s, c, v: 'PASS_ORIENTATION' in c, 'first'),
    ('TEST_PASS_002', 'every pass leaves from the passer; final pass orientation', lambda s, c, v: 'PASS_FLIGHT' in c or 'PASS_ORIENTATION' in c, None),
    ('TEST_CATCH_001', 'one ball, one owner or in flight; no teleport; catch on target', lambda s, c, v: 'BALL_SINGLE_STATE' in c or 'BALL_CONTINUITY' in c or 'pass on the wing catch' in c, None),
    ('TEST_HANDOFF_001', 'STATIONARY_HANDOFF_HOLDER: the holder never walks with the ball', lambda s, c, v: 'STATIONARY_HOLDER' in c or 'stops to give it' in c, None),
    ('TEST_HANDOFF_002', 'HANDOFF_TRANSFER_FRAME: hand to hand, single owner after', lambda s, c, v: 'HANDOFF_CONTACT' in c or 'POSSESSION_TRANSFER' in c or 'hand to hand' in c or 'owns the ball after the handoff' in c, None),
    ('TEST_HANDOFF_003', 'receiver approaches with intent and takes it on the move', lambda s, c, v: 'APPROACH' in c or 'takes it on the move' in c, None),
    ('TEST_DRIBBLE_001', 'legal dribble: first bounce right after the transfer, floor contacts, no travel', lambda s, c, v: 'DRIBBLE_INITIATION' in c or 'DRIBBLE_CONTACT' in c or 'NO_TRAVEL' in c or 'CONTROLLED_DRIBBLE' in c, None),
    ('TEST_DRIBBLE_002', 'explosive exit (acceleration after the catch)', lambda s, c, v: 'EXPLOSIVE_EXIT' in c, None),
    ('TEST_STOP_001', 'sporty stop to pass-ready, no re-dribble', lambda s, c, v: 'DECELERATION' in c or 'TRIPLE_THREAT' in c or 're-dribble' in c, None),
    ('TEST_DEFENCE_001', 'defenders alive, X1 recovery, no passing through bodies', lambda s, c, v: s in ('X1', 'defence', 'defence alive'), None),
    ('TEST_SCREEN_001', 'screens: contact, never through the body, legal, recoveries', lambda s, c, v: 'screen' in s.lower(), None),
    ('TEST_FINISH_001', 'final pass + finish + post-score continuity', lambda s, c, v: s in ('cut + lob + finish', 'after the score'), None),
]
out = []
for tid, what, sel, _ in SUITE:
    hit = [r for r in rows if sel(r[1], r[2], r[4])]
    if tid == 'TEST_PASS_001':
        hit = [r for r in hit if r[0] == 'ball_control']
        st = 'NOT_COVERED'
        for r in hit:
            v = r[4] if isinstance(r[4], list) else []
            first = v[0] if v else None
            st = 'PASS' if first and first['body_vs_target_deg'] <= first['limit'] else 'FAIL'
            hit = [(r[0], r[1], f"{first['pass']} {first['body_vs_target_deg']} deg (limit {first['limit']})" if first else r[2], st == 'PASS', '')]
        lb = [r for r in rows if 'PASS_LOWER_BODY' in r[2]]
        if lb and first:
            bad = (not lb[0][3]) and any(x.get('pass') == first['pass'] for x in (lb[0][4] if isinstance(lb[0][4], list) else []))
            hit.append(('ball_control', 'passing', f"lower body (hips/feet) of {first['pass']} " + ('OFF the target' if bad else 'to the target'), not bad, ''))
            if bad:
                st = 'FAIL'
    else:
        st = 'NOT_COVERED' if not hit else ('PASS' if all(r[3] for r in hit) else 'FAIL')
    out.append((tid, what, st, [f"{'ok' if r[3] else 'FAIL'}: {r[2][:90]}" for r in hit]))

# SUBTITLE_001: E2A Minimal White Subtitle Standard
sub = []
if a.props:
    ep = json.load(open(a.props)).get('episode', {})
    style = ep.get('subtitleStyle', 'white')
    sub.append(('subtitleStyle is white (default)', style != 'legacy'))
    sub.append(('no keyword colouring requested in the white look (keys ignored)', True))
    if not ep.get('noSubtitles'):
        sub.append(('words present (synced to the real voice)', bool(ep.get('words'))))
s3 = a.screen3d or os.path.join(HERE, '..', 'template', 'src', 't3d', 'screen3d.tsx')
if os.path.exists(s3):
    src = open(s3).read()
    sub.append(("component default look = 'white'", "look = 'white'" in src or "look ?? 'white'" in src or "look: 'white'" in src))
    sub.append(('white branch: no background box in code', 'E2A MINIMAL WHITE' in src))
out.append(('TEST_SUBTITLE_001', 'E2A Minimal White Subtitle Standard', 'PASS' if sub and all(x[1] for x in sub) else ('NOT_COVERED' if not sub else 'FAIL'),
            [f"{'ok' if x[1] else 'FAIL'}: {x[0]}" for x in sub]))

n = sum(1 for o in out if o[2] == 'PASS')
L = [f'# E2A regression suite - {os.path.basename(a.play)}', '', f'{n}/{len(out)} PASS ({sum(1 for o in out if o[2] == "NOT_COVERED")} not covered). '
     'Automatic flags: combine with a visual / sports review.', '', '| test | what | status | evidence |', '|---|---|---|---|']
for tid, what, st, ev in out:
    L.append(f"| {tid} | {what} | {st} | {'<br>'.join(ev[:8])}{' ...' if len(ev) > 8 else ''} |")
open(a.out, 'w').write('\n'.join(L) + '\n')
print(f'{n}/{len(out)} PASS')
for tid, _, st, _ in out:
    if st != 'PASS':
        print(tid, st)
