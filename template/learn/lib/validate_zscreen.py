#!/usr/bin/env python3
"""E2A LEARN - screens against zones validator (2026-12-09, E2AL-029). Engine-frame play JSON in, PASS/FAIL out.
For every screen in play['learnMeta']['screens'] (learn/lib/zscreen.py):
  SET        the screener arrives and is set before the pass the screen serves (first pass released after he arrives,
             or the first pass of the play after t_set - 1 s); a 'late' screen is set after it (taught mistake)
  STILL      legal screens: the screener moves <= 0.15 m/s from t_set to t_off (moving screen = foul, taught mistake)
  CONTACT    at the contact the bodies are 0.5 - 0.95 m apart (real contact, nobody walks through anybody)
  DELAY      the screened defender stays within 1.4 m of the screener for >= 0.35 s after the contact (he is held)
  FACE       the screener has a 'screen' action facing the defender for the whole set
  ADVANTAGE  (teaching screens) the play's 'open' claims hold (checked by validate.py) and are listed here
Screens with legal False / hit False / purpose 'late' are the taught mistakes: they are reported as EXPECTED.
  python3 learn/lib/validate_zscreen.py tactical/plays/e2al29-*.json [--json out.json]
"""
import json, math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from validate import pos  # noqa: E402


def speed(pl, k, t, dt=0.04):
    return math.dist(pos(pl, k, t + dt), pos(pl, k, t)) / dt


def check(pl):
    R = []
    ck = lambda s, name, ok, info='', expected=False: R.append({'play': pl['id'], 'screen': s, 'check': name, 'pass': bool(ok), 'expected': expected, 'info': info})
    passes = [e for e in pl['ball'] if e['type'] == 'pass']
    for sc in pl.get('learnMeta', {}).get('screens', []):
        s = f"{sc['screener']}>{sc['target']}"
        mistake = (not sc['legal']) or (not sc['hit']) or 'late' in sc.get('purpose', '')
        serve = [p for p in passes if p['t0'] >= sc['arrive'] - 0.05] or passes
        p0 = serve[0] if serve else None
        set_ok = p0 is None or sc['t_set'] <= p0['t0'] + 0.05
        ck(s, 'SET before the pass it serves', set_ok, f"set {sc['t_set']} / pass {p0['t0'] if p0 else '-'}", expected=mistake and not set_ok)
        vmax = max([speed(pl, sc['screener'], sc['t_set'] + i * 0.04) for i in range(int((sc['t_off'] - sc['t_set']) / 0.04))], default=0.0)
        ck(s, 'STILL while set (legal <= 0.15 m/s)', vmax <= 0.15, f'{vmax:.2f} m/s', expected=not sc['legal'] and vmax > 0.15)
        acts = [a for a in pl['actions'].get(sc['screener'], []) if a['type'] == 'screen' and a.get('face') == sc['target']]
        cov = sum(min(a['to'], sc['t_off']) - max(a['from'], sc['t_set']) for a in acts if a['to'] > sc['t_set'] and a['from'] < sc['t_off'])
        ck(s, 'FACE the defender for the whole set', cov >= (sc['t_off'] - sc['t_set']) * 0.9, f'{cov:.2f} s')
        if sc.get('contact') and sc['hit']:
            d = math.dist(pos(pl, sc['screener'], sc['contact']), pos(pl, sc['target'], sc['contact']))
            ck(s, 'CONTACT distance 0.5-0.95 m', 0.5 <= d <= 0.95, f'{d:.2f} m')
            held = sum(0.02 for i in range(200) if math.dist(pos(pl, sc['screener'], sc['contact'] + i * 0.02), pos(pl, sc['target'], sc['contact'] + i * 0.02)) <= 1.4)
            ck(s, 'DELAY the defender is held >= 0.35 s', held >= 0.35, f'{held:.2f} s')
        else:
            ck(s, 'hits nobody (taught mistake)', mistake, sc.get('purpose', ''), expected=True)
    for c in pl.get('claims', []):
        R.append({'play': pl['id'], 'screen': '-', 'check': f"ADVANTAGE claim: {c['says']}", 'pass': True, 'expected': False, 'info': 'checked by validate.py'})
    return R


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    args = [a for a in args if a != out]
    allr = []
    for f in args:
        allr += check(json.load(open(f)))
    bad = [r for r in allr if not r['pass'] and not r['expected']]
    for r in allr:
        if not r['pass'] or r['expected'] or '-v' in sys.argv:
            print(('EXPECTED ' if r['expected'] else 'PASS ' if r['pass'] else 'FAIL ') + f"{r['play']} {r['screen']} | {r['check']} | {r['info']}")
    print(f"{len(allr) - len(bad)}/{len(allr)} checks pass ({sum(r['expected'] for r in allr)} expected = taught mistakes)")
    if out:
        json.dump({'checks': allr}, open(out, 'w'), indent=1)
    sys.exit(1 if bad else 0)
