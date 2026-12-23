#!/usr/bin/env python3
"""E2A Innovation Lab S2 / learnlab 7.3: Interactive Playbook PLAYER -> one offline HTML file.

Plays canonical plays from their ENGINE DUMP (template/scripts/dump-play-frames.mts, 15 Hz, never hand-copied coordinates):
play/pause, speed, scrub, arrows / graphics / trails toggles, select players, compare branches SEQUENTIALLY (the fork is
computed: first frame where the branches' tracks differ > 0.15 m), explanations per moment (the play's marks + its
validated narration claims), loop a moment, and the learnlab quiz items (7.1) that sit on that play.
Only plays that PASS the engine validator (scripts/test-play.mts) are embedded; a failing play is refused and listed.

  python3 -I interactive/learnlab-player/build.py        # -> interactive/learnlab-player/dist/e2a-playbook-player.html
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
TEMPLATE = os.path.join(REPO, 'template')
PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')
ITEMS = os.path.join(REPO, 'tools', 'lab', 'learnlab', 'items.json')
HZ = 15
GROUPS = [
    ('Double drag: pop or roll', ['ddrag-a-pop', 'ddrag-b-roll'], None),
    ('Spain pick and roll: three reads', ['e2al3-r1', 'e2al3-r2', 'e2al3-r3'], 'E2AL-003'),
    ('Horns roll + pop', ['horns-rp-a-help', 'horns-rp-b-stay'], None),
    ('Gortat screen: seal or kick', ['gortat-a-seal', 'gortat-b-kick'], None),
    ('Hammer screen', ['hammer-a-skip', 'hammer-b-rim'], None),
    ('Short roll vs the blitz', ['e2al34-r1', 'e2al34-r3'], 'E2AL-034'),
]
FORK_M = 0.15
# learn5 (S2 wave 5): new lab plays. view 'branch' = same start, choose the coverage, see the outcome; 'wrongright' = the
# Last Man pair with a wrong/right toggle (identical until the fork); 'single' = one play. The -v33c copies are used
# (tracks + ball identical to the originals, checked in the tests; they are the clean v33-compiled set).
GROUPS_S2 = [
    {'name': 'PnR coverage branches: choose the coverage', 'view': 'branch', 'choose': 'Which coverage?', 'focus': ['X1', 'X5'],
     'pids': ['lab-s2-pnr-drop-v33c', 'lab-s2-pnr-switch-v33c', 'lab-s2-pnr-blitz-v33c', 'lab-s2-pnr-hedge-v33c', 'lab-s2-pnr-ice-v33c',
              'lab-s2-pnr-low-man-help-out']},
    {'name': 'Owner sentence: wing PnR, drop or switch', 'view': 'branch', 'choose': 'Which coverage?', 'focus': ['X2', 'X4'],
     'pids': ['lab-s2-wing-pnr-drop-tb-v33c', 'lab-s2-wing-pnr-switch-v33c']},
    {'name': 'Board: PnR switch or drop', 'view': 'branch', 'choose': 'Which coverage?', 'focus': ['X1', 'X5'],
     'pids': ['lab-board-pnr-switch-or-drop-a', 'lab-board-pnr-switch-or-drop-b']},
    {'name': 'Last Man: wrong vs right (split defender X3)', 'view': 'wrongright', 'focus': ['X3'],
     'pids': ['lab-lm-wrong-v4', 'lab-lm-right-v4']},
    {'name': 'Flare screen (from text)', 'view': 'single', 'pids': ['lab-s2-flare-v33c']},
    {'name': 'Split action (from text)', 'view': 'single', 'pids': ['lab-s2-split-v33c']},
    {'name': 'Backdoor cut (from text)', 'view': 'single', 'pids': ['lab-s2-backdoor-text-v33c']},
    {'name': 'Zoom action (from text)', 'view': 'single', 'pids': ['lab-s2-zoom-tb-v33c']},
    {'name': 'Shallow cut (from text)', 'view': 'single', 'pids': ['lab-s2-shallow-cut-v33c']},
    {'name': 'Nail help (from text)', 'view': 'single', 'pids': ['lab-s2-nail-help-v33c']},
]
BRANCH_NAMES = {'DROP': 'Drop', 'SWITCH': 'Switch', 'BLITZ': 'Blitz', 'HEDGE': 'Hedge', 'ICE': 'Ice', 'HELP_OUT': 'Low man helps'}


def branch_meta(play, pid):
    """branch label + outcome text from the play file (title + ball script), never typed per play"""
    title = play['title']
    seg = title.split(' — ')[-1]
    detail, _, result = seg.partition('->') if '->' in seg else seg.partition('→')
    br = ((play.get('playbook') or {}).get('branch') or '').upper()
    if pid.startswith('lab-lm-'):
        label = 'Wrong' if title.lower().startswith('too early') else 'Right'
    elif br in BRANCH_NAMES:
        label = BRANCH_NAMES[br]
    else:
        m = re.search(r'\bX\d (switches|drops)', title)
        label = {'switches': 'Switch', 'drops': 'Drop'}.get(m.group(1)) if m else br.title()
    chain = []
    for b in play['ball']:
        if b['type'] == 'pass':
            chain.append(f"{b['from']} passes to {b['to']}")
        elif b['type'] in ('shot', 'layup', 'dunk', 'floater'):
            chain.append(f"{b['player']} " + {'shot': 'shoots', 'layup': 'finishes with a layup', 'dunk': 'dunks',
                                                  'floater': 'shoots a floater'}[b['type']])
    says = [c['says'] for c in play.get('claims', []) if c.get('says')]
    outcome = (result.strip().capitalize() + '. ' if result.strip() else '') + (says[0].capitalize() + '. ' if says else '') + \
        ', '.join(chain) + '.'
    return {'branch_label': label, 'branch_detail': re.sub(r'^\w+:\s*', '', detail.strip()), 'outcome': outcome.strip()}


def r2(x):
    return round(x, 2)


def validate(pid):
    with tempfile.TemporaryDirectory() as td:
        rep = os.path.join(td, 'r.json')
        subprocess.run(['node', '--experimental-strip-types', 'scripts/test-play.mts', f'tactical/plays/{pid}.json', '--report', rep],
                       cwd=TEMPLATE, capture_output=True)
        d = json.load(open(rep)) if os.path.exists(rep) else {'passed': 0, 'failed': 1}
    return {'passed': d['passed'], 'failed': d['failed'], 'ok': d['failed'] == 0 and d['passed'] > 0}


def dump(pid):
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, 'd.json')
        subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', f'tactical/plays/{pid}.json', out, str(HZ)],
                       cwd=TEMPLATE, check=True, capture_output=True)
        return json.load(open(out))['frames']


def humanize(mark):
    s = re.sub(r'([a-z])([A-Z])', r'\1 \2', mark).replace('_', ' ')
    s = re.sub(r'\bp ', 'pass ', s + ' ').strip()
    s = re.sub(r'\b c$', ' catch', s)
    return s[:1].upper() + s[1:]


def play_record(pid, items):
    play = json.load(open(os.path.join(PLAYS, f'{pid}.json')))
    frames = dump(pid)
    fr = [{'t': r2(f['t']), 'P': {k: [r2(v[0]), r2(v[1]), r2(v[4])] for k, v in f['P'].items()},
           'B': [r2(x) for x in f['B']], 'h': f.get('h'), 'fl': f.get('fl')} for f in frames]
    claims = {}
    for c in play.get('claims', []):
        if c.get('at') and c.get('says'):
            claims.setdefault(c['at'], []).append(c['says'])
    moments = []
    for k, t in sorted(play['marks'].items(), key=lambda kv: float(kv[1])):
        if k in ('start', 'end'):
            continue
        moments.append({'mark': k, 't': r2(float(t)), 'label': humanize(k), 'says': claims.get(k, [])})
    ball = []
    for b in play['ball']:
        if b['type'] == 'pass':
            ball.append({'type': 'pass', 'from': b['from'], 'to': b['to'], 't0': b['t0'], 't1': b['t1']})
        elif b['type'] in ('shot', 'layup', 'dunk', 'floater'):
            ball.append({'type': b['type'], 'player': b['player'], 't0': b['t0'], 't1': b.get('t1', b['t0'] + 0.8)})
    screens = [{'player': pl, 'from': a['from'], 'to': a['to']} for pl, acts in (play.get('actions') or {}).items()
               for a in acts if a.get('type') == 'screen']
    qitems = [{'id': i['id'], 'kind': i['kind'], 'level': i['level'], 't': i['situation']['t'], 'prompt': i['prompt'],
               'options': [{'id': o['id'], 'label': o['label'], 'correct': o['correct'], 'feedback': o['feedback']} for o in i['options']],
               'justification': i['justification'], 'status': i['status'], 'flags': i['flags']}
              for i in items if i['situation']['play'] == pid and i['kind'] != 'coach_eye']
    return {'id': pid, 'title': play['title'], 'duration': play['duration'], 'concept': play.get('concept'),
            'players': [{'id': p['id'], 'team': p['team'], 'role': p.get('role', ''), 'guards': p.get('guards')} for p in play['players']],
            'ball': ball, 'screens': screens, 'moments': moments, 'notes': play.get('notes', []), 'frames': fr,
            'items': qitems, 'sha256': hashlib.sha256(open(os.path.join(PLAYS, f'{pid}.json'), 'rb').read()).hexdigest()}


def fork_time(a, b):
    n = min(len(a['frames']), len(b['frames']))
    for i in range(n):
        fa, fb = a['frames'][i]['P'], b['frames'][i]['P']
        if any(((fa[k][0] - fb[k][0]) ** 2 + (fa[k][1] - fb[k][1]) ** 2) ** 0.5 > FORK_M for k in fa if k in fb):
            return a['frames'][i]['t']
    return a['frames'][n - 1]['t']


def build_data():
    items = json.load(open(ITEMS))['items'] if os.path.exists(ITEMS) else []
    groups, refused = [], []
    for name, pids, e2al in GROUPS:
        recs = []
        for pid in pids:
            v = validate(pid)
            if not v['ok']:
                refused.append({'play': pid, 'validator': v}); continue
            r = play_record(pid, items); r['validator'] = v; recs.append(r)
        if not recs:
            continue
        forks = [0.0] + [fork_time(recs[0], r) for r in recs[1:]]
        groups.append({'name': name, 'e2al': e2al, 'plays': recs, 'fork': min(forks[1:]) if len(forks) > 1 else 0.0})
    for g in GROUPS_S2:
        recs = []
        for pid in g['pids']:
            v = validate(pid)
            if not v['ok']:
                refused.append({'play': pid, 'validator': v}); continue
            r = play_record(pid, items); r['validator'] = v
            r.update(branch_meta(json.load(open(os.path.join(PLAYS, f'{pid}.json'))), pid))
            if g['view'] == 'wrongright':
                r['wr'] = r['branch_label'].lower()
            recs.append(r)
        if not recs:
            continue
        forks = [fork_time(recs[0], r) for r in recs[1:]]
        measured = min(forks) if forks else 0.0
        # an authored FORK mark shared by every branch (Last Man pair: 2.429 s) is the fork; the measured divergence
        # (first frame > FORK_M apart) is kept as a check and must not come before it
        marks = {json.load(open(os.path.join(PLAYS, f"{r['id']}.json"))).get('marks', {}).get('FORK') for r in recs}
        fork = float(marks.pop()) if len(marks) == 1 and None not in marks and len(recs) > 1 else measured
        groups.append({'name': g['name'], 'e2al': None, 'plays': recs, 'fork': fork, 'fork_measured': measured, 'view': g['view'],
                       'choose': g.get('choose'), 'focus': g.get('focus', []), 'source': 'lab S2 boards (REVIEW_REQUIRED coach)'})
    return {'schema': 'e2a.lab.learnlab.player/v1', 'hz': HZ, 'groups': groups, 'refused': refused,
            'note': 'positions from the engine dump of each validated play; quiz items REVIEW_REQUIRED (coach)'}


def build(out=None, data=None):
    out = out or os.path.join(HERE, 'dist', 'e2a-playbook-player.html')
    src = os.path.join(HERE, 'src')
    html = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
    data = data or build_data()
    rep = {'/*__COURT__*/': open(os.path.join(src, 'court.js')).read(), '/*__APP__*/': open(os.path.join(src, 'app.js')).read(),
           '/*__CSS__*/': open(os.path.join(src, 'player.css')).read(),
           '/*__DATA__*/null': json.dumps(data, separators=(',', ':')).replace('</', '<\\/')}
    for k, v in rep.items():
        assert k in html, k
        html = html.replace(k, v.replace('</script', '<\\/script'), 1)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(html)
    print(out, len(html) // 1024, 'KB', f"{sum(len(g['plays']) for g in data['groups'])} plays, refused {len(data['refused'])}")
    return out, data


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else None)
