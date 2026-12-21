#!/usr/bin/env python3
"""Build docs/e2a-learn/assessments/bank.json (contract 3, e2a.learn.qbank/v1) + media SVGs + build report.

  python3 -I tools/learn_assess/build_bank.py            # build, validate, write
  python3 -I tools/learn_assess/build_bank.py --dry-run  # build + validate, print counts, write nothing

Pipeline: import (IQ V03, Innovation Lab, re-authored lesson quizzes, rule items, ordering items) -> normalise -> ground
(narration lookup) -> deduplicate (textsim) -> level/difficulty -> select to targets (60/80/100) -> media -> validate.
"""
import argparse
import collections
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from learn_assess import lib, sources, narration, textsim  # noqa: E402
from learn_assess.authored_lessons import LESSON_ITEMS, OPTION_TEXT  # noqa: E402
from learn_assess.authored_rules import RULE_ITEMS  # noqa: E402
from learn_assess.authored_order import ORDER_ITEMS  # noqa: E402

TARGETS = {'L1': 60, 'L2': 80, 'L3': 100}
RULE_CONCEPTS = {
    'rules-game-court': 'Rules: court, playing time, scoring, time-outs, alternating possession (FIBA 2024)',
    'rules-violations': 'Rules: travelling, dribbling, 3/5/8-second rules, backcourt, throw-ins (FIBA 2024)',
    'rules-shot-clock': 'Rules: the 24/14-second shot clock (FIBA 2024)',
    'rules-fouls': 'Rules: personal, team, unsportsmanlike fouls and disqualification (FIBA 2024)',
    'rules-contact': 'Rules: contact principles, legal guarding position, screens, goaltending (FIBA 2024)',
}
RULE_CONFIRMED_BY_MASTER = {'Q-RULE-centre-line', 'Q-RULE-eight-seconds', 'Q-RULE-closely-guarded', 'Q-RULE-eight-from-touch',
                            'Q-RULE-backcourt-pass'}
CONCEPT_OVERRIDE = {'E2AL-019#2': ['ball-protection'], 'E2AL-019#4': ['ball-protection', 'trap-escape'],
                    'E2AL-019#3': ['ball-protection', 'press-break-principles'], 'E2AL-051#1': ['zone-1-2-2', 'zone-attack-principles'],
                    'E2AL-051#3': ['zone-1-2-2', 'zone-attack-principles']}
PRIORITY = {'rule': 0, 'order': 1, 'iq': 2, 'lab_auto': 3, 'lesson': 4, 'lab_review': 5}
CONCEPT_RANK = {'Beginner': 0, 'Foundation': 0, 'Intermediate': 1, 'Advanced': 2}
LEVEL_CMP_ORDER = ['L1', 'L2', 'L3']


# ------------------------------------------------------------------------------------------------ importers
def lesson_items():
    L = {l['id']: l for l in lib.jload(lib.LESSONS)['lessons']}
    A = {a['id']: a for a in lib.jload(lib.ASSESS_OLD)['assessments']}
    out = []
    for key, (level, diff, whys, extra) in LESSON_ITEMS.items():
        sid, k = key.split('#')
        k = int(k)
        if sid in L:
            q = L[sid]['quiz'][k]
            ep, concepts = sid, list(L[sid]['concepts'])
            origin = {'file': 'docs/e2a-learn/pilot-resources/out/lessons.json', 'id': key}
        else:
            q = A[sid]['items'][k]
            ep, concepts = q['source'], list(A[sid]['concepts'])
            origin = {'file': 'docs/e2a-learn/content/assessments.json', 'id': key}
        assert len(whys) == len(q['options']), key
        concepts = CONCEPT_OVERRIDE.get(key, concepts)
        texts = [o2 or o1 for o1, o2 in zip(q['options'], OPTION_TEXT.get(key, [None] * len(q['options'])))]
        opts = [{'id': 'abcd'[n], 'text': t, 'correct': n == q['answer'], 'why': whys[n]} for n, t in enumerate(texts)]
        correct = q['options'][q['answer']]
        g = narration.best_window(ep, correct + '. ' + q['why'])
        it = {'id': 'Q-LSN-%s-%d' % (sid, k), 'level': level, 'difficulty': diff, 'concepts': concepts[:2], 'lessons': [ep],
              'type': 'mcq', 'stem': q['situation'], 'context': extra, 'media': {'kind': 'none', 'ref': None},
              'options': opts, 'explanation': q['why'], '_kind': 'lesson', 'origin': origin}
        if g:
            it['source'] = '%s master narration at %.1f s (%s): "%s"' % (ep, g['t'], g['props'], g['quote'])
            it['review'] = 'AUTO_VALIDATED'
            it['review_basis'] = ('answer found in the master narration (token coverage %.2f, exact run %d words); '
                                  'distractor reasons written by the assess agent' % (g['coverage'], g['run']))
            it['lesson_time'] = {'episode': ep, 'master_time_s': g['t'], 'chapter': sources.chapter_at(ep, g['t']),
                                 'props': g['props']}
        else:
            it['source'] = '%s lesson pack (docs/e2a-learn/pilot-resources), quiz written from the master; not matched to narration' % ep
            it['review'] = 'COACH_REVIEW'
            it['review_basis'] = 'answer not found verbatim in the master narration'
            it['lesson_time'] = {'episode': ep, 'master_time_s': None, 'chapter': None}
        out.append(it)
    return out


def rule_items():
    out = []
    for r in RULE_ITEMS:
        opts = [{'id': 'abcd'[n], 'text': t, 'correct': c, 'why': w} for n, (t, c, w) in enumerate(r['options'])]
        src = r['rule'] + ' (rulebook text not live-verified in this session)'
        lt = None
        review, basis = 'COACH_REVIEW', 'rule question: a referee/coach checks the wording against the official FIBA 2024 text'
        if r.get('narr'):
            f = narration.find_phrase(*r['narr'])
            if f:
                src += ' | %s master narration at %.1f s: "%s"' % (r['narr'][0], f[0], f[1])
                lt = {'episode': r['narr'][0], 'master_time_s': f[0], 'chapter': sources.chapter_at(r['narr'][0], f[0]), 'props': f[2]}
                if r['id'] in RULE_CONFIRMED_BY_MASTER:
                    review, basis = 'AUTO_VALIDATED', 'answer stated in the master narration (quoted) and consistent with the cited article'
        media = {'kind': 'none', 'ref': None}
        if r.get('spots'):
            media = {'kind': 'svg', 'ref': 'media/%s.svg' % r['id'], 'spots': [list(s) for s in r['spots']]}
        it = {'id': r['id'], 'level': r['level'], 'difficulty': r['difficulty'], 'concepts': r['concepts'],
              'lessons': r['lessons'], 'type': r['type'], 'stem': r['stem'], 'context': r['context'], 'media': media,
              'options': opts, 'explanation': r['explanation'], 'source': src, 'rule': {'fiba': r['rule'], 'nba': r['nba']},
              'review': review, 'review_basis': basis, '_kind': 'rule', 'origin': {'file': 'tools/learn_assess/authored_rules.py', 'id': r['id']},
              'competency': 'CMP-RULES'}
        if r.get('geom'):
            it['geom'] = r['geom']
        if lt:
            it['lesson_time'] = lt
        out.append(it)
    return out


def order_items():
    out = []
    for o in ORDER_ITEMS:
        play = lib.tactical_play(o['play'])
        ts = [play['marks'][m] for _, m in o['steps']]
        opts = [{'id': 'abcdef'[n], 'text': t, 'correct': True, 'position': n + 1, 'mark': m, 'mark_t': round(play['marks'][m], 3),
                 'why': 'Step %d (at %.2f s in the play).' % (n + 1, play['marks'][m])} for n, (t, m) in enumerate(o['steps'])]
        t0 = max(0.0, ts[0] - 0.3)
        out.append({'id': o['id'], 'level': o['level'], 'difficulty': o['difficulty'], 'concepts': o['concepts'], 'lessons': o['lessons'],
                    'type': 'order', 'stem': o['stem'], 'context': o['context'],
                    'media': {'kind': 'situation', 'ref': 'PLAY:' + o['play'], 'play': 'tac:' + o['play'], 't': round(t0, 3),
                              't_start': 0.0, 'answer_replay': [round(t0, 3), round(ts[-1] + 0.8, 3)]},
                    'options': opts, 'explanation': o['explanation'],
                    'source': 'play %s (%s): marks %s' % (o['play'], play.get('title', ''), ', '.join('%s=%.2f' % (m, play['marks'][m]) for _, m in o['steps'])),
                    'review': 'AUTO_VALIDATED', 'review_basis': 'order = increasing mark times of the validated play file; step wording to be reviewed',
                    '_kind': 'order', 'origin': {'file': 'tools/learn_assess/authored_order.py', 'id': o['id']}})
    return out


def imported():
    out = []
    for c in sources.iq_candidates():
        c['_kind'] = 'iq'
        # re-anchor the master time to the CURRENT version when the quoted narration is found there
        src = (sources.lib.iq_data()['questions'])
        out.append(c)
    for c in sources.lab_candidates():
        c['_kind'] = 'lab_auto' if c['review'] == 'AUTO_VALIDATED' else 'lab_review'
        out.append(c)
    return out


def reanchor(it):
    lt = it.get('lesson_time') or {}
    if it['_kind'] != 'iq' or not lt.get('episode'):
        return
    q = next(x for x in lib.iq_data()['questions'] if 'Q-IQ-' + x['scenario_id'] == it['id'])
    nar = (q.get('source') or {}).get('narration') or ''
    words = nar.split()
    for n in (8, 6, 5):
        if len(words) >= n:
            for s in range(0, len(words) - n + 1, 2):
                f = narration.find_phrase(lt['episode'], ' '.join(words[s:s + n]))
                if f:
                    lt.update({'master_time_s': round(f[0], 2), 'chapter': sources.chapter_at(lt['episode'], f[0]), 'props': f[2],
                               'version_note': 'time re-anchored on the current-version narration (%s)' % f[2]})
                    return


# ------------------------------------------------------------------------------------------------ levels
def hardness(it):
    rows = sources.concept_rows()
    cr = max([CONCEPT_RANK.get(rows[c]['level'], 1) for c in it['concepts'] if c in rows] or [1])
    if it['_kind'] == 'iq':
        dr = it['iq_difficulty'] - 1
    else:
        dr = {'L1': 0, 'L2': 1, 'L3': 2}[it.get('lab_level', 'L2')]
    tb = {'multi': 0.6, 'animation': 0.2, 'error_spot': 0.1, 'diagram': 0.2}.get(it['type'], 0.0)
    return cr * 0.8 + dr * 1.2 + tb


def to_difficulty(h):
    return max(1, min(5, 1 + int(round(h * 4 / 4.6))))


def quality_key(it):
    """lower = better (kept first)"""
    flags = it.get('review_basis', '').count(',') + 1 if it['review'] != 'AUTO_VALIDATED' else 0
    return (PRIORITY[it['_kind']], flags, it['id'])


# ------------------------------------------------------------------------------------------------ build
def dedupe(items):
    items = sorted(items, key=quality_key)
    kept, dropped = [], []
    for it in items:
        dup = None
        for k in kept:
            d, why, s = textsim.compare(it, k)
            if d:
                dup = (k['id'], why, s)
                break
        if dup:
            dropped.append({'dropped': it['id'], 'kept': dup[0], 'reason': dup[1], 'scores': dup[2]})
        else:
            kept.append(it)
    return kept, dropped


# ------------------------------------------------------------------------------------------------ academy reconciliation
# Academy (docs/e2a-learn/academy/academy.json, academy agent) levels lessons by KNOWLEDGE REQUIRED. An item may not sit
# below the lowest academy level of the lessons that teach it (an L1 exam must only test what L1 lessons teach): that is
# the item's knowledge floor. Item hardness then decides between floor and above.
# Provisional CMP-* (exam blueprints) map to academy competencies per level; lesson competencies win when present.
CMP2ACADEMY = {
    'L1': {'CMP-READ': 'L1-C1', 'CMP-SPACE': 'L1-C2', 'CMP-ACTIONS': 'L1-C3', 'CMP-DEF': 'L1-C4', 'CMP-ZONE': 'L1-C4',
           'CMP-SYSTEMS': 'L1-C5', 'CMP-RULES': 'L1-C1'},
    'L2': {'CMP-READ': 'L2-C1', 'CMP-SPACE': 'L2-C6', 'CMP-ACTIONS': 'L2-C3', 'CMP-DEF': 'L2-C4', 'CMP-ZONE': 'L2-C5',
           'CMP-SYSTEMS': 'L2-C6', 'CMP-RULES': 'L2-C1'},
    'L3': {'CMP-READ': 'L3-C5', 'CMP-SPACE': 'L3-C4', 'CMP-ACTIONS': 'L3-C1', 'CMP-DEF': 'L3-C2', 'CMP-ZONE': 'L3-C4',
           'CMP-SYSTEMS': 'L3-C1', 'CMP-RULES': 'L3-C5'},
}


def academy():
    if not os.path.exists(lib.ACADEMY):
        return None
    a = lib.jload(lib.ACADEMY)
    return {'lessons': {l['id']: l for l in a.get('lessons', [])},
            'competencies': {c['id']: c.get('name', '') for lv in a.get('levels', []) for c in lv.get('competencies', [])},
            'status': a.get('status', '')}


ACAD = academy()


def floor_level(it):
    if not ACAD:
        return 'L1'
    lv = [ACAD['lessons'][l]['level'] for l in it.get('lessons', []) if l in ACAD['lessons']]
    return min(lv) if lv else 'L1'


def academy_competencies(q):
    if not ACAD:
        return []
    cs = sorted({c for l in q['lessons'] if l in ACAD['lessons'] for c in ACAD['lessons'][l].get('competencies', [])
                 if c.startswith(q['level'] + '-')})
    return cs or [CMP2ACADEMY[q['level']][q['competency']]]


def select(items):
    for i in items:
        i['_floor'] = floor_level(i)
        if i.get('level') and LEVEL_CMP_ORDER.index(i['level']) < LEVEL_CMP_ORDER.index(i['_floor']):
            i['_raised'] = '%s->%s' % (i['level'], i['_floor'])
            i['level'] = i['_floor']
    fixed = [i for i in items if i.get('level')]
    free = [i for i in items if not i.get('level')]
    for i in free:
        i['_h'] = hardness(i)
    have = collections.Counter(i['level'] for i in fixed)
    slots = {lv: max(0, TARGETS[lv] - have[lv]) for lv in TARGETS}
    # keep the best free items if there are more than the slots
    free.sort(key=quality_key)
    surplus = free[sum(slots.values()):]
    free = free[:sum(slots.values())]
    # stratified by competency: every competency is split across the three levels by its own hardness percentile, so each
    # level gets every competency (an exam needs per-competency minimums), then the global slice gives 60/80/100
    for i in free:
        i['competency'] = i.get('competency') or (sources.CONCEPT2CMP.get(i['concepts'][0], 'CMP-READ') if i['concepts'] else 'CMP-READ')
    groups = collections.defaultdict(list)
    for i in free:
        groups[i['competency']].append(i)
    for g in groups.values():
        g.sort(key=lambda i: (i['_h'], i['id']))
        for r, i in enumerate(g):
            i['_p'] = (r + 0.5) / len(g)
    free.sort(key=lambda i: (round(i['_p'], 3), i['_h'], i['id']))
    # fill L1 then L2 in percentile order, skipping items whose knowledge floor is above the level being filled
    rest = list(free)
    for lv in ('L1', 'L2'):
        take = [i for i in rest if LEVEL_CMP_ORDER.index(i['_floor']) <= LEVEL_CMP_ORDER.index(lv)][:slots[lv]]
        if len(take) < slots[lv]:
            raise SystemExit('not enough %s-eligible items (knowledge floor): %d < %d' % (lv, len(take), slots[lv]))
        ids = {id(i) for i in take}
        for i in take:
            i['level'] = lv
        rest = [i for i in rest if id(i) not in ids]
    for i in rest:
        i['level'] = 'L3'
    for i in free:
        i['difficulty'] = to_difficulty(i['_h'])
    return fixed + free, surplus


def finalize(it):
    if not it.get('competency'):
        it['competency'] = sources.CONCEPT2CMP.get(it['concepts'][0], 'CMP-READ') if it['concepts'] else 'CMP-READ'
    m = it['media']
    if m.get('play') is not None:
        m['svg'] = 'media/%s.svg' % it['id']
    q = {'id': it['id'], 'level': it['level'], 'level_name': lib.LEVELS[it['level']], 'concepts': it['concepts'],
         'competency': it['competency'], 'difficulty': it['difficulty'], 'lessons': it['lessons'],
         'lesson_refs': [it['lesson_time']] if it.get('lesson_time') else [], 'type': it['type'], 'stem': it['stem'],
         'context': it.get('context', ''), 'media': m, 'options': it['options'], 'explanation': it['explanation'],
         'source': it['source'], 'review': it['review'], 'review_basis': it.get('review_basis', ''), 'origin': it['origin']}
    q['academy_competencies'] = academy_competencies(q)
    if it.get('_raised'):
        q['level_note'] = 'level raised %s: academy level of its lesson(s) (knowledge floor)' % it['_raised']
    for k in ('rule', 'measured', 'geom'):
        if it.get(k):
            q[k] = it[k]
    if it['type'] == 'multi':
        q['scoring'] = 'partial: +1/k per correct option chosen, -1/k per wrong option chosen, floor 0 (k = number of correct options)'
    if it['type'] == 'order':
        q['scoring'] = 'partial: fraction of adjacent pairs in the right relative order (Kendall-style), full credit only for the exact order'
    if it.get('hide_players'):
        q['media']['hide'] = it['hide_players']
    return q


def render_media(q, it):
    m = q['media']
    title = 'E2A Basketball IQ · %s' % lib.LEVELS[q['level']]   # no ids / play names in question media (answer leak)
    if m.get('play') is not None:
        spots = [tuple(s) for s in it.get('spots', [])]
        svg = lib.play_frame_svg(m['play'], m['t'], title=title, spots=spots, hide=tuple(it.get('hide_players', [])))
        if it.get('fixed_override'):
            # spacing items: show the other movers where the play has them (already at ref)
            P, B, h, _ = lib.frame(m['play'], m['t'])
            P = {k: (tuple(it['fixed_override'][k]) if k in it['fixed_override'] else v) for k, v in P.items()
                 if k not in it.get('hide_players', [])}
            svg = lib.frame_svg(P, B, title=title, spots=spots,
                                note='Freeze frame. Spots A-D are candidate positions. Rim at the bottom.')
        return svg
    if m.get('kind') == 'svg' and m.get('spots'):
        return lib.frame_svg({}, None, title=title, spots=[tuple(s) for s in m['spots']], note='FIBA half court to scale (6.75 m arc, 6.60 m corners).')
    return None


def build(write=True):
    cands = rule_items() + order_items() + lesson_items() + imported()
    for c in cands:
        reanchor(c)
    n_cands = collections.Counter(c['_kind'] for c in cands)
    kept, dropped = dedupe(cands)
    chosen, surplus = select(kept)
    chosen.sort(key=lambda i: (LEVEL_CMP_ORDER.index(i['level']), i['id']))
    bank_q, svgs = [], {}
    for it in chosen:
        q = finalize(it)
        s = render_media(q, it)
        if s:
            if q['media'].get('kind') == 'svg':
                q['media']['ref'] = 'media/%s.svg' % q['id']
            svgs[q['media'].get('svg') or q['media']['ref']] = s
        bank_q.append(q)
    concept_rows = sources.concept_rows()
    bank = {
        'schema': 'e2a.learn.qbank/v1',
        'generated_by': 'tools/learn_assess/build_bank.py (V005 assess agent)',
        'status': 'PENDING_HUMAN_REVIEW - internal E2A Basketball IQ evaluation items; AUTO_VALIDATED = answer checked against '
                  'master play data or narration, NOT a coach approval',
        'disclaimer': 'E2A Basketball IQ Certifications are internal E2A evaluations of demonstrated knowledge. They are not '
                      'official titles, federation licences or third-party accreditations.',
        'levels': lib.LEVELS,
        'competencies': sources.COMPETENCIES,
        'competency_source': ('CMP-* = assess blueprint competencies (provisional); academy_competencies = academy.json '
                              'competencies (lesson competencies at the item level, else CMP2ACADEMY map). Item level >= '
                              'lowest academy level of its lessons. Academy status: %s' % (ACAD['status'] if ACAD else 'academy.json not found')),
        'academy_competencies': ACAD['competencies'] if ACAD else {},
        'proposed_concepts': RULE_CONCEPTS,
        'rulebook': 'FIBA Official Basketball Rules 2024 (article numbers); NBA differences noted per item; text not live-verified',
        'counts': {},
        'questions': bank_q,
    }
    bank['counts'] = counts(bank_q)
    report = {'academy': lib.ACADEMY if ACAD else None,
              'levels_raised_by_knowledge_floor': sorted(i['id'] for i in chosen if i.get('_raised')),
              'candidates': dict(n_cands), 'duplicates_dropped': dropped, 'surplus_not_selected': [i['id'] for i in surplus]}
    if write:
        for f in os.listdir(lib.MEDIA_DIR) if os.path.isdir(lib.MEDIA_DIR) else []:
            if f.endswith('.svg'):
                os.remove(os.path.join(lib.MEDIA_DIR, f))
        for rel, s in svgs.items():
            p = os.path.join(lib.OUT_DIR, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w', encoding='utf-8') as f:
                f.write(s)
        lib.jdump(lib.BANK, bank)
        lib.jdump(os.path.join(lib.OUT_DIR, 'build_report.json'), report)
    return bank, report


def counts(qs):
    c = {'total': len(qs), 'by_level': collections.Counter(q['level'] for q in qs),
         'by_type': collections.Counter(q['type'] for q in qs), 'by_review': collections.Counter(q['review'] for q in qs),
         'by_competency': collections.Counter(q['competency'] for q in qs),
         'by_level_academy_competency': collections.Counter('%s/%s' % (q['level'], c) for q in qs for c in q.get('academy_competencies', [])),
         'by_level_review': collections.Counter('%s/%s' % (q['level'], q['review']) for q in qs),
         'by_level_type': collections.Counter('%s/%s' % (q['level'], q['type']) for q in qs),
         'by_origin': collections.Counter(q['origin']['file'].split(' ')[0] for q in qs),
         'by_difficulty': collections.Counter(str(q['difficulty']) for q in qs)}
    return {k: (dict(sorted(v.items())) if isinstance(v, collections.Counter) else v) for k, v in c.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    bank, rep = build(write=not a.dry_run)
    from learn_assess import validate_bank
    errs, warns = validate_bank.validate(bank, media_root=None if a.dry_run else lib.OUT_DIR)
    import json
    print(json.dumps(bank['counts'], indent=1))
    print('candidates', rep['candidates'], '| duplicates dropped', len(rep['duplicates_dropped']), '| surplus', len(rep['surplus_not_selected']))
    for w in warns[:40]:
        print('WARN', w)
    for e in errs[:80]:
        print('ERROR', e)
    print('validator: %d errors, %d warnings' % (len(errs), len(warns)))
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
