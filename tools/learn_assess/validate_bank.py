#!/usr/bin/env python3
"""Validator for docs/e2a-learn/assessments/bank.json (contract 3, e2a.learn.qbank/v1).

Checks: schema and enums; answer consistency per type; reasons for every option (and their Yes/No agreement with the key);
level / concept / competency coverage; near-duplicates (textsim); ambiguity heuristics; every lesson link resolves to a
real episode id (registry, or planned E2AL-Nxx ids in academy.json); rule questions cite a FIBA article; media files exist
and do not leak the answer; ordering answers match the play marks; diagram geometry answers match the court geometry.

  python3 -I tools/learn_assess/validate_bank.py [bank.json]
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from learn_assess import lib, textsim  # noqa: E402

TYPES = {'mcq', 'multi', 'order', 'hotspot', 'error_spot', 'decision', 'diagram', 'animation'}
REVIEWS = {'AUTO_VALIDATED', 'COACH_REVIEW', 'COACH_APPROVED', 'REJECTED'}
SINGLE = {'mcq', 'hotspot', 'error_spot', 'decision', 'diagram', 'animation'}
REQ = ['id', 'level', 'concepts', 'competency', 'difficulty', 'lessons', 'type', 'stem', 'context', 'media', 'options',
       'explanation', 'source', 'review']
MIN_PER_LEVEL = {'L1': 40, 'L2': 50, 'L3': 60}
MIN_PER_LEVEL_COMPETENCY = 3
BANNED = re.compile(r'\b(all|none) of the above\b', re.I)
ORDER_MIN_GAP = 0.2


def valid_episode_ids():
    ids = lib.episode_ids()
    if os.path.exists(lib.ACADEMY):
        try:
            ids |= {l['id'] for l in lib.jload(lib.ACADEMY).get('lessons', [])}
        except Exception:
            pass
    return ids


def academy_lessons():
    if os.path.exists(lib.ACADEMY):
        try:
            return {l['id']: l for l in lib.jload(lib.ACADEMY).get('lessons', [])}
        except Exception:
            return {}
    return {}


def validate(bank, media_root=None, check_dups=True):
    E, W = [], []
    if bank.get('schema') != 'e2a.learn.qbank/v1':
        E.append('schema must be e2a.learn.qbank/v1')
    qs = bank.get('questions') or []
    concepts = lib.concept_ids() | set((bank.get('proposed_concepts') or {}).keys())
    comps = set((bank.get('competencies') or {}).keys())
    eps = valid_episode_ids()
    seen = set()
    for q in qs:
        qid = q.get('id', '?')
        for k in REQ:
            if k not in q:
                E.append('%s: missing field %s' % (qid, k))
        if any(k not in q for k in REQ):
            continue
        if qid in seen:
            E.append('%s: duplicate id' % qid)
        seen.add(qid)
        if q['level'] not in lib.LEVELS:
            E.append('%s: bad level %r' % (qid, q['level']))
        if q['type'] not in TYPES:
            E.append('%s: bad type %r' % (qid, q['type']))
        if not isinstance(q['difficulty'], int) or not 1 <= q['difficulty'] <= 5:
            E.append('%s: difficulty must be an int 1..5' % qid)
        if q['review'] not in REVIEWS:
            E.append('%s: bad review %r' % (qid, q['review']))
        if q['review'] == 'AUTO_VALIDATED' and not q.get('review_basis'):
            E.append('%s: AUTO_VALIDATED needs a review_basis' % qid)
        if q['competency'] not in comps:
            E.append('%s: unknown competency %s' % (qid, q['competency']))
        if not q['concepts']:
            E.append('%s: no concept' % qid)
        for c in q['concepts']:
            if c not in concepts:
                E.append('%s: unknown concept %s' % (qid, c))
        if not q['stem'].strip() or not q['explanation'].strip() or not q['source'].strip():
            E.append('%s: empty stem/explanation/source' % qid)
        # ------------------------------------------------------------ lessons + rules
        is_rule = any(c.startswith('rules-') for c in q['concepts'])
        for l in q['lessons']:
            if l not in eps:
                E.append('%s: lesson %s does not resolve to a real episode id' % (qid, l))
        if not q['lessons'] and not is_rule:
            E.append('%s: no related lesson' % qid)
        if is_rule:
            fiba = (q.get('rule') or {}).get('fiba', '')
            if not re.search(r'Art\. ?\d+', fiba):
                E.append('%s: rule question without a FIBA article citation' % qid)
            if 'nba' not in (q.get('rule') or {}):
                W.append('%s: rule question without an NBA note' % qid)
        for r in q.get('lesson_refs', []):
            if r.get('episode') and r['episode'] not in eps:
                E.append('%s: lesson_ref %s unknown' % (qid, r['episode']))
        # ------------------------------------------------------------ options / answers
        opts = q['options']
        oids = [o.get('id') for o in opts]
        if len(set(oids)) != len(oids):
            E.append('%s: duplicate option ids' % qid)
        nc = sum(1 for o in opts if o.get('correct'))
        if q['type'] in SINGLE:
            if not 2 <= len(opts) <= 6:
                E.append('%s: %d options' % (qid, len(opts)))
            if nc != 1:
                E.append('%s: %s needs exactly one correct option (has %d)' % (qid, q['type'], nc))
        elif q['type'] == 'multi':
            if nc < 2 or nc == len(opts):
                E.append('%s: multi needs >= 2 correct and >= 1 wrong option (has %d/%d)' % (qid, nc, len(opts)))
        elif q['type'] == 'order':
            pos = sorted(o.get('position', 0) for o in opts)
            if pos != list(range(1, len(opts) + 1)) or len(opts) < 3:
                E.append('%s: order positions must be 1..n (n >= 3)' % qid)
        for o in opts:
            if not (o.get('text') or '').strip():
                E.append('%s/%s: empty option text' % (qid, o.get('id')))
            why = (o.get('why') or '').strip()
            if not why:
                E.append('%s/%s: option without a reason (why)' % (qid, o.get('id')))
            elif q['type'] != 'order':
                if o.get('correct') and re.match(r'^(No|Not|Wrong)\b', why):
                    E.append('%s/%s: correct option but its reason says "%s"' % (qid, o['id'], why[:30]))
                if not o.get('correct') and re.match(r'^(Yes|Correct|Right)\b', why):
                    E.append('%s/%s: wrong option but its reason says "%s"' % (qid, o['id'], why[:30]))
            if BANNED.search(o.get('text', '')):
                E.append('%s: "all/none of the above" options are not allowed' % qid)
        # ------------------------------------------------------------ ambiguity heuristics
        texts = [o.get('text', '') for o in opts]
        for i in range(len(texts)):
            for j in range(i + 1, len(texts)):
                if textsim.cosine(texts[i], texts[j]) > 0.9 and textsim.tokens(texts[i]) and q['type'] != 'order':
                    E.append('%s: options %s and %s are near-identical' % (qid, opts[i]['id'], opts[j]['id']))
        if q['type'] in SINGLE and len(opts) >= 3:
            lens = [len(t) for t in texts]
            corr = [len(o['text']) for o in opts if o.get('correct')][:1]
            others = [len(o['text']) for o in opts if not o.get('correct')]
            if corr and others and corr[0] > 2.6 * max(others):
                W.append('%s: correct option is much longer than every distractor (length cue)' % qid)
        if re.search(r'\bnot\b', q['stem']) and re.search(r'\bwhich\b.*\bnot\b', q['stem'], re.I) and 'NOT' not in q['stem']:
            W.append('%s: negative stem should write NOT in capitals' % qid)
        if q['type'] == 'multi' and not re.search(r'(select|choose|tap)\s+(every|all|each)', q['stem'], re.I):
            E.append('%s: multi-select stem must say "Select EVERY/ALL"' % qid)
        # ------------------------------------------------------------ media
        m = q['media']
        if m.get('kind') not in ('svg', 'situation', 'none'):
            E.append('%s: media.kind must be svg|situation|none' % qid)
        if m.get('kind') == 'situation':
            ref = m.get('play') or ''
            kind, _, pid = ref.partition(':')
            if kind == 'iq' and pid not in lib.iq_data()['plays']:
                E.append('%s: IQ play %s not found' % (qid, pid))
            if kind == 'tac' and lib.tactical_play(pid) is None:
                E.append('%s: play file %s not found' % (qid, pid))
            if kind in ('iq', 'tac') and m.get('t') is not None and not (0 <= m['t'] <= lib.play_duration(ref) + 0.05):
                E.append('%s: media time outside the play' % qid)
        svg_rel = m.get('svg') or (m.get('ref') if m.get('kind') == 'svg' else None)
        if media_root and svg_rel:
            p = os.path.join(media_root, svg_rel)
            if not os.path.exists(p):
                E.append('%s: media file %s missing' % (qid, svg_rel))
            else:
                s = open(p, encoding='utf-8').read()
                for h in m.get('hide', []):
                    if '>%s<' % h[1:] in s and h.startswith('O') and False:
                        pass
                txt = ' '.join(re.findall(r'>([^<]+)<', s))
                if re.search(r'\b(correct|answer|wrong|mistake|best|open man)\b', txt, re.I):
                    E.append('%s: media SVG text may leak the answer' % qid)
                pid = (m.get('play') or '').partition(':')[2]
                if pid and pid in s:
                    E.append('%s: media SVG names the play id %s (answer leak)' % (qid, pid))
                for o in opts:
                    if len(o.get('text', '')) > 12 and o['text'] in txt:
                        E.append('%s: media SVG contains option text' % qid)
        # ------------------------------------------------------------ data-derived answers
        if q['type'] == 'order' and m.get('play', '').startswith('tac:'):
            play = lib.tactical_play(m['play'][4:])
            seq = sorted(opts, key=lambda o: o['position'])
            ts = [play['marks'].get(o.get('mark')) for o in seq]
            if None in ts:
                E.append('%s: order step mark missing in the play' % qid)
            elif not all(b - a >= ORDER_MIN_GAP - 1e-6 for a, b in zip(ts, ts[1:])):
                E.append('%s: order steps not separated by >= %.1f s in the play (ambiguous order)' % (qid, ORDER_MIN_GAP))
        if q.get('geom') == 'three_point':
            spots = {s[0]: (s[1], s[2]) for s in m.get('spots', [])}
            for o in opts:
                lab = re.match(r'Spot ([A-D])', o['text'])
                if lab and lab.group(1) in spots:
                    x, y = spots[lab.group(1)]
                    three = (abs(x) > 6.6 and y < 1.575 + math.sqrt(6.75 ** 2 - 6.6 ** 2)) or math.dist((x, y), (0, 1.575)) > 6.75
                    if three != bool(o['correct']):
                        E.append('%s: spot %s geometry says %s points' % (qid, lab.group(1), 3 if three else 2))
    # ---------------------------------------------------------------- coverage
    # academy reconciliation: knowledge floor + academy competencies must exist
    acad = academy_lessons()
    acomp = set((bank.get('academy_competencies') or {}).keys())
    order = list(lib.LEVELS)
    for q in qs:
        lv = [acad[l]['level'] for l in q.get('lessons', []) if l in acad]
        if lv and q.get('level') in order and order.index(q['level']) < order.index(min(lv)):
            E.append('%s: level %s below the academy level of its lessons (%s)' % (q.get('id'), q['level'], min(lv)))
        for c in q.get('academy_competencies', []):
            if acomp and c not in acomp:
                E.append('%s: unknown academy competency %s' % (q.get('id'), c))
            elif not c.startswith(str(q.get('level')) + '-'):
                E.append('%s: academy competency %s is not of level %s' % (q.get('id'), c, q.get('level')))
    by_lv = {lv: [q for q in qs if q.get('level') == lv] for lv in lib.LEVELS}
    for lv, n in MIN_PER_LEVEL.items():
        if len(by_lv[lv]) < n:
            E.append('level %s has %d items (< %d)' % (lv, len(by_lv[lv]), n))
    for lv, items in by_lv.items():
        cc = {}
        for q in items:
            cc[q['competency']] = cc.get(q['competency'], 0) + 1
        for c in comps:
            if cc.get(c, 0) < MIN_PER_LEVEL_COMPETENCY:
                W.append('level %s: competency %s has %d items (< %d)' % (lv, c, cc.get(c, 0), MIN_PER_LEVEL_COMPETENCY))
    used = {c for q in qs for c in q.get('concepts', [])}
    for c in sorted(lib.concept_ids() - used):
        W.append('concept %s has no item' % c)
    if check_dups:
        for a, b, why, s in textsim.find_duplicates([q for q in qs if 'stem' in q]):
            E.append('near-duplicate: %s ~ %s (%s)' % (a, b, why))
    return E, W


def main():
    p = sys.argv[1] if len(sys.argv) > 1 else lib.BANK
    bank = lib.jload(p)
    E, W = validate(bank, media_root=os.path.dirname(os.path.abspath(p)))
    for w in W:
        print('WARN ', w)
    for e in E:
        print('ERROR', e)
    print('validate_bank: %d questions, %d errors, %d warnings -> %s' % (len(bank.get('questions', [])), len(E), len(W),
                                                                          'PASS' if not E else 'FAIL'))
    return 1 if E else 0


if __name__ == '__main__':
    sys.exit(main())
