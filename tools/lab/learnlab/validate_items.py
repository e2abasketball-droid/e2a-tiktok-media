#!/usr/bin/env python3
"""E2A Innovation Lab S2 / learnlab 7.1: validator for tools/lab/learnlab/items.json.

Fast checks (no node, used by the tests and the certificate builder):
  schema, unique ids, level, 3-4 options, exactly one correct, answer letter == the correct option, unique option acts,
  linked Learn id format (E2AL-001..060) and == the play's own family for e2alN plays, VI layers known and <= 2
  (Visual Standard: max 2 overlays), prompt does not leak the answer (the correct target id is not named in the prompt),
  the play file exists and its sha256 equals the one the item was built from (a changed play invalidates the item),
  the recorded validator result is PASS, the answer for `read` items is re-derived from the play's ball script,
  and HONESTY: any recorded disagreement (decision_sim or VI) must appear in flags and set status COACH_REVIEW
  (a flagged item marked AUTO_AGREE fails), and the sim ranking recorded must agree with the flag.
--deep additionally re-runs the engine validator (test-play.mts) for every play.

  python3 -I tools/lab/learnlab/validate_items.py [items.json] [--deep]
"""
import hashlib
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s2_kinds as S2K  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
LEVELS = ('foundation', 'intermediate', 'advanced')
KINDS = ('read', 'who_left', 'coach_eye', 'who_open', 'coverage', 'wrong_right', 'def_read')   # last four: learn5 (S2 w5)
VI_LAYERS = {'lanes', 'attention', 'roles', 'advantage', 'closeout', 'shot', 'spacing', 'drive', 'screen', 'pnr', 'corners',
             'rotations'}
FINISH = ('layup', 'dunk', 'floater')


def ball_answer(play, item):
    """re-derive the read from the play's ball script: first non-hold event by the holder at/after the mark"""
    ev = item['checks']['answer_evidence']
    h = ev['holder']
    mk = item['situation']['mark']
    t_mark = float(mk[1:]) if mk.startswith('@') else float(play['marks'][mk])
    e = next((b for b in play['ball'] if b['type'] != 'hold' and (b.get('from') or b.get('player')) == h
              and b.get('t0', 0) >= t_mark - 0.05), None)
    if e is None:
        return None
    if item['answer_act'] in ('drive', 'keep') and 'rule' in ev:
        return item['answer_act'] if ev.get('ok') else None
    if e['type'] == 'pass':
        return f"pass:{e['to']}"
    if e['type'] == 'shot':
        return 'shoot'
    if e['type'] in FINISH:
        return 'drive' if ev['rim_d_before'] - ev['rim_d_at_event'] >= 1.5 else 'shoot'
    return None


def check_item(it, errs, deep_cache=None):
    iid = it.get('id', '?')

    def bad(msg):
        errs.append(f'{iid}: {msg}')
    for k in ('id', 'kind', 'level', 'concept', 'situation', 'prompt', 'options', 'answer', 'answer_act', 'justification',
              'visual_explanation', 'checks', 'flags', 'status', 'review'):
        if k not in it:
            bad(f'missing {k}')
            return
    if it['kind'] not in KINDS:
        bad(f"kind {it['kind']}")
    if it['level'] not in LEVELS:
        bad(f"level {it['level']}")
    opts = it['options']
    if not 3 <= len(opts) <= 4:
        bad(f'{len(opts)} options')
    if sum(bool(o['correct']) for o in opts) != 1:
        bad('not exactly one correct option')
        return
    corr = next(o for o in opts if o['correct'])
    if corr['id'] != it['answer']:
        bad(f"answer {it['answer']} != correct option {corr['id']}")
    if corr['act'] != it['answer_act']:
        bad(f"answer_act {it['answer_act']} != correct option act {corr['act']}")
    if len({o['act'] for o in opts}) != len(opts) or len({o['id'] for o in opts}) != len(opts):
        bad('duplicate options')
    if any(not o.get('feedback') for o in opts):
        bad('option without feedback')
    # prompt must not name the answer
    tgt = it['answer_act'].split(':')[-1]
    if re.fullmatch(r'[OX]\d', tgt) and re.search(rf'\b{tgt}\b', it['prompt']):
        bad(f'prompt leaks the answer {tgt}')
    # visual explanation
    ve = it['visual_explanation']
    if not ve.get('vi_layers') or not set(ve['vi_layers']) <= VI_LAYERS:
        bad(f"vi_layers {ve.get('vi_layers')}")
    if len(ve.get('vi_layers', [])) > 2 or ve.get('max_overlays', 9) > 2:
        bad('more than 2 overlays (Visual Standard v1)')
    # play + validation
    pid = it['situation']['play']
    path = os.path.join(PLAYS, f'{pid}.json')
    if not os.path.exists(path):
        bad(f'play {pid} missing')
        return
    if hashlib.sha256(open(path, 'rb').read()).hexdigest() != it['checks']['play_sha256']:
        bad(f'play {pid} changed since the item was generated (sha256)')
    pv = it['checks']['play_validator']
    if not pv.get('ok') or pv.get('failed', 1) != 0:
        bad(f'play {pid} not validated (validator not PASS)')
    if deep_cache is not None:
        if pid not in deep_cache:
            r = subprocess.run(['node', '--experimental-strip-types', 'scripts/test-play.mts', f'tactical/plays/{pid}.json'],
                               cwd=os.path.join(REPO, 'template'), capture_output=True, text=True)
            deep_cache[pid] = r.returncode == 0
        if not deep_cache[pid]:
            bad(f'play {pid}: test-play.mts FAILS now')
    play = json.load(open(path))
    t = it['situation']['t']
    if not 0 <= t <= play['duration'] + 1e-6:
        bad(f't {t} outside the play')
    # learn link
    ll = it.get('linked_learn')
    m = re.match(r'e2al(\d*)-', pid)
    if ll:
        if not re.fullmatch(r'E2AL-0(0[1-9]|[1-5]\d|60)', ll.get('e2al') or ''):
            bad(f"linked_learn {ll}")
        if m and ll['e2al'] != f"E2AL-{int(m.group(1) or 1):03d}":
            bad(f"linked_learn {ll['e2al']} is not the play's own master")
    elif m:
        bad('e2al play without linked_learn')
    # kind-specific answer re-derivation
    if it['kind'] == 'read':
        exp = ball_answer(play, it)
        if exp != it['answer_act']:
            bad(f"answer {it['answer_act']} != what the validated play does ({exp})")
        ds = it['checks']['decision_sim']
        best = ds['ranking_offered'][0][1]
        if best != ds['best_offered']:
            bad('decision_sim best_offered inconsistent with its ranking')
        if (best != it['answer_act']) != ('SIM_DISAGREE' in it['flags']):
            bad('SIM_DISAGREE flag does not match the recorded decision_sim ranking (disagreement hidden or invented)')
    elif it['kind'] == 'who_left':
        ev = it['checks']['answer_evidence']
        guard = next((p['id'] for p in play['players'] if p.get('guards') == ev['receiver']), None)
        if guard is not None and guard != it['answer_act']:
            bad(f"who_left answer {it['answer_act']} is not {ev['receiver']}'s defender ({guard})")
        if ev['guard_to_man_m'] < ev['min_m']:
            bad('who_left: the defender did not leave his man')
    elif it['kind'] == 'coach_eye':
        if it['answer_act'] != pid:
            bad('coach_eye answer is not the play itself')
        if 'NO_AUTOMATIC_CROSSCHECK' not in it['flags']:
            bad('coach_eye must declare NO_AUTOMATIC_CROSSCHECK')
    elif it['kind'] in ('who_open', 'coverage', 'wrong_right', 'def_read'):
        check_s2(it, play, pid, bad)
    review_flags = [f for f in it['flags'] if f.endswith('DISAGREE') or f == 'COACH_JUDGEMENT']
    if review_flags and it['status'] != 'COACH_REVIEW':
        bad('flagged disagreement but status is not COACH_REVIEW')
    if it['status'] == 'COACH_REVIEW' and not review_flags:
        bad('COACH_REVIEW without a disagreement flag')
    if 'REVIEW_REQUIRED' not in it['review']:
        bad('review must stay REVIEW_REQUIRED (coach)')


def check_s2(it, play, pid, bad):
    """learn5 kinds: re-derive the answer from the play file and check that the recorded checks agree with the flags"""
    k, ans, flags, c = it['kind'], it['answer_act'], it['flags'], it['checks']
    if k == 'who_open':
        ev = c['answer_evidence']
        e = S2K.next_pass(play, ev['holder'], it['situation']['t'] + 0.1 - 1e-3)
        if not e or e['type'] != 'pass' or e['to'] != ans:
            bad(f"who_open answer {ans} is not the receiver of the next pass ({e and e.get('to')})")
        sep = c['vi']['separation_offered']
        if set(sep) != {o['act'] for o in it['options']}:
            bad('who_open: VI separation not recorded for every option')
        elif (max(sep, key=sep.get) != ans) != ('VI_SEP_DISAGREE' in flags):
            bad('VI_SEP_DISAGREE flag does not match the recorded separation (disagreement hidden or invented)')
    elif k == 'coverage':
        exp = S2K.coverage_answer(play)
        if exp != ans:
            bad(f'coverage answer {ans} != the board branch ({exp})')
        acts = {o['act'] for o in it['options']}
        if not acts <= set(S2K.COVERAGES):
            bad(f'unknown coverage option {acts - set(S2K.COVERAGES)}')
        if any((a, b) in S2K.AMBIGUOUS for a in acts for b in acts):
            bad('coverage options offer a pair the freeze frame cannot separate (blitz + hedge)')
        if re.search(rf'\b{ans}\b', it['prompt'], re.I):
            bad('prompt leaks the coverage')
        if (ans not in c['geometry']['classes']) != ('GEOM_DISAGREE' in flags):
            bad('GEOM_DISAGREE flag does not match the recorded geometry (disagreement hidden or invented)')
    elif k == 'wrong_right':
        if S2K.wrong_right_answer(play) != ans:
            bad(f'wrong_right answer {ans} != the clip label ({S2K.wrong_right_answer(play)})')
        m = c['vi']['pair_measure']
        if (m['wrong']['O3_sep_m'] <= m['right']['O3_sep_m']) and 'MEASURE_DISAGREE' not in flags:
            bad('wrong_right: measured outcome contradicts the pair but MEASURE_DISAGREE is missing')
    elif k == 'def_read':
        exp = S2K.def_read_answer(play, pid)
        if exp != ans:
            bad(f'def_read answer {ans} != what the play label says ({exp})')
        ev = c['answer_evidence']
        if 'measured_action' in ev and (ev['measured_action'] != ans) != ('MEASURE_DISAGREE' in flags):
            bad('def_read: MEASURE_DISAGREE flag does not match the measured action')


def validate(doc, deep=False):
    errs = []
    if doc.get('schema') != 'e2a.lab.learnlab.items/v1':
        errs.append(f"schema {doc.get('schema')}")
    items = doc.get('items', [])
    ids = [i.get('id') for i in items]
    if len(ids) != len(set(ids)):
        errs.append('duplicate item ids')
    if not 30 <= len(items) <= 120:
        errs.append(f'{len(items)} items (expected 30-120)')
    keys = [(i['kind'], i['situation']['play'], round(i['situation']['t'], 1)) for i in items]
    if len(keys) != len(set(keys)):
        errs.append('duplicate situation (same kind + play + moment)')
    for lv in LEVELS:
        if sum(i.get('level') == lv for i in items) < 5:
            errs.append(f'fewer than 5 {lv} items')
    if doc.get('dedupe', {}).get('rtd') or doc.get('dedupe', {}).get('learn_iq_v03'):
        errs.append('items overlap existing RTD / Learn IQ V03 situations (do not duplicate)')
    cache = {} if deep else None
    for it in items:
        check_item(it, errs, cache)
    return errs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    path = args[0] if args else os.path.join(HERE, 'items.json')
    doc = json.load(open(path))
    errs = validate(doc, deep='--deep' in sys.argv)
    c = doc.get('counts', {})
    if errs:
        print('\n'.join('FAIL ' + e for e in errs))
        print(f'{len(errs)} problem(s)')
        return 1
    print(f"PASS {len(doc['items'])} items ({c.get('by_level')}); {c.get('coach_review')} flagged for coach review "
          f"(flags kept visible); {c.get('rejected')} specs rejected by the generator")
    return 0


if __name__ == '__main__':
    sys.exit(main())
