#!/usr/bin/env python3
"""Export the new-lesson specs (lessons/Nxx.md) to lessons_new.json (machine-readable) and check play references.

  python3 export_lessons_new.py            write lessons_new.json (refuses if a spec fails the linter)
  python3 export_lessons_new.py check      verify lessons_new.json is current

Play references: every id listed under "Plays needed" -> "Existing" is looked up in template/tactical/plays/*.json of
this worktree and of the lessons agent's N01/N02 plays (learn-n01-*, learn-n02-*, produced in its own worktree). Each
reference gets a status: FOUND (file exists here), LESSONS_AGENT (learn-n0x play from the V005 lessons agent) or
NOT_FOUND (must be authored or replaced before production).
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LEARN = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(LEARN))
sys.path.insert(0, os.path.join(LEARN, 'standard'))
sys.path.insert(0, HERE)
import lesson_lint as LL  # noqa: E402
import academy_src as S  # noqa: E402

OUT = os.path.join(HERE, 'lessons_new.json')
PLAYS_DIR = os.path.join(ROOT, 'template', 'tactical', 'plays')
RE_PLAY = re.compile(r'\b([a-z][a-z0-9]*(?:-[a-z0-9]+)+)\b')
NOT_PLAYS = {'court-svg', 'one-screen', 'mobile-first', 'top-down', 'real-speed', 'two-overlay', 'e2al-n01', 'e2al-n02',
             'clock-and', 'play-validator', 'shot-clock', 'left-corner', 'late-clock', 'four-on-three', 'one-step',
             'head-turn', 'diagram-to', 'off-ball', 'full-court', 'half-court', 'five-out', 'pick-and-roll',
             'defender-perfect', 'box-and-one', 'triangle-and-two', 'man-to-man', 'two-player', 'look-off',
             'catch-and-shoot', 'three-possession', 'shot-quality', 'one-on-one', 'out-1-in', 'learn-n0x',
             'defending-side', 'defensive-lesson', 'on-ball'}


def play_refs(spec):
    body = spec['sections'].get('Plays needed', '')
    refs = []
    for line in body.splitlines():
        if not line.lstrip('- ').lower().startswith('existing'):
            continue
        for m in RE_PLAY.findall(line):
            if m in NOT_PLAYS or m.startswith('e2al-n') or re.match(r'^e2al\d+-\*$', m):
                continue
            refs.append(m)
    seen, out = set(), []
    for r in refs:
        if r not in seen:
            seen.add(r)
            out.append(r)
    return out


def play_status(pid, plays_dir=PLAYS_DIR):
    if pid.startswith('learn-n0'):  # produced by the V005 lessons agent (stable status before/after integration)
        return 'LESSONS_AGENT'
    if os.path.exists(os.path.join(plays_dir, pid + '.json')):
        return 'FOUND'
    return 'NOT_FOUND'


def export(spec_dir=os.path.join(HERE, 'lessons')):
    cl = LL.load_checklist()
    lessons, errors = [], []
    for f in sorted(glob.glob(os.path.join(spec_dir, 'N[0-9][0-9].md'))):
        spec, E, W = LL.lint_file(f, cl)
        if E:
            errors.append('%s: %s' % (os.path.basename(f), E))
        lid = spec['id']
        src = S.NEW.get(lid, {})
        refs = play_refs(spec)
        meta = spec['meta']
        lessons.append({
            'id': lid, 'title': spec['title'], 'level': LL.level_of(meta), 'category': meta.get('Category', '')[:1],
            'module': meta.get('Module', '').split()[0] if meta.get('Module') else None,
            'prerequisites': re.findall(r'E2AL-N?\d+', meta.get('Prerequisites', '')),
            'concepts': [c.strip() for c in meta.get('Concepts', '').split(',') if c.strip()],
            'target_duration_s': LL.duration_s(meta), 'words': spec.get('_words'), 'wpm': spec.get('_wpm'),
            'objectives': spec['objectives'],
            'script': [{'section': int(k), 'name': v['name'], 'text': v['text']}
                       for k, v in sorted(spec['script'].items(), key=lambda kv: int(kv[0]))],
            'storyboard': spec['storyboard'],
            'plays': [{'id': p, 'status': play_status(p)} for p in refs],
            'quiz': spec['quiz'], 'common_mistakes': spec['mistakes'], 'terms': spec['terms'],
            'overlap': [{'episode': e, 'chapter': c} for e, c in src.get('overlap', [])],
            'differs': src.get('differs'), 'why': src.get('why'),
            'spec': 'docs/e2a-learn/academy/lessons/%s' % os.path.basename(f),
            'status': 'READY_FOR_REVIEW', 'review': 'REVIEW_REQUIRED (coach)',
            'lint': 'PASS' if not E else 'FAIL'})
        # consistency with academy_src
        for k in ('level', 'category', 'title'):
            if src and lessons[-1][k] != src[k]:
                errors.append('%s: %s in spec %r != academy_src %r' % (lid, k, lessons[-1][k], src[k]))
        if src and sorted(lessons[-1]['prerequisites']) != sorted(src['prerequisites']):
            errors.append('%s: prerequisites differ from academy_src' % lid)
        if src and sorted(lessons[-1]['concepts']) != sorted(src['concepts']):
            errors.append('%s: concepts differ from academy_src' % lid)
    missing = sorted(set(S.NEW) - {l['id'] for l in lessons})
    if missing:
        errors.append('no spec for %s' % missing)
    doc = {'schema': 'e2a.learn.lessons-new/v1', 'standard': 'docs/e2a-learn/standard/E2A_LEARN_EDUCATIONAL_STANDARD.md',
           'note': 'Production specs for the new priority lessons. Play status FOUND = file in template/tactical/plays; '
                   'LESSONS_AGENT = produced by the V005 lessons agent (N01/N02); NOT_FOUND = author or replace. '
                   'Every lesson REVIEW_REQUIRED (coach).',
           'lessons': lessons}
    return doc, errors


def main(argv):
    doc, errors = export()
    if errors:
        print('\n'.join('ERROR ' + e for e in errors))
        return 1
    if len(argv) > 1 and argv[1] == 'check':
        with open(OUT) as f:
            if json.load(f) != json.loads(json.dumps(doc)):
                print('ERROR lessons_new.json is stale: rerun export_lessons_new.py')
                return 1
    else:
        with open(OUT, 'w') as f:
            json.dump(doc, f, indent=2, ensure_ascii=False)
            f.write('\n')
    st = {}
    for l in doc['lessons']:
        for p in l['plays']:
            st[p['status']] = st.get(p['status'], 0) + 1
    nf = sorted({p['id'] for l in doc['lessons'] for p in l['plays'] if p['status'] == 'NOT_FOUND'})
    print('lessons_new: %d specs, %d words total, play refs %s; NOT_FOUND: %s' % (
        len(doc['lessons']), sum(l['words'] for l in doc['lessons']), st, ', '.join(nf) or 'none'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
