#!/usr/bin/env python3
"""E2A Innovation Lab S2 / bbintel — author the MISSING situations as new canonical plays (ids lab-s2-*), validated.

    python3 -I tools/lab/bbintel/author_situations.py --work /tmp/lab/bbintel/sit [--install] [--only zoom,flare]

Each new situation is written as a text2play description (or a branches.py coverage variant of one base PnR), compiled by
the existing board_to_play adapter (schema, compile, structure, human limits, test-play, run_ball_suite), then checked with
ball_state V2, qc2 (motion, --no-skeleton) and lint_play. Only plays that pass EVERY gate are installed (--install) under
template/tactical/plays/<lab-s2-id>.json (never overwrites). Results -> <work>/author_report.json (read by situations.json).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'playbook'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'ball'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'playbook'))
import text2play as t2p  # noqa: E402
import branches as br  # noqa: E402

PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')

TEXT_SITUATIONS = {
    'lab-s2-zoom': ('zoom', '1 has the ball at the right slot. 2 is in the right corner. 4 is at the right block. '
                    '4 sets a down screen for 2. 2 uses the screen to the right wing. 1 hands off to 2. 2 drives to the rim. 2 lays it up.'),
    'lab-s2-shallow-cut': ('shallow', '1 has the ball at the top. 2 is at the right wing. 3 is at the left wing. 4 is in the right corner. '
                           '5 is in the left corner. 2 cuts to the left slot. 1 dribbles to the right wing. 1 passes to 2. 2 shoots a three.'),
    'lab-s2-flare': ('flare', '1 has the ball at the left slot. 2 is at the right slot. 4 is at the right elbow. 3 is in the left corner. '
                     '5 is at the left block. 4 sets a flare screen for 2. 2 uses the screen to the right wing. 1 passes to 2. 2 shoots a three.'),
    'lab-s2-split': ('split', '1 has the ball at the right wing. 5 is at the right block. 2 is at the top. 3 is at the left wing. 4 is in the left corner. '
                     '1 passes to 5. 1 sets a screen for 2. 2 uses the screen to the right wing. 5 passes to 2. 2 shoots a three.'),
    'lab-s2-nail-help': ('nail', '1 has the ball at the right wing. 2 is at the top. 3 is at the left wing. 4 is in the left corner. 5 is in the right corner. '
                         '1 drives to the right elbow while X2 helps. 1 passes to 2. 2 shoots a three.'),
    'lab-s2-backdoor-text': ('backdoor', '1 has the ball at the top. 2 is at the right wing. 3 is at the left wing. 2 backdoor cuts. '
                             '1 passes to 2. 2 lays it up.'),
    # bbfix S2: the owner's own sentence (wing PnR after a pass + weak-side cut, auto options drop / switch -> 2 plays)
    'lab-s2-wing-pnr': ('wing-pnr', 'The player 3 has the ball up top, passes to player 2, cuts to the weak side, player 4 sets a screen '
                                    'and then two possible offensive options appear'),
}
OWNER_EXAMPLE = TEXT_SITUATIONS['lab-s2-wing-pnr'][1]
PNR_BASE = '1 has the ball at the top. 5 sets a ball screen for 1.'
PNR_COVERAGES = {'lab-s2-pnr-drop': 'drop', 'lab-s2-pnr-switch': 'switch', 'lab-s2-pnr-blitz': 'blitz',
                 'lab-s2-pnr-hedge': 'hedge', 'lab-s2-pnr-low-man-help': 'help', 'lab-s2-pnr-ice': 'ice',
                 # ownerfix S2 w4: low man re-authored without the 3-seconds violation (bb_checks THREE_SECONDS O1 5.26 s in
                 # lab-s2-pnr-low-man-help, kept as is: plays are never overwritten)
                 'lab-s2-pnr-low-man-help-out': 'help_out'}


def run(cmd, cwd=REPO, timeout=300):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr)[-1500:]


def gates(play_path, work):
    """extra gates on one compiled play: ball_state V2, qc2 motion, lint_play (board_to_play ran test-play + suite)."""
    import board_to_play as b2p
    import ball_state as bs
    pid = json.load(open(play_path))['id']
    dump = os.path.join(work, pid + '.dump60.json')
    d = b2p.dump_frames(play_path, dump)
    bsr = bs.run(json.load(open(play_path)), d, None)
    rc_q, out_q = run([sys.executable, '-I', 'tools/lab/qc/qc2.py', '--play', play_path, '--dump', dump, '--no-skeleton',
                       '--out', os.path.join(work, 'qc2_' + pid)])
    rc_l, out_l = run([sys.executable, '-I', 'tools/lab/motion/lint_play.py', play_path, '-q'])
    return {'ball_state_v2': {'fail': bsr['fail'], 'warn': bsr['warn']}, 'qc2_rc': rc_q, 'qc2_tail': out_q[-300:],
            'lint_rc': rc_l, 'lint_tail': out_l[-300:],
            'ok': (not bsr['fail']) and rc_q == 0 and rc_l == 0}


def convert_one(pb, work):
    import board_to_play as b2p
    rep = b2p.convert(pb, work, run_engine=True, install=False, view_match=True)
    return rep


def install_as(src, new_id, install):
    P = json.load(open(src))
    P['id'] = new_id
    dst_tmp = os.path.join(os.path.dirname(src), new_id + '.json')
    json.dump(P, open(dst_tmp, 'w'), indent=1)
    dst = os.path.join(PLAYS, new_id + '.json')
    if install:
        if os.path.exists(dst):
            print(f'  {new_id}: already installed, NOT overwritten ({os.path.relpath(dst, REPO)})')
            return dst_tmp, None
        shutil.copy(dst_tmp, dst)
    return dst_tmp, dst


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--work', required=True)
    ap.add_argument('--install', action='store_true')
    ap.add_argument('--only')
    a = ap.parse_args(argv)
    os.makedirs(a.work, exist_ok=True)
    only = set(a.only.split(',')) if a.only else None
    report = {}
    # text situations
    for new_id, (concept, text) in TEXT_SITUATIONS.items():
        if only and concept not in only and new_id not in only:
            continue
        w = os.path.join(a.work, new_id)
        os.makedirs(w, exist_ok=True)
        row = {'concept': concept, 'text': text, 'source': 'text2play'}
        try:
            pb = t2p.text_to_board(text, new_id, concept)
        except t2p.T2PError as e:
            row.update(ok=False, error=str(e))
            report[new_id] = row
            print(f'{new_id:28s} PARSE ERROR {e}')
            continue
        json.dump(pb, open(os.path.join(w, new_id + '.playbook.json'), 'w'), indent=1)
        if pb['source'].get('collision'):
            row['collision'] = pb['source']['collision']
        rep = convert_one(pb, w)
        multi = len(rep['branches']) > 1
        for r in (rep['branches'] or [{}]):
            bid = new_id + ('-' + str(r.get('branch', '')).lower() if multi else '')
            row_b = dict(row) if multi else row
            row_b['board_to_play'] = {'ok': r.get('ok'), 'test_play': (r.get('test_play') or {}).get('summary'),
                                      'ball_suite': (r.get('ball_suite') or {}).get('row'), 'schema': rep['schema_errors'][:3],
                                      'structure': r.get('structure_errors'), 'human_fail': r.get('human_fail')}
            if r.get('ok'):
                tmp, dst = install_as(r['path'], bid, False)
                g = gates(tmp, w)
                row_b['gates'] = g
                row_b['ok'] = g['ok']
                if row_b['ok'] and a.install:
                    _, done = install_as(r['path'], bid, True)
                    row_b['installed'] = os.path.relpath(done, REPO) if done else 'exists (not overwritten)'
            else:
                row_b['ok'] = False
            report[bid] = row_b
            print(f"{bid:28s} {'PASS' if row_b['ok'] else 'FAIL'}  {row_b['board_to_play']['test_play']}  {row_b['board_to_play']['ball_suite']}  "
                  f"{('qc2 rc ' + str(row_b['gates']['qc2_rc']) + ' lint rc ' + str(row_b['gates']['lint_rc']) + ' bsV2 ' + str(row_b['gates']['ball_state_v2']['fail'])) if row_b.get('gates') else ''}")
    # PnR coverage family from one base (branch engine)
    covs = [(k, v) for k, v in PNR_COVERAGES.items() if not only or v in only or k in only or 'pnr' in only]
    if covs:
        w = os.path.join(a.work, 'pnr-family')
        os.makedirs(w, exist_ok=True)
        base = t2p.text_to_board(PNR_BASE, 'lab-s2-pnr-base')
        fam, info = br.derive(base, [v for _, v in covs])
        fam['id'] = 'lab-s2-pnr'
        json.dump(fam, open(os.path.join(w, 'lab-s2-pnr.playbook.json'), 'w'), indent=1)
        rep = convert_one(fam, w)
        for (new_id, cov), r in zip(covs, rep['branches']):
            row = {'concept': 'pnr-' + cov, 'text': PNR_BASE + f' (+ branches.py coverage {cov})', 'source': 'branches.py',
                   'board_to_play': {'ok': r.get('ok'), 'test_play': (r.get('test_play') or {}).get('summary'),
                                     'ball_suite': (r.get('ball_suite') or {}).get('row'), 'structure': r.get('structure_errors'),
                                     'human_fail': r.get('human_fail')}}
            if r.get('ok'):
                tmp, dst = install_as(r['path'], new_id, False)
                g = gates(tmp, w)
                row['gates'] = g
                row['ok'] = g['ok']
                if row['ok'] and a.install:
                    _, done = install_as(r['path'], new_id, True)
                    row['installed'] = os.path.relpath(done, REPO) if done else 'exists (not overwritten)'
            else:
                row['ok'] = False
            report[new_id] = row
            print(f"{new_id:28s} {'PASS' if row['ok'] else 'FAIL'}  {row['board_to_play']['test_play']}  {row['board_to_play']['ball_suite']}  "
                  f"{('qc2 rc ' + str(row['gates']['qc2_rc']) + ' lint rc ' + str(row['gates']['lint_rc']) + ' bsV2 ' + str(row['gates']['ball_state_v2']['fail'])) if row.get('gates') else ''}")
    json.dump(report, open(os.path.join(a.work, 'author_report.json'), 'w'), indent=1)
    print('report:', os.path.join(a.work, 'author_report.json'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
