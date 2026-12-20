"""E2A Learn Basketball IQ V03: the eight modes. build() turns a spec into a trainer item, verify() re-checks a built item
against the real play (the selftest corrupts built items and requires verify() to catch every corruption).

Modes
  wwyd      What Would You Do?      choice; options carry data predicates (best/acceptable all true, wrong >= 1 false)
  find      Find the Advantage      tap the court; answer = most open attacker by nearest-defender distance
  defense   Defensive Reaction      choice of rotation; predicates check what the defence really does next
  pnr       Read the Pick and Roll  coverage read from geometry (classify_coverage) + optional follow-up read
  pass      Passing Vision          tap a teammate; viability of every lane computed (iq_lib.PASS_LANE_CLEAR)
  spacing   Spacing Challenge       drag 1-2 attackers; reference = the play's own positions, score = measured spacing
  coach     Coach Mode              identify the mistake in a master's mistake play; predicates on the tracks
  predict   Predict the Play        what really happens next; predicates on the next events
"""
import copy, math
import iq_lib as L

MODES = ['wwyd', 'find', 'defense', 'pnr', 'pass', 'spacing', 'coach', 'predict']
MODE_TITLES = {'wwyd': 'What Would You Do?', 'find': 'Find the Advantage', 'defense': 'Defensive Reaction',
               'pnr': 'Read the Pick and Roll', 'pass': 'Passing Vision', 'spacing': 'Spacing Challenge',
               'coach': 'Coach Mode', 'predict': 'Predict the Play'}
COVERAGES = ['drop', 'hedge', 'level', 'switch', 'blitz', 'ice']
CHOICE = ('wwyd', 'defense', 'coach', 'predict')
GRADES = ('best', 'acceptable', 'wrong')


def r2(p):
    return [round(p[0], 2), round(p[1], 2)]


def tq_of(spec, play):
    if 't' in spec:
        return round(float(spec['t']), 3)
    return round(L.event_time(play, tuple(spec['at'])) - spec.get('before', 0.0), 3)


# ---------------------------------------------------------------- choice modes
def verify_choice(item, play, tq, prefix=''):
    errs = []
    opts = item['options']
    if len(opts) < 3:
        errs.append(prefix + 'needs at least 3 options')
    if len({o['label'] for o in opts}) != len(opts):
        errs.append(prefix + 'duplicate option labels')
    if not any(o['grade'] == 'best' for o in opts):
        errs.append(prefix + 'no best option')
    for o in opts:
        if o['grade'] not in GRADES:
            errs.append(prefix + f'{o["id"]}: bad grade {o["grade"]}')
            continue
        if not o.get('check'):
            errs.append(prefix + f'{o["id"]}: option without a data check')
            continue
        ok, res = L.check_all(play, o['check'], tq)
        o['measured'] = [m for _, _, m in res]
        if o['grade'] in ('best', 'acceptable') and not ok:
            bad = [m for _, k, m in res if not k]
            errs.append(prefix + f'{o["id"]} ({o["grade"]}) is not supported by the play: {bad}')
        if o['grade'] == 'wrong' and ok:
            errs.append(prefix + f'{o["id"]} is marked wrong but every check holds in the play: {o["measured"]}')
        if o['grade'] == 'acceptable' and not o.get('condition'):
            errs.append(prefix + f'{o["id"]}: acceptable option needs the condition that makes it preferable')
        o['correct'] = o['grade'] == 'best'
    return errs


def corrupt_choice(item, key='options'):
    out = []
    for k, o in enumerate(item[key]):
        if o['grade'] == 'wrong':
            f = copy.deepcopy(item); f[key][k]['grade'] = 'best'; out.append((f'{o["id"]}:wrong->best', f))
        if o['grade'] == 'best':
            f = copy.deepcopy(item); f[key][k]['grade'] = 'wrong'; out.append((f'{o["id"]}:best->wrong', f))
    return out


# ---------------------------------------------------------------- find the advantage
def build_find(spec, play, tq):
    h = L.holder(play, tq)
    op = L.openness(play, tq, exclude=(h,) if h else ())
    top = op[0]
    return {'holder': h, 'answer': {'player': spec['expect'], 'xy': r2(L.P(play, spec['expect'], tq)),
                                    'tolerance': L.FIND_TOLERANCE},
            'openness': [{'id': o, 'nearest': d, 'by': w, 'xy': r2(L.P(play, o, tq)), 'def_xy': r2(L.P(play, w, tq))}
                         for d, o, w in op]}


def verify_find(item, play, tq):
    errs = []
    h = L.holder(play, tq)
    op = L.openness(play, tq, exclude=(h,) if h else ())
    exp = item['answer']['player']
    if op[0][1] != exp:
        errs.append(f'most open attacker is {op[0][1]} ({op[0][0]} m), not {exp}')
    if op[0][0] - op[1][0] < L.FIND_MARGIN:
        errs.append(f'ambiguous: {op[0][1]} {op[0][0]} m vs {op[1][1]} {op[1][0]} m (margin < {L.FIND_MARGIN})')
    if math.dist(item['answer']['xy'], L.P(play, exp, tq)) > 0.05:
        errs.append('answer zone is not at the open player')
    if item.get('confirm_next', True):
        o = L.outcome_after(play, tq)
        if not (o and o[0] == 'pass' and o[2] == exp):
            errs.append(f'the play does not find {exp} next ({o[:3] if o else None})')
    return errs


def corrupt_find(item, play):
    out = []
    for o in item['openness']:
        if o['id'] != item['answer']['player']:
            f = copy.deepcopy(item); f['answer']['player'] = o['id']; f['answer']['xy'] = o['xy']
            out.append((f'answer->{o["id"]}', f))
    f = copy.deepcopy(item); f['answer']['xy'] = [f['answer']['xy'][0] + 3.0, f['answer']['xy'][1]]
    out.append(('zone shifted 3 m', f))
    return out


# ---------------------------------------------------------------- passing vision
def build_pass(spec, play, tq):
    h = L.holder(play, tq)
    rec = []
    for o in L.offense(play):
        if o == h:
            continue
        c, w, op, v = L.lane(play, h, o, tq)
        rec.append({'id': o, 'clear': c, 'by': w, 'by_xy': r2(L.P(play, w, tq)), 'open': op, 'viable': v,
                    'xy': r2(L.P(play, o, tq))})
    for r in rec:
        r['grade'] = 'best' if r['id'] == spec['expect'] else ('acceptable' if r['viable'] else 'wrong')
        r['feedback'] = spec.get('notes', {}).get(r['id'], '')
        if r['grade'] == 'acceptable' and not r['feedback']:
            r['feedback'] = (f'The lane is open ({r["clear"]} m clear, nearest defender to {r["id"]} at {r["open"]} m). '
                             f'Acceptable; {spec.get("acceptable_condition", "the read in the play is better because it punishes the help")}.')
    return {'passer': h, 'receivers': rec, 'lane_rule': {'clear_m': L.PASS_LANE_CLEAR, 'skip_end_m': L.PASS_LANE_SKIP_END,
                                                        'receiver_open_m': L.PASS_RECEIVER_OPEN}}


def verify_pass(item, play, tq):
    errs = []
    h = L.holder(play, tq)
    if item['passer'] != h:
        errs.append(f'passer {item["passer"]} does not hold the ball ({h})')
    o = L.outcome_after(play, tq)
    best = [r for r in item['receivers'] if r['grade'] == 'best']
    if len(best) != 1:
        errs.append('passing vision needs exactly one best receiver (the play\'s own pass)')
    elif not (o and o[0] == 'pass' and o[1] == h and o[2] == best[0]['id']):
        errs.append(f'best receiver {best[0]["id"]} is not where the play passes ({o[:3] if o else None})')
    for r in item['receivers']:
        c, w, op, v = L.lane(play, h, r['id'], tq)
        if v != r['viable'] or abs(c - r['clear']) > 0.02:
            errs.append(f'lane to {r["id"]} recomputed {c} m viable={v}, item says {r["clear"]} viable={r["viable"]}')
        if r['grade'] in ('best', 'acceptable') and not v:
            errs.append(f'{r["id"]} graded {r["grade"]} but the lane is not viable ({c} m, receiver {op} m)')
        if r['grade'] == 'wrong' and v:
            errs.append(f'{r["id"]} graded wrong but the lane is viable')
    if not any(not r['viable'] for r in item['receivers']):
        errs.append('every lane is open: no decision to make')
    return errs


def corrupt_pass(item, play):
    out = []
    for k, r in enumerate(item['receivers']):
        if r['grade'] != 'best':
            f = copy.deepcopy(item)
            for j, rr in enumerate(f['receivers']):
                rr['grade'] = 'best' if j == k else ('acceptable' if rr['viable'] else 'wrong')
            out.append((f'best->{r["id"]}', f))
        if r['grade'] == 'wrong':
            f = copy.deepcopy(item); f['receivers'][k]['grade'] = 'acceptable'; out.append((f'{r["id"]}:wrong->acceptable', f))
            f = copy.deepcopy(item); f['receivers'][k]['viable'] = True; f['receivers'][k]['grade'] = 'acceptable'
            out.append((f'{r["id"]}:claim viable', f))
    return out


# ---------------------------------------------------------------- spacing challenge
def build_spacing(spec, play, tq):
    h = L.holder(play, tq)
    bxy = L.P(play, h, tq)
    movers = []
    for m in spec['movers']:
        ref = L.P(play, m, tq)
        if m in spec.get('start', {}):
            st = spec['start'][m]
        else:
            st = (ref[0] + 0.6 * (bxy[0] - ref[0]), ref[1] + 0.6 * (bxy[1] - ref[1]))
        movers.append({'id': m, 'start': r2(st), 'ref': r2(ref)})
    others = {o: r2(L.P(play, o, tq)) for o in L.offense(play) if o not in spec['movers']}
    ref_pts = list(others.values()) + [m['ref'] for m in movers]
    st_pts = list(others.values()) + [m['start'] for m in movers]
    return {'holder': h, 'movers': movers, 'fixed': others, 'ref_metric': L.spacing_metric(ref_pts),
            'start_metric': L.spacing_metric(st_pts), 'good_radius': L.SPACING_GOOD,
            'score_rule': 'score = 60 x position match (full marks within 1.5 m of the reference, 0 beyond 5.5 m) + '
                          '40 x min(1, your spacing / reference spacing); spacing = mean nearest-teammate distance'}


def verify_spacing(item, play, tq):
    errs = []
    for m in item['movers']:
        real = L.P(play, m['id'], tq)
        if math.dist(real, m['ref']) > 0.05:
            errs.append(f'{m["id"]} reference is not the play\'s position ({r2(real)} vs {m["ref"]})')
        if math.dist(m['start'], m['ref']) < 2.5:
            errs.append(f'{m["id"]} starts too close to the reference spot (no task)')
        if not (-7.5 <= m['start'][0] <= 7.5 and 0 <= m['start'][1] <= 14):
            errs.append(f'{m["id"]} start off the half court')
    pts = list(item['fixed'].values()) + [m['ref'] for m in item['movers']]
    rm = L.spacing_metric(pts)
    if abs(rm - item['ref_metric']) > 0.02:
        errs.append(f'reference spacing recomputed {rm}, item says {item["ref_metric"]}')
    if rm < 3.4:
        errs.append(f'reference spacing {rm} m is not a good-spacing reference (< 3.4 m)')
    sm = L.spacing_metric(list(item['fixed'].values()) + [m['start'] for m in item['movers']])
    if sm > rm - 0.8:
        errs.append(f'start spacing {sm} m is not clearly worse than the reference {rm} m')
    return errs


def corrupt_spacing(item, play):
    out = []
    f = copy.deepcopy(item)
    for m in f['movers']:
        m['ref'] = list(m['start'])
    out.append(('reference := start', f))
    f = copy.deepcopy(item); f['movers'][0]['ref'] = [f['movers'][0]['ref'][0] - 2.5, f['movers'][0]['ref'][1] + 1.0]
    out.append(('reference shifted', f))
    f = copy.deepcopy(item); f['ref_metric'] = round(f['ref_metric'] + 1.0, 2)
    out.append(('reference metric inflated', f))
    return out


# ---------------------------------------------------------------- pick and roll read
def pnr_roles(spec, play):
    meta = play['learnMeta'].get('pnr') or {}
    scr = (meta.get('screens') or [{}])[0]
    screener = spec.get('screener') or scr.get('player') or 'O5'
    x1 = spec.get('x1') or scr.get('on') or 'X1'
    man = play['learnMeta'].get('man') or {}
    big = spec.get('big') or next((x for x, o in man.items() if o == screener), 'X5')
    handler = spec.get('handler') or next((o for x, o in man.items() if x == x1), 'O1')
    t_screen = spec.get('t_screen', scr.get('from', play['marks'].get('screen', play['marks'].get('set'))))
    if t_screen is None:
        t_screen = (play['learnMeta'].get('screens') or [{}])[0].get('from')
    return handler, screener, x1, big, t_screen, meta.get('coverage')


def classify(play, handler, screener, x1, big, t_screen):
    return L.classify_coverage(play, handler, screener, x1, big, t_screen)


def build_pnr(spec, play, tq):
    handler, screener, x1, big, t_screen, meta_cov = pnr_roles(spec, play)
    lab, m = classify(play, handler, screener, x1, big, t_screen)
    return {'roles': {'handler': handler, 'screener': screener, 'x1': x1, 'big': big}, 't_screen': t_screen,
            'coverage': spec['expect'], 'coverage_options': COVERAGES, 'measures': m, 'meta_coverage': meta_cov}


def verify_pnr(item, play, tq):
    errs = []
    r = item['roles']
    lab, m = classify(play, r['handler'], r['screener'], r['x1'], r['big'], item['t_screen'])
    if lab != item['coverage']:
        errs.append(f'geometry reads {lab}, item says {item["coverage"]} ({m})')
    if item.get('meta_coverage') and item['meta_coverage'] != item['coverage']:
        errs.append(f'play file says {item["meta_coverage"]}, item says {item["coverage"]}')
    if tq < item['t_screen']:
        errs.append('question before the screen')
    return errs


def corrupt_pnr(item, play):
    out = []
    for c in COVERAGES:
        if c != item['coverage']:
            f = copy.deepcopy(item); f['coverage'] = c; out.append((f'coverage->{c}', f))
    return out


BUILD = {'find': build_find, 'pass': build_pass, 'spacing': build_spacing, 'pnr': build_pnr}
VERIFY = {'find': verify_find, 'pass': verify_pass, 'spacing': verify_spacing, 'pnr': verify_pnr}
CORRUPT = {'find': corrupt_find, 'pass': corrupt_pass, 'spacing': corrupt_spacing, 'pnr': corrupt_pnr}


def build(spec, ep_doc, play):
    tq = tq_of(spec, play)
    mode = spec['mode']
    item = {k: v for k, v in spec.items() if k not in ('at', 'before', 't', 'options', 'follow', 'start', 'movers',
                                                       'expect', 'notes', 'acceptable_condition')}
    item['t_question'] = tq
    item['t_start'] = round(max(0.0, spec.get('t_start', tq - 4.0)), 3)
    mt, txt = L.narration_at(ep_doc, spec['play'], tq)
    item['source'] = {'episode': f'E2AL-{spec["episode"]}', 'play': spec['play'], 't_play': tq,
                      'master_time_s': mt, 'narration': txt}
    if mode in CHOICE:
        item['options'] = copy.deepcopy(spec['options'])
    else:
        item.update(BUILD[mode](spec, play, tq))
    if mode == 'pnr' and spec.get('follow'):
        fo = copy.deepcopy(spec['follow'])
        fo['t_question'] = tq_of(fo, play) if ('at' in fo or 't' in fo) else tq
        fo.pop('at', None); fo.pop('before', None)
        item['follow'] = fo
    return item


def verify(item, play):
    tq = item['t_question']
    mode = item['mode']
    if mode in CHOICE:
        errs = verify_choice(item, play, tq)
    else:
        errs = VERIFY[mode](item, play, tq)
    if mode == 'pnr' and item.get('follow'):
        errs += verify_choice(item['follow'], play, item['follow']['t_question'], prefix='follow: ')
    if not (0 <= tq <= play['duration']):
        errs.append(f't_question {tq} outside the play')
    for k in ('scenario_id', 'situation', 'episode', 'difficulty', 'mode', 'concepts', 'prompt', 'explanation'):
        if not item.get(k):
            errs.append(f'missing field {k}')
    if item.get('difficulty') not in (1, 2, 3):
        errs.append('difficulty must be 1-3')
    return errs


def corruptions(item, play):
    mode = item['mode']
    if mode in CHOICE:
        out = corrupt_choice(item)
    else:
        out = CORRUPT[mode](item, play)
    if mode == 'pnr' and item.get('follow'):
        for name, fo in corrupt_choice(item['follow']):
            f = copy.deepcopy(item); f['follow'] = fo; out.append(('follow ' + name, f))
    return out
