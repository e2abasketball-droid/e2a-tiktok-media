#!/usr/bin/env python3
"""E2A Basketball IQ Certifications: exam blueprints, seeded form generator and automatic grading.

The same algorithm is ported 1:1 to interactive/learn-certify/src/exam.js (tests check Python == browser forms).
  python3 -I tools/learn_assess/exam.py blueprints              # (re)write docs/e2a-learn/assessments/exams.json
  python3 -I tools/learn_assess/exam.py form EXAM-L1 --seed s1  # print a form
  python3 -I tools/learn_assess/exam.py simulate EXAM-L2 --seed s1 --accuracy 0.8
  python3 -I tools/learn_assess/exam.py check                   # every blueprint can build 20 forms + retakes from the bank

Internal E2A evaluations of demonstrated knowledge; not official titles, federation licences or third-party accreditations.
Paying never guarantees a pass: the result depends only on the answers.
"""
import argparse
import hashlib
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from learn_assess import lib, textsim  # noqa: E402

DIFF_BUCKETS = {1: 'easy', 2: 'easy', 3: 'medium', 4: 'hard', 5: 'hard'}

BLUEPRINTS = {
    'schema': 'e2a.learn.exams/v1',
    'status': 'FUNCTIONAL_PROTOTYPE - pass marks and retake policy are PROPOSALS pending owner decision',
    'disclaimer': 'Internal E2A Basketball IQ evaluations of demonstrated knowledge. Not official titles, federation licences or '
                  'third-party accreditations. Paying for access never guarantees passing.',
    'eligible_review': {'demo': ['AUTO_VALIDATED', 'COACH_REVIEW', 'COACH_APPROVED'],
                        'production': ['AUTO_VALIDATED', 'COACH_APPROVED'],
                        'note': 'The demo draws COACH_REVIEW items too; a real (non-demo) certificate may only use items that are '
                                'AUTO_VALIDATED or approved by a coach (run `exam.py check --production` for the pool status).'},
    'difficulty_note': 'difficulty 1-5 is one global scale across the three levels (1-2 easy, 3 medium, 4-5 hard); the mix '
                       'of each exam follows what its level pool contains',
    'scoring': {
        'single': '1 point if the correct option is chosen, else 0',
        'multi': 'max(0, (correct options chosen - wrong options chosen) / number of correct options); 1 only for the exact set',
        'order': 'max(0, 2 * (pairs in the right relative order / all pairs) - 1): random order scores ~0, exact order 1',
        'competency_score': 'points / items of that competency in the form',
    },
    'exams': [
        {'id': 'EXAM-L1', 'level': 'L1', 'name': 'E2A Basketball IQ - Foundation', 'items': 30, 'minutes': 40,
         'levels_from': {'L1': 1.0}, 'competency_min': {'CMP-READ': 3, 'CMP-SPACE': 4, 'CMP-DEF': 4, 'CMP-RULES': 5, 'CMP-ACTIONS': 2,
                                                         'CMP-SYSTEMS': 1, 'CMP-ZONE': 0},
         # academy.json teaches zones at L2 (L2-C5): no zone minimum at Foundation (knowledge floor)
         'difficulty_mix': {'easy': 0.85, 'medium': 0.15, 'hard': 0.0},
         'pass': {'overall_pct': 75, 'competency_min_pct': 60, 'competency_rule_min_items': 3},
         'family_max': 3,
         'pass_reasoning': '75 % overall shows the foundation is solid while allowing a few misses on a 30-item form; the 60 % '
                           'floor per competency (with at least 3 items) stops a strong area from hiding a weak one (e.g. good '
                           'offense reads but no understanding of the rules).',
         'prerequisite': None},
        {'id': 'EXAM-L2', 'level': 'L2', 'name': 'E2A Basketball IQ - Intermediate', 'items': 40, 'minutes': 55,
         'levels_from': {'L2': 0.85, 'L1': 0.15}, 'competency_min': {'CMP-READ': 4, 'CMP-SPACE': 0, 'CMP-ACTIONS': 5, 'CMP-ZONE': 5,
                                                                      'CMP-DEF': 5, 'CMP-SYSTEMS': 5, 'CMP-RULES': 5},
         # academy.json teaches spacing at L1 (L1-C2); at L2 it is revisited only through the 15 % Foundation share
         'difficulty_mix': {'easy': 0.45, 'medium': 0.55, 'hard': 0.0},
         'pass': {'overall_pct': 75, 'competency_min_pct': 60, 'competency_rule_min_items': 3},
         'family_max': 4,
         'pass_reasoning': 'Same standard as Foundation on harder content: 75 % overall, no competency below 60 %. 15 % of the '
                           'items revisit Foundation content, because an intermediate player must still master it.',
         'prerequisite': 'EXAM-L1'},
        {'id': 'EXAM-L3', 'level': 'L3', 'name': 'E2A Basketball IQ - Advanced', 'items': 50, 'minutes': 75,
         'levels_from': {'L3': 0.85, 'L2': 0.15}, 'competency_min': {'CMP-READ': 5, 'CMP-SPACE': 3, 'CMP-ACTIONS': 6, 'CMP-ZONE': 5,
                                                                      'CMP-DEF': 6, 'CMP-SYSTEMS': 8, 'CMP-RULES': 5},
         'difficulty_mix': {'easy': 0.05, 'medium': 0.4, 'hard': 0.55},
         'pass': {'overall_pct': 75, 'competency_min_pct': 60, 'competency_rule_min_items': 3, 'hard_items_min_pct': 60},
         'family_max': 5,
         'pass_reasoning': 'Advanced adds a third condition: at least 60 % on the hard items (difficulty 4-5), so the level is '
                           'earned on the difficult reads and not only on the medium ones.',
         'prerequisite': 'EXAM-L2'},
    ],
    'retake': {'wait_hours': 24, 'max_attempts_per_30_days': 3, 'max_overlap_with_previous_form': 0.3,
               'policy': 'Every retake is a DIFFERENT form (new seed; at most 30 % of the items of the previous form). Results show '
                         'which lessons to review before trying again.'},
    'anti_guessing': {'min_seconds_per_item': 4, 'same_key_pattern_min_items': 8,
                      'effect': 'a flagged attempt cannot produce a certificate (it is shown as "not certifiable", not as a fail)'},
}


# ------------------------------------------------------------------------------------------------ portable RNG
def fnv1a(s):
    h = 2166136261
    for ch in s.encode('utf-8'):
        h ^= ch
        h = (h * 16777619) & 0xFFFFFFFF
    return h


class Rng:
    """mulberry32 (identical to the JS port)"""

    def __init__(self, seed_str):
        self.a = fnv1a(seed_str)

    def next(self):
        self.a = (self.a + 0x6D2B79F5) & 0xFFFFFFFF
        t = self.a
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

    def shuffle(self, arr):
        a = list(arr)
        for i in range(len(a) - 1, 0, -1):
            j = int(self.next() * (i + 1))
            a[i], a[j] = a[j], a[i]
        return a


# ------------------------------------------------------------------------------------------------ forms
def r1(x):
    """round half up to 1 decimal (same as Math.round(x * 10) / 10 in exam.js)"""
    return math.floor(x * 10 + 0.5) / 10


def load_bank():
    return lib.jload(lib.BANK)


def blueprint(exam_id, bp=None):
    bp = bp or BLUEPRINTS
    return next(e for e in bp['exams'] if e['id'] == exam_id)


def add_families(questions):
    fam = textsim.families(questions)
    for q in questions:
        q['family'] = fam.get(q['id'], q['id'])
    return questions


def make_form(exam, seed, bank=None, previous=None, mode='demo', bp=None):
    """deterministic for (exam, seed, previous). Returns {form_id, exam, seed, items:[{id, options order}]}"""
    bp = bp or BLUEPRINTS
    ex = blueprint(exam, bp) if isinstance(exam, str) else exam
    bank = bank or load_bank()
    qs = bank['questions']
    if 'family' not in qs[0]:
        add_families(qs)
    ok_rev = set(bp['eligible_review'][mode])
    n = ex['items']
    rng = Rng('%s|%s' % (ex['id'], seed))
    prev = set(previous or [])
    cap_old = int(n * bp['retake']['max_overlap_with_previous_form']) if prev else n
    level_quota = {lv: int(n * share + 0.5) for lv, share in sorted(ex['levels_from'].items())}
    main = ex['level']
    level_quota[main] = n - sum(v for k, v in level_quota.items() if k != main)
    pool = sorted([q for q in qs if q['level'] in level_quota and q['review'] in ok_rev], key=lambda q: q['id'])
    order = rng.shuffle(pool)
    order = [q for q in order if q['id'] not in prev] + [q for q in order if q['id'] in prev]
    comps = sorted({q['competency'] for q in pool})
    share = {c: sum(1 for q in pool if q['competency'] == c) / len(pool) for c in comps}
    btarget = {b: int(n * f + 0.5) for b, f in sorted(ex['difficulty_mix'].items())}
    chosen, used, fams = [], set(), {}
    fmax = ex.get('family_max', 1)
    cnt_c = {c: 0 for c in comps}
    cnt_b = {b: 0 for b in btarget}
    cnt_l = {lv: 0 for lv in level_quota}
    old = [0]

    def can(q):
        if q['id'] in used or fams.get(q['family'], 0) >= fmax or cnt_l[q['level']] >= level_quota[q['level']]:
            return False
        if q['id'] in prev and old[0] >= cap_old:
            return False
        return True

    def take(q):
        chosen.append(q)
        used.add(q['id'])
        fams[q['family']] = fams.get(q['family'], 0) + 1
        cnt_c[q['competency']] += 1
        cnt_b[DIFF_BUCKETS[q['difficulty']]] += 1
        cnt_l[q['level']] += 1
        if q['id'] in prev:
            old[0] += 1

    def bucket_ok(q):
        b = DIFF_BUCKETS[q['difficulty']]
        return cnt_b[b] < btarget.get(b, 0)

    # pass A: competency minimums (prefer items whose difficulty bucket still has room)
    for c in sorted(ex['competency_min']):
        while cnt_c.get(c, 0) < ex['competency_min'][c]:
            cand = [q for q in order if q['competency'] == c and can(q)]
            if not cand:
                raise ValueError('%s: cannot meet the %s minimum (%d)' % (ex['id'], c, ex['competency_min'][c]))
            pick = next((q for q in cand if bucket_ok(q)), cand[0])
            take(pick)
    # pass B: fill to n, balancing difficulty buckets and competency shares
    while len(chosen) < n:
        best, bkey = None, None
        for idx, q in enumerate(order):
            if not can(q):
                continue
            key = (0 if bucket_ok(q) else 1, int(10000 * cnt_c[q['competency']] / share[q['competency']]), idx)
            if bkey is None or key < bkey:
                best, bkey = q, key
        if best is None:
            break
        take(best)
    if len(chosen) < n:
        raise ValueError('%s: pool too small (%d of %d items)' % (ex['id'], len(chosen), n))
    chosen = rng.shuffle(chosen)
    items = []
    for q in chosen:
        opts = [o['id'] for o in q['options']]
        items.append({'id': q['id'], 'options': rng.shuffle(opts)})
    fid = hashlib.sha256(('%s|%s|%s' % (ex['id'], seed, ','.join(i['id'] for i in items))).encode()).hexdigest()[:12]
    return {'form_id': fid, 'exam': ex['id'], 'seed': str(seed), 'mode': mode, 'items': items}


# ------------------------------------------------------------------------------------------------ grading
def score_item(q, answer):
    """answer: option id (single), list of option ids (multi), list of option ids in the chosen order (order)"""
    if answer is None:
        return 0.0
    if q['type'] == 'multi':
        right = {o['id'] for o in q['options'] if o['correct']}
        ch = set(answer)
        return max(0.0, (len(ch & right) - len(ch - right)) / len(right))
    if q['type'] == 'order':
        pos = {o['id']: o['position'] for o in q['options']}
        seq = [pos[a] for a in answer if a in pos]
        if len(seq) != len(pos):
            return 0.0
        pairs = [(i, j) for i in range(len(seq)) for j in range(i + 1, len(seq))]
        good = sum(1 for i, j in pairs if seq[i] < seq[j])
        return max(0.0, 2.0 * good / len(pairs) - 1.0)
    return 1.0 if any(o['id'] == answer and o['correct'] for o in q['options']) else 0.0


def grade(form, answers, seconds=None, bank=None, bp=None):
    bp = bp or BLUEPRINTS
    ex = blueprint(form['exam'], bp)
    bank = bank or load_bank()
    by = {q['id']: q for q in bank['questions']}
    rows, per_c, hard = [], {}, [0.0, 0]
    for it in form['items']:
        q = by[it['id']]
        s = math.floor(score_item(q, answers.get(it['id'])) * 10000 + 0.5) / 10000
        rows.append({'id': q['id'], 'score': s, 'competency': q['competency'], 'concepts': q['concepts'], 'lessons': q['lessons'],
                     'lesson_refs': q.get('lesson_refs', []), 'difficulty': q['difficulty']})
        pc = per_c.setdefault(q['competency'], [0.0, 0])
        pc[0] += s
        pc[1] += 1
        if q['difficulty'] >= 4:
            hard[0] += s
            hard[1] += 1
    n = len(rows)
    pts = sum(r['score'] for r in rows)
    pct = r1(100.0 * pts / n) if n else 0.0
    comp = {c: {'pct': r1(100.0 * v[0] / v[1]), 'items': v[1]} for c, v in sorted(per_c.items())}
    rule = ex['pass']
    reasons = []
    if pct < rule['overall_pct']:
        reasons.append('overall %.1f %% < %d %%' % (pct, rule['overall_pct']))
    for c, v in comp.items():
        if v['items'] >= rule['competency_rule_min_items'] and v['pct'] < rule['competency_min_pct']:
            reasons.append('%s %.1f %% < %d %%' % (c, v['pct'], rule['competency_min_pct']))
    hard_pct = r1(100.0 * hard[0] / hard[1]) if hard[1] else None
    if rule.get('hard_items_min_pct') and hard[1] and hard_pct < rule['hard_items_min_pct']:
        reasons.append('hard items %.1f %% < %d %%' % (hard_pct, rule['hard_items_min_pct']))
    flags = []
    ag = bp['anti_guessing']
    if seconds is not None and n and seconds / n < ag['min_seconds_per_item']:
        flags.append('TOO_FAST')
    keys = [answers.get(i['id']) for i in form['items'] if isinstance(answers.get(i['id']), str)]
    if len(keys) >= ag['same_key_pattern_min_items']:
        letters = [it['options'].index(answers[it['id']]) for it in form['items']
                   if isinstance(answers.get(it['id']), str) and answers[it['id']] in it['options']]
        if letters and len(set(letters)) == 1:
            flags.append('SAME_KEY_PATTERN')
    strengths = [c for c, v in comp.items() if v['pct'] >= 80]
    weak = [c for c, v in sorted(comp.items(), key=lambda kv: kv[1]['pct']) if v['pct'] < 75]
    review = {}
    for r in rows:
        if r['score'] < 1:
            for l in r['lessons'][:1] or []:
                e = review.setdefault(l, {'lesson': l, 'missed': 0, 'refs': []})
                e['missed'] += 1
                for ref in r['lesson_refs']:
                    if ref.get('master_time_s') is not None and len(e['refs']) < 3:
                        e['refs'].append({'t': ref['master_time_s'], 'chapter': ref.get('chapter')})
    lessons = sorted(review.values(), key=lambda e: (-e['missed'], e['lesson']))
    passed = not reasons and not flags
    return {'form_id': form['form_id'], 'exam': ex['id'], 'level': ex['level'], 'n': n, 'points': math.floor(pts * 1000 + 0.5) / 1000, 'pct': pct,
            'competencies': comp, 'hard_pct': hard_pct, 'passed': passed, 'fail_reasons': reasons, 'flags': flags,
            'certifiable': not flags, 'strengths': strengths, 'improve': weak, 'lessons_to_review': lessons[:8], 'rows': rows}


def simulate(form, bank, accuracy, seed):
    """a simulated learner (tests/demo): right with probability `accuracy`"""
    by = {q['id']: q for q in bank['questions']}
    rng = Rng('sim|%s' % seed)
    out = {}
    for it in form['items']:
        q = by[it['id']]
        good = rng.next() < accuracy
        if q['type'] == 'multi':
            right = [o['id'] for o in q['options'] if o['correct']]
            out[q['id']] = right if good else [o['id'] for o in q['options'] if not o['correct']][:1]
        elif q['type'] == 'order':
            seq = [o['id'] for o in sorted(q['options'], key=lambda o: o['position'])]
            out[q['id']] = seq if good else list(reversed(seq))
        else:
            right = next(o['id'] for o in q['options'] if o['correct'])
            wrong = [o for o in it['options'] if o != right]
            out[q['id']] = right if good else wrong[int(rng.next() * len(wrong))]
    return out


def check(mode='demo', forms=20):
    bank = load_bank()
    add_families(bank['questions'])
    report = {}
    for ex in BLUEPRINTS['exams']:
        r = {'ok': True, 'errors': []}
        try:
            prev = None
            sizes = []
            for k in range(forms):
                f = make_form(ex['id'], 'check-%d' % k, bank, previous=prev, mode=mode)
                ids = [i['id'] for i in f['items']]
                if prev:
                    ov = len(set(ids) & set(prev)) / len(ids)
                    if ov > BLUEPRINTS['retake']['max_overlap_with_previous_form'] + 1e-9:
                        r['errors'].append('retake overlap %.2f' % ov)
                prev = ids
                sizes.append(len(ids))
            r['forms'] = forms
        except ValueError as e:
            r['ok'] = False
            r['errors'].append(str(e))
        pool = [q for q in bank['questions'] if q['level'] in ex['levels_from'] and q['review'] in BLUEPRINTS['eligible_review'][mode]]
        r['pool'] = len(pool)
        r['ok'] = r['ok'] and not r['errors']
        report[ex['id']] = r
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['blueprints', 'form', 'simulate', 'check'])
    ap.add_argument('exam', nargs='?', default='EXAM-L1')
    ap.add_argument('--seed', default='demo')
    ap.add_argument('--accuracy', type=float, default=0.85)
    ap.add_argument('--production', action='store_true')
    a = ap.parse_args()
    mode = 'production' if a.production else 'demo'
    if a.cmd == 'blueprints':
        lib.jdump(lib.EXAMS, BLUEPRINTS)
        print('wrote', lib.EXAMS)
        return 0
    if a.cmd == 'check':
        rep = check(mode)
        print(json.dumps(rep, indent=1))
        return 0 if all(r['ok'] for r in rep.values()) else 1
    bank = load_bank()
    f = make_form(a.exam, a.seed, bank, mode=mode)
    if a.cmd == 'form':
        print(json.dumps(f, indent=1))
        return 0
    ans = simulate(f, bank, a.accuracy, a.seed)
    res = grade(f, ans, seconds=len(f['items']) * 20, bank=bank)
    res.pop('rows')
    print(json.dumps(res, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
