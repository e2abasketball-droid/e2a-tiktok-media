#!/usr/bin/env python3
"""E2A INNOVATION LAB - ball: runner for the state machine (fixtures V2 + catalogue plays) (2026-12-20).

  python3 -I tools/lab/ball/run_ball_v2.py fixtures --dir /tmp/lab/ball/fx            # builds + checks fixtures_v2
  python3 -I tools/lab/ball/run_ball_v2.py catalog --out /tmp/lab/ball/cat [--feet]  # 23 catalogue plays -> findings
Exit code 1 if a fixture misbehaves (catalogue mode always exits 0: it is a findings report).
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(REPO, 'template')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import ball_state as bs  # noqa: E402
import fixtures_v2 as fx  # noqa: E402
import pocket_pass as pk  # noqa: E402


def check_fixture(d, fid, e):
    """-> list of (fid, mode, ok, detail)."""
    P = json.load(open(os.path.join(d, f'{fid}.play.json'))); D = json.load(open(os.path.join(d, f'{fid}.dump.json')))
    modes = [('com', None)]
    if e.get('feet'):
        modes.append(('feet', json.load(open(os.path.join(d, f'{fid}.feet.json')))))
    out = []
    for name, feet in modes:
        r = bs.run(P, D, feet)
        why = []
        if set(r['fail']) != set(e['must_fail']):
            why.append(f"FAIL codes {r['fail']} != expected {e['must_fail']}")
        miss = [s for s in e['need_states'] if not r['state_frames'][s]]
        if miss:
            why.append(f'missing states {miss}')
        if 'hand_changes' in e:
            hc = sum(s.get('hand_changes', 0) for s in r['segments'] if s['state'] == 'DRIBBLE')
            if hc != e['hand_changes']:
                why.append(f'hand changes {hc} != {e["hand_changes"]}')
        if e.get('floor_in_pass') and not any(f['B'][2] < 0.25 for f, s in zip(D['frames'], r['frames'])
                                              if s['s'] == 'PASS_FLIGHT'):
            why.append('no floor contact inside the bounce pass')
        if e.get('pocket'):
            base = pk.evaluate(P, D, pocket=False); opt = pk.evaluate(P, D, pocket=True)
            if base[0]['ok'] or not opt[0]['ok']:
                why.append(f'pocket opt-in: default ok={base[0]["ok"]} (want False), --pocket ok={opt[0]["ok"]} (want True)')
        out.append((fid, name, not why, '; '.join(why) or ', '.join(r['fail']) or 'clean'))
    return out


def run_fixtures(d):
    os.makedirs(d, exist_ok=True)
    exp = {}
    for fid, play, dump, feet, e in fx.fixtures():
        json.dump(play, open(os.path.join(d, f'{fid}.play.json'), 'w'))
        json.dump(dump, open(os.path.join(d, f'{fid}.dump.json'), 'w'))
        if feet:
            json.dump(feet, open(os.path.join(d, f'{fid}.feet.json'), 'w')); e['feet'] = True
        exp[fid] = e
    rows = []
    for fid, e in exp.items():
        rows += check_fixture(d, fid, e)
    return rows


def catalog_ids():
    import play_catalog
    return [p for ids in play_catalog.CONCEPTS.values() for p in ids]


def dump_play(pid, out, feet=False):
    pp = os.path.join(TEMPLATE, 'tactical', 'plays', f'{pid}.json')
    dp = os.path.join(out, f'{pid}.dump.json')
    r = subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', pp, dp, '60'], cwd=TEMPLATE,
                       capture_output=True, text=True)
    if r.returncode or not os.path.exists(dp):
        return pp, None, None
    fp = None
    if feet:
        fp = os.path.join(out, f'{pid}.feet.json')
        r = subprocess.run(['node', '--experimental-strip-types', '--import', os.path.join(HERE, 'json_hook.mjs'),
                            os.path.join(HERE, 'dump_feet33.mts'), pp, fp, '30', '--compile'], cwd=REPO,
                           capture_output=True, text=True)
        if r.returncode or not os.path.exists(fp):
            fp = None
    return pp, dp, fp


def run_catalog(out, feet=False):
    os.makedirs(out, exist_ok=True)
    rows = []
    for pid in catalog_ids():
        pp, dp, fp = dump_play(pid, out, feet)
        if dp is None:
            rows.append({'play': pid, 'status': 'DUMP_FAILED'}); continue
        P, D = json.load(open(pp)), json.load(open(dp))
        F = json.load(open(fp)) if fp else None
        r = bs.run(P, D, None)
        json.dump(r, open(os.path.join(out, f'{pid}.timeline.json'), 'w'))
        open(os.path.join(out, f'{pid}.md'), 'w').write(bs.to_md(r))
        row = {'play': pid, 'status': 'OK', 'fail': r['fail'], 'warn': r['warn'],
               'errors': [e for e in r['errors']], 'states': {k: v for k, v in r['state_frames'].items() if v},
               'pockets': pk.evaluate(P, D, pocket=True)}
        if F is not None:
            rf = bs.run(P, D, F)
            row['feet_travel'] = [{k: s.get(k) for k in ('player', 't_gather', 't_end', 'verdict', 'basis', 'steps_feet', 'reasons')}
                                  for s in rf['travel_segments']]
            row['feet_fail'] = rf['fail']
            row['feet_warn'] = rf['warn']
            row['feet_errors'] = [e for e in rf['errors'] if e['basis'] == 'feet']
        rows.append(row)
    json.dump(rows, open(os.path.join(out, 'catalog_findings.json'), 'w'), indent=1)
    open(os.path.join(out, 'FINDINGS.md'), 'w').write(findings_md(rows))
    return rows


def findings_md(rows):
    def codes(r, k):
        return ', '.join(r.get(k) or []) or '-'
    md = ['| play | FAIL (dump, CoM) | WARN (dump, CoM) | FAIL (V3.3 feet) | WARN (V3.3 feet) | pass orientation (base / --pocket) |',
          '|---|---|---|---|---|---|']
    for r in rows:
        if r.get('status') != 'OK':
            md.append(f"| {r['play']} | {r.get('status')} | | | | |"); continue
        pk_ = [p for p in r['pockets'] if not p['ok'] or p['class'] == 'pocket']
        ptxt = '; '.join(f"{p['pass']} {p['style']} {p['body_deg']}deg -> {p['class']} {'ok' if p['ok'] else 'FAIL'}" for p in pk_) or '-'
        md.append(f"| {r['play']} | {codes(r, 'fail')} | {codes(r, 'warn')} | {codes(r, 'feet_fail') if 'feet_fail' in r else 'n/a'} | "
                  f"{codes(r, 'feet_warn') if 'feet_warn' in r else 'n/a'} | {ptxt} |")
    md += ['', '### Error detail', '', '| play | t | code | level | basis | who | info |', '|---|---|---|---|---|---|---|']
    for r in rows:
        for e in r.get('errors', []) + r.get('feet_errors', []):
            md.append(f"| {r['play']} | {e['t']:.2f} | {e['code']} | {e['level']} | {e['basis']} | {e['who']} | {e['info']} |")
    return '\n'.join(md) + '\n'


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    a1 = sp.add_parser('fixtures'); a1.add_argument('--dir', required=True)
    a2 = sp.add_parser('catalog'); a2.add_argument('--out', required=True); a2.add_argument('--feet', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'fixtures':
        rows = run_fixtures(a.dir)
        for fid, mode, ok, det in rows:
            print(f"{'PASS' if ok else 'FAIL'} {fid} [{mode}] {det}")
        n = sum(r[2] for r in rows)
        print(f'{n}/{len(rows)} fixture checks behave as expected')
        sys.exit(0 if n == len(rows) else 1)
    rows = run_catalog(a.out, a.feet)
    for r in rows:
        print(r['play'], r.get('status'), 'FAIL', r.get('fail'), 'WARN', r.get('warn'), 'feetFAIL', r.get('feet_fail'))


if __name__ == '__main__':
    main()
