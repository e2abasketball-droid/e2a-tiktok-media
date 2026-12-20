#!/usr/bin/env python3
"""E2A Learn VIZ-LAB accuracy audit (V004): checks metrics against facts the masters' play files already state.
  - PnR coverage classifier vs the generator's coverage label (learnMeta.pnr.coverage, E2AL-004/007/009/029) and the
    play names of E2AL-044 (drop/g1 = drop, blitz/blitz-sr/notag/g3 = blitz, swall/g2 = switch). The classifier never
    reads either: geometry only.
  - Transition advantage vs the 'n_XvY' marks (E2AL-038, 059).
  - Potential passing options: is the actual next pass (0.3 s before it) the rank-1 / top-2 option? (half-court plays)
  - Help defense: on real drives (handler >= 1.5 m/s toward the rim), is the defender the generator tagged 'help'/'tag'
    among the two closest to the drive line?

    python3 template/learn/lib/viz_audit.py /tmp/learnreg/props_cur [--json out.json]
"""
import collections, glob, json, math, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import viz_metrics as V  # noqa: E402

N044 = {'drop': 'drop', 'g1': 'drop', 'blitz': 'blitz', 'blitz-sr': 'blitz', 'notag': 'blitz', 'g3': 'blitz', 'swall': 'switch', 'g2': 'switch'}


def run(props_dir, verbose=False):
    pnr, tr, conf = [], [], collections.Counter()
    pas = {'n': 0, 'top1': 0, 'top2': 0}
    hlp = {'n': 0, 'ok': 0}
    for f in sorted(glob.glob(os.path.join(props_dir, '*.json'))):
        ep = os.path.basename(f)[:3]
        E = json.load(open(f))['episode']
        for pid, pl in E['plays'].items():
            meta = (pl.get('learnMeta') or {}).get('pnr')
            if meta and meta.get('screens'):
                truth, ts, scr, src = meta['coverage'], meta['screens'][0]['from'], meta['screens'][0]['player'], 'learnMeta'
            elif ep == '044' and pid in N044:
                truth, ts, scr, src = N044[pid], pl['marks']['ballscreen_hit'], 'O5', 'name'
            else:
                truth = None
            if truth:
                r = V.pnr_coverage(pl, 'O1', scr, ts)
                pnr.append({'ep': ep, 'play': pid, 'truth': truth, 'got': r['coverage'], 'source': src, 'why': r['why']})
                conf[(truth, r['coverage'])] += 1
            for k, t in pl['marks'].items():
                m = re.fullmatch(r'n_(\d)v(\d)', k)
                if m:
                    got = V.transition_advantage(pl, t)['label']
                    tr.append({'ep': ep, 'play': pid, 'mark': k, 'got': got, 'ok': got == f'{m[1]}v{m[2]}'})
            if pl.get('court') != 'full':
                for b in pl['ball']:
                    t = b.get('t0', 0) - 0.3
                    if b['type'] != 'pass' or t < 0 or V.holder(pl, t) != b['from']:
                        continue
                    o = V.potential_passing_options(pl, t)['all']
                    if o:
                        pas['n'] += 1; pas['top1'] += o[0]['dst'] == b['to']; pas['top2'] += b['to'] in [x['dst'] for x in o[:2]]
            for d, ms in ((pl.get('learnMeta') or {}).get('moves') or {}).items():
                for mv in ms:
                    if d[0] != 'X' or (mv.get('tag') or '').strip().lower() not in ('help', 'helps', 'stunt', 'gap help', 'tag', 'tag roller'):
                        continue
                    t = mv['t0'] + 0.3
                    h = V.holder(pl, t)
                    if not h:
                        continue
                    v, p = V.vel(pl, h, t), V.pos(pl, h, t)
                    tw = (V.RIM[0] - p[0], V.RIM[1] - p[1]); L = math.hypot(*tw) or 1
                    if (v[0] * tw[0] + v[1] * tw[1]) / L < 1.5:
                        continue
                    hlp['n'] += 1
                    hlp['ok'] += d in [x['id'] for x in V.help_defense(pl, t, h)['helpers'][:2]]
    out = {'pnr': {'n': len(pnr), 'exact_ok': sum(r['truth'] == r['got'] for r in pnr),
                   'family_ok': sum(V.FAMILY[r['truth']] == V.FAMILY.get(r['got']) for r in pnr),
                   'confusion': {f'{a}->{b}': n for (a, b), n in sorted(conf.items())}, 'rows': pnr},
           'transition': {'n': len(tr), 'ok': sum(r['ok'] for r in tr), 'rows': tr},
           'passing': pas, 'help': hlp}
    return out


def main(argv):
    a = run(argv[1])
    p, t = a['pnr'], a['transition']
    for r in p['rows']:
        print(('OK ' if r['truth'] == r['got'] else 'XX ') + f"E2AL-{r['ep']} {r['play']:12s} truth={r['truth']:7s} geometry={r['got']:7s} ({r['source']}) {r['why']}")
    print(f"PnR coverage: exact {p['exact_ok']}/{p['n']}, family {p['family_ok']}/{p['n']}; confusion {p['confusion']}")
    for r in t['rows']:
        print(('OK ' if r['ok'] else 'XX ') + f"E2AL-{r['ep']} {r['play']} {r['mark']} -> {r['got']}")
    print(f"Transition advantage: {t['ok']}/{t['n']}")
    s = a['passing']
    print(f"Passing options: actual pass = rank 1 in {s['top1']}/{s['n']} ({s['top1'] / max(1, s['n']):.0%}), top 2 in {s['top2']}/{s['n']} ({s['top2'] / max(1, s['n']):.0%})")
    h = a['help']
    print(f"Help defense: tagged helper among the 2 closest to the drive line {h['ok']}/{h['n']} ({h['ok'] / max(1, h['n']):.0%})")
    if '--json' in argv:
        json.dump(a, open(argv[argv.index('--json') + 1], 'w'), indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
