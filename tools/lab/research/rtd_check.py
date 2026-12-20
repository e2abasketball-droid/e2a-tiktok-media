#!/usr/bin/env python3
"""E2A Innovation Lab (Wave C, 2026-12-20): Read the Defense QUALITY CHECK with the decision simulator.

For every question in interactive/read-the-defense/scenarios.json the stem play is sampled at t_question and the decision
simulator (tools/lab/research/decision_sim.py, models v1 and v2) ranks the holder's options. Each RTD option is mapped to
a sim option (target O1 = the holder keeps it: "pull up"/"shoot" -> shoot, "attack"/"drive" -> drive, otherwise the better
of the two; any other target -> pass:<target>). Flags, for COACH REVIEW (this script never changes an RTD answer):
  DISAGREE      the best RTD option according to the sim is not the option marked correct
  CLOSE         the top two RTD options are within CLOSE_MARGIN (0.1) of each other (ambiguous frame)
  CLOSE_ALL     the top two of ALL sim options are within CLOSE_MARGIN (the sim sees an option the quiz does not offer)
  UNSTABLE      the sim's best RTD option changes within +-0.2 s of t_question while the holder still has the ball
                ('released' = ball already gone at that offset, not counted)
Scores are heuristic expected-points PROXIES, never probabilities.

  python3 tools/lab/research/rtd_check.py [--out-dir docs/innovation-lab/research/rtd_check]   # writes JSON + MD
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decision_sim as DS  # noqa: E402

REPO = DS.REPO
SCEN = os.path.join(REPO, 'interactive', 'read-the-defense', 'scenarios.json')
CLOSE_MARGIN = 0.1
JITTER = (-0.2, -0.1, 0.1, 0.2)


def sim_id(opt, holder):
    if opt['target'] != holder:
        return f"pass:{opt['target']}"
    lab = opt['label'].lower()
    if 'pull' in lab or 'shoot' in lab or 'shot' in lab:
        return 'shoot'
    if 'attack' in lab or 'drive' in lab:
        return 'drive'
    return 'keep'          # best of shoot / drive


def score_rtd(opts, q, holder):
    val = {o['id']: o['value'] for o in opts}
    out = []
    for o in q['options']:
        sid = sim_id(o, holder)
        v = max(val.get('shoot', 0), val.get('drive', 0)) if sid == 'keep' else val.get(sid, 0.0)
        out.append({'rtd_option': o['id'], 'target': o['target'], 'sim_option': sid, 'value': round(v, 3),
                    'correct': bool(o['correct'])})
    return sorted(out, key=lambda r: (-r['value'], r['rtd_option']))


def check_question(q, model):
    DS.MODEL = DS.MODEL_NAMES[model]
    play, frames = DS.cached_dump(q['stem_play'])
    fr = DS.frame_at(frames, q['t_question']); holder = fr.get('h')
    opts = DS.options(play, fr) or []
    rtd = score_rtd(opts, q, holder)
    correct = next(r['rtd_option'] for r in rtd if r['correct'])
    flags = []
    if rtd[0]['rtd_option'] != correct:
        flags.append('DISAGREE')
    m_rtd = round(rtd[0]['value'] - rtd[1]['value'], 3) if len(rtd) > 1 else None
    if m_rtd is not None and m_rtd < CLOSE_MARGIN:
        flags.append('CLOSE')
    m_all = round(opts[0]['value'] - opts[1]['value'], 3) if len(opts) > 1 else None
    if m_all is not None and m_all < CLOSE_MARGIN:
        flags.append('CLOSE_ALL')
    jit = {}
    for dt in JITTER:
        f2 = DS.frame_at(frames, q['t_question'] + dt)
        o2 = DS.options(play, f2) or []
        jit[f'{dt:+.1f}'] = score_rtd(o2, q, f2.get('h'))[0]['rtd_option'] if o2 and f2.get('h') == holder else 'released'
    if any(v not in (rtd[0]['rtd_option'], 'released') for v in jit.values()):
        flags.append('UNSTABLE')
    return {'scenario_id': q['scenario_id'], 'stem_play': q['stem_play'], 't_question': q['t_question'], 't_frame': fr['t'],
            'holder': holder, 'model': model, 'rtd_correct': correct, 'sim_best_rtd': rtd[0]['rtd_option'],
            'margin_rtd_top2': m_rtd, 'sim_top_all': opts[0]['id'] if opts else None, 'margin_all_top2': m_all,
            'rtd_ranking': rtd, 'sim_ranking': [(o['id'], o['value']) for o in opts],
            'explain': [o.get('explain') for o in opts[:3] if o.get('explain')],
            'jitter_best': jit, 'flags': flags}


def run(models=('v1', 'v2', 'v3')):
    doc = json.load(open(SCEN))
    keep = DS.MODEL
    try:
        rows = [check_question(q, m) for q in doc['questions'] for m in models]
    finally:
        DS.MODEL = keep
    return {'schema': 'e2a.lab.rtd_check/v1', 'source': os.path.relpath(SCEN, REPO), 'close_margin': CLOSE_MARGIN,
            'note': 'heuristic expected-points proxy, not probabilities; flags are for COACH REVIEW, RTD answers unchanged',
            'rows': rows}


def to_md(res):
    L = ['# Read the Defense - decision simulator check', '',
         f"Source `{res['source']}`. Scores are heuristic expected-points proxies (not probabilities). "
         f"Flags are for coach review; no RTD answer was changed. CLOSE = top-two RTD options within {res['close_margin']}.", '',
         '| scenario | model | holder | RTD answer | sim best (RTD options) | margin | sim top (all) | margin all | +-0.2 s | flags |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for r in res['rows']:
        jit = ' '.join(f"{k}:{v}" for k, v in r['jitter_best'].items())
        L.append(f"| {r['scenario_id']} | {r['model']} | {r['holder']} | {r['rtd_correct']} | {r['sim_best_rtd']} | "
                 f"{r['margin_rtd_top2']} | {r['sim_top_all']} | {r['margin_all_top2']} | {jit} | "
                 f"{', '.join(r['flags']) or 'OK'} |")
    L += ['', '## For coach review', '']
    flagged = [r for r in res['rows'] if r['flags']]
    if not flagged:
        L.append('Nothing flagged.')
    for r in flagged:
        L.append(f"- **{r['scenario_id']}** ({r['model']}): {', '.join(r['flags'])}. RTD ranking by the sim: " +
                 ', '.join(f"{x['rtd_option']}={x['value']}" for x in r['rtd_ranking']) + '.')
        for e in r['explain']:
            L.append(f"  - {e}")
    return '\n'.join(L) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out-dir', default=os.path.join(REPO, 'docs', 'innovation-lab', 'research', 'rtd_check'))
    a = ap.parse_args()
    res = run()
    os.makedirs(a.out_dir, exist_ok=True)
    json.dump(res, open(os.path.join(a.out_dir, 'rtd_check.json'), 'w'), indent=1)
    md = to_md(res)
    open(os.path.join(a.out_dir, 'rtd_check.md'), 'w').write(md)
    print(md)
    return 0


if __name__ == '__main__':
    sys.exit(main())
