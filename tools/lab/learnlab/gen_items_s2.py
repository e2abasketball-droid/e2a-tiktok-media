#!/usr/bin/env python3
"""E2A Innovation Lab S2 / learn5 (wave 5): NEW visual Basketball IQ items from the clean wave-4 lab plays.

Appends items (ids L5-*) to tools/lab/learnlab/items.json; the 51 wave-1 items are kept byte-for-byte (not regenerated).
Every answer is read from play data, never typed:
  read        reuse of gen_items.build_read (validated ball script; decision_sim v3 + VI checks; flags never hidden)
  who_left    reuse of gen_items.build_who_left (derived from the pass reads)
  who_open    receiver of the holder's next pass; VI separation check (VI_SEP_DISAGREE)
  coverage    the board's own branch (playbook.branch / title); geometric cross-check on the dump (GEOM_DISAGREE)
  wrong_right Last Man pair titles; measured outcome check (O3 separation at the catch, wrong vs right; MEASURE_DISAGREE)
  def_read    what the defender does in the play (tracks measured); COACH_JUDGEMENT where the right defence is a coaching call
Only plays that PASS the engine validator (test-play.mts) are used. Levels come from a difficulty rule (see LEVEL_RULE).

  python3 -I tools/lab/learnlab/gen_items_s2.py        # rewrites items.json (+ items_report.md) with wave-1 + L5 items
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_items as G  # noqa: E402
import s2_kinds as K  # noqa: E402

DS = G.DS
ITEMS = os.path.join(HERE, 'items.json')
SRC_TAG = 'SOURCE_LAB_BOARD'      # informational: the play is a lab board (REVIEW_REQUIRED coach), not a Learn master
LEVEL_RULE = ('foundation = one visible cue, 3 options (shot vs drop, simple pass, plain switch/drop); intermediate = a '
              'coverage-dependent read or a who_left/who_open with 3 options; advanced = second-side reads, a read after a '
              'trap, help/split decisions, hedge/ice; 4 options')

# (play, mark, level, neutral context) - ctx never names the receiver
READS = [
    ('lab-s2-pnr-drop-v33c', 'release', 'foundation', 'Ball screen at the top. The big drops deep.'),
    # trimmed (learn5: weakest checks / duplicate concept, keeps the set at 30): ('lab-board-pnr-switch-or-drop-b', 'release', 'foundation', 'Pick and roll. The big stays back.'),
    ('lab-s2-wing-pnr-drop-tb-v33c', 'release', 'foundation', 'Side ball screen on the wing. The big drops.'),
    ('lab-board-pnr-switch-or-drop-a', '@3.728', 'foundation', 'Pick and roll. The defence switches.'),
    ('lab-s2-flare-v33c', 'pass1', 'foundation', 'Flare screen for the shooter.'),
    # trimmed (learn5: weakest checks / duplicate concept, keeps the set at 30): ('lab-s2-backdoor-text-v33c', 'pass1', 'foundation', 'The wing is overplayed.'),
    ('lab-s2-pnr-switch-v33c', 'pass1', 'intermediate', 'Ball screen at the top. The defence switches.'),
    ('lab-s2-pnr-ice-v33c', 'release', 'intermediate', 'Ball screen at the top. The defence ices it.'),
    ('lab-s2-pnr-blitz-v33c', 'pass1', 'intermediate', 'Ball screen at the top. Two defenders come to the ball.'),
    ('lab-s2-shallow-cut-v33c', 'pass1', 'intermediate', 'Shallow cut, then the ball moves.'),
    ('lab-s2-pnr-blitz-v33c', '@6.055', 'advanced', 'After the trap you catch the short roll in the middle.'),
    ('lab-s2-pnr-low-man-help-out', 'pass1', 'advanced', 'Ball screen, then a drive down the lane line.'),
    # trimmed (learn5: weakest checks / duplicate concept, keeps the set at 30): ('lab-s2-wing-pnr-switch-v33c', 'pass1', 'advanced', 'Side ball screen on the wing. The defence switches.'),
    # trimmed (learn5: weakest checks / duplicate concept, keeps the set at 30): ('lab-s2-split-v33c', '@10.038', 'advanced', 'Post entry, the perimeter players split above the post.'),
]
WHO_LEFT_MAX = 3
# (play, mark, level, ctx)
WHO_OPEN = [
    ('lab-s2-pnr-hedge-v33c', 'pass1', 'intermediate', 'Ball screen at the top, the big jumps out.'),
    ('lab-s2-nail-help-v33c', 'pass1', 'intermediate', 'Drive from the top, the defence helps.'),
    ('lab-s2-zoom-tb-v33c', '@5.94', 'intermediate', 'Zoom action into a hand-off.'),
    ('lab-lm-wrong-v4', 'kick', 'foundation', 'The driver kicks it out against two defenders splitting three shooters.'),
]
# (play, level, handler, screener, ball defender, screener's defender, seconds after the screen to freeze)
COVERAGE = [
    ('lab-board-pnr-switch-or-drop-a', 'foundation', 'O1', 'O5', 'X1', 'X5', 'step2', 2.0),
    ('lab-board-pnr-switch-or-drop-b', 'foundation', 'O1', 'O5', 'X1', 'X5', 'step2', 2.0),
    ('lab-s2-pnr-drop-v33c', 'foundation', 'O1', 'O5', 'X1', 'X5', 'decision', 2.0),
    ('lab-s2-pnr-switch-v33c', 'foundation', 'O1', 'O5', 'X1', 'X5', 'decision', 2.0),
    ('lab-s2-wing-pnr-drop-tb-v33c', 'intermediate', 'O2', 'O4', 'X2', 'X4', 'decision', 2.0),
    ('lab-s2-wing-pnr-switch-v33c', 'intermediate', 'O2', 'O4', 'X2', 'X4', 'decision', 2.0),
    ('lab-s2-pnr-blitz-v33c', 'intermediate', 'O1', 'O5', 'X1', 'X5', 'decision', 2.0),
    ('lab-s2-pnr-hedge-v33c', 'advanced', 'O1', 'O5', 'X1', 'X5', 'decision', 2.0),
    ('lab-s2-pnr-ice-v33c', 'advanced', 'O1', 'O5', 'X1', 'X5', 'decision', 3.0),
]
# coverages whose name a learner can only tell apart from a neighbour by coaching definition (flag COACH_JUDGEMENT)
COVERAGE_JUDGEMENT = {'hedge': 'at the freeze a hedge looks like a trap; blitz is not offered, the call is still a coaching definition',
                      'ice': 'ice vs drop from a top view is a coaching definition (handler pushed sideways); geometric rule is thin'}
N_OPT = G.N_OPTIONS


def base_item(pid, kind, level, t, mark, concept):
    play = G.load_play(pid)
    tp = G.validate_play(pid)
    return play, tp, {
        'id': None, 'kind': kind, 'level': level, 'concept': concept,
        'situation': {'play': pid, 't': round(t, 3), 'mark': mark, 'clip_from': 0.0, 'freeze_t': round(t, 3),
                      'answer_replay': [round(t, 2), round(min(play['duration'], t + 2.0), 2)]},
        'linked_learn': None, 'review': 'REVIEW_REQUIRED (coach)', 'source': 'learn5 (S2 wave 5)'}


def finish(item, play, tp, options, answer_act, flags, evidence, vi=None, extra=None):
    pid = item['situation']['play']
    item['options'] = [dict(o, id=chr(97 + i), correct=o['act'] == answer_act) for i, o in enumerate(options)]
    item['answer'] = next(o['id'] for o in item['options'] if o['correct'])
    item['answer_act'] = answer_act
    item['checks'] = {'play_validator': tp, 'play_sha256': G.sha(os.path.join(G.PLAYS, f'{pid}.json')),
                      'answer_evidence': evidence, 'decision_sim': None, 'vi': vi or {}}
    if extra:
        item['checks'].update(extra)
    flags = list(dict.fromkeys(flags + [SRC_TAG]))
    item['flags'] = flags
    item['status'] = 'COACH_REVIEW' if any(f.endswith('DISAGREE') or f == 'COACH_JUDGEMENT' for f in flags) else 'AUTO_AGREE'
    return item


def concept_for(pid):
    if pid.startswith('lab-lm-'):
        return 'help_defense'
    if 'wing-pnr' in pid or 'pnr' in pid:
        return 'pnr_coverage'
    return pid.replace('lab-s2-', '').replace('-v33c', '').replace('-tb', '').replace('-text', '').replace('-', '_')


# ---------------------------------------------------------------- read (+ who_left)
def build_reads(rejected):
    out = []
    for pid, mark, level, ctx in READS:
        it, vi = G.build_read((pid, mark, level, ctx, None), rejected)
        if not it:
            continue
        it['concept'] = concept_for(pid)
        it['flags'] = list(dict.fromkeys(it['flags'] + [SRC_TAG]))
        it['source'] = 'learn5 (S2 wave 5)'
        out.append((it, vi))
    return out


# ---------------------------------------------------------------- who_open
def build_who_open(spec, rejected):
    pid, mark, level, ctx = spec
    tp = G.validate_play(pid)
    if not tp['ok']:
        rejected.append({'play': pid, 'kind': 'who_open', 'reason': 'validator FAIL'}); return None
    play, frames = DS.cached_dump(pid)
    t_mark = G.mark_t(play, mark)
    t_q = round(t_mark - 0.1, 3)
    fr = DS.frame_at(frames, t_q); h = fr.get('h')
    ev = K.next_pass(play, h, t_mark) if h else None
    if not ev or ev['type'] != 'pass':
        rejected.append({'play': pid, 'kind': 'who_open', 'reason': f'no pass by the holder {h} after {mark}'}); return None
    recv = ev['to']
    vi = G.vi_probe([{'play': pid, 't': fr['t'], 'receiver': recv, 'tCatch': ev['t1']}])[0]
    sep = {s['attacker']: s for s in vi['separation']}
    others = sorted((a for a in sep if a not in (h, recv)), key=lambda a: -sep[a]['d'])   # most open distractors first
    offered = [recv] + others[:N_OPT[level] - 1]
    best = max(offered, key=lambda a: sep[a]['d'])
    flags = [] if best == recv else ['VI_SEP_DISAGREE']
    _, _, item = base_item(pid, 'who_open', level, fr['t'], mark, concept_for(pid))
    z = {k: G.author_side(v) for k, v in vi['zones'].items()}
    item['prompt'] = f"{ctx} Freeze: {h} has the ball. Who is the open player?"
    item['focus'] = [h]
    opts = [{'act': a, 'label': f"{a} ({z.get(a, '?')})",
             'feedback': ('Yes. ' if a == recv else 'Not the open one. ') +
             f"{a}: nearest defender {sep[a]['nearest']} at {sep[a]['d']} m." +
             (f" At the catch his shot window is {vi['atCatch']['receiverShot']['status']}." if a == recv else '')}
            for a in offered]
    item['justification'] = f"The validated play passes to {recv} at {ev['t0']} s (\"{play['title'][:90]}\"); VI separation at the freeze confirms who is free."
    item['visual_explanation'] = {'freeze_t': fr['t'], 'vi_layers': ['advantage', 'lanes'], 'focus': [recv],
                                  'max_overlays': 2, 'then_play_to': round(min(play['duration'], ev['t1'] + 1.0), 2)}
    return finish(item, play, tp, opts, recv, flags,
                  {'holder': h, 'pass': {'to': recv, 't0': ev['t0'], 't1': ev['t1']}, 'rule': 'receiver of the next pass'},
                  vi={'separation_offered': {a: sep[a]['d'] for a in offered}, 'max_separation': best,
                      'receiver_shot_at_catch': vi['atCatch']['receiverShot']['status']})


# ---------------------------------------------------------------- coverage
def build_coverage(spec, rejected):
    pid, level, H, R, B, S, mk, off = spec
    tp = G.validate_play(pid)
    if not tp['ok']:
        rejected.append({'play': pid, 'kind': 'coverage', 'reason': 'validator FAIL'}); return None
    play, frames = DS.cached_dump(pid)
    ans = K.coverage_answer(play)
    if ans not in K.COVERAGES:
        rejected.append({'play': pid, 'kind': 'coverage', 'reason': 'no coverage label'}); return None
    t0 = float(play['marks'][mk])
    first_ev = min((b['t0'] for b in play['ball'] if b['type'] != 'hold' and b.get('t0', 0) > t0), default=play['duration'])
    t_f = round(min(t0 + off, first_ev - 0.2), 3)
    geo = K.classify_coverage(frames, H, R, B, S, t0, t_f)
    flags = [] if ans in geo['classes'] else ['GEOM_DISAGREE']
    if ans in COVERAGE_JUDGEMENT:
        flags.append('COACH_JUDGEMENT')
    pool = [c for c in ('drop', 'switch', 'blitz', 'hedge', 'ice') if c != ans and (ans, c) not in K.AMBIGUOUS]
    # deterministic, family-relevant distractors: rotate by the play id
    k = sum(map(ord, pid)) % len(pool)
    pool = pool[k:] + pool[:k]
    offered = [ans]
    for c in pool:
        if len(offered) < N_OPT[level] and not any((c, o) in K.AMBIGUOUS for o in offered):
            offered.append(c)
    fr = DS.frame_at(frames, t_f)
    _, _, item = base_item(pid, 'coverage', level, fr['t'], mk, 'pnr_coverage')
    item['situation']['answer_replay'] = [round(t0, 2), round(min(play['duration'], t_f + 1.5), 2)]
    item['prompt'] = f"Ball screen: {R} screens for {H}. Watch {S} and {B}. Which coverage is the defence playing?"
    item['focus'] = [S, B]
    d = lambda a, b: round(K.dist(fr['P'][a], fr['P'][b]), 2)  # noqa: E731
    opts = [{'act': c, 'label': K.COVERAGES[c],
             'feedback': ('Yes. ' if c == ans else 'No. ') + f"At the freeze {S} is {d(S, H)} m from {H}, {B} is {d(B, H)} m from "
             f"{H}; {S} is {round(K.dist(fr['P'][S], K.RIM), 1)} m from the rim, {H} {round(K.dist(fr['P'][H], K.RIM), 1)} m."}
            for c in offered]
    item['justification'] = (f"The board is the {ans.upper()} branch of the coverage family (\"{play['title'][:100]}\"). "
                             f"Geometry check: {geo['classes']} (trap {geo['trap_s']} s, switch {geo['switch_s']} s, deep {geo['deep_s']} s).")
    item['visual_explanation'] = {'freeze_t': fr['t'], 'vi_layers': ['pnr', 'roles'], 'focus': [S, B], 'max_overlays': 2,
                                  'then_play_to': item['situation']['answer_replay'][1]}
    return finish(item, play, tp, opts, ans, flags,
                  {'source': 'playbook.branch / title of the board', 'branch': ans,
                   'roles': {'handler': H, 'screener': R, 'ball_defender': B, 'screener_defender': S}},
                  extra={'geometry': geo, 'judgement_note': COVERAGE_JUDGEMENT.get(ans)})


# ---------------------------------------------------------------- Last Man pair: wrong_right + def_read
def lm_measure():
    """O3's separation at the wing catch in the wrong vs the right clip (VI), and the low man's distance to the driver"""
    res = {}
    for k, pid in K.LM_PAIR.items():
        play = G.load_play(pid)
        tc = float(play['marks']['WING_CATCH'])
        vi = G.vi_probe([{'play': pid, 't': tc}])[0]
        sep = next(s for s in vi['separation'] if s['attacker'] == 'O3')
        lm = G.vi_probe([{'play': pid, 't': float(play['marks']['LOWMAN_SET'])}])[0]
        res[k] = {'t_catch': tc, 'O3_sep_m': sep['d'], 'O3_nearest': sep['nearest'],
                  'O3_shot': next((s for s in [vi.get('holderShot')] if s), {}).get('status'),
                  'lowman_X4_to_driver_O2_m': round(K.dist(lm['pos']['X4'], lm['pos']['O2']), 2)}
    return res


def build_wrong_right(which, level, meas, rejected):
    pid = K.LM_PAIR[which]
    tp = G.validate_play(pid)
    if not tp['ok']:
        rejected.append({'play': pid, 'kind': 'wrong_right', 'reason': 'validator FAIL'}); return None
    play, frames = DS.cached_dump(pid)
    ans = K.wrong_right_answer(play)
    t_f = round(float(play['marks']['kick']) + 0.25, 3)      # the pass is in the air: X3's choice is visible
    fr = DS.frame_at(frames, t_f)
    _, _, item = base_item(pid, 'wrong_right', level, fr['t'], 'kick', 'help_defense')
    item['situation']['answer_replay'] = [round(float(play['marks']['FORK']) - 0.5, 2), round(min(play['duration'], meas[which]['t_catch'] + 1.2), 2)]
    item['prompt'] = 'O2 drove, the low man X4 stepped up, X3 splits the two weak-side shooters. The kick-out is in the air. Right or wrong defence?'
    item['focus'] = ['X3', 'X4']
    flags = [] if meas['wrong']['O3_sep_m'] > meas['right']['O3_sep_m'] else ['MEASURE_DISAGREE']
    if not all(m['lowman_X4_to_driver_O2_m'] < 2.5 for m in meas.values()):
        flags.append('MEASURE_DISAGREE')
    acts = ['right', 'wrong_guess', 'wrong_nohelp'] + []
    fb = {'right': f"In the right clip X3 is {meas['right']['O3_sep_m']} m from O3 at the catch: contest.",
          'wrong_guess': f"In the wrong clip X3 went to the corner: O3 catches {meas['wrong']['O3_sep_m']} m free.",
          'wrong_nohelp': f"The low man did step up: X4 {meas[which]['lowman_X4_to_driver_O2_m']} m from the driver when set."}
    opts = [{'act': a, 'label': K.WRONG_RIGHT_OPTS[a], 'feedback': ('Yes. ' if a == ans else 'No. ') + fb[a]} for a in acts]
    item['justification'] = (f"Clip \"{play['title']}\". The pair is identical until {play['marks']['FORK']} s; measured at the wing "
                             f"catch: O3 free by {meas['wrong']['O3_sep_m']} m (wrong) vs {meas['right']['O3_sep_m']} m (right).")
    item['visual_explanation'] = {'freeze_t': fr['t'], 'vi_layers': ['roles', 'closeout'], 'focus': ['X3', 'O3'], 'max_overlays': 2,
                                  'then_play_to': item['situation']['answer_replay'][1]}
    return finish(item, play, tp, opts, ans, flags, {'source': 'Last Man pair titles (lab/lmpair)', 'pair': K.LM_PAIR},
                  vi={'pair_measure': meas})


def build_def_read_lm(level, meas, rejected):
    pid = K.LM_PAIR['right']
    tp = G.validate_play(pid)
    if not tp['ok']:
        rejected.append({'play': pid, 'kind': 'def_read', 'reason': 'validator FAIL'}); return None
    play, frames = DS.cached_dump(pid)
    ans = K.def_read_answer(play, pid)
    t_f = round(float(play['marks']['FORK']) - 0.03, 3)
    fr = DS.frame_at(frames, t_f)
    _, _, item = base_item(pid, 'def_read', level, fr['t'], 'FORK', 'help_defense')
    item['prompt'] = 'O2 is driving, the low man X4 has stepped up. You are X3, between the wing O3 and the corner O4. What should X3 do now?'
    item['focus'] = ['X3']
    # measured: what X3 does after the fork in each clip
    W = DS.frame_at(frames, meas['right']['t_catch'])
    pw, fw = DS.cached_dump(K.LM_PAIR['wrong'])
    Wr = DS.frame_at(fw, meas['wrong']['t_catch'])
    flags = [] if meas['wrong']['O3_sep_m'] > meas['right']['O3_sep_m'] else ['MEASURE_DISAGREE']
    opts = [{'act': 'stay_between', 'label': K.DEF_READ_OPTS['stay_between'],
             'feedback': ('Yes. ' if ans == 'stay_between' else 'No. ') + f"Then O3 catches with X3 {meas['right']['O3_sep_m']} m away and X3 closes out."},
            {'act': 'jump_corner', 'label': K.DEF_READ_OPTS['jump_corner'],
             'feedback': ('Yes. ' if ans == 'jump_corner' else 'No. ') + f"That is the wrong clip: the pass goes to the wing, O3 is {meas['wrong']['O3_sep_m']} m free and shoots."},
            {'act': 'help_driver', 'label': K.DEF_READ_OPTS['help_driver'],
             'feedback': ('Yes. ' if ans == 'help_driver' else 'No. ') + 'X4 already stopped the drive; leaving both shooters gives up two open shots (not simulated).'}]
    item['justification'] = ("Both clips are identical until this moment (FORK). Measured at the wing catch: "
                             f"stay between -> O3 {meas['right']['O3_sep_m']} m from X3; jump to the corner -> {meas['wrong']['O3_sep_m']} m free.")
    item['visual_explanation'] = {'freeze_t': fr['t'], 'vi_layers': ['roles', 'rotations'], 'focus': ['X3', 'O3'], 'max_overlays': 2,
                                  'then_play_to': round(meas['right']['t_catch'] + 1.0, 2)}
    return finish(item, play, tp, opts, ans, flags,
                  {'source': 'Last Man pair: right clip label + measured outcome of both branches',
                   'X3_to_O3_at_catch': {'right': round(K.dist(W['P']['X3'], W['P']['O3']), 2),
                                         'wrong': round(K.dist(Wr['P']['X3'], Wr['P']['O3']), 2)},
                   'distractor_not_simulated': 'help_driver'},
                  vi={'pair_measure': meas})


def build_def_read_help(level, rejected):
    pid = 'lab-s2-pnr-low-man-help-out'
    tp = G.validate_play(pid)
    if not tp['ok']:
        rejected.append({'play': pid, 'kind': 'def_read', 'reason': 'validator FAIL'}); return None
    play, frames = DS.cached_dump(pid)
    ans = K.def_read_answer(play, pid)
    t_f = 1.9
    fr = DS.frame_at(frames, t_f)
    later = DS.frame_at(frames, float(play['marks']['pass1']) - 0.1)
    d0 = K.dist(fr['P']['X3'], fr['P']['O3']); d1 = K.dist(later['P']['X3'], later['P']['O3'])
    r1 = K.dist(later['P']['X3'], K.RIM)
    did = 'help' if d1 - d0 >= 2.0 and r1 < 3.0 else 'stay_home'
    flags = ['COACH_JUDGEMENT'] + ([] if did == ans else ['MEASURE_DISAGREE'])
    _, _, item = base_item(pid, 'def_read', level, fr['t'], 'decision', 'help_defense')
    item['prompt'] = 'Ball screen at the top, O1 turns the corner toward the lane line. You are X3 on the weak side. What should X3 do?'
    item['focus'] = ['X3', 'O1']
    opts = [{'act': a, 'label': K.DEF_READ_OPTS[a], 'feedback': ('Yes. ' if a == ans else 'No. ') + fb}
            for a, fb in (('help', f"In the play X3 leaves O3 ({round(d0, 1)} -> {round(d1, 1)} m) and stops the drive {round(r1, 1)} m from the rim; the price is the kick-out to O3."),
                          ('stay_home', 'Then nobody stops O1 at the rim: the big dropped with the roller.'),
                          ('switch_roller', 'X5 is already with the roller; two defenders on O5 leave the lane open.'))]
    item['justification'] = (f"Board \"{play['title'][:110]}\": the low man helps and the offence kicks to O3. Whether to help or stay "
                             "home depends on scouting (shooter quality, score): coach review.")
    item['visual_explanation'] = {'freeze_t': fr['t'], 'vi_layers': ['roles', 'rotations'], 'focus': ['X3', 'O1'], 'max_overlays': 2,
                                  'then_play_to': round(float(play['marks']['pass1']) + 0.8, 2)}
    return finish(item, play, tp, opts, ans, flags,
                  {'source': 'playbook.branch HELP_OUT + X3 tracks', 'X3_to_O3_m': [round(d0, 2), round(d1, 2)],
                   'X3_rim_m_before_pass': round(r1, 2), 'measured_action': did})


# ---------------------------------------------------------------- assemble
def generate_s2():
    keep = DS.MODEL
    rejected = []
    try:
        reads = build_reads(rejected)
        for n, (it, _) in enumerate(reads, 1):
            it['id'] = f"L5-R{n:02d}-{it['situation']['play']}"
        who = []
        for it, vi in reads:
            if it['answer_act'].startswith('pass:') and len(who) < WHO_LEFT_MAX:
                w = G.build_who_left(it, vi, None)
                if w:
                    w['id'] = f"L5-W{len(who) + 1:02d}-{it['situation']['play']}"
                    w['flags'] = list(dict.fromkeys(w['flags'] + [SRC_TAG])); w['source'] = 'learn5 (S2 wave 5)'
                    who.append(w)
        opn = [x for x in (build_who_open(s, rejected) for s in WHO_OPEN) if x]
        for n, it in enumerate(opn, 1):
            it['id'] = f"L5-O{n:02d}-{it['situation']['play']}"
        cov = [x for x in (build_coverage(s, rejected) for s in COVERAGE) if x]
        for n, it in enumerate(cov, 1):
            it['id'] = f"L5-V{n:02d}-{it['situation']['play']}"
        meas = lm_measure()
        wr = [x for x in (build_wrong_right('wrong', 'intermediate', meas, rejected),
                          build_wrong_right('right', 'advanced', meas, rejected)) if x]
        for n, it in enumerate(wr, 1):
            it['id'] = f"L5-X{n:02d}-{it['situation']['play']}"
        dr = [x for x in (build_def_read_lm('advanced', meas, rejected), build_def_read_help('advanced', rejected)) if x]
        for n, it in enumerate(dr, 1):
            it['id'] = f"L5-D{n:02d}-{it['situation']['play']}"
    finally:
        DS.MODEL = keep
    items = [r for r, _ in reads] + who + opn + cov + wr + dr
    for it in items:
        G.shuffle_options(it)
    return items, rejected


def merge(doc, new, rejected):
    old = [i for i in doc['items'] if not i['id'].startswith('L5-')]
    items = old + new
    doc['items'] = items
    doc['rejected'] = [r for r in doc.get('rejected', []) if not r.get('learn5')] + [dict(r, learn5=True) for r in rejected]
    kinds = sorted({i['kind'] for i in items})
    doc['counts'] = {'items': len(items), **{k: sum(i['kind'] == k for i in items) for k in kinds},
                     'by_level': {lv: sum(i['level'] == lv for i in items) for lv in G.LEVELS},
                     'coach_review': sum(i['status'] == 'COACH_REVIEW' for i in items), 'rejected': len(doc['rejected']),
                     'eligible_by_level': {lv: sum(i['level'] == lv and i['status'] == 'AUTO_AGREE' for i in items) for lv in G.LEVELS}}
    doc['learn5'] = {'generator': 'tools/lab/learnlab/gen_items_s2.py', 'new_items': len(new), 'level_rule': LEVEL_RULE,
                     'kinds_added': ['who_open', 'coverage', 'wrong_right', 'def_read'],
                     'note': 'L5 items sit on lab boards (flag SOURCE_LAB_BOARD, informational): the plays pass the engine gates '
                             'but are REVIEW_REQUIRED (coach). COACH_JUDGEMENT = the right answer is a coaching call -> COACH_REVIEW.'}
    d = G.dedupe_report(items)
    doc['dedupe'] = d
    return doc


def report_s2(doc):
    L = [G.report_md(doc), '', '## learn5 (S2 wave 5) items', '', f"Level rule: {doc['learn5']['level_rule']}", '',
         '| id | kind | level | play @ t | answer | checks | flags | status |', '|---|---|---|---|---|---|---|---|']
    for it in doc['items']:
        if not it['id'].startswith('L5-'):
            continue
        c = it['checks']
        chk = (c.get('geometry') or {}).get('classes') or (c.get('decision_sim') or {}).get('best_offered') or \
            (c.get('vi') or {}).get('max_separation') or ('pair' if 'pair_measure' in (c.get('vi') or {}) else '-')
        L.append(f"| {it['id']} | {it['kind']} | {it['level']} | {it['situation']['play']} @ {it['situation']['t']} | "
                 f"{it['answer_act']} | {chk} | {', '.join(it['flags'])} | {it['status']} |")
    return '\n'.join(L) + '\n'


def main():
    doc = json.load(open(ITEMS))
    new, rejected = generate_s2()
    doc = merge(doc, new, rejected)
    json.dump(doc, open(ITEMS, 'w'), indent=1)
    md = report_s2(doc)
    open(os.path.join(HERE, 'items_report.md'), 'w').write(md)
    print(f"{len(new)} learn5 items; total {len(doc['items'])}; counts {doc['counts']}")
    for r in rejected:
        print('REJECTED', r)
    return 0


if __name__ == '__main__':
    sys.exit(main())
