"""Import existing assessment material into bank-format candidates (contract 3: e2a.learn.qbank/v1).

Sources (all read-only):
  IQ V03   interactive/learn-iq/scenarios.json  - 110 situations from real master plays (answers computed from tracks)
  LAB      /home/user/wt/_lab/tools/lab/learnlab/items.json - 81 visual items from validated plays (Innovation Lab S2)
  LESSONS  docs/e2a-learn/pilot-resources/out/lessons.json quizzes (170) + docs/e2a-learn/content/assessments.json (160,
           18 of them new) - text items; only the ones re-authored in authored.py (per-option reasons) enter the bank
Every candidate keeps `origin` (source file + source id) so the bank is traceable.
"""
import math
import re

from . import lib

# ---------------------------------------------------------------------------------------- concept map (to the 35 ids)
TAG2CONCEPT = {
    'zone-offense': 'zone-attack-principles', 'skip-pass': 'zone-attack-principles', 'high-post': 'zone-attack-principles',
    'overload': 'zone-attack-principles', 'passing': 'spacing-drive-kick', 'spacing': 'spacing-drive-kick',
    'drive-and-kick': 'spacing-drive-kick', 'help-defense': 'help-rotation', 'rotations': 'help-rotation',
    'communication': 'help-rotation', 'pnr-coverage': 'pnr-coverages', 'pnr-drop': 'pnr-coverages',
    'pnr-hedge': 'pnr-coverages', 'pnr-level': 'pnr-coverages', 'pnr-ice': 'pnr-coverages', 'pnr-blitz': 'pnr-coverages',
    'pnr-switch': 'pnr-coverages', 'switching': 'scram-switch', 'closeouts': 'closeouts', 'screens': 'off-ball-screens-offense',
    'pnr-reads': 'pnr-offense-reads', 'short-roll': 'short-roll', 'zone-defense': 'zone-defense-principles',
    'press-break': 'press-break-principles', 'press-defense': 'press-traps-rotations', 'dho': 'dho',
    'transition-defense': 'transition-defense', 'off-ball': 'off-ball-cuts', 'backdoor': 'off-ball-cuts',
    'spain-pnr': 'spain-pnr', 'horns': 'horns', 'post-defense': 'post-defense',
    # lab concepts
    'pnr_coverage': 'pnr-coverages', 'help_defense': 'help-rotation', 'spain_pnr': 'spain-pnr', 'staggered_screens': 'stagger-screen',
    'double-drag': 'pnr-offense-reads', 'double-drag-transition': 'pnr-offense-reads', 'blind-pig': 'off-ball-cuts',
    'gortat-screen': 'pnr-offense-reads', 'hammer': 'hammer-action', 'short_roll': 'short-roll',
    'blob-box-screen-the-screener': 'off-ball-screens-offense', 'flex-action': 'off-ball-screens-offense',
    'spacing_drive_help': 'spacing-drive-kick', 'pistol': 'dho', 'elevator': 'elevator-screen',
    'ram-spain-pnr-skip': 'spain-pnr', 'flare': 'off-ball-screens-offense', 'stack-pick-and-roll': 'pnr-offense-reads',
    'e2a-originals-triangle': 'off-ball-cuts', 'zero-cut': 'off-ball-cuts', 'slip-vs-hedge': 'pnr-offense-reads',
    'iverson_cut': 'iverson-cut', 'shallow_cut': 'off-ball-cuts', 'nail_help': 'help-rotation', 'zoom': 'dho',
}

# provisional competencies (reconciled with academy.json when it is published; see build_bank.reconcile_academy)
COMPETENCIES = {
    'CMP-READ': 'Read the defense and decide with the ball',
    'CMP-SPACE': 'Spacing and off-ball movement',
    'CMP-ACTIONS': 'Team offense actions (screens, pick and roll, sets)',
    'CMP-ZONE': 'Attacking zones and pressure',
    'CMP-DEF': 'Individual and help defense',
    'CMP-SYSTEMS': 'Team defense systems (coverages, zones, press, transition)',
    'CMP-RULES': 'Rules of the game (FIBA 2024)',
}
CONCEPT2CMP = {
    'spacing-drive-kick': 'CMP-SPACE', 'off-ball-cuts': 'CMP-SPACE', 'attack-closeouts': 'CMP-READ',
    'off-ball-screens-offense': 'CMP-ACTIONS', 'stagger-screen': 'CMP-ACTIONS', 'elevator-screen': 'CMP-ACTIONS',
    'iverson-cut': 'CMP-ACTIONS', 'hammer-action': 'CMP-ACTIONS', 'horns': 'CMP-ACTIONS', 'dho': 'CMP-ACTIONS',
    'pnr-offense-reads': 'CMP-READ', 'spain-pnr': 'CMP-ACTIONS', 'short-roll': 'CMP-READ',
    'pnr-coverages': 'CMP-SYSTEMS', 'low-man': 'CMP-DEF', 'closeouts': 'CMP-DEF', 'help-rotation': 'CMP-DEF',
    'off-ball-screen-defense': 'CMP-DEF', 'denial-top-lock': 'CMP-DEF', 'post-defense': 'CMP-DEF',
    'scram-switch': 'CMP-SYSTEMS', 'transition-defense': 'CMP-SYSTEMS', 'zone-defense-principles': 'CMP-SYSTEMS',
    'zone-2-3': 'CMP-SYSTEMS', 'zone-3-2': 'CMP-SYSTEMS', 'zone-1-3-1': 'CMP-SYSTEMS', 'zone-1-2-2': 'CMP-SYSTEMS',
    'matchup-zone': 'CMP-SYSTEMS', 'zone-attack-principles': 'CMP-ZONE', 'screening-vs-zone': 'CMP-ZONE',
    'press-diamond': 'CMP-SYSTEMS', 'press-traps-rotations': 'CMP-SYSTEMS', 'press-break-principles': 'CMP-ZONE',
    'trap-escape': 'CMP-ZONE', 'ball-protection': 'CMP-READ',
}
OFFENSE_DECISION_MODES = {'wwyd', 'find', 'pass'}


def concept_rows():
    return {c['id']: c for c in lib.jload(lib.CONCEPTS)['concepts']}


def map_concepts(tags, episode=None):
    rows = concept_rows()
    out = []
    for t in tags:
        c = TAG2CONCEPT.get(t, t)
        if c in rows and c not in out:
            out.append(c)
    # prefer a concept that the episode really teaches (concepts.json episodes) when one of the tags is generic
    if episode:
        taught = [c for c in rows if episode in rows[c]['episodes']]
        hit = [c for c in out if c in taught]
        if hit:
            out = hit + [c for c in out if c not in hit]
        elif taught and not out:
            out = taught[:1]
    return out


def lessons_for(concepts, episode=None):
    rows = concept_rows()
    ids = lib.episode_ids()
    out = [episode] if episode in ids else []
    for c in concepts:
        for e in rows.get(c, {}).get('lessons', []) or rows.get(c, {}).get('episodes', []):
            if e not in out and e in ids:
                out.append(e)
    return out[:3]


# ---------------------------------------------------------------------------------------- chapters (timestamp -> chapter)
_CH = None


def chapter_at(ep, t):
    global _CH
    if _CH is None:
        _CH = lib.jload(lib.CHAPTERS)
    best = None
    for c in _CH.get(ep, []):
        if c['t'] <= t + 0.01:
            best = c
    return best['title'] if best else None


def spot_name(x, y):
    """court zone name as seen on the diagrams (rim at the bottom, x < 0 = left of the diagram)"""
    side = 'left' if x < 0 else 'right'
    d = math.dist((x, y), (0, 1.575))
    if y > 14.2:
        return 'backcourt'
    if abs(x) <= 2.45 and y <= 5.8:
        if y > 4.6:
            return 'high post (%s elbow area)' % side if abs(x) > 1.0 else 'high post / free-throw line'
        if abs(x) > 1.6 and y < 2.6:
            return '%s short corner / low block' % side
        return 'paint'
    if d >= 6.5:
        if y < 2.99:
            return '%s corner' % side
        if abs(x) < 2.2:
            return 'top of the key'
        if abs(x) < 4.6:
            return '%s slot' % side
        return '%s wing' % side
    if y < 2.6:
        return '%s short corner / dunker spot' % side
    if abs(x) < 2.6:
        return 'nail / middle'
    return '%s mid-range (inside the arc)' % side


def pdesc(P, pid):
    x, y = P[pid]
    return '%s (%s)' % (pid, spot_name(x, y))


# ---------------------------------------------------------------------------------------- IQ V03
COVERAGE_TEXT = {
    'drop': ('Drop', 'the screener\'s defender stays deep, between the ball and the rim'),
    'hedge': ('Hedge (show)', 'the big jumps out high to stop the ball, then recovers to the screener'),
    'level': ('At the level', 'the big steps up to the level of the screen and contains, then recovers'),
    'switch': ('Switch', 'the two defenders exchange: the big takes the ball handler, the small takes the screener'),
    'blitz': ('Blitz (trap)', 'both defenders jump the ball handler to take the ball out of his hands'),
    'ice': ('Ice', 'the on-ball defender pushes the ball away from the screen, toward the sideline, and the big sits low'),
}


def _iq_common(q):
    src = q.get('source') or {}
    ep = src.get('episode') or ('E2AL-' + q['episode'])
    t = float(q['t_question'])
    mt = src.get('master_time_s')
    chap = chapter_at(ep, mt) if mt is not None else None
    concepts = map_concepts(q.get('concepts', []), ep)
    s = '%s master narration' % ep
    if mt is not None:
        s += ' at %.1f s' % mt
    if chap:
        s += ' (chapter "%s")' % chap
    if src.get('narration'):
        s += ': "%s"' % src['narration'].strip()
    s += ' | play %s t=%.2f s (answer computed from the play tracks by interactive/learn-iq, V03)' % (q['stem_play'], t)
    return {
        'id': 'Q-IQ-' + q['scenario_id'],
        'concepts': concepts,
        'competency': None,
        'iq_difficulty': q['difficulty'],
        'lessons': lessons_for(concepts, ep),
        'lesson_time': {'episode': ep, 'master_time_s': mt, 'chapter': chap, 'version_note':
                        'master time from the 19 Dec props (pre-20 Dec versions may be shifted a few seconds)'},
        'context': q.get('context') or q.get('situation', ''),
        'media': {'kind': 'situation', 'ref': 'IQV03:' + q['scenario_id'], 'play': 'iq:' + q['stem_play'], 't': t,
                  't_start': float(q.get('t_start', max(0.0, t - 4.0)))},
        'source': s,
        'review': 'AUTO_VALIDATED',
        'review_basis': 'answer computed from / checked against the master play tracks (interactive/learn-iq build, '
                        'selftest 434 corruptions caught); narration quoted from the master',
        'origin': {'file': 'interactive/learn-iq/scenarios.json', 'id': q['scenario_id'], 'mode': q['mode']},
    }


def _opts_from(q):
    out = []
    for n, o in enumerate(q['options']):
        out.append({'id': 'abcdef'[n], 'text': o['label'], 'correct': o.get('grade') == 'best' or bool(o.get('correct')),
                    'why': (o.get('feedback') or '').strip() + (' Measured: ' + '; '.join(o['measured']) + '.' if o.get('measured') else '')})
    return out


def iq_candidates():
    data = lib.iq_data()
    out = []
    for q in data['questions']:
        c = _iq_common(q)
        m = q['mode']
        ref, t = c['media']['play'], c['media']['t']
        P, B, h, _ = lib.frame(ref, t)
        if m in ('wwyd', 'defense', 'coach', 'predict'):
            c['type'] = {'wwyd': 'decision', 'defense': 'decision', 'coach': 'error_spot', 'predict': 'animation'}[m]
            c['stem'] = q['prompt']
            c['options'] = _opts_from(q)
            c['explanation'] = q.get('explanation') or ''
        elif m == 'find':
            holder = q.get('holder')
            ans = q['answer']['player']
            c['type'] = 'hotspot'
            c['stem'] = 'Freeze frame. %s has the ball. Which attacker has the biggest advantage right now?' % holder
            opts = []
            rows = sorted(q['openness'], key=lambda r: r['id'])
            for n, r in enumerate(rows):
                ok = r['id'] == ans
                opts.append({'id': 'abcde'[n], 'target': r['id'], 'text': pdesc(P, r['id']), 'correct': ok,
                             'why': ('Yes. ' if ok else 'No. ') + '%s: nearest defender %s at %.1f m.' % (r['id'], r['by'], r['nearest'])
                             + (' Clearly the most open (next best %.1f m less).' % (r['nearest'] - sorted(x['nearest'] for x in rows)[-2]) if ok else '')})
            c['options'] = opts
            c['explanation'] = q.get('explanation', '')
        elif m == 'pass':
            passer = q['passer']
            rec = sorted(q['receivers'], key=lambda r: r['id'])
            viable = [r for r in rec if r['viable']]
            c['options'] = []
            multi = len(viable) >= 2
            for n, r in enumerate(rec):
                if multi:
                    ok = r['viable']
                else:
                    ok = r['grade'] == 'best'
                if r['viable']:
                    why = 'Lane open: %.2f m clear of the nearest defender (%s), receiver free by %.1f m.' % (r['clear'], r['by'], r['open'])
                    if r['grade'] == 'best':
                        why += ' This is the pass the play makes.'
                    elif r.get('feedback'):
                        why += ' ' + r['feedback'].split('. ', 1)[-1]
                else:
                    why = 'Closed: %s is %.2f m from the passing line (needs >= 1.0 m) or the receiver is covered (%.1f m).' % (r['by'], r['clear'], r['open'])
                c['options'].append({'id': 'abcde'[n], 'target': r['id'], 'text': 'Pass to ' + pdesc(P, r['id']),
                                     'correct': ok, 'why': ('Yes. ' if ok else 'No. ') + why})
            if multi:
                c['type'] = 'multi'
                c['stem'] = '%s has the ball. Select EVERY teammate he can pass to right now (open lane and open receiver).' % passer
                best = [r['id'] for r in rec if r['grade'] == 'best']
                c['explanation'] = (q.get('explanation', '') + ' Several lanes are open; the play passes to %s.' % ', '.join(best)).strip()
            else:
                c['type'] = 'hotspot'
                c['stem'] = '%s has the ball. Tap the teammate you pass to.' % passer
                c['explanation'] = q.get('explanation', '')
            c['rule'] = 'lane viable = no defender within 1.0 m of the pass segment (first/last 1.6 m ignored) and receiver >= 1.2 m from his nearest defender'
        elif m == 'pnr':
            cov = q['coverage']
            others = [k for k in ['drop', 'hedge', 'level', 'switch', 'blitz', 'ice'] if k != cov]
            # deterministic choice of 3 distractors: rotate by item index for variety
            k0 = sum(map(ord, q['scenario_id'])) % len(others)
            dis = (others[k0:] + others[:k0])[:3]
            names = sorted([cov] + dis)
            c['type'] = 'diagram'
            c['stem'] = 'Ball screen. Which coverage is the defense playing?'
            c['context'] = q.get('context', '')
            meas = q.get('measures', {})
            opts = []
            for n, k in enumerate(names):
                nm, d = COVERAGE_TEXT[k]
                ok = k == cov
                opts.append({'id': 'abcd'[n], 'text': nm, 'correct': ok,
                             'why': ('Yes. ' if ok else 'No. ') + '%s means %s. ' % (nm, d) +
                             ('That is what the tracks show.' if ok else 'The tracks show %s instead.' % COVERAGE_TEXT[cov][0].lower())})
            c['options'] = opts
            c['explanation'] = q.get('explanation', '')
            c['measured'] = {k: v for k, v in meas.items() if not isinstance(v, dict)}
        elif m == 'spacing':
            sp = _spacing_item(q, P, B)
            if sp is None:
                continue   # not enough clearly worse spots: no unambiguous item
            c.update(sp)
        else:
            continue
        c['stem'] = c['stem'].strip()
        out.append(c)
    return out


STD_SPOTS = [(-6.7, 1.3), (6.7, 1.3), (-5.0, 6.9), (5.0, 6.9), (-2.6, 8.7), (2.6, 8.7), (0.0, 9.0), (-3.4, 1.2),
             (3.4, 1.2), (-1.6, 5.6), (1.6, 5.6), (-2.0, 2.0), (2.0, 2.0), (0.0, 4.2), (-4.2, 4.4), (4.2, 4.4)]


def _spacing_item(q, P, B):
    mv = q['movers'][0]
    fixed = dict(q['fixed'])
    for m2 in q['movers'][1:]:
        fixed[m2['id']] = tuple(m2['ref'])
    ref = tuple(mv['ref'])

    def metric(spot):
        pts = list(fixed.values()) + [spot]
        return lib.iq_lib.spacing_metric(pts)
    m_ref = metric(ref)
    cands = [tuple(mv['start'])] + STD_SPOTS
    chosen = []
    for margin in (0.4, 0.2):
        for s in cands:
            if len(chosen) == 3:
                break
            if s in chosen or math.dist(s, ref) < 2.2 or any(math.dist(s, c) < 2.2 for c in chosen):
                continue
            if any(math.dist(s, v) < 1.8 for v in fixed.values()):
                continue   # a spot already occupied by a teammate is a trivial distractor
            if metric(s) <= m_ref - margin:
                chosen.append(s)
    if len(chosen) < 2:
        return None
    # deterministic but item-specific letter order (sorting by position would always put the corner last)
    import hashlib
    spots = sorted([ref] + chosen, key=lambda s: hashlib.md5(('%s%.2f%.2f' % (q['scenario_id'], s[0], s[1])).encode()).hexdigest())
    letters = 'ABCD'
    opts = []
    for n, s in enumerate(spots):
        ok = s == ref
        crowd = min(((math.dist(s, v), k) for k, v in fixed.items()), default=(9, '-'))
        why = 'Spot %s (%s): team spacing %.2f m (mean distance to the nearest teammate)' % (letters[n], spot_name(*s), metric(s))
        why += '; that matches the play\'s own spot.' if ok else '; %s is only %.1f m away, so one defender can guard two.' % (crowd[1], crowd[0]) \
            if crowd[0] < 3.0 else '; worse than the play\'s spot (%.2f m).' % m_ref
        opts.append({'id': letters[n].lower(), 'text': 'Spot %s - %s' % (letters[n], spot_name(*s)), 'correct': ok,
                     'why': ('Yes. ' if ok else 'No. ') + why, 'xy': [round(s[0], 2), round(s[1], 2)]})
    extra = '' if len(q['movers']) == 1 else ' (%s is already shown in its correct spot)' % ', '.join(m['id'] for m in q['movers'][1:])
    return {'type': 'hotspot',
            'stem': 'Where should %s stand? Pick the spot that gives the best spacing%s.' % (mv['id'], extra),
            'context': q.get('context', ''),
            'options': opts, 'explanation': q.get('explanation', ''),
            'spots': [[letters[n], s[0], s[1]] for n, s in enumerate(spots)],
            'hide_players': [mv['id']],
            'fixed_override': {k: list(v) for k, v in fixed.items()},
            'measured': {'reference_spacing_m': m_ref}}


# ---------------------------------------------------------------------------------------- Innovation Lab items
KIND2TYPE = {'read': 'decision', 'who_left': 'hotspot', 'coach_eye': 'error_spot', 'coverage': 'diagram',
             'who_open': 'hotspot', 'wrong_right': 'error_spot', 'def_read': 'decision'}
LAB_LEVEL = {'foundation': 'L1', 'intermediate': 'L2', 'advanced': 'L3'}


# Review V005 (TEAM J) answer-ambiguity fixes, applied at import (the Innovation Lab file is read-only).
# LL-W002: at the freeze (t=2.77 s) TWO defenders are away from their man: X3 (3.07 m, tagging the roll) and X4
# (4.77 m from O4, but 0.7 m from the ball handler O1: he is showing on the second drag screen). The old stem
# "One defender has left his man to help. Who?" made X4 defensible, and X4's feedback quoted a larger distance than the
# key. The stem now names the help on the roll, and X4's feedback explains why he is not the answer.
LAB_FIXES = {
    'LL-W002-ddtr-b-skip': {
        'stem': 'Freeze the play. O1 has the ball. One defender has left his man to tag the roller. Who?',
        'why': {
            'X4 (guards O4)': 'No. X4 is 4.8 m from O4, but he is on the ball handler (0.7 m from O1), showing on the '
                              'second drag screen: that is screen coverage, not the help on the roll.',
        },
    },
}


def _clean_fb(s):
    s = re.sub(r';?\s*VI role: [a-z\-]+\.?', '.', s or '')
    s = s.replace('..', '.').strip()
    return s


def lab_candidates():
    items = lib.jload(lib.LAB_ITEMS)['items']
    out = []
    for it in items:
        sit = it['situation']
        pid = sit['play']
        if lib.tactical_play(pid) is None:
            continue
        ll = it.get('linked_learn') or {}
        ep = ll.get('e2al')
        concepts = map_concepts([it['concept']], ep)
        flags = it.get('flags', [])
        auto = it.get('status') == 'AUTO_AGREE' and 'SOURCE_LAB_BOARD' not in flags and 'COACH_JUDGEMENT' not in flags
        play = lib.tactical_play(pid)
        t = float(sit.get('freeze_t', sit['t']))
        if it['kind'] in ('coach_eye', 'wrong_right'):
            t = float(sit['freeze_t'])
        opts = []
        for n, o in enumerate(it['options']):
            opts.append({'id': 'abcd'[n], 'text': o['label'], 'correct': bool(o['correct']), 'why': _clean_fb(o['feedback']),
                         **({'target': o['act']} if it['kind'] in ('who_left', 'who_open') else {})})
        # coach-eye distractors that say only "that is another lesson clip" get a real reason
        for o in opts:
            if o['why'].startswith('That is another lesson clip'):
                o['why'] = 'No. That mistake belongs to a different clip of the same lesson; in this clip it does not happen.'
            if o['why'] == 'Yes.':
                o['why'] = 'Yes. This is the mistake the clip shows.'
        fix = LAB_FIXES.get(it['id'])
        if fix:
            for o in opts:
                if o['text'] in fix.get('why', {}):
                    o['why'] = fix['why'][o['text']]
        src = 'play %s (%s), t=%.2f s; validated by template/scripts/test-play.mts' % (pid, play.get('title', ''), t)
        if ep:
            src = '%s (%s lesson) | ' % (ep, ll.get('link', 'related')) + src
        c = {
            'id': 'Q-LAB-' + it['id'],
            'type': KIND2TYPE[it['kind']],
            'lab_level': LAB_LEVEL[it['level']],
            'concepts': concepts,
            'competency': None,
            'lessons': lessons_for(concepts, ep),
            'stem': (fix or {}).get('stem', it['prompt']),
            'context': (play.get('title') or '').split(':')[0] if it['kind'] not in ('coach_eye', 'wrong_right') else '',
            'media': {'kind': 'situation', 'ref': 'LAB:' + it['id'], 'play': 'tac:' + pid, 't': t,
                      't_start': float(sit.get('clip_from', 0.0))},
            'options': opts,
            'explanation': _clean_fb(it.get('justification', '')),
            'source': src,
            'review': 'AUTO_VALIDATED' if auto else 'COACH_REVIEW',
            'review_basis': ('answer = what the validated play does; decision model and visual-intelligence checks agree'
                             if auto else 'flags: ' + ', '.join(flags or ['lab status ' + it.get('status', '?')])),
            'origin': {'file': 'innovation-lab tools/lab/learnlab/items.json (branch claude/project-thread-r27ykq)', 'id': it['id'],
                       'kind': it['kind']},
        }
        # the play title of coach_eye items names the mistake: never show it as context
        out.append(c)
    return out
