"""Free demo quiz (12-13 questions) picked from the assess agent's bank (docs/e2a-learn/assessments/bank.json, branch v005/assess).

  python3 -m tools.learn_launch.demo_quiz <bank.json> docs/e2a-learn/launch/demo_quiz.json docs/e2a-learn/launch/DEMO_QUIZ.md

Only AUTO_VALIDATED items; every question keeps its bank id, so the bank stays the single source (a snapshot of stem/options is
copied for the demo; rebuild when the bank changes). The quiz is a FREE SAMPLE: no score is a certification.
"""
import json
import sys

PICK = [
    ('Q-LSN-E2AL-015-0', 'Read your defender'), ('Q-LSN-E2AL-015-1', 'Read your defender'),
    ('Q-IQ-SP-02-corners-deep', 'Spacing'), ('Q-IQ-FA-04-corner-help', 'Spacing'),
    ('Q-LSN-E2AL-020-0', 'Attacking closeouts'), ('Q-LSN-E2AL-020-1', 'Attacking closeouts'),
    ('Q-IQ-CM-10-overrun', 'Closeouts (coach mode)'),
    ('Q-LSN-A-HELP-1-7', 'Help defense'), ('Q-LSN-E2AL-009-0', 'Help defense'), ('Q-LSN-E2AL-009-2', 'Help defense'),
    ('Q-IQ-DR-08-drop-low-man', 'Pick and roll defense'),
    ('Q-IQ-IQ-04-closeout', 'Decision making'), ('Q-IQ-WW-01-extra-pass', 'Decision making'),
]


def build(bank_path):
    bank = {q['id']: q for q in json.load(open(bank_path))['questions']}
    out = []
    for n, (qid, theme) in enumerate(PICK, 1):
        q = bank[qid]
        assert q['review'] == 'AUTO_VALIDATED', qid
        assert sum(o['correct'] for o in q['options']) >= 1, qid
        out.append({'n': n, 'id': qid, 'theme': theme, 'level': q['level'], 'type': q['type'], 'lessons': q['lessons'],
                    'stem': q['stem'], 'context': q.get('context', ''), 'media': q.get('media', {}),
                    'options': [{'id': o['id'], 'text': o['text'], 'correct': o['correct'], 'why': o.get('why', '')} for o in q['options']],
                    'explanation': q.get('explanation', ''), 'source': q.get('source', ''), 'review': q['review']})
    return out


def md(qs):
    L = ['# E2A Learn: free demo quiz (13 questions)', '',
         'Status: **FUNCTIONAL_PROTOTYPE / PENDING_HUMAN_REVIEW** (coach). Items are copied from the assess bank',
         '(`docs/e2a-learn/assessments/bank.json`, v005/assess), all `AUTO_VALIDATED` there. A free sample: no score here is a',
         'certification, and E2A certifications are internal E2A evaluations (not official titles). Media marked `situation` needs',
         'the interactive player (learn-certify / learn-iq) to show the play; the SVG path is the bank\'s still.', '']
    for q in qs:
        L.append('## %d. %s · %s · %s' % (q['n'], q['theme'], q['level'], q['type']))
        L.append('')
        L.append('**%s**%s' % (q['stem'], ('  \n_%s_' % q['context']) if q['context'] else ''))
        if q['media'].get('kind') not in (None, 'none'):
            L.append('')
            L.append('Media: %s `%s`%s' % (q['media']['kind'], q['media'].get('ref'), (' · still `docs/e2a-learn/assessments/%s`' % q['media']['svg']) if q['media'].get('svg') else ''))
        L.append('')
        for o in q['options']:
            L.append('- %s) %s%s' % (o['id'], o['text'], '  **(correct)**' if o['correct'] else ''))
        L.append('')
        why = [o['why'] for o in q['options'] if o['correct']]
        L.append('<details><summary>Why</summary>%s</details>' % (' '.join(why) or q['explanation']))
        L.append('')
        L.append('Bank id `%s` · lessons %s' % (q['id'], ', '.join(q['lessons'])))
        L.append('')
    return '\n'.join(L)


if __name__ == '__main__':
    qs = build(sys.argv[1])
    json.dump({'schema': 'e2a.learn.launch.demo_quiz/v1', 'source_bank': 'docs/e2a-learn/assessments/bank.json (branch v005/assess)',
               'status': 'FUNCTIONAL_PROTOTYPE', 'questions': qs}, open(sys.argv[2], 'w'), indent=2, ensure_ascii=False)
    open(sys.argv[3], 'w').write(md(qs))
    print(len(qs), 'questions;', {l: sum(q['level'] == l for q in qs) for l in ('L1', 'L2', 'L3')})
