#!/usr/bin/env python3
"""E2A Learn V005 - validator for interactive/learn-situations/situations.json and its branch plays.

    python3 tools/learn_situations/sit_validate.py [--no-node] [--report interactive/learn-situations/VALIDATION.json]

Checks (all must pass):
  data      schema e2a.learn.situation/v1 (contract 4), unique ids, 2-4 choices, exactly one 'best', quality in
            best/good/poor, non-empty why/result/label, lessons E2AL-NNN + timestamp + quote, review flag, level L1-L3,
            every m:ss cited in a 'why' is one of the situation's lesson links
  plays     every outcome_play exists in template/tactical/plays/, 5 v 5 roster identical across branches
  diverge   every branch is IDENTICAL to the situation's play up to pause_t (all player positions sampled every
            0.01 s, tolerance 1 mm; same ball holder at pause_t; ball events that end by pause_t - 0.05 identical)
            and the branches really diverge after it (each pair differs by > 0.5 m somewhere after pause_t)
  ball      possession: every pass leaves the current holder and the next event belongs to the receiver; shots and
            layups by the holder; no carry: a held (not dribbled) ball covers <= 1.9 m (legal gather; 2.6 m when it ends in a layup: catch
            on the move + two steps, FIBA Art. 25.2.1), else = travel
  fiba      offensive 3 seconds (FIBA 2024 Art. 26): no attacker in the restricted area > 3.0 s while his team controls
            the ball (reset on a shot); everyone in bounds is checked by test-play
  grounding every lesson quote is found in the master narration (props words) starting exactly at t (+-0.3 s): deep links land on the quote
  react     defenders react after the decision: some defender moves >= 0.5 m within 1.5 s after pause_t
  playbook  the branches of each situation import into one e2a.playbook/v1 (tools/playbook importer): schema VALID,
            compile round trip EXACT
  engine    template/scripts/test-play.mts PASS on every outcome play (speed, acceleration, overlaps, lanes, passes,
            shots, legal screens, claims) - skipped with --no-node
"""
import json
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sitlib import REPO, ppos  # noqa: E402

PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
SIT = os.path.join(REPO, 'interactive', 'learn-situations', 'situations.json')
QUAL = {'best', 'good', 'poor'}


def ev_t(e):
    return (e['from'], e['to']) if e['type'] == 'hold' else (e['t0'], e['t1'])


def check_data(doc):
    errs = []
    if doc.get('schema') != 'e2a.learn.situation/v1':
        errs.append('schema must be e2a.learn.situation/v1')
    ids = set()
    for s in doc.get('situations', []):
        sid = s.get('id')
        if not sid or sid in ids:
            errs.append(f'duplicate / missing id {sid}')
        ids.add(sid)
        for k in ('title', 'level', 'concepts', 'lessons', 'play', 'pause_t', 'prompt', 'choices', 'source'):
            if k not in s or s[k] in (None, '', []):
                errs.append(f'{sid}: missing {k}')
        if s.get('level') not in ('L1', 'L2', 'L3'):
            errs.append(f'{sid}: bad level {s.get("level")}')
        if not str(s.get('review', '')).startswith('REVIEW_REQUIRED'):
            errs.append(f'{sid}: review flag missing')
        for l in s.get('lessons', []):
            if not re.fullmatch(r'E2AL-\d{3}', str(l.get('lesson'))) or not isinstance(l.get('t'), (int, float)) or not l.get('quote'):
                errs.append(f'{sid}: bad lesson link {l}')
        ch = s.get('choices', [])
        if not 2 <= len(ch) <= 4:
            errs.append(f'{sid}: {len(ch)} choices (2-4)')
        if sum(c.get('quality') == 'best' for c in ch) != 1:
            errs.append(f'{sid}: exactly one best choice required')
        cids = [c.get('id') for c in ch]
        if len(set(cids)) != len(cids):
            errs.append(f'{sid}: duplicate choice ids')
        # every m:ss cited in a 'why' must be one of the situation's lesson links (floor of the master time)
        stamps = {f'{int(l["t"] // 60)}:{int(l["t"] % 60):02d}' for l in s.get('lessons', []) if isinstance(l.get('t'), (int, float))}
        for c in ch:
            for m in re.findall(r'\b(\d{1,2}:\d{2})\b', c.get('why', '')):
                if m not in stamps:
                    errs.append(f'{sid}/{c.get("id")}: cites {m}, not one of the lesson links {sorted(stamps)}')
            if c.get('quality') not in QUAL:
                errs.append(f'{sid}/{c.get("id")}: bad quality')
            for k in ('label', 'result', 'why', 'outcome_play'):
                if not c.get(k):
                    errs.append(f'{sid}/{c.get("id")}: missing {k}')
    return errs


def _norm(x):
    return re.sub(r'[^a-z0-9 ]+', '', re.sub(r"[\u2019']", '', x.lower().replace('-', ' '))).split()


def check_grounding(doc, props_dirs=('/tmp/learnreg/props_latest', '/tmp/learnreg/props_cur')):
    """every lesson quote is really in the master narration (props words) starting exactly at t (+-0.3 s): deep links land on the quote"""
    errs, n, skipped = [], 0, 0
    cache = {}
    for s in doc['situations']:
        for l in s['lessons']:
            ep = l['lesson'][-3:]
            if ep not in cache:
                cache[ep] = None
                for d in props_dirs:
                    f = os.path.join(d, ep + '.json')
                    if os.path.exists(f):
                        cache[ep] = json.load(open(f))['episode']['words']
                        break
            W = cache[ep]
            if W is None:
                skipped += 1
                continue
            win = ' '.join(' '.join(_norm(w['text'])) for w in W if l['t'] - 0.3 <= w['start'] <= l['t'] + 60)
            q = ' '.join(_norm(l['quote']))
            n += 1
            if not win.startswith(q):
                errs.append(f'{s["id"]}: quote not found in {l["lesson"]} narration near {l["t"]} s: "{l["quote"]}"')
    return errs, n, skipped


def load_play(pid):
    f = os.path.join(PLAYS, pid + '.json')
    return json.load(open(f)) if os.path.exists(f) else None


def check_diverge(s, plays):
    errs = []
    T = s['pause_t']
    ref = plays[s['play']]
    for c in s['choices']:
        p = plays[c['outcome_play']]
        if sorted(p['tracks']) != sorted(ref['tracks']) or [x['id'] for x in p['players']] != [x['id'] for x in ref['players']]:
            errs.append(f'{s["id"]}/{c["id"]}: roster differs')
            continue
        worst, who = 0.0, ''
        t = 0.0
        while t <= T + 1e-9:
            for k in ref['tracks']:
                d = math.dist(ppos(ref['tracks'][k], t), ppos(p['tracks'][k], t))
                if d > worst:
                    worst, who = d, f'{k}@{t:.2f}'
            t = round(t + 0.01, 4)
        if worst > 1e-3:
            errs.append(f'{s["id"]}/{c["id"]}: not identical before the pause ({worst:.3f} m, {who})')
        a = [e for e in ref['ball'] if ev_t(e)[1] <= T - 0.05]
        b = [e for e in p['ball'] if ev_t(e)[1] <= T - 0.05]
        key = lambda e: (e['type'], e.get('player'), e.get('from'), e.get('to'), e.get('t0'), e.get('t1'))
        if [key(e) for e in a] != [key(e) for e in b]:
            errs.append(f'{s["id"]}/{c["id"]}: ball events before the pause differ')
        ha = holder_at(ref, T)
        hb = holder_at(p, T)
        if ha != hb:
            errs.append(f'{s["id"]}/{c["id"]}: holder at pause {hb} != {ha}')
    ch = s['choices']
    for i in range(len(ch)):
        for j in range(i + 1, len(ch)):
            A, B = plays[ch[i]['outcome_play']], plays[ch[j]['outcome_play']]
            dmax = 0.0
            t = T
            while t <= min(A['duration'], B['duration']):
                dmax = max(dmax, max(math.dist(ppos(A['tracks'][k], t), ppos(B['tracks'][k], t)) for k in A['tracks']))
                t += 0.05
            same_ball = [ (e['type'], e.get('player'), e.get('to')) for e in A['ball']] == [(e['type'], e.get('player'), e.get('to')) for e in B['ball']]
            if dmax < 0.5 and same_ball:
                errs.append(f'{s["id"]}: choices {ch[i]["id"]} and {ch[j]["id"]} do not diverge')
    return errs


def holder_at(p, t):
    h = None
    for e in p['ball']:
        a, b = ev_t(e)
        if e['type'] == 'hold' and a - 1e-9 <= t <= b + 1e-9:
            h = e['player']
    return h


def plen(tr, t0, t1, dt=0.02):
    L, p, t = 0.0, ppos(tr, t0), t0
    while t < t1 - 1e-9:
        t = min(t1, t + dt)
        q = ppos(tr, t)
        L += math.dist(p, q)
        p = q
    return L


def check_ball(p):
    errs = []
    ev = p['ball']
    holder = None
    for i, e in enumerate(ev):
        if e['type'] == 'hold':
            if holder is not None and e['player'] != holder:
                errs.append(f'{p["id"]}: hold by {e["player"]} but the ball is with {holder} ({e["from"]})')
            holder = e['player']
            if not e.get('dribble'):
                L = plen(p['tracks'][e['player']], e['from'], e['to'])
                nx = ev[i + 1] if i + 1 < len(ev) else None
                lim = 2.6 if nx is not None and nx['type'] == 'layup' else 1.9   # catch on the move + two-step gather
                if L > lim:
                    errs.append(f'{p["id"]}: {e["player"]} carries the ball {L:.2f} m without dribbling ({e["from"]}-{e["to"]}): travel')
        elif e['type'] == 'pass':
            if holder is not None and e['from'] != holder:
                errs.append(f'{p["id"]}: pass from {e["from"]} but the holder is {holder}')
            holder = e['to']
            nx = ev[i + 1] if i + 1 < len(ev) else None
            if nx and nx['type'] == 'hold' and nx['player'] != e['to']:
                errs.append(f'{p["id"]}: pass to {e["to"]} caught by {nx["player"]}')
        elif e['type'] in ('shot', 'layup'):
            if holder is not None and e['player'] != holder:
                errs.append(f'{p["id"]}: {e["type"]} by {e["player"]} without the ball')
            holder = None
        elif e['type'] == 'reb':
            holder = e['player']
    return errs


def check_three_seconds(p):
    """FIBA 2024 Art. 26 (offensive 3 s) in the restricted area: |sx| <= 2.45, y <= 5.8 (half court towards rim y=1.575)"""
    errs = []
    full = p.get('court') == 'full'
    off = [x['id'] for x in p['players'] if x['team'] == 'O']
    shots = sorted(e['t0'] for e in p['ball'] if e['type'] in ('shot', 'layup'))
    ctrl_to = shots[0] if shots else p['duration']
    if any(e.get('intercept') for e in p['ball']):
        ctrl_to = min(ctrl_to, min(e['t1'] for e in p['ball'] if e.get('intercept')))
    for o in off:
        tr = p['tracks'][o]
        run, t = 0.0, 0.0
        while t <= ctrl_to:
            x, y = ppos(tr, t)
            inside = abs(x) <= 2.45 and (y <= 5.8 or (full and y >= 28 - 5.8 and False))
            run = run + 0.02 if inside else 0.0
            if run > 3.0:
                errs.append(f'{p["id"]}: {o} in the restricted area > 3 s (to {t:.2f}) - FIBA Art. 26')
                break
            t += 0.02
    return errs


def check_react(s, plays):
    errs = []
    T = s['pause_t']
    for c in s['choices']:
        p = plays[c['outcome_play']]
        moved = max(plen(p['tracks'][x['id']], T, min(p['duration'], T + 1.5)) for x in p['players'] if x['team'] == 'X')
        if moved < 0.5:
            errs.append(f'{s["id"]}/{c["id"]}: no defender reacts after the decision ({moved:.2f} m)')
    return errs


def check_playbook(s):
    """the situation's branches import losslessly into one e2a.playbook/v1 (tools/playbook): schema VALID, round trip EXACT"""
    sys.path.insert(0, os.path.join(REPO, 'tools', 'playbook'))
    from importer import import_plays, load_play as pb_load, roundtrip_diff  # noqa: E402
    from schema import validate_playbook  # noqa: E402
    from compiler import compile_branch  # noqa: E402
    specs = [os.path.join(PLAYS, c['outcome_play'] + '.json') for c in s['choices']]
    pb = import_plays(specs, 'sit-' + s['id'], s['title'])
    errs = [f'{s["id"]}: playbook {e}' for e in validate_playbook(pb)]
    for spec, br in zip(specs, pb['branches']):
        orig, _ = pb_load(spec)
        d = roundtrip_diff(orig, compile_branch(pb, br['id']))
        if d:
            errs.append(f'{s["id"]}: playbook round trip {br["id"]} differs: {d}')
    return errs, pb


def run_node(files):
    tpl = os.path.join(REPO, 'template')
    rep = '/tmp/learn_sit_testplay.json'
    r = subprocess.run(['node', '--experimental-strip-types', 'scripts/test-play.mts', *files, '--report', rep], cwd=tpl,
                       capture_output=True, text=True)
    res = json.load(open(rep))
    fails = [f"{x['play']}: {x['check']} ({x['value']})" for x in res['results'] if not x['ok']]
    return res['passed'], res['failed'], fails


def main(argv):
    doc = json.load(open(SIT))
    report = {'errors': [], 'checks': {}}
    E = report['errors']
    E += check_data(doc)
    n = {'situations': len(doc['situations'])}
    plays = {}
    for s in doc['situations']:
        for pid in [s['play']] + [c['outcome_play'] for c in s['choices']]:
            if pid not in plays:
                d = load_play(pid)
                if d is None:
                    E.append(f'{s["id"]}: missing play {pid}')
                else:
                    plays[pid] = d
    gerr, gn, gskip = check_grounding(doc)
    E += gerr
    n['quotes_checked_in_master_narration'], n['quotes_skipped_no_props'] = gn, gskip
    if not E:
        for s in doc['situations']:
            E += check_diverge(s, plays)
            E += check_react(s, plays)
        nb = 0
        for s in doc['situations']:
            pe, _ = check_playbook(s)
            E += pe
            nb += 1
        n['playbooks_valid_roundtrip_exact'] = nb if not any('playbook' in e for e in E) else 0
        for p in plays.values():
            E += check_ball(p)
            E += check_three_seconds(p)
    n['plays'] = len(plays)
    if '--no-node' not in argv and plays:
        files = [os.path.join(PLAYS, k + '.json') for k in sorted(plays)]
        ok, bad, fails = run_node(files)
        n['test_play_checks_passed'], n['test_play_checks_failed'] = ok, bad
        E += [f'test-play: {f}' for f in fails]
    report['checks'] = n
    report['result'] = 'PASS' if not E else 'FAIL'
    for e in E:
        print('ERROR', e)
    print(json.dumps(n), report['result'])
    if '--report' in argv:
        json.dump(report, open(argv[argv.index('--report') + 1], 'w'), indent=1)
    return 0 if not E else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
