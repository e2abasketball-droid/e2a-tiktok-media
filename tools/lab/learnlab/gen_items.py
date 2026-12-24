#!/usr/bin/env python3
"""E2A Innovation Lab S2 / learnlab 7.1: VISUAL Basketball IQ assessment items generated from VALIDATED canonical plays.

Every item is one frozen moment of a play in template/tactical/plays/ (play id + play time), and everything that can be
measured is measured, never typed by hand:
  - the play must PASS the engine validator (template/scripts/test-play.mts: generic physics/basketball checks + the
    play's narration claims) or it is REJECTED (listed in items.json -> rejected, with the failing count);
  - the CORRECT answer is what the validated play does (its ball script: pass target / shot / drive) and what its own
    title says (the coached source);
  - options, labels (court zone of every player), feedback lines and the justification use the engine dump + the
    Visual Intelligence analytics (template/src/lab/vi/analytics.ts via vi_probe.mts);
  - the answer is CHECKED by decision_sim v3 (tools/lab/research/decision_sim.py, default model) and by VI (lane status,
    shot window, committed help). A disagreement is NEVER hidden: it is written as a flag and the item gets
    status COACH_REVIEW (the answer is not changed: the coach decides).
Item kinds:
  read      What is the best read? (shoot / drive / keep / pass to a team-mate)
  who_left  Read the defence: which defender left his man? (receiver's matchup defender far from him, VI committed help)
  coach_eye What went wrong? (mistake plays of the Learn masters; answer = the play's title, distractors = sibling titles)

  python3 -I tools/lab/learnlab/gen_items.py                 # -> tools/lab/learnlab/items.json (+ items_report.md)
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(REPO, 'template')
PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'research'))
import decision_sim as DS  # noqa: E402

SCHEMA = 'e2a.lab.learnlab.items/v1'
LEVELS = ('foundation', 'intermediate', 'advanced')
N_OPTIONS = {'foundation': 3, 'intermediate': 3, 'advanced': 4}
CLOSE_MARGIN = 0.1
JITTER = (-0.2, 0.2)
FINISH = ('layup', 'dunk', 'floater')

# ---------------------------------------------------------------- the specs (moment + level + neutral context only;
# the answer is NEVER written here: it is read from the validated play). ctx must not reveal the answer.
# (play, mark, level, ctx, expect) - expect only for drive/keep reads, where it is VERIFIED from the tracks.
READS = [
    ('ddrag-a-pop', 'pass', 'intermediate', 'Double drag. Four pops, Five rolls.', None),
    ('ddrag-b-roll', 'pass', 'intermediate', 'Double drag. Four pops, Five rolls.', None),
    ('ddtr-a-roll', 'pass', 'intermediate', 'Double drag in transition.', None),
    ('ddtr-b-skip', 'pass', 'advanced', 'Double drag in transition.', None),
    ('blindpig-a-layup', 'pass', 'intermediate', 'Blind pig: high-post flash vs a denial.', None),
    ('blindpig-b-kick', 'kick', 'advanced', 'Blind pig: high-post flash vs a denial.', None),
    ('blob-a-rim', 'pass', 'foundation', 'Baseline out of bounds, box set.', None),
    ('blob-b-three', 'pass', 'intermediate', 'Baseline out of bounds, box set, screen the screener.', None),
    ('flex-a-elbow', 'pass', 'advanced', 'Flex cut and down screen.', None),
    ('flex-b-rim', 'pass', 'foundation', 'Flex cut.', None),
    ('gortat-a-seal', 'drive', 'intermediate', 'Gortat screen: the big seals the drop defender.', 'drive'),
    ('gortat-b-kick', 'pass', 'intermediate', 'Gortat screen: the big seals the drop defender.', None),
    ('hammer-a-skip', 'pass', 'intermediate', 'Baseline drive with a hammer screen on the weak side.', None),
    ('hammer-b-rim', 'drive', 'foundation', 'Baseline drive with a hammer screen on the weak side.', 'drive'),
    ('e2al3-r1', 'p_roll', 'foundation', 'Spain pick and roll.', None),
    ('e2al34-r1', 'shot', 'foundation', 'Short roll against a blitz.', None),
    ('e2al34-r3', 'p_kick', 'intermediate', 'Short roll against a blitz.', None),
    ('e2al20-ex1', 'shot', 'foundation', 'Drive and kick: you catch the kick-out.', None),
    ('e2al20-ex4', 'kick2', 'intermediate', 'Drive and kick, the defence rotates.', None),
    ('e2al7-bl-corner', 'p_corner', 'intermediate', 'Baseline drive against help.', None),
    ('pistol-a-under', 'pullup', 'foundation', 'Pistol: hand-off and ball screen.', None),
    ('pistol-b-over', 'pass', 'advanced', 'Pistol: hand-off and ball screen.', None),
    ('iq01-open-player', 'kick', 'foundation', 'Drive to the rim, the help arrives.', None),
    ('elevator-a-chase', 'pass', 'foundation', 'Elevator screen for the shooter.', None),
    ('stack-a-three', 'pass', 'intermediate', 'Stack pick and roll.', None),
    ('sr-a-corner', 'kick', 'advanced', 'Short roll against the trap.', None),
    ('rs-a-help', 'pass', 'advanced', 'Ram screen into Spain pick and roll.', None),
    ('rs-b-stay', 'pass', 'intermediate', 'Ram screen into Spain pick and roll.', None),
    ('tri-help', 'skip', 'advanced', 'Triangle: post entry.', None),
    ('zerocut-b-kick', 'kick', 'intermediate', 'Zero cut.', None),
    ('slip-b-pullup', 'release', 'intermediate', 'Slip screen.', None),
    ('e2al41-under', 'shot', 'foundation', 'Iverson cut: you catch on the wing.', None),
    ('e2al30-fade', 'p_fade', 'intermediate', 'Staggered screens for the shooter.', None),
    ('switch-b-drive', 'drive', 'intermediate', 'The defence switches.', 'drive'),
    ('tsz-kick', 'kick', 'intermediate', 'Drive into the zone.', None),
]

# coach's eye: mistake plays. The family = sibling mistake plays (titles give the distractors).
COACH_EYE = [
    ('e2al3-m-norelocate', 'foundation', 'e2al3-m-'),
    ('e2al3-m-rollstop', 'intermediate', 'e2al3-m-'),
    ('e2al3-m-static', 'foundation', 'e2al3-m-'),
    ('e2al30-m-close', 'intermediate', 'e2al30-m-'),
    ('e2al30-m-force', 'advanced', 'e2al30-m-'),
    ('e2al30-m-early', 'advanced', 'e2al30-m-'),
    ('e2al9-m-ballwatch', 'foundation', 'e2al9-m-'),
    ('e2al9-m-norecover', 'intermediate', 'e2al9-m-'),
    ('e2al20-m-hold', 'foundation', 'e2al20-m-'),
    ('e2al37-m-force', 'advanced', 'e2al37-m-'),
]
WHO_LEFT_MAX = 8          # cap: who_left items are derived, keep the set balanced
WHO_LEFT_MIN_M = 3.0      # the receiver's own defender must be at least this far from him at the freeze

# related Learn lesson for non-E2AL plays (concept -> master). Only where the lesson teaches that exact read.
RELATED_E2AL = {'spain-a-roll': 'E2AL-003', 'spain-b-pop': 'E2AL-003', 'rs-a-help': 'E2AL-003', 'rs-b-stay': 'E2AL-003',
                'iq01-open-player': 'E2AL-020', 'hammer-a-skip': 'E2AL-007', 'gortat-b-kick': 'E2AL-007'}
CONCEPT_FALLBACK = {'e2al3': 'spain_pnr', 'e2al34': 'short_roll', 'e2al20': 'closeouts', 'e2al7': 'spacing_drive_help',
                    'e2al9': 'help_defense', 'e2al30': 'staggered_screens', 'e2al37': 'elevator', 'e2al41': 'iverson_cut',
                    'e2al12': 'zone_3_2', 'e2al8': 'zone_3_2_offense', 'e2al4': 'pnr_coverage'}


def mark_t(play, mark):
    """a play mark, or '@<seconds>' for a ball event that has no mark of its own (learn5: lab boards name few moments)"""
    if isinstance(mark, str) and mark.startswith('@'):
        return float(mark[1:])
    m = play.get('marks', {}).get(mark)
    return None if m is None else float(m)


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def load_play(pid):
    return json.load(open(os.path.join(PLAYS, f'{pid}.json')))


def e2al_of(pid):
    m = re.match(r'e2al(\d*)-', pid)
    if m:
        return f"E2AL-{int(m.group(1) or 1):03d}", 'source'
    if pid in RELATED_E2AL:
        return RELATED_E2AL[pid], 'related'
    return None, None


def concept_of(pid, play):
    m = re.match(r'(e2al\d*)-', pid)
    if m and m.group(1) in CONCEPT_FALLBACK:
        return CONCEPT_FALLBACK[m.group(1)]
    c = play.get('concept') or pid.split('-')[0]
    return c if not c.startswith('e2a-learn') else 'basketball_iq'


_TP = {}


def validate_play(pid):
    """engine validator test-play.mts: generic checks + narration claims. PASS = no failed check."""
    if pid not in _TP:
        with tempfile.TemporaryDirectory() as td:
            rep = os.path.join(td, 'r.json')
            subprocess.run(['node', '--experimental-strip-types', 'scripts/test-play.mts', f'tactical/plays/{pid}.json',
                            '--report', rep], cwd=TEMPLATE, capture_output=True, text=True)
            d = json.load(open(rep)) if os.path.exists(rep) else {'passed': 0, 'failed': 1, 'results': []}
        _TP[pid] = {'validator': 'template/scripts/test-play.mts', 'passed': d['passed'], 'failed': d['failed'],
                    'ok': d['failed'] == 0 and d['passed'] > 0,
                    'failing': [r['check'] for r in d.get('results', []) if not r['ok']][:5]}
    return _TP[pid]


def vi_probe(jobs):
    with tempfile.TemporaryDirectory() as td:
        jp, op = os.path.join(td, 'j.json'), os.path.join(td, 'o.json')
        json.dump(jobs, open(jp, 'w'))
        subprocess.run(['node', '--experimental-strip-types', os.path.join(HERE, 'vi_probe.mts'), jp, op], check=True,
                       capture_output=True, text=True)
        return json.load(open(op))


def role_short(play, pid):
    r = next((p.get('role', '') for p in play['players'] if p['id'] == pid), '')
    return re.split(r'[:,;(]', r)[0].strip()


def decision_event(play, t_mark, holder):
    for b in play['ball']:
        if b['type'] == 'hold':
            continue
        actor = b.get('from') or b.get('player')
        t0 = b.get('t0', 0)
        if t0 >= t_mark - 0.05 and actor == holder:
            return b
    return None


def answer_from_play(play, frames, t_q, mark, expect):
    """the validated play's own answer at the freeze: ('pass:O4' | 'shoot' | 'drive' | 'keep', evidence)"""
    fr = DS.frame_at(frames, t_q); h = fr.get('h')
    if not h or fr.get('fl'):
        return None, {'error': f'nobody holds the ball at t={fr["t"]}'}
    t_mark = mark_t(play, mark)
    ev = decision_event(play, t_mark, h)
    if ev is None:
        return None, {'error': f'no ball event by {h} after mark {mark}'}
    after = DS.frame_at(frames, ev['t0'] - 0.02)
    d0 = DS.dist(fr['P'][h][:2], DS.RIM); d1 = DS.dist(after['P'][h][:2], DS.RIM)
    moved = DS.dist(fr['P'][h][:2], after['P'][h][:2]); held = round(ev['t0'] - fr['t'], 2)
    evid = {'holder': h, 'event': ev['type'], 'event_t0': ev['t0'], 'held_s': held, 'rim_d_before': round(d0, 2),
            'rim_d_at_event': round(d1, 2), 'moved_m': round(moved, 2)}
    if expect == 'drive':
        ok = held >= 0.6 and d0 - d1 >= 1.5
        return ('drive' if ok else None), dict(evid, rule='drive = keeps it >= 0.6 s and gains >= 1.5 m on the rim', ok=ok)
    if expect == 'keep':
        ok = ev['type'] in ('shot',) + FINISH and held >= 0.3
        return ('keep' if ok else None), dict(evid, rule='keep = the holder ends the possession himself (shot / finish)', ok=ok)
    if ev['type'] == 'pass':
        return f"pass:{ev['to']}", evid
    if ev['type'] == 'shot':
        return 'shoot', evid
    if ev['type'] in FINISH:
        return ('drive' if d0 - d1 >= 1.5 else 'shoot'), evid
    return None, dict(evid, error=f"unsupported event {ev['type']}")


def author_side(zone):
    """VI zoneOf names x < 0 'L'; the play files (roles, titles) and the player call x < 0 the offence's RIGHT. Labels use
    the play-author convention so they match the role text and the basket-up drawing."""
    return {'L corner': 'right corner', 'R corner': 'left corner', 'L wing': 'right wing', 'R wing': 'left wing',
            'L mid': 'right mid-range', 'R mid': 'left mid-range'}.get(zone, zone)


def opt_label(oid, play, vi):
    z = {k: author_side(v) for k, v in vi['zones'].items()}
    h = vi['holder']
    if oid == 'shoot':
        return f"Shoot it from the {z.get(h, 'floor')}" if z.get(h) != 'paint' else 'Shoot it now, in the paint'
    if oid == 'drive':
        return 'Drive it to the rim'
    if oid == 'keep':
        return 'Keep it and attack the space yourself'
    r = oid.split(':')[1]
    rs = role_short(play, r)
    return f"Pass to {r} ({z.get(r, '?')}{', ' + rs.lower() if rs else ''})"


def sim_value(opts_by_id, oid):
    if oid == 'keep':
        return max(opts_by_id.get('shoot', 0.0), opts_by_id.get('drive', 0.0))
    return opts_by_id.get(oid, 0.0)


def sim_best_offered(play, frames, t, offered):
    fr = DS.frame_at(frames, t)
    opts = DS.options(play, fr) or []
    by = {o['id']: o['value'] for o in opts}
    ranked = sorted(((round(sim_value(by, oid), 3), oid) for oid in offered), key=lambda x: (-x[0], x[1]))
    return ranked, opts, fr.get('h')


def feedback_line(oid, correct, vi, ranked_val, catch_vi=None):
    lanes = {l['receiver']: l for l in vi['lanes']}
    sep = {s['attacker']: s for s in vi['separation']}
    h = vi['holder']
    if oid.startswith('pass:'):
        r = oid.split(':')[1]; ln = lanes.get(r, {}); s = sep.get(r, {})
        lane = f"lane {ln.get('status', '?')}" + (f" ({ln['by']} {ln['clearance']} m from the line)" if ln.get('by') else '')
        txt = f"{r}: nearest defender {s.get('nearest')} at {s.get('d')} m, {lane}."
        if oid == correct and catch_vi:
            rs = catch_vi['receiverShot']
            txt += f" At the catch his shot window is {rs['status']} ({rs['nearest']} {rs['d']} m)."
        return txt
    hs = vi.get('holderShot') or {}
    if oid in ('shoot', 'keep'):
        return f"{h} now: nearest defender {hs.get('nearest')} {hs.get('d')} m, closing {hs.get('closing')} m/s = shot window {hs.get('status')}."
    return f"{h} drive: on-ball separation {sep.get(h, {}).get('d')} m from {sep.get(h, {}).get('nearest')}."


def vi_layers_for(correct, kind):
    if kind == 'who_left':
        return ['roles', 'advantage']
    if kind == 'coach_eye':
        return ['roles', 'spacing']
    if correct.startswith('pass:'):
        return ['lanes', 'advantage']
    if correct == 'drive':
        return ['drive', 'roles']
    return ['shot', 'closeout']


def build_read(spec, rejected):
    pid, mark, level, ctx, expect = spec
    tp = validate_play(pid)
    if not tp['ok']:
        rejected.append({'play': pid, 'kind': 'read', 'reason': f"validator FAIL {tp['passed']}/{tp['passed'] + tp['failed']}",
                         'failing': tp['failing']})
        return None, None
    play, frames = DS.cached_dump(pid)
    if mark_t(play, mark) is None:
        rejected.append({'play': pid, 'kind': 'read', 'reason': f'mark {mark} not in the play'})
        return None, None
    t_q = round(mark_t(play, mark) - 0.1, 3)
    correct, evid = answer_from_play(play, frames, t_q, mark, expect)
    if not correct:
        rejected.append({'play': pid, 'kind': 'read', 'reason': 'answer not derivable', 'evidence': evid})
        return None, None
    h = evid['holder']
    DS.MODEL = DS.MODEL_NAMES['v3']
    fr = DS.frame_at(frames, t_q)
    all_opts = DS.options(play, fr) or []
    pool = [o['id'] for o in all_opts if o['id'] != correct]
    if correct == 'keep':
        pool = [p for p in pool if p not in ('shoot', 'drive')]
    if correct == 'drive':     # a drive answer vs "shoot" is the same decision family: keep both, they are different
        pass
    distract = pool[:N_OPTIONS[level] - 1]      # the sim's most plausible wrong options (hardest distractors)
    offered = [correct] + distract
    recv = correct.split(':')[1] if correct.startswith('pass:') else None
    job = {'play': pid, 't': fr['t']}
    if recv:
        pe = decision_event(play, mark_t(play, mark), h)
        job.update(receiver=recv, tCatch=pe['t1'])
    vi = vi_probe([job])[0]
    ranked, _, _ = sim_best_offered(play, frames, t_q, offered)
    sim_best = ranked[0][1]; margin = round(ranked[0][0] - ranked[1][0], 3)
    flags = []
    if sim_best != correct:
        flags.append('SIM_DISAGREE')
    if margin < CLOSE_MARGIN:
        flags.append('SIM_CLOSE')
    jit = {}
    for dt in JITTER:
        r2, _, h2 = sim_best_offered(play, frames, t_q + dt, offered)
        jit[f'{dt:+.1f}'] = r2[0][1] if h2 == h else 'released'
    if any(v not in (sim_best, 'released') for v in jit.values()):
        flags.append('SIM_UNSTABLE')
    lane = next((l for l in vi['lanes'] if l['receiver'] == recv), None) if recv else None
    vi_check = {}
    if recv:
        vi_check = {'lane_status': lane['status'] if lane else None, 'lane_by': lane and lane['by'],
                    'receiver_shot_at_catch': vi['atCatch']['receiverShot']['status'],
                    'receiver_zone_at_catch': author_side(vi['atCatch']['zone'])}
        if not lane or lane['status'] in ('closed', 'interceptable'):
            flags.append('VI_LANE_DISAGREE')
    elif correct in ('shoot', 'keep'):
        vi_check = {'holder_shot': vi['holderShot']['status'], 'nearest': vi['holderShot']['nearest'], 'd': vi['holderShot']['d']}
        if correct == 'shoot' and vi['holderShot']['status'] == 'contested':
            flags.append('VI_SHOT_DISAGREE')
    else:
        vi_check = {'holder_separation': next(s for s in vi['separation'] if s['attacker'] == h)}
    ids = list(offered)
    options = []
    for i, oid in enumerate(ids):
        options.append({'id': chr(97 + i), 'act': oid, 'label': opt_label(oid, play, vi), 'correct': oid == correct,
                        'sim_value': next(v for v, o in ranked if o == oid),
                        'feedback': ('Yes. ' if oid == correct else 'Not the best read. ') +
                        feedback_line(oid, correct, vi, ranked, vi.get('atCatch'))})
    tell = None
    if recv:
        tell = next((d for d, o in vi['matchups'].items() if o == recv), None)
    else:
        tell = vi['holderShot']['nearest'] if vi.get('holderShot') else None
    focus = [x for x in (tell,) if x]
    prompt = f"{ctx} You are {h} with the ball." + (f" Watch {tell}." if tell else '') + ' What is the best read?'
    e2al, link_kind = e2al_of(pid)
    item = {
        'id': None, 'kind': 'read', 'level': level, 'concept': concept_of(pid, play),
        'situation': {'play': pid, 't': fr['t'], 'mark': mark, 'clip_from': 0.0, 'freeze_t': fr['t'],
                      'answer_replay': [fr['t'], round(min(play['duration'], evid['event_t0'] + 1.6), 2)]},
        'prompt': prompt, 'focus': focus, 'options': options, 'answer': next(o['id'] for o in options if o['correct']),
        'answer_act': correct,
        'justification': f"The validated play does it: \"{play['title']}\". " + (play.get('notes') or [''])[-1],
        'visual_explanation': {'freeze_t': fr['t'], 'vi_layers': vi_layers_for(correct, 'read'), 'focus': focus + ([recv] if recv else [h]),
                               'max_overlays': 2, 'then_play_to': options and round(min(play['duration'], evid['event_t0'] + 1.6), 2)},
        'linked_learn': {'e2al': e2al, 'link': link_kind} if e2al else None,
        'checks': {'play_validator': tp, 'play_sha256': sha(os.path.join(PLAYS, f'{pid}.json')), 'answer_evidence': evid,
                   'decision_sim': {'model': 'v3', 'ranking_offered': ranked, 'best_offered': sim_best, 'margin': margin,
                                    'jitter_best': jit, 'top_all': all_opts[0]['id'] if all_opts else None},
                   'vi': vi_check},
        'flags': flags, 'status': 'COACH_REVIEW' if any(f.endswith('DISAGREE') for f in flags) else 'AUTO_AGREE',
        'review': 'REVIEW_REQUIRED (coach)',
    }
    return item, vi


def build_who_left(read_item, vi, play):
    """from a pass read whose receiver's own defender has left him (>= WHO_LEFT_MIN_M): who left his man?"""
    recv = read_item['answer_act'].split(':')[1]
    guard = next((d for d, o in vi['matchups'].items() if o == recv), None)
    if not guard:
        return None
    gd = DS.dist(vi['pos'][guard], vi['pos'][recv])
    if gd < WHO_LEFT_MIN_M:
        return None
    h = vi['holder']
    others = sorted((d for d in vi['matchups'] if d != guard),
                    key=lambda d: DS.dist(vi['pos'][d], vi['pos'][h]))   # defenders nearest the ball = plausible
    level = 'intermediate' if read_item['level'] == 'foundation' else read_item['level']
    opts_ids = [guard] + others[:N_OPTIONS[level] - 1]
    committed = [c['defender'] for c in vi['committedHelp']]
    roles = {r['defender']: r['roles'] for r in vi['roles']}
    # accepted VI evidence: committed help, or a help-type role; 'on-ball' = he left his man to take the ball (switch / help on
    # the drive), which is also leaving his man (his man is not the holder by construction)
    flags = [] if guard in committed or set(roles.get(guard, [])) & {'help', 'tag', 'low-man', 'on-ball', 'x-out'} else ['VI_ROLE_DISAGREE']
    options = []
    for i, d in enumerate(opts_ids):
        man = vi['matchups'][d]; dd = round(DS.dist(vi['pos'][d], vi['pos'][man]), 2)
        options.append({'id': chr(97 + i), 'act': d, 'label': f"{d} (guards {man})", 'correct': d == guard,
                        'feedback': ('Yes. ' if d == guard else 'No. ') + f"{d} is {dd} m from his man {man}" +
                        (f"; VI role: {', '.join(roles.get(d, [])) or 'none'}." )})
    s = read_item['situation']
    return {
        'id': None, 'kind': 'who_left', 'level': level, 'concept': read_item['concept'],
        'situation': dict(s), 'prompt': f"Freeze the play. {h} has the ball. One defender has left his man to help. Who?",
        'focus': [h], 'options': options, 'answer': 'a', 'answer_act': guard,
        'justification': f"{guard} guards {recv} (play matchup) and is {round(gd, 2)} m from him at the freeze: that is "
                         f"why the read is {read_item['answer_act']}.",
        'visual_explanation': {'freeze_t': s['t'], 'vi_layers': vi_layers_for('', 'who_left'), 'focus': [guard, recv],
                               'max_overlays': 2, 'then_play_to': s['answer_replay'][1]},
        'linked_learn': read_item['linked_learn'],
        'checks': {'play_validator': read_item['checks']['play_validator'], 'play_sha256': read_item['checks']['play_sha256'],
                   'answer_evidence': {'guard': guard, 'receiver': recv, 'guard_to_man_m': round(gd, 2), 'min_m': WHO_LEFT_MIN_M},
                   'decision_sim': None, 'vi': {'committed_help': committed, 'guard_roles': roles.get(guard, [])}},
        'flags': flags, 'status': 'COACH_REVIEW' if flags else 'AUTO_AGREE', 'review': 'REVIEW_REQUIRED (coach)',
        'derived_from': read_item['id'],
    }


def mistake_text(title):
    return re.sub(r'^E2AL-\d+( ch\d+)? mistake( \d+)?:\s*', '', title).strip()


def build_coach_eye(spec, rejected):
    pid, level, fam = spec
    tp = validate_play(pid)
    if not tp['ok']:
        rejected.append({'play': pid, 'kind': 'coach_eye', 'reason': f"validator FAIL {tp['passed']}/{tp['passed'] + tp['failed']}"})
        return None
    play = load_play(pid)
    sibs = sorted(f[:-5] for f in os.listdir(PLAYS) if f.startswith(fam) and f.endswith('.json') and f[:-5] != pid)
    sib_txt = []
    for s in sibs:
        t = mistake_text(load_play(s)['title'])
        if t and t != mistake_text(play['title']) and 'correct' not in t.lower() and t not in sib_txt:
            sib_txt.append((s, t))
    # deterministic, varied distractors: rotate the sibling list by the play's index
    k = (sibs.index(pid) if pid in sibs else len(pid)) % max(1, len(sib_txt))
    sib_txt = sib_txt[k:] + sib_txt[:k]
    n = N_OPTIONS[level] - 1
    if len(sib_txt) < n:
        rejected.append({'play': pid, 'kind': 'coach_eye', 'reason': 'not enough sibling mistakes for distractors'})
        return None
    claim_at = next((c.get('at') for c in play.get('claims', []) if c.get('at')), None)
    t_err = float(play['marks'][claim_at]) if claim_at in play.get('marks', {}) else round(play['duration'] * 0.6, 2)
    vi = vi_probe([{'play': pid, 't': t_err}])[0]
    opts = [(pid, mistake_text(play['title']))] + sib_txt[:n]
    options = [{'id': chr(97 + i), 'act': src, 'label': txt[:1].upper() + txt[1:], 'correct': src == pid,
                'feedback': ('Yes. ' if src == pid else f'That is another lesson clip ({src}), not this one. ') +
                ('The validated play shows it: ' + '; '.join(c['says'] for c in play.get('claims', [])) if src == pid and play.get('claims') else '')}
               for i, (src, txt) in enumerate(opts)]
    e2al, link_kind = e2al_of(pid)
    return {
        'id': None, 'kind': 'coach_eye', 'level': level, 'concept': concept_of(pid, play),
        'situation': {'play': pid, 't': round(t_err, 3), 'mark': claim_at, 'clip_from': 0.0, 'freeze_t': play['duration'],
                      'answer_replay': [max(0.0, round(t_err - 1.5, 2)), round(min(play['duration'], t_err + 1.0), 2)]},
        'prompt': 'Coach\'s eye. Watch the whole clip. What went wrong?', 'focus': [],
        'options': options, 'answer': 'a', 'answer_act': pid,
        'justification': f"Lesson clip {pid}: \"{play['title']}\". " + ' '.join(play.get('notes') or [])[:300],
        'visual_explanation': {'freeze_t': round(t_err, 3), 'vi_layers': vi_layers_for('', 'coach_eye'), 'focus': [],
                               'max_overlays': 2, 'then_play_to': round(min(play['duration'], t_err + 1.0), 2)},
        'linked_learn': {'e2al': e2al, 'link': link_kind} if e2al else None,
        'checks': {'play_validator': tp, 'play_sha256': sha(os.path.join(PLAYS, f'{pid}.json')),
                   'answer_evidence': {'source': 'play title (coached) + narration claims validated by test-play.mts',
                                       'claims': [c.get('says') for c in play.get('claims', [])]},
                   'decision_sim': None,
                   'vi': {'roles_at_error': {r['defender']: r['roles'] for r in vi['roles'] if r['roles']},
                          'spacing_note': 'VI roles shown for the explanation; no automatic mistake classifier (not claimed)'}},
        'flags': ['NO_AUTOMATIC_CROSSCHECK'], 'status': 'AUTO_AGREE', 'review': 'REVIEW_REQUIRED (coach)',
    }


def shuffle_options(item):
    """stable, hash-based option order so the answer is not always 'a' (the player re-randomises per attempt)"""
    h = int(hashlib.sha1(item['id'].encode()).hexdigest(), 16)
    opts = item['options'][:]
    order = sorted(range(len(opts)), key=lambda i: (h >> (i * 7)) % 997)
    opts = [opts[i] for i in order]
    for i, o in enumerate(opts):
        o['id'] = chr(97 + i)
    item['options'] = opts
    item['answer'] = next(o['id'] for o in opts if o['correct'])


def dedupe_report(items):
    """overlap with the existing Lab RTD (3 scenarios) and the Learn IQ V03 (110 situations, read-only branch)"""
    out = {'rtd': [], 'learn_iq_v03': [], 'note': ''}
    try:
        rtd = json.load(open(os.path.join(REPO, 'interactive', 'read-the-defense', 'scenarios.json')))['questions']
    except Exception:
        rtd = []
    try:
        raw = subprocess.run(['git', 'show', 'origin/claude/project-thread-yavgx0:interactive/learn-iq/scenarios.json'],
                             cwd=REPO, capture_output=True, text=True).stdout
        iq = json.loads(raw)['questions'] if raw else []
    except Exception:
        iq = []
        out['note'] = 'Learn IQ V03 not readable here'

    def norm(p):   # 'E2AL-003/e2al3-r2' -> 'e2al3-r2'; 'E2AL-004/drop-pop' -> 'e2al4-drop-pop'
        if '/' not in p:
            return p
        ep, name = p.split('/', 1)
        n = int(ep.split('-')[1])
        return name if name.startswith('e2al') else f"e2al{'' if n == 1 else n}-{name}"
    for it in items:
        p, t = it['situation']['play'], it['situation']['t']
        for q in rtd:
            if q['stem_play'] == p and abs(q['t_question'] - t) < 0.5:
                out['rtd'].append({'item': it['id'], 'rtd': q['scenario_id']})
        for q in iq:
            qp = norm(q.get('stem_play') or q.get('play') or '')
            qt = q.get('t_question') or 0
            if qp == p and abs(qt - t) < 0.5:
                out['learn_iq_v03'].append({'item': it['id'], 'iq': q['scenario_id'], 'iq_mode': q.get('mode')})
    return out


def generate():
    keep = DS.MODEL
    rejected, items = [], []
    try:
        reads = []
        for spec in READS:
            it, vi = build_read(spec, rejected)
            if it:
                it['id'] = f"LL-R{len(reads) + 1:03d}-{spec[0]}"
                reads.append((it, vi))
        n = 0
        who = []
        for it, vi in reads:
            if it['answer_act'].startswith('pass:'):
                w = build_who_left(it, vi, None)
                if w and n < WHO_LEFT_MAX:
                    n += 1; w['id'] = f"LL-W{n:03d}-{it['situation']['play']}"; who.append(w)
        eye = []
        for spec in COACH_EYE:
            c = build_coach_eye(spec, rejected)
            if c:
                c['id'] = f"LL-C{len(eye) + 1:03d}-{spec[0]}"; eye.append(c)
        items = [r for r, _ in reads] + who + eye
    finally:
        DS.MODEL = keep
    for it in items:
        shuffle_options(it)
    flagged = [it for it in items if it['status'] == 'COACH_REVIEW']
    doc = {'schema': SCHEMA, 'generator': 'tools/lab/learnlab/gen_items.py',
           'status': 'CANDIDATE - REVIEW_REQUIRED (coach); answers come from validated plays, checked by decision_sim v3 + VI',
           'disclaimer': 'decision_sim values are heuristic expected-points proxies, not probabilities; VI thresholds are coaching heuristics',
           'levels': list(LEVELS), 'n_options': N_OPTIONS,
           'counts': {'items': len(items), 'read': sum(i['kind'] == 'read' for i in items),
                      'who_left': sum(i['kind'] == 'who_left' for i in items), 'coach_eye': sum(i['kind'] == 'coach_eye' for i in items),
                      'by_level': {lv: sum(i['level'] == lv for i in items) for lv in LEVELS},
                      'coach_review': len(flagged), 'rejected': len(rejected)},
           'items': items, 'rejected': rejected}
    doc['dedupe'] = dedupe_report(items)
    return doc


def report_md(doc):
    c = doc['counts']
    L = ['# learnlab 7.1 - visual Basketball IQ items (generated)', '',
         f"{c['items']} items ({c['read']} read, {c['who_left']} who_left, {c['coach_eye']} coach_eye); by level {c['by_level']}; "
         f"{c['coach_review']} flagged for coach review; {c['rejected']} specs rejected.", '',
         'Answers = what the validated play does (ball script) and says (title). decision_sim v3 + VI are CHECKS: a '
         'disagreement is flagged, never hidden, never auto-corrected.', '',
         '| id | level | play @ t | answer | sim best (offered) | margin | flags |', '|---|---|---|---|---|---|---|']
    for it in doc['items']:
        ds = it['checks'].get('decision_sim') or {}
        L.append(f"| {it['id']} | {it['level']} | {it['situation']['play']} @ {it['situation']['t']} | {it['answer_act']} | "
                 f"{ds.get('best_offered', '-')} | {ds.get('margin', '-')} | {', '.join(it['flags']) or 'OK'} |")
    L += ['', '## For coach review', '']
    for it in doc['items']:
        if it['status'] == 'COACH_REVIEW':
            ds = it['checks'].get('decision_sim') or {}
            L.append(f"- **{it['id']}** ({', '.join(it['flags'])}): play answer `{it['answer_act']}`; sim ranking "
                     f"{ds.get('ranking_offered')}; VI {it['checks'].get('vi')}")
    L += ['', '## Rejected specs', ''] + [f"- {r['play']} ({r['kind']}): {r['reason']}" for r in doc['rejected']]
    d = doc['dedupe']
    L += ['', '## Overlap with existing assessments', '',
          f"- Read the Defense: {d['rtd'] or 'none'}", f"- Learn IQ V03 (same play, |dt| < 0.5 s): {d['learn_iq_v03'] or 'none'} {d['note']}"]
    return '\n'.join(L) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(HERE, 'items.json'))
    a = ap.parse_args()
    doc = generate()
    json.dump(doc, open(a.out, 'w'), indent=1)
    md = report_md(doc)
    open(os.path.join(os.path.dirname(a.out), 'items_report.md'), 'w').write(md)
    print(md)
    return 0


if __name__ == '__main__':
    sys.exit(main())
