#!/usr/bin/env python3
"""E2A Automated Video Score (Innovation Lab S2, team H qa3).

Seven sub-scores with the owner's weights. Every number is DERIVED FROM REAL CHECK OUTPUTS (no invented scores) and comes
with a justification line and a tag:
  OBJECTIVE      measured by a check with a rule or a physical/owner number (loudness, blink frames, FIBA rule, contracts)
  ESTIMATE       a formula over heuristic outputs (inferred screens, text geometry, shot lengths): useful to compare versions
  HUMAN-PENDING  no automatic signal for this part: NO number is given; the total reports the weight it covers

  weights: tactical accuracy 25 | animation realism 20 | educational clarity 15 | visual quality 15 | narration & mix 10 |
           rhythm & structure 10 | brand consistency 5

Penalty formula (same for every check-based sub-score, so versions compare fairly):
  score = 100 * (1 - min(1, 0.25 * E)) * (1 - min(0.4, 0.04 * H))
  E = distinct ERROR keys (check + player/time span), H = distinct HEURISTIC keys of the checks that feed the sub-score.

  python3 -I tools/lab/qc/video_score.py --name "Last Man V002" --mp4 MASTER.mp4 --clean CLEAN.mp4 --srt S.srt \
      --plays R=lm2-right.json W=lm2-wrong.json --edit-map plates-meta.json --words words.json \
      --voice v.wav --music m.wav [--mix mix.wav] [--vq-json cached_visual_qa.json] --out DIR
"""
import argparse
import collections
import json
import os
import subprocess
import sys
import tempfile
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(LAB))
TEMPLATE = os.path.join(REPO, 'template')
sys.path[:0] = [HERE, LAB]
import bb_checks as BB  # noqa: E402
import motion_checks as MC  # noqa: E402
import video_checks as VC  # noqa: E402

WEIGHTS = collections.OrderedDict([('tactical_accuracy', 25), ('animation_realism', 20), ('educational_clarity', 15),
                                   ('visual_quality', 15), ('narration_mix', 10), ('rhythm_structure', 10), ('brand_consistency', 5)])


def penalty_score(findings):
    E = {(f['check'], f.get('player'), round(f.get('t0') or 0, 0)) for f in findings if f['cls'] == 'ERROR'}
    H = {(f['check'], f.get('player'), round(f.get('t0') or 0, 0)) for f in findings if f['cls'] == 'HEURISTIC'}
    s = 100 * (1 - min(1, 0.25 * len(E))) * (1 - min(0.4, 0.04 * len(H)))
    return round(s, 1), len(E), len(H)


def top(findings, cls, n=4):
    c = collections.Counter(f['check'] for f in findings if f['cls'] == cls)
    return ', '.join(f'{k} x{v}' for k, v in c.most_common(n)) or 'none'


def resolve(p):
    if os.path.exists(p):
        return p
    q = os.path.join(TEMPLATE, 'tactical', 'plays', p + '.json')
    if os.path.exists(q):
        return q
    raise SystemExit(f'play not found: {p}')


def dump(play_path, hz, td):
    out = os.path.join(td, f'{os.path.basename(play_path)}.{hz}.json')
    subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', os.path.abspath(play_path), out, str(hz)],
                   cwd=TEMPLATE, check=True, capture_output=True)
    return out


# ------------------------------------------------------------------ sub-scores
def tactical_and_realism(plays, edit_map, words):
    """plays {key: path}. Tactical = bb_checks (screens, bounds, spacing, formation, defence, 3 s, backcourt) + ball_state
    (travel / double dribble, FIBA). Realism = root kinematics (POS_JUMP, SPEED, ACCEL, YAW, FACING) + body overlap +
    e2a_ball_control + e2a_ball_rules_ext (ball physics / hands). Narration consistency is returned for clarity."""
    import qc2
    tac, rea, narr, ran = [], [], {'checked': 0, 'bad': 0, 'skipped': 0, 'findings': []}, []
    td = tempfile.mkdtemp(prefix='vscore_')
    for key, pp in plays.items():
        play = json.load(open(pp))
        d30 = dump(pp, 30, td)
        D = json.load(open(d30))
        mapper = BB.time_mapper(edit_map, key) if edit_map else None
        F, info = BB.run_all(play, D, words if words else None, mapper)
        for f in F:
            f['play'] = key
        tac += [f for f in F if not f['check'].startswith('NARRATION')]
        nf = [f for f in F if f['check'].startswith('NARRATION_') and f['cls'] != 'HUMAN']
        if 'narration' in info:
            narr['checked'] += info['narration']['checked_assertions']
            narr['skipped'] += len(info['narration']['skipped_hypothetical'])
            narr['bad'] += len(nf)
            narr['findings'] += nf
        d60 = dump(pp, 60, td)
        r, _ = qc2.existing_ball_state(pp, d60)
        tac += [dict(f, play=key) for f in r if f['cls'] != 'HUMAN']
        r, _ = qc2.existing_ball(pp, d60)
        rea += [dict(f, play=key) for f in r if f['cls'] != 'HUMAN']
        D60 = json.load(open(d60))
        S = MC.series(D60)
        rea += [dict(f, play=key) for f in MC.kinematics(D60, S) + MC.bodies(D60)]
        ran.append(f'{key}={os.path.basename(pp)}')
    return tac, rea, narr, ran


def run(a):
    os.makedirs(a.out, exist_ok=True)
    plays = dict(kv.split('=', 1) for kv in (a.plays or []))
    plays = {k: resolve(v) for k, v in plays.items()}
    edit_map = json.load(open(a.edit_map)) if a.edit_map else None
    words = None
    if a.words:
        w = json.load(open(a.words))
        words = w['words'] if isinstance(w, dict) else w
        words = [dict(x, type=x.get('type', 'word')) for x in words]
    subs, evidence = collections.OrderedDict(), {}

    # visual QA (one decode) - cached report allowed (it is the same tool's JSON)
    vq = None
    if a.vq_json and os.path.exists(a.vq_json):
        vq = json.load(open(a.vq_json))
    elif a.mp4:
        import visual_qa as VQ
        F, meas = VQ.run(a.mp4, a.clean, a.srt, a.cuts)
        vq = {'findings': F, 'measures': meas}
        json.dump(vq, open(os.path.join(a.out, 'visual_qa.json'), 'w'), indent=1, default=float)
    info = VC.probe(a.mp4) if a.mp4 else None

    # 1 + 2 tactical / realism
    if plays:
        tac, rea, narr, ran = tactical_and_realism(plays, edit_map, words)
        s, e, h = penalty_score(tac)
        subs['tactical_accuracy'] = {'score': s, 'tag': 'OBJECTIVE' if e else 'ESTIMATE',
                                     'why': f'bb_checks + ball_state on {len(plays)} play(s) [{", ".join(ran)}]: {e} ERROR keys ({top(tac, "ERROR")}), '
                                            f'{h} HEURISTIC keys ({top(tac, "HEURISTIC")}). HUMAN-PENDING inside: coach review of the read.'}
        s, e, h = penalty_score(rea)
        subs['animation_realism'] = {'score': s, 'tag': 'ESTIMATE',
                                     'why': f'root kinematics vs cited human limits + body overlap + ball/hand validators: {e} ERROR keys '
                                            f'({top(rea, "ERROR")}), {h} HEURISTIC ({top(rea, "HEURISTIC")}). Root only (V3.3 skeleton not solved '
                                            'here): feet / joints = HUMAN-PENDING.'}
        evidence['tactical'] = tac
        evidence['realism'] = rea
    else:
        narr = None
        for k in ('tactical_accuracy', 'animation_realism'):
            subs[k] = {'score': None, 'tag': 'HUMAN-PENDING', 'why': 'no canonical play given: nothing measured'}

    vf = vq['findings'] if vq else []
    vm = vq['measures'] if vq else {}
    # 3 educational clarity: narration consistency + subtitle readability
    parts, why = [], []
    if narr and narr['checked']:
        ok = max(0, narr['checked'] - narr['bad']) / narr['checked']
        parts.append(100 * ok)
        why.append(f'narration vs play: {narr["checked"] - narr["bad"]}/{narr["checked"]} event assertions match the play '
                   f'({narr["skipped"]} hypothetical sentences skipped)')
        evidence['narration'] = narr['findings']
    if vm.get('text'):
        g = vm['text'].get('groups', [])
        bad = {(f['check']) for f in vf if f['check'].startswith('SUB_')}
        nbad_groups = sum(1 for x in g if (x.get('line_px') or 99) < 38 or (x.get('contrast') or 9) < 3.0 or (x['t1'] - x['t0']) < 0.7)
        rd = 100 * (1 - nbad_groups / max(1, len(g)))
        parts.append(rd)
        why.append(f'burned-in text: {len(g) - nbad_groups}/{len(g)} groups readable (>= 0.7 s, line >= 38 px, WCAG >= 3:1); '
                   f'median line {vm["text"].get("median_line_px_1920")} px, median contrast {vm["text"].get("median_contrast")}:1; flags {sorted(bad) or "none"}')
    if parts:
        subs['educational_clarity'] = {'score': round(float(np.mean(parts)), 1), 'tag': 'ESTIMATE',
                                       'why': '; '.join(why) + '. HUMAN-PENDING inside: does the viewer learn the concept?'}
    else:
        subs['educational_clarity'] = {'score': None, 'tag': 'HUMAN-PENDING', 'why': 'no words and no CLEAN twin: nothing measured'}

    # 4 visual quality
    if vq:
        vis = [f for f in vf if not f['check'].startswith(('SUB_TOO_SHORT', 'SUB_TOO_SMALL', 'SUB_CONTRAST', 'SRT_', 'FROZEN', 'LOCAL_DROPOUT'))]
        s, e, h = penalty_score(vis)
        subs['visual_quality'] = {'score': s, 'tag': 'OBJECTIVE' if e else 'ESTIMATE',
                                  'why': f'visual_qa: {e} ERROR keys ({top(vis, "ERROR")}), {h} HEURISTIC keys ({top(vis, "HEURISTIC")}); '
                                         f'sharpness median {vm.get("sharpness_median")}; FROZEN spans (planned freezes are style) and LOCAL_DROPOUT (low precision: player occlusion) are listed in evidence but not scored.'}
        evidence['visual'] = vis
    else:
        subs['visual_quality'] = {'score': None, 'tag': 'HUMAN-PENDING', 'why': 'no MP4'}

    # 5 narration & mix
    import audio_hook as AH
    if a.mp4 or a.voice or a.mix:
        af, am = AH.run({'voice': a.voice, 'music': a.music, 'sfx': a.sfx, 'mix': a.mix, 'mp4': a.mp4, 'words': None})
        af = [f for f in af if f['cls'] != 'HUMAN']
        s, e, h = penalty_score(af)
        lo = am.get('loudness') or {}
        subs['narration_mix'] = {'score': s, 'tag': 'OBJECTIVE',
                                 'why': f'audio hook [{", ".join(am["ran"])}]: {e} ERROR ({top(af, "ERROR")}), {h} HEURISTIC ({top(af, "HEURISTIC")}); '
                                        f'loudness {lo.get("lufs")} LUFS / TP {lo.get("true_peak")} dBFS (owner -14 +-1, <= -1). HUMAN-PENDING inside: listening.'}
        evidence['audio'] = af
    else:
        subs['narration_mix'] = {'score': None, 'tag': 'HUMAN-PENDING', 'why': 'no audio input'}

    # 6 rhythm & structure: shot length, longest static stretch, voice gaps, hook
    if info and vm:
        cuts = sorted(set([0.0] + list(a.cuts or vm.get('cuts_measured', [])) + [info['duration']]))
        shots = np.diff(cuts)
        pts, why = [], []
        asl = float(np.mean(shots))
        pts.append(100 if 2.0 <= asl <= 6.0 else max(0, 100 - 25 * min(abs(asl - 2.0), abs(asl - 6.0))))
        why.append(f'average shot {asl:.1f} s over {len(shots)} shots (target 2-6 s)')
        longest = float(shots.max())
        pts.append(100 if longest <= 9 else max(0, 100 - 10 * (longest - 9)))
        why.append(f'longest shot {longest:.1f} s (<= 9 s)')
        if words:
            ws = [w for w in words if w.get('type', 'word') == 'word']
            gaps = [b['start'] - a_['end'] for a_, b in zip(ws[:-1], ws[1:])]
            long_g = [g for g in gaps if g > 2.9]
            pts.append(100 if not long_g else max(0, 100 - 30 * len(long_g)))
            why.append(f'voice gaps > 2.9 s: {len(long_g)} (max {max(gaps):.2f} s); first word at {ws[0]["start"]:.2f} s')
            pts.append(100 if ws[0]['start'] <= 1.0 else 60)
        rng = (a.duration_range or [15, 60])
        pts.append(100 if rng[0] <= info['duration'] <= rng[1] else 50)
        why.append(f'duration {info["duration"]:.1f} s (range {rng[0]}-{rng[1]})')
        subs['rhythm_structure'] = {'score': round(float(np.mean(pts)), 1), 'tag': 'ESTIMATE',
                                    'why': '; '.join(why) + '. HUMAN-PENDING inside: retention / hook quality.'}
    else:
        subs['rhythm_structure'] = {'score': None, 'tag': 'HUMAN-PENDING', 'why': 'no MP4'}

    # 7 brand consistency: palette presence on sampled frames (gold / navy) + red budget
    if a.mp4:
        RGB = VC.frames(a.mp4, 90, 160, 'rgb24')[::15].astype(np.int16)

        def near(c, tol):
            return (np.abs(RGB - np.array(c)).max(-1) <= tol)
        sat = (RGB.max(-1) - RGB.min(-1)) / np.maximum(1, RGB.max(-1))
        gold = (near((201, 162, 77), 22) & (sat > 0.55)).mean((1, 2))   # the wood floor is warm but less saturated than brand gold
        navy = near((11, 28, 61), 18).mean((1, 2))
        red = ((RGB[..., 0] > 170) & (RGB[..., 1] < 90) & (RGB[..., 2] < 90)).mean((1, 2))
        fg = float((gold > 0.002).mean())
        fn = float((navy > 0.003).mean())
        pts = [100 * min(1, fg / 0.5), 100 * min(1, fn / 0.3)]
        subs['brand_consistency'] = {'score': round(float(np.mean(pts)), 1), 'tag': 'ESTIMATE',
                                     'why': f'palette on {len(RGB)} sampled frames: gold accent (> 0.2 % px) in {fg:.0%} (target >= 50 %), navy (> 0.3 % px) in {fn:.0%} '
                                            f'(target >= 30 %), red pixels in {float((red > 0.002).mean()):.0%} of frames (red = defence errors only: '
                                            'HUMAN-PENDING whether each use is a defence error). Logo / fonts = HUMAN-PENDING.'}
    else:
        subs['brand_consistency'] = {'score': None, 'tag': 'HUMAN-PENDING', 'why': 'no MP4'}

    covered = sum(WEIGHTS[k] for k, v in subs.items() if v['score'] is not None)
    pts = sum(WEIGHTS[k] * v['score'] / 100 for k, v in subs.items() if v['score'] is not None)
    rep = {'name': a.name, 'generated': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), 'weights': WEIGHTS,
           'subscores': subs, 'points': round(pts, 1), 'covered_weight': covered,
           'score_over_covered': round(100 * pts / covered, 1) if covered else None,
           'inputs': {k: getattr(a, k) for k in ('mp4', 'clean', 'srt', 'edit_map', 'words', 'voice', 'music', 'sfx', 'mix')}, 'plays': plays,
           'evidence': evidence}
    json.dump(rep, open(os.path.join(a.out, 'video_score.json'), 'w'), indent=1, default=float)
    open(os.path.join(a.out, 'video_score.md'), 'w').write(to_md(rep))
    return rep


def to_md(rep):
    L = [f'# E2A Video Score: {rep["name"]}', '', f'Generated {rep["generated"]} by `tools/lab/qc/video_score.py`.', '',
         f'**{rep["points"]} points of the {rep["covered_weight"]} weight covered by automatic checks** '
         f'(= {rep["score_over_covered"]} / 100 on the covered part). HUMAN-PENDING parts carry no number.', '',
         '| sub-score | weight | score | points | tag | justification |', '|---|---|---|---|---|---|']
    for k, v in rep['subscores'].items():
        w = rep['weights'][k]
        sc = '-' if v['score'] is None else v['score']
        pt = '-' if v['score'] is None else round(w * v['score'] / 100, 1)
        L.append(f'| {k} | {w} | {sc} | {pt} | {v["tag"]} | {v["why"].replace("|", "/")} |')
    L += ['', 'Formula: score = 100 * (1 - min(1, 0.25 E)) * (1 - min(0.4, 0.04 H)) for check-based sub-scores (E/H = distinct ERROR /',
          'HEURISTIC keys). Evidence rows are in video_score.json (`evidence`).']
    return '\n'.join(L) + '\n'


def compare_md(reps):
    keys = list(WEIGHTS)
    L = ['| sub-score | weight | ' + ' | '.join(r['name'] for r in reps) + ' |', '|---|---|' + '---|' * len(reps)]
    for k in keys:
        L.append(f'| {k} | {WEIGHTS[k]} | ' + ' | '.join('-' if r['subscores'][k]['score'] is None else
                                                          f'{r["subscores"][k]["score"]} ({r["subscores"][k]["tag"]})' for r in reps) + ' |')
    L.append('| **points / covered weight** | | ' + ' | '.join(f'**{r["points"]} / {r["covered_weight"]}**' for r in reps) + ' |')
    return '\n'.join(L) + '\n'


def parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--name', required=True)
    ap.add_argument('--mp4'); ap.add_argument('--clean'); ap.add_argument('--srt')
    ap.add_argument('--plays', nargs='*', help='KEY=play.json (KEY = the edit map "play" letter)')
    ap.add_argument('--edit-map'); ap.add_argument('--words')
    ap.add_argument('--voice'); ap.add_argument('--music'); ap.add_argument('--sfx'); ap.add_argument('--mix')
    ap.add_argument('--cuts', type=float, nargs='*', help='planned edit points (s); default: the edit map shot starts')
    ap.add_argument('--duration-range', type=float, nargs=2)
    ap.add_argument('--vq-json', help='reuse a visual_qa.py JSON for this MP4 (skips the decode)')
    ap.add_argument('--out', required=True)
    return ap


if __name__ == '__main__':
    a = parser().parse_args()
    if a.edit_map and a.cuts is None:
        a.cuts = [s['edit'][0] for s in json.load(open(a.edit_map))['map'][1:]]
    rep = run(a)
    print(to_md(rep))
