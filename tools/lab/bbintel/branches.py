#!/usr/bin/env python3
"""E2A Innovation Lab S2 / bbintel — DECISION BRANCHES: one base ball-screen play + a defensive coverage choice -> variants.

    python3 -I tools/lab/bbintel/branches.py BASE.playbook.json --coverages drop,switch,blitz --out OUT.playbook.json [--validate DIR]
    python3 -I tools/lab/bbintel/branches.py --text "1 has the ball at the top. 5 sets a ball screen for 1." \
        --coverages drop,switch,blitz --out OUT.playbook.json --validate DIR

How (no rebuild from scratch):
  1. the decision time T = the moment the ball screen is set (screen 'from' of the last ball screen in the base branch);
  2. the shared PREFIX = every movement / ball event of the base that ends by T (exactly what compiler.resolve_branch keeps
     for `inherits` + `diverge_at`); the state at T (positions, ball holder, busy times) is read from the compiled prefix;
  3. per coverage, the text2play Scheduler continues from that state with the coverage model (defence) and the standard
     answer for it (offence):
        drop   -> X(screener) drops, X(handler) goes over          -> handler PULL-UP jumper at the elbow
        switch -> the two defenders switch                          -> roller seals the small, POST ENTRY, finish
        blitz  -> both defenders trap the handler                   -> POCKET pass to the short roll, low man helps, KICK-OUT 3
        hedge  -> big shows and recovers                             -> handler keeps the dribble, hits the ROLL
        ice    -> forced baseline, big drops low                     -> handler BASELINE pull-up
        help   -> weak-side low man tags the roller                  -> KICK-OUT to the weak-side corner
  4. branch 1 is written flat (prefix + continuation); the others `inherits` it at T with their own continuation, so every
     branch shares the same first T seconds (byte-identical prefix after compile) and diverges after.
Each branch is validated by the existing pipeline (board_to_play: schema, compile, structure, human limits, test-play,
run_ball_suite; plus ball_state V2) with --validate.
"""
import argparse
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, 'tools', 'playbook'))

import text2play as t2p  # noqa: E402
from compiler import resolve_branch, _points_view  # noqa: E402

COVERAGE_TEXT = {
    'drop': ('{sx} drops, {tx} goes over the screen', 'Pull-up jumper for {h} at the elbow (the drop concedes it)'),
    'switch': ('{sx} and {tx} switch', '{s} seals the smaller {tx}: post entry and finish'),
    'blitz': ('{sx} and {tx} trap {h}', 'Pocket pass to {s} on the short roll, the low man helps: kick-out to {w}'),
    'hedge': ('{sx} hedges and recovers', '{h} keeps the dribble and hits {s} rolling'),
    'ice': ('{tx} ices, {sx} drops low', '{h} goes baseline: pull-up jumper'),
    'help': ('the low man {lx} tags the roller', 'Kick-out to {w} in the weak-side corner'),
    'help_out': ('the low man {lx} helps on the lane-line drive', 'Kick-out to {w} in the weak-side corner'),
}


class BranchError(ValueError):
    pass


def state_at(pb, bid, T):
    """positions / busy times after the legs that end by T, the ball holder and the ball time of the kept prefix."""
    base = resolve_branch(pb, bid)
    flat = _points_view(base, pb)
    pos, busy = {}, {}
    for p in pb['players']:
        pid = p['id']
        cur, end = list(base['start'][pid]), 0.0
        for m in flat.get(pid, []):
            e = m['t1'] if m.get('kind') == 'hold' else m['points'][-1][0]
            if e > T + 1e-9:
                break
            if m.get('kind') != 'hold':
                cur = [m['points'][-1][1], m['points'][-1][2]]
            end = e
        pos[pid], busy[pid] = cur, end
    kept = [e for e in base['ball'] if (e.get('to') if e['type'] in ('hold', 'dribble') else e['t1']) <= T + 1e-9]
    if not kept:
        holder = base['ball'][0].get('player') or base['ball'][0].get('from')
        ball_t = 0.0
    else:
        last = kept[-1]
        holder = last['to'] if last['type'] in ('pass', 'handoff') else last['player']
        ball_t = last['to'] if last['type'] in ('hold', 'dribble') else last['t1']
        if last['type'] in ('shot', 'layup'):
            raise BranchError('the base play ends with a shot before the decision time')
    return base, pos, busy, holder, ball_t, kept


def find_decision(base):
    scr = [s for s in base.get('screens', []) if s.get('kind') == 'ball']
    if not scr:
        raise BranchError('no ball screen in the base branch: the branch engine needs a ball screen (screens[].kind = "ball")')
    s = scr[-1]
    return s, round(s['from'] - 0.02, 3)


def scheduler_from(base, pos, busy, holder, ball_t, T, screen):
    sch = t2p.Scheduler(pos, holder)
    # pos_at() replays legs from _start: the post-T legs start from the state AT T (bbfix S2: was the play start, so a
    # player standing still after T was seen at his opening spot by every collision check)
    sch._start = {k: list(v) for k, v in pos.items()}
    sch.t = T
    sch.busy = {k: max(v, 0.0) for k, v in busy.items()}
    sch.mv = {k: [] for k in pos}
    sch.ball_t = ball_t
    sch.guards = dict(base.get('guards') or {f'X{i}': f'O{i}' for i in range(1, 6)})
    S = pos[screen['screener']]
    up = pos[screen['user']]
    side = t2p.side_of(S[0] - up[0])
    if not side:
        side = -t2p.side_of(up[0]) or 1
    if abs(up[0]) > 1.5:
        side = -t2p.side_of(up[0])  # side PnR: the handler attacks the middle
    sch.last_screen = {'screener': screen['screener'], 'user': screen['user'], 'kind': 'ball', 'spot': list(S), 'side': side,
                       't': T, 'target': screen.get('target')}
    return sch


def toward_hoop(p, r):
    u = t2p.unit((p[0] - t2p.HOOP[0], p[1] - t2p.HOOP[1]))
    return [t2p.HOOP[0] + u[0] * r, t2p.HOOP[1] + u[1] * r]


def weak_shooter(sch, h, s, side):
    cands = [p for p in t2p.OFF if p not in (h, s)]
    weak = [p for p in cands if t2p.side_of(sch.pos[p][0]) == -side] or cands
    return min(weak, key=lambda p: sch.pos[p][1])


def continuation(sch, cov):
    """-> list of beats (text2play internal actions) for this coverage."""
    ls = sch.last_screen
    h, s, side = ls['user'], ls['screener'], ls['side']
    H = sch.pos[h]
    lat = [H[0] + side * 2.8, H[1]]
    w = weak_shooter(sch, h, s, side)
    lx = next(x for x, o in sch.guards.items() if o == w)
    if cov == 'drop':
        pull = toward_hoop(lat, 5.0)
        return [[{'type': 'use_screen', 'pid': h, 'dir': None, 'xy': pull, 'reject': False, 'phrase': f'{h} uses the screen'},
                 {'type': 'screener_move', 'pid': s, 'kind': 'roll', 'xy': [-side * 0.7 + H[0] * 0.1, 2.8], 'phrase': f'{s} rolls'},
                 {'type': 'coverage', 'who': 'XALL', 'coverage': 'drop', 'phrase': 'drop'}],
                [{'type': 'shot', 'pid': h, 'kind': 'shot', 'pullup': True, 'phrase': f'{h} pulls up'}]], ('pull-up', h)
    if cov == 'switch':
        out = toward_hoop([H[0] + side * 2.4, H[1]], 6.9)
        if abs(H[0]) > 1.5:  # side PnR (bbfix S2): come off the screen past the screener, not back behind him
            out = toward_hoop([sch.pos[s][0] + side * 2.2, H[1]], 6.9)
        seal = [(H[0] + side * 2.4) * 0.3, 2.7]
        return [[{'type': 'use_screen', 'pid': h, 'dir': None, 'xy': out, 'reject': False, 'phrase': f'{h} uses the screen'},
                 {'type': 'screener_move', 'pid': s, 'kind': 'roll', 'xy': seal, 'phrase': f'{s} rolls and seals'},
                 {'type': 'coverage', 'who': 'XALL', 'coverage': 'switch', 'phrase': 'switch'}],
                [{'type': 'pass', 'from': h, 'to': s, 'style': 'bounce', 'phrase': 'post entry'}],
                [{'type': 'shot', 'pid': s, 'kind': 'layup', 'phrase': f'{s} finishes'}]], ('post-finish', s)
    if cov == 'blitz':
        stop = [H[0] + side * 2.6, H[1] - 0.4]
        short = toward_hoop([stop[0] - side * 1.2, stop[1]], 3.9)
        return [[{'type': 'use_screen', 'pid': h, 'dir': None, 'xy': stop, 'reject': False, 'phrase': f'{h} is trapped'},
                 {'type': 'screener_move', 'pid': s, 'kind': 'short_roll', 'xy': short, 'phrase': f'{s} short rolls'},
                 {'type': 'coverage', 'who': 'XALL', 'coverage': 'blitz', 'phrase': 'blitz'}],
                [{'type': 'pass', 'from': h, 'to': s, 'style': 'bounce', 'phrase': 'pocket pass'},
                 {'type': 'coverage', 'who': lx, 'coverage': 'help', 'phrase': f'{lx} helps'}],
                [{'type': 'pass', 'from': s, 'to': w, 'style': 'chest', 'phrase': 'kick-out'}],
                [{'type': 'shot', 'pid': w, 'kind': 'shot', 'phrase': f'{w} shoots'}]], ('kick-out', w)
    if cov == 'hedge':
        out = toward_hoop([H[0] + side * 2.6, H[1]], 6.6)
        return [[{'type': 'use_screen', 'pid': h, 'dir': None, 'xy': out, 'reject': False, 'phrase': f'{h} uses the screen'},
                 {'type': 'screener_move', 'pid': s, 'kind': 'roll', 'xy': [-side * 0.6, 2.7], 'phrase': f'{s} rolls'},
                 {'type': 'coverage', 'who': 'XALL', 'coverage': 'hedge', 'phrase': 'hedge'}],
                [{'type': 'pass', 'from': h, 'to': s, 'style': 'bounce', 'phrase': 'hit the roll'}],
                [{'type': 'shot', 'pid': s, 'kind': 'layup', 'phrase': f'{s} finishes'}]], ('roll', s)
    if cov == 'ice':
        base = [t2p.side_of(H[0]) * 4.6 or side * 4.6, 3.6]
        return [[{'type': 'use_screen', 'pid': h, 'dir': None, 'xy': base, 'reject': True, 'phrase': f'{h} goes baseline'},
                 {'type': 'coverage', 'who': 'XALL', 'coverage': 'ice', 'phrase': 'ice'}],
                [{'type': 'shot', 'pid': h, 'kind': 'shot', 'pullup': True, 'phrase': f'{h} pulls up'}]], ('pull-up', h)
    if cov == 'help':
        down = toward_hoop(lat, 3.0)
        return [[{'type': 'use_screen', 'pid': h, 'dir': None, 'xy': down, 'reject': False, 'phrase': f'{h} drives'},
                 {'type': 'screener_move', 'pid': s, 'kind': 'pop', 'xy': toward_hoop([-side * 3.0, 8.0], 6.9), 'phrase': f'{s} pops'},
                 {'type': 'coverage', 'who': lx, 'coverage': 'help', 'phrase': f'{lx} helps'}],
                [{'type': 'pass', 'from': h, 'to': w, 'style': 'chest', 'phrase': 'kick-out'}],
                [{'type': 'shot', 'pid': w, 'kind': 'shot', 'phrase': f'{w} shoots'}]], ('kick-out', w)
    if cov == 'help_out':
        # ownerfix S2 w4: 'help' re-authored without the 3-seconds violation of lab-s2-pnr-low-man-help (O1 5.26 s in the
        # restricted area, bb_checks THREE_SECONDS): the driver attacks DOWN THE LANE LINE and stops just outside the
        # restricted area (|x| = 2.95 m, lane half-width 2.45 m), draws the low man and kicks it out (FIBA Art. 26).
        sd = t2p.side_of(lat[0]) or side
        down = [sd * 2.95, 4.4]
        return [[{'type': 'use_screen', 'pid': h, 'dir': None, 'xy': down, 'reject': False, 'phrase': f'{h} drives the lane line'},
                 {'type': 'screener_move', 'pid': s, 'kind': 'pop', 'xy': toward_hoop([-side * 3.0, 8.0], 6.9), 'phrase': f'{s} pops'},
                 {'type': 'coverage', 'who': lx, 'coverage': 'help', 'phrase': f'{lx} helps'}],
                [{'type': 'pass', 'from': h, 'to': w, 'style': 'chest', 'phrase': 'kick-out'}],
                [{'type': 'shot', 'pid': w, 'kind': 'shot', 'phrase': f'{w} shoots'}]], ('kick-out', w)
    raise BranchError(f'unknown coverage {cov} (drop, switch, blitz, hedge, ice, help, help_out)')


def derive(pb, coverages, base_id=None, avoid_offense='auto', avoid_defense='auto'):
    """-> (new board with one branch per coverage, info).
    avoid_defense (ownerfix S2 w4, def_avoid.py): defender legs after T re-planned on the ENGINE path (chase behind / around
    the handler and screener, wait) — 'auto' only when a defender pair comes closer than def_avoid.TRIGGER (wave-1/2 boards
    byte-identical), True always, False never."""
    pb = copy.deepcopy(pb)
    base_id = base_id or pb.get('default_branch') or pb['branches'][0]['id']
    flat = resolve_branch(pb, base_id)
    screen, T = find_decision(flat)
    base, pos, busy, holder, ball_t, kept = state_at(pb, base_id, T)
    # the prefix of the base: legs/ball/screens/phases that end by T (written once, in the first branch)
    pview = _points_view(base, pb)
    prefix_mv = {}
    for p in pb['players']:
        keep = []
        for m in pview.get(p['id'], []):
            e = m['t1'] if m.get('kind') == 'hold' else m['points'][-1][0]
            if e <= T + 1e-9:
                keep.append(m)
        prefix_mv[p['id']] = keep
    prefix_phases = [ph for ph in base.get('phases', []) if ph['to'] <= T + 1e-6]
    parser = t2p.Parser('1 has the ball')  # spot helper only (internal actions carry coordinates)
    parser.cur_holder = holder
    out_br, info = [], {'decision_t': T, 'screen': screen, 'branches': {}, 'warnings': []}
    first = None
    for k, cov in enumerate(coverages):
        def run_cov(avoid):
            sch = scheduler_from(base, pos, busy, holder, ball_t, T, screen)
            sch.avoid_offense = avoid
            if not avoid:
                sch._start = {kk: list(v) for kk, v in base['start'].items()}  # wave-1 byte-identical (legacy _start)
            sch.write_ball_until(T, 'hold')  # the shared prefix owns the ball timeline up to T exactly
            n_pre = len(sch.ball)
            sch.merge_barrier = T
            beats, answer = continuation(sch, cov)
            parser.cur_holder = holder
            for bt in beats:
                sch.run_beat(bt, parser, t2p.describe_beat(bt))
            sch._start = {kk: list(v) for kk, v in pos.items()}  # measure with the true state at T
            return sch, n_pre, answer
        # bbfix S2: wave-1 scheduler first; attackers wait / bend only if the model shows two bodies < SEP_OK
        sch, n_pre, answer = run_cov(avoid_offense is True)
        if avoid_offense == 'auto' and sch.min_sep(T)[0] < t2p.SEP_OK:
            alt = run_cov(True)
            if alt[0].min_sep(T)[0] > sch.min_sep(T)[0]:
                sch, n_pre, answer = alt
                info['warnings'].append(f'{cov}: attacker collision avoidance used')
        ls = sch.last_screen
        h, s = ls['user'], ls['screener']
        tx = screen.get('target')
        sx = next((x for x, o in (base.get('guards') or {}).items() if o == s), '?')
        w = answer[1]
        lx = next((x for x, o in (base.get('guards') or {}).items() if o == weak_shooter(sch, h, s, ls['side'])), '?')
        cue, ans = COVERAGE_TEXT[cov]
        fmt = dict(sx=sx, tx=tx, h=h, s=s, w=w, lx=lx)
        bid = cov.upper()
        dur = round(max(sch.t, sch.ball_t + 0.3), 3)
        b = {'id': bid, 'label': f'{cov}: {cue.format(**fmt)} -> {answer[0]}',
             'read': {'by': 'defense', 'cue': cue.format(**fmt), 'answer': ans.format(**fmt)}, 'duration': dur,
             'roles': base.get('roles', {}), 'guards': base.get('guards', {}),
             'movements': {p['id']: t2p.snap_contiguous(copy.deepcopy(sch.mv.get(p['id'], []))) for p in pb['players']},
             'ball': copy.deepcopy(sch.ball), 'screens': [],
             'coverages': [c for c in sch.coverages if c.get('defender')],
             'phases': [{'id': f'{bid.lower()}{i + 1}', 'name': ph['name'], 'from': round(max(ph['from'], T), 3), 'to': round(min(ph['to'], dur), 3)}
                        for i, ph in enumerate(sch.phases) if min(ph['to'], dur) - max(ph['from'], T) > 0.05],
             'marks': {'decision': T, **{kk: v for kk, v in sch.marks.items() if v >= T - 1e-6}, 'end': dur},
             'claims': [], 'camera': base.get('camera', [{'t': 0, 'preset': 'overview'}]), 'engine': base.get('engine', {'squareUp': True})}
        b['cues'] = {x: [{'type': 'stance', 'from': T, 'to': dur, 'face': o}] for x, o in (base.get('guards') or {}).items()}
        if first is None:
            # flat: prefix + continuation
            b['start'] = copy.deepcopy(base['start'])
            b['movements'] = {p: prefix_mv[p] + b['movements'][p] for p in prefix_mv}
            b['ball'] = copy.deepcopy(kept) + b['ball']
            b['screens'] = [sc for sc in base.get('screens', []) if sc['to'] <= T + 0.6 + 1e-6]
            b['phases'] = copy.deepcopy(prefix_phases) + b['phases']
            b['marks'] = {**{kk: v for kk, v in base.get('marks', {}).items() if v <= T + 1e-6}, **b['marks']}
            b['cues'] = {x: [{'type': 'stance', 'from': 0, 'to': dur, 'face': o}] for x, o in (base.get('guards') or {}).items()}
            first = bid
        else:
            b['inherits'] = first
            b['diverge_at'] = T
            own = sch.ball[n_pre:]
            if n_pre and own and own[0]['type'] == sch.ball[n_pre - 1]['type'] and own[0].get('from') == sch.ball[n_pre - 1].get('to'):
                pass
            b['ball'] = copy.deepcopy(own)
        if 'start' not in b and first != bid:
            pass
        out_br.append(b)
        info['branches'][bid] = {'coverage': cov, 'answer': answer[0], 'finisher': answer[1], 'duration': dur,
                                 'avoid_log': list(getattr(sch, 'avoid_log', [])), 'avoid_offense': sch.avoid_offense,
                                 'model_min_sep': [round(v, 3) if isinstance(v, float) else v for v in sch.min_sep(T)]}
    # screens are inherited by the derived branches through the first one (window ends <= T + 0.6)
    for b in out_br[1:]:
        b['screens'] = []
    pb['branches'] = out_br
    pb['default_branch'] = first
    pb['name'] = (pb.get('name') or 'PnR') + ' — coverage branches'
    pb.setdefault('review_notes', []).append(f'branches.py: shared prefix to the ball screen at {T} s, one branch per coverage: '
                                             + ', '.join(coverages))
    pb.setdefault('source', {})['branches'] = {'decision_t': T, 'coverages': list(coverages)}
    if avoid_defense:
        import def_avoid as da  # noqa: E402  (same folder)
        pb, dinfo = da.avoid_defense(pb, avoid_defense, locks={b['id']: T for b in pb['branches']})
        info['def_avoid'] = dinfo
        if dinfo['used']:
            info['warnings'].append('defender path avoidance used (engine path): ' + ', '.join(
                f"{k} {v[0]:.2f}->{dinfo['after'][k][0]:.2f} m" for k, v in dinfo['before'].items() if dinfo['after'][k] != v))
    return pb, info


def validate(pb, out_dir):
    """board_to_play (schema, compile, structure, human limits, test-play, run_ball_suite) + ball_state V2 per branch."""
    sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'playbook'))
    sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'ball'))
    import board_to_play as b2p  # noqa: E402
    import ball_state as bs  # noqa: E402
    rep = b2p.convert(pb, out_dir, run_engine=True, install=False, view_match=True)
    res = {'schema_errors': rep['schema_errors'], 'branches': {}}
    for r in rep['branches']:
        row = {'id': r.get('id'), 'path': r.get('path'), 'board_to_play_ok': r['ok'],
               'test_play': (r.get('test_play') or {}).get('summary'), 'ball_suite': (r.get('ball_suite') or {}).get('row'),
               'human_fail': r.get('human_fail'), 'structure_errors': r.get('structure_errors'), 'compile_error': r.get('compile_error')}
        if r.get('path') and not r.get('compile_error'):
            dump_path = os.path.join(out_dir, r['id'] + '.dump60.json')
            dump = b2p.dump_frames(r['path'], dump_path)
            bsr = bs.run(json.load(open(r['path'])), dump, None)
            row['ball_state_v2'] = {'fail': bsr['fail'], 'warn': bsr['warn'],
                                    'errors': [f"{e['level']} {e['code']} {e['who']} {e['t']}: {e['info'][:100]}" for e in bsr['errors'] if e['level'] == 'FAIL']}
            row['dump'] = dump_path
        row['ok'] = bool(r['ok'] and not row.get('ball_state_v2', {}).get('fail'))
        res['branches'][r['branch']] = row
    res['ok'] = not rep['schema_errors'] and all(v['ok'] for v in res['branches'].values())
    return res


def prefix_identical(dumps, T, tol=1e-6):
    """True if every branch's sampled frames are identical up to T (shared prefix proof)."""
    fr = [json.load(open(d))['frames'] for d in dumps]
    worst = 0.0
    for frames in zip(*fr):
        if frames[0]['t'] > T - 1e-6:
            break
        for f in frames[1:]:
            for pid, v in frames[0]['P'].items():
                worst = max(worst, abs(v[0] - f['P'][pid][0]), abs(v[1] - f['P'][pid][1]))
    return worst <= 1e-3, worst


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('base', nargs='?', help='base board (e2a.playbook/v1) with a ball screen')
    ap.add_argument('--text', help='or: build the base from a description (text2play)')
    ap.add_argument('--id', default=None)
    ap.add_argument('--coverages', default='drop,switch,blitz')
    ap.add_argument('--out', required=True)
    ap.add_argument('--validate', metavar='DIR', help='compile + validate every branch into DIR')
    a = ap.parse_args(argv)
    if a.text:
        pb = t2p.text_to_board(a.text, a.id or 'lab-s2-branches-base')
    elif a.base:
        pb = json.load(open(a.base))
    else:
        ap.error('give a base board or --text')
    try:
        new, info = derive(pb, [c.strip() for c in a.coverages.split(',') if c.strip()])
    except (BranchError, t2p.T2PError) as e:
        print('BRANCHES ERROR:', e, file=sys.stderr)
        return 2
    if a.id:
        new['id'] = a.id
    json.dump(new, open(a.out, 'w'), indent=1)
    print(f"wrote {a.out}: decision at {info['decision_t']} s; " + ', '.join(f"{k}: {v['answer']} by {v['finisher']} ({v['duration']} s)"
                                                                       for k, v in info['branches'].items()))
    if a.validate:
        os.makedirs(a.validate, exist_ok=True)
        res = validate(new, a.validate)
        dumps = [v['dump'] for v in res['branches'].values() if v.get('dump')]
        same, worst = prefix_identical(dumps, info['decision_t']) if len(dumps) > 1 else (True, 0.0)
        res['prefix_identical'] = {'ok': same, 'max_diff_m': round(worst, 6), 'until_t': info['decision_t']}
        json.dump(res, open(os.path.join(a.validate, 'branches_validation.json'), 'w'), indent=1)
        for bid, v in res['branches'].items():
            print(f"  {bid:7s} {'PASS' if v['ok'] else 'FAIL'}  {v['id']}  test-play: {v['test_play']}  ball_state V2 fail={v.get('ball_state_v2', {}).get('fail')}")
            for e in (v.get('ball_state_v2') or {}).get('errors', [])[:5]:
                print('           ', e)
            if not v['board_to_play_ok']:
                print('           board_to_play:', v['structure_errors'], v['human_fail'], v['compile_error'], v['ball_suite'])
        print(f"  shared prefix identical up to {info['decision_t']} s: {same} (max diff {worst:.6f} m)")
        return 0 if res['ok'] and same else 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
