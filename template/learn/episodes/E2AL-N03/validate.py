#!/usr/bin/env python3
"""E2A Learn V005 wave 2: ONE validation gate for a new lesson (E2AL-N03 / N05 / N06 ...), before any voice is spent.

For every play the lesson's _gen.py uses (PLAYS):
  1. generic tactical validator  node scripts/test-play.mts          (5 v 5, speeds, overlaps, ball, passes, shots, claims)
  2. man-to-man validator         learn/lib/validate_man.py          (generic checks + "defence active", screens)
  3. ball-handling audit          learn/tools/ballhandling_audit.py  (travel, hand, bounces, re-dribble, carry)
  4. offensive spacing audit      learn/tools/spacing_audit.py       (close attackers, 3 in the paint, crowding)
Plus the lesson: final spec lint (docs/e2a-learn/standard/lesson_lint.py) and learn_qa on the edit props (if given).
EXPECTED findings are listed below with the reason (taught errors); anything else fails the gate.
  python3 learn/episodes/E2AL-N03/validate.py learn/episodes/E2AL-N05 [--props /tmp/v005les2/n05-props.json]   (from template/)
  -> <ep>/validation.json ; exit 1 on an unexpected failure
"""
import importlib.util, json, os, re, subprocess, sys

T = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
ROOT = os.path.dirname(T)
EXPECTED = {
    # (play, tool, finding substring): why it is accepted
    ('learn-n05-travel', 'ballhandling', 'TRAVEL'): 'the taught violation: the pivot foot is lifted and put down again (FIBA Art. 25)',
    ('e2al19-c10-pivot', 'spacing', 'CLOSE  O1-O3    5.3-5.85'): 'after the outlet; N05 uses this play only up to 4.66 s (outlet_c + 0.6)',
    ('e2al16-m-overrun', 'validate_man', 'defence active'): 'the taught mistake: the overrunning defender is beaten and trails (N05/N06 mistake clip)',
    ('e2al16-m-upright', 'validate_man', 'defence active'): 'the taught mistake: the upright defender is beaten by one step and trails',
}


def run(cmd):
    r = subprocess.run(cmd, cwd=T, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def load_plays(ep):
    spec = importlib.util.spec_from_file_location('lesson_gen', os.path.join(ep, '_gen.py'))
    sys.argv_backup = sys.argv
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return list(dict.fromkeys(mod.PLAYS.values()))


def main():
    ep = os.path.abspath(sys.argv[1])
    props = sys.argv[sys.argv.index('--props') + 1] if '--props' in sys.argv else None
    lid = os.path.basename(ep).replace('E2AL-', '')
    plays = load_plays(ep)
    files = [f'tactical/plays/{p}.json' for p in plays]
    rep = {'lesson': os.path.basename(ep), 'plays': {}, 'unexpected': [], 'expected': []}
    for p, f in zip(plays, files):
        r = {}
        _, out = run(['node', '--experimental-strip-types', 'scripts/test-play.mts', f])
        m = re.search(r'(\d+)/(\d+) generic tactical checks passed', out)
        r['test_play'] = f'{m.group(1)}/{m.group(2)}' if m else 'ERROR'
        r['test_play_fail'] = [l for l in out.splitlines() if l.startswith('FAIL')]
        _, out = run(['python3', 'learn/lib/validate_man.py', f])
        m = re.search(r'(\d+)/(\d+) checks pass', out)
        r['validate_man'] = f'{m.group(1)}/{m.group(2)}' if m else 'ERROR'
        r['validate_man_fail'] = [l for l in out.splitlines() if l.startswith('FAIL')]
        _, out = run(['python3', 'learn/tools/ballhandling_audit.py', f])
        r['ballhandling'] = [l.strip() for l in out.splitlines() if l.strip() and not re.match(r'\d+ issues', l.strip())]
        _, out = run(['python3', 'learn/tools/spacing_audit.py', f])
        r['spacing'] = [l.strip() for l in out.splitlines() if l.strip() and not re.match(r'\d+ issues', l.strip())]
        for tool, key in (('test_play', 'test_play_fail'), ('validate_man', 'validate_man_fail'), ('ballhandling', 'ballhandling'), ('spacing', 'spacing')):
            for line in r[key]:
                why = next((w for (pp, tt, sub), w in EXPECTED.items() if pp == p and tt == tool and sub in line), None)
                (rep['expected'] if why else rep['unexpected']).append({'play': p, 'tool': tool, 'finding': line, **({'why': why} if why else {})})
        rep['plays'][p] = r
        print(f"{p:28s} test-play {r['test_play']:7s} validate_man {r['validate_man']:7s} ball {len(r['ballhandling'])} spacing {len(r['spacing'])}")
    spec = os.path.join(ROOT, 'docs', 'e2a-learn', 'new-lessons', f'{lid}_FINAL.md')
    rc, out = run(['python3', os.path.join(ROOT, 'docs/e2a-learn/standard/lesson_lint.py'), spec])
    rep['lint'] = out.strip().splitlines()[0] if out.strip() else 'ERROR'
    if rc:
        rep['unexpected'].append({'tool': 'lesson_lint', 'finding': out.strip()})
    if props:
        rc, out = run(['python3', 'learn/tools/learn_qa.py', props])
        rep['learn_qa'] = out.strip().splitlines()[-1]
        if '0 error/high' not in rep['learn_qa']:
            rep['unexpected'].append({'tool': 'learn_qa', 'finding': rep['learn_qa']})
    rep['status'] = 'VALIDATED_AUTO + PENDING_HUMAN_REVIEW (coach)' if not rep['unexpected'] else 'FAIL'
    json.dump(rep, open(os.path.join(ep, 'validation.json'), 'w'), indent=1)
    print('lint:', rep['lint'])
    if props:
        print('learn_qa:', rep['learn_qa'])
    print(f"expected findings: {len(rep['expected'])}  unexpected: {len(rep['unexpected'])}  -> {rep['status']}")
    for u in rep['unexpected']:
        print('  UNEXPECTED', u)
    sys.exit(1 if rep['unexpected'] else 0)


if __name__ == '__main__':
    main()
