#!/usr/bin/env python3
"""E2A INNOVATION LAB - F1 tactical validator for "Read the Defense" scenarios (2026-12-19).

For every question it checks, on the engine's own frames, that the answer marked correct is what the court shows:
  ONE_CORRECT         exactly one option is correct, and it has a simulated branch play
  BRANCH_MATCHES_STEM the branch play equals the stem up to the question frame (<= 0.05 m per player): the user sees the
                      same situation he answers about
  TELL_VISIBLE        open_teammate: at t_question the answer target is the option team-mate with the MOST space (nearest
                      defender distance) and has >= 2.0 m; shooter_space: the shooter has >= min_space and the big is
                      >= big_far away at the release mark of the branch
  BRANCH_DELIVERS     the correct branch really passes to / shoots with the answer target
It flags; a coach still has to sign the reading off (status stays CANDIDATE).
  python3 -I tools/lab/validate_read_the_defense.py interactive/read-the-defense/scenarios.json [--out report.md]
"""
import json
import math
import sys


def frame(play, t):
    F = play['frames']
    return F[max(0, min(len(F) - 1, int(round(t * play['fps']))))]


def space(f, pid, team):
    return min(math.dist(f['P'][pid][:2], f['P'][d][:2]) for d, tm in team.items() if tm != team[pid])


def validate(doc):
    rows = []
    for q in doc['questions']:
        sid = q['scenario_id']
        stem = doc['plays'][q['stem_play']]
        team = {p['id']: p['team'] for p in stem['players']}
        corr = [o for o in q['options'] if o['correct']]
        rows.append((sid, 'ONE_CORRECT', len(corr) == 1 and bool(corr[0]['branch_play']), len(corr)))
        if len(corr) != 1:
            continue
        c = corr[0]; br = doc['plays'][c['branch_play']]
        dev = 0.0
        for f in stem['frames']:
            if f['t'] > q['t_question']:
                break
            g = frame(br, f['t'])
            dev = max(dev, max(math.dist(f['P'][k][:2], g['P'][k][:2]) for k in f['P']))
        rows.append((sid, 'BRANCH_MATCHES_STEM', dev <= 0.05, f'max dev {dev:.3f} m'))
        r = q['rule']; fq = frame(stem, q['t_question'])
        if r['type'] == 'open_teammate':
            sp = {o['target']: round(space(fq, o['target'], team), 2) for o in q['options'] if o['target'] != 'O1'}
            best = max(sp, key=sp.get)
            rows.append((sid, 'TELL_VISIBLE', best == r['answer_target'] == c['target'] and sp[best] >= 2.0, sp))
        else:
            import os
            pp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'template', 'tactical', 'plays',
                              f"{c['branch_play']}.json")
            marks = json.load(open(pp)).get('marks', {})
            fr_ = frame(br, float(marks.get('release', q['t_question'])))
            s = space(fr_, r['answer_target'], team)
            far = math.dist(fr_['P'][r['big']][:2], fr_['P'][r['answer_target']][:2])
            rows.append((sid, 'TELL_VISIBLE', s >= r['min_space_m'] and far >= r['big_far_m'],
                         {'shooter_space_m': round(s, 2), 'big_dist_m': round(far, 2)}))
        # BRANCH_DELIVERS: the ball ends with the answer target in the air (pass to him, or his own shot)
        tgt = c['target']
        got = any(f['h'] == tgt for f in br['frames'] if f['t'] > q['t_question']) and \
            any(f['fl'] in ('shot', 'layup') for f in br['frames'] if f['t'] > q['t_question'])
        rows.append((sid, 'BRANCH_DELIVERS', got, tgt))
    return rows


def main():
    doc = json.load(open(sys.argv[1]))
    rows = validate(doc)
    ok = all(r[2] for r in rows)
    md = ['# Read the Defense - tactical validation', '', f"{sum(r[2] for r in rows)}/{len(rows)} PASS", '',
          '| | scenario | check | value |', '|---|---|---|---|'] + \
         [f"| {'PASS' if r[2] else 'FAIL'} | {r[0]} | {r[1]} | {json.dumps(r[3])} |" for r in rows]
    txt = '\n'.join(md) + '\n'
    if '--out' in sys.argv:
        open(sys.argv[sys.argv.index('--out') + 1], 'w').write(txt)
    print(txt)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
